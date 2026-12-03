# Thomas Street Overpass bank corrections, 2024–25

With two-month feedback, the direct-pair correction increased withheld log loss by **45.980 nats** against the global-only correction across **4,125** observations. Global loss was 1,522.210 nats and direct-pair loss was 1,568.190. Global minus direct was -0.011147 nats per reading. Busy readings (1,593) contributed +26.768 nats and quiet readings (2,532) -72.748.

On all valid A readings, including dates released during learning, the gain was -164.263 nats. At the same budget of 1,746 shifts, direct covered 10 fewer A-busy events and covered 18 more exclusive events than global. It had 45.980 nats more withheld loss than the bare bank. [Original shifts](schedule.csv.gz) · [All scored alternatives](direct_comparisons.csv)

This separate transfer comparison reuses published outcomes and baseline forecasts. A is `pedestrian_northbound` and B is `pedestrian_southbound`. Busy A means at least 25 directly recorded pedestrian passages in an intended hour. This site reuses the pinned round-seventeen source edition on a previously studied period. The learners had no scored B readings and received valid A only on the prescribed non-audit dates at first release. [Registered field method](../PROTOCOL.md) · [Registered scoring and schedules](../OUTCOMES_PROTOCOL.md) · [Original census](../../../round_23/evaluation/source/CENSUS.md)

## Direct pair against the alternatives

Direct can challenge a global offset with a crossed pair immediately. Staged must first admit a stump. The two fixed-capacity controls select a new stump or crossed pair at each opening and serve it immediately. Every new residual acts on the same evolving bank. Positive loss gains below favor direct pair.

### Two-month feedback

| Rank | Policy | Raw withheld loss | Gain vs direct | Busy gain | Quiet gain | All-valid A gain | Full audit bounds |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Monthly calendar | 1,390.664 | -177.526 | +99.553 | -277.080 | -704.385 | [-177.53, -177.53] |
| 2 | Direct quarter | 1,410.177 | -158.013 | +135.502 | -293.515 | -612.582 | [-158.01, -158.01] |
| 3 | Prior guarded tree | 1,429.460 | -138.731 | -34.955 | -103.776 | -546.073 | [-138.73, -138.73] |
| 3 | Prior unguarded tree | 1,429.460 | -138.731 | -34.955 | -103.776 | -546.073 | [-138.73, -138.73] |
| 5 | Prior refittable root | 1,429.998 | -138.192 | +21.787 | -159.979 | -547.140 | [-138.19, -138.19] |
| 6 | Global offset | 1,522.210 | -45.980 | +26.768 | -72.748 | -164.263 | [-45.98, -45.98] |
| 6 | Bare stump bank | 1,522.210 | -45.980 | +26.768 | -72.748 | -164.263 | [-45.98, -45.98] |
| 8 | Staged tree | 1,556.971 | -11.220 | +7.498 | -18.717 | -44.926 | [-11.22, -11.22] |
| 9 | Direct pair | 1,568.190 | — | — | — | — | — |
| 10 | Prior immediate tree | 1,598.168 | +29.978 | +36.175 | -6.197 | +120.712 | [29.98, 29.98] |
| 11 | Pooled calendar | 1,641.651 | +73.461 | +186.426 | -112.965 | +312.034 | [73.46, 73.46] |
| 12 | Immediate fixed stump | 1,821.458 | +253.268 | +41.335 | +211.932 | +1,092.248 | [253.27, 253.27] |
| 13 | Immediate fixed pair | 1,829.495 | +261.305 | +40.044 | +221.261 | +1,138.471 | [261.30, 261.30] |
| 14 | Four-release calendar | 2,904.198 | +1,336.007 | +873.918 | +462.090 | +5,888.029 | [1,336.01, 1,336.01] |

The lowest measured loss belonged to Monthly calendar. Direct ranked 9 of 14. The direct gain over staged was -11.220 nats, over the bare bank -45.980, and over an immediately refitted crossed pair +261.305.

### One-month feedback

