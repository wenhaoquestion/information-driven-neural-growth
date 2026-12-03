# Fremont Bridge bank corrections, 2015–16

With two-month feedback, the direct-pair correction increased withheld log loss by **111.574 nats** against the global-only correction across **4,775** observations. Global loss was 1,594.991 nats and direct-pair loss was 1,706.566. Global minus direct was -0.023366 nats per reading. Busy readings (2,574) contributed -61.977 nats and quiet readings (2,201) -49.597.

On all valid A readings, including dates released during learning, the gain was -426.672 nats. At the same budget of 1,746 shifts, direct covered 16 fewer A-busy events and covered 29 fewer exclusive events than global. It had 100.314 nats more withheld loss than the bare bank. [Original shifts](schedule.csv.gz) · [All scored alternatives](direct_comparisons.csv)

This prespecified field comparison reuses published outcomes and baseline forecasts. A is `fremont_bridge_sb` and B is `fremont_bridge_nb`. Busy A means at least 25 passages at the named bridge counter in an intended hour. City metadata assigns the sidewalk names inconsistently. The loop measures passages without resolving travel direction. The learners had no scored B readings and received valid A only on the prescribed non-audit dates at first release. [Registered field method](../PROTOCOL.md) · [Registered scoring and schedules](../OUTCOMES_PROTOCOL.md) · [Original census](../../../round_23/evaluation/source/CENSUS.md)

## Direct pair against the alternatives

Direct can challenge a global offset with a crossed pair immediately. Staged must first admit a stump. The two fixed-capacity controls select a new stump or crossed pair at each opening and serve it immediately. Every new residual acts on the same evolving bank. Positive loss gains below favor direct pair.

### Two-month feedback

| Rank | Policy | Raw withheld loss | Gain vs direct | Busy gain | Quiet gain | All-valid A gain | Full audit bounds |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Direct quarter | 1,473.363 | -233.203 | -82.652 | -150.550 | -850.479 | [-233.20, -233.20] |
| 2 | Prior refittable root | 1,495.931 | -210.635 | -53.921 | -156.714 | -764.267 | [-210.64, -210.64] |
| 3 | Monthly calendar | 1,500.665 | -205.900 | -78.681 | -127.219 | -759.432 | [-205.90, -205.90] |
| 4 | Prior unguarded tree | 1,539.867 | -166.699 | -159.062 | -7.637 | -644.865 | [-166.70, -166.70] |
| 5 | Prior immediate tree | 1,541.002 | -165.564 | -35.180 | -130.384 | -594.471 | [-165.56, -165.56] |
| 6 | Prior guarded tree | 1,542.626 | -163.939 | -152.081 | -11.858 | -656.795 | [-163.94, -163.94] |
| 7 | Global offset | 1,594.991 | -111.574 | -61.977 | -49.597 | -426.672 | [-111.57, -111.57] |
| 8 | Bare stump bank | 1,606.252 | -100.314 | -96.193 | -4.121 | -392.045 | [-100.31, -100.31] |
| 9 | Staged tree | 1,616.858 | -89.707 | -43.486 | -46.221 | -278.348 | [-89.71, -89.71] |
| 10 | Pooled calendar | 1,687.139 | -19.427 | -7.619 | -11.808 | -100.378 | [-19.43, -19.43] |
| 11 | Direct pair | 1,706.566 | — | — | — | — | — |
| 12 | Immediate fixed pair | 1,991.453 | +284.887 | +61.815 | +223.072 | +1,079.776 | [284.89, 284.89] |
| 13 | Immediate fixed stump | 2,008.551 | +301.985 | +66.361 | +235.624 | +1,116.274 | [301.98, 301.98] |
| 14 | Four-release calendar | 3,420.170 | +1,713.604 | +963.812 | +749.792 | +6,370.701 | [1,713.60, 1,713.60] |

