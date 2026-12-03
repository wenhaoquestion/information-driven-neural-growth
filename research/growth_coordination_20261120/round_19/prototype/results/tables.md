# Exclusive-direction assignments and joint forecasts

Means use all 24 paired seeds. The full scored window contains 12,288 physical hours per seed and 1,152 assignments. Hit gains above zero and loss changes below zero favor the policy on the left. Intervals use 1.96 sample standard errors of the per-seed difference.

## Growing conditional tree minus conditional root refitting

| Law | Delay | Exclusive hits | Gain / tie / loss | Expected exclusive hits | Hits on base hours | Busy hits | Joint NLL change |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Heterogeneous direction | 2 | +140.33 [+132.64, +148.03] | 24/0/0 | +138.14 [+133.21, +143.07] | +79.21 [+69.49, +88.92] | +51.58 [+43.76, +59.41] | -457.04 [-487.30, -426.78] |
| Heterogeneous direction | 1 | +136.62 [+128.40, +144.85] | 24/0/0 | +136.02 [+131.96, +140.08] | +81.71 [+72.91, +90.50] | +59.75 [+54.05, +65.45] | -462.51 [-479.63, -445.39] |
| Uniform direction | 2 | -7.25 [-12.10, -2.40] | 4/2/18 | -1.66 [-4.11, +0.78] | -6.46 [-8.94, -3.97] | +0.04 [-2.63, +2.72] | +44.76 [+32.27, +57.26] |
| Uniform direction | 1 | -1.92 [-7.06, +3.23] | 8/0/16 | -0.95 [-2.02, +0.12] | -3.58 [-5.53, -1.64] | +1.96 [-2.42, +6.34] | +46.15 [+37.24, +55.06] |
| Hidden interaction | 2 | +12.46 [-5.36, +30.27] | 9/2/13 | +16.15 [-1.65, +33.96] | +1.08 [-10.60, +12.77] | +4.88 [-2.41, +12.16] | -40.07 [-105.33, +25.18] |
| Hidden interaction | 1 | +6.54 [-9.20, +22.28] | 9/1/14 | +8.24 [-8.41, +24.90] | -3.29 [-14.19, +7.61] | +2.71 [-6.09, +11.51] | +0.37 [-60.67, +61.42] |
| Shared volume | 2 | -3.88 [-8.85, +1.10] | 7/7/10 | -2.56 [-7.11, +1.98] | -10.00 [-15.91, -4.09] | -1.33 [-4.43, +1.76] | +23.16 [+11.80, +34.52] |
| Shared volume | 1 | -8.58 [-14.27, -2.90] | 5/3/16 | -1.85 [-6.11, +2.41] | -11.17 [-15.95, -6.38] | -1.38 [-5.83, +3.08] | +33.63 [+20.99, +46.27] |
| Stationary | 2 | +0.50 [-5.26, +6.26] | 10/3/11 | -0.51 [-4.95, +3.93] | -14.21 [-20.32, -8.10] | +0.42 [-4.19, +5.02] | +34.48 [+21.01, +47.94] |
| Stationary | 1 | -8.46 [-14.75, -2.17] | 4/4/16 | -4.96 [-10.35, +0.44] | -13.00 [-18.00, -8.00] | +2.54 [-3.86, +8.95] | +43.35 [+31.34, +55.36] |

## Primary change by phase

### 2-block feedback

| Window | Exclusive gain | Expected gain | Same assignments | Switched direction | New hours | Flip gain | Hits on new | Hits on dropped |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full | +140.33 [+132.64, +148.03] | +138.14 [+133.21, +143.07] | 449.88 | 4.79 | 697.33 | 0.92 | 371.75 | 232.33 |
| stable | -0.79 [-1.88, +0.30] | -0.33 [-0.82, +0.17] | 173.92 | 0.00 | 18.08 | 0.00 | 6.33 | 7.12 |
| early | +6.54 [+5.03, +8.06] | +7.17 [+6.35, +7.99] | 44.92 | 0.46 | 50.62 | -0.08 | 24.29 | 17.67 |
| late | +134.58 [+127.43, +141.74] | +131.30 [+126.43, +136.18] | 231.04 | 4.33 | 628.62 | 1.00 | 341.12 | 207.54 |
| changed | +141.12 [+133.30, +148.95] | +138.47 [+133.58, +143.36] | 275.96 | 4.79 | 679.25 | 0.92 | 365.42 | 225.21 |

