# Fremont Bridge forecast results, 2015–16

**Fresh Fremont field comparison, two-block feedback.** On 4,775 valid withheld readings the guarded tree accumulated 1,542.626 nats and the unguarded tree 1,539.867. **Unguarded minus guarded loss was -2.760 nats**, or -0.000578 per reading. The unguarded rule had lower loss. The 2,574 busy targets contributed -6.981 nats and the 2,201 quiet targets contributed +4.221.

Channel A is `fremont_bridge_sb` and channel B is `fremont_bridge_nb` (City resource `65db-xm6k`). An A target is busy at 25 or more passages at the named bridge counter per hour. City metadata assigns the sidewalk names inconsistently. The loop measures passages without resolving travel direction. B was unavailable to every learner in the scored period. A was withheld on dates selected by a site-specific hash and otherwise released on its clock. The two clocks share the same targets. [Registered scoring rule](../OUTCOMES_PROTOCOL.md) · [Pre-score source census](../source/CENSUS.md)

## How the parent gate compared with fixed alternatives

All gains below are comparator loss minus guarded loss. Positive nats favor the guarded policy. Ranks use full-precision original probabilities and the same valid A readings for every arm within a site and clock.

| Feedback | Policy | Rank | Withheld raw loss | Gain vs guarded¹ | Busy contribution | Quiet contribution | Full audit gain range |
| --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | unguarded | 4 | 1,539.867 | -2.760 | -6.981 | +4.221 | [-2.76, -2.76] |
| delayed | bank | 7 | 1,606.252 | +63.625 | +55.889 | +7.737 | [63.63, 63.63] |
| delayed | root | 2 | 1,495.931 | -46.696 | +98.160 | -144.856 | [-46.70, -46.70] |
| delayed | immediate | 5 | 1,541.002 | -1.625 | +116.901 | -118.526 | [-1.62, -1.62] |
| delayed | base | 1 | 1,473.363 | -69.263 | +69.429 | -138.693 | [-69.26, -69.26] |
| delayed | pooled | 8 | 1,687.139 | +144.513 | +144.463 | +0.050 | [144.51, 144.51] |
| delayed | month | 3 | 1,500.665 | -41.961 | +73.401 | -115.362 | [-41.96, -41.96] |
| delayed | rolling | 9 | 3,420.170 | +1,877.543 | +1,115.894 | +761.649 | [1,877.54, 1,877.54] |
| delayed | guarded | 6 | 1,542.626 | — | — | — | — |
| prompt | unguarded | 3 | 1,377.770 | -3.123 | -7.042 | +3.919 | [-3.12, -3.12] |
| prompt | bank | 1 | 1,372.177 | -8.716 | -120.074 | +111.359 | [-8.72, -8.72] |
| prompt | root | 7 | 1,527.633 | +146.740 | +19.615 | +127.125 | [146.74, 146.74] |
| prompt | immediate | 2 | 1,376.753 | -4.139 | -58.831 | +54.691 | [-4.14, -4.14] |
| prompt | base | 5 | 1,402.835 | +21.942 | -70.109 | +92.050 | [21.94, 21.94] |
| prompt | pooled | 8 | 1,644.122 | +263.229 | +17.287 | +245.942 | [263.23, 263.23] |
| prompt | month | 6 | 1,478.353 | +97.460 | -45.395 | +142.855 | [97.46, 97.46] |
| prompt | rolling | 9 | 3,305.202 | +1,924.309 | +945.009 | +979.300 | [1,924.31, 1,924.31] |
| prompt | guarded | 4 | 1,380.893 | — | — | — | — |

¹ Each gain equals this comparator’s loss minus guarded loss. The full range includes naturally missing A targets on audit dates and fixes the shared A outcome when comparing two forecasts. [All ranks and absolute scores](a_scores.csv) · [All 36 pairwise contrasts, including both classes](a_gains.csv)

**Delayed release.** Lowest measured loss: base. Guarded versus bank gained +63.625 nats; against the refittable root it gained -46.696. On the same withheld targets the guarded/unguarded gain was -2.760 nats; on all valid A readings it was +11.929.

**Prompt release.** Lowest measured loss: bank. Guarded versus bank gained -8.716 nats; against the refittable root it gained +146.740. On the same withheld targets the guarded/unguarded gain was -3.123 nats; on all valid A readings it was -23.857.

## Coverage and timing of gains

| Period | Hours | A valid | B valid | Pairs valid | A recorded zeros | Audit hours | Audit valid | Audit busy | Audit quiet | Delayed gain | Prompt gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Full | 17540 | 17537 | 17537 | 17537 | 860 | 4775 | 4775 | 2574 | 2201 | -2.760 | -3.123 |
| 2015 | 8758 | 8755 | 8755 | 8755 | 430 | 2279 | 2279 | 1208 | 1071 | +0.000 | +1.853 |
| 2016 | 8782 | 8782 | 8782 | 8782 | 430 | 2496 | 2496 | 1366 | 1130 | -2.760 | -4.976 |

