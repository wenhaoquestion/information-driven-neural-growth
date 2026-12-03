# Held-out first-meter loss and original shift decisions

Each model forecasts the same 64 physical hours at each issue. All 24 seeds contribute. Positive loss gains equal reference loss minus A-support loss. Positive hit gains equal A-support hits minus reference hits. Intervals use 1.96 paired seed standard errors. Expected losses and hits use the known probability of an A-busy event on the original physical hour.

## Gated A-support against legacy support

### 2-block feedback

| Law | B feedback | Held-out A gain, nats/seed | Wins/ties/losses | Pooled nats/held A | Expected held-out gain | Busy hits | Expected busy hits |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Subgroup drift | Permanent B outage | +242.91 [+235.27, +250.55] | 24/0/0 | +0.07921 | +243.74 [+239.46, +248.02] | +191.58 [+185.23, +197.93] | +189.07 [+186.01, +192.12] |
| Subgroup drift | B returns at midpoint | +101.57 [+94.77, +108.36] | 24/0/0 | +0.03312 | +99.38 [+94.16, +104.61] | +78.62 [+74.23, +83.02] | +77.12 [+74.78, +79.47] |
| Subgroup drift | B available | +0.00 [+0.00, +0.00] | 0/24/0 | +0.00000 | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Uniform drift | Permanent B outage | -18.32 [-23.59, -13.06] | 1/0/23 | -0.00598 | -18.44 [-22.32, -14.57] | -4.92 [-8.13, -1.71] | -3.17 [-4.14, -2.20] |
| Uniform drift | B returns at midpoint | -16.47 [-21.25, -11.70] | 1/0/23 | -0.00537 | -17.03 [-20.77, -13.28] | -4.75 [-7.91, -1.59] | -3.00 [-4.01, -2.00] |
| Uniform drift | B available | +0.00 [+0.00, +0.00] | 0/24/0 | +0.00000 | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Second-meter drift | Permanent B outage | -6.68 [-10.33, -3.03] | 3/4/17 | -0.00218 | -7.78 [-10.73, -4.83] | -7.33 [-13.79, -0.87] | -4.90 [-9.01, -0.79] |
| Second-meter drift | B returns at midpoint | -3.89 [-7.41, -0.36] | 4/9/11 | -0.00127 | -4.99 [-8.39, -1.59] | -8.17 [-14.46, -1.88] | -4.17 [-8.29, -0.06] |
| Second-meter drift | B available | +0.00 [+0.00, +0.00] | 0/24/0 | +0.00000 | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Interaction | Permanent B outage | -10.18 [-14.51, -5.85] | 2/4/18 | -0.00332 | -8.78 [-12.51, -5.05] | -6.92 [-14.06, +0.23] | -4.00 [-7.65, -0.34] |
| Interaction | B returns at midpoint | -11.35 [-21.08, -1.63] | 5/5/14 | -0.00370 | -11.61 [-23.77, +0.56] | -11.33 [-23.67, +1.00] | -9.01 [-18.73, +0.72] |
| Interaction | B available | +0.00 [+0.00, +0.00] | 0/24/0 | +0.00000 | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Stationary | Permanent B outage | -6.68 [-10.33, -3.03] | 3/4/17 | -0.00218 | -7.78 [-10.73, -4.83] | -7.33 [-13.79, -0.87] | -4.90 [-9.01, -0.79] |
| Stationary | B returns at midpoint | -3.89 [-7.41, -0.36] | 4/9/11 | -0.00127 | -4.99 [-8.39, -1.59] | -8.17 [-14.46, -1.88] | -4.17 [-8.29, -0.06] |
| Stationary | B available | +0.00 [+0.00, +0.00] | 0/24/0 | +0.00000 | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |

### 1-block feedback

| Law | B feedback | Held-out A gain, nats/seed | Wins/ties/losses | Pooled nats/held A | Expected held-out gain | Busy hits | Expected busy hits |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Subgroup drift | Permanent B outage | +224.30 [+200.46, +248.13] | 24/0/0 | +0.07314 | +226.82 [+205.27, +248.36] | +189.33 [+179.79, +198.88] | +185.91 [+177.03, +194.78] |
| Subgroup drift | B returns at midpoint | +75.28 [+52.39, +98.17] | 21/0/3 | +0.02455 | +76.37 [+54.19, +98.56] | +71.79 [+63.66, +79.93] | +70.18 [+61.84, +78.52] |
| Subgroup drift | B available | +0.00 [+0.00, +0.00] | 0/24/0 | +0.00000 | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Uniform drift | Permanent B outage | -17.00 [-21.18, -12.82] | 0/0/24 | -0.00554 | -15.03 [-18.20, -11.85] | -4.12 [-8.15, -0.10] | -3.29 [-4.54, -2.04] |
| Uniform drift | B returns at midpoint | -13.82 [-18.16, -9.48] | 3/0/21 | -0.00451 | -11.49 [-15.02, -7.96] | -3.83 [-7.46, -0.21] | -2.26 [-3.30, -1.22] |
| Uniform drift | B available | +0.00 [+0.00, +0.00] | 0/24/0 | +0.00000 | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Second-meter drift | Permanent B outage | -12.51 [-17.52, -7.50] | 0/5/19 | -0.00408 | -12.21 [-16.64, -7.79] | -3.00 [-6.61, +0.61] | -3.62 [-5.13, -2.11] |
| Second-meter drift | B returns at midpoint | -9.48 [-14.75, -4.21] | 2/8/14 | -0.00309 | -8.59 [-12.89, -4.29] | -2.96 [-7.38, +1.46] | -2.56 [-3.96, -1.17] |
| Second-meter drift | B available | +0.00 [+0.00, +0.00] | 0/24/0 | +0.00000 | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Interaction | Permanent B outage | -11.69 [-24.78, +1.40] | 2/3/19 | -0.00381 | -9.33 [-21.97, +3.31] | -1.88 [-10.33, +6.58] | -2.72 [-12.18, +6.74] |
| Interaction | B returns at midpoint | -18.02 [-31.04, -5.00] | 3/4/17 | -0.00588 | -16.40 [-27.55, -5.25] | -6.46 [-17.56, +4.64] | -8.83 [-18.76, +1.11] |
| Interaction | B available | +0.00 [+0.00, +0.00] | 0/24/0 | +0.00000 | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Stationary | Permanent B outage | -12.51 [-17.52, -7.50] | 0/5/19 | -0.00408 | -12.21 [-16.64, -7.79] | -3.00 [-6.61, +0.61] | -3.62 [-5.13, -2.11] |
| Stationary | B returns at midpoint | -9.48 [-14.75, -4.21] | 2/8/14 | -0.00309 | -8.59 [-12.89, -4.29] | -2.96 [-7.38, +1.46] | -2.56 [-3.96, -1.17] |
| Stationary | B available | +0.00 [+0.00, +0.00] | 0/24/0 | +0.00000 | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |

