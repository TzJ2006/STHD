# Spatial cell calling evaluation
[Read the results and trade-offs](results.md).


Use `--caller spatial` with the normal training command or call
`train.train(sample, caller="spatial")`. The default stays `adam`.
The experimental caller accepts only the default training arguments on CPU.
Filtering, gene matching, patch overlap handling and the 0.8 cutoff are unchanged.

## Method and limitations

The caller starts from the expression likelihood and performs 12 synchronous
mean-field updates. Each spot receives the expected votes of its neighbors
with weights 1.8 for the first ring and 0.36 for the second. The type prior is
proportional to the square root of the inferred type mass plus a pseudocount.
The model also estimates the Poisson mean of total counts for each type and
downweights its log likelihood by the estimated within-type overdispersion.
It starts with softer assignments and sharpens the last update. These scores
have no independent calibration. Coverage should be read alongside retained
accuracy, especially at boundaries.

Each profile includes 1% patch background and keeps the scale of its reference
row with the matching Poisson rate term. Reference rows sum to different values
because they hold only the selected genes. The caller tests
additional background fractions of 0, 0.1 and 0.3 on a systematic subsample
using the mean best log likelihood. It scales the selected background fraction
inversely with spot depth and bins it into five levels for sparse multiplication.
If the KL divergence from patch gene frequencies to the estimated reference
mixture is at least 0.15 nats, it skips additional correction. This heuristic
limits confounding by platform differences. The threshold has no external
validation. The subsample and patch-level estimates make results sensitive to
row order and patch boundaries. Low-depth types, technical depth gradients
and rare types may be misclassified.

## Evaluation protocol

The starting commit was `08bdfdd`. Baseline array 63918111 ran first with
the simulation builder from explore4 used by explore5, epsilon 0.02 divided by
patch size and 50 iterations. Development used seeds 310–312 to compare
spatial strengths, depth weighting, background models and platform corrections.
Reporting uses 700–704 only. As in explore5, diffusion uses the replicate
number plus 42 and the notebook's fixed diffusion generator. Each replicate
has its own tissue and reference depths. The notebook converts sparse distances
to dense values where missing entries become zeros. The reported diffusion
experiment therefore includes long-range mixing.

The paired rerun uses the same simulation functions and parameters, passing
each sample through the public training API. Metrics come from
`reproduce_paper.score`. AUC averages one-vs-rest AUC over present types.
All spreads are sample SD across five draws, with no division by the square
root of the sample size. For a conservative comparison, a gain must exceed
both methods' replicate SD. Paired differences are also available from
`summary.py`. A single slide timing has no estimated SD.

Crop10 has 22,336 spots, of which 22,119 pass filtering. Agreement compares
argmax calls on complementary binomial halves. Corrected reference scores use
the same factor estimated from half A for each caller as in
`reproduce_paper.exp_real`. The proliferation panel, normalization per 10,000
total counts and paper cE03 to cE05 switch check follow `marker_check.py`.
Whole-patch rates and coverage are deterministic. Repeating them across
count splits gives zero SD and no independent biological replication. The
same patch was used during development, so these measures describe that
patch only. Neither agreement nor held-out likelihood establishes real accuracy.

## Reproduction on the Duke cluster

Run from the repository root. The scripts set PYTHONPATH, quest Python and
the cluster paths for the data and the authors' notebook. The archived
original label check uses the local file
`reproduce_results/real_crop10_labels.tsv` when available.

```bash
sbatch --array=700-704 quality/run.sh baseline
sbatch --array=700-704%2 quality/run.sh paired
sbatch -o quality/io_%j.log quality/run.sh io
sbatch quality/slide.sh
sbatch quality/slide.sh --caller spatial
sbatch quality/slide.sh --caller spatial --jobs 8  # 8 patches at a time
# After both slides finish, pass their numeric job IDs in the same order.
sbatch quality/compare.sh "$baseline_job" "$candidate_job"
export PYTHONPATH="$PWD"
/hpc/group/yizhanglab/zt81/condaenv/quest/bin/python quality/summary.py paired
```

The paired timing uses four warmed fits per caller in alternating order per
job. The file-to-file check times three repeats after one warm-up with the
same input files and temporary output. Both exclude interpreter startup.
Slide timing includes startup for all three CLI stages. Each slide gets a
fresh directory under `/work/zt81/STHD_quality_JOBID`.

The merge step aligns probability rows by barcode before assigning the
columns once. To check equivalence against a completed baseline directory,
use `sbatch quality/check_merge.sh "$baseline_job"`. This recombines the
old patch data in a separate directory and runs `cmp` on both complete TSVs.
For the unit tests run `python quality/test_spatial.py` with the same
environment as the benchmark on a compute node.
