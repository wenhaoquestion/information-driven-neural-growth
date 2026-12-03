# Broadway Cycle Track field results, 2017–18

With two-month feedback, the domain-aware direct policy tied original direct over 4,150 valid withheld readings. **Original minus domain-aware direct loss was +0.000 nats** (+0.000000 per reading). The two raw losses were 197.048 and 197.048 nats. The 87 busy readings contributed +0.000 nats and the 4,063 quiet readings +0.000. The full intended audit range is [0.000, 0.000] nats.

The only missing audit reading was 2017-01-03T09:00:00-08:00. Its possible contribution to the primary gain was [0.0000, 0.0000] nats. [Attaining outcome witnesses](bounds_witness.csv.gz)

The expanded search changed the nominee at 9 original-history openings across the two clocks. Confirmation still produced exactly the same direct forecasts at every hour. [Original nominees and confirmation evidence](MECHANISM.md)

The two direct policies issued different A probabilities in 0 of 17,516 delayed hours. The domain-aware A schedule captured 380 measured busy events in 1,744 valid shifts, with 1,744 shifts assigned. Its observed advantage over original direct was +0 A-busy hits and +0 exclusive hits. The corresponding full bounds are [0, 0] and [0, 0].

Broadway is the preselected new field window. A is `nb` and B is `sb`. A is busy at 25 or more measured passages per hour. B was withheld from learning throughout scoring. A was withheld on predetermined dates and otherwise became available on its monthly clock. [Protocol and direction-specific source rules](../OUTCOMES_PROTOCOL.md) · [Source coverage published before scoring](../source/CENSUS.md)

## Policy rankings

For predictive comparisons a positive gain means lower loss under domain-aware direct. For schedules a positive gain means its assigned shifts covered more counter events. All policies saw the same intended hours.

### Two-month feedback

| Rank | Policy | Raw withheld loss | Gain vs domain direct | Busy gain | Quiet gain | Full audit gain bounds |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Guarded native tree | 185.434 | -11.615 | -5.396 | -6.219 | [-11.61, -11.53] |
| 1 | Unguarded native tree | 185.434 | -11.615 | -5.396 | -6.219 | [-11.61, -11.53] |
| 3 | Refittable native root | 187.193 | -9.856 | -1.788 | -8.068 | [-9.86, -9.77] |
| 4 | Direct quarter | 187.591 | -9.457 | -4.774 | -4.683 | [-9.63, -9.46] |
| 5 | Monthly calendar | 192.877 | -4.171 | -3.291 | -0.880 | [-5.10, -4.17] |
| 6 | Immediate native tree | 196.115 | -0.933 | -1.561 | +0.628 | [-1.23, -0.93] |
| 7 | Domain-aware direct | 197.048 | — | — | — | — |
| 7 | Original direct | 197.048 | +0.000 | +0.000 | +0.000 | [0.00, 0.00] |
| 7 | Domain-aware staged | 197.048 | +0.000 | +0.000 | +0.000 | [0.00, 0.00] |
| 7 | Original staged | 197.048 | +0.000 | +0.000 | +0.000 | [0.00, 0.00] |
| 7 | Global offset | 197.048 | +0.000 | +0.000 | +0.000 | [0.00, 0.00] |
| 7 | Bare stump bank | 197.048 | +0.000 | +0.000 | +0.000 | [0.00, 0.00] |
| 13 | Pooled calendar | 210.183 | +13.135 | +4.165 | +8.970 | [11.35, 13.14] |
| 14 | Immediate fixed stump | 220.127 | +23.079 | +19.450 | +3.629 | [22.95, 23.08] |
| 15 | Original immediate pair | 224.851 | +27.803 | +19.197 | +8.605 | [27.55, 27.80] |
| 16 | Immediate three-band | 225.430 | +28.382 | +19.460 | +8.922 | [28.38, 29.88] |
| 17 | Domain-aware immediate pair | 225.820 | +28.772 | +20.697 | +8.075 | [28.77, 30.27] |
| 18 | Four-release calendar | 441.355 | +244.306 | +218.127 | +26.180 | [240.01, 244.33] |

The lowest withheld loss belonged to Guarded native tree, Unguarded native tree. The original minus domain-aware direct contrast was +0.000 nats on withheld readings and +0.000 on all valid A readings. The domain-aware direct gains against the bare bank and the immediate three-band control were +0.000 and +28.382 nats.

### One-month feedback