### 1-block feedback

| Window | Exclusive gain | Expected gain | Same assignments | Switched direction | New hours | Flip gain | Hits on new | Hits on dropped |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full | +136.62 [+128.40, +144.85] | +136.02 [+131.96, +140.08] | 474.33 | 2.54 | 675.12 | 0.58 | 356.58 | 220.54 |
| stable | -0.67 [-1.81, +0.48] | -0.38 [-0.91, +0.16] | 166.92 | 0.00 | 25.08 | 0.00 | 9.62 | 10.29 |
| early | +7.88 [+5.90, +9.85] | +8.90 [+7.77, +10.03] | 42.08 | 0.12 | 53.79 | 0.00 | 26.46 | 18.58 |
| late | +129.42 [+121.94, +136.90] | +127.50 [+123.98, +131.02] | 265.33 | 2.42 | 596.25 | 0.58 | 320.50 | 191.67 |
| changed | +137.29 [+129.22, +145.36] | +136.40 [+132.49, +140.31] | 307.42 | 2.54 | 650.04 | 0.58 | 346.96 | 210.25 |

## All policy scores with 2-block feedback

### Realized exclusive hits

| Policy | Heterogeneous direction | Uniform direction | Hidden interaction | Shared volume | Stationary |
| --- | --- | --- | --- | --- | --- |
| Joint base | 456.75 | 315.21 | 459.96 | 417.50 | 473.71 |
| Fixed warm root | 451.50 | 396.79 | 453.38 | 411.54 | 466.25 |
| Fixed warm tree | 423.42 | 381.83 | 436.96 | 394.12 | 451.25 |
| Refit warm topology | 488.17 | 566.67 | 451.83 | 401.46 | 456.62 |
| Immediate tree | 586.00 | 569.42 | 468.12 | 397.33 | 456.71 |
| Conditional tree | 591.25 | 574.12 | 465.92 | 408.21 | 466.71 |
| Conditional root | 450.92 | 581.38 | 453.46 | 412.08 | 466.21 |
| Marginal-score tree | 587.83 | 573.21 | 452.71 | 411.17 | 465.42 |
| Marginal-score root | 451.25 | 578.79 | 452.92 | 409.62 | 465.58 |
| Fixed stump bank | 592.79 | 577.50 | 454.92 | 413.96 | 468.38 |
| Named predicates | 594.83 | 581.38 | 500.17 | 412.08 | 466.21 |
| Independent marginals | 456.75 | 315.21 | 459.96 | 417.50 | 473.71 |
| Generating law | 604.08 | 588.50 | 600.33 | 417.50 | 473.71 |

### Expected exclusive hits

| Policy | Heterogeneous direction | Uniform direction | Hidden interaction | Shared volume | Stationary |
| --- | --- | --- | --- | --- | --- |
| Joint base | 456.96 | 315.31 | 460.15 | 414.94 | 473.47 |
| Fixed warm root | 448.93 | 391.00 | 450.96 | 405.34 | 462.51 |
| Fixed warm tree | 429.16 | 386.31 | 442.33 | 398.97 | 455.25 |
| Refit warm topology | 489.86 | 567.90 | 456.13 | 402.25 | 460.26 |
| Immediate tree | 583.71 | 570.98 | 465.30 | 395.40 | 453.60 |
| Conditional tree | 585.91 | 570.99 | 466.46 | 402.74 | 462.26 |
| Conditional root | 447.77 | 572.65 | 450.31 | 405.31 | 462.77 |
| Marginal-score tree | 584.26 | 569.58 | 449.93 | 405.06 | 462.19 |
| Marginal-score root | 448.29 | 571.41 | 450.74 | 404.05 | 462.80 |
| Fixed stump bank | 591.77 | 575.59 | 457.13 | 412.41 | 471.28 |
| Named predicates | 591.32 | 572.65 | 498.08 | 405.31 | 462.77 |
| Independent marginals | 456.96 | 315.31 | 460.15 | 414.94 | 473.47 |
| Generating law | 601.22 | 581.13 | 601.24 | 414.94 | 473.47 |