The lowest measured loss belonged to Direct quarter. Direct ranked 11 of 14. The direct gain over staged was -89.707 nats, over the bare bank -100.314, and over an immediately refitted crossed pair +284.887.

### One-month feedback

| Rank | Policy | Raw withheld loss | Gain vs direct | Busy gain | Quiet gain | All-valid A gain | Full audit bounds |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Bare stump bank | 1,372.177 | -43.071 | +3.742 | -46.813 | -141.047 | [-43.07, -43.07] |
| 2 | Prior immediate tree | 1,376.753 | -38.495 | +64.986 | -103.481 | -103.811 | [-38.49, -38.49] |
| 3 | Prior unguarded tree | 1,377.770 | -37.478 | +116.774 | -154.253 | -114.368 | [-37.48, -37.48] |
| 4 | Prior guarded tree | 1,380.893 | -34.356 | +123.816 | -158.172 | -90.511 | [-34.36, -34.36] |
| 5 | Global offset | 1,395.224 | -20.024 | -2.150 | -17.874 | -54.724 | [-20.02, -20.02] |
| 5 | Staged tree | 1,395.224 | -20.024 | -2.150 | -17.874 | -54.724 | [-20.02, -20.02] |
| 7 | Direct quarter | 1,402.835 | -12.414 | +53.708 | -66.121 | -51.619 | [-12.41, -12.41] |
| 8 | Direct pair | 1,415.248 | — | — | — | — | — |
| 9 | Monthly calendar | 1,478.353 | +63.105 | +78.421 | -15.316 | +182.547 | [63.10, 63.10] |
| 10 | Prior refittable root | 1,527.633 | +112.385 | +143.431 | -31.046 | +316.648 | [112.38, 112.38] |
| 11 | Immediate fixed pair | 1,577.426 | +162.177 | +70.328 | +91.849 | +691.054 | [162.18, 162.18] |
| 12 | Pooled calendar | 1,644.122 | +228.873 | +141.103 | +87.770 | +772.869 | [228.87, 228.87] |
| 13 | Immediate fixed stump | 1,645.908 | +230.660 | +111.029 | +119.630 | +962.455 | [230.66, 230.66] |
| 14 | Four-release calendar | 3,305.202 | +1,889.953 | +1,068.825 | +821.128 | +6,979.253 | [1,889.95, 1,889.95] |

The lowest measured loss belonged to Bare stump bank. Direct ranked 8 of 14. The direct gain over staged was -20.024 nats, over the bare bank -43.071, and over an immediately refitted crossed pair +162.177.

The assignments, scores and reliability summaries of all nine historical policies were checked against their original site results. [Direct against all 13 alternatives](direct_comparisons.csv) · [All 91 paired A scores](a_gains.csv) · [Absolute loss, ranks and classes](a_scores.csv) · [Bounds on each class contribution](class_gain_bounds.csv)

As a descriptive extension, the class-bound table allows each missing A outcome either to contribute its own class-specific gain or to contribute zero by falling in the other class. The busy and quiet extrema are individually attainable and can require different completions. All withheld class contributions at this site are fully measured.

## When the gains occurred

| Clock | Period | Hours | Valid pairs | Audit hours | Audit valid | Busy | Quiet | Busy gain | Quiet gain | Audit gain | Joint gain | Full joint bounds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Full | 17540 | 17537 | 4775 | 4775 | 2574 | 2201 | -61.977 | -49.597 | -111.574 | -426.672 | [-426.67, -426.67] |
| delayed | 2015 | 8758 | 8755 | 2279 | 2279 | 1208 | 1071 | -46.648 | -27.634 | -74.282 | -255.609 | [-255.61, -255.61] |
| delayed | 2016 | 8782 | 8782 | 2496 | 2496 | 1366 | 1130 | -15.329 | -21.963 | -37.292 | -171.063 | [-171.06, -171.06] |
| prompt | Full | 17540 | 17537 | 4775 | 4775 | 2574 | 2201 | -2.150 | -17.874 | -20.024 | -54.724 | [-54.72, -54.72] |
| prompt | 2015 | 8758 | 8755 | 2279 | 2279 | 1208 | 1071 | +1.838 | -1.473 | +0.365 | -27.522 | [-27.52, -27.52] |
| prompt | 2016 | 8782 | 8782 | 2496 | 2496 | 1366 | 1130 | -3.988 | -16.401 | -20.389 | -27.203 | [-27.20, -27.20] |

