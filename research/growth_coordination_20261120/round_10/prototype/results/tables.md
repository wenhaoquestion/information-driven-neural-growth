# Controlled study tables

Each law has 24 independent paired seeds with 12,288 scored visits each. Losses are in natural-log units. Each reported interval is the mean paired difference ± 1.96 sample standard errors, unadjusted across contrasts.

## Absolute loss

| Policy | Strong pair | Weak pair | Two pairs | Linear change | Stationary |
| --- | --- | --- | --- | --- | --- |
| compressed | 5722.06 | 7370.05 | 6281.98 | 5698.36 | 7785.34 |
| exact | 5710.84 | 7361.18 | 6269.65 | 5697.77 | 7784.73 |
| permutation | 6252.28 | 7721.52 | 6908.13 | 5697.56 | 7784.73 |
| lex64 | 6282.57 | 7675.28 | 7044.58 | 5697.72 | 7784.87 |
| early | 6020.86 | 7567.95 | 6714.87 | 5697.51 | 7785.93 |
| linear | 8299.23 | 7916.57 | 8173.08 | 5696.67 | 7783.11 |
| fixed4 | 8213.15 | 7915.19 | 8157.71 | 5715.79 | 7806.10 |
| full | 5936.57 | 7660.00 | 6501.78 | 5969.03 | 8124.21 |
| factor | 5847.73 | 7449.82 | 7425.42 | 5701.33 | 7788.75 |
| base | 8474.06 | 8351.13 | 8433.73 | 8480.40 | 8319.56 |

Each entry is mean total loss per seed. Each of the ten policies saw identical inputs, event times and labels within a seed.

## Paired loss

| First minus second | Strong pair | Weak pair | Two pairs | Linear change | Stationary |
| --- | --- | --- | --- | --- | --- |
| compressed − lex64 | -560.5 [-694.3, -426.7] | -305.2 [-380.9, -229.6] | -762.6 [-899.7, -625.5] | +0.6 [-0.4, +1.7] | +0.5 [-1.3, +2.2] |
| compressed − exact | +11.2 [+7.2, +15.2] | +8.9 [+4.1, +13.6] | +12.3 [+3.7, +21.0] | +0.6 [-0.3, +1.5] | +0.6 [-0.9, +2.1] |
| compressed − permutation | -530.2 [-699.3, -361.1] | -351.5 [-438.8, -264.1] | -626.1 [-802.7, -449.6] | +0.8 [-0.1, +1.7] | +0.6 [-0.7, +1.9] |
| compressed − early | -298.8 [-368.7, -228.9] | -197.9 [-268.4, -127.4] | -432.9 [-566.5, -299.3] | +0.9 [-0.1, +1.8] | -0.6 [-2.4, +1.3] |
| compressed − linear | -2577.2 [-2604.8, -2549.5] | -546.5 [-562.8, -530.2] | -1891.1 [-1914.0, -1868.2] | +1.7 [+1.0, +2.4] | +2.2 [+1.0, +3.5] |
| compressed − fixed4 | -2491.1 [-2709.6, -2272.6] | -545.1 [-594.4, -495.8] | -1875.7 [-1954.8, -1796.6] | -17.4 [-18.4, -16.5] | -20.8 [-22.3, -19.2] |
| compressed − full | -214.5 [-222.7, -206.3] | -290.0 [-299.3, -280.6] | -219.8 [-229.6, -210.0] | -270.7 [-275.8, -265.5] | -338.9 [-344.4, -333.4] |
| compressed − factor | -125.7 [-156.4, -94.9] | -79.8 [-95.2, -64.4] | -1143.4 [-1178.1, -1108.8] | -3.0 [-3.6, -2.3] | -3.4 [-4.7, -2.1] |
| compressed − base | -2752.0 [-2780.0, -2724.0] | -981.1 [-999.2, -962.9] | -2151.7 [-2178.3, -2125.2] | -2782.0 [-2801.8, -2762.3] | -534.2 [-546.5, -521.9] |
| exact − lex64 | -571.7 [-707.0, -436.4] | -314.1 [-391.4, -236.8] | -774.9 [-910.3, -639.6] | +0.0 [-0.8, +0.9] | -0.1 [-1.5, +1.2] |
| permutation − lex64 | -30.3 [-204.8, +144.3] | +46.2 [-58.0, +150.5] | -136.5 [-355.0, +82.0] | -0.2 [-1.0, +0.7] | -0.1 [-1.5, +1.2] |

Intervals use the 24 seed totals within a law. The JSON includes every paired difference and the pre-onset and post-onset splits.

## Discovery, misses and false fills

Denominators are 24 streams in every cell. Post-onset admission counts require that the matching admission closed on or after onset. Trained use counts the first scored visit on or after onset that served the target with a nonzero coefficient, including a chance admission before onset. For the two-pair law, complete trained use requires both edges. Median delay includes only streams with complete trained use. Unreached seeds remain censored at the last observed visit.

