# Paired full-window comparisons and exact staged recovery

Each reported loss is cumulative nats per seed over 192 scored blocks, including all 12,288 cases. Each law uses 24 paired seeds. Intervals are the paired mean difference ± 1.96 seed standard errors. Conditional expected loss uses the issued probabilities and known current law on the observed inputs and training history.

## Two-block delay

### Observed loss

| Policy | Retire original | Retire newer | Both persist | Replace immediately | Keep original |
| --- | --- | --- | --- | --- | --- |
| base | 8067.07 | 8066.71 | 8142.62 | 8015.95 | 8016.14 |
| warm_anchor | 8220.96 | 6941.88 | 7192.34 | 8893.80 | 6766.57 |
| warm_two | 8329.38 | 7053.23 | 7298.26 | 8999.22 | 6876.56 |
| immediate | 6809.18 | 6812.95 | 6376.01 | 7098.43 | 7060.22 |
| mixture | 6852.55 | 6759.62 | 6549.91 | 7062.76 | 6802.76 |
| mutable_one | 6967.09 | 6974.90 | 7188.99 | 6852.27 | 6767.32 |
| protected_two | 7191.96 | 6785.34 | 6333.59 | 7752.99 | 6916.21 |
| mutable_two | 6796.82 | 6785.34 | 6334.45 | 7013.47 | 6917.09 |

| Mutable two minus | Retire original | Retire newer | Both persist | Replace immediately | Keep original |
| --- | --- | --- | --- | --- | --- |
| base | -1270.25 [-1291.97, -1248.52] | -1281.37 [-1305.92, -1256.81] | -1808.16 [-1829.10, -1787.22] | -1002.48 [-1049.65, -955.32] | -1099.05 [-1143.53, -1054.57] |
| warm_anchor | -1424.13 [-1446.09, -1402.18] | -156.55 [-171.83, -141.26] | -857.88 [-874.22, -841.54] | -1880.33 [-1933.01, -1827.65] | +150.52 [+110.12, +190.92] |
| warm_two | -1532.56 [-1594.17, -1470.95] | -267.89 [-329.06, -206.71] | -963.81 [-1018.15, -909.47] | -1985.75 [-2048.76, -1922.75] | +40.53 [-28.24, +109.31] |
| immediate | -12.36 [-23.42, -1.31] | -27.61 [-43.05, -12.17] | -41.55 [-50.08, -33.03] | -84.97 [-134.58, -35.35] | -143.13 [-184.97, -101.28] |
| mixture | -55.73 [-67.10, -44.37] | +25.72 [+15.98, +35.46] | -215.46 [-224.74, -206.18] | -49.29 [-93.82, -4.76] | +114.33 [+83.92, +144.74] |
| mutable_one | -170.26 [-189.37, -151.16] | -189.57 [-209.26, -169.87] | -854.54 [-870.76, -838.31] | +161.20 [+116.71, +205.69] | +149.77 [+109.49, +190.04] |
| protected_two | -395.14 [-409.91, -380.36] | +0.00 [+0.00, +0.00] | +0.87 [-0.37, +2.10] | -739.52 [-784.85, -694.20] | +0.88 [-1.62, +3.37] |

### Conditional expected loss

| Policy | Retire original | Retire newer | Both persist | Replace immediately | Keep original |
| --- | --- | --- | --- | --- | --- |
| base | 8061.87 | 8059.59 | 8131.27 | 8014.43 | 8014.92 |
| warm_anchor | 8210.34 | 6936.58 | 7179.40 | 8895.74 | 6775.28 |
| warm_two | 8316.81 | 7041.85 | 7285.40 | 9000.67 | 6881.61 |
| immediate | 6808.43 | 6806.15 | 6367.35 | 7105.64 | 7061.72 |
| mixture | 6848.51 | 6753.91 | 6543.79 | 7068.34 | 6813.47 |
| mutable_one | 6963.13 | 6965.18 | 7181.81 | 6856.15 | 6776.32 |
| protected_two | 7187.20 | 6782.56 | 6327.87 | 7760.85 | 6928.93 |
| mutable_two | 6788.99 | 6782.56 | 6328.43 | 7016.36 | 6928.93 |