**Delayed feedback.** Direct had lower loss in 1 months, higher loss in 18, and equal measured loss in 5. 0 had no valid audit targets. Months with higher direct loss were 2015-06 (-12.53), 2015-07 (-12.39), 2015-08 (-7.02), 2015-09 (-13.42), 2015-10 (-13.54), 2015-11 (-7.03), 2015-12 (-8.37), 2016-01 (-2.68), 2016-02 (-5.82), 2016-03 (-3.76), 2016-04 (-2.11), 2016-05 (-0.20), 2016-06 (-6.36), 2016-07 (-2.00), 2016-08 (-3.86), 2016-09 (-5.68), 2016-10 (-3.96), 2016-11 (-2.76).

**Prompt feedback.** Direct had lower loss in 6 months, higher loss in 10, and equal measured loss in 8. 0 had no valid audit targets. Months with higher direct loss were 2015-10 (-4.54), 2015-12 (-1.71), 2016-03 (-4.46), 2016-04 (-2.94), 2016-05 (-1.78), 2016-08 (-0.54), 2016-09 (-8.85), 2016-10 (-3.39), 2016-11 (-1.63), 2016-12 (-3.10).

[All 24 monthly class contributions](direct_comparisons.csv) · [Source coverage and state frequencies](coverage.csv) · [Reasons by field](availability.csv) · [Four-state bounds](joint_gains.csv)

## Calibration on withheld readings

The delayed direct-pair forecast expected 2,607.4 busy hours against 2,574 measured. Its mean probability differed from the measured frequency by +0.70 percentage points. Its Brier score was 0.10777, compared with 0.10126 for the global correction.

