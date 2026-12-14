# Cell calling results

**Keep Adam as the default.** The spatial caller is an experimental option.
Its gains in small-cell accuracy, split-half agreement and held-out likelihood
exceed both replicate SDs. It merges some subtypes into their common sibling.

Revision after the first report: the caller scored reference profiles rescaled
to sum to 1. The reference holds only the selected genes, so the sums differ by
type (0.56 to 0.87; cE03 0.805, cE05 0.642) and rescaling favoured cE05 over
cE03 against the proliferation markers. The caller now keeps the reference
scale with its Poisson rate term, as `model.loglik` does. Simulated references
all have the same scale, so the simulation table is unchanged. The crop10,
speed and full-slide sections below are from the revised caller. The first
version had agreement 0.85141, corrected likelihood -64.5244, 1,988 cE03 calls
and 2,003 switched spots on crop10.
[Methods and reproduction](README.md) describe the split and timing boundaries.

## Paired simulations

Values are mean ± sample SD for five reporting seeds (700–704).
The last column is the mean and SD of within-seed differences, spatial minus Adam.

| Data | Metric | Adam | Spatial | Paired change |
|---|---|---:|---:|---:|
| Standard | Accuracy | 0.91830 ± 0.01825 | 0.94210 ± 0.02690 | +0.02380 ± 0.01059 |
| | Argmax accuracy | 0.93012 ± 0.01724 | 0.94924 ± 0.02520 | +0.01912 ± 0.00951 |
| | Retained | 0.97050 ± 0.00599 | 0.97500 ± 0.01608 | +0.00451 ± 0.01305 |
| | Retained accuracy | 0.94616 ± 0.01355 | 0.96621 ± 0.01986 | +0.02005 ± 0.01353 |
| | AUC | 0.997294 ± 0.000828 | 0.997921 ± 0.000850 | +0.000627 ± 0.000874 |
| Small cells | Accuracy | 0.87162 ± 0.01586 | 0.92388 ± 0.02610 | +0.05227 ± 0.01393 |
| | Argmax accuracy | 0.88284 ± 0.01510 | 0.93763 ± 0.02533 | +0.05478 ± 0.01510 |
| | Retained | 0.96188 ± 0.00599 | 0.95872 ± 0.01186 | −0.00316 ± 0.00770 |
| | Retained accuracy | 0.90612 ± 0.01239 | 0.96355 ± 0.01780 | +0.05743 ± 0.01427 |
| | AUC | 0.985912 ± 0.005293 | 0.997421 ± 0.001969 | +0.011509 ± 0.003455 |
| Diffusion 0.1 | Accuracy | 0.93200 ± 0.06888 | 0.94624 ± 0.07620 | +0.01424 ± 0.05042 |
| | Argmax accuracy | 0.93744 ± 0.06909 | 0.94704 ± 0.07590 | +0.00960 ± 0.05037 |
| | Retained | 0.98200 ± 0.01250 | 0.99840 ± 0.00255 | +0.01640 ± 0.01258 |
| | Retained accuracy | 0.94857 ± 0.06004 | 0.94772 ± 0.07561 | −0.00085 ± 0.04812 |
| | AUC | 0.989967 ± 0.016949 | 0.990265 ± 0.010124 | +0.000298 ± 0.017538 |
| Diffusion 0.3 | Accuracy | 0.78896 ± 0.16256 | 0.94416 ± 0.07659 | +0.15520 ± 0.11556 |
| | Argmax accuracy | 0.79432 ± 0.16430 | 0.94552 ± 0.07622 | +0.15120 ± 0.11906 |
| | Retained | 0.97416 ± 0.03129 | 0.96592 ± 0.06655 | −0.00824 ± 0.03855 |
| | Retained accuracy | 0.80727 ± 0.15135 | 0.97737 ± 0.03728 | +0.17010 ± 0.15390 |
| | AUC | 0.970382 ± 0.048928 | 0.996860 ± 0.004563 | +0.026478 ± 0.048010 |

Accuracy rose in all five standard, small-cell and 0.3 diffusion pairs.
Standard accuracy gained less than one spatial SD. At 0.3 the gain exceeded
paired SD but fell short of the baseline SD, with lower mean retention.
At 0.1, three seeds improved, one tied and one regressed. More spots received
labels while retained accuracy fell slightly. No mean AUC cleared 0.998.
Baseline quality metrics repeated to six decimals in the public API rerun.

## Crop10

