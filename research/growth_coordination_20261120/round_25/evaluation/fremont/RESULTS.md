# Fremont Bridge field results, 2015–16

With two-month feedback, the domain-aware direct policy tied original direct over 4,775 valid withheld readings. **Original minus domain-aware direct loss was +0.000 nats** (+0.000000 per reading). The two raw losses were 1,706.566 and 1,706.566 nats. The 2,574 busy readings contributed +0.000 nats and the 2,201 quiet readings +0.000. The full intended audit range is [0.000, 0.000] nats.

The two direct policies issued different A probabilities in 0 of 17,540 delayed hours. The domain-aware A schedule captured 1,687 measured busy events in 1,746 valid shifts, with 1,746 shifts assigned. Its observed advantage over original direct was +0 A-busy hits and +0 exclusive hits. The corresponding full bounds are [0, 0] and [0, 0].

On prompt feedback, the expanded search changed the confirmed disposition on the original direct history at 2015-05. Domain-direct gained +20.024 nats against original direct and -23.047 nats against the bare bank on withheld readings. [Contemporaneous nominees, vetoes and subsequent service](MECHANISM.md)

Fremont is a transfer on a previously studied window. A is `fremont_bridge_sb` and B is `fremont_bridge_nb`. A is busy at 25 or more measured passages per hour. B was withheld from learning throughout scoring. A was withheld on predetermined dates and otherwise became available on its monthly clock. [Protocol and direction-specific source rules](../OUTCOMES_PROTOCOL.md) · [Source coverage published before scoring](../source/CENSUS.md)

## Policy rankings

For predictive comparisons a positive gain means lower loss under domain-aware direct. For schedules a positive gain means its assigned shifts covered more counter events. All policies saw the same intended hours.

### Two-month feedback

| Rank | Policy | Raw withheld loss | Gain vs domain direct | Busy gain | Quiet gain | Full audit gain bounds |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Direct quarter | 1,473.363 | -233.203 | -82.652 | -150.550 | [-233.20, -233.20] |
| 2 | Refittable native root | 1,495.931 | -210.635 | -53.921 | -156.714 | [-210.64, -210.64] |
| 3 | Monthly calendar | 1,500.665 | -205.900 | -78.681 | -127.219 | [-205.90, -205.90] |
| 4 | Unguarded native tree | 1,539.867 | -166.699 | -159.062 | -7.637 | [-166.70, -166.70] |
| 5 | Immediate native tree | 1,541.002 | -165.564 | -35.180 | -130.384 | [-165.56, -165.56] |
| 6 | Guarded native tree | 1,542.626 | -163.939 | -152.081 | -11.858 | [-163.94, -163.94] |
| 7 | Global offset | 1,594.991 | -111.574 | -61.977 | -49.597 | [-111.57, -111.57] |
| 8 | Bare stump bank | 1,606.252 | -100.314 | -96.193 | -4.121 | [-100.31, -100.31] |
| 9 | Domain-aware staged | 1,616.858 | -89.707 | -43.486 | -46.221 | [-89.71, -89.71] |
| 9 | Original staged | 1,616.858 | -89.707 | -43.486 | -46.221 | [-89.71, -89.71] |
| 11 | Pooled calendar | 1,687.139 | -19.427 | -7.619 | -11.808 | [-19.43, -19.43] |
| 12 | Domain-aware direct | 1,706.566 | — | — | — | — |
| 12 | Original direct | 1,706.566 | +0.000 | +0.000 | +0.000 | [0.00, 0.00] |
| 14 | Original immediate pair | 1,991.453 | +284.887 | +61.815 | +223.072 | [284.89, 284.89] |
| 15 | Immediate fixed stump | 2,008.551 | +301.985 | +66.361 | +235.624 | [301.98, 301.98] |
| 16 | Domain-aware immediate pair | 2,069.537 | +362.972 | +14.574 | +348.398 | [362.97, 362.97] |
| 17 | Immediate three-band | 2,109.059 | +402.494 | +30.906 | +371.588 | [402.49, 402.49] |
| 18 | Four-release calendar | 3,420.170 | +1,713.604 | +963.812 | +749.792 | [1,713.60, 1,713.60] |

The lowest withheld loss belonged to Direct quarter. The original minus domain-aware direct contrast was +0.000 nats on withheld readings and +0.000 on all valid A readings. The domain-aware direct gains against the bare bank and the immediate three-band control were -100.314 and +402.494 nats.

### One-month feedback