| Clock | Policy | Mean probability | Busy fraction | Mean minus fraction | Expected busy | Observed busy | Brier | ECE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Direct pair | 0.5460 | 0.5391 | +0.0070 | 2,607.4 | 2574 | 0.10777 | 0.04121 |
| delayed | Global offset | 0.5492 | 0.5391 | +0.0102 | 2,622.6 | 2574 | 0.10126 | 0.03634 |
| delayed | Staged tree | 0.5472 | 0.5391 | +0.0082 | 2,613.0 | 2574 | 0.10202 | 0.03823 |
| delayed | Immediate fixed stump | 0.5480 | 0.5391 | +0.0089 | 2,616.6 | 2574 | 0.12294 | 0.07584 |
| delayed | Immediate fixed pair | 0.5468 | 0.5391 | +0.0077 | 2,610.8 | 2574 | 0.12124 | 0.07722 |
| delayed | Bare stump bank | 0.5564 | 0.5391 | +0.0174 | 2,657.0 | 2574 | 0.10163 | 0.03883 |
| delayed | Prior guarded tree | 0.5669 | 0.5391 | +0.0278 | 2,707.0 | 2574 | 0.09780 | 0.03254 |
| delayed | Prior unguarded tree | 0.5681 | 0.5391 | +0.0291 | 2,712.9 | 2574 | 0.09776 | 0.03370 |
| delayed | Prior refittable root | 0.5439 | 0.5391 | +0.0048 | 2,596.9 | 2574 | 0.09497 | 0.02572 |
| delayed | Prior immediate tree | 0.5446 | 0.5391 | +0.0055 | 2,600.5 | 2574 | 0.09808 | 0.02388 |
| delayed | Direct quarter | 0.5479 | 0.5391 | +0.0088 | 2,616.0 | 2574 | 0.09357 | 0.02049 |
| delayed | Pooled calendar | 0.5467 | 0.5391 | +0.0076 | 2,610.3 | 2574 | 0.10817 | 0.02607 |
| delayed | Monthly calendar | 0.5492 | 0.5391 | +0.0101 | 2,622.4 | 2574 | 0.09498 | 0.02858 |
| delayed | Four-release calendar | 0.5395 | 0.5391 | +0.0004 | 2,576.0 | 2574 | 0.26120 | 0.09205 |
| prompt | Direct pair | 0.5556 | 0.5391 | +0.0166 | 2,653.1 | 2574 | 0.09083 | 0.02610 |
| prompt | Global offset | 0.5550 | 0.5391 | +0.0160 | 2,650.3 | 2574 | 0.09017 | 0.02618 |
| prompt | Staged tree | 0.5550 | 0.5391 | +0.0160 | 2,650.3 | 2574 | 0.09017 | 0.02618 |
| prompt | Immediate fixed stump | 0.5478 | 0.5391 | +0.0088 | 2,615.9 | 2574 | 0.10433 | 0.04707 |
| prompt | Immediate fixed pair | 0.5482 | 0.5391 | +0.0091 | 2,617.7 | 2574 | 0.09837 | 0.04040 |
| prompt | Bare stump bank | 0.5525 | 0.5391 | +0.0134 | 2,638.0 | 2574 | 0.08899 | 0.02432 |
| prompt | Prior guarded tree | 0.5325 | 0.5391 | -0.0065 | 2,542.8 | 2574 | 0.08824 | 0.01853 |
| prompt | Prior unguarded tree | 0.5337 | 0.5391 | -0.0054 | 2,548.3 | 2574 | 0.08831 | 0.02135 |
| prompt | Prior refittable root | 0.5410 | 0.5391 | +0.0020 | 2,583.4 | 2574 | 0.10025 | 0.02174 |
| prompt | Prior immediate tree | 0.5443 | 0.5391 | +0.0052 | 2,599.1 | 2574 | 0.08928 | 0.01885 |
| prompt | Direct quarter | 0.5477 | 0.5391 | +0.0087 | 2,615.3 | 2574 | 0.09100 | 0.01445 |
| prompt | Pooled calendar | 0.5465 | 0.5391 | +0.0075 | 2,609.7 | 2574 | 0.10643 | 0.02492 |
| prompt | Monthly calendar | 0.5491 | 0.5391 | +0.0100 | 2,621.8 | 2574 | 0.09429 | 0.02716 |
| prompt | Four-release calendar | 0.5410 | 0.5391 | +0.0019 | 2,583.2 | 2574 | 0.24944 | 0.03747 |

Calibration uses ten fixed bins and counts every valid withheld hour once. ECE weights each bin’s absolute error by its observed size. [Window, yearly and monthly calibration](calibration.csv) · [All decile counts](calibration_bins.csv)

## Which shifts the forecasts selected