| Rank | Policy | Raw withheld loss | Gain vs domain direct | Busy gain | Quiet gain | Full audit gain bounds |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Guarded native tree | 186.160 | -1.973 | +2.589 | -4.563 | [-1.97, -1.90] |
| 1 | Unguarded native tree | 186.160 | -1.973 | +2.589 | -4.563 | [-1.97, -1.90] |
| 3 | Direct quarter | 187.792 | -0.342 | +4.052 | -4.394 | [-0.52, -0.34] |
| 4 | Domain-aware direct | 188.133 | — | — | — | — |
| 4 | Original direct | 188.133 | +0.000 | +0.000 | +0.000 | [0.00, 0.00] |
| 4 | Domain-aware staged | 188.133 | +0.000 | +0.000 | +0.000 | [0.00, 0.00] |
| 4 | Original staged | 188.133 | +0.000 | +0.000 | +0.000 | [0.00, 0.00] |
| 4 | Global offset | 188.133 | +0.000 | +0.000 | +0.000 | [0.00, 0.00] |
| 4 | Bare stump bank | 188.133 | +0.000 | +0.000 | +0.000 | [0.00, 0.00] |
| 10 | Immediate native tree | 190.526 | +2.393 | -0.878 | +3.271 | [2.21, 2.39] |
| 11 | Refittable native root | 190.649 | +2.516 | +10.699 | -8.183 | [2.52, 2.59] |
| 12 | Monthly calendar | 192.569 | +4.436 | +5.708 | -1.272 | [3.49, 4.44] |
| 13 | Immediate fixed stump | 195.299 | +7.166 | +4.199 | +2.967 | [7.17, 7.17] |
| 14 | Original immediate pair | 200.076 | +11.943 | -1.942 | +13.885 | [11.94, 11.94] |
| 15 | Domain-aware immediate pair | 202.949 | +14.816 | +3.750 | +11.067 | [14.82, 16.32] |
| 15 | Immediate three-band | 202.949 | +14.816 | +3.750 | +11.067 | [14.82, 16.32] |
| 17 | Pooled calendar | 209.114 | +20.980 | +12.654 | +8.327 | [19.18, 20.98] |
| 18 | Four-release calendar | 427.911 | +239.778 | +213.177 | +26.601 | [235.66, 239.80] |

The lowest withheld loss belonged to Guarded native tree, Unguarded native tree. The original minus domain-aware direct contrast was +0.000 nats on withheld readings and +0.000 on all valid A readings. The domain-aware direct gains against the bare bank and the immediate three-band control were +0.000 and +14.816 nats.

[All 153 paired scores and class bounds](a_gains.csv) · [Direct policy against all 17 alternatives](domain_comparisons.csv) · [Raw losses and ranks](a_scores.csv)

## Coverage, classes and review timing

| Clock | Period | Hours | A valid | A zeros | Complete pairs | Audit hours | Audit valid | Busy | Quiet | Audit gain | Full audit bounds | Joint gain | Full joint bounds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Full | 17516 | 17515 | 4122 | 17515 | 4151 | 4150 | 87 | 4063 | +0.000 | [0.000, 0.000] | +0.000 | [0.000, 0.000] |
| delayed | 2017 | 8758 | 8757 | 2027 | 8757 | 2087 | 2086 | 41 | 2045 | +0.000 | [0.000, 0.000] | +0.000 | [0.000, 0.000] |
| delayed | 2018 | 8758 | 8758 | 2095 | 8758 | 2064 | 2064 | 46 | 2018 | +0.000 | [0.000, 0.000] | +0.000 | [0.000, 0.000] |
| prompt | Full | 17516 | 17515 | 4122 | 17515 | 4151 | 4150 | 87 | 4063 | +0.000 | [0.000, 0.000] | +0.000 | [0.000, 0.000] |
| prompt | 2017 | 8758 | 8757 | 2027 | 8757 | 2087 | 2086 | 41 | 2045 | +0.000 | [0.000, 0.000] | +0.000 | [0.000, 0.000] |
| prompt | 2018 | 8758 | 8758 | 2095 | 8758 | 2064 | 2064 | 46 | 2018 | +0.000 | [0.000, 0.000] | +0.000 | [0.000, 0.000] |

**Delayed feedback.** Domain-aware direct loss was lower in 0 months, higher in 0 and tied in 24. 0 months had no valid audit labels. 

**Prompt feedback.** Domain-aware direct loss was lower in 0 months, higher in 0 and tied in 24. 0 months had no valid audit labels. 