| Rank | Policy | Raw withheld loss | Gain vs direct | Busy gain | Quiet gain | All-valid A gain | Full audit bounds |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Monthly calendar | 1,385.906 | -80.389 | +148.537 | -228.926 | -315.700 | [-80.39, -80.39] |
| 2 | Direct quarter | 1,398.828 | -67.467 | +175.562 | -243.029 | -257.805 | [-67.47, -67.47] |
| 3 | Prior refittable root | 1,417.909 | -48.386 | +35.439 | -83.825 | -217.483 | [-48.39, -48.39] |
| 4 | Bare stump bank | 1,441.500 | -24.794 | +82.347 | -107.141 | -95.082 | [-24.79, -24.79] |
| 5 | Direct pair | 1,466.295 | — | — | — | — | — |
| 5 | Global offset | 1,466.295 | +0.000 | +0.000 | +0.000 | +0.000 | [0.00, 0.00] |
| 7 | Prior immediate tree | 1,469.749 | +3.454 | +62.820 | -59.366 | +36.057 | [3.45, 3.45] |
| 8 | Staged tree | 1,515.117 | +48.822 | -28.734 | +77.556 | +169.942 | [48.82, 48.82] |
| 9 | Prior guarded tree | 1,517.966 | +51.672 | +49.742 | +1.929 | +154.022 | [51.67, 51.67] |
| 10 | Prior unguarded tree | 1,533.763 | +67.468 | +53.241 | +14.227 | +246.162 | [67.47, 67.47] |
| 11 | Immediate fixed pair | 1,541.860 | +75.566 | +49.053 | +26.513 | +331.048 | [75.57, 75.57] |
| 12 | Immediate fixed stump | 1,555.352 | +89.057 | +65.624 | +23.433 | +372.689 | [89.06, 89.06] |
| 13 | Pooled calendar | 1,626.000 | +159.705 | +228.895 | -69.189 | +651.100 | [159.71, 159.71] |
| 14 | Four-release calendar | 2,782.195 | +1,315.900 | +878.488 | +437.412 | +5,793.087 | [1,315.90, 1,315.90] |

The lowest measured loss belonged to Monthly calendar. Direct ranked 5 of 14. The direct gain over staged was +48.822 nats, over the bare bank -24.794, and over an immediately refitted crossed pair +75.566.

The assignments, scores and reliability summaries of all nine historical policies were checked against their original site results. [Direct against all 13 alternatives](direct_comparisons.csv) · [All 91 paired A scores](a_gains.csv) · [Absolute loss, ranks and classes](a_scores.csv) · [Bounds on each class contribution](class_gain_bounds.csv)

As a descriptive extension, the class-bound table allows each missing A outcome either to contribute its own class-specific gain or to contribute zero by falling in the other class. The busy and quiet extrema are individually attainable and can require different completions. All withheld class contributions at this site are fully measured.

## When the gains occurred

| Clock | Period | Hours | Valid pairs | Audit hours | Audit valid | Busy | Quiet | Busy gain | Quiet gain | Audit gain | Joint gain | Full joint bounds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Full | 17540 | 17540 | 4125 | 4125 | 1593 | 2532 | +26.768 | -72.748 | -45.980 | -164.263 | [-164.26, -164.26] |
| delayed | 2024 | 8782 | 8782 | 2062 | 2062 | 798 | 1264 | +4.289 | -18.313 | -14.024 | -67.734 | [-67.73, -67.73] |
| delayed | 2025 | 8758 | 8758 | 2063 | 2063 | 795 | 1268 | +22.479 | -54.435 | -31.956 | -96.528 | [-96.53, -96.53] |
| prompt | Full | 17540 | 17540 | 4125 | 4125 | 1593 | 2532 | +0.000 | +0.000 | +0.000 | +0.000 | [0.00, 0.00] |
| prompt | 2024 | 8782 | 8782 | 2062 | 2062 | 798 | 1264 | +0.000 | +0.000 | +0.000 | +0.000 | [0.00, 0.00] |
| prompt | 2025 | 8758 | 8758 | 2063 | 2063 | 795 | 1268 | +0.000 | +0.000 | +0.000 | +0.000 | [0.00, 0.00] |

**Delayed feedback.** Direct had lower loss in 4 months, higher loss in 10, and equal measured loss in 10. 0 had no valid audit targets. Months with higher direct loss were 2024-11 (-6.08), 2024-12 (-7.94), 2025-01 (-5.40), 2025-02 (-10.69), 2025-07 (-0.57), 2025-08 (-5.03), 2025-09 (-0.78), 2025-10 (-6.88), 2025-11 (-4.42), 2025-12 (-10.95).