| Mutable two minus | Retire original | Retire newer | Both persist | Replace immediately | Keep original |
| --- | --- | --- | --- | --- | --- |
| base | -1272.89 [-1282.28, -1263.49] | -1277.03 [-1288.05, -1266.01] | -1802.83 [-1811.61, -1794.06] | -998.07 [-1042.03, -954.11] | -1086.00 [-1125.96, -1046.04] |
| warm_anchor | -1421.36 [-1432.41, -1410.31] | -154.02 [-164.27, -143.77] | -850.97 [-859.60, -842.33] | -1879.38 [-1927.04, -1831.72] | +153.65 [+114.03, +193.27] |
| warm_two | -1527.82 [-1585.93, -1469.72] | -259.29 [-316.41, -202.17] | -956.97 [-1012.59, -901.34] | -1984.31 [-2042.82, -1925.79] | +47.32 [-17.44, +112.08] |
| immediate | -19.44 [-27.37, -11.51] | -23.59 [-33.48, -13.71] | -38.91 [-46.26, -31.57] | -89.28 [-134.13, -44.42] | -132.79 [-172.28, -93.30] |
| mixture | -59.53 [-68.57, -50.48] | +28.65 [+21.34, +35.96] | -215.35 [-221.57, -209.14] | -51.98 [-96.22, -7.74] | +115.46 [+85.67, +145.25] |
| mutable_one | -174.15 [-189.29, -159.01] | -182.62 [-196.03, -169.21] | -853.38 [-862.27, -844.48] | +160.21 [+115.82, +204.60] | +152.61 [+113.17, +192.04] |
| protected_two | -398.21 [-401.03, -395.39] | +0.00 [+0.00, +0.00] | +0.56 [-0.21, +1.34] | -744.49 [-786.95, -702.02] | -0.00 [-0.02, +0.02] |

| Law | Arm | Exact middle / 24 | Median lag if reached | Exact final / 24 | Median lag if reached | Exact in sequence / 24 | Direct middle-to-final edit / 24 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Retire original | base | 0 | — | 0 | — | 0 | 0 |
| Retire original | warm_anchor | 0 | — | 0 | — | 0 | 0 |
| Retire original | warm_two | 0 | — | 0 | — | 0 | 0 |
| Retire original | immediate | 24 | 4.5 | 6 | 44.5 | 6 | 0 |
| Retire original | mixture | 0 | — | 0 | — | 0 | — |
| Retire original | mutable_one | 0 | — | 24 | 0.0 | 0 | 0 |
| Retire original | protected_two | 24 | 10.0 | 0 | — | 0 | 0 |
| Retire original | mutable_two | 24 | 10.0 | 1 | 44.0 | 1 | 0 |
| Retire newer | base | 0 | — | 0 | — | 0 | 0 |
| Retire newer | warm_anchor | 0 | — | 24 | 0.0 | 0 | 0 |
| Retire newer | warm_two | 0 | — | 15 | 0.0 | 0 | 0 |
| Retire newer | immediate | 24 | 4.5 | 12 | 30.5 | 12 | 0 |
| Retire newer | mixture | 0 | — | 2 | 52.5 | 0 | — |
| Retire newer | mutable_one | 0 | — | 24 | 2.0 | 0 | 0 |
| Retire newer | protected_two | 24 | 10.0 | 2 | 52.5 | 2 | 0 |
| Retire newer | mutable_two | 24 | 10.0 | 2 | 52.5 | 2 | 0 |
| Both persist | base | 0 | — | 0 | — | 0 | 0 |
| Both persist | warm_anchor | 0 | — | 0 | — | 0 | 0 |
| Both persist | warm_two | 0 | — | 0 | — | 0 | 0 |
| Both persist | immediate | 24 | 4.5 | 24 | 0.0 | 24 | 0 |
| Both persist | mixture | 0 | — | 0 | — | 0 | — |
| Both persist | mutable_one | 0 | — | 0 | — | 0 | 0 |
| Both persist | protected_two | 24 | 10.0 | 24 | 0.0 | 24 | 0 |
| Both persist | mutable_two | 24 | 10.0 | 24 | 0.0 | 24 | 0 |
| Replace immediately | base | 0 | — | 0 | — | 0 | 0 |
| Replace immediately | warm_anchor | 0 | — | 0 | — | 0 | 0 |
| Replace immediately | warm_two | 0 | — | 0 | — | 0 | 0 |
| Replace immediately | immediate | 4 | 18.0 | 6 | 37.5 | 2 | 0 |
| Replace immediately | mixture | 0 | — | 0 | — | 0 | — |
| Replace immediately | mutable_one | 24 | 7.0 | 24 | 0.0 | 24 | 0 |
| Replace immediately | protected_two | 0 | — | 0 | — | 0 | 0 |
| Replace immediately | mutable_two | 12 | 10.0 | 10 | 0.0 | 10 | 0 |
| Keep original | base | 0 | — | 0 | — | 0 | 0 |
| Keep original | warm_anchor | 24 | 0.0 | 24 | 0.0 | 24 | 0 |
| Keep original | warm_two | 15 | 0.0 | 15 | 0.0 | 15 | 0 |
| Keep original | immediate | 4 | 33.5 | 12 | 30.5 | 1 | 0 |
| Keep original | mixture | 18 | 0.0 | 8 | 0.0 | 8 | — |
| Keep original | mutable_one | 24 | 0.0 | 24 | 0.0 | 24 | 0 |
| Keep original | protected_two | 18 | 0.0 | 8 | 0.0 | 8 | 0 |
| Keep original | mutable_two | 18 | 0.0 | 8 | 0.0 | 8 | 0 |