## Primary class contributions

Totals pool the same 24 independent A holdout masks. Positive refers to a recorded busy A reading. A quiet reading contributes to the negative class.

### A-support against Gated legacy support

| Class | Held readings | A-support nats | Reference nats | Gain, total nats | Gain / reading | Gain / seed, 95% interval |
| --- | --- | --- | --- | --- | --- | --- |
| A busy | 38,751 | 21,168.92 | 24,155.97 | +2,987.05 | +0.077083 | +124.46 [+105.22, +143.70] |
| A quiet | 34,852 | 22,667.30 | 25,510.06 | +2,842.75 | +0.081566 | +118.45 [+100.17, +136.73] |
| All held A | 73,603 | 43,836.23 | 49,666.03 | +5,829.80 | +0.079206 | +242.91 [+235.27, +250.55] |

### A-support against Refitted A root

| Class | Held readings | A-support nats | Reference nats | Gain, total nats | Gain / reading | Gain / seed, 95% interval |
| --- | --- | --- | --- | --- | --- | --- |
| A busy | 38,751 | 21,168.92 | 24,066.74 | +2,897.82 | +0.074780 | +120.74 [+100.01, +141.47] |
| A quiet | 34,852 | 22,667.30 | 25,587.84 | +2,920.54 | +0.083798 | +121.69 [+101.37, +142.01] |
| All held A | 73,603 | 43,836.23 | 49,654.58 | +5,818.35 | +0.079050 | +242.43 [+234.37, +250.49] |

### A-support against Fixed A bank

| Class | Held readings | A-support nats | Reference nats | Gain, total nats | Gain / reading | Gain / seed, 95% interval |
| --- | --- | --- | --- | --- | --- | --- |
| A busy | 38,751 | 21,168.92 | 21,254.15 | +85.23 | +0.002199 | +3.55 [-7.63, +14.73] |
| A quiet | 34,852 | 22,667.30 | 22,375.29 | -292.01 | -0.008379 | -12.17 [-25.87, +1.54] |
| All held A | 73,603 | 43,836.23 | 43,629.44 | -206.79 | -0.002809 | -8.62 [-13.80, -3.43] |

### A-support against Base

| Class | Held readings | A-support nats | Reference nats | Gain, total nats | Gain / reading | Gain / seed, 95% interval |
| --- | --- | --- | --- | --- | --- | --- |
| A busy | 38,751 | 21,168.92 | 23,821.45 | +2,652.52 | +0.068450 | +110.52 [+96.17, +124.87] |
| A quiet | 34,852 | 22,667.30 | 25,754.41 | +3,087.11 | +0.088578 | +128.63 [+114.74, +142.52] |
| All held A | 73,603 | 43,836.23 | 49,575.86 | +5,739.64 | +0.077981 | +239.15 [+231.03, +247.27] |

### A-support against Immediate A-support

| Class | Held readings | A-support nats | Reference nats | Gain, total nats | Gain / reading | Gain / seed, 95% interval |
| --- | --- | --- | --- | --- | --- | --- |
| A busy | 38,751 | 21,168.92 | 21,534.53 | +365.61 | +0.009435 | +15.23 [+4.61, +25.86] |
| A quiet | 34,852 | 22,667.30 | 22,837.36 | +170.06 | +0.004879 | +7.09 [-7.54, +21.71] |
| All held A | 73,603 | 43,836.23 | 44,371.89 | +535.66 | +0.007278 | +22.32 [+15.59, +29.05] |

### A-support against Warm topology, refitted

| Class | Held readings | A-support nats | Reference nats | Gain, total nats | Gain / reading | Gain / seed, 95% interval |
| --- | --- | --- | --- | --- | --- | --- |
| A busy | 38,751 | 21,168.92 | 23,447.36 | +2,278.43 | +0.058797 | +94.93 [+70.27, +119.60] |
| A quiet | 34,852 | 22,667.30 | 25,176.00 | +2,508.69 | +0.071981 | +104.53 [+72.26, +136.80] |
| All held A | 73,603 | 43,836.23 | 48,623.35 | +4,787.13 | +0.065040 | +199.46 [+165.62, +233.31] |

