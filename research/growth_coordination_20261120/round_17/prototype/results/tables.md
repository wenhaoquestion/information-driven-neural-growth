# Controlled scores, service and reviews

Every scored path supplies 12,288 original case forecasts per seed. Full losses below are cumulative natural-log losses averaged over 24 paired seeds. All five laws share the same inputs, uniforms and stable prefix. In the pulse law the −0.625 signal applies to the first 16 changed blocks, followed by 144 blocks at coefficient zero.

## 2-block release

| Policy | Weak −0.25 | Medium −0.625 | Strong −1 | 16-block pulse | Stationary |
| --- | ---: | ---: | ---: | ---: | ---: |
| Base q | 8,031.72 | 8,074.62 | 8,145.55 | 8,033.04 | 8,027.29 |
| Fixed warm pair | 6,802.32 | 6,948.27 | 7,188.94 | 6,796.02 | 6,778.69 |
| Fixed warm fitted triple | 6,890.46 | 7,043.89 | 7,294.69 | 6,878.53 | 6,859.82 |
| Immediate fitted | 6,999.43 | 6,722.65 | 6,352.46 | 6,978.92 | 6,991.91 |
| Fixed structural bank | 6,803.59 | 6,738.10 | 6,317.01 | 6,788.93 | 6,783.27 |
| Coarse H=1 | 6,918.11 | 6,637.64 | 6,329.67 | 6,997.40 | 6,905.88 |
| Coarse H=8 | 6,931.56 | 6,654.34 | 6,342.36 | 7,009.77 | 6,956.98 |
| Fitted H=1 | 6,860.60 | 6,624.86 | 6,347.54 | 6,938.59 | 6,866.55 |
| Fitted H=8 | 6,892.35 | 6,632.40 | 6,341.93 | 6,952.82 | 6,903.23 |
| Fine grid H=8 | 6,886.29 | 6,646.13 | 6,333.89 | 6,935.80 | 6,881.33 |
| Fitted pair H=8 | 6,898.71 | 7,034.59 | 7,232.72 | 6,882.60 | 6,851.82 |
| Named H=1 | 6,782.80 | 6,622.69 | 6,340.98 | 6,808.18 | 6,779.21 |
| Named H=8 | 6,760.09 | 6,612.61 | 6,322.91 | 6,802.51 | 6,781.28 |
| Bayes | 6,745.00 | 6,585.88 | 6,280.30 | 6,757.72 | 6,778.69 |

| Fitted H=8 minus coarse H=8 | Realized nats [95%] | Expected nats [95%] | Lower / tied / higher |
| --- | ---: | ---: | ---: |
| Weak −0.25 | -39.21 [-61.70, -16.72] | -42.18 [-62.20, -22.16] | 19 / 0 / 5 |
| Medium −0.625 | -21.94 [-32.18, -11.70] | -20.40 [-29.15, -11.66] | 19 / 0 / 5 |
| Strong −1 | -0.42 [-7.30, +6.45] | +1.41 [-3.32, +6.15] | 10 / 2 / 12 |
| 16-block pulse | -56.95 [-70.65, -43.26] | -57.26 [-64.90, -49.63] | 23 / 0 / 1 |
| Stationary | -53.75 [-86.36, -21.14] | -51.58 [-81.82, -21.34] | 21 / 0 / 3 |

| Horizon H=8 minus H=1, realized nats | Fitted [95%] | Coarse [95%] |
| --- | ---: | ---: |
| Weak −0.25 | +31.75 [-0.93, +64.42] | +13.45 [-8.38, +35.28] |
| Medium −0.625 | +7.53 [-1.06, +16.13] | +16.70 [+7.89, +25.51] |
| Strong −1 | -5.60 [-16.38, +5.17] | +12.69 [+3.59, +21.79] |
| 16-block pulse | +14.23 [+0.46, +28.01] | +12.37 [-1.72, +26.46] |
| Stationary | +36.68 [+3.28, +70.09] | +51.10 [+14.21, +87.99] |