## One-block delay

### Observed loss

| Policy | Retire original | Retire newer | Both persist | Replace immediately | Keep original |
| --- | --- | --- | --- | --- | --- |
| base | 8067.07 | 8066.71 | 8142.62 | 8015.95 | 8016.14 |
| warm_anchor | 8220.96 | 6941.88 | 7192.34 | 8893.80 | 6766.57 |
| warm_two | 8315.72 | 7038.37 | 7283.24 | 8986.68 | 6861.91 |
| immediate | 6800.09 | 6802.04 | 6366.18 | 7084.33 | 7057.40 |
| mixture | 6830.91 | 6733.96 | 6533.97 | 7030.92 | 6802.73 |
| mutable_one | 6950.10 | 6955.06 | 7183.01 | 6816.10 | 6767.69 |
| protected_two | 7171.73 | 6748.62 | 6313.84 | 7730.41 | 6908.15 |
| mutable_two | 6761.91 | 6748.83 | 6314.67 | 7019.26 | 6908.36 |

| Mutable two minus | Retire original | Retire newer | Both persist | Replace immediately | Keep original |
| --- | --- | --- | --- | --- | --- |
| base | -1305.16 [-1326.85, -1283.46] | -1317.87 [-1351.93, -1283.81] | -1827.95 [-1848.64, -1807.26] | -996.69 [-1028.08, -965.30] | -1107.78 [-1148.65, -1066.90] |
| warm_anchor | -1459.04 [-1482.54, -1435.55] | -193.05 [-215.44, -170.65] | -877.67 [-894.14, -861.20] | -1874.53 [-1909.72, -1839.34] | +141.79 [+103.58, +180.01] |
| warm_two | -1553.80 [-1608.64, -1498.97] | -289.54 [-345.82, -233.26] | -968.58 [-1018.59, -918.56] | -1967.42 [-2028.51, -1906.32] | +46.45 [-13.90, +106.80] |
| immediate | -38.18 [-50.05, -26.31] | -53.21 [-73.39, -33.03] | -51.52 [-59.07, -43.97] | -65.07 [-94.98, -35.15] | -149.04 [-189.10, -108.98] |
| mixture | -68.99 [-78.39, -59.60] | +14.87 [+0.24, +29.50] | -219.30 [-226.25, -212.35] | -11.65 [-38.42, +15.11] | +105.63 [+77.17, +134.09] |
| mutable_one | -188.19 [-200.46, -175.92] | -206.23 [-229.22, -183.23] | -868.35 [-881.61, -855.08] | +203.16 [+175.93, +230.39] | +140.67 [+102.56, +178.78] |
| protected_two | -409.81 [-424.78, -394.84] | +0.21 [-0.21, +0.63] | +0.82 [-0.31, +1.96] | -711.15 [-740.27, -682.02] | +0.21 [-0.21, +0.63] |