### A-support against Fixed warm tree

| Class | Held readings | A-support nats | Reference nats | Gain, total nats | Gain / reading | Gain / seed, 95% interval |
| --- | --- | --- | --- | --- | --- | --- |
| A busy | 38,751 | 21,168.92 | 23,894.63 | +2,725.70 | +0.070339 | +113.57 [+86.10, +141.04] |
| A quiet | 34,852 | 22,667.30 | 26,164.82 | +3,497.51 | +0.100353 | +145.73 [+114.00, +177.45] |
| All held A | 73,603 | 43,836.23 | 50,059.44 | +6,223.22 | +0.084551 | +259.30 [+241.52, +277.08] |

### A-support against Fixed warm root

| Class | Held readings | A-support nats | Reference nats | Gain, total nats | Gain / reading | Gain / seed, 95% interval |
| --- | --- | --- | --- | --- | --- | --- |
| A busy | 38,751 | 21,168.92 | 23,858.88 | +2,689.96 | +0.069416 | +112.08 [+83.85, +140.31] |
| A quiet | 34,852 | 22,667.30 | 25,794.05 | +3,126.75 | +0.089715 | +130.28 [+99.14, +161.42] |
| All held A | 73,603 | 43,836.23 | 49,652.93 | +5,816.71 | +0.079028 | +242.36 [+233.92, +250.81] |

### A-support against Generating law

| Class | Held readings | A-support nats | Reference nats | Gain, total nats | Gain / reading | Gain / seed, 95% interval |
| --- | --- | --- | --- | --- | --- | --- |
| A busy | 38,751 | 21,168.92 | 21,174.02 | +5.10 | +0.000132 | +0.21 [-11.36, +11.79] |
| A quiet | 34,852 | 22,667.30 | 21,954.87 | -712.43 | -0.020442 | -29.68 [-44.02, -15.35] |
| All held A | 73,603 | 43,836.23 | 43,128.89 | -707.33 | -0.009610 | -29.47 [-34.31, -24.64] |

## All issued policies

The loss columns are unnormalized mean per-seed totals on all held-out A readings. The hit columns use all 1,152 slots on each policy’s A-busy schedule. Per-policy full-hour joint and per-reading A scores appear in the accompanying seed file.

### Subgroup drift, permanent b outage

| Policy | Held A loss d2 | Expected d2 | Busy hits d2 | Expected hits d2 | Held A loss d1 | Expected d1 | Busy hits d1 | Expected hits d1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Base | 2065.66 | 2062.40 | 736.92 | 736.53 | 2065.66 | 2062.40 | 736.92 | 736.53 |
| Fixed warm root | 2068.87 | 2065.61 | 736.92 | 736.53 | 2070.25 | 2066.63 | 736.92 | 736.53 |
| Fixed warm tree | 2085.81 | 2080.74 | 749.08 | 746.65 | 2083.65 | 2080.55 | 755.08 | 753.91 |
| Warm topology, refitted | 2025.97 | 2023.26 | 793.12 | 790.12 | 2049.25 | 2041.20 | 768.04 | 769.45 |
| Immediate A-support | 1848.83 | 1842.81 | 926.50 | 922.46 | 1844.16 | 1839.07 | 926.67 | 924.34 |
| Gated A-support | 1826.51 | 1821.20 | 928.25 | 925.59 | 1844.23 | 1838.04 | 925.79 | 922.41 |
| Gated legacy support | 2069.42 | 2064.94 | 736.67 | 736.53 | 2068.53 | 2064.86 | 736.46 | 736.51 |
| Refitted A root | 2068.94 | 2065.30 | 736.92 | 736.53 | 2068.76 | 2064.89 | 736.92 | 736.53 |
| Fixed A bank | 1817.89 | 1813.46 | 936.33 | 933.67 | 1817.73 | 1811.82 | 937.92 | 935.07 |
| Generating law | 1797.04 | 1791.11 | 940.17 | 937.30 | 1797.04 | 1791.11 | 940.17 | 937.30 |

### Subgroup drift, b returns at midpoint

| Policy | Held A loss d2 | Expected d2 | Busy hits d2 | Expected hits d2 | Held A loss d1 | Expected d1 | Busy hits d1 | Expected hits d1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Base | 2065.66 | 2062.40 | 736.92 | 736.53 | 2065.66 | 2062.40 | 736.92 | 736.53 |
| Fixed warm root | 2068.87 | 2065.61 | 736.92 | 736.53 | 2070.25 | 2066.63 | 736.92 | 736.53 |
| Fixed warm tree | 2085.81 | 2080.74 | 749.08 | 746.65 | 2083.65 | 2080.55 | 755.08 | 753.91 |
| Warm topology, refitted | 2025.97 | 2023.26 | 793.12 | 790.12 | 2049.25 | 2041.20 | 768.04 | 769.45 |
| Immediate A-support | 1848.83 | 1842.81 | 926.50 | 922.46 | 1844.16 | 1839.07 | 926.67 | 924.34 |
| Gated A-support | 1826.51 | 1821.20 | 928.25 | 925.59 | 1844.23 | 1838.04 | 925.79 | 922.41 |
| Gated legacy support | 1928.08 | 1920.58 | 849.62 | 848.47 | 1919.51 | 1914.42 | 854.00 | 852.23 |
| Refitted A root | 2068.94 | 2065.30 | 736.92 | 736.53 | 2068.76 | 2064.89 | 736.92 | 736.53 |
| Fixed A bank | 1817.89 | 1813.46 | 936.33 | 933.67 | 1817.73 | 1811.82 | 937.92 | 935.07 |
| Generating law | 1797.04 | 1791.11 | 940.17 | 937.30 | 1797.04 | 1791.11 | 940.17 | 937.30 |