### Realized hits on fixed base hours

| Policy | Heterogeneous direction | Uniform direction | Hidden interaction | Shared volume | Stationary |
| --- | --- | --- | --- | --- | --- |
| Joint base | 456.75 | 315.21 | 459.96 | 417.50 | 473.71 |
| Fixed warm root | 456.75 | 315.21 | 459.96 | 417.50 | 473.71 |
| Fixed warm tree | 427.12 | 338.92 | 434.08 | 391.50 | 444.92 |
| Refit warm topology | 462.12 | 467.83 | 450.33 | 398.88 | 458.46 |
| Immediate tree | 530.58 | 465.62 | 444.25 | 379.00 | 438.67 |
| Conditional tree | 535.75 | 477.46 | 461.04 | 407.50 | 459.50 |
| Conditional root | 456.54 | 483.92 | 459.96 | 417.50 | 473.71 |
| Marginal-score tree | 539.00 | 476.25 | 454.38 | 416.75 | 470.83 |
| Marginal-score root | 456.75 | 480.92 | 459.96 | 417.50 | 473.71 |
| Fixed stump bank | 534.21 | 476.04 | 460.38 | 416.92 | 472.54 |
| Named predicates | 540.67 | 483.92 | 491.21 | 417.50 | 473.71 |
| Independent marginals | 456.75 | 315.21 | 459.96 | 417.50 | 473.71 |
| Generating law | 546.04 | 490.50 | 547.08 | 417.50 | 473.71 |

### Old busy-direction hits

| Policy | Heterogeneous direction | Uniform direction | Hidden interaction | Shared volume | Stationary |
| --- | --- | --- | --- | --- | --- |
| Joint base | 762.71 | 826.75 | 763.88 | 915.33 | 771.12 |
| Fixed warm root | 761.75 | 783.04 | 762.79 | 913.54 | 767.62 |
| Fixed warm tree | 752.42 | 775.71 | 757.67 | 911.21 | 765.75 |
| Refit warm topology | 773.25 | 823.75 | 757.92 | 913.79 | 767.54 |
| Immediate tree | 820.75 | 826.00 | 765.83 | 907.88 | 760.17 |
| Conditional tree | 815.17 | 824.21 | 767.12 | 911.17 | 767.17 |
| Conditional root | 763.58 | 824.17 | 762.25 | 912.50 | 766.75 |
| Marginal-score tree | 820.54 | 825.12 | 762.42 | 914.17 | 768.21 |
| Marginal-score root | 762.08 | 824.00 | 762.50 | 914.12 | 766.83 |
| Fixed stump bank | 823.79 | 829.71 | 764.88 | 917.50 | 772.17 |
| Named predicates | 822.25 | 824.17 | 783.79 | 912.50 | 766.75 |
| Independent marginals | 762.71 | 826.75 | 763.88 | 915.33 | 771.12 |
| Generating law | 826.92 | 826.75 | 826.50 | 915.33 | 771.12 |

### Joint loss, nats per intended hour

| Policy | Heterogeneous direction | Uniform direction | Hidden interaction | Shared volume | Stationary |
| --- | --- | --- | --- | --- | --- |
| Joint base | 1.26788 | 1.27146 | 1.26806 | 1.22679 | 1.26525 |
| Fixed warm root | 1.26878 | 1.27379 | 1.26899 | 1.22755 | 1.26618 |
| Fixed warm tree | 1.27797 | 1.28140 | 1.27614 | 1.23301 | 1.27304 |
| Refit warm topology | 1.26451 | 1.23679 | 1.27104 | 1.23063 | 1.26927 |
| Immediate tree | 1.23498 | 1.23936 | 1.27363 | 1.24045 | 1.27861 |
| Conditional tree | 1.23146 | 1.23346 | 1.26544 | 1.22933 | 1.26882 |
| Conditional root | 1.26865 | 1.22982 | 1.26870 | 1.22745 | 1.26601 |
| Marginal-score tree | 1.23075 | 1.23528 | 1.26969 | 1.22755 | 1.26652 |
| Marginal-score root | 1.26879 | 1.23032 | 1.26893 | 1.22741 | 1.26621 |
| Fixed stump bank | 1.23041 | 1.23217 | 1.26860 | 1.22733 | 1.26578 |
| Named predicates | 1.22751 | 1.22982 | 1.25562 | 1.22745 | 1.26601 |
| Independent marginals | 1.33534 | 1.34200 | 1.33550 | 1.27587 | 1.33228 |
| Generating law | 1.22424 | 1.22738 | 1.22443 | 1.14811 | 1.26525 |

