# Paired scores for three-path replacement confirmation

Each reported loss is cumulative nats per seed over 192 scored blocks, including all 12,288 cases. Each law uses 24 paired seeds. Intervals are the paired mean difference ± 1.96 seed standard errors. Conditional expected loss uses the issued probabilities and known current law on the observed inputs and training history.

## Two-block delay

### Observed loss

| Policy | Retire original | Retire newer | Both persist | Replace immediately | Keep original |
| --- | --- | --- | --- | --- | --- |
| base | 8038.27 | 8040.64 | 8105.30 | 7994.60 | 7997.18 |
| warm_anchor | 8213.48 | 6945.18 | 7173.72 | 8905.39 | 6776.51 |
| warm_two | 8283.87 | 7015.61 | 7245.55 | 8974.68 | 6844.34 |
| immediate | 6799.20 | 6808.96 | 6361.80 | 7091.69 | 7062.66 |
| mixture | 6840.72 | 6754.44 | 6529.96 | 7066.89 | 6804.68 |
| mutable_one | 6946.56 | 6964.07 | 7162.29 | 6842.57 | 6776.88 |
| protected_two | 7188.19 | 6788.00 | 6319.07 | 7773.09 | 6889.79 |
| joint | 6777.96 | 6787.75 | 6319.78 | 7011.56 | 6889.48 |
| strict_joint | 6788.51 | 6785.09 | 6323.88 | 7015.50 | 6891.99 |
| separate_no_fallback | 7095.41 | 7094.66 | 6322.86 | 7099.18 | 6892.95 |
| separate | 6656.91 | 6665.55 | 6320.97 | 6878.15 | 6796.12 |

| Separate minus | Retire original | Retire newer | Both persist | Replace immediately | Keep original |
| --- | --- | --- | --- | --- | --- |
| base | -1381.36 [-1401.58, -1361.13] | -1375.09 [-1391.65, -1358.53] | -1784.34 [-1809.56, -1759.11] | -1116.45 [-1138.57, -1094.33] | -1201.06 [-1218.28, -1183.84] |
| warm_anchor | -1556.56 [-1583.28, -1529.85] | -279.63 [-291.87, -267.39] | -852.75 [-871.39, -834.12] | -2027.24 [-2060.98, -1993.51] | +19.61 [+9.72, +29.49] |
| warm_two | -1626.96 [-1682.92, -1570.99] | -350.07 [-401.72, -298.41] | -924.58 [-979.40, -869.77] | -2096.53 [-2155.02, -2038.05] | -48.22 [-95.36, -1.08] |
| immediate | -142.29 [-152.02, -132.55] | -143.42 [-152.55, -134.29] | -40.83 [-48.85, -32.82] | -213.54 [-225.66, -201.42] | -266.54 [-278.02, -255.05] |
| mixture | -183.80 [-196.57, -171.04] | -88.89 [-96.79, -80.99] | -209.00 [-217.98, -200.01] | -188.74 [-204.43, -173.05] | -8.55 [-19.97, +2.86] |
| mutable_one | -289.64 [-307.17, -272.12] | -298.53 [-309.17, -287.89] | -841.33 [-857.39, -825.27] | +35.58 [+26.54, +44.61] | +19.24 [+9.27, +29.21] |
| protected_two | -531.28 [-546.46, -516.10] | -122.45 [-134.50, -110.41] | +1.90 [-4.46, +8.25] | -894.94 [-919.61, -870.27] | -93.67 [-134.34, -53.00] |
| joint | -121.05 [-130.38, -111.72] | -122.21 [-132.79, -111.63] | +1.18 [-4.97, +7.34] | -133.41 [-170.59, -96.23] | -93.36 [-133.98, -52.73] |
| strict_joint | -131.60 [-138.61, -124.58] | -119.55 [-133.10, -105.99] | -2.91 [-6.96, +1.14] | -137.35 [-180.43, -94.27] | -95.87 [-137.28, -54.46] |
| separate_no_fallback | -438.49 [-498.20, -378.79] | -429.11 [-489.88, -368.34] | -1.90 [-8.43, +4.63] | -221.04 [-318.75, -123.32] | -96.83 [-139.41, -54.25] |

### Conditional expected loss

