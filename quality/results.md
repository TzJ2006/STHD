# Cell calling results

**Keep Adam as the default.** The spatial caller is an experimental option.
Its gains in small-cell accuracy, split-half agreement and held-out likelihood
exceed both replicate SDs. It trades off coverage and marker consistency.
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
| Agreement between halves | 0.79558 ± 0.00763 | 0.85141 ± 0.00076 |
| Corrected held-out log likelihood per spot | −64.7795 ± 0.1153 | −64.5244 ± 0.1133 |
| Typed among non-filtered | 0.93142 ± 0 | 0.97197 ± 0 |
| Typed among all | 0.92237 ± 0 | 0.96253 ± 0 |
| cE03 marker rate | 15.778 ± 0 | 17.572 ± 0 |
| cE05 marker rate | 7.078 ± 0 | 8.058 ± 0 |
| Marker difference | 8.700 ± 0 | 9.515 ± 0 |
| Paper cE03 switched to cE05 | 76 ± 0 | 2,003 ± 0 |
| Marker rate in switched spots | 11.346 ± 0 | 13.328 ± 0 |
| Total cE03 calls | 4,248 ± 0 | 1,988 ± 0 |
| Distinct types | 35 ± 0 | 26 ± 0 |

Agreement and corrected likelihood rose in all five splits. The paired gains
were 0.05583 ± 0.00761 and 0.25507 ± 0.01408, respectively. Coverage qualifies
under those two checks. The marker difference widened, but cE05 and switched
spots had higher proliferation rates. The loss of cE03 calls and of nine
detected types raises concern about oversmoothing. Marker preservation is
unverified. The paper settings matched 22,336 of 22,336 archived original
implementation labels, including ambiguous and filtered rows.

## Speed

| Benchmark | Adam | Spatial |
|---|---:|---:|
| 16 cores, warmed exp_speed fit, seconds | 2.107 ± 1.265 | 0.408 ± 0.224 |
| 16 cores, file-to-file, seconds | 1.931 ± 0.018 | 1.697 ± 0.013 |

The initial five baseline jobs averaged 0.835 ± 0.869 seconds per warmed fit.
The paired jobs (63919180) ran on different hardware from that first set. In
each paired job the spatial fit was faster, with job means of 0.083–0.714 s.
The 0.84 s limit held for the mean fit. One of 20 spatial fits took 0.854 s. Both methods missed it with
loading, filtering, labeling and saving included (job 63919242).

## Full slide

Each caller ran once on 32 cores from the original slide. Queueing time
and an interrupted scavenger attempt are excluded. The retry started from
scratch on the common partition. Different nodes and filesystem load limit
the interpretation of timing changes.

| Stage, seconds | Adam (63918263) | Spatial (63919179) |
|---|---:|---:|
| Split | 117 | 119 |
| Train and write 20 patches | 351 | 410 |
| Combine | 512 | 298 |
| Total | 980 | 827 |

The full run met the 1,077 s cap. The candidate used the revised barcode
alignment in `patchify.merge`. Job 63920106 independently recombined the
original patches using the revision and `cmp` verified that the complete
baseline TSV was byte-identical. The previously recorded v2 output was no
longer present. Agreement uses a new current-default run from the requested
commit.

Job 63921553 verified unique, matching barcode sets for all 8,726,598 spots.

| Call | Adam | Spatial |
|---|---:|---:|
| Typed | 6,908,883 (79.1704%) | 7,102,833 (81.3929%) |
| Ambiguous | 500,936 (5.7403%) | 306,986 (3.5178%) |
| Filtered | 1,316,779 (15.0893%) | 1,316,779 (15.0893%) |

Agreement was 75.4072% over all labels and 78.2076% among the 6,658,302
spots typed by both methods. There were 193,950 additional typed spots.
The [per-label counts](slide_counts.csv) show that cE03 calls fell from
1,375,200 to 811,148 and cE05 calls rose from 1,564,911 to 2,913,605.
These shifts reinforce the crop10 marker concern. No slide ground truth
was available. The rerun also differs slightly from archived aggregate
counts (500,440 ambiguous and 1,316,724 filtered in the archive), so no
barcode-level agreement with the missing historical file is claimed.