| Rank | Policy | Raw withheld loss | Gain vs domain direct | Busy gain | Quiet gain | Full audit gain bounds |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bare stump bank | 1,372.177 | -23.047 | +5.892 | -28.939 | [-23.05, -23.05] |
| 2 | Immediate native tree | 1,376.753 | -18.471 | +67.135 | -85.606 | [-18.47, -18.47] |
| 3 | Unguarded native tree | 1,377.770 | -17.454 | +118.924 | -136.378 | [-17.45, -17.45] |
| 4 | Guarded native tree | 1,380.893 | -14.331 | +125.966 | -140.297 | [-14.33, -14.33] |
| 5 | Domain-aware direct | 1,395.224 | — | — | — | — |
| 5 | Domain-aware staged | 1,395.224 | +0.000 | +0.000 | +0.000 | [0.00, 0.00] |
| 5 | Original staged | 1,395.224 | +0.000 | +0.000 | +0.000 | [0.00, 0.00] |
| 5 | Global offset | 1,395.224 | +0.000 | +0.000 | +0.000 | [0.00, 0.00] |
| 9 | Direct quarter | 1,402.835 | +7.611 | +55.857 | -48.247 | [7.61, 7.61] |
| 10 | Original direct | 1,415.248 | +20.024 | +2.150 | +17.874 | [20.02, 20.02] |
| 11 | Monthly calendar | 1,478.353 | +83.129 | +80.571 | +2.558 | [83.13, 83.13] |
| 12 | Refittable native root | 1,527.633 | +132.409 | +145.581 | -13.172 | [132.41, 132.41] |
| 13 | Original immediate pair | 1,577.426 | +182.201 | +72.478 | +109.723 | [182.20, 182.20] |
| 14 | Pooled calendar | 1,644.122 | +248.898 | +143.253 | +105.644 | [248.90, 248.90] |
| 15 | Immediate fixed stump | 1,645.908 | +250.684 | +113.179 | +137.505 | [250.68, 250.68] |
| 16 | Domain-aware immediate pair | 1,653.097 | +257.872 | +102.448 | +155.425 | [257.87, 257.87] |
| 17 | Immediate three-band | 1,664.555 | +269.331 | +103.503 | +165.828 | [269.33, 269.33] |
| 18 | Four-release calendar | 3,305.202 | +1,909.977 | +1,070.975 | +839.002 | [1,909.98, 1,909.98] |

The lowest withheld loss belonged to Bare stump bank. The original minus domain-aware direct contrast was +20.024 nats on withheld readings and +54.724 on all valid A readings. The domain-aware direct gains against the bare bank and the immediate three-band control were -23.047 and +269.331 nats.

[All 153 paired scores and class bounds](a_gains.csv) · [Direct policy against all 17 alternatives](domain_comparisons.csv) · [Raw losses and ranks](a_scores.csv)

## Coverage, classes and review timing

| Clock | Period | Hours | A valid | A zeros | Complete pairs | Audit hours | Audit valid | Busy | Quiet | Audit gain | Full audit bounds | Joint gain | Full joint bounds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Full | 17540 | 17537 | 860 | 17537 | 4775 | 4775 | 2574 | 2201 | +0.000 | [0.000, 0.000] | +0.000 | [0.000, 0.000] |
| delayed | 2015 | 8758 | 8755 | 430 | 8755 | 2279 | 2279 | 1208 | 1071 | +0.000 | [0.000, 0.000] | +0.000 | [0.000, 0.000] |
| delayed | 2016 | 8782 | 8782 | 430 | 8782 | 2496 | 2496 | 1366 | 1130 | +0.000 | [0.000, 0.000] | +0.000 | [0.000, 0.000] |
| prompt | Full | 17540 | 17537 | 860 | 17537 | 4775 | 4775 | 2574 | 2201 | +20.024 | [20.024, 20.024] | +54.724 | [54.724, 54.724] |
| prompt | 2015 | 8758 | 8755 | 430 | 8755 | 2279 | 2279 | 1208 | 1071 | -0.365 | [-0.365, -0.365] | +27.522 | [27.522, 27.522] |
| prompt | 2016 | 8782 | 8782 | 430 | 8782 | 2496 | 2496 | 1366 | 1130 | +20.389 | [20.389, 20.389] | +27.203 | [27.203, 27.203] |

**Delayed feedback.** Domain-aware direct loss was lower in 0 months, higher in 0 and tied in 24. 0 months had no valid audit labels. 

**Prompt feedback.** Domain-aware direct loss was lower in 10 months, higher in 6 and tied in 8. 0 months had no valid audit labels. Months with higher loss were 2015-09 (-3.56), 2015-11 (-3.06), 2016-01 (-1.40), 2016-02 (-0.83), 2016-06 (-0.44), 2016-07 (-3.63).