| Weak law, 160 changed blocks | ABC served | Reached ABC / 24 | First lag, median among hits | Mean absolute ABC coefficient error | Mean expected regret per seed, nats |
| --- | ---: | ---: | ---: | ---: | ---: |
| Base q | 0.00% | 0 | — | 0.2500 | 1,075.76 |
| Fixed warm pair | 0.00% | 0 | — | 0.2500 | 59.25 |
| Fixed warm fitted triple | 4.17% | 1 | 0 | 0.2610 | 131.84 |
| Immediate fitted | 11.54% | 24 | 8.5 | 0.2481 | 223.79 |
| Fixed structural bank | 2.52% weight | — | — | — | 59.66 |
| Coarse H=1 | 20.47% | 21 | 72 | 0.2500 | 174.60 |
| Coarse H=8 | 33.46% | 24 | 49.5 | 0.2500 | 178.43 |
| Fitted H=1 | 26.77% | 18 | 73 | 0.2395 | 116.12 |
| Fitted H=8 | 36.95% | 24 | 40 | 0.2286 | 140.16 |
| Fine grid H=8 | 31.28% | 24 | 55 | 0.2343 | 143.49 |
| Fitted pair H=8 | 0.00% | 0 | — | 0.2500 | 148.18 |
| Named H=1 | 43.91% | 18 | 60 | 0.1943 | 40.55 |
| Named H=8 | 87.16% | 24 | 17 | 0.0966 | 14.18 |
| Bayes | 100.00% | 24 | 0 | 0.0000 | 0.00 |

| Weak law, full window, all 24 seeds | Reviews | Used / discarded panels | Upper / lower / H limit / end censor | Entered service | Historical gain per row | Fresh gain per used row |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Coarse H=1 | 2238 | 2238 / 0 | 230 / 560 / 1448 / 0 | 225 | +0.02339 | -0.01110 |
| Coarse H=8 | 1354 | 3090 / 1322 | 388 / 948 / 11 / 7 | 384 | +0.02062 | -0.01131 |
| Fitted H=1 | 2304 | 2304 / 0 | 148 / 463 / 1693 / 0 | 146 | +0.02043 | -0.01138 |
| Fitted H=8 | 1183 | 3446 / 1081 | 317 / 783 / 69 / 14 | 314 | +0.01921 | -0.00810 |
| Fine grid H=8 | 1274 | 3221 / 1212 | 289 / 944 / 34 / 7 | 287 | +0.01919 | -0.01248 |
| Fitted pair H=8 | 1002 | 3628 / 870 | 289 / 612 / 87 / 14 | 287 | +0.01634 | -0.00489 |
| Named H=1 | 2304 | 2304 / 0 | 23 / 24 / 2257 / 0 | 22 | +0.00469 | +0.00083 |
| Named H=8 | 572 | 4055 / 122 | 52 / 86 / 417 / 17 | 52 | +0.00262 | -0.00073 |

## 1-block release

| Policy | Weak −0.25 | Medium −0.625 | Strong −1 | 16-block pulse | Stationary |
| --- | ---: | ---: | ---: | ---: | ---: |
| Base q | 8,031.72 | 8,074.62 | 8,145.55 | 8,033.04 | 8,027.29 |
| Fixed warm pair | 6,802.32 | 6,948.27 | 7,188.94 | 6,796.02 | 6,778.69 |
| Fixed warm fitted triple | 6,881.09 | 7,028.49 | 7,269.55 | 6,874.64 | 6,856.72 |
| Immediate fitted | 7,004.18 | 6,720.68 | 6,341.43 | 6,976.28 | 6,994.76 |
| Fixed structural bank | 6,803.29 | 6,738.16 | 6,309.84 | 6,784.98 | 6,783.51 |
| Coarse H=1 | 6,911.37 | 6,628.99 | 6,313.42 | 6,989.20 | 6,966.19 |
| Coarse H=8 | 6,963.55 | 6,644.65 | 6,328.43 | 7,008.24 | 6,993.22 |
| Fitted H=1 | 6,876.33 | 6,618.74 | 6,323.21 | 6,926.47 | 6,896.09 |
| Fitted H=8 | 6,897.95 | 6,625.88 | 6,326.16 | 6,955.66 | 6,929.97 |
| Fine grid H=8 | 6,910.59 | 6,636.39 | 6,319.23 | 6,919.36 | 6,911.23 |
| Fitted pair H=8 | 6,899.95 | 7,040.74 | 7,250.68 | 6,901.81 | 6,887.18 |
| Named H=1 | 6,777.95 | 6,610.93 | 6,315.96 | 6,794.95 | 6,778.95 |
| Named H=8 | 6,757.30 | 6,608.52 | 6,314.30 | 6,795.88 | 6,779.86 |
| Bayes | 6,745.00 | 6,585.88 | 6,280.30 | 6,757.72 | 6,778.69 |

| Fitted H=8 minus coarse H=8 | Realized nats [95%] | Expected nats [95%] | Lower / tied / higher |
| --- | ---: | ---: | ---: |
| Weak −0.25 | -65.60 [-86.07, -45.13] | -68.50 [-89.18, -47.82] | 22 / 0 / 2 |
| Medium −0.625 | -18.77 [-28.58, -8.96] | -20.83 [-29.20, -12.46] | 21 / 0 / 3 |
| Strong −1 | -2.26 [-9.46, +4.93] | -3.37 [-9.50, +2.77] | 10 / 3 / 11 |
| 16-block pulse | -52.58 [-63.72, -41.45] | -57.96 [-65.83, -50.09] | 23 / 0 / 1 |
| Stationary | -63.26 [-97.75, -28.76] | -70.91 [-101.37, -40.46] | 22 / 0 / 2 |