**Prompt feedback.** Direct had lower loss in 0 months, higher loss in 0, and equal measured loss in 24. 0 had no valid audit targets. 

[All 24 monthly class contributions](direct_comparisons.csv) · [Source coverage and state frequencies](coverage.csv) · [Reasons by field](availability.csv) · [Four-state bounds](joint_gains.csv)

## Calibration on withheld readings

The delayed direct-pair forecast expected 1,720.1 busy hours against 1,593 measured. Its mean probability differed from the measured frequency by +3.08 percentage points. Its Brier score was 0.12884, compared with 0.12450 for the global correction.

| Clock | Policy | Mean probability | Busy fraction | Mean minus fraction | Expected busy | Observed busy | Brier | ECE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Direct pair | 0.4170 | 0.3862 | +0.0308 | 1,720.1 | 1593 | 0.12884 | 0.04566 |
| delayed | Global offset | 0.4076 | 0.3862 | +0.0214 | 1,681.3 | 1593 | 0.12450 | 0.03585 |
| delayed | Staged tree | 0.4143 | 0.3862 | +0.0281 | 1,708.8 | 1593 | 0.12783 | 0.04167 |
| delayed | Immediate fixed stump | 0.4373 | 0.3862 | +0.0511 | 1,803.9 | 1593 | 0.14842 | 0.07837 |
| delayed | Immediate fixed pair | 0.4378 | 0.3862 | +0.0516 | 1,805.9 | 1593 | 0.14896 | 0.07797 |
| delayed | Bare stump bank | 0.4076 | 0.3862 | +0.0214 | 1,681.3 | 1593 | 0.12450 | 0.03585 |
| delayed | Prior guarded tree | 0.4115 | 0.3862 | +0.0253 | 1,697.5 | 1593 | 0.11561 | 0.03346 |
| delayed | Prior unguarded tree | 0.4115 | 0.3862 | +0.0253 | 1,697.5 | 1593 | 0.11561 | 0.03346 |
| delayed | Prior refittable root | 0.3969 | 0.3862 | +0.0107 | 1,637.0 | 1593 | 0.11538 | 0.02713 |
| delayed | Prior immediate tree | 0.4122 | 0.3862 | +0.0260 | 1,700.2 | 1593 | 0.13202 | 0.05059 |
| delayed | Direct quarter | 0.3659 | 0.3862 | -0.0202 | 1,509.5 | 1593 | 0.11286 | 0.02986 |
| delayed | Pooled calendar | 0.3791 | 0.3862 | -0.0071 | 1,563.8 | 1593 | 0.13546 | 0.02240 |
| delayed | Monthly calendar | 0.3707 | 0.3862 | -0.0155 | 1,529.0 | 1593 | 0.10963 | 0.04112 |
| delayed | Four-release calendar | 0.4172 | 0.3862 | +0.0310 | 1,720.8 | 1593 | 0.25456 | 0.11786 |
| prompt | Direct pair | 0.4196 | 0.3862 | +0.0334 | 1,731.0 | 1593 | 0.11876 | 0.03901 |
| prompt | Global offset | 0.4196 | 0.3862 | +0.0334 | 1,731.0 | 1593 | 0.11876 | 0.03901 |
| prompt | Staged tree | 0.4292 | 0.3862 | +0.0430 | 1,770.4 | 1593 | 0.12275 | 0.04440 |
| prompt | Immediate fixed stump | 0.4133 | 0.3862 | +0.0272 | 1,705.0 | 1593 | 0.12612 | 0.04781 |
| prompt | Immediate fixed pair | 0.4151 | 0.3862 | +0.0289 | 1,712.3 | 1593 | 0.12447 | 0.04186 |
| prompt | Bare stump bank | 0.3975 | 0.3862 | +0.0113 | 1,639.7 | 1593 | 0.11625 | 0.02004 |
| prompt | Prior guarded tree | 0.4123 | 0.3862 | +0.0261 | 1,700.6 | 1593 | 0.12379 | 0.03072 |
| prompt | Prior unguarded tree | 0.4139 | 0.3862 | +0.0277 | 1,707.2 | 1593 | 0.12562 | 0.03640 |
| prompt | Prior refittable root | 0.4051 | 0.3862 | +0.0189 | 1,671.0 | 1593 | 0.11421 | 0.02336 |
| prompt | Prior immediate tree | 0.4041 | 0.3862 | +0.0179 | 1,666.8 | 1593 | 0.12013 | 0.03206 |
| prompt | Direct quarter | 0.3678 | 0.3862 | -0.0184 | 1,517.1 | 1593 | 0.11170 | 0.03145 |
| prompt | Pooled calendar | 0.3796 | 0.3862 | -0.0066 | 1,565.7 | 1593 | 0.13377 | 0.02181 |
| prompt | Monthly calendar | 0.3708 | 0.3862 | -0.0154 | 1,529.4 | 1593 | 0.10917 | 0.04034 |
| prompt | Four-release calendar | 0.4113 | 0.3862 | +0.0251 | 1,696.5 | 1593 | 0.24049 | 0.05839 |

