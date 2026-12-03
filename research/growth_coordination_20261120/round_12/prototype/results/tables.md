# Loss, repair and censoring

Each law pairs 24 seed streams. Each seed contributes all 192 scored blocks and 12,288 valid cases. Losses are mean cumulative natural-log loss. Intervals are descriptive paired means ± 1.96 seed standard errors. The issue-state summaries apply only to the two single-correction review policies.

## Delayed release

| Policy | Replace AB with −CD | Reverse AB | Remove AB | Retain AB and add −CD | Keep AB |
| --- | --- | --- | --- | --- | --- |
| base | 8016.52 | 8020.47 | 7778.05 | 8127.24 | 8010.67 |
| warm_fixed | 8894.24 | 11018.69 | 8642.69 | 7161.08 | 6766.85 |
| immediate | 6840.39 | 6901.54 | 7624.68 | 7184.16 | 6767.21 |
| bank | 7584.69 | 7618.87 | 7754.24 | 7610.74 | 7269.12 |
| permanent | 8911.71 | 11036.16 | 8660.16 | 7178.55 | 6784.31 |
| replaceable | 6893.10 | 6977.06 | 7640.09 | 7190.63 | 6784.31 |

| Replaceable minus | Replace AB with −CD | Reverse AB | Remove AB | Retain AB and add −CD | Keep AB |
| --- | --- | --- | --- | --- | --- |
| base | -1123.41 [-1143.43, -1103.40] | -1043.41 [-1056.33, -1030.48] | -137.96 [-144.33, -131.58] | -936.61 [-954.51, -918.71] | -1226.35 [-1240.49, -1212.22] |
| warm_fixed | -2001.14 [-2027.18, -1975.10] | -4041.63 [-4066.57, -4016.69] | -1002.60 [-1017.09, -988.10] | +29.54 [+13.74, +45.34] | +17.47 [+14.58, +20.35] |
| immediate | +52.71 [+45.92, +59.50] | +75.52 [+72.16, +78.89] | +15.41 [+9.61, +21.22] | +6.46 [-5.70, +18.63] | +17.10 [+14.13, +20.08] |
| bank | -691.58 [-699.79, -683.38] | -641.81 [-648.43, -635.18] | -114.15 [-119.80, -108.49] | -420.11 [-435.76, -404.46] | -484.81 [-490.90, -478.71] |
| permanent | -2018.60 [-2045.12, -1992.09] | -4059.09 [-4084.85, -4033.34] | -1020.06 [-1033.82, -1006.30] | +12.08 [-3.30, +27.46] | +0.00 [+0.00, +0.00] |

| Law | Policy | Reached / 24 | Censored | Median blocks if reached | At target at end | Initial or later fills | Swaps | Deletions |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Replace AB with −CD | permanent | 0 | 24 | — | 0 | 24 | 0 | 0 |
| Replace AB with −CD | replaceable | 24 | 0 | 14.0 | 24 | 24 | 71 | 0 |
| Reverse AB | permanent | 0 | 24 | — | 0 | 24 | 0 | 0 |
| Reverse AB | replaceable | 24 | 0 | 18.0 | 24 | 47 | 50 | 23 |
| Remove AB | permanent | 0 | 24 | — | 0 | 24 | 0 | 0 |
| Remove AB | replaceable | 24 | 0 | 14.0 | 24 | 27 | 26 | 27 |
| Retain AB and add −CD | permanent | 0 | 24 | — | 0 | 24 | 0 | 0 |
| Retain AB and add −CD | replaceable | 24 | 0 | 32.0 | 15 | 24 | 175 | 0 |
| Keep AB | permanent | 24 | 0 | 0.0 | 24 | 24 | 0 | 0 |
| Keep AB | replaceable | 24 | 0 | 0.0 | 24 | 24 | 0 | 0 |

## Prompt release

| Policy | Replace AB with −CD | Reverse AB | Remove AB | Retain AB and add −CD | Keep AB |
| --- | --- | --- | --- | --- | --- |
| base | 8016.52 | 8020.47 | 7778.05 | 8127.24 | 8010.67 |
| warm_fixed | 8894.24 | 11018.69 | 8642.69 | 7161.08 | 6766.85 |
| immediate | 6826.82 | 6874.44 | 7618.01 | 7175.84 | 6767.18 |
| bank | 7578.24 | 7610.93 | 7752.84 | 7607.18 | 7264.28 |
| permanent | 8902.82 | 11027.27 | 8651.27 | 7169.67 | 6775.43 |
| replaceable | 6853.00 | 6913.36 | 7616.42 | 7186.57 | 6775.43 |

| Replaceable minus | Replace AB with −CD | Reverse AB | Remove AB | Retain AB and add −CD | Keep AB |
| --- | --- | --- | --- | --- | --- |
| base | -1163.52 [-1184.13, -1142.91] | -1107.11 [-1119.89, -1094.33] | -161.63 [-167.02, -156.24] | -940.66 [-961.39, -919.94] | -1235.24 [-1248.99, -1221.48] |
| warm_fixed | -2041.24 [-2067.59, -2014.89] | -4105.33 [-4130.49, -4080.17] | -1026.27 [-1041.62, -1010.92] | +25.49 [+9.49, +41.49] | +8.58 [+7.22, +9.94] |
| immediate | +26.18 [+24.42, +27.93] | +38.92 [+37.31, +40.53] | -1.59 [-5.06, +1.88] | +10.74 [-2.07, +23.55] | +8.25 [+6.77, +9.72] |
| bank | -725.24 [-731.33, -719.16] | -697.57 [-702.74, -692.41] | -136.42 [-141.02, -131.83] | -420.61 [-436.06, -405.15] | -488.86 [-493.90, -483.81] |
| permanent | -2049.82 [-2076.24, -2023.41] | -4113.91 [-4139.23, -4088.59] | -1034.85 [-1049.87, -1019.84] | +16.91 [+0.85, +32.97] | +0.00 [+0.00, +0.00] |

| Law | Policy | Reached / 24 | Censored | Median blocks if reached | At target at end | Initial or later fills | Swaps | Deletions |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Replace AB with −CD | permanent | 0 | 24 | — | 0 | 24 | 0 | 0 |
| Replace AB with −CD | replaceable | 24 | 0 | 11.5 | 24 | 24 | 72 | 0 |
| Reverse AB | permanent | 0 | 24 | — | 0 | 24 | 0 | 0 |
| Reverse AB | replaceable | 24 | 0 | 16.0 | 24 | 48 | 48 | 24 |
| Remove AB | permanent | 0 | 24 | — | 0 | 24 | 0 | 0 |
| Remove AB | replaceable | 24 | 0 | 11.5 | 24 | 31 | 25 | 31 |
| Retain AB and add −CD | permanent | 0 | 24 | — | 0 | 24 | 0 | 0 |
| Retain AB and add −CD | replaceable | 24 | 0 | 28.5 | 15 | 24 | 233 | 0 |
| Keep AB | permanent | 24 | 0 | 0.0 | 24 | 24 | 0 | 0 |
| Keep AB | replaceable | 24 | 0 | 0.0 | 24 | 24 | 0 | 0 |

The changed target is −CD for either disjoint shift, −AB for reversal, empty for removal and +AB for stationary. In the additive law +AB alone also represents one true component. Joint recovery is impossible with one slot. Reaching empty includes a policy already serving empty at onset. Deletions count only an actual transition from occupied to empty. Terminal approvals produce no installations. The per-seed export gives time, full exposure and right censoring.