Each missing A can be busy or quiet under the same completion for both policies. A class-specific gain can therefore range from zero to its contribution on that class. The separate class extrema can require different completions. [Class-specific bounds](class_gain_bounds.csv) · [Monthly source availability](availability.csv) · [Issued joint score comparisons](joint_gains.csv) · [Primary attaining outcomes on unobserved rows](bounds_witness.csv.gz)

## Paired domain rules, calibration and shifts

The domain-aware direct model predicted 2,607.39 busy audit hours against 2,574 observed on the delayed clock. Its mean probability differed from the empirical frequency by +0.699 percentage points.

| Clock | Domain model | Original comparator | Changed A forecasts | Withheld gain | Busy | Quiet | A-hit gain | Full hit bounds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Domain-aware direct | Original direct | 0 | +0.000 | +0.000 | +0.000 | +0 | [0, 0] |
| delayed | Domain-aware staged | Original staged | 0 | +0.000 | +0.000 | +0.000 | +0 | [0, 0] |
| delayed | Domain-aware immediate pair | Original immediate pair | 6222 | -78.085 | +47.241 | -125.326 | -8 | [-8, -8] |
| prompt | Domain-aware direct | Original direct | 10230 | +20.024 | +2.150 | +17.874 | +15 | [15, 15] |
| prompt | Domain-aware staged | Original staged | 0 | +0.000 | +0.000 | +0.000 | +0 | [0, 0] |
| prompt | Domain-aware immediate pair | Original immediate pair | 4398 | -75.671 | -29.970 | -45.701 | +1 | [1, 1] |

| Clock | Policy | Audit valid | Busy | Expected busy | Mean probability | Busy fraction | Brier | ECE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Domain-aware direct | 4775 | 2574 | 2,607.4 | 0.5460 | 0.5391 | 0.10777 | 0.04121 |
| delayed | Original direct | 4775 | 2574 | 2,607.4 | 0.5460 | 0.5391 | 0.10777 | 0.04121 |
| delayed | Domain-aware staged | 4775 | 2574 | 2,613.0 | 0.5472 | 0.5391 | 0.10202 | 0.03823 |
| delayed | Original staged | 4775 | 2574 | 2,613.0 | 0.5472 | 0.5391 | 0.10202 | 0.03823 |
| delayed | Domain-aware immediate pair | 4775 | 2574 | 2,639.0 | 0.5527 | 0.5391 | 0.12384 | 0.08033 |
| delayed | Original immediate pair | 4775 | 2574 | 2,610.8 | 0.5468 | 0.5391 | 0.12124 | 0.07722 |
| delayed | Immediate three-band | 4775 | 2574 | 2,631.6 | 0.5511 | 0.5391 | 0.12585 | 0.08210 |
| delayed | Immediate fixed stump | 4775 | 2574 | 2,616.6 | 0.5480 | 0.5391 | 0.12294 | 0.07584 |
| delayed | Global offset | 4775 | 2574 | 2,622.6 | 0.5492 | 0.5391 | 0.10126 | 0.03634 |
| delayed | Bare stump bank | 4775 | 2574 | 2,657.0 | 0.5564 | 0.5391 | 0.10163 | 0.03883 |
| delayed | Guarded native tree | 4775 | 2574 | 2,707.0 | 0.5669 | 0.5391 | 0.09780 | 0.03254 |
| delayed | Unguarded native tree | 4775 | 2574 | 2,712.9 | 0.5681 | 0.5391 | 0.09776 | 0.03370 |
| delayed | Refittable native root | 4775 | 2574 | 2,596.9 | 0.5439 | 0.5391 | 0.09497 | 0.02572 |
| delayed | Immediate native tree | 4775 | 2574 | 2,600.5 | 0.5446 | 0.5391 | 0.09808 | 0.02388 |
| delayed | Direct quarter | 4775 | 2574 | 2,616.0 | 0.5479 | 0.5391 | 0.09357 | 0.02049 |
| delayed | Pooled calendar | 4775 | 2574 | 2,610.3 | 0.5467 | 0.5391 | 0.10817 | 0.02607 |
| delayed | Monthly calendar | 4775 | 2574 | 2,622.4 | 0.5492 | 0.5391 | 0.09498 | 0.02858 |
| delayed | Four-release calendar | 4775 | 2574 | 2,576.0 | 0.5395 | 0.5391 | 0.26120 | 0.09205 |
| prompt | Domain-aware direct | 4775 | 2574 | 2,650.3 | 0.5550 | 0.5391 | 0.09017 | 0.02618 |
| prompt | Original direct | 4775 | 2574 | 2,653.1 | 0.5556 | 0.5391 | 0.09083 | 0.02610 |
| prompt | Domain-aware staged | 4775 | 2574 | 2,650.3 | 0.5550 | 0.5391 | 0.09017 | 0.02618 |
| prompt | Original staged | 4775 | 2574 | 2,650.3 | 0.5550 | 0.5391 | 0.09017 | 0.02618 |
| prompt | Domain-aware immediate pair | 4775 | 2574 | 2,621.3 | 0.5490 | 0.5391 | 0.10291 | 0.04468 |
| prompt | Original immediate pair | 4775 | 2574 | 2,617.7 | 0.5482 | 0.5391 | 0.09837 | 0.04040 |
| prompt | Immediate three-band | 4775 | 2574 | 2,617.9 | 0.5482 | 0.5391 | 0.10404 | 0.05194 |
| prompt | Immediate fixed stump | 4775 | 2574 | 2,615.9 | 0.5478 | 0.5391 | 0.10433 | 0.04707 |
| prompt | Global offset | 4775 | 2574 | 2,650.3 | 0.5550 | 0.5391 | 0.09017 | 0.02618 |
| prompt | Bare stump bank | 4775 | 2574 | 2,638.0 | 0.5525 | 0.5391 | 0.08899 | 0.02432 |
| prompt | Guarded native tree | 4775 | 2574 | 2,542.8 | 0.5325 | 0.5391 | 0.08824 | 0.01853 |
| prompt | Unguarded native tree | 4775 | 2574 | 2,548.3 | 0.5337 | 0.5391 | 0.08831 | 0.02135 |
| prompt | Refittable native root | 4775 | 2574 | 2,583.4 | 0.5410 | 0.5391 | 0.10025 | 0.02174 |
| prompt | Immediate native tree | 4775 | 2574 | 2,599.1 | 0.5443 | 0.5391 | 0.08928 | 0.01885 |
| prompt | Direct quarter | 4775 | 2574 | 2,615.3 | 0.5477 | 0.5391 | 0.09100 | 0.01445 |
| prompt | Pooled calendar | 4775 | 2574 | 2,609.7 | 0.5465 | 0.5391 | 0.10643 | 0.02492 |
| prompt | Monthly calendar | 4775 | 2574 | 2,621.8 | 0.5491 | 0.5391 | 0.09429 | 0.02716 |
| prompt | Four-release calendar | 4775 | 2574 | 2,583.2 | 0.5410 | 0.5391 | 0.24944 | 0.03747 |

