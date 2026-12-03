# Controlled scores and time to service

All scores are cumulative nats per seed over 192 blocks (12,288 valid cases). Each law uses the same 24 seeds. Intervals use the paired mean difference ± 1.96 seed standard errors. Conditional expected loss averages over the possible labels given the actual issued inputs and model history.

## Delayed release

### Observed loss

| Arm | Add −CD | Replace with −CD | Reverse AB | Remove AB | Keep +AB |
| --- | --- | --- | --- | --- | --- |
| base | 8128.39 | 8009.99 | 8007.86 | 7768.31 | 8008.23 |
| warm_anchor | 7169.34 | 8894.89 | 11014.22 | 8640.88 | 6759.89 |
| warm_two | 7252.97 | 8984.24 | 11060.55 | 8684.88 | 6802.69 |
| immediate | 6308.46 | 7740.94 | 11221.13 | 8783.55 | 6816.12 |
| bank | 6903.39 | 8270.57 | 10882.71 | 8583.37 | 6761.49 |
| single | 7175.54 | 6868.23 | 6945.88 | 7615.02 | 6759.89 |
| protected | 6316.20 | 7753.07 | 11151.94 | 8675.69 | 6767.10 |

| Protected minus | Add −CD | Replace with −CD | Reverse AB | Remove AB | Keep +AB |
| --- | --- | --- | --- | --- | --- |
| base | -1812.18 [-1837.54, -1786.83] | -256.92 [-284.66, -229.18] | +3144.09 [+3116.45, +3171.72] | +907.38 [+879.23, +935.53] | -1241.13 [-1261.90, -1220.35] |
| warm_anchor | -853.13 [-874.35, -831.92] | -1141.83 [-1165.32, -1118.33] | +137.72 [+119.80, +155.64] | +34.81 [+23.25, +46.36] | +7.22 [+1.52, +12.92] |
| warm_two | -936.77 [-1042.22, -831.32] | -1231.17 [-1344.83, -1117.52] | +91.40 [+48.07, +134.72] | -9.18 [-50.86, +32.49] | -35.59 [-75.56, +4.38] |
| immediate | +7.74 [+4.44, +11.04] | +12.12 [+8.23, +16.01] | -69.18 [-90.15, -48.22] | -107.86 [-120.23, -95.49] | -49.01 [-57.38, -40.65] |
| bank | -587.19 [-590.98, -583.39] | -517.50 [-522.68, -512.32] | +269.23 [+251.46, +287.01] | +92.33 [+80.66, +103.99] | +5.61 [-0.32, +11.55] |
| single | -859.34 [-873.79, -844.89] | +884.83 [+865.56, +904.10] | +4206.07 [+4164.65, +4247.49] | +1060.67 [+1033.94, +1087.39] | +7.22 [+1.52, +12.92] |

### Conditional expected loss

| Arm | Add −CD | Replace with −CD | Reverse AB | Remove AB | Keep +AB |
| --- | --- | --- | --- | --- | --- |
| base | 8128.63 | 8014.10 | 8014.78 | 7772.59 | 8012.09 |
| warm_anchor | 7182.05 | 8901.16 | 11023.47 | 8657.06 | 6772.91 |
| warm_two | 7268.13 | 8992.87 | 11069.65 | 8703.94 | 6820.22 |
| immediate | 6318.38 | 7750.03 | 11236.54 | 8805.77 | 6829.08 |
| bank | 6916.62 | 8276.70 | 10891.70 | 8599.05 | 6774.15 |
| single | 7184.09 | 6880.74 | 6960.22 | 7625.00 | 6772.91 |
| protected | 6325.78 | 7764.36 | 11159.67 | 8695.33 | 6779.51 |