| Clock | Policy | Plan | Planned | Valid | Hits | Hit rate | Direct minus these hits | Full gain range |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Direct pair | a | 1746 | 1746 | 1,687 | 0.966 | — | — |
| delayed | Direct pair | exclusive | 1746 | 1746 | 181 | 0.104 | — | — |
| delayed | Global offset | a | 1746 | 1746 | 1,703 | 0.975 | -16 | [-16, -16] |
| delayed | Global offset | exclusive | 1746 | 1746 | 210 | 0.120 | -29 | [-29, -29] |
| delayed | Staged tree | a | 1746 | 1746 | 1,696 | 0.971 | -9 | [-9, -9] |
| delayed | Staged tree | exclusive | 1746 | 1746 | 207 | 0.119 | -26 | [-26, -26] |
| delayed | Immediate fixed stump | a | 1746 | 1746 | 1,703 | 0.975 | -16 | [-16, -16] |
| delayed | Immediate fixed stump | exclusive | 1746 | 1746 | 176 | 0.101 | +5 | [5, 5] |
| delayed | Immediate fixed pair | a | 1746 | 1746 | 1,707 | 0.978 | -20 | [-20, -20] |
| delayed | Immediate fixed pair | exclusive | 1746 | 1746 | 192 | 0.110 | -11 | [-11, -11] |
| delayed | Bare stump bank | a | 1746 | 1746 | 1,703 | 0.975 | -16 | [-16, -16] |
| delayed | Bare stump bank | exclusive | 1746 | 1746 | 225 | 0.129 | -44 | [-44, -44] |
| delayed | Prior guarded tree | a | 1746 | 1746 | 1,691 | 0.968 | -4 | [-4, -4] |
| delayed | Prior guarded tree | exclusive | 1746 | 1744 | 214 | 0.123 | -33 | [-35, -33] |
| delayed | Prior unguarded tree | a | 1746 | 1746 | 1,691 | 0.968 | -4 | [-4, -4] |
| delayed | Prior unguarded tree | exclusive | 1746 | 1744 | 218 | 0.125 | -37 | [-39, -37] |
| delayed | Prior refittable root | a | 1746 | 1746 | 1,704 | 0.976 | -17 | [-17, -17] |
| delayed | Prior refittable root | exclusive | 1746 | 1746 | 162 | 0.093 | +19 | [19, 19] |
| delayed | Prior immediate tree | a | 1746 | 1746 | 1,704 | 0.976 | -17 | [-17, -17] |
| delayed | Prior immediate tree | exclusive | 1746 | 1746 | 208 | 0.119 | -27 | [-27, -27] |
| delayed | Direct quarter | a | 1746 | 1746 | 1,704 | 0.976 | -17 | [-17, -17] |
| delayed | Direct quarter | exclusive | 1746 | 1746 | 168 | 0.096 | +13 | [13, 13] |
| delayed | Pooled calendar | a | 1746 | 1746 | 1,705 | 0.977 | -18 | [-18, -18] |
| delayed | Pooled calendar | exclusive | 1746 | 1744 | 129 | 0.074 | +52 | [50, 52] |
| delayed | Monthly calendar | a | 1746 | 1746 | 1,700 | 0.974 | -13 | [-13, -13] |
| delayed | Monthly calendar | exclusive | 1746 | 1745 | 168 | 0.096 | +13 | [12, 13] |
| delayed | Four-release calendar | a | 1746 | 1746 | 939 | 0.538 | +748 | [748, 748] |
| delayed | Four-release calendar | exclusive | 1746 | 1745 | 54 | 0.031 | +127 | [126, 127] |
| prompt | Direct pair | a | 1746 | 1746 | 1,692 | 0.969 | — | — |
| prompt | Direct pair | exclusive | 1746 | 1745 | 281 | 0.161 | — | — |
| prompt | Global offset | a | 1746 | 1746 | 1,707 | 0.978 | -15 | [-15, -15] |
| prompt | Global offset | exclusive | 1746 | 1745 | 232 | 0.133 | +49 | [49, 49] |
| prompt | Staged tree | a | 1746 | 1746 | 1,707 | 0.978 | -15 | [-15, -15] |
| prompt | Staged tree | exclusive | 1746 | 1745 | 232 | 0.133 | +49 | [49, 49] |
| prompt | Immediate fixed stump | a | 1746 | 1746 | 1,707 | 0.978 | -15 | [-15, -15] |
| prompt | Immediate fixed stump | exclusive | 1746 | 1745 | 231 | 0.132 | +50 | [50, 50] |
| prompt | Immediate fixed pair | a | 1746 | 1746 | 1,690 | 0.968 | +2 | [2, 2] |
| prompt | Immediate fixed pair | exclusive | 1746 | 1745 | 269 | 0.154 | +12 | [12, 12] |
| prompt | Bare stump bank | a | 1746 | 1746 | 1,707 | 0.978 | -15 | [-15, -15] |
| prompt | Bare stump bank | exclusive | 1746 | 1745 | 230 | 0.132 | +51 | [51, 51] |
| prompt | Prior guarded tree | a | 1746 | 1746 | 1,717 | 0.983 | -25 | [-25, -25] |
| prompt | Prior guarded tree | exclusive | 1746 | 1746 | 221 | 0.127 | +60 | [60, 61] |
| prompt | Prior unguarded tree | a | 1746 | 1746 | 1,717 | 0.983 | -25 | [-25, -25] |
| prompt | Prior unguarded tree | exclusive | 1746 | 1746 | 220 | 0.126 | +61 | [61, 62] |
| prompt | Prior refittable root | a | 1746 | 1746 | 1,705 | 0.977 | -13 | [-13, -13] |
| prompt | Prior refittable root | exclusive | 1746 | 1745 | 170 | 0.097 | +111 | [111, 111] |
| prompt | Prior immediate tree | a | 1746 | 1746 | 1,705 | 0.977 | -13 | [-13, -13] |
| prompt | Prior immediate tree | exclusive | 1746 | 1746 | 219 | 0.125 | +62 | [62, 63] |
| prompt | Direct quarter | a | 1746 | 1746 | 1,705 | 0.977 | -13 | [-13, -13] |
| prompt | Direct quarter | exclusive | 1746 | 1746 | 173 | 0.099 | +108 | [108, 109] |
| prompt | Pooled calendar | a | 1746 | 1746 | 1,704 | 0.976 | -12 | [-12, -12] |
| prompt | Pooled calendar | exclusive | 1746 | 1744 | 136 | 0.078 | +145 | [144, 145] |
| prompt | Monthly calendar | a | 1746 | 1746 | 1,704 | 0.976 | -12 | [-12, -12] |
| prompt | Monthly calendar | exclusive | 1746 | 1745 | 167 | 0.096 | +114 | [114, 114] |
| prompt | Four-release calendar | a | 1746 | 1746 | 939 | 0.538 | +753 | [753, 753] |
| prompt | Four-release calendar | exclusive | 1746 | 1745 | 78 | 0.045 | +203 | [203, 203] |

