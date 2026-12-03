# How much loss could the held sets incur?

Each row uses the original 192 scored issues for each of 24 seeds. Excess is protected forecast loss minus bank loss. The attainable excess on an actual held set assigns each held hour whichever binary label makes the protected forecast lose most against the bank. The any-m bound chooses the m most costly intended hours before assigning their worst labels. Empirical excess uses the observed labels on the actual held set. The first risk table reports maximum issue-level means in nats per held hour. The totals table also identifies individual-hour harm.

| Stratum | Held hours | Empty audits | 0 < m < 6 | m = 6 | m > 6 | Held hours with native correction |
|---|---:|---:|---:|---:|---:|---:|
| band_d2 | 73,853 | 0 | 0 | 7 | 4,601 | 58,031 |
| band_d1 | 73,853 | 0 | 0 | 7 | 4,601 | 57,050 |
| threshold_d2 | 73,853 | 0 | 0 | 7 | 4,601 | 7,662 |
| stationary_d2 | 73,853 | 0 | 0 | 7 | 4,601 | 2,868 |

## Empirical and attainable loss

| Stratum | Transform | Max empirical | Max actual-set attainable | Max any-m attainable | Rows above ε, empirical / actual attainable / any-m |
|---|---|---:|---:|---:|---:|
| band_d2 | uniform | 0.008598 | 0.033001 | 0.035866 | 0 / 0 / 0 |
| band_d2 | casewise | 0.028563 | 0.048790 | 0.048790 | 0 / 0 / 0 |
| band_d2 | common_hour | 0.018763 | 0.048440 | 0.048790 | 0 / 0 / 0 |
| band_d2 | common_subset | 0.018796 | 0.048440 | 0.048790 | 0 / 0 / 0 |
| band_d2 | native_growth | 0.398174 | 1.167236 | 1.346432 | 335 / 3643 / 3653 |
| band_d2 | neutral_bank | 0.000000 | 0.000000 | 0.000000 | 0 / 0 / 0 |
| band_d1 | uniform | 0.009704 | 0.034056 | 0.035869 | 0 / 0 / 0 |
| band_d1 | casewise | 0.023210 | 0.048790 | 0.048790 | 0 / 0 / 0 |
| band_d1 | common_hour | 0.019005 | 0.048723 | 0.048790 | 0 / 0 / 0 |
| band_d1 | common_subset | 0.019005 | 0.048723 | 0.048790 | 0 / 0 / 0 |
| band_d1 | native_growth | 0.473406 | 1.226992 | 1.346723 | 338 / 3496 / 3648 |
| band_d1 | neutral_bank | 0.000000 | 0.000000 | 0.000000 | 0 / 0 / 0 |
| threshold_d2 | uniform | 0.005525 | 0.017415 | 0.027777 | 0 / 0 / 0 |
| threshold_d2 | casewise | 0.038207 | 0.048790 | 0.048790 | 0 / 0 / 0 |
| threshold_d2 | common_hour | 0.027986 | 0.048790 | 0.048790 | 0 / 0 / 0 |
| threshold_d2 | common_subset | 0.027986 | 0.048790 | 0.048790 | 0 / 0 / 0 |
| threshold_d2 | native_growth | 0.162937 | 0.508093 | 0.856349 | 46 / 486 / 590 |
| threshold_d2 | neutral_bank | 0.000000 | 0.000000 | 0.000000 | 0 / 0 / 0 |
| stationary_d2 | uniform | 0.004812 | 0.011672 | 0.012316 | 0 / 0 / 0 |
| stationary_d2 | casewise | 0.028424 | 0.048790 | 0.048790 | 0 / 0 / 0 |
| stationary_d2 | common_hour | 0.024485 | 0.048549 | 0.048760 | 0 / 0 / 0 |
| stationary_d2 | common_subset | 0.024537 | 0.048624 | 0.048790 | 0 / 0 / 0 |
| stationary_d2 | native_growth | 0.125524 | 0.279296 | 0.297172 | 19 / 185 / 229 |
| stationary_d2 | neutral_bank | 0.000000 | 0.000000 | 0.000000 | 0 / 0 / 0 |