### Subgroup drift, b available

| Policy | Held A loss d2 | Expected d2 | Busy hits d2 | Expected hits d2 | Held A loss d1 | Expected d1 | Busy hits d1 | Expected hits d1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Base | 2065.66 | 2062.40 | 736.92 | 736.53 | 2065.66 | 2062.40 | 736.92 | 736.53 |
| Fixed warm root | 2068.87 | 2065.61 | 736.92 | 736.53 | 2070.25 | 2066.63 | 736.92 | 736.53 |
| Fixed warm tree | 2085.81 | 2080.74 | 749.08 | 746.65 | 2083.65 | 2080.55 | 755.08 | 753.91 |
| Warm topology, refitted | 2025.97 | 2023.26 | 793.12 | 790.12 | 2049.25 | 2041.20 | 768.04 | 769.45 |
| Immediate A-support | 1848.83 | 1842.81 | 926.50 | 922.46 | 1844.16 | 1839.07 | 926.67 | 924.34 |
| Gated A-support | 1826.51 | 1821.20 | 928.25 | 925.59 | 1844.23 | 1838.04 | 925.79 | 922.41 |
| Gated legacy support | 1826.51 | 1821.20 | 928.25 | 925.59 | 1844.23 | 1838.04 | 925.79 | 922.41 |
| Refitted A root | 2068.94 | 2065.30 | 736.92 | 736.53 | 2068.76 | 2064.89 | 736.92 | 736.53 |
| Fixed A bank | 1817.89 | 1813.46 | 936.33 | 933.67 | 1817.73 | 1811.82 | 937.92 | 935.07 |
| Generating law | 1797.04 | 1791.11 | 940.17 | 937.30 | 1797.04 | 1791.11 | 940.17 | 937.30 |

### Uniform drift, permanent b outage

| Policy | Held A loss d2 | Expected d2 | Busy hits d2 | Expected hits d2 | Held A loss d1 | Expected d1 | Busy hits d1 | Expected hits d1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Base | 1995.02 | 1992.95 | 940.67 | 938.86 | 1995.02 | 1992.95 | 940.67 | 938.86 |
| Fixed warm root | 1998.27 | 1996.30 | 940.67 | 938.86 | 1990.48 | 1988.51 | 940.67 | 938.86 |
| Fixed warm tree | 2017.25 | 2014.73 | 930.46 | 927.52 | 2017.69 | 2015.82 | 931.50 | 930.96 |
| Warm topology, refitted | 1772.15 | 1772.43 | 935.00 | 931.66 | 1767.49 | 1763.38 | 929.62 | 932.67 |
| Immediate A-support | 1787.39 | 1788.69 | 934.79 | 930.98 | 1789.37 | 1786.32 | 933.71 | 931.34 |
| Gated A-support | 1764.10 | 1762.66 | 935.50 | 935.69 | 1759.92 | 1756.24 | 936.08 | 935.54 |
| Gated legacy support | 1745.77 | 1744.22 | 940.42 | 938.85 | 1742.92 | 1741.22 | 940.21 | 938.83 |
| Refitted A root | 1745.98 | 1744.23 | 940.67 | 938.86 | 1742.84 | 1741.11 | 940.67 | 938.86 |
| Fixed A bank | 1756.83 | 1754.65 | 938.21 | 936.38 | 1755.14 | 1753.03 | 938.54 | 936.35 |
| Generating law | 1733.31 | 1731.65 | 940.67 | 938.86 | 1733.31 | 1731.65 | 940.67 | 938.86 |

### Uniform drift, b returns at midpoint

| Policy | Held A loss d2 | Expected d2 | Busy hits d2 | Expected hits d2 | Held A loss d1 | Expected d1 | Busy hits d1 | Expected hits d1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Base | 1995.02 | 1992.95 | 940.67 | 938.86 | 1995.02 | 1992.95 | 940.67 | 938.86 |
| Fixed warm root | 1998.27 | 1996.30 | 940.67 | 938.86 | 1990.48 | 1988.51 | 940.67 | 938.86 |
| Fixed warm tree | 2017.25 | 2014.73 | 930.46 | 927.52 | 2017.69 | 2015.82 | 931.50 | 930.96 |
| Warm topology, refitted | 1772.15 | 1772.43 | 935.00 | 931.66 | 1767.49 | 1763.38 | 929.62 | 932.67 |
| Immediate A-support | 1787.39 | 1788.69 | 934.79 | 930.98 | 1789.37 | 1786.32 | 933.71 | 931.34 |
| Gated A-support | 1764.10 | 1762.66 | 935.50 | 935.69 | 1759.92 | 1756.24 | 936.08 | 935.54 |
| Gated legacy support | 1747.62 | 1745.63 | 940.25 | 938.69 | 1746.11 | 1744.76 | 939.92 | 937.80 |
| Refitted A root | 1745.98 | 1744.23 | 940.67 | 938.86 | 1742.84 | 1741.11 | 940.67 | 938.86 |
| Fixed A bank | 1756.83 | 1754.65 | 938.21 | 936.38 | 1755.14 | 1753.03 | 938.54 | 936.35 |
| Generating law | 1733.31 | 1731.65 | 940.67 | 938.86 | 1733.31 | 1731.65 | 940.67 | 938.86 |