### Marginal loss, nats per intended hour

| Policy | Heterogeneous direction | Uniform direction | Hidden interaction | Shared volume | Stationary |
| --- | --- | --- | --- | --- | --- |
| Joint base | 0.66767 | 0.67100 | 0.66775 | 0.63793 | 0.66614 |
| Fixed warm root | 0.66818 | 0.67231 | 0.66828 | 0.63847 | 0.66666 |
| Fixed warm tree | 0.67315 | 0.67635 | 0.67217 | 0.64222 | 0.67043 |
| Refit warm topology | 0.66568 | 0.65118 | 0.66936 | 0.64057 | 0.66836 |
| Immediate tree | 0.64898 | 0.65245 | 0.67037 | 0.64713 | 0.67318 |
| Conditional tree | 0.64732 | 0.64942 | 0.66631 | 0.63973 | 0.66811 |
| Conditional root | 0.66811 | 0.64755 | 0.66810 | 0.63838 | 0.66658 |
| Marginal-score tree | 0.64697 | 0.65034 | 0.66867 | 0.63847 | 0.66687 |
| Marginal-score root | 0.66818 | 0.64784 | 0.66825 | 0.63837 | 0.66668 |
| Fixed stump bank | 0.64673 | 0.64878 | 0.66805 | 0.63830 | 0.66643 |
| Named predicates | 0.64533 | 0.64755 | 0.66072 | 0.63838 | 0.66658 |
| Independent marginals | 0.66767 | 0.67100 | 0.66775 | 0.63793 | 0.66614 |
| Generating law | 0.64354 | 0.64618 | 0.64363 | 0.60350 | 0.66614 |

### Conditional loss, nats per discordant pair

| Policy | Heterogeneous direction | Uniform direction | Hidden interaction | Shared volume | Stationary |
| --- | --- | --- | --- | --- | --- |
| Joint base | 0.68244 | 0.68984 | 0.68282 | 0.67701 | 0.67702 |
| Fixed warm root | 0.68431 | 0.69467 | 0.68474 | 0.67900 | 0.67894 |
| Fixed warm tree | 0.70329 | 0.71037 | 0.69951 | 0.69311 | 0.69310 |
| Refit warm topology | 0.67545 | 0.61826 | 0.68897 | 0.68696 | 0.68531 |
| Immediate tree | 0.61453 | 0.62358 | 0.69431 | 0.71237 | 0.70460 |
| Conditional tree | 0.60728 | 0.61141 | 0.67744 | 0.68361 | 0.68440 |
| Conditional root | 0.68404 | 0.60388 | 0.68415 | 0.67873 | 0.67859 |
| Marginal-score tree | 0.60579 | 0.61518 | 0.68619 | 0.67900 | 0.67965 |
| Marginal-score root | 0.68433 | 0.60493 | 0.68463 | 0.67862 | 0.67901 |
| Fixed stump bank | 0.60511 | 0.60873 | 0.68394 | 0.67843 | 0.67810 |
| Named predicates | 0.59911 | 0.60388 | 0.65706 | 0.67873 | 0.67859 |
| Independent marginals | 0.68550 | 0.69926 | 0.68584 | 0.67914 | 0.67919 |
| Generating law | 0.59235 | 0.59886 | 0.59276 | 0.67701 | 0.67702 |

## All policy scores with 1-block feedback

### Realized exclusive hits