## Totals over the full scored window

| Stratum | Forecast | Empirical excess, nats | Attainable excess on held sets, nats | Empirical / attainable per held hour | Worst attainable individual held hour |
|---|---|---:|---:|---:|---:|
| band_d2 | uniform | -518.27 | 1,368.27 | -0.007018 / 0.018527 | 0.035868 |
| band_d2 | casewise | -1,091.23 | 2,827.34 | -0.014776 / 0.038283 | 0.048790 |
| band_d2 | common_hour | -820.36 | 2,229.09 | -0.011108 / 0.030183 | 0.048790 |
| band_d2 | common_subset | -820.58 | 2,233.66 | -0.011111 / 0.030245 | 0.072359 |
| band_d2 | native_growth | -5,906.05 | 41,501.45 | -0.079970 / 0.561947 | 1.346576 |
| band_d2 | neutral_bank | +0.00 | 0.00 | +0.000000 / 0.000000 | 0.000000 |
| band_d1 | uniform | -540.39 | 1,410.41 | -0.007317 / 0.019097 | 0.035869 |
| band_d1 | casewise | -1,093.40 | 2,777.47 | -0.014805 / 0.037608 | 0.048790 |
| band_d1 | common_hour | -835.20 | 2,257.84 | -0.011309 / 0.030572 | 0.048790 |
| band_d1 | common_subset | -835.23 | 2,257.94 | -0.011309 / 0.030573 | 0.052836 |
| band_d1 | native_growth | -6,016.49 | 43,442.63 | -0.081466 / 0.588231 | 1.346723 |
| band_d1 | neutral_bank | +0.00 | 0.00 | +0.000000 / 0.000000 | 0.000000 |
| threshold_d2 | uniform | +0.32 | 41.01 | +0.000004 / 0.000555 | 0.027777 |
| threshold_d2 | casewise | +8.58 | 345.04 | +0.000116 / 0.004672 | 0.048790 |
| threshold_d2 | common_hour | +3.98 | 208.34 | +0.000054 / 0.002821 | 0.048790 |
| threshold_d2 | common_subset | +3.96 | 213.56 | +0.000054 / 0.002892 | 0.072823 |
| threshold_d2 | native_growth | +63.76 | 958.89 | +0.000863 / 0.012984 | 0.856349 |
| threshold_d2 | neutral_bank | +0.00 | 0.00 | +0.000000 / 0.000000 | 0.000000 |
| stationary_d2 | uniform | +0.07 | 16.87 | +0.000001 / 0.000228 | 0.013486 |
| stationary_d2 | casewise | +3.41 | 139.93 | +0.000046 / 0.001895 | 0.048790 |
| stationary_d2 | common_hour | +2.42 | 105.81 | +0.000033 / 0.001433 | 0.048790 |
| stationary_d2 | common_subset | +2.43 | 106.10 | +0.000033 / 0.001437 | 0.053408 |
| stationary_d2 | native_growth | +28.40 | 385.15 | +0.000385 / 0.005215 | 0.330318 |
| stationary_d2 | neutral_bank | +0.00 | 0.00 | +0.000000 / 0.000000 | 0.000000 |

ε = log(1.05) = 0.048790164 nats per hour. Exceedance counts use a 2e-13-nat margin to distinguish binary64 reporting error. The JSON records positive differences within that margin separately. A zero-size audit has zero total and an undefined mean. Each maximum may come from a different issue.

## Exposure to native growth