### Uniform drift, b available

| Policy | Held A loss d2 | Expected d2 | Busy hits d2 | Expected hits d2 | Held A loss d1 | Expected d1 | Busy hits d1 | Expected hits d1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Base | 1995.02 | 1992.95 | 940.67 | 938.86 | 1995.02 | 1992.95 | 940.67 | 938.86 |
| Fixed warm root | 1998.27 | 1996.30 | 940.67 | 938.86 | 1990.48 | 1988.51 | 940.67 | 938.86 |
| Fixed warm tree | 2017.25 | 2014.73 | 930.46 | 927.52 | 2017.69 | 2015.82 | 931.50 | 930.96 |
| Warm topology, refitted | 1772.15 | 1772.43 | 935.00 | 931.66 | 1767.49 | 1763.38 | 929.62 | 932.67 |
| Immediate A-support | 1787.39 | 1788.69 | 934.79 | 930.98 | 1789.37 | 1786.32 | 933.71 | 931.34 |
| Gated A-support | 1764.10 | 1762.66 | 935.50 | 935.69 | 1759.92 | 1756.24 | 936.08 | 935.54 |
| Gated legacy support | 1764.10 | 1762.66 | 935.50 | 935.69 | 1759.92 | 1756.24 | 936.08 | 935.54 |
| Refitted A root | 1745.98 | 1744.23 | 940.67 | 938.86 | 1742.84 | 1741.11 | 940.67 | 938.86 |
| Fixed A bank | 1756.83 | 1754.65 | 938.21 | 936.38 | 1755.14 | 1753.03 | 938.54 | 936.35 |
| Generating law | 1733.31 | 1731.65 | 940.67 | 938.86 | 1733.31 | 1731.65 | 940.67 | 938.86 |

### Second-meter drift, permanent b outage

| Policy | Held A loss d2 | Expected d2 | Busy hits d2 | Expected hits d2 | Held A loss d1 | Expected d1 | Busy hits d1 | Expected hits d1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Base | 2032.28 | 2032.01 | 765.75 | 768.01 | 2032.28 | 2032.01 | 765.75 | 768.01 |
| Fixed warm root | 2035.63 | 2035.29 | 765.75 | 768.01 | 2036.33 | 2036.00 | 765.75 | 768.01 |
| Fixed warm tree | 2062.53 | 2059.63 | 750.42 | 751.32 | 2058.68 | 2058.03 | 756.29 | 756.35 |
| Warm topology, refitted | 2045.32 | 2046.30 | 761.75 | 759.28 | 2048.56 | 2046.69 | 760.62 | 760.68 |
| Immediate A-support | 2081.81 | 2083.67 | 756.92 | 754.57 | 2085.79 | 2083.31 | 752.08 | 755.25 |
| Gated A-support | 2043.95 | 2042.99 | 758.17 | 763.11 | 2047.63 | 2046.68 | 762.29 | 764.37 |
| Gated legacy support | 2037.27 | 2035.21 | 765.50 | 768.00 | 2035.11 | 2034.46 | 765.29 | 767.98 |
| Refitted A root | 2036.55 | 2035.36 | 765.75 | 768.01 | 2035.89 | 2034.90 | 765.75 | 768.01 |
| Fixed A bank | 2033.75 | 2033.70 | 771.50 | 767.88 | 2034.20 | 2033.69 | 771.12 | 767.87 |
| Generating law | 2032.28 | 2032.01 | 765.75 | 768.01 | 2032.28 | 2032.01 | 765.75 | 768.01 |

### Second-meter drift, b returns at midpoint

| Policy | Held A loss d2 | Expected d2 | Busy hits d2 | Expected hits d2 | Held A loss d1 | Expected d1 | Busy hits d1 | Expected hits d1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Base | 2032.28 | 2032.01 | 765.75 | 768.01 | 2032.28 | 2032.01 | 765.75 | 768.01 |
| Fixed warm root | 2035.63 | 2035.29 | 765.75 | 768.01 | 2036.33 | 2036.00 | 765.75 | 768.01 |
| Fixed warm tree | 2062.53 | 2059.63 | 750.42 | 751.32 | 2058.68 | 2058.03 | 756.29 | 756.35 |
| Warm topology, refitted | 2045.32 | 2046.30 | 761.75 | 759.28 | 2048.56 | 2046.69 | 760.62 | 760.68 |
| Immediate A-support | 2081.81 | 2083.67 | 756.92 | 754.57 | 2085.79 | 2083.31 | 752.08 | 755.25 |
| Gated A-support | 2043.95 | 2042.99 | 758.17 | 763.11 | 2047.63 | 2046.68 | 762.29 | 764.37 |
| Gated legacy support | 2040.06 | 2038.00 | 766.33 | 767.28 | 2038.14 | 2038.09 | 765.25 | 766.93 |
| Refitted A root | 2036.55 | 2035.36 | 765.75 | 768.01 | 2035.89 | 2034.90 | 765.75 | 768.01 |
| Fixed A bank | 2033.75 | 2033.70 | 771.50 | 767.88 | 2034.20 | 2033.69 | 771.12 | 767.87 |
| Generating law | 2032.28 | 2032.01 | 765.75 | 768.01 | 2032.28 | 2032.01 | 765.75 | 768.01 |

### Second-meter drift, b available

