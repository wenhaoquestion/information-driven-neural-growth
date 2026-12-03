# Controlled results

Each cell averages the same 24 seeds. The full scored window has 12,288 cases per seed. Intervals use 1.96 paired standard errors. Full-window loss contrasts below zero favor the policy on the left. Coverage differences above zero favor that policy.

## Loss on the full held-out window

### Delay 2, realized cumulative log loss

| Model | Replacement | Persistent | Sign reversal | 16-block replacement | Weak emergence |
| --- | --- | --- | --- | --- | --- |
| Base q | 8,081.84 | 8,077.09 | 8,077.36 | 8,076.62 | 8,030.52 |
| Fixed warm pair | 6,960.34 | 6,954.17 | 6,958.03 | 6,950.82 | 6,784.10 |
| Fixed structural bank | 6,702.42 | 6,692.46 | 6,720.02 | 6,706.78 | 6,784.69 |
| Empty-start fitted H=8 | 6,584.31 | 6,534.58 | 6,610.45 | 6,607.36 | 6,861.88 |
| Fixed warm fitted reference | 7,285.53 | 6,523.17 | 8,047.17 | 6,597.73 | 6,871.74 |
| Unrestricted warm-start proposal | 6,577.36 | 6,525.78 | 6,599.80 | 6,601.23 | 6,900.90 |
| Fixed half mixture | 6,744.10 | 6,522.43 | 6,941.28 | 6,574.74 | 6,820.31 |
| Protected B=0.64 | 6,660.47 | 6,522.47 | 6,773.47 | 6,593.75 | 6,837.33 |
| Protected B=3.2 | 6,621.17 | 6,521.92 | 6,699.40 | 6,589.85 | 6,831.14 |
| Protected B=12.8 | 6,591.78 | 6,522.71 | 6,642.36 | 6,588.44 | 6,833.97 |
| B=3.2, gains discarded | 7,183.95 | 6,522.45 | 7,930.89 | 6,591.10 | 6,861.26 |
| Bayesian lane mixture | 6,601.67 | 6,522.37 | 6,627.45 | 6,575.59 | 6,817.93 |
| Generating probability | 6,525.09 | 6,518.74 | 6,529.55 | 6,513.66 | 6,723.72 |

### Delay 2, conditional expected cumulative log loss

| Model | Replacement | Persistent | Sign reversal | 16-block replacement | Weak emergence |
| --- | --- | --- | --- | --- | --- |
| Base q | 8,070.57 | 8,069.78 | 8,067.24 | 8,069.85 | 8,020.65 |
| Fixed warm pair | 6,971.09 | 6,967.99 | 6,973.56 | 6,967.96 | 6,799.18 |
| Fixed structural bank | 6,714.14 | 6,704.76 | 6,730.11 | 6,722.96 | 6,800.13 |
| Empty-start fitted H=8 | 6,592.37 | 6,549.58 | 6,615.17 | 6,626.26 | 6,872.97 |
| Fixed warm fitted reference | 7,302.94 | 6,538.30 | 8,068.90 | 6,615.06 | 6,882.31 |
| Unrestricted warm-start proposal | 6,584.99 | 6,540.53 | 6,603.71 | 6,617.22 | 6,913.75 |
| Fixed half mixture | 6,756.09 | 6,537.38 | 6,953.55 | 6,591.50 | 6,831.89 |
| Protected B=0.64 | 6,669.12 | 6,537.45 | 6,776.74 | 6,610.47 | 6,847.84 |
| Protected B=3.2 | 6,628.73 | 6,536.72 | 6,701.04 | 6,606.15 | 6,842.43 |
| Protected B=12.8 | 6,598.99 | 6,537.37 | 6,644.63 | 6,604.52 | 6,846.12 |
| B=3.2, gains discarded | 7,200.36 | 6,537.50 | 7,951.76 | 6,608.28 | 6,871.96 |
| Bayesian lane mixture | 6,609.63 | 6,537.32 | 6,630.93 | 6,592.29 | 6,829.74 |
| Generating probability | 6,535.32 | 6,532.39 | 6,537.65 | 6,532.35 | 6,740.07 |

### Delay 1, realized cumulative log loss