| Policy | Retire original | Retire newer | Both persist | Replace immediately | Keep original |
| --- | --- | --- | --- | --- | --- |
| base | 8058.05 | 8055.01 | 8125.72 | 8013.48 | 8009.76 |
| warm_anchor | 8214.34 | 6937.59 | 7181.73 | 8903.59 | 6770.78 |
| warm_two | 8285.26 | 7009.04 | 7252.84 | 8973.63 | 6841.64 |
| immediate | 6814.95 | 6813.43 | 6373.13 | 7107.38 | 7059.46 |
| mixture | 6846.26 | 6756.06 | 6545.08 | 7066.10 | 6798.80 |
| mutable_one | 6959.62 | 6968.87 | 7184.44 | 6850.82 | 6770.98 |
| protected_two | 7186.21 | 6786.77 | 6328.08 | 7762.51 | 6884.12 |
| joint | 6787.15 | 6787.14 | 6328.99 | 7023.51 | 6883.63 |
| strict_joint | 6790.28 | 6784.50 | 6332.44 | 7018.11 | 6882.47 |
| separate_no_fallback | 7089.85 | 7086.80 | 6331.58 | 7111.61 | 6883.64 |
| separate | 6659.75 | 6661.54 | 6329.55 | 6888.89 | 6790.66 |

| Separate minus | Retire original | Retire newer | Both persist | Replace immediately | Keep original |
| --- | --- | --- | --- | --- | --- |
| base | -1398.30 [-1408.48, -1388.12] | -1393.47 [-1403.72, -1383.22] | -1796.17 [-1807.60, -1784.73] | -1124.59 [-1136.08, -1113.11] | -1219.10 [-1230.50, -1207.71] |
| warm_anchor | -1554.59 [-1565.18, -1543.99] | -276.04 [-285.93, -266.15] | -852.18 [-860.60, -843.75] | -2014.70 [-2027.83, -2001.57] | +19.87 [+8.58, +31.17] |
| warm_two | -1625.51 [-1676.62, -1574.40] | -347.50 [-399.86, -295.14] | -923.29 [-974.53, -872.04] | -2084.75 [-2134.63, -2034.86] | -50.99 [-99.54, -2.43] |
| immediate | -155.20 [-165.12, -145.29] | -151.88 [-162.28, -141.49] | -43.57 [-53.45, -33.70] | -218.49 [-230.69, -206.30] | -268.80 [-280.94, -256.67] |
| mixture | -186.51 [-196.41, -176.60] | -94.52 [-101.53, -87.51] | -215.52 [-220.69, -210.36] | -177.21 [-187.91, -166.51] | -8.15 [-19.33, +3.04] |
| mutable_one | -299.87 [-315.64, -284.10] | -307.32 [-317.02, -297.63] | -854.89 [-862.31, -847.46] | +38.07 [+27.69, +48.45] | +19.67 [+8.33, +31.02] |
| protected_two | -526.45 [-534.00, -518.91] | -125.23 [-135.52, -114.94] | +1.47 [-6.02, +8.97] | -873.62 [-885.79, -861.44] | -93.47 [-133.41, -53.52] |
| joint | -127.39 [-134.49, -120.30] | -125.60 [-135.71, -115.48] | +0.56 [-6.56, +7.68] | -134.62 [-171.31, -97.93] | -92.98 [-132.82, -53.13] |
| strict_joint | -130.52 [-137.11, -123.93] | -122.95 [-135.37, -110.54] | -2.88 [-7.41, +1.64] | -129.22 [-169.61, -88.83] | -91.82 [-131.42, -52.22] |
| separate_no_fallback | -430.10 [-487.65, -372.54] | -425.26 [-485.84, -364.67] | -2.03 [-9.13, +5.07] | -222.72 [-321.02, -124.42] | -92.98 [-132.84, -53.12] |