Each missing A can be busy or quiet under the same completion for both policies. A class-specific gain can therefore range from zero to its contribution on that class. The separate class extrema can require different completions. [Class-specific bounds](class_gain_bounds.csv) · [Monthly source availability](availability.csv) · [Issued joint score comparisons](joint_gains.csv) · [Primary attaining outcomes on unobserved rows](bounds_witness.csv.gz)

## Paired domain rules, calibration and shifts

The domain-aware direct model predicted 85.52 busy audit hours against 87 observed on the delayed clock. Its mean probability differed from the empirical frequency by -0.036 percentage points.

| Clock | Domain model | Original comparator | Changed A forecasts | Withheld gain | Busy | Quiet | A-hit gain | Full hit bounds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Domain-aware direct | Original direct | 0 | +0.000 | +0.000 | +0.000 | +0 | [0, 0] |
| delayed | Domain-aware staged | Original staged | 0 | +0.000 | +0.000 | +0.000 | +0 | [0, 0] |
| delayed | Domain-aware immediate pair | Original immediate pair | 7471 | -0.969 | -1.500 | +0.530 | +0 | [0, 0] |
| prompt | Domain-aware direct | Original direct | 0 | +0.000 | +0.000 | +0.000 | +0 | [0, 0] |
| prompt | Domain-aware staged | Original staged | 0 | +0.000 | +0.000 | +0.000 | +0 | [0, 0] |
| prompt | Domain-aware immediate pair | Original immediate pair | 10721 | -2.873 | -5.692 | +2.819 | +1 | [1, 1] |

| Clock | Policy | Audit valid | Busy | Expected busy | Mean probability | Busy fraction | Brier | ECE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Domain-aware direct | 4150 | 87 | 85.5 | 0.0206 | 0.0210 | 0.01372 | 0.00265 |
| delayed | Original direct | 4150 | 87 | 85.5 | 0.0206 | 0.0210 | 0.01372 | 0.00265 |
| delayed | Domain-aware staged | 4150 | 87 | 85.5 | 0.0206 | 0.0210 | 0.01372 | 0.00265 |
| delayed | Original staged | 4150 | 87 | 85.5 | 0.0206 | 0.0210 | 0.01372 | 0.00265 |
| delayed | Domain-aware immediate pair | 4150 | 87 | 83.2 | 0.0200 | 0.0210 | 0.01617 | 0.00761 |
| delayed | Original immediate pair | 4150 | 87 | 83.7 | 0.0202 | 0.0210 | 0.01617 | 0.00748 |
| delayed | Immediate three-band | 4150 | 87 | 84.0 | 0.0203 | 0.0210 | 0.01617 | 0.00740 |
| delayed | Immediate fixed stump | 4150 | 87 | 81.3 | 0.0196 | 0.0210 | 0.01568 | 0.00662 |
| delayed | Global offset | 4150 | 87 | 85.5 | 0.0206 | 0.0210 | 0.01372 | 0.00265 |
| delayed | Bare stump bank | 4150 | 87 | 85.5 | 0.0206 | 0.0210 | 0.01372 | 0.00265 |
| delayed | Guarded native tree | 4150 | 87 | 81.9 | 0.0197 | 0.0210 | 0.01281 | 0.00419 |
| delayed | Unguarded native tree | 4150 | 87 | 81.9 | 0.0197 | 0.0210 | 0.01281 | 0.00419 |
| delayed | Refittable native root | 4150 | 87 | 79.9 | 0.0193 | 0.0210 | 0.01284 | 0.00541 |
| delayed | Immediate native tree | 4150 | 87 | 86.3 | 0.0208 | 0.0210 | 0.01372 | 0.00461 |
| delayed | Direct quarter | 4150 | 87 | 83.5 | 0.0201 | 0.0210 | 0.01281 | 0.00634 |
| delayed | Pooled calendar | 4150 | 87 | 91.8 | 0.0221 | 0.0210 | 0.01441 | 0.00356 |
| delayed | Monthly calendar | 4150 | 87 | 86.4 | 0.0208 | 0.0210 | 0.01309 | 0.00698 |
| delayed | Four-release calendar | 4150 | 87 | 93.8 | 0.0226 | 0.0210 | 0.02066 | 0.00163 |
| prompt | Domain-aware direct | 4150 | 87 | 88.7 | 0.0214 | 0.0210 | 0.01289 | 0.00275 |
| prompt | Original direct | 4150 | 87 | 88.7 | 0.0214 | 0.0210 | 0.01289 | 0.00275 |
| prompt | Domain-aware staged | 4150 | 87 | 88.7 | 0.0214 | 0.0210 | 0.01289 | 0.00275 |
| prompt | Original staged | 4150 | 87 | 88.7 | 0.0214 | 0.0210 | 0.01289 | 0.00275 |
| prompt | Domain-aware immediate pair | 4150 | 87 | 93.7 | 0.0226 | 0.0210 | 0.01426 | 0.00615 |
| prompt | Original immediate pair | 4150 | 87 | 97.0 | 0.0234 | 0.0210 | 0.01408 | 0.00613 |
| prompt | Immediate three-band | 4150 | 87 | 93.7 | 0.0226 | 0.0210 | 0.01426 | 0.00615 |
| prompt | Immediate fixed stump | 4150 | 87 | 89.7 | 0.0216 | 0.0210 | 0.01343 | 0.00429 |
| prompt | Global offset | 4150 | 87 | 88.7 | 0.0214 | 0.0210 | 0.01289 | 0.00275 |
| prompt | Bare stump bank | 4150 | 87 | 88.7 | 0.0214 | 0.0210 | 0.01289 | 0.00275 |
| prompt | Guarded native tree | 4150 | 87 | 84.0 | 0.0202 | 0.0210 | 0.01278 | 0.00284 |
| prompt | Unguarded native tree | 4150 | 87 | 84.0 | 0.0202 | 0.0210 | 0.01278 | 0.00284 |
| prompt | Refittable native root | 4150 | 87 | 79.4 | 0.0191 | 0.0210 | 0.01307 | 0.00408 |
| prompt | Immediate native tree | 4150 | 87 | 90.2 | 0.0217 | 0.0210 | 0.01332 | 0.00241 |
| prompt | Direct quarter | 4150 | 87 | 84.2 | 0.0203 | 0.0210 | 0.01278 | 0.00580 |
| prompt | Pooled calendar | 4150 | 87 | 91.7 | 0.0221 | 0.0210 | 0.01431 | 0.00310 |
| prompt | Monthly calendar | 4150 | 87 | 86.3 | 0.0208 | 0.0210 | 0.01307 | 0.00687 |
| prompt | Four-release calendar | 4150 | 87 | 94.6 | 0.0228 | 0.0210 | 0.02055 | 0.00183 |