| Model | Replacement | Persistent | Sign reversal | 16-block replacement | Weak emergence |
| --- | --- | --- | --- | --- | --- |
| Base q | 8,081.84 | 8,077.09 | 8,077.36 | 8,076.62 | 8,030.52 |
| Fixed warm pair | 6,960.34 | 6,954.17 | 6,958.03 | 6,950.82 | 6,784.10 |
| Fixed structural bank | 6,697.69 | 6,689.91 | 6,715.38 | 6,697.42 | 6,783.64 |
| Empty-start fitted H=8 | 6,573.47 | 6,535.62 | 6,591.62 | 6,585.97 | 6,872.52 |
| Fixed warm fitted reference | 7,282.44 | 6,526.51 | 8,038.13 | 6,600.41 | 6,867.43 |
| Unrestricted warm-start proposal | 6,567.75 | 6,525.81 | 6,584.36 | 6,582.93 | 6,905.23 |
| Fixed half mixture | 6,734.10 | 6,523.93 | 6,938.36 | 6,568.19 | 6,819.71 |
| Protected B=0.64 | 6,613.10 | 6,523.97 | 6,675.75 | 6,590.57 | 6,832.89 |
| Protected B=3.2 | 6,587.74 | 6,523.44 | 6,630.05 | 6,585.52 | 6,831.36 |
| Protected B=12.8 | 6,571.94 | 6,524.64 | 6,599.78 | 6,582.68 | 6,838.13 |
| B=3.2, gains discarded | 7,139.77 | 6,525.53 | 7,868.30 | 6,589.71 | 6,856.33 |
| Bayesian lane mixture | 6,579.21 | 6,523.82 | 6,600.87 | 6,569.05 | 6,817.14 |
| Generating probability | 6,525.09 | 6,518.74 | 6,529.55 | 6,513.66 | 6,723.72 |

### Delay 1, conditional expected cumulative log loss

| Model | Replacement | Persistent | Sign reversal | 16-block replacement | Weak emergence |
| --- | --- | --- | --- | --- | --- |
| Base q | 8,070.57 | 8,069.78 | 8,067.24 | 8,069.85 | 8,020.65 |
| Fixed warm pair | 6,971.09 | 6,967.99 | 6,973.56 | 6,967.96 | 6,799.18 |
| Fixed structural bank | 6,711.49 | 6,704.89 | 6,724.22 | 6,716.51 | 6,800.02 |
| Empty-start fitted H=8 | 6,582.08 | 6,549.62 | 6,595.30 | 6,603.52 | 6,885.24 |
| Fixed warm fitted reference | 7,299.95 | 6,541.37 | 8,060.14 | 6,617.52 | 6,880.63 |
| Unrestricted warm-start proposal | 6,576.01 | 6,539.63 | 6,588.84 | 6,600.00 | 6,919.78 |
| Fixed half mixture | 6,746.22 | 6,538.26 | 6,950.83 | 6,585.12 | 6,833.55 |
| Protected B=0.64 | 6,619.88 | 6,538.38 | 6,675.91 | 6,606.73 | 6,846.96 |
| Protected B=3.2 | 6,595.17 | 6,537.67 | 6,631.94 | 6,601.95 | 6,846.04 |
| Protected B=12.8 | 6,579.82 | 6,538.52 | 6,602.62 | 6,599.35 | 6,853.07 |
| B=3.2, gains discarded | 7,155.71 | 6,540.02 | 7,889.00 | 6,606.67 | 6,869.72 |
| Bayesian lane mixture | 6,587.00 | 6,538.12 | 6,603.81 | 6,586.03 | 6,831.78 |
| Generating probability | 6,535.32 | 6,532.39 | 6,537.65 | 6,532.35 | 6,740.07 |

## Protected forecast against the fixed warm fitted reference