### Conditional expected loss

| Policy | Retire original | Retire newer | Both persist | Replace immediately | Keep original |
| --- | --- | --- | --- | --- | --- |
| base | 8061.87 | 8059.59 | 8131.27 | 8014.43 | 8014.92 |
| warm_anchor | 8210.34 | 6936.58 | 7179.40 | 8895.74 | 6775.28 |
| warm_two | 8304.40 | 7029.79 | 7272.18 | 8989.07 | 6869.82 |
| immediate | 6796.86 | 6794.24 | 6359.65 | 7090.96 | 7061.52 |
| mixture | 6829.55 | 6728.66 | 6530.87 | 7038.18 | 6809.76 |
| mutable_one | 6952.54 | 6952.47 | 7182.46 | 6821.84 | 6776.57 |
| protected_two | 7166.51 | 6739.97 | 6307.84 | 7739.84 | 6913.59 |
| mutable_two | 6759.99 | 6739.97 | 6308.51 | 7027.91 | 6913.59 |

| Mutable two minus | Retire original | Retire newer | Both persist | Replace immediately | Keep original |
| --- | --- | --- | --- | --- | --- |
| base | -1301.88 [-1309.07, -1294.69] | -1319.62 [-1335.23, -1304.01] | -1822.75 [-1830.27, -1815.24] | -986.52 [-1014.26, -958.79] | -1101.33 [-1138.51, -1064.15] |
| warm_anchor | -1450.35 [-1459.49, -1441.21] | -196.61 [-213.41, -179.81] | -870.89 [-877.17, -864.60] | -1867.84 [-1897.84, -1837.84] | +138.31 [+101.30, +175.33] |
| warm_two | -1544.41 [-1600.99, -1487.83] | -289.82 [-342.26, -237.37] | -963.67 [-1017.05, -910.29] | -1961.16 [-2022.72, -1899.60] | +43.77 [-10.96, +98.50] |
| immediate | -36.86 [-41.52, -32.20] | -54.27 [-70.24, -38.30] | -51.14 [-56.21, -46.07] | -63.06 [-91.55, -34.56] | -147.92 [-184.56, -111.28] |
| mixture | -69.56 [-73.72, -65.40] | +11.31 [-0.65, +23.28] | -222.36 [-226.51, -218.21] | -10.27 [-37.55, +17.00] | +103.84 [+76.03, +131.64] |
| mutable_one | -192.55 [-200.34, -184.76] | -212.50 [-229.73, -195.26] | -873.95 [-881.05, -866.84] | +206.07 [+178.87, +233.26] | +137.02 [+100.26, +173.78] |
| protected_two | -406.52 [-408.55, -404.49] | +0.00 [-0.00, +0.00] | +0.68 [-0.25, +1.61] | -711.94 [-738.60, -685.27] | +0.00 [-0.00, +0.00] |