Reliability uses the ten predeclared probability bins. Empty bins contribute zero weight and have undefined observed rates. [All monthly and yearly calibration](calibration.csv) · [Complete reliability bins](calibration_bins.csv)

| Clock | Policy | Plan | Assigned | Valid selected | Observed hits | Possible hit count | Domain-direct hit gain | Full gain interval |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Domain-aware direct | a | 1744 | 1744 | 380 | [380, 380] | — | — |
| delayed | Domain-aware direct | exclusive | 1744 | 1744 | 530 | [530, 530] | — | — |
| delayed | Original direct | a | 1744 | 1744 | 380 | [380, 380] | +0 | [0, 0] |
| delayed | Original direct | exclusive | 1744 | 1744 | 530 | [530, 530] | +0 | [0, 0] |
| delayed | Domain-aware staged | a | 1744 | 1744 | 380 | [380, 380] | +0 | [0, 0] |
| delayed | Domain-aware staged | exclusive | 1744 | 1744 | 530 | [530, 530] | +0 | [0, 0] |
| delayed | Original staged | a | 1744 | 1744 | 380 | [380, 380] | +0 | [0, 0] |
| delayed | Original staged | exclusive | 1744 | 1744 | 530 | [530, 530] | +0 | [0, 0] |
| delayed | Domain-aware immediate pair | a | 1744 | 1744 | 380 | [380, 380] | +0 | [0, 0] |
| delayed | Domain-aware immediate pair | exclusive | 1744 | 1744 | 511 | [511, 511] | +19 | [19, 19] |
| delayed | Original immediate pair | a | 1744 | 1744 | 380 | [380, 380] | +0 | [0, 0] |
| delayed | Original immediate pair | exclusive | 1744 | 1744 | 511 | [511, 511] | +19 | [19, 19] |
| delayed | Immediate three-band | a | 1744 | 1744 | 380 | [380, 380] | +0 | [0, 0] |
| delayed | Immediate three-band | exclusive | 1744 | 1744 | 511 | [511, 511] | +19 | [19, 19] |
| delayed | Immediate fixed stump | a | 1744 | 1744 | 380 | [380, 380] | +0 | [0, 0] |
| delayed | Immediate fixed stump | exclusive | 1744 | 1744 | 510 | [510, 510] | +20 | [20, 20] |
| delayed | Global offset | a | 1744 | 1744 | 380 | [380, 380] | +0 | [0, 0] |
| delayed | Global offset | exclusive | 1744 | 1744 | 530 | [530, 530] | +0 | [0, 0] |
| delayed | Bare stump bank | a | 1744 | 1744 | 380 | [380, 380] | +0 | [0, 0] |
| delayed | Bare stump bank | exclusive | 1744 | 1744 | 530 | [530, 530] | +0 | [0, 0] |
| delayed | Guarded native tree | a | 1744 | 1744 | 381 | [381, 381] | -1 | [-1, -1] |
| delayed | Guarded native tree | exclusive | 1744 | 1744 | 545 | [545, 545] | -15 | [-15, -15] |
| delayed | Unguarded native tree | a | 1744 | 1744 | 381 | [381, 381] | -1 | [-1, -1] |
| delayed | Unguarded native tree | exclusive | 1744 | 1744 | 545 | [545, 545] | -15 | [-15, -15] |
| delayed | Refittable native root | a | 1744 | 1744 | 381 | [381, 381] | -1 | [-1, -1] |
| delayed | Refittable native root | exclusive | 1744 | 1744 | 546 | [546, 546] | -16 | [-16, -16] |
| delayed | Immediate native tree | a | 1744 | 1744 | 381 | [381, 381] | -1 | [-1, -1] |
| delayed | Immediate native tree | exclusive | 1744 | 1744 | 536 | [536, 536] | -6 | [-6, -6] |
| delayed | Direct quarter | a | 1744 | 1744 | 381 | [381, 381] | -1 | [-1, -1] |
| delayed | Direct quarter | exclusive | 1744 | 1744 | 546 | [546, 546] | -16 | [-16, -16] |
| delayed | Pooled calendar | a | 1744 | 1744 | 379 | [379, 379] | +1 | [1, 1] |
| delayed | Pooled calendar | exclusive | 1744 | 1744 | 539 | [539, 539] | -9 | [-9, -9] |
| delayed | Monthly calendar | a | 1744 | 1744 | 381 | [381, 381] | -1 | [-1, -1] |
| delayed | Monthly calendar | exclusive | 1744 | 1744 | 542 | [542, 542] | -12 | [-12, -12] |
| delayed | Four-release calendar | a | 1744 | 1744 | 33 | [33, 33] | +347 | [347, 347] |
| delayed | Four-release calendar | exclusive | 1744 | 1744 | 353 | [353, 353] | +177 | [177, 177] |
| prompt | Domain-aware direct | a | 1744 | 1744 | 380 | [380, 380] | — | — |
| prompt | Domain-aware direct | exclusive | 1744 | 1744 | 534 | [534, 534] | — | — |
| prompt | Original direct | a | 1744 | 1744 | 380 | [380, 380] | +0 | [0, 0] |
| prompt | Original direct | exclusive | 1744 | 1744 | 534 | [534, 534] | +0 | [0, 0] |
| prompt | Domain-aware staged | a | 1744 | 1744 | 380 | [380, 380] | +0 | [0, 0] |
| prompt | Domain-aware staged | exclusive | 1744 | 1744 | 534 | [534, 534] | +0 | [0, 0] |
| prompt | Original staged | a | 1744 | 1744 | 380 | [380, 380] | +0 | [0, 0] |
| prompt | Original staged | exclusive | 1744 | 1744 | 534 | [534, 534] | +0 | [0, 0] |
| prompt | Domain-aware immediate pair | a | 1744 | 1744 | 381 | [381, 381] | -1 | [-1, -1] |
| prompt | Domain-aware immediate pair | exclusive | 1744 | 1744 | 513 | [513, 513] | +21 | [21, 21] |
| prompt | Original immediate pair | a | 1744 | 1744 | 380 | [380, 380] | +0 | [0, 0] |
| prompt | Original immediate pair | exclusive | 1744 | 1744 | 501 | [501, 501] | +33 | [33, 33] |
| prompt | Immediate three-band | a | 1744 | 1744 | 381 | [381, 381] | -1 | [-1, -1] |
| prompt | Immediate three-band | exclusive | 1744 | 1744 | 513 | [513, 513] | +21 | [21, 21] |
| prompt | Immediate fixed stump | a | 1744 | 1744 | 381 | [381, 381] | -1 | [-1, -1] |
| prompt | Immediate fixed stump | exclusive | 1744 | 1744 | 514 | [514, 514] | +20 | [20, 20] |
| prompt | Global offset | a | 1744 | 1744 | 380 | [380, 380] | +0 | [0, 0] |
| prompt | Global offset | exclusive | 1744 | 1744 | 534 | [534, 534] | +0 | [0, 0] |
| prompt | Bare stump bank | a | 1744 | 1744 | 380 | [380, 380] | +0 | [0, 0] |
| prompt | Bare stump bank | exclusive | 1744 | 1744 | 534 | [534, 534] | +0 | [0, 0] |
| prompt | Guarded native tree | a | 1744 | 1744 | 381 | [381, 381] | -1 | [-1, -1] |
| prompt | Guarded native tree | exclusive | 1744 | 1744 | 541 | [541, 541] | -7 | [-7, -7] |
| prompt | Unguarded native tree | a | 1744 | 1744 | 381 | [381, 381] | -1 | [-1, -1] |
| prompt | Unguarded native tree | exclusive | 1744 | 1744 | 541 | [541, 541] | -7 | [-7, -7] |
| prompt | Refittable native root | a | 1744 | 1744 | 381 | [381, 381] | -1 | [-1, -1] |
| prompt | Refittable native root | exclusive | 1744 | 1744 | 541 | [541, 541] | -7 | [-7, -7] |
| prompt | Immediate native tree | a | 1744 | 1744 | 381 | [381, 381] | -1 | [-1, -1] |
| prompt | Immediate native tree | exclusive | 1744 | 1744 | 533 | [533, 533] | +1 | [1, 1] |
| prompt | Direct quarter | a | 1744 | 1744 | 381 | [381, 381] | -1 | [-1, -1] |
| prompt | Direct quarter | exclusive | 1744 | 1744 | 547 | [547, 547] | -13 | [-13, -13] |
| prompt | Pooled calendar | a | 1744 | 1744 | 379 | [379, 379] | +1 | [1, 1] |
| prompt | Pooled calendar | exclusive | 1744 | 1744 | 540 | [540, 540] | -6 | [-6, -6] |
| prompt | Monthly calendar | a | 1744 | 1744 | 381 | [381, 381] | -1 | [-1, -1] |
| prompt | Monthly calendar | exclusive | 1744 | 1744 | 542 | [542, 542] | -8 | [-8, -8] |
| prompt | Four-release calendar | a | 1744 | 1744 | 33 | [33, 33] | +347 | [347, 347] |
| prompt | Four-release calendar | exclusive | 1744 | 1744 | 351 | [351, 351] | +183 | [183, 183] |