| Law | Delay | Realized difference [95% interval] | Lower / tied / higher | Expected difference [95% interval] |
| --- | --- | --- | --- | --- |
| Replacement | 2 | -664.36 [-699.13, -629.60] | 24/0/0 | -674.21 [-707.00, -641.42] |
| Replacement | 1 | -694.70 [-737.52, -651.89] | 24/0/0 | -704.79 [-748.19, -661.38] |
| Persistent | 2 | -1.24 [-2.44, -0.05] | 8/12/4 | -1.58 [-2.84, -0.32] |
| Persistent | 1 | -3.07 [-6.01, -0.13] | 9/9/6 | -3.70 [-7.09, -0.31] |
| Sign reversal | 2 | -1347.77 [-1413.08, -1282.47] | 24/0/0 | -1367.87 [-1433.31, -1302.42] |
| Sign reversal | 1 | -1408.07 [-1488.70, -1327.45] | 24/0/0 | -1428.20 [-1513.43, -1342.97] |
| 16-block replacement | 2 | -7.88 [-10.73, -5.03] | 21/0/3 | -8.91 [-11.72, -6.09] |
| 16-block replacement | 1 | -14.89 [-20.20, -9.59] | 21/0/3 | -15.58 [-22.17, -8.98] |
| Weak emergence | 2 | -40.60 [-54.13, -27.07] | 24/0/0 | -39.88 [-51.15, -28.61] |
| Weak emergence | 1 | -36.07 [-50.83, -21.31] | 24/0/0 | -34.60 [-45.72, -23.47] |

### Replacement by phase, delay 2

| Scored phase | Realized protected − reference | Expected protected − reference |
| --- | --- | --- |
| stable | +0.02 [-0.02, +0.06] | -0.01 [-0.03, +0.01] |
| early | -11.67 [-13.49, -9.86] | -11.86 [-13.61, -10.11] |
| late | -652.71 [-686.29, -619.13] | -662.34 [-693.94, -630.74] |
| changed | -664.38 [-699.16, -629.61] | -674.20 [-706.98, -641.41] |
| full | -664.36 [-699.13, -629.60] | -674.21 [-707.00, -641.42] |

### Replacement by phase, delay 1

| Scored phase | Realized protected − reference | Expected protected − reference |
| --- | --- | --- |
| stable | -0.05 [-0.24, +0.13] | -0.14 [-0.40, +0.11] |
| early | -27.68 [-32.20, -23.16] | -27.80 [-32.59, -23.02] |
| late | -666.97 [-706.80, -627.14] | -676.84 [-716.59, -637.09] |
| changed | -694.65 [-737.42, -651.88] | -704.64 [-747.93, -661.35] |
| full | -694.70 [-737.52, -651.89] | -704.79 [-748.19, -661.38] |

## Exposure and funding

The average exposure on divergent panels pools materially different original panel pairs across seeds. Minimum free capital and maximum excess are extrema over individual paths. Maximum excess includes observed and still-possible adverse outcomes on pending rows. Final gain is fixed-reference loss minus protected loss.

### Delay 2

| Law | Policy | Mean λ on divergence | Mean terminal gain | Lowest free capital | Largest all-completion excess | Mean gains discarded |
| --- | --- | --- | --- | --- | --- | --- |
| Replacement | Protected B=0.64 | 0.8416 | 625.06 | 0.146 | 0.49 | 0.00 |
| Replacement | Protected B=3.2 | 0.9018 | 664.36 | 0.725 | 2.47 | 0.00 |
| Replacement | Protected B=12.8 | 0.9547 | 693.76 | 2.86 | 9.94 | 0.00 |
| Replacement | B=3.2, gains discarded | 0.0708 | 101.58 | 0.693 | 2.47 | 101.68 |
| Persistent | Protected B=0.64 | 0.2085 | 0.70 | 0.16 | 0.48 | 0.00 |
| Persistent | Protected B=3.2 | 0.5072 | 1.24 | 0.761 | 2.44 | 0.00 |
| Persistent | Protected B=12.8 | 0.8608 | 0.46 | 1.99 | 10.81 | 0.00 |
| Persistent | B=3.2, gains discarded | 0.1982 | 0.72 | 0.0926 | 2.40 | 1.73 |
| Sign reversal | Protected B=0.64 | 0.8413 | 1,273.70 | 0.0991 | 0.54 | 0.00 |
| Sign reversal | Protected B=3.2 | 0.8976 | 1,347.77 | 0.494 | 2.71 | 0.00 |
| Sign reversal | Protected B=12.8 | 0.9472 | 1,404.81 | 1.95 | 10.85 | 0.00 |
| Sign reversal | B=3.2, gains discarded | 0.0395 | 116.28 | 0.494 | 2.71 | 116.37 |
| 16-block replacement | Protected B=0.64 | 0.4734 | 3.98 | 0.146 | 0.49 | 0.00 |
| 16-block replacement | Protected B=3.2 | 0.7858 | 7.88 | 0.559 | 2.64 | 0.00 |
| 16-block replacement | Protected B=12.8 | 0.9330 | 9.29 | 2.86 | 9.94 | 0.00 |
| 16-block replacement | B=3.2, gains discarded | 0.2053 | 6.63 | 0.0356 | 2.47 | 9.44 |
| Weak emergence | Protected B=0.64 | 0.3033 | 34.41 | 0.154 | 0.49 | 0.00 |
| Weak emergence | Protected B=3.2 | 0.4835 | 40.60 | 0.755 | 2.44 | 0.00 |
| Weak emergence | Protected B=12.8 | 0.6584 | 37.77 | 2.55 | 10.25 | 0.00 |
| Weak emergence | B=3.2, gains discarded | 0.0481 | 10.48 | 0.089 | 2.40 | 12.83 |