| Law | Arm | Exact middle / 24 | Median lag if reached | Exact final / 24 | Median lag if reached | Exact in sequence / 24 | Direct middle-to-final edit / 24 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Retire original | base | 0 | — | 0 | — | 0 | 0 |
| Retire original | warm_anchor | 0 | — | 0 | — | 0 | 0 |
| Retire original | warm_two | 0 | — | 0 | — | 0 | 0 |
| Retire original | immediate | 24 | 5.0 | 4 | 27.0 | 4 | 0 |
| Retire original | mixture | 0 | — | 0 | — | 0 | — |
| Retire original | mutable_one | 0 | — | 24 | 0.0 | 0 | 0 |
| Retire original | protected_two | 24 | 8.0 | 0 | — | 0 | 0 |
| Retire original | joint | 24 | 8.0 | 0 | — | 0 | 0 |
| Retire original | strict_joint | 23 | 8.0 | 0 | — | 0 | 0 |
| Retire original | separate_no_fallback | 23 | 8.0 | 0 | — | 0 | 0 |
| Retire original | separate | 23 | 8.0 | 24 | 4.0 | 23 | 23 |
| Retire newer | base | 0 | — | 0 | — | 0 | 0 |
| Retire newer | warm_anchor | 0 | — | 24 | 0.0 | 0 | 0 |
| Retire newer | warm_two | 0 | — | 18 | 0.0 | 0 | 0 |
| Retire newer | immediate | 24 | 5.0 | 8 | 64.0 | 8 | 0 |
| Retire newer | mixture | 0 | — | 0 | — | 0 | — |
| Retire newer | mutable_one | 0 | — | 24 | 2.0 | 0 | 0 |
| Retire newer | protected_two | 24 | 8.0 | 0 | — | 0 | 0 |
| Retire newer | joint | 24 | 8.0 | 0 | — | 0 | 0 |
| Retire newer | strict_joint | 23 | 8.0 | 2 | 49.0 | 2 | 0 |
| Retire newer | separate_no_fallback | 23 | 8.0 | 2 | 90.5 | 2 | 2 |
| Retire newer | separate | 23 | 8.0 | 24 | 5.0 | 23 | 24 |
| Both persist | base | 0 | — | 0 | — | 0 | 0 |
| Both persist | warm_anchor | 0 | — | 0 | — | 0 | 0 |
| Both persist | warm_two | 0 | — | 0 | — | 0 | 0 |
| Both persist | immediate | 24 | 5.0 | 24 | 0.0 | 24 | 0 |
| Both persist | mixture | 0 | — | 0 | — | 0 | — |
| Both persist | mutable_one | 0 | — | 0 | — | 0 | 0 |
| Both persist | protected_two | 24 | 8.0 | 24 | 0.0 | 24 | 0 |
| Both persist | joint | 24 | 8.0 | 24 | 0.0 | 24 | 0 |
| Both persist | strict_joint | 23 | 8.0 | 24 | 0.0 | 23 | 0 |
| Both persist | separate_no_fallback | 23 | 8.0 | 24 | 0.0 | 23 | 0 |
| Both persist | separate | 23 | 8.0 | 24 | 0.0 | 23 | 0 |
| Replace immediately | base | 0 | — | 0 | — | 0 | 0 |
| Replace immediately | warm_anchor | 0 | — | 0 | — | 0 | 0 |
| Replace immediately | warm_two | 0 | — | 0 | — | 0 | 0 |
| Replace immediately | immediate | 6 | 36.0 | 4 | 27.0 | 1 | 0 |
| Replace immediately | mixture | 0 | — | 0 | — | 0 | — |
| Replace immediately | mutable_one | 24 | 7.0 | 24 | 0.0 | 24 | 0 |
| Replace immediately | protected_two | 0 | — | 0 | — | 0 | 0 |
| Replace immediately | joint | 13 | 8.0 | 10 | 0.0 | 10 | 0 |
| Replace immediately | strict_joint | 14 | 10.0 | 12 | 0.0 | 12 | 0 |
| Replace immediately | separate_no_fallback | 14 | 10.0 | 14 | 0.0 | 11 | 0 |
| Replace immediately | separate | 24 | 12.0 | 24 | 0.0 | 24 | 0 |
| Keep original | base | 0 | — | 0 | — | 0 | 0 |
| Keep original | warm_anchor | 24 | 0.0 | 24 | 0.0 | 24 | 0 |
| Keep original | warm_two | 18 | 0.0 | 18 | 0.0 | 18 | 0 |
| Keep original | immediate | 8 | 24.5 | 8 | 64.0 | 3 | 0 |
| Keep original | mixture | 18 | 0.0 | 14 | 0.0 | 14 | — |
| Keep original | mutable_one | 24 | 0.0 | 24 | 0.0 | 24 | 0 |
| Keep original | protected_two | 18 | 0.0 | 14 | 0.0 | 14 | 0 |
| Keep original | joint | 18 | 0.0 | 14 | 0.0 | 14 | 0 |
| Keep original | strict_joint | 19 | 0.0 | 14 | 0.0 | 14 | 0 |
| Keep original | separate_no_fallback | 18 | 0.0 | 14 | 0.0 | 14 | 0 |
| Keep original | separate | 24 | 0.0 | 24 | 0.0 | 24 | 0 |

## One-block delay

### Observed loss

