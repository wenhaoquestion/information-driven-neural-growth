# Controlled losses and exact service

The two-block release is primary. Every loss uses all 12,288 scored cases per seed, including 2,048 stable and 10,240 changed cases. Losses below are mean cumulative nats over all 24 paired seeds. Exact service uses the complete signed model on the 12-feature cube.

## 2-block release

| Policy | Shared pair | One shared coordinate | Disjoint triple | Added pair | Stationary |
| --- | ---: | ---: | ---: | ---: | ---: |
| Base q | 8,125.35 | 8,123.19 | 8,120.02 | 8,122.98 | 8,004.69 |
| Fixed warm anchor | 7,182.07 | 7,182.87 | 7,176.53 | 7,173.28 | 6,766.41 |
| Two fixed warm pairs | 7,266.65 | 7,264.66 | 7,258.82 | 7,255.36 | 6,848.24 |
| Fixed warm child | 7,193.58 | 7,193.88 | 7,188.33 | 7,184.77 | 6,777.86 |
| Fixed warm flat triple | 7,369.77 | 7,367.14 | 7,360.28 | 7,356.68 | 6,944.55 |
| Immediate flat | 6,368.06 | 6,376.85 | 6,364.89 | 7,452.84 | 7,047.16 |
| Served parent | 6,318.45 | 7,194.13 | 7,204.35 | 7,194.02 | 6,790.77 |
| Flat triples | 6,330.65 | 6,335.79 | 6,327.54 | 7,307.03 | 6,894.08 |
| Shifted parent | 7,165.95 | 7,205.30 | 7,208.58 | 7,190.76 | 6,780.32 |
| Ranked generator | 6,318.45 | 7,194.13 | 7,204.35 | 7,194.02 | 6,790.77 |
| Pair residual | 7,289.52 | 7,317.28 | 7,322.08 | 6,325.83 | 6,888.49 |
| Named-term gate | 6,317.95 | 6,327.54 | 6,318.36 | 6,315.72 | 6,766.41 |
| Bayes forecast | 6,282.69 | 6,293.72 | 6,281.92 | 6,277.75 | 6,766.41 |

| Served parent minus flat | Full observed nats [95%] | Full expected nats [95%] | Lower / tied / higher | Changed exact, parent | Changed exact, flat |
| --- | ---: | ---: | ---: | ---: | ---: |
| Shared pair | -12.20 [-17.95, -6.46] | -11.88 [-18.54, -5.22] | 19 / 1 / 4 | 93.07% | 91.72% |
| One shared coordinate | +858.34 [+832.79, +883.90] | +866.91 [+856.54, +877.29] | 0 / 0 / 24 | 0.00% | 93.49% |
| Disjoint triple | +876.81 [+850.52, +903.09] | +881.10 [+864.73, +897.47] | 0 / 0 / 24 | 0.00% | 92.27% |
| Added pair | -113.01 [-157.58, -68.45] | -118.31 [-161.48, -75.15] | 18 / 0 / 6 | 0.00% | 0.00% |
| Stationary | -103.31 [-146.82, -59.79] | -105.81 [-149.18, -62.44] | 17 / 1 / 6 | 89.51% | 45.99% |

| Changed-phase service | Reached, parent / flat | Median first lag in blocks among hits, parent / flat | Last issue exact, parent / flat | False-term cases, parent / flat |
| --- | ---: | ---: | ---: | ---: |
| Shared pair | 24 / 24 | 7 / 10 | 24 / 24 | 9152 / 12672 |
| One shared coordinate | 0 / 24 | — / 7.5 | 0 / 24 | 10752 / 8960 |
| Disjoint triple | 0 / 24 | — / 10 | 0 / 24 | 28096 / 11456 |
| Added pair | 0 / 0 | — / — | 0 / 0 | 19328 / 138368 |
| Stationary | 24 / 19 | 0 / 0 | 22 / 7 | 25792 / 132736 |

## 1-block release