Reliability uses the ten predeclared probability bins. Empty bins contribute zero weight and have undefined observed rates. [All monthly and yearly calibration](calibration.csv) · [Complete reliability bins](calibration_bins.csv)

| Clock | Policy | Plan | Assigned | Valid selected | Observed hits | Possible hit count | Domain-direct hit gain | Full gain interval |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Domain-aware direct | a | 1746 | 1746 | 1,687 | [1,687, 1,687] | — | — |
| delayed | Domain-aware direct | exclusive | 1746 | 1746 | 181 | [181, 181] | — | — |
| delayed | Original direct | a | 1746 | 1746 | 1,687 | [1,687, 1,687] | +0 | [0, 0] |
| delayed | Original direct | exclusive | 1746 | 1746 | 181 | [181, 181] | +0 | [0, 0] |
| delayed | Domain-aware staged | a | 1746 | 1746 | 1,696 | [1,696, 1,696] | -9 | [-9, -9] |
| delayed | Domain-aware staged | exclusive | 1746 | 1746 | 207 | [207, 207] | -26 | [-26, -26] |
| delayed | Original staged | a | 1746 | 1746 | 1,696 | [1,696, 1,696] | -9 | [-9, -9] |
| delayed | Original staged | exclusive | 1746 | 1746 | 207 | [207, 207] | -26 | [-26, -26] |
| delayed | Domain-aware immediate pair | a | 1746 | 1746 | 1,699 | [1,699, 1,699] | -12 | [-12, -12] |
| delayed | Domain-aware immediate pair | exclusive | 1746 | 1746 | 186 | [186, 186] | -5 | [-5, -5] |
| delayed | Original immediate pair | a | 1746 | 1746 | 1,707 | [1,707, 1,707] | -20 | [-20, -20] |
| delayed | Original immediate pair | exclusive | 1746 | 1746 | 192 | [192, 192] | -11 | [-11, -11] |
| delayed | Immediate three-band | a | 1746 | 1746 | 1,672 | [1,672, 1,672] | +15 | [15, 15] |
| delayed | Immediate three-band | exclusive | 1746 | 1745 | 199 | [199, 200] | -18 | [-19, -18] |
| delayed | Immediate fixed stump | a | 1746 | 1746 | 1,703 | [1,703, 1,703] | -16 | [-16, -16] |
| delayed | Immediate fixed stump | exclusive | 1746 | 1746 | 176 | [176, 176] | +5 | [5, 5] |
| delayed | Global offset | a | 1746 | 1746 | 1,703 | [1,703, 1,703] | -16 | [-16, -16] |
| delayed | Global offset | exclusive | 1746 | 1746 | 210 | [210, 210] | -29 | [-29, -29] |
| delayed | Bare stump bank | a | 1746 | 1746 | 1,703 | [1,703, 1,703] | -16 | [-16, -16] |
| delayed | Bare stump bank | exclusive | 1746 | 1746 | 225 | [225, 225] | -44 | [-44, -44] |
| delayed | Guarded native tree | a | 1746 | 1746 | 1,691 | [1,691, 1,691] | -4 | [-4, -4] |
| delayed | Guarded native tree | exclusive | 1746 | 1744 | 214 | [214, 216] | -33 | [-35, -33] |
| delayed | Unguarded native tree | a | 1746 | 1746 | 1,691 | [1,691, 1,691] | -4 | [-4, -4] |
| delayed | Unguarded native tree | exclusive | 1746 | 1744 | 218 | [218, 220] | -37 | [-39, -37] |
| delayed | Refittable native root | a | 1746 | 1746 | 1,704 | [1,704, 1,704] | -17 | [-17, -17] |
| delayed | Refittable native root | exclusive | 1746 | 1746 | 162 | [162, 162] | +19 | [19, 19] |
| delayed | Immediate native tree | a | 1746 | 1746 | 1,704 | [1,704, 1,704] | -17 | [-17, -17] |
| delayed | Immediate native tree | exclusive | 1746 | 1746 | 208 | [208, 208] | -27 | [-27, -27] |
| delayed | Direct quarter | a | 1746 | 1746 | 1,704 | [1,704, 1,704] | -17 | [-17, -17] |
| delayed | Direct quarter | exclusive | 1746 | 1746 | 168 | [168, 168] | +13 | [13, 13] |
| delayed | Pooled calendar | a | 1746 | 1746 | 1,705 | [1,705, 1,705] | -18 | [-18, -18] |
| delayed | Pooled calendar | exclusive | 1746 | 1744 | 129 | [129, 131] | +52 | [50, 52] |
| delayed | Monthly calendar | a | 1746 | 1746 | 1,700 | [1,700, 1,700] | -13 | [-13, -13] |
| delayed | Monthly calendar | exclusive | 1746 | 1745 | 168 | [168, 169] | +13 | [12, 13] |
| delayed | Four-release calendar | a | 1746 | 1746 | 939 | [939, 939] | +748 | [748, 748] |
| delayed | Four-release calendar | exclusive | 1746 | 1745 | 54 | [54, 55] | +127 | [126, 127] |
| prompt | Domain-aware direct | a | 1746 | 1746 | 1,707 | [1,707, 1,707] | — | — |
| prompt | Domain-aware direct | exclusive | 1746 | 1745 | 232 | [232, 233] | — | — |
| prompt | Original direct | a | 1746 | 1746 | 1,692 | [1,692, 1,692] | +15 | [15, 15] |
| prompt | Original direct | exclusive | 1746 | 1745 | 281 | [281, 282] | -49 | [-49, -49] |
| prompt | Domain-aware staged | a | 1746 | 1746 | 1,707 | [1,707, 1,707] | +0 | [0, 0] |
| prompt | Domain-aware staged | exclusive | 1746 | 1745 | 232 | [232, 233] | +0 | [0, 0] |
| prompt | Original staged | a | 1746 | 1746 | 1,707 | [1,707, 1,707] | +0 | [0, 0] |
| prompt | Original staged | exclusive | 1746 | 1745 | 232 | [232, 233] | +0 | [0, 0] |
| prompt | Domain-aware immediate pair | a | 1746 | 1746 | 1,691 | [1,691, 1,691] | +16 | [16, 16] |
| prompt | Domain-aware immediate pair | exclusive | 1746 | 1745 | 266 | [266, 267] | -34 | [-34, -34] |
| prompt | Original immediate pair | a | 1746 | 1746 | 1,690 | [1,690, 1,690] | +17 | [17, 17] |
| prompt | Original immediate pair | exclusive | 1746 | 1745 | 269 | [269, 270] | -37 | [-37, -37] |
| prompt | Immediate three-band | a | 1746 | 1746 | 1,692 | [1,692, 1,692] | +15 | [15, 15] |
| prompt | Immediate three-band | exclusive | 1746 | 1746 | 239 | [239, 239] | -7 | [-7, -6] |
| prompt | Immediate fixed stump | a | 1746 | 1746 | 1,707 | [1,707, 1,707] | +0 | [0, 0] |
| prompt | Immediate fixed stump | exclusive | 1746 | 1745 | 231 | [231, 232] | +1 | [1, 1] |
| prompt | Global offset | a | 1746 | 1746 | 1,707 | [1,707, 1,707] | +0 | [0, 0] |
| prompt | Global offset | exclusive | 1746 | 1745 | 232 | [232, 233] | +0 | [0, 0] |
| prompt | Bare stump bank | a | 1746 | 1746 | 1,707 | [1,707, 1,707] | +0 | [0, 0] |
| prompt | Bare stump bank | exclusive | 1746 | 1745 | 230 | [230, 231] | +2 | [2, 2] |
| prompt | Guarded native tree | a | 1746 | 1746 | 1,717 | [1,717, 1,717] | -10 | [-10, -10] |
| prompt | Guarded native tree | exclusive | 1746 | 1746 | 221 | [221, 221] | +11 | [11, 12] |
| prompt | Unguarded native tree | a | 1746 | 1746 | 1,717 | [1,717, 1,717] | -10 | [-10, -10] |
| prompt | Unguarded native tree | exclusive | 1746 | 1746 | 220 | [220, 220] | +12 | [12, 13] |
| prompt | Refittable native root | a | 1746 | 1746 | 1,705 | [1,705, 1,705] | +2 | [2, 2] |
| prompt | Refittable native root | exclusive | 1746 | 1745 | 170 | [170, 171] | +62 | [62, 62] |
| prompt | Immediate native tree | a | 1746 | 1746 | 1,705 | [1,705, 1,705] | +2 | [2, 2] |
| prompt | Immediate native tree | exclusive | 1746 | 1746 | 219 | [219, 219] | +13 | [13, 14] |
| prompt | Direct quarter | a | 1746 | 1746 | 1,705 | [1,705, 1,705] | +2 | [2, 2] |
| prompt | Direct quarter | exclusive | 1746 | 1746 | 173 | [173, 173] | +59 | [59, 60] |
| prompt | Pooled calendar | a | 1746 | 1746 | 1,704 | [1,704, 1,704] | +3 | [3, 3] |
| prompt | Pooled calendar | exclusive | 1746 | 1744 | 136 | [136, 138] | +96 | [95, 96] |
| prompt | Monthly calendar | a | 1746 | 1746 | 1,704 | [1,704, 1,704] | +3 | [3, 3] |
| prompt | Monthly calendar | exclusive | 1746 | 1745 | 167 | [167, 168] | +65 | [65, 65] |
| prompt | Four-release calendar | a | 1746 | 1746 | 939 | [939, 939] | +768 | [768, 768] |
| prompt | Four-release calendar | exclusive | 1746 | 1745 | 78 | [78, 79] | +154 | [154, 154] |