| Law | Arm | Exact middle / 24 | Median lag if reached | Exact final / 24 | Median lag if reached | Exact in sequence / 24 | Direct middle-to-final edit / 24 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Retire original | base | 0 | — | 0 | — | 0 | 0 |
| Retire original | warm_anchor | 0 | — | 0 | — | 0 | 0 |
| Retire original | warm_two | 0 | — | 0 | — | 0 | 0 |
| Retire original | immediate | 24 | 3.5 | 6 | 43.5 | 6 | 0 |
| Retire original | mixture | 0 | — | 0 | — | 0 | — |
| Retire original | mutable_one | 0 | — | 24 | 0.0 | 0 | 0 |
| Retire original | protected_two | 24 | 6.0 | 0 | — | 0 | 0 |
| Retire original | mutable_two | 24 | 6.0 | 1 | 48.0 | 1 | 0 |
| Retire newer | base | 0 | — | 0 | — | 0 | 0 |
| Retire newer | warm_anchor | 0 | — | 24 | 0.0 | 0 | 0 |
| Retire newer | warm_two | 0 | — | 16 | 0.0 | 0 | 0 |
| Retire newer | immediate | 24 | 3.5 | 12 | 29.5 | 12 | 0 |
| Retire newer | mixture | 0 | — | 5 | 27.0 | 0 | — |
| Retire newer | mutable_one | 0 | — | 24 | 1.0 | 0 | 0 |
| Retire newer | protected_two | 24 | 6.0 | 5 | 27.0 | 5 | 0 |
| Retire newer | mutable_two | 24 | 6.0 | 5 | 27.0 | 5 | 0 |
| Both persist | base | 0 | — | 0 | — | 0 | 0 |
| Both persist | warm_anchor | 0 | — | 0 | — | 0 | 0 |
| Both persist | warm_two | 0 | — | 0 | — | 0 | 0 |
| Both persist | immediate | 24 | 3.5 | 24 | 0.0 | 24 | 0 |
| Both persist | mixture | 0 | — | 0 | — | 0 | — |
| Both persist | mutable_one | 0 | — | 0 | — | 0 | 0 |
| Both persist | protected_two | 24 | 6.0 | 24 | 0.0 | 24 | 0 |
| Both persist | mutable_two | 24 | 6.0 | 24 | 0.0 | 24 | 0 |
| Replace immediately | base | 0 | — | 0 | — | 0 | 0 |
| Replace immediately | warm_anchor | 0 | — | 0 | — | 0 | 0 |
| Replace immediately | warm_two | 0 | — | 0 | — | 0 | 0 |
| Replace immediately | immediate | 4 | 17.0 | 6 | 36.5 | 2 | 0 |
| Replace immediately | mixture | 0 | — | 0 | — | 0 | — |
| Replace immediately | mutable_one | 24 | 5.0 | 24 | 0.0 | 24 | 0 |
| Replace immediately | protected_two | 0 | — | 0 | — | 0 | 0 |
| Replace immediately | mutable_two | 7 | 6.0 | 6 | 0.0 | 4 | 0 |
| Keep original | base | 0 | — | 0 | — | 0 | 0 |
| Keep original | warm_anchor | 24 | 0.0 | 24 | 0.0 | 24 | 0 |
| Keep original | warm_two | 16 | 0.0 | 16 | 0.0 | 16 | 0 |
| Keep original | immediate | 4 | 32.5 | 12 | 29.5 | 1 | 0 |
| Keep original | mixture | 17 | 0.0 | 14 | 0.0 | 14 | — |
| Keep original | mutable_one | 24 | 0.0 | 24 | 0.0 | 24 | 0 |
| Keep original | protected_two | 17 | 0.0 | 14 | 0.0 | 14 | 0 |
| Keep original | mutable_two | 17 | 0.0 | 14 | 0.0 | 14 | 0 |

Lag zero denotes exact service on the first issue of a phase. Exact service in sequence requires at least one exact middle-phase issue and at least one exact final-phase issue. A direct edit requires an actual discrete-state change directly from the middle target to the final target in the final phase. A mixture has no discrete edit of its own. Its whole-function recovery requires both member functions to equal truth under the two possible exogenous offsets for each signed input. The signed-pair Gram matrix on all 4,096 inputs is 4,096 times identity. This establishes whole-function equality from equality of coefficients for the discrete models.
