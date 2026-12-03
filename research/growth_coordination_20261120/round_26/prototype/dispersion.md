# Variation of paired loss gains

Choose one original withheld target uniformly across all seeds in a stratum. The observed SD uses its measured label. The known-law SD draws a fresh Bernoulli label at its original generating probability and fixes its original forecasts. The between-target component is the SD of the conditional expected gain. The within-target component is the root mean conditional variance. Their variances add. All figures have units of nats per target. Paired seed intervals for total gains are reported separately.

| Stratum | Gain | Observed mean | Observed SD | Known-law mean | Known-law SD | Between-target SD | Within-target RMS SD |
|---|---|---:|---:|---:|---:|---:|---:|
| band_d2 | uniform minus casewise | 0.007758 | 0.019968 | 0.007750 | 0.019957 | 0.010698 | 0.016847 |
| band_d2 | common hour minus common subset | 0.000003 | 0.000611 | -0.000001 | 0.000613 | 0.000346 | 0.000505 |
| band_d1 | uniform minus casewise | 0.007488 | 0.018583 | 0.007497 | 0.018586 | 0.009836 | 0.015770 |
| band_d1 | common hour minus common subset | 0.000000 | 0.000043 | 0.000000 | 0.000041 | 0.000023 | 0.000035 |
| threshold_d2 | uniform minus casewise | -0.000112 | 0.015360 | -0.000152 | 0.015211 | 0.001620 | 0.015125 |
| threshold_d2 | common hour minus common subset | 0.000000 | 0.000755 | -0.000001 | 0.000750 | 0.000073 | 0.000746 |
| stationary_d2 | uniform minus casewise | -0.000045 | 0.008262 | -0.000044 | 0.008267 | 0.000302 | 0.008261 |
| stationary_d2 | common hour minus common subset | -0.000000 | 0.000057 | -0.000000 | 0.000055 | 0.000007 | 0.000055 |

The next table conditions on the label. Each known-law figure weights targets by their probability of that label. The JSON retains weight totals, class contributions on the unconditional denominator, empirical quantiles and counts of helped, tied and harmed targets.

| Stratum | Gain | Class | Observed count | Observed mean | Observed SD | Known-law mean | Known-law SD |
|---|---|---|---:|---:|---:|---:|---:|
| band_d2 | uniform minus casewise | quiet | 36,916 | 0.009778 | 0.022644 | 0.009834 | 0.022663 |
| band_d2 | uniform minus casewise | busy | 36,937 | 0.005740 | 0.016632 | 0.005678 | 0.016583 |
| band_d2 | common hour minus common subset | quiet | 36,916 | 0.000033 | 0.000636 | 0.000029 | 0.000621 |
| band_d2 | common hour minus common subset | busy | 36,937 | -0.000027 | 0.000583 | -0.000032 | 0.000602 |
| band_d1 | uniform minus casewise | quiet | 36,916 | 0.008407 | 0.021673 | 0.008444 | 0.021705 |
| band_d1 | uniform minus casewise | busy | 36,937 | 0.006569 | 0.014809 | 0.006555 | 0.014790 |
| band_d1 | common hour minus common subset | quiet | 36,916 | 0.000000 | 0.000039 | 0.000000 | 0.000038 |
| band_d1 | common hour minus common subset | busy | 36,937 | 0.000000 | 0.000046 | -0.000000 | 0.000044 |
| threshold_d2 | uniform minus casewise | quiet | 29,825 | 0.001640 | 0.018718 | 0.001610 | 0.018615 |
| threshold_d2 | uniform minus casewise | busy | 44,028 | -0.001298 | 0.012446 | -0.001341 | 0.012254 |
| threshold_d2 | common hour minus common subset | quiet | 29,825 | 0.000027 | 0.000964 | 0.000026 | 0.000938 |
| threshold_d2 | common hour minus common subset | busy | 44,028 | -0.000018 | 0.000572 | -0.000019 | 0.000589 |
| stationary_d2 | uniform minus casewise | quiet | 36,817 | 0.000250 | 0.008268 | 0.000253 | 0.008212 |
| stationary_d2 | uniform minus casewise | busy | 37,036 | -0.000339 | 0.008246 | -0.000340 | 0.008311 |
| stationary_d2 | common hour minus common subset | quiet | 36,817 | -0.000000 | 0.000054 | -0.000000 | 0.000051 |
| stationary_d2 | common hour minus common subset | busy | 37,036 | -0.000000 | 0.000059 | -0.000000 | 0.000059 |

[Unrounded results and conditional denominators](results/gain_dispersion.json) · [Paired seed results](results/primary_seeds.csv)