Every monthly plan selects floor(intended hours / 10) distinct hours. A-only shifts capture any busy A event. Exclusive shifts capture the chosen field only if the other field is quiet. Both arms receive the same unknown physical state when paired. Counter observations quantify potential coverage. Staffing effects and historical first-publication times are unavailable. [Month-by-month shift results](shift_gains.csv) · [Original selections and tie keys](schedule.csv.gz) · [Each policy’s choice at every hour](shift_choices.csv.gz) · [Field-specific gains](directional_shift_gains.csv)

## Did the extra three-region candidates reach service?

The declaration describes every possible hour and day type before fitting. A certified empty fourth cell is excluded from that candidate’s fit. A physically possible cell with too few released readings still disqualifies a candidate. The counterfactual nominee below uses the same opening history and incumbent. The served paths include all later decisions.

On delayed feedback, allowing three cells changed 0 of 5 direct-policy nominees on the original history and changed the selected state at 0 of those openings. The operational domain-aware direct path served a three-region correction in 0 months. Its A probabilities differed from original direct in 0 of 24 issues.

On prompt feedback, allowing three cells changed 1 of 6 direct-policy nominees on the original history and changed the selected state at 1 of those openings. The operational domain-aware direct path served a three-region correction in 0 months. Its A probabilities differed from original direct in 16 of 24 issues.