| Policy | Heterogeneous direction | Uniform direction | Hidden interaction | Shared volume | Stationary |
| --- | --- | --- | --- | --- | --- |
| Joint base | 456.75 | 315.21 | 459.96 | 417.50 | 473.71 |
| Fixed warm root | 453.29 | 371.88 | 454.83 | 412.83 | 468.42 |
| Fixed warm tree | 446.25 | 397.25 | 443.67 | 403.58 | 459.33 |
| Refit warm topology | 499.12 | 575.04 | 451.92 | 406.00 | 463.17 |
| Immediate tree | 588.04 | 576.00 | 451.58 | 397.75 | 457.71 |
| Conditional tree | 589.42 | 581.17 | 459.92 | 403.88 | 459.79 |
| Conditional root | 452.79 | 583.08 | 453.38 | 412.46 | 468.25 |
| Marginal-score tree | 585.92 | 573.75 | 465.46 | 411.21 | 468.38 |
| Marginal-score root | 453.58 | 580.92 | 455.17 | 410.92 | 467.96 |
| Fixed stump bank | 588.42 | 576.50 | 454.21 | 413.25 | 469.50 |
| Named predicates | 596.83 | 583.08 | 514.33 | 412.46 | 468.25 |
| Independent marginals | 456.75 | 315.21 | 459.96 | 417.50 | 473.71 |
| Generating law | 604.08 | 588.50 | 600.33 | 417.50 | 473.71 |

### Expected exclusive hits

| Policy | Heterogeneous direction | Uniform direction | Hidden interaction | Shared volume | Stationary |
| --- | --- | --- | --- | --- | --- |
| Joint base | 456.96 | 315.31 | 460.15 | 414.94 | 473.47 |
| Fixed warm root | 451.04 | 369.36 | 453.90 | 408.08 | 465.64 |
| Fixed warm tree | 447.64 | 396.10 | 447.55 | 402.77 | 459.58 |
| Refit warm topology | 497.40 | 571.01 | 449.33 | 404.46 | 461.88 |
| Immediate tree | 584.86 | 572.94 | 452.32 | 395.67 | 453.98 |
| Conditional tree | 586.74 | 574.51 | 460.17 | 404.95 | 459.00 |
| Conditional root | 450.71 | 575.46 | 451.93 | 406.80 | 463.96 |
| Marginal-score tree | 584.53 | 572.20 | 462.78 | 407.28 | 466.39 |
| Marginal-score root | 450.96 | 573.38 | 454.52 | 407.82 | 465.14 |
| Fixed stump bank | 592.63 | 577.15 | 457.34 | 412.38 | 471.23 |
| Named predicates | 593.37 | 575.46 | 513.24 | 406.80 | 463.96 |
| Independent marginals | 456.96 | 315.31 | 460.15 | 414.94 | 473.47 |
| Generating law | 601.22 | 581.13 | 601.24 | 414.94 | 473.47 |

### Realized hits on fixed base hours

| Policy | Heterogeneous direction | Uniform direction | Hidden interaction | Shared volume | Stationary |
| --- | --- | --- | --- | --- | --- |
| Joint base | 456.75 | 315.21 | 459.96 | 417.50 | 473.71 |
| Fixed warm root | 456.75 | 315.21 | 459.96 | 417.50 | 473.71 |
| Fixed warm tree | 437.33 | 347.62 | 434.88 | 389.92 | 442.62 |
| Refit warm topology | 469.88 | 472.42 | 445.54 | 404.88 | 462.38 |
| Immediate tree | 530.33 | 464.38 | 434.58 | 381.38 | 434.42 |
| Conditional tree | 538.46 | 482.08 | 456.67 | 405.42 | 460.71 |
| Conditional root | 456.75 | 485.67 | 459.96 | 416.58 | 473.71 |
| Marginal-score tree | 539.92 | 471.29 | 464.46 | 414.71 | 471.79 |
| Marginal-score root | 456.75 | 483.92 | 459.96 | 417.50 | 473.71 |
| Fixed stump bank | 532.79 | 473.21 | 458.75 | 415.29 | 472.08 |
| Named predicates | 542.17 | 485.67 | 491.17 | 416.58 | 473.71 |
| Independent marginals | 456.75 | 315.21 | 459.96 | 417.50 | 473.71 |
| Generating law | 546.04 | 490.50 | 547.08 | 417.50 | 473.71 |