| Policy | Retire original | Retire newer | Both persist | Replace immediately | Keep original |
| --- | --- | --- | --- | --- | --- |
| base | 8038.27 | 8040.64 | 8105.30 | 7994.60 | 7997.18 |
| warm_anchor | 8213.48 | 6945.18 | 7173.72 | 8905.39 | 6776.51 |
| warm_two | 8296.29 | 7028.22 | 7259.94 | 8987.99 | 6857.26 |
| immediate | 6792.85 | 6803.41 | 6353.70 | 7084.56 | 7063.75 |
| mixture | 6827.29 | 6732.97 | 6524.92 | 7039.22 | 6820.80 |
| mutable_one | 6942.62 | 6955.76 | 7174.33 | 6812.27 | 6777.67 |
| protected_two | 7175.48 | 6750.96 | 6307.09 | 7756.02 | 6957.76 |
| joint | 6759.65 | 6750.95 | 6307.09 | 7041.07 | 6957.75 |
| strict_joint | 6760.98 | 6756.32 | 6309.75 | 7042.83 | 6950.82 |
| separate_no_fallback | 6962.04 | 6954.34 | 6309.89 | 7129.58 | 6961.17 |
| separate | 6632.21 | 6637.83 | 6305.07 | 6848.55 | 6803.50 |

| Separate minus | Retire original | Retire newer | Both persist | Replace immediately | Keep original |
| --- | --- | --- | --- | --- | --- |
| base | -1406.06 [-1426.17, -1385.95] | -1402.81 [-1423.74, -1381.88] | -1800.23 [-1825.82, -1774.63] | -1146.05 [-1165.09, -1127.01] | -1193.68 [-1213.22, -1174.15] |
| warm_anchor | -1581.27 [-1606.24, -1556.29] | -307.35 [-320.25, -294.45] | -868.64 [-885.24, -852.05] | -2056.84 [-2083.14, -2030.54] | +26.98 [+19.73, +34.23] |
| warm_two | -1664.08 [-1719.48, -1608.67] | -390.39 [-443.01, -337.76] | -954.87 [-1008.62, -901.12] | -2139.44 [-2197.16, -2081.72] | -53.76 [-106.14, -1.39] |
| immediate | -160.64 [-171.65, -149.63] | -165.58 [-176.22, -154.95] | -48.63 [-55.31, -41.95] | -236.01 [-250.85, -221.17] | -260.25 [-273.54, -246.96] |
| mixture | -195.08 [-205.75, -184.40] | -95.14 [-103.36, -86.92] | -219.84 [-228.62, -211.06] | -190.68 [-201.55, -179.81] | -17.30 [-25.88, -8.72] |
| mutable_one | -310.41 [-323.91, -296.91] | -317.93 [-331.82, -304.04] | -869.25 [-886.85, -851.66] | +36.28 [+27.57, +44.99] | +25.82 [+18.07, +33.57] |
| protected_two | -543.27 [-557.81, -528.73] | -113.14 [-126.14, -100.13] | -2.02 [-6.44, +2.40] | -907.47 [-927.46, -887.49] | -154.26 [-182.27, -126.26] |
| joint | -127.44 [-136.77, -118.12] | -113.12 [-126.13, -100.12] | -2.02 [-6.44, +2.40] | -192.53 [-218.51, -166.54] | -154.25 [-182.24, -126.26] |
| strict_joint | -128.77 [-137.06, -120.47] | -118.49 [-130.66, -106.32] | -4.68 [-9.19, -0.17] | -194.28 [-223.90, -164.65] | -147.32 [-173.46, -121.18] |
| separate_no_fallback | -329.82 [-392.98, -266.67] | -316.51 [-370.22, -262.80] | -4.81 [-9.76, +0.13] | -281.03 [-350.79, -211.27] | -157.67 [-185.51, -129.84] |

### Conditional expected loss

| Policy | Retire original | Retire newer | Both persist | Replace immediately | Keep original |
| --- | --- | --- | --- | --- | --- |
| base | 8058.05 | 8055.01 | 8125.72 | 8013.48 | 8009.76 |
| warm_anchor | 8214.34 | 6937.59 | 7181.73 | 8903.59 | 6770.78 |
| warm_two | 8298.56 | 7021.73 | 7265.78 | 8988.06 | 6853.30 |
| immediate | 6803.93 | 6801.56 | 6366.51 | 7094.12 | 7059.07 |
| mixture | 6831.48 | 6733.22 | 6535.57 | 7038.97 | 6816.39 |
| mutable_one | 6952.45 | 6956.72 | 7186.94 | 6821.09 | 6772.34 |
| protected_two | 7173.68 | 6750.40 | 6315.96 | 7746.09 | 6953.93 |
| joint | 6765.07 | 6750.40 | 6315.96 | 7051.56 | 6953.93 |
| strict_joint | 6769.13 | 6753.36 | 6318.18 | 7053.72 | 6949.24 |
| separate_no_fallback | 6964.88 | 6952.34 | 6319.00 | 7128.61 | 6959.16 |
| separate | 6638.49 | 6634.75 | 6312.85 | 6856.34 | 6795.56 |