A recorded zero is quiet. Missing or invalid counts are unobserved; administrative suppression of a known source value never makes it missing for assessment. [Source reasons and released counts](availability.csv) · [Monthly state frequencies, missingness and budgets](coverage.csv)

**Delayed monthly gains.** 4 positive, 4 negative, 16 tied, 0 unavailable. Positive: 2016-05 (+0.24), 2016-09 (+0.09), 2016-11 (+1.37), 2016-12 (+0.48). Negative: 2016-06 (-1.09), 2016-07 (-2.71), 2016-08 (-0.42), 2016-10 (-0.71). Unavailable: none. [Monthly raw losses and class-resolved comparisons](a_gains.csv)

**Prompt monthly gains.** 6 positive, 8 negative, 10 tied, 0 unavailable. Positive: 2015-10 (+0.27), 2015-11 (+0.59), 2015-12 (+1.52), 2016-05 (+0.05), 2016-09 (+3.37), 2016-10 (+1.05). Negative: 2015-09 (-0.52), 2016-01 (-0.28), 2016-02 (-0.41), 2016-03 (-0.79), 2016-07 (-0.47), 2016-08 (-2.56), 2016-11 (-2.62), 2016-12 (-2.32). Unavailable: none. [Monthly raw losses and class-resolved comparisons](a_gains.csv)

## Calibration on withheld readings

A calibrated forecast of 0.30 should be busy about 30% of the time among comparable issued hours. The signed calibration error is mean forecast minus observed frequency. The Brier score averages squared errors. Expected calibration error (ECE) averages absolute within-bin discrepancies using their observed sample sizes. These descriptive statistics retain dependence among hours and calendar days.

| Clock | Policy | Valid | Busy | Expected busy | Mean p | Observed rate | Signed error | Brier | ECE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | guarded | 4775 | 2574 | 2,706.97 | 0.5669 | 0.5391 | +0.0278 | 0.09780 | 0.03254 |
| delayed | unguarded | 4775 | 2574 | 2,712.88 | 0.5681 | 0.5391 | +0.0291 | 0.09776 | 0.03370 |
| delayed | bank | 4775 | 2574 | 2,656.98 | 0.5564 | 0.5391 | +0.0174 | 0.10163 | 0.03883 |
| delayed | root | 4775 | 2574 | 2,596.94 | 0.5439 | 0.5391 | +0.0048 | 0.09497 | 0.02572 |
| delayed | immediate | 4775 | 2574 | 2,600.46 | 0.5446 | 0.5391 | +0.0055 | 0.09808 | 0.02388 |
| delayed | base | 4775 | 2574 | 2,616.02 | 0.5479 | 0.5391 | +0.0088 | 0.09357 | 0.02049 |
| delayed | pooled | 4775 | 2574 | 2,610.31 | 0.5467 | 0.5391 | +0.0076 | 0.10817 | 0.02607 |
| delayed | month | 4775 | 2574 | 2,622.41 | 0.5492 | 0.5391 | +0.0101 | 0.09498 | 0.02858 |
| delayed | rolling | 4775 | 2574 | 2,576.04 | 0.5395 | 0.5391 | +0.0004 | 0.26120 | 0.09205 |
| prompt | guarded | 4775 | 2574 | 2,542.79 | 0.5325 | 0.5391 | -0.0065 | 0.08824 | 0.01853 |
| prompt | unguarded | 4775 | 2574 | 2,548.30 | 0.5337 | 0.5391 | -0.0054 | 0.08831 | 0.02135 |
| prompt | bank | 4775 | 2574 | 2,638.02 | 0.5525 | 0.5391 | +0.0134 | 0.08899 | 0.02432 |
| prompt | root | 4775 | 2574 | 2,583.43 | 0.5410 | 0.5391 | +0.0020 | 0.10025 | 0.02174 |
| prompt | immediate | 4775 | 2574 | 2,599.05 | 0.5443 | 0.5391 | +0.0052 | 0.08928 | 0.01885 |
| prompt | base | 4775 | 2574 | 2,615.33 | 0.5477 | 0.5391 | +0.0087 | 0.09100 | 0.01445 |
| prompt | pooled | 4775 | 2574 | 2,609.66 | 0.5465 | 0.5391 | +0.0075 | 0.10643 | 0.02492 |
| prompt | month | 4775 | 2574 | 2,621.80 | 0.5491 | 0.5391 | +0.0100 | 0.09429 | 0.02716 |
| prompt | rolling | 4775 | 2574 | 2,583.21 | 0.5410 | 0.5391 | +0.0019 | 0.24944 | 0.03747 |