| Policy | Held A loss d2 | Expected d2 | Busy hits d2 | Expected hits d2 | Held A loss d1 | Expected d1 | Busy hits d1 | Expected hits d1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Base | 2032.28 | 2032.01 | 765.75 | 768.01 | 2032.28 | 2032.01 | 765.75 | 768.01 |
| Fixed warm root | 2035.63 | 2035.29 | 765.75 | 768.01 | 2036.33 | 2036.00 | 765.75 | 768.01 |
| Fixed warm tree | 2062.53 | 2059.63 | 750.42 | 751.32 | 2058.68 | 2058.03 | 756.29 | 756.35 |
| Warm topology, refitted | 2045.32 | 2046.30 | 761.75 | 759.28 | 2048.56 | 2046.69 | 760.62 | 760.68 |
| Immediate A-support | 2081.81 | 2083.67 | 756.92 | 754.57 | 2085.79 | 2083.31 | 752.08 | 755.25 |
| Gated A-support | 2043.95 | 2042.99 | 758.17 | 763.11 | 2047.63 | 2046.68 | 762.29 | 764.37 |
| Gated legacy support | 2043.95 | 2042.99 | 758.17 | 763.11 | 2047.63 | 2046.68 | 762.29 | 764.37 |
| Refitted A root | 2036.55 | 2035.36 | 765.75 | 768.01 | 2035.89 | 2034.90 | 765.75 | 768.01 |
| Fixed A bank | 2033.75 | 2033.70 | 771.50 | 767.88 | 2034.20 | 2033.69 | 771.12 | 767.87 |
| Generating law | 2032.28 | 2032.01 | 765.75 | 768.01 | 2032.28 | 2032.01 | 765.75 | 768.01 |

### Interaction, permanent b outage

| Policy | Held A loss d2 | Expected d2 | Busy hits d2 | Expected hits d2 | Held A loss d1 | Expected d1 | Busy hits d1 | Expected hits d1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Base | 2063.72 | 2062.39 | 734.75 | 738.09 | 2063.72 | 2062.39 | 734.75 | 738.09 |
| Fixed warm root | 2066.97 | 2065.47 | 734.75 | 738.09 | 2068.13 | 2066.58 | 734.75 | 738.09 |
| Fixed warm tree | 2092.02 | 2089.48 | 721.83 | 723.81 | 2089.46 | 2088.40 | 729.75 | 732.13 |
| Warm topology, refitted | 2068.36 | 2068.14 | 742.75 | 743.98 | 2071.25 | 2069.15 | 739.62 | 742.41 |
| Immediate A-support | 2089.34 | 2090.48 | 740.62 | 743.25 | 2066.83 | 2067.46 | 758.33 | 756.89 |
| Gated A-support | 2078.89 | 2074.80 | 727.58 | 734.09 | 2078.20 | 2074.30 | 732.42 | 735.35 |
| Gated legacy support | 2068.71 | 2066.02 | 734.50 | 738.09 | 2066.51 | 2064.97 | 734.29 | 738.06 |
| Refitted A root | 2068.61 | 2066.27 | 734.75 | 738.09 | 2067.27 | 2065.47 | 734.75 | 738.09 |
| Fixed A bank | 2065.08 | 2063.90 | 736.29 | 736.77 | 2065.62 | 2063.90 | 735.75 | 736.64 |
| Generating law | 1793.24 | 1791.10 | 932.71 | 937.20 | 1793.24 | 1791.10 | 932.71 | 937.20 |

### Interaction, b returns at midpoint

| Policy | Held A loss d2 | Expected d2 | Busy hits d2 | Expected hits d2 | Held A loss d1 | Expected d1 | Busy hits d1 | Expected hits d1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Base | 2063.72 | 2062.39 | 734.75 | 738.09 | 2063.72 | 2062.39 | 734.75 | 738.09 |
| Fixed warm root | 2066.97 | 2065.47 | 734.75 | 738.09 | 2068.13 | 2066.58 | 734.75 | 738.09 |
| Fixed warm tree | 2092.02 | 2089.48 | 721.83 | 723.81 | 2089.46 | 2088.40 | 729.75 | 732.13 |
| Warm topology, refitted | 2068.36 | 2068.14 | 742.75 | 743.98 | 2071.25 | 2069.15 | 739.62 | 742.41 |
| Immediate A-support | 2089.34 | 2090.48 | 740.62 | 743.25 | 2066.83 | 2067.46 | 758.33 | 756.89 |
| Gated A-support | 2078.89 | 2074.80 | 727.58 | 734.09 | 2078.20 | 2074.30 | 732.42 | 735.35 |
| Gated legacy support | 2067.54 | 2063.19 | 738.92 | 743.10 | 2060.18 | 2057.90 | 738.88 | 744.17 |
| Refitted A root | 2068.61 | 2066.27 | 734.75 | 738.09 | 2067.27 | 2065.47 | 734.75 | 738.09 |
| Fixed A bank | 2065.08 | 2063.90 | 736.29 | 736.77 | 2065.62 | 2063.90 | 735.75 | 736.64 |
| Generating law | 1793.24 | 1791.10 | 932.71 | 937.20 | 1793.24 | 1791.10 | 932.71 | 937.20 |

### Interaction, b available