| Clock | Model | Matched openings | Nominee changed | New three-region nominees | Issues serving three regions | Issues with identical forecasts | Changed valid audit forecasts |
| --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Domain-aware direct | 5 | 0 | 0 | 0 | 24 | 0 |
| delayed | Domain-aware staged | 5 | 0 | 0 | 0 | 24 | 0 |
| delayed | Domain-aware immediate pair | 5 | 3 | 3 | 14 | 10 | 1641 |
| prompt | Domain-aware direct | 6 | 1 | 1 | 0 | 8 | 2794 |
| prompt | Domain-aware staged | 6 | 0 | 0 | 0 | 24 | 0 |
| prompt | Domain-aware immediate pair | 6 | 3 | 3 | 12 | 12 | 1151 |

[Same-history displaced nominees](nominee_displacement.csv) · [Original issue-by-issue paths](matched_paths.csv) · [Gate decisions and terminal exposure](review_decisions.csv)

## Measured operational cost

Each policy was measured on its own site and clock. A residual policy includes one copy of the shared calendar and bank. Native tree and calendar controls use their actual components. Three reordered replays supply timings. A separate traced pass records peak Python-visible allocations. Sums of peak numeric component bytes are upper bounds.

| Clock | Policy | First issue ms | Issue µs/hour | Residual issue µs/hour | Release µs/hour | Numeric peak upper MiB | Traced peak MiB |
| --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Domain-aware direct | 347.35 | 20.967 | 20.407 | 0.668 | 0.511 | 2.706 |
| delayed | Original direct | 82.87 | 7.619 | 5.204 | 1.018 | 0.511 | 3.164 |
| delayed | Domain-aware staged | 14.73 | 6.045 | 5.188 | 0.796 | 0.503 | 2.709 |
| delayed | Original staged | 22.15 | 6.100 | 5.301 | 0.675 | 0.503 | 3.161 |
| delayed | Domain-aware immediate pair | 253.19 | 53.642 | 52.960 | 1.390 | 0.481 | 2.966 |
| delayed | Original immediate pair | 77.89 | 18.238 | 17.655 | 0.661 | 0.481 | 3.161 |
| delayed | Immediate three-band | 203.67 | 50.021 | 49.158 | 0.789 | 0.481 | 2.832 |
| delayed | Immediate fixed stump | 40.19 | 6.317 | 5.632 | 0.576 | 0.481 | 3.160 |
| delayed | Global offset | 1.87 | 1.127 | 0.512 | 0.584 | 0.492 | 3.166 |
| delayed | Bare stump bank | 0.42 | 1.337 | — | 0.595 | 0.278 | 2.540 |
| delayed | Guarded native tree | 8.05 | 1.573 | — | 0.242 | 1.207 | 12.362 |
| delayed | Unguarded native tree | 7.88 | 1.492 | — | 0.245 | 1.207 | 12.360 |
| delayed | Refittable native root | 9.55 | 2.617 | — | 0.243 | 1.207 | 12.366 |
| delayed | Immediate native tree | 7.34 | 2.892 | — | 0.306 | 1.207 | 12.361 |
| delayed | Direct quarter | 0.07 | 0.121 | — | 0.090 | 0.018 | 0.365 |
| delayed | Pooled calendar | 0.07 | 0.208 | — | 0.082 | 0.014 | 0.361 |
| delayed | Monthly calendar | 0.08 | 0.133 | — | 0.082 | 0.027 | 0.374 |
| delayed | Four-release calendar | 0.11 | 0.197 | — | 0.084 | 0.012 | 0.360 |
| prompt | Domain-aware direct | 181.21 | 50.707 | 50.123 | 0.638 | 0.375 | 2.787 |
| prompt | Original direct | 57.30 | 7.041 | 6.406 | 0.652 | 0.369 | 3.086 |
| prompt | Domain-aware staged | 14.48 | 4.955 | 4.325 | 0.654 | 0.364 | 2.631 |
| prompt | Original staged | 14.36 | 4.614 | 4.046 | 0.582 | 0.364 | 3.088 |
| prompt | Domain-aware immediate pair | 166.70 | 46.961 | 46.348 | 0.590 | 0.352 | 2.874 |
| prompt | Original immediate pair | 45.53 | 13.277 | 12.706 | 0.602 | 0.352 | 3.093 |
| prompt | Immediate three-band | 129.48 | 36.399 | 35.813 | 0.583 | 0.352 | 2.738 |
| prompt | Immediate fixed stump | 13.44 | 4.341 | 3.748 | 0.570 | 0.352 | 3.087 |
| prompt | Global offset | 1.78 | 1.100 | 0.538 | 0.553 | 0.358 | 3.087 |
| prompt | Bare stump bank | 0.41 | 0.567 | — | 0.485 | 0.202 | 2.490 |
| prompt | Guarded native tree | 7.96 | 1.814 | — | 0.243 | 1.180 | 12.852 |
| prompt | Unguarded native tree | 7.26 | 1.876 | — | 0.271 | 1.180 | 12.842 |
| prompt | Refittable native root | 7.05 | 1.722 | — | 0.236 | 1.180 | 12.854 |
| prompt | Immediate native tree | 7.59 | 1.903 | — | 0.182 | 1.180 | 12.842 |
| prompt | Direct quarter | 0.07 | 0.109 | — | 0.059 | 0.017 | 0.365 |
| prompt | Pooled calendar | 0.07 | 0.101 | — | 0.060 | 0.013 | 0.358 |
| prompt | Monthly calendar | 0.08 | 0.105 | — | 0.064 | 0.026 | 0.371 |
| prompt | Four-release calendar | 0.06 | 0.093 | — | 0.047 | 0.012 | 0.356 |