Calibration uses ten fixed bins and counts every valid withheld hour once. ECE weights each bin’s absolute error by its observed size. [Window, yearly and monthly calibration](calibration.csv) · [All decile counts](calibration_bins.csv)

## Which shifts the forecasts selected

| Clock | Policy | Plan | Planned | Valid | Hits | Hit rate | Direct minus these hits | Full gain range |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Direct pair | a | 1746 | 1746 | 1,438 | 0.824 | — | — |
| delayed | Direct pair | exclusive | 1746 | 1746 | 519 | 0.297 | — | — |
| delayed | Global offset | a | 1746 | 1746 | 1,448 | 0.829 | -10 | [-10, -10] |
| delayed | Global offset | exclusive | 1746 | 1746 | 501 | 0.287 | +18 | [18, 18] |
| delayed | Staged tree | a | 1746 | 1746 | 1,457 | 0.834 | -19 | [-19, -19] |
| delayed | Staged tree | exclusive | 1746 | 1746 | 526 | 0.301 | -7 | [-7, -7] |
| delayed | Immediate fixed stump | a | 1746 | 1746 | 1,331 | 0.762 | +107 | [107, 107] |
| delayed | Immediate fixed stump | exclusive | 1746 | 1746 | 448 | 0.257 | +71 | [71, 71] |
| delayed | Immediate fixed pair | a | 1746 | 1746 | 1,380 | 0.790 | +58 | [58, 58] |
| delayed | Immediate fixed pair | exclusive | 1746 | 1746 | 462 | 0.265 | +57 | [57, 57] |
| delayed | Bare stump bank | a | 1746 | 1746 | 1,448 | 0.829 | -10 | [-10, -10] |
| delayed | Bare stump bank | exclusive | 1746 | 1746 | 501 | 0.287 | +18 | [18, 18] |
| delayed | Prior guarded tree | a | 1746 | 1746 | 1,466 | 0.840 | -28 | [-28, -28] |
| delayed | Prior guarded tree | exclusive | 1746 | 1746 | 499 | 0.286 | +20 | [20, 20] |
| delayed | Prior unguarded tree | a | 1746 | 1746 | 1,466 | 0.840 | -28 | [-28, -28] |
| delayed | Prior unguarded tree | exclusive | 1746 | 1746 | 499 | 0.286 | +20 | [20, 20] |
| delayed | Prior refittable root | a | 1746 | 1746 | 1,466 | 0.840 | -28 | [-28, -28] |
| delayed | Prior refittable root | exclusive | 1746 | 1746 | 522 | 0.299 | -3 | [-3, -3] |
| delayed | Prior immediate tree | a | 1746 | 1746 | 1,371 | 0.785 | +67 | [67, 67] |
| delayed | Prior immediate tree | exclusive | 1746 | 1746 | 508 | 0.291 | +11 | [11, 11] |
| delayed | Direct quarter | a | 1746 | 1746 | 1,466 | 0.840 | -28 | [-28, -28] |
| delayed | Direct quarter | exclusive | 1746 | 1746 | 534 | 0.306 | -15 | [-15, -15] |
| delayed | Pooled calendar | a | 1746 | 1746 | 1,451 | 0.831 | -13 | [-13, -13] |
| delayed | Pooled calendar | exclusive | 1746 | 1746 | 455 | 0.261 | +64 | [64, 64] |
| delayed | Monthly calendar | a | 1746 | 1746 | 1,479 | 0.847 | -41 | [-41, -41] |
| delayed | Monthly calendar | exclusive | 1746 | 1746 | 566 | 0.324 | -47 | [-47, -47] |
| delayed | Four-release calendar | a | 1746 | 1746 | 690 | 0.395 | +748 | [748, 748] |
| delayed | Four-release calendar | exclusive | 1746 | 1746 | 281 | 0.161 | +238 | [238, 238] |
| prompt | Direct pair | a | 1746 | 1746 | 1,471 | 0.842 | — | — |
| prompt | Direct pair | exclusive | 1746 | 1746 | 508 | 0.291 | — | — |
| prompt | Global offset | a | 1746 | 1746 | 1,471 | 0.842 | +0 | [0, 0] |
| prompt | Global offset | exclusive | 1746 | 1746 | 508 | 0.291 | +0 | [0, 0] |
| prompt | Staged tree | a | 1746 | 1746 | 1,453 | 0.832 | +18 | [18, 18] |
| prompt | Staged tree | exclusive | 1746 | 1746 | 501 | 0.287 | +7 | [7, 7] |
| prompt | Immediate fixed stump | a | 1746 | 1746 | 1,419 | 0.813 | +52 | [52, 52] |
| prompt | Immediate fixed stump | exclusive | 1746 | 1746 | 523 | 0.300 | -15 | [-15, -15] |
| prompt | Immediate fixed pair | a | 1746 | 1746 | 1,431 | 0.820 | +40 | [40, 40] |
| prompt | Immediate fixed pair | exclusive | 1746 | 1746 | 526 | 0.301 | -18 | [-18, -18] |
| prompt | Bare stump bank | a | 1746 | 1746 | 1,471 | 0.842 | +0 | [0, 0] |
| prompt | Bare stump bank | exclusive | 1746 | 1746 | 524 | 0.300 | -16 | [-16, -16] |
| prompt | Prior guarded tree | a | 1746 | 1746 | 1,382 | 0.792 | +89 | [89, 89] |
| prompt | Prior guarded tree | exclusive | 1746 | 1746 | 487 | 0.279 | +21 | [21, 21] |
| prompt | Prior unguarded tree | a | 1746 | 1746 | 1,321 | 0.757 | +150 | [150, 150] |
| prompt | Prior unguarded tree | exclusive | 1746 | 1746 | 443 | 0.254 | +65 | [65, 65] |
| prompt | Prior refittable root | a | 1746 | 1746 | 1,473 | 0.844 | -2 | [-2, -2] |
| prompt | Prior refittable root | exclusive | 1746 | 1746 | 507 | 0.290 | +1 | [1, 1] |
| prompt | Prior immediate tree | a | 1746 | 1746 | 1,429 | 0.818 | +42 | [42, 42] |
| prompt | Prior immediate tree | exclusive | 1746 | 1746 | 469 | 0.269 | +39 | [39, 39] |
| prompt | Direct quarter | a | 1746 | 1746 | 1,473 | 0.844 | -2 | [-2, -2] |
| prompt | Direct quarter | exclusive | 1746 | 1746 | 541 | 0.310 | -33 | [-33, -33] |
| prompt | Pooled calendar | a | 1746 | 1746 | 1,456 | 0.834 | +15 | [15, 15] |
| prompt | Pooled calendar | exclusive | 1746 | 1746 | 455 | 0.261 | +53 | [53, 53] |
| prompt | Monthly calendar | a | 1746 | 1746 | 1,483 | 0.849 | -12 | [-12, -12] |
| prompt | Monthly calendar | exclusive | 1746 | 1746 | 572 | 0.328 | -64 | [-64, -64] |
| prompt | Four-release calendar | a | 1746 | 1746 | 690 | 0.395 | +781 | [781, 781] |
| prompt | Four-release calendar | exclusive | 1746 | 1746 | 364 | 0.208 | +144 | [144, 144] |