| Metric | Adam | Spatial |
|---|---:|---:|
| Agreement between halves | 0.79558 ± 0.00763 | 0.81856 ± 0.00421 |
| Corrected held-out log likelihood per spot | −64.7795 ± 0.1153 | −64.6548 ± 0.1181 |
| Typed among non-filtered | 0.93142 ± 0 | 0.96600 ± 0 |
| Typed among all | 0.92237 ± 0 | 0.95662 ± 0 |
| cE03 marker rate | 15.778 ± 0 | 15.728 ± 0 |
| cE05 marker rate | 7.078 ± 0 | 7.077 ± 0 |
| Marker difference | 8.700 ± 0 | 8.651 ± 0 |
| Paper cE03 switched to cE05 | 76 ± 0 | 506 ± 0 |
| Marker rate in switched spots | 11.346 ± 0 | 10.997 ± 0 |
| Total cE03 calls | 4,248 ± 0 | 3,947 ± 0 |
| Distinct types | 35 ± 0 | 25 ± 0 |
| Types with at least 10 spots | 14 | 15 |

Agreement and corrected likelihood rose in all five splits (job 63923745). The
paired gains were 0.02299 ± 0.01006 and 0.12470 ± 0.01356, respectively.
Coverage qualifies under those two checks. Marker rates of cE03 and cE05 match
Adam. The ten types no longer detected had one to seven spots each under Adam.
Larger shifts are subtypes moving to a common sibling: 329 Adam cE01 spots are
called cE05, 34 cM05 spots cM02 and 27 cS13 spots cS04. A stem-marker panel
(LGR5, ASCL2, OLFM4, SMOC2, RGMB, AXIN2, SOX9, EPHB2, CDCA7, MYC) does not
separate cE01 from cE05 under Adam either (18.98 against 25.38 per 10,000
counts), so the cE01 shift is unverified. The paper settings matched 22,336 of
22,336 archived original implementation labels.

Weakening the type prior was tested on development seeds 310–312. Exponents
0.35, 0.25 and 0.15 in place of 0.5 raised standard simulation accuracy by under
0.01 and lowered crop10 agreement to 0.794, 0.769 and 0.738 and 0.3
diffusion accuracy from 0.831 to 0.783, 0.751 and 0.714. The exponent stays 0.5.

## Speed

| Benchmark | Adam | Spatial |
|---|---:|---:|
| 16 cores, warmed exp_speed fit, seconds | 1.019 ± 0.931 | 0.242 ± 0.149 |
| 16 cores, file-to-file, seconds (first version) | 1.931 ± 0.018 | 1.697 ± 0.013 |

Fit times are job means over five jobs on shared nodes of different hardware
(63923745). On a single node the fits took about 0.47 s and 0.15 s. The file-to-file
row was not repeated after the revision. Both methods missed the 0.84 s limit
with loading, filtering, labeling and saving included (job 63919242).

## Full slide

Each configuration ran once on 32 cores from the original slide. Every run
landed on a different node. Split and combine use the same code in all four
runs, so their spread (117–155 s and 255–512 s) is node and filesystem
variation. Only the train row measures a code change.

| Stage, seconds | Adam (63918263) | Spatial (63923746) | Adam, `--jobs 8` (63981016) | Spatial, `--jobs 8` (63981015) |
|---|---:|---:|---:|---:|
| Split | 117 | 136 | 130 | 155 |
| Train and write 20 patches | 351 | 344 | 189 | 101 |
| Combine | 512 | 411 | 255 | 367 |
| Total | 980 | 891 | 574 | 623 |

`--jobs N` trains N patches at the same time and splits the cores between
them. Most of a patch is single-threaded file reading and writing. `cmp`
verified that both `--jobs 8` outputs are byte-identical to the serial outputs.
All runs met the 1,077 s cap. Job 63920106 recombined the original patches with
the revised `patchify.merge` and `cmp` verified a byte-identical TSV. That
recombination took 472 s, so the merge revision is not a measurable speedup.

| Call | Adam | Spatial |
|---|---:|---:|
| Typed | 6,908,883 (79.1704%) | 7,075,294 (81.0773%) |
| Ambiguous | 500,936 (5.7403%) | 334,525 (3.8334%) |
| Filtered | 1,316,779 (15.0893%) | 1,316,779 (15.0893%) |

Agreement was 83.2544% over all labels and 88.2000% among the 6,654,017
spots typed by both methods (job 63924869). There were 166,411 additional typed
spots. The [per-label counts](slide_counts.csv) show cE03 calls at 1,393,273
against 1,375,200 and cE05 calls at 1,997,344 against 1,564,911. Tumor cE01
calls fell from 426,461 to 164,898. Four of 98 types were no longer called.
No slide ground truth was available.