On the delayed clock, issuing the domain-aware direct policy took 20.967 µs per intended hour, compared with 7.619 for original direct and 1.337 for the bare bank.

On the prompt clock, issuing the domain-aware direct policy took 50.707 µs per intended hour, compared with 7.041 for original direct and 0.567 for the bare bank.

| Clock | Model | Raw candidates | Eligible | Distinct partitions | Eligible partitions | Duplicate eligible fits | Reachable cells checked | Leaf/offset scores | Shadow role-rows | Catalog metadata bytes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Domain-aware direct | 351 | 351 | 349 | 349 | 2 | 1,096 | 12,243 | 23,202 | 149,765 |
| delayed | Original direct | 351 | 95 | — | — | — | — | 3,795 | 23,202 | — |
| delayed | Domain-aware staged | 126 | 126 | 122 | 122 | 4 | 444 | 4,983 | 29,130 | 149,765 |
| delayed | Original staged | 126 | 118 | — | — | — | — | 4,719 | 29,130 | — |
| delayed | Domain-aware immediate pair | 1,625 | 1,625 | 1,615 | 1,615 | 10 | 5,220 | 57,420 | 0 | 149,765 |
| delayed | Original immediate pair | 1,625 | 345 | — | — | — | — | 15,180 | 0 | — |
| delayed | Immediate three-band | 1,265 | 1,265 | 1,265 | 1,265 | 0 | 3,795 | 41,745 | 0 | 149,765 |
| prompt | Domain-aware direct | 2,106 | 2,106 | 2,094 | 2,094 | 12 | 6,576 | 72,402 | 70,160 | 149,765 |
| prompt | Original direct | 702 | 190 | — | — | — | — | 7,414 | 35,033 | — |
| prompt | Domain-aware staged | 156 | 156 | 156 | 156 | 0 | 312 | 3,498 | 35,080 | 149,765 |
| prompt | Original staged | 156 | 156 | — | — | — | — | 3,498 | 35,080 | — |
| prompt | Domain-aware immediate pair | 1,950 | 1,950 | 1,938 | 1,938 | 12 | 6,264 | 68,904 | 0 | 149,765 |
| prompt | Original immediate pair | 1,950 | 414 | — | — | — | — | 18,216 | 0 | — |
| prompt | Immediate three-band | 1,518 | 1,518 | 1,518 | 1,518 | 0 | 4,554 | 50,094 | 0 | 149,765 |