### Delay 1

| Law | Policy | Mean λ on divergence | Mean terminal gain | Lowest free capital | Largest all-completion excess | Mean gains discarded |
| --- | --- | --- | --- | --- | --- | --- |
| Replacement | Protected B=0.64 | 0.8997 | 669.34 | 0.16 | 0.48 | 0.00 |
| Replacement | Protected B=3.2 | 0.9448 | 694.70 | 0.786 | 2.41 | 0.00 |
| Replacement | Protected B=12.8 | 0.9786 | 710.50 | 2.95 | 9.85 | 0.00 |
| Replacement | B=3.2, gains discarded | 0.1039 | 142.67 | 0.697 | 2.36 | 142.84 |
| Persistent | Protected B=0.64 | 0.3852 | 2.54 | 0.0534 | 0.59 | 0.00 |
| Persistent | Protected B=3.2 | 0.7753 | 3.07 | 0.28 | 2.92 | 0.00 |
| Persistent | Protected B=12.8 | 0.9640 | 1.87 | 2.62 | 10.18 | 0.00 |
| Persistent | B=3.2, gains discarded | 0.2785 | 0.98 | 0.0317 | 1.99 | 2.50 |
| Sign reversal | Protected B=0.64 | 0.9068 | 1,362.38 | 0.227 | 0.41 | 0.00 |
| Sign reversal | Protected B=3.2 | 0.9472 | 1,408.07 | 1.13 | 2.07 | 0.00 |
| Sign reversal | Protected B=12.8 | 0.9783 | 1,438.35 | 4.98 | 7.82 | 0.00 |
| Sign reversal | B=3.2, gains discarded | 0.0623 | 169.82 | 1.12 | 2.06 | 169.94 |
| 16-block replacement | Protected B=0.64 | 0.7290 | 9.84 | 0.16 | 0.48 | 0.00 |
| 16-block replacement | Protected B=3.2 | 0.9019 | 14.89 | 0.786 | 2.41 | 0.00 |
| 16-block replacement | Protected B=12.8 | 0.9726 | 17.73 | 2.49 | 10.31 | 0.00 |
| 16-block replacement | B=3.2, gains discarded | 0.1998 | 10.70 | 0.0102 | 2.36 | 13.67 |
| Weak emergence | Protected B=0.64 | 0.4427 | 34.54 | 0.253 | 0.39 | 0.00 |
| Weak emergence | Protected B=3.2 | 0.5772 | 36.07 | 1.01 | 2.19 | 0.00 |
| Weak emergence | Protected B=12.8 | 0.7032 | 29.30 | 2.33 | 10.47 | 0.00 |
| Weak emergence | B=3.2, gains discarded | 0.0522 | 11.10 | 0.0303 | 1.80 | 13.84 |

## Endpoint fit, reviews and service

Proposal and reference share their initial warm state at both clocks. True residual service here requires physical identity. Signed amplitude and full-cube squared logit error are recorded per seed. Gate counts below are totals across all 24 seeds.