The A-only shift covers any busy A hour. An exclusive shift covers an hour when its selected field alone was busy. Monthly assignments use floor(intended hours / 10). The sharp intervals evaluate both assignments on the same compatible physical state, including any shared or opposite-field selection. Counter events measure potential observation coverage. Staffing effects and historical first-publication times are unavailable. [All original selected hours](schedule.csv.gz) · [All monthly plans and field-specific contrasts](shift_gains.csv) · [All assigned and unassigned hours](shift_choices.csv.gz) · [Missing outcome witnesses](bounds_witness.csv.gz)

## Served corrections and gate decisions

A crossed pair has four learned offsets. The numbers below count issues by their actual served topology. An accepted decision after the last usable issue has zero service.

| Clock | Policy | Global issues | Stump issues | Crossed issues | First crossed issue (feature IDs) | Gate reviews | Installs | Terminal reviews | Failed hurdles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Direct pair | 10 | 0 | 14 | 2024-11 (11,25) | 5 | 1 | 1 | ti=1, tr=1 |
| delayed | Global offset | 24 | 0 | 0 | — | 5 | 0 | 1 | — |
| delayed | Staged tree | 10 | 14 | 0 | — | 5 | 1 | 1 | ti=4, tr=4 |
| delayed | Immediate fixed stump | 0 | 24 | 0 | — | 0 | 0 | 0 | — |
| delayed | Immediate fixed pair | 0 | 0 | 24 | 2024-01 (17,24) | 0 | 0 | 0 | — |
| prompt | Direct pair | 24 | 0 | 0 | — | 6 | 1 | 1 | ti=5, tr=4, ts0=3, ts1=4 |
| prompt | Global offset | 24 | 0 | 0 | — | 6 | 1 | 1 | — |
| prompt | Staged tree | 8 | 16 | 0 | — | 6 | 3 | 1 | ti=4, tr=4 |
| prompt | Immediate fixed stump | 0 | 24 | 0 | — | 0 | 0 | 0 | — |
| prompt | Immediate fixed pair | 0 | 0 | 24 | 2024-01 (16,23) | 0 | 0 | 0 | — |