### Old busy-direction hits

| Policy | Heterogeneous direction | Uniform direction | Hidden interaction | Shared volume | Stationary |
| --- | --- | --- | --- | --- | --- |
| Joint base | 762.71 | 826.75 | 763.88 | 915.33 | 771.12 |
| Fixed warm root | 758.04 | 768.79 | 758.83 | 912.00 | 762.92 |
| Fixed warm tree | 765.67 | 779.62 | 765.08 | 914.17 | 769.75 |
| Refit warm topology | 780.12 | 820.92 | 761.67 | 914.79 | 765.00 |
| Immediate tree | 820.62 | 824.50 | 762.58 | 909.46 | 763.83 |
| Conditional tree | 818.33 | 825.04 | 764.79 | 911.46 | 765.50 |
| Conditional root | 758.58 | 823.08 | 762.08 | 912.83 | 762.96 |
| Marginal-score tree | 818.92 | 822.17 | 761.88 | 911.92 | 762.67 |
| Marginal-score root | 759.00 | 822.54 | 758.42 | 911.67 | 763.04 |
| Fixed stump bank | 820.92 | 825.75 | 764.42 | 916.71 | 771.92 |
| Named predicates | 822.38 | 823.08 | 787.29 | 912.83 | 762.96 |
| Independent marginals | 762.71 | 826.75 | 763.88 | 915.33 | 771.12 |
| Generating law | 826.92 | 826.75 | 826.50 | 915.33 | 771.12 |

### Joint loss, nats per intended hour

| Policy | Heterogeneous direction | Uniform direction | Hidden interaction | Shared volume | Stationary |
| --- | --- | --- | --- | --- | --- |
| Joint base | 1.26788 | 1.27146 | 1.26806 | 1.22679 | 1.26525 |
| Fixed warm root | 1.26864 | 1.27503 | 1.26883 | 1.22743 | 1.26603 |
| Fixed warm tree | 1.27551 | 1.28179 | 1.27632 | 1.23325 | 1.27324 |
| Refit warm topology | 1.26305 | 1.23469 | 1.27192 | 1.23032 | 1.26940 |
| Immediate tree | 1.23474 | 1.23909 | 1.27760 | 1.23988 | 1.27853 |
| Conditional tree | 1.23088 | 1.23297 | 1.26868 | 1.23029 | 1.26930 |
| Conditional root | 1.26852 | 1.22921 | 1.26865 | 1.22755 | 1.26577 |
| Marginal-score tree | 1.23087 | 1.23436 | 1.26614 | 1.22782 | 1.26640 |
| Marginal-score root | 1.26877 | 1.22934 | 1.26899 | 1.22743 | 1.26593 |
| Fixed stump bank | 1.23021 | 1.23215 | 1.26865 | 1.22741 | 1.26583 |
| Named predicates | 1.22698 | 1.22921 | 1.25186 | 1.22755 | 1.26577 |
| Independent marginals | 1.33534 | 1.34200 | 1.33550 | 1.27587 | 1.33228 |
| Generating law | 1.22424 | 1.22738 | 1.22443 | 1.14811 | 1.26525 |

### Marginal loss, nats per intended hour