Every monthly plan selects floor(intended hours / 10) distinct hours. A-only shifts capture any busy A event. Exclusive shifts capture the chosen field only if the other field is quiet. Both arms receive the same unknown physical state when paired. Counter observations quantify potential coverage. Staffing effects and historical first-publication times are unavailable. [Month-by-month shift results](shift_gains.csv) · [Original selections and tie keys](schedule.csv.gz) · [Each policy’s choice at every hour](shift_choices.csv.gz) · [Field-specific gains](directional_shift_gains.csv)

## Did the extra three-region candidates reach service?

The declaration describes every possible hour and day type before fitting. A certified empty fourth cell is excluded from that candidate’s fit. A physically possible cell with too few released readings still disqualifies a candidate. The counterfactual nominee below uses the same opening history and incumbent. The served paths include all later decisions.

On delayed feedback, allowing three cells changed 3 of 5 direct-policy nominees on the original history and changed the selected state at 0 of those openings. The operational domain-aware direct path served a three-region correction in 0 months. Its A probabilities differed from original direct in 0 of 24 issues.

On prompt feedback, allowing three cells changed 6 of 6 direct-policy nominees on the original history and changed the selected state at 0 of those openings. The operational domain-aware direct path served a three-region correction in 0 months. Its A probabilities differed from original direct in 0 of 24 issues.