The hurdle names in the table correspond to gains against the incumbent (ti), the refit (tr), and each component stump (ts0 and ts1). [Original issues and releases](issues.jsonl.gz) · [Prospective confirmation probabilities](confirmations.csv.gz)

## What the forecasts cost

New standalone prices time one evolving bank, its calendars and one correction on the same replay. Incremental time prices just the selected correction. The eight inherited policies retain their original measured standalone prices. Time excludes tape loading and commitment checks. Memory is reported as the summed upper bound of individual numeric peaks and as a separate Python-visible allocation trace.

| Clock | Policy | First scored panel ms | Issue µs/hour | Residual issue µs/hour | Release µs/hour | Residual release µs/hour | Numeric peak upper MiB | Traced peak MiB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Direct pair | 95.26 | 13.832 | 11.720 | 0.712 | 0.104 | 0.503 | 3.130 |
| delayed | Global offset | 1.90 | 1.135 | 0.516 | 0.710 | 0.092 | 0.481 | 3.130 |
| delayed | Staged tree | 13.99 | 2.998 | 2.374 | 0.691 | 0.099 | 0.503 | 3.130 |
| delayed | Immediate fixed stump | 13.74 | 3.967 | 3.356 | 0.603 | 0.065 | 0.481 | 3.131 |
| delayed | Immediate fixed pair | 53.75 | 13.561 | 12.894 | 0.636 | 0.067 | 0.481 | 3.130 |
| delayed | Bare stump bank | 0.43 | 0.583 | 0.000 | 0.500 | 0.000 | 0.278 | 2.559 |
| delayed | Prior guarded tree | 6.51 | 1.656 | — | 0.236 | — | 1.207 | 11.014 |
| delayed | Prior unguarded tree | 7.05 | 1.632 | — | 0.220 | — | 1.207 | 11.011 |
| delayed | Prior refittable root | 6.26 | 1.262 | — | 0.183 | — | 1.207 | 11.015 |
| delayed | Prior immediate tree | 6.47 | 2.181 | — | 0.214 | — | 1.207 | 11.012 |
| delayed | Direct quarter | 0.06 | 0.111 | — | 0.061 | — | 0.018 | 0.184 |
| delayed | Pooled calendar | 0.07 | 0.101 | — | 0.058 | — | 0.014 | 0.179 |
| delayed | Monthly calendar | 0.08 | 0.102 | — | 0.061 | — | 0.027 | 0.193 |
| delayed | Four-release calendar | 0.07 | 0.095 | — | 0.043 | — | 0.012 | 0.178 |
| prompt | Direct pair | 63.93 | 18.908 | 18.275 | 0.695 | 0.136 | 0.375 | 3.055 |
| prompt | Global offset | 2.05 | 1.358 | 0.582 | 0.709 | 0.089 | 0.358 | 3.055 |
| prompt | Staged tree | 16.51 | 3.152 | 2.580 | 0.627 | 0.103 | 0.364 | 3.056 |
| prompt | Immediate fixed stump | 13.67 | 4.855 | 4.121 | 0.722 | 0.071 | 0.352 | 3.056 |
| prompt | Immediate fixed pair | 49.98 | 15.074 | 14.407 | 0.598 | 0.068 | 0.352 | 3.056 |
| prompt | Bare stump bank | 0.44 | 0.668 | 0.000 | 0.621 | 0.000 | 0.202 | 2.510 |
| prompt | Prior guarded tree | 6.69 | 2.096 | — | 0.294 | — | 1.180 | 11.493 |
| prompt | Prior unguarded tree | 6.63 | 1.966 | — | 0.246 | — | 1.180 | 11.493 |
| prompt | Prior refittable root | 6.15 | 1.613 | — | 0.241 | — | 1.180 | 11.499 |
| prompt | Prior immediate tree | 6.89 | 1.955 | — | 0.195 | — | 1.180 | 11.493 |
| prompt | Direct quarter | 0.07 | 0.110 | — | 0.066 | — | 0.017 | 0.183 |
| prompt | Pooled calendar | 0.07 | 0.102 | — | 0.061 | — | 0.013 | 0.178 |
| prompt | Monthly calendar | 0.07 | 0.109 | — | 0.072 | — | 0.026 | 0.192 |
| prompt | Four-release calendar | 0.07 | 0.096 | — | 0.051 | — | 0.012 | 0.177 |