| Protected minus | Add −CD | Replace with −CD | Reverse AB | Remove AB | Keep +AB |
| --- | --- | --- | --- | --- | --- |
| base | -1802.85 [-1810.66, -1795.05] | -249.74 [-254.06, -245.42] | +3144.89 [+3128.13, +3161.65] | +922.73 [+910.40, +935.06] | -1232.58 [-1237.86, -1227.30] |
| warm_anchor | -856.28 [-859.93, -852.62] | -1136.81 [-1145.57, -1128.04] | +136.20 [+119.46, +152.93] | +38.27 [+25.79, +50.75] | +6.59 [+1.21, +11.98] |
| warm_two | -942.35 [-1044.54, -840.16] | -1228.51 [-1342.01, -1115.02] | +90.02 [+47.51, +132.54] | -8.61 [-50.71, +33.49] | -40.72 [-84.54, +3.11] |
| immediate | +7.40 [+4.77, +10.02] | +14.32 [+10.73, +17.92] | -76.87 [-93.55, -60.18] | -110.44 [-122.01, -98.88] | -49.57 [-56.95, -42.20] |
| bank | -590.84 [-605.36, -576.32] | -512.34 [-526.98, -497.71] | +267.97 [+251.15, +284.79] | +96.28 [+83.81, +108.76] | +5.36 [-0.02, +10.74] |
| single | -858.31 [-861.89, -854.73] | +883.61 [+876.64, +890.59] | +4199.45 [+4182.09, +4216.80] | +1070.32 [+1058.13, +1082.52] | +6.59 [+1.21, +11.98] |

### Exact post-change law in service

| Law | Arm | Reached / 24 | Censored | Median lag among hits | Exact blocks / 3,840 | Exact at end / 24 |
| --- | --- | --- | --- | --- | --- | --- |
| Add −CD | base | 0 | 24 | — | 0 | 0 |
| Add −CD | warm_anchor | 0 | 24 | — | 0 | 0 |
| Add −CD | warm_two | 0 | 24 | — | 0 | 0 |
| Add −CD | immediate | 24 | 0 | 10.0 | 3591 | 24 |
| Add −CD | single | 0 | 24 | — | 0 | 0 |
| Add −CD | protected | 24 | 0 | 15.5 | 3461 | 24 |
| Replace with −CD | base | 0 | 24 | — | 0 | 0 |
| Replace with −CD | warm_anchor | 0 | 24 | — | 0 | 0 |
| Replace with −CD | warm_two | 0 | 24 | — | 0 | 0 |
| Replace with −CD | immediate | 0 | 24 | — | 0 | 0 |
| Replace with −CD | single | 24 | 0 | 14.0 | 3459 | 24 |
| Replace with −CD | protected | 0 | 24 | — | 0 | 0 |
| Reverse AB | base | 0 | 24 | — | 0 | 0 |
| Reverse AB | warm_anchor | 0 | 24 | — | 0 | 0 |
| Reverse AB | warm_two | 0 | 24 | — | 0 | 0 |
| Reverse AB | immediate | 0 | 24 | — | 0 | 0 |
| Reverse AB | single | 24 | 0 | 19.0 | 3337 | 24 |
| Reverse AB | protected | 0 | 24 | — | 0 | 0 |
| Remove AB | base | 24 | 0 | 0.0 | 3840 | 24 |
| Remove AB | warm_anchor | 0 | 24 | — | 0 | 0 |
| Remove AB | warm_two | 0 | 24 | — | 0 | 0 |
| Remove AB | immediate | 0 | 24 | — | 0 | 0 |
| Remove AB | single | 24 | 0 | 15.0 | 3418 | 24 |
| Remove AB | protected | 0 | 24 | — | 0 | 0 |
| Keep +AB | base | 0 | 24 | — | 0 | 0 |
| Keep +AB | warm_anchor | 24 | 0 | 0.0 | 3840 | 24 |
| Keep +AB | warm_two | 20 | 4 | 0.0 | 3200 | 20 |
| Keep +AB | immediate | 24 | 0 | 0.0 | 3061 | 19 |
| Keep +AB | single | 24 | 0 | 0.0 | 3840 | 24 |
| Keep +AB | protected | 24 | 0 | 0.0 | 3733 | 24 |

## Prompt release