| Clock | Model | Matched openings | Nominee changed | New three-region nominees | Issues serving three regions | Issues with identical forecasts | Changed valid audit forecasts |
| --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Domain-aware direct | 5 | 3 | 3 | 0 | 24 | 0 |
| delayed | Domain-aware staged | 5 | 0 | 0 | 0 | 24 | 0 |
| delayed | Domain-aware immediate pair | 5 | 4 | 4 | 20 | 4 | 1765 |
| prompt | Domain-aware direct | 6 | 6 | 6 | 0 | 24 | 0 |
| prompt | Domain-aware staged | 6 | 0 | 0 | 0 | 24 | 0 |
| prompt | Domain-aware immediate pair | 6 | 6 | 6 | 24 | 0 | 2482 |

[Same-history displaced nominees](nominee_displacement.csv) · [Original issue-by-issue paths](matched_paths.csv) · [Gate decisions and terminal exposure](review_decisions.csv)

## Measured operational cost

Each policy was measured on its own site and clock. A residual policy includes one copy of the shared calendar and bank. Native tree and calendar controls use their actual components. Three reordered replays supply timings. A separate traced pass records peak Python-visible allocations. Sums of peak numeric component bytes are upper bounds.

| Clock | Policy | First issue ms | Issue µs/hour | Residual issue µs/hour | Release µs/hour | Numeric peak upper MiB | Traced peak MiB |
| --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Domain-aware direct | 275.39 | 64.845 | 63.040 | 0.819 | 0.515 | 2.829 |
| delayed | Original direct | 68.94 | 17.801 | 16.814 | 0.759 | 0.515 | 3.166 |
| delayed | Domain-aware staged | 14.02 | 4.928 | 4.326 | 0.576 | 0.492 | 2.702 |
| delayed | Original staged | 13.69 | 5.064 | 4.153 | 1.000 | 0.492 | 3.161 |
| delayed | Domain-aware immediate pair | 254.82 | 53.297 | 51.980 | 0.802 | 0.481 | 2.940 |
| delayed | Original immediate pair | 45.41 | 14.985 | 14.255 | 0.757 | 0.481 | 3.163 |
| delayed | Immediate three-band | 138.47 | 34.642 | 33.830 | 0.625 | 0.481 | 2.861 |
| delayed | Immediate fixed stump | 18.30 | 4.462 | 3.833 | 0.733 | 0.481 | 3.162 |
| delayed | Global offset | 1.78 | 1.101 | 0.478 | 0.606 | 0.481 | 3.158 |
| delayed | Bare stump bank | 0.43 | 0.557 | — | 2.319 | 0.278 | 2.535 |
| delayed | Guarded native tree | 7.33 | 2.970 | — | 0.251 | 1.208 | 12.386 |
| delayed | Unguarded native tree | 7.32 | 3.131 | — | 0.276 | 1.208 | 12.375 |
| delayed | Refittable native root | 6.32 | 1.026 | — | 0.170 | 1.208 | 12.380 |
| delayed | Immediate native tree | 6.82 | 1.911 | — | 0.179 | 1.208 | 12.380 |
| delayed | Direct quarter | 0.07 | 0.141 | — | 0.112 | 0.018 | 0.363 |
| delayed | Pooled calendar | 0.08 | 0.097 | — | 0.049 | 0.014 | 0.357 |
| delayed | Monthly calendar | 0.07 | 0.126 | — | 0.078 | 0.027 | 0.370 |
| delayed | Four-release calendar | 0.07 | 0.090 | — | 0.042 | 0.012 | 0.356 |
| prompt | Domain-aware direct | 176.57 | 52.305 | 51.700 | 0.739 | 0.369 | 2.781 |
| prompt | Original direct | 55.81 | 17.368 | 16.715 | 0.684 | 0.369 | 3.086 |
| prompt | Domain-aware staged | 14.14 | 5.206 | 4.536 | 0.667 | 0.358 | 2.628 |
| prompt | Original staged | 14.06 | 4.812 | 4.163 | 0.679 | 0.358 | 3.096 |
| prompt | Domain-aware immediate pair | 192.81 | 49.433 | 48.802 | 0.638 | 0.352 | 2.911 |
| prompt | Original immediate pair | 43.31 | 13.433 | 12.827 | 0.599 | 0.352 | 3.085 |
| prompt | Immediate three-band | 123.93 | 36.887 | 36.292 | 0.583 | 0.352 | 2.817 |
| prompt | Immediate fixed stump | 13.10 | 4.526 | 3.923 | 0.599 | 0.352 | 3.083 |
| prompt | Global offset | 1.85 | 1.504 | 0.559 | 0.638 | 0.352 | 3.085 |
| prompt | Bare stump bank | 0.42 | 0.554 | — | 0.452 | 0.202 | 2.487 |
| prompt | Guarded native tree | 7.23 | 1.728 | — | 0.255 | 1.182 | 12.868 |
| prompt | Unguarded native tree | 7.88 | 1.973 | — | 0.282 | 1.182 | 12.857 |
| prompt | Refittable native root | 6.83 | 1.368 | — | 0.232 | 1.182 | 12.868 |
| prompt | Immediate native tree | 7.48 | 2.106 | — | 0.212 | 1.182 | 12.856 |
| prompt | Direct quarter | 0.06 | 0.119 | — | 0.083 | 0.017 | 0.361 |
| prompt | Pooled calendar | 0.07 | 0.102 | — | 0.070 | 0.013 | 0.355 |
| prompt | Monthly calendar | 0.08 | 0.107 | — | 0.064 | 0.026 | 0.370 |
| prompt | Four-release calendar | 0.07 | 0.093 | — | 0.049 | 0.012 | 0.355 |