| Separate minus | Retire original | Retire newer | Both persist | Replace immediately | Keep original |
| --- | --- | --- | --- | --- | --- |
| base | -1419.56 [-1428.60, -1410.52] | -1420.27 [-1428.28, -1412.25] | -1812.87 [-1821.53, -1804.21] | -1157.14 [-1167.40, -1146.88] | -1214.20 [-1221.60, -1206.80] |
| warm_anchor | -1575.85 [-1583.83, -1567.87] | -302.84 [-308.70, -296.98] | -868.88 [-872.55, -865.21] | -2047.25 [-2058.25, -2036.24] | +24.78 [+16.95, +32.60] |
| warm_two | -1660.07 [-1717.15, -1602.99] | -386.98 [-441.44, -332.52] | -952.93 [-1006.99, -898.86] | -2131.72 [-2186.90, -2076.54] | -57.74 [-111.33, -4.15] |
| immediate | -165.44 [-173.62, -157.27] | -166.81 [-174.78, -158.84] | -53.66 [-59.99, -47.34] | -237.78 [-248.93, -226.63] | -263.51 [-272.18, -254.85] |
| mixture | -192.98 [-200.18, -185.79] | -98.47 [-103.75, -93.19] | -222.72 [-225.49, -219.96] | -182.63 [-192.07, -173.19] | -20.84 [-28.50, -13.17] |
| mutable_one | -313.95 [-322.72, -305.19] | -321.97 [-330.93, -313.02] | -874.09 [-877.97, -870.21] | +35.25 [+26.09, +44.41] | +23.22 [+14.65, +31.80] |
| protected_two | -535.19 [-542.73, -527.65] | -115.65 [-125.53, -105.77] | -3.10 [-7.93, +1.72] | -889.75 [-900.38, -879.12] | -158.38 [-186.08, -130.67] |
| joint | -126.57 [-134.92, -118.23] | -115.65 [-125.53, -105.77] | -3.10 [-7.93, +1.72] | -195.22 [-220.17, -170.27] | -158.37 [-186.08, -130.67] |
| strict_joint | -130.64 [-137.75, -123.53] | -118.62 [-128.79, -108.44] | -5.33 [-9.82, -0.84] | -197.38 [-226.12, -168.64] | -153.68 [-180.45, -126.91] |
| separate_no_fallback | -326.39 [-389.06, -263.71] | -317.60 [-367.95, -267.24] | -6.15 [-10.77, -1.53] | -272.27 [-339.53, -205.00] | -163.61 [-191.75, -135.46] |