| Law | Delay | Fixed match after change | Proposal match after change | Nominations | Installs | False nonempty on install | Terminal crossings | Discarded shadow panels |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Replacement | 2 | 0.0% | 94.1% | 645 | 75 | 23 | 0 | 216 |
| Replacement | 1 | 0.0% | 95.2% | 776 | 83 | 29 | 0 | 0 |
| Persistent | 2 | 100.0% | 99.8% | 615 | 29 | 3 | 1 | 165 |
| Persistent | 1 | 100.0% | 100.0% | 713 | 29 | 0 | 0 | 0 |
| Sign reversal | 2 | 100.0% | 98.2% | 651 | 81 | 24 | 0 | 221 |
| Sign reversal | 1 | 100.0% | 97.9% | 784 | 98 | 32 | 0 | 0 |
| 16-block replacement | 2 | 90.0% | 89.3% | 675 | 107 | 30 | 1 | 261 |
| 16-block replacement | 1 | 90.0% | 91.5% | 795 | 129 | 44 | 0 | 0 |
| Weak emergence | 2 | 0.0% | 40.0% | 1107 | 358 | 312 | 5 | 977 |
| Weak emergence | 1 | 0.0% | 38.1% | 1402 | 454 | 406 | 2 | 0 |

## Where the replacement gain came from

Within each of the three partitions the row counts sum to 12,288 and the gain sums to fixed minus protected. Support means the correct physical residual identity on the issued panel.

| Delay | Subset | Cases per seed | Observed gain | Expected gain |
| --- | --- | --- | --- | --- |
| 2 | proposal above | 4,970.88 | 334.77 | 338.10 |
| 2 | proposal below | 4,930.46 | 329.60 | 336.11 |
| 2 | equal probability | 2,386.67 | 0.00 | 0.00 |
| 2 | equal function | 2,386.67 | 0.00 | 0.00 |
| 2 | different function | 9,901.33 | 664.36 | 674.21 |
| 2 | both match target | 2,048.00 | -0.02 | 0.01 |
| 2 | reference only matches | 0.00 | 0.00 | 0.00 |
| 2 | proposal only matches | 9,634.67 | 662.36 | 671.49 |
| 2 | neither matches | 605.33 | 2.03 | 2.70 |
| 1 | proposal above | 5,053.38 | 351.10 | 353.64 |
| 1 | proposal below | 5,034.62 | 343.61 | 351.15 |
| 1 | equal probability | 2,200.00 | 0.00 | 0.00 |
| 1 | equal function | 2,200.00 | 0.00 | 0.00 |
| 1 | different function | 10,088.00 | 694.70 | 704.79 |
| 1 | both match target | 2,048.00 | 0.05 | 0.14 |
| 1 | reference only matches | 0.00 | 0.00 | 0.00 |
| 1 | proposal only matches | 9,749.33 | 691.27 | 700.99 |
| 1 | neither matches | 490.67 | 3.38 | 3.66 |

## Consequences for the synthetic schedule

Every method selected three rows per 64-case panel, one row at most per two-row slot. Each seed therefore selected 576 rows during the scored window. The schedule comparison shares the initial tie order across methods.