On the delayed clock, issuing the domain-aware direct policy took 64.845 µs per intended hour, compared with 17.801 for original direct and 0.557 for the bare bank.

On the prompt clock, issuing the domain-aware direct policy took 52.305 µs per intended hour, compared with 17.368 for original direct and 0.554 for the bare bank.

| Clock | Model | Raw candidates | Eligible | Distinct partitions | Eligible partitions | Duplicate eligible fits | Reachable cells checked | Leaf/offset scores | Shadow role-rows | Catalog metadata bytes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Domain-aware direct | 1,755 | 1,755 | 1,745 | 1,745 | 10 | 5,480 | 60,335 | 52,308 | 149,765 |
| delayed | Original direct | 1,755 | 475 | — | — | — | — | 18,095 | 52,308 | — |
| delayed | Domain-aware staged | 130 | 130 | 130 | 130 | 0 | 260 | 2,915 | 29,082 | 149,765 |
| delayed | Original staged | 130 | 130 | — | — | — | — | 2,915 | 29,082 | — |
| delayed | Domain-aware immediate pair | 1,625 | 1,625 | 1,615 | 1,615 | 10 | 5,220 | 57,420 | 0 | 149,765 |
| delayed | Original immediate pair | 1,625 | 345 | — | — | — | — | 15,180 | 0 | — |
| delayed | Immediate three-band | 1,265 | 1,265 | 1,265 | 1,265 | 0 | 3,795 | 41,745 | 0 | 149,765 |
| prompt | Domain-aware direct | 2,106 | 2,106 | 2,094 | 2,094 | 12 | 6,576 | 72,402 | 70,064 | 149,765 |
| prompt | Original direct | 2,106 | 570 | — | — | — | — | 21,714 | 64,306 | — |
| prompt | Domain-aware staged | 156 | 156 | 156 | 156 | 0 | 312 | 3,498 | 35,032 | 149,765 |
| prompt | Original staged | 156 | 156 | — | — | — | — | 3,498 | 35,032 | — |
| prompt | Domain-aware immediate pair | 1,950 | 1,950 | 1,938 | 1,938 | 12 | 6,264 | 68,904 | 0 | 149,765 |
| prompt | Original immediate pair | 1,950 | 414 | — | — | — | — | 18,216 | 0 | — |
| prompt | Immediate three-band | 1,518 | 1,518 | 1,518 | 1,518 | 0 | 4,554 | 50,094 | 0 | 149,765 |

