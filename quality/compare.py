"""Compare complete slide labels, accounting for differing patch order."""
import sys
import subprocess

import pandas as pd


def read(job):
    path = f"/work/zt81/STHD_quality_{job}/all_region/_pdata.tsv"
    # Stream only barcode and label to pandas. The remaining 98 probability
    # columns can otherwise dominate parsing time and memory.
    with subprocess.Popen(["cut", "-f1,4", path], stdout=subprocess.PIPE) as fields:
        df = pd.read_table(
            fields.stdout, index_col=0, dtype={"STHD_pred_ct": "category"}
        )
        if fields.wait():
            raise RuntimeError(f"Could not read {path}")
    print(job, "rows", len(df), "unique", df.index.is_unique, flush=True)
    assert df.index.is_unique and len(df) == 8726598
    labels = df["STHD_pred_ct"].astype(object)
    assert labels.notna().all()
    print(
        job,
        len(labels),
        "filtered",
        (labels == "filtered").sum(),
        "ambiguous",
        (labels == "ambiguous").sum(),
        "typed",
        typed(labels).sum(),
    )
    return labels


def typed(labels):
    return ~labels.isin(["filtered", "ambiguous"])


base, new = map(read, sys.argv[1:])
new = new.loc[base.index]
both = typed(base) & typed(new)
print(
    "all",
    (base == new).mean(),
    "both typed",
    both.sum(),
    (base[both] == new[both]).mean(),
)

# Preserve per-label counts and how often each call survived the change.
summary = (
    pd.concat(
        [base.value_counts(), new.value_counts(), base[base == new].value_counts()],
        axis=1,
    )
    .fillna(0)
    .astype(int)
)
summary.columns = ["baseline", "candidate", "unchanged"]
summary.to_csv("quality/slide_counts.csv", index_label="label")