### Observed loss

| Arm | Add −CD | Replace with −CD | Reverse AB | Remove AB | Keep +AB |
| --- | --- | --- | --- | --- | --- |
| base | 8128.39 | 8009.99 | 8007.86 | 7768.31 | 8008.23 |
| warm_anchor | 7169.34 | 8894.89 | 11014.22 | 8640.88 | 6759.89 |
| warm_two | 7237.20 | 8960.59 | 11080.94 | 8708.97 | 6825.39 |
| immediate | 6302.58 | 7733.97 | 11233.69 | 8786.41 | 6814.87 |
| bank | 6899.63 | 8264.65 | 10882.74 | 8583.36 | 6761.49 |
| single | 7174.09 | 6836.44 | 6885.11 | 7599.57 | 6759.89 |
| protected | 6302.80 | 7734.81 | 11170.66 | 8680.23 | 6764.14 |

| Protected minus | Add −CD | Replace with −CD | Reverse AB | Remove AB | Keep +AB |
| --- | --- | --- | --- | --- | --- |
| base | -1825.59 [-1850.13, -1801.05] | -275.18 [-302.51, -247.84] | +3162.80 [+3135.33, +3190.27] | +911.92 [+886.71, +937.12] | -1244.09 [-1264.43, -1223.76] |
| warm_anchor | -866.54 [-887.56, -845.52] | -1160.08 [-1183.39, -1136.77] | +156.43 [+139.27, +173.60] | +39.34 [+31.08, +47.60] | +4.25 [+1.68, +6.82] |
| warm_two | -934.40 [-986.49, -882.31] | -1225.78 [-1276.00, -1175.55] | +89.72 [+31.86, +147.59] | -28.75 [-76.49, +18.99] | -61.26 [-107.91, -14.60] |
| immediate | +0.22 [-2.16, +2.60] | +0.84 [-1.25, +2.93] | -63.04 [-82.52, -43.55] | -106.18 [-116.77, -95.60] | -50.73 [-56.21, -45.25] |
| bank | -596.83 [-599.59, -594.07] | -529.84 [-533.08, -526.60] | +287.92 [+270.73, +305.12] | +96.87 [+88.65, +105.09] | +2.65 [-0.34, +5.63] |
| single | -871.29 [-887.66, -854.93] | +898.37 [+881.17, +915.58] | +4285.55 [+4242.89, +4328.21] | +1080.66 [+1059.01, +1102.31] | +4.25 [+1.68, +6.82] |

### Conditional expected loss

| Arm | Add −CD | Replace with −CD | Reverse AB | Remove AB | Keep +AB |
| --- | --- | --- | --- | --- | --- |
| base | 8128.63 | 8014.10 | 8014.78 | 7772.59 | 8012.09 |
| warm_anchor | 7182.05 | 8901.16 | 11023.47 | 8657.06 | 6772.91 |
| warm_two | 7252.88 | 8971.44 | 11092.60 | 8727.10 | 6843.83 |
| immediate | 6312.66 | 7743.04 | 11242.97 | 8806.06 | 6829.15 |
| bank | 6912.75 | 8270.73 | 10891.70 | 8599.04 | 6774.14 |
| single | 7182.94 | 6848.62 | 6899.82 | 7608.54 | 6772.91 |
| protected | 6312.99 | 7744.69 | 11182.99 | 8698.32 | 6776.28 |