Distinct partition counts are accumulated across openings. Unmeasured implementation-specific counters are blank. The domain certificate and catalog have additional retained array and Python metadata scopes, and the costs file lists these separately from the numeric-state upper bound.

Retrospective construction of the delayed A-busy domain-direct schedule took 0.410 µs per issued hour for sorting, or 2.113 µs including the common tie keys.

Retrospective construction of the delayed exclusive domain-direct schedule took 1.240 µs per issued hour for sorting, or 2.942 µs including the common tie keys.

[Standalone wall and CPU time, component peaks and search work](costs.csv) · [Raw counts by phase and policy](work_counts.csv) · [Separate schedule ranking prices](schedule_costs.csv) · [Source and audit storage](data_costs.csv)

[Nominations, three-cell service, vetoes and exposure](MECHANISM.md)

A clean reissue reproduced 34 deterministic artifacts byte-for-byte and reconciled each retained standalone state maximum. [Site reproduction receipt](reproduction.json)

[Independent check of both field primaries and the missing audit reading](../../checks/primary_field.md)

[Immutable issue receipt](execution_receipt.json) · [Original forecasts](panels.csv.gz) · [Machine-readable results](results.json)

To rebuild the report, run the following from the repository root.

```sh
python3 -B research/growth_coordination_20261120/round_25/evaluation/make_report.py --site fremont
```