| Law | Arm | Exact middle / 24 | Median lag if reached | Exact final / 24 | Median lag if reached | Exact in sequence / 24 | Direct middle-to-final edit / 24 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Retire original | base | 0 | — | 0 | — | 0 | 0 |
| Retire original | warm_anchor | 0 | — | 0 | — | 0 | 0 |
| Retire original | warm_two | 0 | — | 0 | — | 0 | 0 |
| Retire original | immediate | 24 | 4.0 | 4 | 26.0 | 4 | 0 |
| Retire original | mixture | 0 | — | 0 | — | 0 | — |
| Retire original | mutable_one | 0 | — | 24 | 0.0 | 0 | 0 |
| Retire original | protected_two | 24 | 5.5 | 0 | — | 0 | 0 |
| Retire original | joint | 24 | 5.5 | 1 | 6.0 | 1 | 0 |
| Retire original | strict_joint | 24 | 6.0 | 0 | — | 0 | 0 |
| Retire original | separate_no_fallback | 24 | 6.0 | 2 | 30.5 | 2 | 1 |
| Retire original | separate | 24 | 6.0 | 24 | 2.0 | 24 | 24 |
| Retire newer | base | 0 | — | 0 | — | 0 | 0 |
| Retire newer | warm_anchor | 0 | — | 24 | 0.0 | 0 | 0 |
| Retire newer | warm_two | 0 | — | 17 | 0.0 | 0 | 0 |
| Retire newer | immediate | 24 | 4.0 | 8 | 63.0 | 8 | 0 |
| Retire newer | mixture | 0 | — | 5 | 48.0 | 0 | — |
| Retire newer | mutable_one | 0 | — | 24 | 1.5 | 0 | 0 |
| Retire newer | protected_two | 24 | 5.5 | 5 | 48.0 | 5 | 0 |
| Retire newer | joint | 24 | 5.5 | 5 | 48.0 | 5 | 0 |
| Retire newer | strict_joint | 24 | 6.0 | 5 | 48.0 | 5 | 0 |
| Retire newer | separate_no_fallback | 24 | 6.0 | 7 | 54.0 | 7 | 6 |
| Retire newer | separate | 24 | 6.0 | 24 | 3.0 | 24 | 24 |
| Both persist | base | 0 | — | 0 | — | 0 | 0 |
| Both persist | warm_anchor | 0 | — | 0 | — | 0 | 0 |
| Both persist | warm_two | 0 | — | 0 | — | 0 | 0 |
| Both persist | immediate | 24 | 4.0 | 24 | 0.0 | 24 | 0 |
| Both persist | mixture | 0 | — | 0 | — | 0 | — |
| Both persist | mutable_one | 0 | — | 0 | — | 0 | 0 |
| Both persist | protected_two | 24 | 5.5 | 24 | 0.0 | 24 | 0 |
| Both persist | joint | 24 | 5.5 | 24 | 0.0 | 24 | 0 |
| Both persist | strict_joint | 24 | 6.0 | 24 | 0.0 | 24 | 0 |
| Both persist | separate_no_fallback | 24 | 6.0 | 24 | 0.0 | 24 | 0 |
| Both persist | separate | 24 | 6.0 | 24 | 0.0 | 24 | 0 |
| Replace immediately | base | 0 | — | 0 | — | 0 | 0 |
| Replace immediately | warm_anchor | 0 | — | 0 | — | 0 | 0 |
| Replace immediately | warm_two | 0 | — | 0 | — | 0 | 0 |
| Replace immediately | immediate | 6 | 35.0 | 4 | 26.0 | 1 | 0 |
| Replace immediately | mixture | 0 | — | 0 | — | 0 | — |
| Replace immediately | mutable_one | 24 | 5.0 | 24 | 0.0 | 24 | 0 |
| Replace immediately | protected_two | 0 | — | 0 | — | 0 | 0 |
| Replace immediately | joint | 5 | 6.0 | 4 | 0.0 | 3 | 0 |
| Replace immediately | strict_joint | 4 | 6.0 | 5 | 0.0 | 3 | 0 |
| Replace immediately | separate_no_fallback | 12 | 12.5 | 11 | 0.0 | 10 | 0 |
| Replace immediately | separate | 24 | 8.5 | 24 | 0.0 | 24 | 0 |
| Keep original | base | 0 | — | 0 | — | 0 | 0 |
| Keep original | warm_anchor | 24 | 0.0 | 24 | 0.0 | 24 | 0 |
| Keep original | warm_two | 17 | 0.0 | 17 | 0.0 | 17 | 0 |
| Keep original | immediate | 8 | 23.5 | 8 | 63.0 | 3 | 0 |
| Keep original | mixture | 14 | 0.0 | 8 | 5.5 | 6 | — |
| Keep original | mutable_one | 24 | 0.0 | 24 | 0.0 | 24 | 0 |
| Keep original | protected_two | 14 | 0.0 | 8 | 0.0 | 6 | 0 |
| Keep original | joint | 14 | 0.0 | 8 | 0.0 | 6 | 0 |
| Keep original | strict_joint | 15 | 0.0 | 9 | 0.0 | 7 | 0 |
| Keep original | separate_no_fallback | 13 | 0.0 | 8 | 20.0 | 5 | 0 |
| Keep original | separate | 24 | 0.0 | 24 | 0.0 | 24 | 0 |

Lag zero denotes exact service on the first issue of a phase. Exact service in sequence requires at least one exact middle-phase issue and at least one exact final-phase issue. A direct edit requires an actual discrete-state change directly from the middle target to the final target in the final phase. A mixture has no discrete edit of its own. Its whole-function recovery requires both member functions to equal truth under the two possible exogenous offsets for each signed input. The signed-pair Gram matrix on all 4,096 inputs is 4,096 times identity. This establishes whole-function equality from equality of coefficients for the discrete models.