| Policy | Held A loss d2 | Expected d2 | Busy hits d2 | Expected hits d2 | Held A loss d1 | Expected d1 | Busy hits d1 | Expected hits d1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Base | 2063.72 | 2062.39 | 734.75 | 738.09 | 2063.72 | 2062.39 | 734.75 | 738.09 |
| Fixed warm root | 2066.97 | 2065.47 | 734.75 | 738.09 | 2068.13 | 2066.58 | 734.75 | 738.09 |
| Fixed warm tree | 2092.02 | 2089.48 | 721.83 | 723.81 | 2089.46 | 2088.40 | 729.75 | 732.13 |
| Warm topology, refitted | 2068.36 | 2068.14 | 742.75 | 743.98 | 2071.25 | 2069.15 | 739.62 | 742.41 |
| Immediate A-support | 2089.34 | 2090.48 | 740.62 | 743.25 | 2066.83 | 2067.46 | 758.33 | 756.89 |
| Gated A-support | 2078.89 | 2074.80 | 727.58 | 734.09 | 2078.20 | 2074.30 | 732.42 | 735.35 |
| Gated legacy support | 2078.89 | 2074.80 | 727.58 | 734.09 | 2078.20 | 2074.30 | 732.42 | 735.35 |
| Refitted A root | 2068.61 | 2066.27 | 734.75 | 738.09 | 2067.27 | 2065.47 | 734.75 | 738.09 |
| Fixed A bank | 2065.08 | 2063.90 | 736.29 | 736.77 | 2065.62 | 2063.90 | 735.75 | 736.64 |
| Generating law | 1793.24 | 1791.10 | 932.71 | 937.20 | 1793.24 | 1791.10 | 932.71 | 937.20 |

### Stationary, permanent b outage

| Policy | Held A loss d2 | Expected d2 | Busy hits d2 | Expected hits d2 | Held A loss d1 | Expected d1 | Busy hits d1 | Expected hits d1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Base | 2032.28 | 2032.01 | 765.75 | 768.01 | 2032.28 | 2032.01 | 765.75 | 768.01 |
| Fixed warm root | 2035.63 | 2035.29 | 765.75 | 768.01 | 2036.33 | 2036.00 | 765.75 | 768.01 |
| Fixed warm tree | 2062.53 | 2059.63 | 750.42 | 751.32 | 2058.68 | 2058.03 | 756.29 | 756.35 |
| Warm topology, refitted | 2045.32 | 2046.30 | 761.75 | 759.28 | 2048.56 | 2046.69 | 760.62 | 760.68 |
| Immediate A-support | 2081.81 | 2083.67 | 756.92 | 754.57 | 2085.79 | 2083.31 | 752.08 | 755.25 |
| Gated A-support | 2043.95 | 2042.99 | 758.17 | 763.11 | 2047.63 | 2046.68 | 762.29 | 764.37 |
| Gated legacy support | 2037.27 | 2035.21 | 765.50 | 768.00 | 2035.11 | 2034.46 | 765.29 | 767.98 |
| Refitted A root | 2036.55 | 2035.36 | 765.75 | 768.01 | 2035.89 | 2034.90 | 765.75 | 768.01 |
| Fixed A bank | 2033.75 | 2033.70 | 771.50 | 767.88 | 2034.20 | 2033.69 | 771.12 | 767.87 |
| Generating law | 2032.28 | 2032.01 | 765.75 | 768.01 | 2032.28 | 2032.01 | 765.75 | 768.01 |

### Stationary, b returns at midpoint

| Policy | Held A loss d2 | Expected d2 | Busy hits d2 | Expected hits d2 | Held A loss d1 | Expected d1 | Busy hits d1 | Expected hits d1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Base | 2032.28 | 2032.01 | 765.75 | 768.01 | 2032.28 | 2032.01 | 765.75 | 768.01 |
| Fixed warm root | 2035.63 | 2035.29 | 765.75 | 768.01 | 2036.33 | 2036.00 | 765.75 | 768.01 |
| Fixed warm tree | 2062.53 | 2059.63 | 750.42 | 751.32 | 2058.68 | 2058.03 | 756.29 | 756.35 |
| Warm topology, refitted | 2045.32 | 2046.30 | 761.75 | 759.28 | 2048.56 | 2046.69 | 760.62 | 760.68 |
| Immediate A-support | 2081.81 | 2083.67 | 756.92 | 754.57 | 2085.79 | 2083.31 | 752.08 | 755.25 |
| Gated A-support | 2043.95 | 2042.99 | 758.17 | 763.11 | 2047.63 | 2046.68 | 762.29 | 764.37 |
| Gated legacy support | 2040.06 | 2038.00 | 766.33 | 767.28 | 2038.14 | 2038.09 | 765.25 | 766.93 |
| Refitted A root | 2036.55 | 2035.36 | 765.75 | 768.01 | 2035.89 | 2034.90 | 765.75 | 768.01 |
| Fixed A bank | 2033.75 | 2033.70 | 771.50 | 767.88 | 2034.20 | 2033.69 | 771.12 | 767.87 |
| Generating law | 2032.28 | 2032.01 | 765.75 | 768.01 | 2032.28 | 2032.01 | 765.75 | 768.01 |

### Stationary, b available

