# Changelog

Changes on this fork relative to the original repository
(`yi-zhang/STHD`, commit `b2a9562`). Newest first.

## At a glance

| | Original | Now |
|---|---|---|
| Full colon cancer slide, 32 cores | 3,025 s (50 min) | 574–623 s (about 10 min) with `--jobs 8` |
| One test patch (crop10, 22,119 spots), 16 cores | 62.5 s | 0.7–0.8 s |
| Default caller | Adam, 23 iterations | Adam, 50 iterations, scaled epsilon |
| Paper results | — | Still reproduced exactly with `--n_iter 23 --epsilon 1e-8` |
| Experimental caller | — | `--caller spatial` (opt-in, not the default) |

Full-slide times vary by about ±100 s between nodes for the same code,
because split and combine are mostly file reading and writing.

## 4558f87, 2026-12-13: spatial caller fix, parallel patches

**Fix to the experimental spatial caller.** The first version (4af05d5)
rescaled every reference profile to sum to 1. The reference file holds only
the selected genes, so each cell type's profile sums to a different value
(0.56 to 0.87). Rescaling boosted types with a small sum: on the colon patch,
proliferating tumour spots moved from cE03 (sum 0.805) to cE05 (sum 0.642),
against the proliferation markers. The caller now keeps the reference scale,
as the paper model does.

| crop10 | Adam | Spatial, first version | Spatial, fixed |
|---|---:|---:|---:|
| cE03 calls | 4,248 | 1,988 | 3,947 |
| Paper cE03 spots switched to cE05 | 76 | 2,003 | 506 |
| Agreement between count halves | 0.796 | 0.851 | 0.819 |

About half of the first version's real-data gain was this bias. Simulation
results did not change, because simulated references all have the same scale.

**`--jobs N` for training.** Trains N patches at the same time and splits
the cores between them. Most of a patch's time is single-threaded file
reading and writing, so this helps a lot. Default 1 (old behaviour).
Full slide, 32 cores, `--jobs 8`: train stage 344 → 101 s (spatial) and
351 → 189 s (Adam). Output is byte-identical to the serial run.

**squidpy is imported only where it is used.** It took up to 30 s at the
start of every command.

**`quality/results.md` rewritten** for the fixed caller, with corrected
speed claims.

## 4af05d5, 2026-12-12: experimental spatial caller (written by Codex)

**`--caller spatial`.** A different way to compute the cell-type
probabilities: 12 mean-field updates instead of 50 Adam steps, with three
extra pieces:

- a prior that favours cell types that are common in the patch;
- a per-type estimate of how many reads a spot of that type has;
- an automatic background term for reads that spread from neighbouring spots.

Adam stays the default. Results (5 seeds, with the fix from 4558f87):

| Metric | Adam | Spatial |
|---|---:|---:|
| Simulation accuracy, standard | 0.918 | 0.942 |
| Simulation accuracy, small cells | 0.872 | 0.924 |
| Simulation accuracy, 30% diffusion | 0.789 | 0.944 |
| crop10 agreement between count halves | 0.796 | 0.819 |
| crop10 held-out log-likelihood | −64.78 | −64.65 |
| Full slide, typed spots | 79.2% | 81.1% |

Known limits:

- It merges some subtypes into a common sibling. On crop10, 25 types are
  called against 35 for Adam. The lost types had one to seven spots each.
- On the full slide, Tumor cE01 calls fall from 426,461 to 164,898. Whether
  that is right is not known.
- 88% of spots typed by both callers get the same type.

Weakening the "common type" prior was tested and rejected: it costs more
real-data agreement and diffusion accuracy than it gains.

**Combine step rewritten** to align barcodes once. Output is byte-identical;
it is not measurably faster.

**`quality/`** holds the evaluation scripts, per-seed results and the write-up
(`quality/results.md`).

## 08bdfdd, 2026-12-08: faster file handling

- The neighbour graph is built directly from the grid coordinates instead of
  with squidpy's search. Same graph, much faster.
- Prediction tables (`_pdata.tsv`) are written and read with pyarrow when
  installed (pandas otherwise). Whole numbers now print as `-1`, not `-1.0`.
- Split saves the patches in parallel.

Full slide, 32 cores: 3,025 → 1,077 s (split 229 → 149, train 1,752 → 574,
combine 1,044 → 354). Labels agree with the previous run on 99.997% of spots;
the rest differ by float rounding at thresholds.

## 8613f39, 2026-12-07: faster training, GPU option, new defaults

- **Faster training kernel.** Same maths, restructured: the likelihood table
  is a sparse matrix product and the gradient no longer loops over cell types
  twice. On crop10 with 16 cores, training went from 52.8 s to 0.16 s and the
  whole patch from 62.5 s to 0.67 s. Labels are identical to the original code
  at the paper settings.
- **GPU option** `--device cuda`. On the full slide it saves only 5–10% of
  the total, because most of the time is file handling.
- **New defaults:** 50 iterations (was 23) and Adam epsilon 0.02 / number of
  spots (was 1e-8), so results no longer depend on patch size. These improved
  simulation accuracy. `--n_iter 23 --epsilon 1e-8` reproduces the paper.
- **Optional extras, all off by default:** `--ambient`, `--platform_rounds`,
  `--entropy`. Ambient and platform help in simulations but relabel
  proliferating tumour spots on real data, so they stay off.
- `benchmark_model.py`, `benchmark_gpu.py` and `reproduce_paper.py` check
  equivalence with the original code and rerun the paper's experiments.

## Not in the repository

`reproduce_results/` (exploration scripts, logs and CSVs from this work)
and the files `CLAUDE.md`, `bin_pdata_majority_vote.py` and
`visualize_binning.py` are untracked in the working copy on the cluster.
Full-slide outputs are on scratch under `/work/zt81/STHD_*`.