| Law | Policy | AB admitted | CD admitted | All used | Censored | Median delay | False / all fills | Partial probes / labels |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Strong pair | compressed | 24 | — | 24 | 0 | 193 | 25/49 | 0/0 |
| Strong pair | exact | 24 | — | 24 | 0 | 129 | 21/45 | 0/0 |
| Strong pair | permutation | 24 | — | 24 | 0 | 1889 | 20/44 | 0/0 |
| Strong pair | lex64 | 24 | — | 24 | 0 | 2017 | 22/46 | 0/0 |
| Strong pair | early | 24 | — | 24 | 0 | 1347 | 33/57 | 18/431 |
| Weak pair | compressed | 24 | — | 24 | 0 | 481 | 23/47 | 0/0 |
| Weak pair | exact | 24 | — | 24 | 0 | 353 | 19/43 | 0/0 |
| Weak pair | permutation | 14 | — | 14 | 10 | 4033 | 21/35 | 0/0 |
| Weak pair | lex64 | 19 | — | 19 | 5 | 4801 | 25/44 | 0/0 |
| Weak pair | early | 23 | — | 23 | 1 | 2290 | 39/62 | 18/240 |
| Two pairs | compressed | 24 | 24 | 24 | 0 | 417 | 22/70 | 0/0 |
| Two pairs | exact | 24 | 24 | 24 | 0 | 385 | 17/65 | 0/0 |
| Two pairs | permutation | 23 | 23 | 22 | 2 | 3681 | 15/61 | 0/0 |
| Two pairs | lex64 | 22 | 23 | 21 | 3 | 4161 | 16/61 | 0/0 |
| Two pairs | early | 23 | 24 | 23 | 1 | 2578 | 30/77 | 12/320 |
| Linear change | compressed | — | — | — | — | — | 26/26 | 0/0 |
| Linear change | exact | — | — | — | — | — | 26/26 | 0/0 |
| Linear change | permutation | — | — | — | — | — | 24/24 | 0/0 |
| Linear change | lex64 | — | — | — | — | — | 30/30 | 0/0 |
| Linear change | early | — | — | — | — | — | 26/26 | 24/543 |
| Stationary | compressed | — | — | — | — | — | 29/29 | 0/0 |
| Stationary | exact | — | — | — | — | — | 21/21 | 0/0 |
| Stationary | permutation | — | — | — | — | — | 19/19 | 0/0 |
| Stationary | lex64 | — | — | — | — | — | 21/21 | 0/0 |
| Stationary | early | — | — | — | — | — | 44/44 | 19/246 |

## Issued alarms

Each law pools 294,912 issued forecasts per policy. Counts below are for compressed and inherited lex64. The paired switches give their upward and downward crossings. Positive and negative events are observed outcomes. The seed-level CSV contains each arm, period, action threshold and complete confusion matrix.

| Law | Threshold | Visits | Events | Compressed alarms | Lex64 alarms | Up | Down | Compressed false alarms | Compressed misses |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Strong pair | 0.20 | 294912 | 147311 | 216198 | 235729 | 531 | 20062 | 77732 | 8845 |
| Strong pair | 0.50 | 294912 | 147311 | 146991 | 146972 | 12232 | 12213 | 30361 | 30681 |
| Strong pair | 0.80 | 294912 | 147311 | 78468 | 58898 | 20086 | 516 | 8618 | 77461 |
| Weak pair | 0.20 | 294912 | 147433 | 265259 | 280410 | 503 | 15654 | 122343 | 4517 |
| Weak pair | 0.50 | 294912 | 147433 | 147521 | 147497 | 16722 | 16698 | 47027 | 46939 |
| Weak pair | 0.80 | 294912 | 147433 | 29450 | 14175 | 15691 | 416 | 4467 | 122450 |
| Two pairs | 0.20 | 294912 | 147367 | 246664 | 264875 | 4304 | 22515 | 103617 | 4320 |
| Two pairs | 0.50 | 294912 | 147367 | 147242 | 147357 | 18999 | 19114 | 38188 | 38313 |
| Two pairs | 0.80 | 294912 | 147367 | 47910 | 29680 | 22590 | 4360 | 4206 | 103663 |
| Linear change | 0.20 | 294912 | 147369 | 214454 | 214552 | 874 | 972 | 76138 | 9053 |
| Linear change | 0.50 | 294912 | 147369 | 147483 | 147483 | 196 | 196 | 30277 | 30163 |
| Linear change | 0.80 | 294912 | 147369 | 80129 | 80027 | 1008 | 906 | 9039 | 76279 |
| Stationary | 0.20 | 294912 | 147423 | 290231 | 290313 | 507 | 589 | 144028 | 1220 |
| Stationary | 0.50 | 294912 | 147423 | 147628 | 147549 | 2081 | 2002 | 52453 | 52248 |
| Stationary | 0.80 | 294912 | 147423 | 4102 | 4083 | 555 | 536 | 1056 | 144377 |