[Full timings, including CPU and bank component](costs.csv) · [Actual work counters](work_counts.csv) · [Standalone replay receipt](standalone_costs.json) · [Offline shift-ranking costs](schedule_costs.csv) · [Source and archive bytes](data_costs.csv)

With delayed feedback, direct took 13.832 µs per issued hour, including 11.720 µs of residual work. The standalone bare bank took 0.583 µs and the global correction including its own bank took 1.135 µs. Those medians come from separately timed, reordered replays.

| Clock | Residual policy | Search openings | Topologies checked | Eligible | Stump fits | Pair fits | Leaf/offset scores | Shadow role-rows | Distinct shadow row scores |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Direct pair | 5 | 702 | 190 | 52 | 141 | 7370 | 26252 | 17952 |
| delayed | Immediate fixed pair | 5 | 1625 | 345 | 0 | 345 | 15180 | 0 | 0 |
| delayed | Immediate fixed stump | 5 | 130 | 130 | 130 | 0 | 2860 | 0 | 0 |
| delayed | Global offset | 5 | 0 | 0 | 0 | 0 | 55 | 14565 | 8880 |
| delayed | Staged tree | 5 | 127 | 61 | 55 | 9 | 1628 | 29130 | 20040 |
| prompt | Direct pair | 6 | 2106 | 570 | 156 | 414 | 21714 | 70160 | 44684 |
| prompt | Immediate fixed pair | 6 | 1950 | 414 | 0 | 414 | 18216 | 0 | 0 |
| prompt | Immediate fixed stump | 6 | 156 | 156 | 156 | 0 | 3432 | 0 | 0 |
| prompt | Global offset | 6 | 0 | 0 | 0 | 0 | 66 | 17540 | 4439 |
| prompt | Staged tree | 6 | 152 | 64 | 56 | 12 | 1782 | 35080 | 24526 |

After the forecasts were issued, sorting the delayed direct-pair plans with their original field tie keys took 1.651 µs/hour for the A-busy plan and 1.995 µs/hour for the exclusive plan. These are offline allocation costs. The shared bank's search and reweighting counters appear once per clock in the work export.

[Review evidence, vetoes and subsequent service](MECHANISM.md)

The clean reissue reproduced all 29 deterministic site artifacts byte-for-byte and reconciled retained numeric memory in each standalone benchmark. [Clean reissue receipt](reproduction.json)

[Both sites’ independent clean replay](../reproduction.json)

[Independent numerical and cost checks](../verification.json)

[Original probability ledger](panels.csv.gz) · [Execution receipt](execution_receipt.json) · [Machine-readable results](results.json)

Rebuild from the repository root.

```sh
python3 -B research/growth_coordination_20261120/round_24/evaluation/make_report.py --site thomas
```