The A-only shift covers any busy A hour. An exclusive shift covers an hour when its selected field alone was busy. Monthly assignments use floor(intended hours / 10). The sharp intervals evaluate both assignments on the same compatible physical state, including any shared or opposite-field selection. Counter events measure potential observation coverage. Staffing effects and historical first-publication times are unavailable. [All original selected hours](schedule.csv.gz) · [All monthly plans and field-specific contrasts](shift_gains.csv) · [All assigned and unassigned hours](shift_choices.csv.gz) · [Missing outcome witnesses](bounds_witness.csv.gz)

## Served corrections and gate decisions

A crossed pair has four learned offsets. The numbers below count issues by their actual served topology. An accepted decision after the last usable issue has zero service.

| Clock | Policy | Global issues | Stump issues | Crossed issues | First crossed issue (feature IDs) | Gate reviews | Installs | Terminal reviews | Failed hurdles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Direct pair | 5 | 0 | 19 | 2015-06 (18,23) | 5 | 2 | 1 | — |
| delayed | Global offset | 24 | 0 | 0 | — | 5 | 1 | 1 | — |
| delayed | Staged tree | 5 | 19 | 0 | — | 5 | 2 | 1 | ti=4, tr=3 |
| delayed | Immediate fixed stump | 0 | 24 | 0 | — | 0 | 0 | 0 | — |
| delayed | Immediate fixed pair | 0 | 0 | 24 | 2015-01 (18,23) | 0 | 0 | 0 | — |
| prompt | Direct pair | 8 | 0 | 16 | 2015-09 (6,23) | 6 | 2 | 1 | ti=1, tr=1, ts0=1 |
| prompt | Global offset | 24 | 0 | 0 | — | 6 | 1 | 1 | — |
| prompt | Staged tree | 24 | 0 | 0 | — | 6 | 1 | 1 | ti=6, tr=5 |
| prompt | Immediate fixed stump | 0 | 24 | 0 | — | 0 | 0 | 0 | — |
| prompt | Immediate fixed pair | 0 | 0 | 24 | 2015-01 (7,23) | 0 | 0 | 0 | — |