| Policy | Heterogeneous direction | Uniform direction | Hidden interaction | Shared volume | Stationary |
| --- | --- | --- | --- | --- | --- |
| Joint base | 0.66767 | 0.67100 | 0.66775 | 0.63793 | 0.66614 |
| Fixed warm root | 0.66810 | 0.67301 | 0.66819 | 0.63840 | 0.66658 |
| Fixed warm tree | 0.67179 | 0.67653 | 0.67223 | 0.64241 | 0.67051 |
| Refit warm topology | 0.66484 | 0.65006 | 0.66986 | 0.64029 | 0.66839 |
| Immediate tree | 0.64888 | 0.65234 | 0.67276 | 0.64670 | 0.67320 |
| Conditional tree | 0.64704 | 0.64910 | 0.66807 | 0.64040 | 0.66837 |
| Conditional root | 0.66802 | 0.64720 | 0.66806 | 0.63847 | 0.66643 |
| Marginal-score tree | 0.64703 | 0.64995 | 0.66665 | 0.63868 | 0.66680 |
| Marginal-score root | 0.66818 | 0.64730 | 0.66827 | 0.63840 | 0.66652 |
| Fixed stump bank | 0.64664 | 0.64879 | 0.66809 | 0.63837 | 0.66646 |
| Named predicates | 0.64501 | 0.64720 | 0.65865 | 0.63847 | 0.66643 |
| Independent marginals | 0.66767 | 0.67100 | 0.66775 | 0.63793 | 0.66614 |
| Generating law | 0.64354 | 0.64618 | 0.64363 | 0.60350 | 0.66614 |

### Conditional loss, nats per discordant pair

| Policy | Heterogeneous direction | Uniform direction | Hidden interaction | Shared volume | Stationary |
| --- | --- | --- | --- | --- | --- |
| Joint base | 0.68244 | 0.68984 | 0.68282 | 0.67701 | 0.67702 |
| Fixed warm root | 0.68401 | 0.69726 | 0.68442 | 0.67867 | 0.67863 |
| Fixed warm tree | 0.69822 | 0.71122 | 0.69987 | 0.69374 | 0.69352 |
| Refit warm topology | 0.67248 | 0.61393 | 0.69079 | 0.68616 | 0.68558 |
| Immediate tree | 0.61404 | 0.62302 | 0.70251 | 0.71090 | 0.70443 |
| Conditional tree | 0.60607 | 0.61040 | 0.68415 | 0.68610 | 0.68539 |
| Conditional root | 0.68377 | 0.60263 | 0.68404 | 0.67901 | 0.67810 |
| Marginal-score tree | 0.60604 | 0.61324 | 0.67887 | 0.67968 | 0.67940 |
| Marginal-score root | 0.68428 | 0.60289 | 0.68473 | 0.67867 | 0.67841 |
| Fixed stump bank | 0.60469 | 0.60869 | 0.68405 | 0.67864 | 0.67820 |
| Named predicates | 0.59801 | 0.60263 | 0.64942 | 0.67901 | 0.67810 |
| Independent marginals | 0.68550 | 0.69926 | 0.68584 | 0.67914 | 0.67919 |
| Generating law | 0.59235 | 0.59886 | 0.59276 | 0.67701 | 0.67702 |

## Outcome frequencies, coverage and feasible ceiling

Each state column is the mean number of physical hours per seed. The ceiling sums, per panel, the smaller of six and the actual number of discordant hours. Both-quiet and both-busy selected hours are misses for the exclusive objective. The opposite-only column counts selected misses where reversing the assigned direction would have succeeded.

| Law | 00 | 10 | 01 | 11 | Hits | Ceiling | Opposite only | Both busy | Both quiet | N assignments |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Heterogeneous direction | 2,718.0 | 2,926.0 | 3,026.4 | 3,617.6 | 591.2 | 1,152.0 | 191.0 | 110.7 | 259.0 | 274.9 |
| Uniform direction | 2,718.0 | 4,041.8 | 1,910.6 | 3,617.6 | 574.1 | 1,152.0 | 207.0 | 116.7 | 254.1 | 998.8 |
| Hidden interaction | 2,718.0 | 2,940.8 | 3,011.6 | 3,617.6 | 465.9 | 1,152.0 | 315.5 | 113.2 | 257.3 | 366.2 |
| Shared volume | 2,036.2 | 2,327.2 | 2,421.7 | 5,503.0 | 408.2 | 1,152.0 | 276.5 | 242.4 | 224.9 | 398.2 |
| Stationary | 2,718.0 | 2,933.0 | 3,019.3 | 3,617.6 | 466.7 | 1,152.0 | 315.6 | 113.0 | 256.7 | 324.3 |

[All paired endpoints](paired_intervals.csv) · [Seed scores](seed_scores.csv) · [Coverage, ties and attribution](seed_decisions.csv) · [Original selections](issued_schedules.npz)