| Policy | Shared pair | One shared coordinate | Disjoint triple | Added pair | Stationary |
| --- | ---: | ---: | ---: | ---: | ---: |
| Base q | 8,125.35 | 8,123.19 | 8,120.02 | 8,122.98 | 8,004.69 |
| Fixed warm anchor | 7,182.07 | 7,182.87 | 7,176.53 | 7,173.28 | 6,766.41 |
| Two fixed warm pairs | 7,279.66 | 7,280.25 | 7,269.89 | 7,270.89 | 6,864.18 |
| Fixed warm child | 7,203.12 | 7,204.42 | 7,197.34 | 7,194.57 | 6,787.07 |
| Fixed warm flat triple | 7,364.93 | 7,357.81 | 7,393.46 | 7,350.06 | 6,941.90 |
| Immediate flat | 6,359.56 | 6,371.08 | 6,358.01 | 7,454.40 | 7,045.55 |
| Served parent | 6,308.76 | 7,213.28 | 7,212.94 | 7,199.81 | 6,791.50 |
| Flat triples | 6,314.32 | 6,322.92 | 6,310.63 | 7,356.42 | 6,950.73 |
| Shifted parent | 7,176.76 | 7,220.28 | 7,211.86 | 7,206.41 | 6,785.66 |
| Ranked generator | 6,308.76 | 7,213.28 | 7,212.94 | 7,199.81 | 6,791.50 |
| Pair residual | 7,325.76 | 7,380.15 | 7,336.20 | 6,308.76 | 6,953.16 |
| Named-term gate | 6,305.33 | 6,314.03 | 6,302.65 | 6,299.12 | 6,766.41 |
| Bayes forecast | 6,282.69 | 6,293.72 | 6,281.92 | 6,277.75 | 6,766.41 |

| Served parent minus flat | Full observed nats [95%] | Full expected nats [95%] | Lower / tied / higher | Changed exact, parent | Changed exact, flat |
| --- | ---: | ---: | ---: | ---: | ---: |
| Shared pair | -5.56 [-10.99, -0.14] | -6.23 [-11.70, -0.76] | 16 / 5 / 3 | 94.66% | 94.77% |
| One shared coordinate | +890.36 [+867.86, +912.87] | +899.07 [+889.43, +908.72] | 0 / 0 / 24 | 0.00% | 95.00% |
| Disjoint triple | +902.32 [+879.45, +925.19] | +910.07 [+894.72, +925.42] | 0 / 0 / 24 | 0.00% | 95.94% |
| Added pair | -156.60 [-191.20, -122.00] | -155.61 [-188.35, -122.87] | 23 / 0 / 1 | 0.00% | 0.00% |
| Stationary | -159.23 [-187.42, -131.04] | -162.19 [-192.44, -131.93] | 22 / 1 / 1 | 90.62% | 22.92% |

| Changed-phase service | Reached, parent / flat | Median first lag in blocks among hits, parent / flat | Last issue exact, parent / flat | False-term cases, parent / flat |
| --- | ---: | ---: | ---: | ---: |
| Shared pair | 24 / 24 | 6 / 6 | 24 / 24 | 9152 / 8960 |
| One shared coordinate | 0 / 24 | — / 6 | 0 / 24 | 29056 / 8832 |
| Disjoint triple | 0 / 24 | — / 5.5 | 0 / 24 | 35840 / 6208 |
| Added pair | 0 / 0 | — / — | 0 / 0 | 25280 / 186176 |
| Stationary | 24 / 17 | 0 / 0 | 21 / 2 | 23040 / 189440 |

An approximate 95% interval uses the paired seed mean ± 1.96 sample standard errors. The three counts use an absolute tie tolerance of 10⁻⁸ nats. Censored streams contribute every case to losses, exact-service fractions and false-term exposure. Each changed-phase denominator is 245,760 cases. The named gate knows the physical residual and learns its coefficient using the same release process. The Bayes forecast knows the entire law.

[All seed scores](seed_scores.csv) · [All seed and clock differences](seed_contrasts.csv) · [All paired intervals](paired_intervals.csv) · [Service episodes and misses](seed_service.csv) · [Nominations and later service](review_service.csv)