| Guarded delayed bin | Readings | Busy | Mean p | Observed rate | Signed error | ECE contribution |
| --- | --- | --- | --- | --- | --- | --- |
| [0.0, 0.1) | 1356 | 30 | 0.0157 | 0.0221 | -0.0064 | 0.00182 |
| [0.1, 0.2) | 146 | 5 | 0.1486 | 0.0342 | +0.1144 | 0.00350 |
| [0.2, 0.3) | 134 | 28 | 0.2595 | 0.2090 | +0.0506 | 0.00142 |
| [0.3, 0.4) | 78 | 25 | 0.3401 | 0.3205 | +0.0196 | 0.00032 |
| [0.4, 0.5) | 162 | 76 | 0.4537 | 0.4691 | -0.0154 | 0.00052 |
| [0.5, 0.6) | 170 | 70 | 0.5383 | 0.4118 | +0.1265 | 0.00451 |
| [0.6, 0.7) | 152 | 93 | 0.6537 | 0.6118 | +0.0419 | 0.00133 |
| [0.7, 0.8) | 341 | 234 | 0.7517 | 0.6862 | +0.0654 | 0.00467 |
| [0.8, 0.9) | 675 | 551 | 0.8574 | 0.8163 | +0.0411 | 0.00581 |
| [0.9, 1.0] | 1561 | 1462 | 0.9630 | 0.9366 | +0.0264 | 0.00863 |

The ten probability bands were fixed before acquisition. Empty intervals have zero weight and no empirical rate. [Calibration by clock, policy, month and classifiable sample](calibration.csv) · [All fixed reliability bins](calibration_bins.csv)

## Observation schedules and shared-hour bounds

| Clock | Period | Schedule | Quota | G hits | G valid shifts | U hits | U valid shifts | Same slot | Opposite field on shared hour | Hours unique to each | Observed Δ hits | Full Δ interval |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Full | a | 1746 | 1,691 | 1746 | 1,691 | 1746 | 1746 | 0 | 0 | +0 | [0, 0] |
| delayed | Full | exclusive | 1746 | 214 | 1744 | 218 | 1744 | 1701 | 0 | 45 | -4 | [-4, -4] |
| delayed | 2015 | a | 872 | 842 | 872 | 842 | 872 | 872 | 0 | 0 | +0 | [0, 0] |
| delayed | 2015 | exclusive | 872 | 143 | 870 | 143 | 870 | 872 | 0 | 0 | +0 | [0, 0] |
| delayed | 2016 | a | 874 | 849 | 874 | 849 | 874 | 874 | 0 | 0 | +0 | [0, 0] |
| delayed | 2016 | exclusive | 874 | 71 | 874 | 75 | 874 | 829 | 0 | 45 | -4 | [-4, -4] |
| prompt | Full | a | 1746 | 1,717 | 1746 | 1,717 | 1746 | 1746 | 0 | 0 | +0 | [0, 0] |
| prompt | Full | exclusive | 1746 | 221 | 1746 | 220 | 1746 | 1690 | 0 | 56 | +1 | [1, 1] |
| prompt | 2015 | a | 872 | 860 | 872 | 860 | 872 | 872 | 0 | 0 | +0 | [0, 0] |
| prompt | 2015 | exclusive | 872 | 140 | 872 | 140 | 872 | 867 | 0 | 5 | +0 | [0, 0] |
| prompt | 2016 | a | 874 | 857 | 874 | 857 | 874 | 874 | 0 | 0 | +0 | [0, 0] |
| prompt | 2016 | exclusive | 874 | 81 | 874 | 80 | 874 | 823 | 0 | 51 | +1 | [1, 1] |

The A-only plan ranks the native probability for `fremont_bridge_sb`. The exclusive plan earns a hit only when its chosen field alone was busy. Each monthly plan assigns floor(H/10) distinct hours. Equal choices cancel in every compatible completion. Each policy’s individual hit bounds and both policies’ changes by physical hour and field remain available. These retrospective shifts measure potential observation coverage. The replay did not dispatch observers. [Original assignments](schedule.csv.gz) · [All hourly choices](shift_choices.csv.gz) · [Pairwise matched-shift bounds](shift_gains.csv) · [Field-specific coverage](directional_shift_gains.csv) · [Primary completion witnesses](bounds_witness.csv.gz)

| Clock | Complete pairs | G joint loss | U joint loss | Joint gain | Full joint gain range | All-valid A gain | Full A gain range |
| --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | 17537 | 10,623.78 | 10,635.71 | +11.929 | [11.929, 11.929] | +11.929 | [11.929, 11.929] |
| prompt | 17537 | 10,157.77 | 10,133.91 | -23.857 | [-23.857, -23.857] | -23.857 | [-23.857, -23.857] |

Raw four-state scores use common complete assessments. State-specific paired gains preserve the shared B conditional on A, while different missingness masks can give the two observed subtotals different denominators. [Raw joint scores](joint_scores.csv) · [Pairwise joint scores and bounds](joint_gains.csv)

## Operational and data costs

The listed source-custody files occupy 625,510 bytes, and the listed original forecast, release and audit files occupy 15,273,752 bytes on disk. These retrospective storage scopes are separate from peak deployed model memory. [Data and audit storage by file](data_costs.csv)

Rebuild this site’s tables from the repository root after the original numerical and pricing receipts are present.

```sh
python3 -B research/growth_coordination_20261120/round_23/evaluation/make_report.py --site fremont
```

[Label-free original forecasts](panels.csv.gz) · [Native execution receipt](execution_receipt.json) · [Machine-readable scores](results.json)