| Horizon H=8 minus H=1, realized nats | Fitted [95%] | Coarse [95%] |
| --- | ---: | ---: |
| Weak −0.25 | +21.62 [-4.83, +48.07] | +52.18 [+28.51, +75.86] |
| Medium −0.625 | +7.15 [-2.72, +17.01] | +15.66 [+7.67, +23.66] |
| Strong −1 | +2.96 [-7.07, +12.98] | +15.01 [+9.37, +20.65] |
| 16-block pulse | +29.19 [+16.79, +41.59] | +19.04 [+6.44, +31.65] |
| Stationary | +33.88 [+2.22, +65.54] | +27.03 [-1.39, +55.45] |

| Weak law, 160 changed blocks | ABC served | Reached ABC / 24 | First lag, median among hits | Mean absolute ABC coefficient error | Mean expected regret per seed, nats |
| --- | ---: | ---: | ---: | ---: | ---: |
| Base q | 0.00% | 0 | — | 0.2500 | 1,075.76 |
| Fixed warm pair | 0.00% | 0 | — | 0.2500 | 59.25 |
| Fixed warm fitted triple | 0.00% | 0 | — | 0.2500 | 125.36 |
| Immediate fitted | 11.61% | 24 | 7.5 | 0.2481 | 222.87 |
| Fixed structural bank | 2.54% weight | — | — | — | 59.57 |
| Coarse H=1 | 25.91% | 24 | 60 | 0.2500 | 170.12 |
| Coarse H=8 | 28.54% | 24 | 31.5 | 0.2500 | 207.77 |
| Fitted H=1 | 21.12% | 20 | 70 | 0.2424 | 127.92 |
| Fitted H=8 | 34.51% | 24 | 35 | 0.2311 | 144.02 |
| Fine grid H=8 | 29.22% | 24 | 32.5 | 0.2354 | 162.03 |
| Fitted pair H=8 | 0.00% | 0 | — | 0.2500 | 150.76 |
| Named H=1 | 76.22% | 24 | 24.5 | 0.1597 | 30.81 |
| Named H=8 | 91.28% | 24 | 13.5 | 0.0820 | 12.56 |
| Bayes | 100.00% | 24 | 0 | 0.0000 | 0.00 |

| Weak law, full window, all 24 seeds | Reviews | Used / discarded panels | Upper / lower / H limit / end censor | Entered service | Historical gain per row | Fresh gain per used row |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Coarse H=1 | 4169 | 4169 / 0 | 365 / 1084 / 2720 / 0 | 361 | +0.02085 | -0.01341 |
| Coarse H=8 | 1764 | 4271 / 0 | 577 / 1154 / 20 / 13 | 572 | +0.01901 | -0.00844 |
| Fitted H=1 | 4608 | 4608 / 0 | 245 / 842 / 3521 / 0 | 241 | +0.01938 | -0.01040 |
| Fitted H=8 | 1428 | 4608 / 0 | 376 / 908 / 130 / 14 | 374 | +0.01715 | -0.00661 |
| Fine grid H=8 | 1654 | 4349 / 0 | 456 / 1147 / 41 / 10 | 453 | +0.01778 | -0.00961 |
| Fitted pair H=8 | 1260 | 4608 / 0 | 335 / 791 / 115 / 19 | 332 | +0.01497 | -0.00538 |
| Named H=1 | 4608 | 4608 / 0 | 48 / 41 / 4519 / 0 | 48 | +0.00400 | +0.00057 |
| Named H=8 | 650 | 4608 / 0 | 57 / 123 / 452 / 18 | 57 | +0.00262 | -0.00083 |

The 95% intervals use the paired seed mean ± 1.96 sample standard errors. Lower/tied/higher uses an absolute tolerance of 10⁻⁸ nats. ABC service identifies the physical triple regardless of coefficient. The coefficient-error denominator includes every issued case, with zero ABC coefficient whenever another tuple or empty serves. A bank cell reports its mass on ABC experts. Used-stage gains come from each policy's own chosen reviews. A positive terminal crossing has no opportunity to enter service.

[All absolute scores and regret](seed_scores.csv) · [All paired seed and clock differences](seed_contrasts.csv) · [Monte Carlo intervals](paired_intervals.csv) · [Coefficient error and service](seed_service.csv) · [Stage ledger](stages.csv) · [Review ledger](reviews.csv) · [Work by review origin](seed_reviews.csv)