| Protected minus | Add −CD | Replace with −CD | Reverse AB | Remove AB | Keep +AB |
| --- | --- | --- | --- | --- | --- |
| base | -1815.65 [-1822.64, -1808.65] | -269.41 [-272.81, -266.01] | +3168.21 [+3151.32, +3185.10] | +925.73 [+916.92, +934.54] | -1235.81 [-1238.10, -1233.52] |
| warm_anchor | -869.07 [-872.23, -865.91] | -1156.48 [-1163.98, -1148.97] | +159.52 [+142.53, +176.51] | +41.27 [+32.36, +50.17] | +3.37 [+1.06, +5.68] |
| warm_two | -939.89 [-989.52, -890.26] | -1226.75 [-1278.06, -1175.44] | +90.39 [+33.09, +147.69] | -28.78 [-77.53, +19.97] | -67.55 [-117.72, -17.38] |
| immediate | +0.32 [-1.79, +2.44] | +1.65 [-0.47, +3.77] | -59.98 [-77.76, -42.20] | -107.74 [-115.80, -99.68] | -52.87 [-58.41, -47.34] |
| bank | -599.77 [-614.19, -585.35] | -526.04 [-540.17, -511.90] | +291.29 [+274.23, +308.34] | +99.29 [+90.36, +108.21] | +2.13 [-0.18, +4.45] |
| single | -869.96 [-873.36, -866.55] | +896.07 [+891.31, +900.83] | +4283.17 [+4264.92, +4301.41] | +1089.79 [+1080.60, +1098.97] | +3.37 [+1.06, +5.68] |

### Exact post-change law in service

| Law | Arm | Reached / 24 | Censored | Median lag among hits | Exact blocks / 3,840 | Exact at end / 24 |
| --- | --- | --- | --- | --- | --- | --- |
| Add −CD | base | 0 | 24 | — | 0 | 0 |
| Add −CD | warm_anchor | 0 | 24 | — | 0 | 0 |
| Add −CD | warm_two | 0 | 24 | — | 0 | 0 |
| Add −CD | immediate | 24 | 0 | 9.0 | 3615 | 24 |
| Add −CD | single | 0 | 24 | — | 0 | 0 |
| Add −CD | protected | 24 | 0 | 12.0 | 3539 | 24 |
| Replace with −CD | base | 0 | 24 | — | 0 | 0 |
| Replace with −CD | warm_anchor | 0 | 24 | — | 0 | 0 |
| Replace with −CD | warm_two | 0 | 24 | — | 0 | 0 |
| Replace with −CD | immediate | 0 | 24 | — | 0 | 0 |
| Replace with −CD | single | 24 | 0 | 11.5 | 3534 | 24 |
| Replace with −CD | protected | 0 | 24 | — | 0 | 0 |
| Reverse AB | base | 0 | 24 | — | 0 | 0 |
| Reverse AB | warm_anchor | 0 | 24 | — | 0 | 0 |
| Reverse AB | warm_two | 0 | 24 | — | 0 | 0 |
| Reverse AB | immediate | 0 | 24 | — | 0 | 0 |
| Reverse AB | single | 24 | 0 | 16.0 | 3452 | 24 |
| Reverse AB | protected | 0 | 24 | — | 0 | 0 |
| Remove AB | base | 24 | 0 | 0.0 | 3840 | 24 |
| Remove AB | warm_anchor | 0 | 24 | — | 0 | 0 |
| Remove AB | warm_two | 0 | 24 | — | 0 | 0 |
| Remove AB | immediate | 0 | 24 | — | 0 | 0 |
| Remove AB | single | 24 | 0 | 12.0 | 3493 | 24 |
| Remove AB | protected | 0 | 24 | — | 0 | 0 |
| Keep +AB | base | 0 | 24 | — | 0 | 0 |
| Keep +AB | warm_anchor | 24 | 0 | 0.0 | 3840 | 24 |
| Keep +AB | warm_two | 18 | 6 | 0.0 | 2880 | 18 |
| Keep +AB | immediate | 24 | 0 | 0.0 | 3062 | 18 |
| Keep +AB | single | 24 | 0 | 0.0 | 3840 | 24 |
| Keep +AB | protected | 24 | 0 | 0.0 | 3793 | 24 |

Term IDs preserve the original full dictionary. Structural recovery requires exactly the signed coefficients of the changed law. Recovery of an empty law requires serving the uncorrected base alone. Lag zero denotes service on the first changed issue. Censored seeds retain all their exposure. The bank serves a mixture on every scored issue and its predictive loss appears alongside all other policies. The structural table covers policies with a discrete served path.