| Law | Delay | Policy | Panels with changed selections | Additional covered events | Expected additional events |
| --- | --- | --- | --- | --- | --- |
| Replacement | 2 | Protected B=3.2 | +139.38 [+137.53, +141.22] | +28.88 [+25.69, +32.06] | +29.38 [+28.51, +30.25] |
| Replacement | 2 | Unrestricted warm-start proposal | +147.54 [+145.97, +149.11] | +31.25 [+27.94, +34.56] | +31.35 [+30.40, +32.31] |
| Replacement | 2 | Bayesian lane mixture | +134.92 [+132.94, +136.89] | +29.88 [+26.27, +33.48] | +30.56 [+29.61, +31.50] |
| Replacement | 1 | Protected B=3.2 | +144.67 [+142.80, +146.53] | +30.92 [+27.64, +34.20] | +30.92 [+29.96, +31.88] |
| Replacement | 1 | Unrestricted warm-start proposal | +148.58 [+146.97, +150.20] | +31.29 [+27.79, +34.79] | +31.60 [+30.63, +32.56] |
| Replacement | 1 | Bayesian lane mixture | +137.08 [+135.16, +139.01] | +30.58 [+26.94, +34.23] | +31.36 [+30.43, +32.29] |
| Persistent | 2 | Protected B=3.2 | +0.25 [-0.11, +0.61] | -0.04 [-0.12, +0.04] | +0.00 [-0.00, +0.00] |
| Persistent | 2 | Unrestricted warm-start proposal | +0.67 [-0.09, +1.42] | -0.04 [-0.23, +0.14] | -0.07 [-0.19, +0.05] |
| Persistent | 2 | Bayesian lane mixture | +0.25 [-0.16, +0.66] | +0.00 [-0.12, +0.12] | -0.01 [-0.02, +0.01] |
| Persistent | 1 | Protected B=3.2 | +0.21 [-0.03, +0.44] | +0.08 [-0.08, +0.25] | +0.00 [-0.00, +0.00] |
| Persistent | 1 | Unrestricted warm-start proposal | +0.33 [+0.08, +0.59] | +0.04 [-0.14, +0.23] | -0.00 [-0.01, +0.00] |
| Persistent | 1 | Bayesian lane mixture | +0.25 [+0.01, +0.49] | +0.08 [-0.08, +0.25] | +0.00 [-0.00, +0.00] |
| Sign reversal | 2 | Protected B=3.2 | +141.21 [+140.33, +142.08] | +57.33 [+53.65, +61.01] | +57.82 [+57.10, +58.53] |
| Sign reversal | 2 | Unrestricted warm-start proposal | +154.71 [+154.26, +155.16] | +63.92 [+60.23, +67.60] | +63.55 [+62.82, +64.29] |
| Sign reversal | 2 | Bayesian lane mixture | +152.50 [+151.80, +153.20] | +62.83 [+59.14, +66.53] | +62.44 [+61.64, +63.23] |
| Sign reversal | 1 | Protected B=3.2 | +150.29 [+149.11, +151.47] | +62.29 [+58.43, +66.16] | +61.73 [+60.92, +62.54] |
| Sign reversal | 1 | Unrestricted warm-start proposal | +156.50 [+155.69, +157.31] | +65.00 [+61.17, +68.83] | +64.34 [+63.58, +65.09] |
| Sign reversal | 1 | Bayesian lane mixture | +155.04 [+154.26, +155.82] | +64.42 [+60.62, +68.21] | +63.61 [+62.82, +64.40] |
| 16-block replacement | 2 | Protected B=3.2 | +9.17 [+8.29, +10.05] | +1.29 [+0.61, +1.97] | +0.65 [+0.52, +0.79] |
| 16-block replacement | 2 | Unrestricted warm-start proposal | +18.54 [+17.53, +19.56] | -0.08 [-1.20, +1.04] | -0.35 [-0.64, -0.06] |
| 16-block replacement | 2 | Bayesian lane mixture | +13.75 [+12.41, +15.09] | +1.21 [+0.24, +2.18] | +0.67 [+0.50, +0.85] |
| 16-block replacement | 1 | Protected B=3.2 | +12.46 [+10.64, +14.28] | +1.17 [+0.37, +1.96] | +0.60 [+0.37, +0.83] |
| 16-block replacement | 1 | Unrestricted warm-start proposal | +17.29 [+15.24, +19.35] | +0.50 [-0.94, +1.94] | +0.35 [-0.08, +0.77] |
| 16-block replacement | 1 | Bayesian lane mixture | +14.54 [+13.07, +16.02] | +1.71 [+0.70, +2.72] | +0.99 [+0.76, +1.22] |
| Weak emergence | 2 | Protected B=3.2 | +110.92 [+103.84, +117.99] | +3.42 [+0.86, +5.97] | +2.89 [+2.14, +3.64] |
| Weak emergence | 2 | Unrestricted warm-start proposal | +159.62 [+154.04, +165.21] | +2.58 [-1.04, +6.21] | +0.60 [-0.67, +1.86] |
| Weak emergence | 2 | Bayesian lane mixture | +125.08 [+119.67, +130.50] | +4.17 [+1.48, +6.85] | +3.60 [+2.63, +4.58] |
| Weak emergence | 1 | Protected B=3.2 | +123.88 [+117.25, +130.50] | +1.83 [-1.27, +4.94] | +2.82 [+1.99, +3.64] |
| Weak emergence | 1 | Unrestricted warm-start proposal | +162.83 [+157.08, +168.59] | +1.29 [-2.12, +4.70] | +0.71 [-0.46, +1.88] |
| Weak emergence | 1 | Bayesian lane mixture | +111.92 [+105.31, +118.53] | +2.67 [+0.04, +5.30] | +3.04 [+2.06, +4.02] |

[Original case archives](controlled.json) · [All paired intervals](paired_intervals.csv) · [Every protection prefix](capital_prefixes.csv.gz) · [Per-seed exposure](exposure.csv) · [Endpoint fit](endpoint_service.csv) · [Decisions and subsequent service](reviews.csv) · [Complete schedules](shift_schedules.npz)