The hurdle names in the table correspond to gains against the incumbent (ti), the refit (tr), and each component stump (ts0 and ts1). [Original issues and releases](issues.jsonl.gz) · [Prospective confirmation probabilities](confirmations.csv.gz)

## What the forecasts cost

New standalone prices time one evolving bank, its calendars and one correction on the same replay. Incremental time prices just the selected correction. The eight inherited policies retain their original measured standalone prices. Time excludes tape loading and commitment checks. Memory is reported as the summed upper bound of individual numeric peaks and as a separate Python-visible allocation trace.

| Clock | Policy | First scored panel ms | Issue µs/hour | Residual issue µs/hour | Release µs/hour | Residual release µs/hour | Numeric peak upper MiB | Traced peak MiB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Direct pair | 131.30 | 8.550 | 7.962 | 1.750 | 0.664 | 0.511 | 3.130 |
| delayed | Global offset | 2.19 | 1.729 | 0.759 | 0.765 | 0.096 | 0.492 | 3.130 |
| delayed | Staged tree | 35.95 | 7.703 | 6.684 | 1.371 | 0.148 | 0.503 | 3.130 |
| delayed | Immediate fixed stump | 20.79 | 5.652 | 4.851 | 0.758 | 0.073 | 0.481 | 3.130 |
| delayed | Immediate fixed pair | 94.71 | 21.562 | 19.376 | 1.056 | 0.080 | 0.481 | 3.131 |
| delayed | Bare stump bank | 0.48 | 0.639 | 0.000 | 0.603 | 0.000 | 0.278 | 2.559 |
| delayed | Prior guarded tree | 6.90 | 1.487 | — | 0.230 | — | 1.207 | 12.170 |
| delayed | Prior unguarded tree | 7.26 | 1.420 | — | 0.230 | — | 1.207 | 12.165 |
| delayed | Prior refittable root | 6.44 | 1.191 | — | 0.185 | — | 1.207 | 12.175 |
| delayed | Prior immediate tree | 7.07 | 1.914 | — | 0.185 | — | 1.207 | 12.166 |
| delayed | Direct quarter | 0.07 | 0.103 | — | 0.056 | — | 0.018 | 0.187 |
| delayed | Pooled calendar | 0.07 | 0.100 | — | 0.064 | — | 0.014 | 0.179 |
| delayed | Monthly calendar | 0.07 | 0.111 | — | 0.065 | — | 0.027 | 0.193 |
| delayed | Four-release calendar | 0.07 | 0.096 | — | 0.051 | — | 0.012 | 0.179 |
| prompt | Direct pair | 87.71 | 12.537 | 11.898 | 1.272 | 0.179 | 0.369 | 3.056 |
| prompt | Global offset | 1.95 | 1.252 | 0.619 | 0.612 | 0.091 | 0.358 | 3.057 |
| prompt | Staged tree | 34.14 | 8.783 | 7.926 | 1.690 | 0.567 | 0.364 | 3.056 |
| prompt | Immediate fixed stump | 24.16 | 9.068 | 8.059 | 0.962 | 0.085 | 0.352 | 3.057 |
| prompt | Immediate fixed pair | 56.34 | 21.945 | 21.345 | 0.637 | 0.066 | 0.352 | 3.057 |
| prompt | Bare stump bank | 0.43 | 0.576 | 0.000 | 0.456 | 0.000 | 0.202 | 2.510 |
| prompt | Prior guarded tree | 7.15 | 1.768 | — | 0.235 | — | 1.180 | 12.649 |
| prompt | Prior unguarded tree | 6.96 | 1.793 | — | 0.237 | — | 1.180 | 12.648 |
| prompt | Prior refittable root | 6.61 | 1.606 | — | 0.203 | — | 1.180 | 12.649 |
| prompt | Prior immediate tree | 7.06 | 1.887 | — | 0.188 | — | 1.180 | 12.647 |
| prompt | Direct quarter | 0.07 | 0.100 | — | 0.054 | — | 0.017 | 0.183 |
| prompt | Pooled calendar | 0.07 | 0.096 | — | 0.052 | — | 0.013 | 0.178 |
| prompt | Monthly calendar | 0.08 | 0.108 | — | 0.060 | — | 0.026 | 0.191 |
| prompt | Four-release calendar | 0.06 | 0.089 | — | 0.043 | — | 0.012 | 0.177 |