| Stratum | Transform | Mean retained fraction on moved hours | Held full / partial / none among moved | Full / partial / none, % |
|---|---|---:|---:|---:|
| band_d2 | uniform | 0.047619 | 0 / 58,031 / 0 | 0.0 / 100.0 / 0.0 |
| band_d2 | casewise | 0.127434 | 269 / 57,762 / 0 | 0.5 / 99.5 / 0.0 |
| band_d2 | common_hour | 0.082305 | 0 / 58,031 / 0 | 0.0 / 100.0 / 0.0 |
| band_d2 | common_subset | 0.083213 | 0 / 58,031 / 0 | 0.0 / 100.0 / 0.0 |
| band_d1 | uniform | 0.047619 | 0 / 57,050 / 0 | 0.0 / 100.0 / 0.0 |
| band_d1 | casewise | 0.116838 | 321 / 56,729 / 0 | 0.6 / 99.4 / 0.0 |
| band_d1 | common_hour | 0.087507 | 0 / 57,050 / 0 | 0.0 / 100.0 / 0.0 |
| band_d1 | common_subset | 0.087516 | 0 / 57,050 / 0 | 0.0 / 100.0 / 0.0 |
| threshold_d2 | uniform | 0.047619 | 0 / 7,662 / 0 | 0.0 / 100.0 / 0.0 |
| threshold_d2 | casewise | 0.603245 | 2,212 / 5,450 / 0 | 28.9 / 71.1 / 0.0 |
| threshold_d2 | common_hour | 0.304454 | 0 / 7,662 / 0 | 0.0 / 100.0 / 0.0 |
| threshold_d2 | common_subset | 0.312679 | 0 / 7,662 / 0 | 0.0 / 100.0 / 0.0 |
| stationary_d2 | uniform | 0.047619 | 0 / 2,868 / 0 | 0.0 / 100.0 / 0.0 |
| stationary_d2 | casewise | 0.497418 | 0 / 2,868 / 0 | 0.0 / 100.0 / 0.0 |
| stationary_d2 | common_hour | 0.327371 | 0 / 2,868 / 0 | 0.0 / 100.0 / 0.0 |
| stationary_d2 | common_subset | 0.328237 | 0 / 2,868 / 0 | 0.0 / 100.0 / 0.0 |

The fraction is the absolute realized movement divided by the available native movement on the same hour. The movement mask compares the original q and g directly. It matches the union of positive realized fractions across the four arms and the archived native movement count on every original issue. Original no-movement hours are included in the coverage table’s denominator.

## Common-weight boundary

| Stratum | Common cap | Binding issues | Largest binding slack, nats | Largest bracket width | Width, ulps |
|---|---|---:|---:|---:|---:|
| band_d2 | common_hour | 3,653 | 1.08e-17 | 5.55e-17 | 1 |
| band_d2 | common_subset | 3,653 | 6.46e-17 | 5.55e-17 | 1 |
| band_d1 | common_hour | 3,648 | 1.08e-17 | 1.11e-16 | 1 |
| band_d1 | common_subset | 3,648 | 6.45e-17 | 1.11e-16 | 1 |
| threshold_d2 | common_hour | 590 | 1.07e-17 | 1.11e-16 | 1 |
| threshold_d2 | common_subset | 590 | 6.37e-17 | 1.11e-16 | 1 |
| stationary_d2 | common_hour | 229 | 7.36e-18 | 5.55e-17 | 1 |
| stationary_d2 | common_subset | 229 | 4.43e-17 | 5.55e-17 | 1 |

Slack is at the accepted mathematical weight. The next larger binary64 weight exceeds the registered cap at each binding root. The subset slack is total across K=6 intended hours. The emitted, signed per-label excesses drive every held-set calculation above.

## Small-set checks

Every nonempty observed audit had at least K hours.

An actual individual hour illustrates the distinction. On delayed band seed 92500, issue 139, hour 9, the subset arm’s attainable harm was 0.072359 nats and observed harm was -0.016327 with A=0. The full held audit contained 18 hours; its attainable mean was 0.026223 and its realized mean was +0.008488.

A separate constructed example shows possible small-set harm. Take 20 intended hours, K=2, bank probability ½ throughout and a candidate probability of 0.99 on one hour and ½ on the rest. At the ideal subset boundary the single exposed hour can incur 2ε = 0.097580 nats when its label is zero. The two-hour worst mean equals ε.

[Per-stratum counts, unrounded totals and witness issue IDs](results/risk_summary.json)
