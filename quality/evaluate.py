"""One independent replicate per Slurm task. Reuse the explore5 simulation and marker panel."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.sparse as sp
import reproduce_paper as rp
from STHD import sthdio

PROLIF = [
    "MKI67",
    "TOP2A",
    "PCNA",
    "TYMS",
    "MCM2",
    "UBE2C",
    "CENPF",
    "HMGB2",
    "TUBA1B",
    "BIRC5",
    "CDK1",
    "RRM2",
]


def build(seed):
    nb = rp.notebook_functions()
    for tag, ncells, rr in (("sim", 500, (1, 20)), ("small", 1500, (1, 5))):
        np.random.seed(seed)
        rates, lam = rp.sim_reference()
        Z = rates.shape[0]
        cells = nb["simulate_cells"](150, 150, ncells, rr, Z - 1)
        _, _, xg, yg, _, _, m = nb["simulate_spot_bin_cells"](150, 150, cells, Z - 1)
        s = rp.sim_sthd(nb["simulate_spot_expr_cells"](xg, yg, m, rates), lam)
        yield tag, s, m.flatten().astype(int)
    np.random.seed(42 + seed)
    rates, lam = rp.sim_reference()
    Z = rates.shape[0]
    cells = nb["simulate_cells"](50, 50, 5, (20, 30), Z - 1)
    _, _, xg, yg, _, _, m = nb["simulate_spot_bin_cells"](50, 50, cells, Z - 1)
    ad = nb["simulate_spot_expr_cells"](xg, yg, m, rates)
    for p in (0.1, 0.3):
        s = rp.sim_sthd(nb["diffuse_adata"](ad, p=p), lam)
        yield f"diff{p}", s, m.flatten().astype(int)


def split_counts(sample, seed):
    counts = sp.csr_matrix(sample.adata.X)
    first = counts.copy()
    rng = np.random.default_rng(seed)
    first.data = rng.binomial(counts.data.astype(int), 0.5).astype("float32")
    for part in (first, counts - first):
        ad = sample.adata.copy()
        ad.X = part
        half = sthdio.STHD(ad, None, None, "preload")
        half.lambda_cell_type_by_gene_matrix = sample.lambda_cell_type_by_gene_matrix
        yield half


def marker_check(ad, paper, lab):
    """Same panel, denominator and switching direction as marker_check.py."""
    ad.var_names_make_unique()
    markers = np.asarray(ad[:, ad.var_names.isin(PROLIF)].X.sum(1)).ravel()
    total = np.asarray(ad.X.sum(1)).ravel()

    def rate(mask):
        return float(1e4 * markers[mask].sum() / max(1, total[mask].sum()))

    stem = "p_ct_Tumor cE03 (Stem/TA-like prolif)"
    enterocyte = "p_ct_Tumor cE05 (Enterocyte 2)"
    switched = (paper == stem) & (lab == enterocyte)
    typed = ~lab.isin(["filtered", "ambiguous"])
    return dict(
        typed_all=typed.mean(),
        n_types=lab[typed].nunique(),
        n_cE03=(lab == stem).sum(),
        cE03=rate(lab == stem),
        cE05=rate(lab == enterocyte),
        switched=switched.sum(),
        switched_rate=rate(switched) if switched.any() else np.nan,
    )


def real(seed, configs):
    full, filt, ref = rp.load_crop10()
    a, b = split_counts(filt, seed)
    ids = filt.adata.obs_names
    # Hold the corrected reference fixed for both callers, as in exp_real.
    correction = rp.fit(a, rp.VARIANTS["new+amb+plat"])[0]
    corr = rp.model.loglik(b, 0.0, rp.model.platform_factor(a, correction))
    paper = rp.labels(rp.fit(filt, rp.PAPER)[0], ids, ref.columns, full.adata.obs_names)
    archive = Path("reproduce_results/real_crop10_labels.tsv")
    if archive.exists():
        orig = pd.read_table(archive, index_col=0)["orig"]
        assert (paper == orig.reindex(paper.index)).all()
        print("Paper labels match original", len(paper))

    # Timed region is exactly exp_speed. Warm both paths and alternate order.
    for kw in configs.values():
        rp.fit(filt, kw)
    times = {name: [] for name in configs}
    for i in range(4):
        for name in list(configs)[:: (-1 if i % 2 else 1)]:
            times[name].append(rp.fit(filt, configs[name])[1])
    for name, kw in configs.items():
        P = rp.fit(filt, kw)[0]
        lab = rp.labels(P, ids, ref.columns, full.adata.obs_names)
        pa, pb = [rp.fit(s, kw)[0].argmax(1) for s in (a, b)]
        print(name, "seconds", times[name])
        yield dict(
            config=name,
            data="real",
            seconds=np.mean(times[name]),
            agreement=(pa == pb).mean(),
            corrected=corr[np.arange(len(pa)), pa].mean(),
            typed=(P.max(1) >= 0.8).mean(),
            **marker_check(full.adata, paper, lab),
        )


def main(mode, seed):
    configs = {"baseline": {}}
    if mode == "paired":
        configs["candidate"] = dict(caller="spatial")
    elif mode != "baseline":
        raise ValueError(mode)
    rows = list(real(seed, configs))
    for tag, sample, truth in build(seed):
        for name, kw in configs.items():
            P = rp.fit(sample, kw)[0]
            assert np.isfinite(P).all() and np.allclose(P.sum(1), 1, atol=1e-5)
            rows.append(dict(config=name, data=tag, **rp.score(P, truth)))
    df = pd.DataFrame(rows).assign(seed=seed)
    print(df.to_string(index=False))
    df.to_csv(f"quality/{mode}_{seed}.csv", index=False)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