Distinct partition counts are accumulated across openings. Unmeasured implementation-specific counters are blank. The domain certificate and catalog have additional retained array and Python metadata scopes, and the costs file lists these separately from the numeric-state upper bound.

Retrospective construction of the delayed A-busy domain-direct schedule took 0.374 µs per issued hour for sorting, or 1.609 µs including the common tie keys.

Retrospective construction of the delayed exclusive domain-direct schedule took 0.698 µs per issued hour for sorting, or 1.932 µs including the common tie keys.

[Standalone wall and CPU time, component peaks and search work](costs.csv) · [Raw counts by phase and policy](work_counts.csv) · [Separate schedule ranking prices](schedule_costs.csv) · [Source and audit storage](data_costs.csv)

[Nominations, three-cell service, vetoes and exposure](MECHANISM.md)

A clean reissue reproduced 33 deterministic artifacts byte-for-byte and reconciled each retained standalone state maximum. [Site reproduction receipt](reproduction.json)

[Independent check of both field primaries and the missing audit reading](../../checks/primary_field.md)

[Immutable issue receipt](execution_receipt.json) · [Original forecasts](panels.csv.gz) · [Machine-readable results](results.json)

To rebuild the report, run the following from the repository root.

```sh
python3 -B research/growth_coordination_20261120/round_25/evaluation/make_report.py --site broadway
```