[Full timings, including CPU and bank component](costs.csv) · [Actual work counters](work_counts.csv) · [Standalone replay receipt](standalone_costs.json) · [Offline shift-ranking costs](schedule_costs.csv) · [Source and archive bytes](data_costs.csv)

With delayed feedback, direct took 8.550 µs per issued hour, including 7.962 µs of residual work. The standalone bare bank took 0.639 µs and the global correction including its own bank took 1.729 µs. Those medians come from separately timed, reordered replays.

| Clock | Residual policy | Search openings | Topologies checked | Eligible | Stump fits | Pair fits | Leaf/offset scores | Shadow role-rows | Distinct shadow row scores |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Direct pair | 5 | 351 | 95 | 26 | 73 | 3795 | 23202 | 16975 |
| delayed | Immediate fixed pair | 5 | 1625 | 345 | 0 | 345 | 15180 | 0 | 0 |
| delayed | Immediate fixed stump | 5 | 130 | 130 | 130 | 0 | 2860 | 0 | 0 |
| delayed | Global offset | 5 | 0 | 0 | 0 | 0 | 55 | 14565 | 8371 |
| delayed | Staged tree | 5 | 126 | 118 | 30 | 92 | 4719 | 29130 | 21014 |
| prompt | Direct pair | 6 | 702 | 190 | 52 | 142 | 7414 | 35033 | 23598 |
| prompt | Immediate fixed pair | 6 | 1950 | 414 | 0 | 414 | 18216 | 0 | 0 |
| prompt | Immediate fixed stump | 6 | 156 | 156 | 156 | 0 | 3432 | 0 | 0 |
| prompt | Global offset | 6 | 0 | 0 | 0 | 0 | 66 | 17540 | 10578 |
| prompt | Staged tree | 6 | 156 | 156 | 156 | 0 | 3498 | 35080 | 23340 |

After the forecasts were issued, sorting the delayed direct-pair plans with their original field tie keys took 1.686 µs/hour for the A-busy plan and 2.013 µs/hour for the exclusive plan. These are offline allocation costs. The shared bank's search and reweighting counters appear once per clock in the work export.

[Review evidence, vetoes and subsequent service](MECHANISM.md)

The clean reissue reproduced all 29 deterministic site artifacts byte-for-byte and reconciled retained numeric memory in each standalone benchmark. [Clean reissue receipt](reproduction.json)

[Both sites’ independent clean replay](../reproduction.json)

[Independent numerical and cost checks](../verification.json)

[Original probability ledger](panels.csv.gz) · [Execution receipt](execution_receipt.json) · [Machine-readable results](results.json)

Rebuild from the repository root.

```sh
python3 -B research/growth_coordination_20261120/round_24/evaluation/make_report.py --site fremont
```