| Policy | Held A loss d2 | Expected d2 | Busy hits d2 | Expected hits d2 | Held A loss d1 | Expected d1 | Busy hits d1 | Expected hits d1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Base | 2032.28 | 2032.01 | 765.75 | 768.01 | 2032.28 | 2032.01 | 765.75 | 768.01 |
| Fixed warm root | 2035.63 | 2035.29 | 765.75 | 768.01 | 2036.33 | 2036.00 | 765.75 | 768.01 |
| Fixed warm tree | 2062.53 | 2059.63 | 750.42 | 751.32 | 2058.68 | 2058.03 | 756.29 | 756.35 |
| Warm topology, refitted | 2045.32 | 2046.30 | 761.75 | 759.28 | 2048.56 | 2046.69 | 760.62 | 760.68 |
| Immediate A-support | 2081.81 | 2083.67 | 756.92 | 754.57 | 2085.79 | 2083.31 | 752.08 | 755.25 |
| Gated A-support | 2043.95 | 2042.99 | 758.17 | 763.11 | 2047.63 | 2046.68 | 762.29 | 764.37 |
| Gated legacy support | 2043.95 | 2042.99 | 758.17 | 763.11 | 2047.63 | 2046.68 | 762.29 | 764.37 |
| Refitted A root | 2036.55 | 2035.36 | 765.75 | 768.01 | 2035.89 | 2034.90 | 765.75 | 768.01 |
| Fixed A bank | 2033.75 | 2033.70 | 771.50 | 767.88 | 2034.20 | 2033.69 | 771.12 | 767.87 |
| Generating law | 2032.28 | 2032.01 | 765.75 | 768.01 | 2032.28 | 2032.01 | 765.75 | 768.01 |

## Changed hours and identifiable exclusive hits

Six A-busy hours and six directed exclusive hours are chosen separately from every original scored panel. A-support and legacy may change the hour or reverse an exclusive direction on a shared hour. The final column gives the mean of sharp lower and upper completion bounds given only the released bits on the fixed exclusive schedules.

| Law | B feedback | New A-busy hours | New exclusive hours | Reversed exclusive direction | Latent exclusive hit gain | Feasible from feedback |
| --- | --- | --- | --- | --- | --- | --- |
| Subgroup drift | Permanent B outage | 557.21 | 810.50 | 0.83 | +157.42 [+148.96, +165.88] | [-541.46, +644.54] |
| Subgroup drift | B returns at midpoint | 354.25 | 462.96 | 0.67 | +66.71 [+61.33, +72.09] | [-220.04, +274.75] |
| Subgroup drift | B available | 0.00 | 0.00 | 0.00 | +0.00 [+0.00, +0.00] | [+0.00, +0.00] |
| Uniform drift | Permanent B outage | 350.54 | 293.96 | 0.00 | -0.42 [-5.33, +4.49] | [-228.00, +229.25] |
| Uniform drift | B returns at midpoint | 362.08 | 304.04 | 0.00 | -0.17 [-4.59, +4.26] | [-139.33, +137.08] |
| Uniform drift | B available | 0.00 | 0.00 | 0.00 | +0.00 [+0.00, +0.00] | [+0.00, +0.00] |
| Second-meter drift | Permanent B outage | 281.21 | 350.12 | 0.00 | +2.29 [-6.10, +10.68] | [-241.92, +239.71] |
| Second-meter drift | B returns at midpoint | 259.29 | 351.58 | 0.21 | +0.50 [-7.29, +8.29] | [-136.96, +134.50] |
| Second-meter drift | B available | 0.00 | 0.00 | 0.00 | +0.00 [+0.00, +0.00] | [+0.00, +0.00] |
| Interaction | Permanent B outage | 302.88 | 429.42 | 0.17 | +1.04 [-3.48, +5.56] | [-294.96, +281.92] |
| Interaction | B returns at midpoint | 304.46 | 462.00 | 0.33 | -3.25 [-11.56, +5.06] | [-162.12, +153.54] |
| Interaction | B available | 0.00 | 0.00 | 0.00 | +0.00 [+0.00, +0.00] | [+0.00, +0.00] |
| Stationary | Permanent B outage | 281.21 | 350.12 | 0.00 | +1.46 [-4.80, +7.71] | [-241.92, +239.71] |
| Stationary | B returns at midpoint | 259.29 | 351.58 | 0.21 | +1.17 [-4.78, +7.11] | [-135.12, +135.67] |
| Stationary | B available | 0.00 | 0.00 | 0.00 | +0.00 [+0.00, +0.00] | [+0.00, +0.00] |

## B availability and the support rule

Positive values are improvements compared with the same policy under available B on identical A targets. The synthetic base is supplied; any change within a policy must enter through legacy eligibility.

| Law | B availability | Legacy A loss gain | A-support A loss gain | Root A loss gain | Bank A loss gain |
| --- | --- | --- | --- | --- | --- |
| Subgroup drift | Permanent B outage | -242.91 [-250.55, -235.27] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Subgroup drift | B returns at midpoint | -101.57 [-108.36, -94.77] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Uniform drift | Permanent B outage | +18.32 [+13.06, +23.59] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Uniform drift | B returns at midpoint | +16.47 [+11.70, +21.25] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Second-meter drift | Permanent B outage | +6.68 [+3.03, +10.33] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Second-meter drift | B returns at midpoint | +3.89 [+0.36, +7.41] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Interaction | Permanent B outage | +10.18 [+5.85, +14.51] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Interaction | B returns at midpoint | +11.35 [+1.63, +21.08] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Stationary | Permanent B outage | +6.68 [+3.03, +10.33] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Stationary | B returns at midpoint | +3.89 [+0.36, +7.41] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |

[Paired intervals](paired_intervals.csv) · [Seed class totals and denominators](seed_scores.csv) · [Original decisions](issued_schedules.npz) · [Per-seed changed-hour contributions](seed_decisions.csv) · [Sharp paired bounds](feedback_bounds.csv)
