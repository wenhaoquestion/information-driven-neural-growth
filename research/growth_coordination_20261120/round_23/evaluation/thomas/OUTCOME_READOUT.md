# Thomas Street Overpass forecast results, 2024–25

**Prespecified Thomas transfer, two-block feedback.** On 4,125 valid withheld readings the guarded tree accumulated 1,429.460 nats and the unguarded tree 1,429.460. **Unguarded minus guarded loss was +0.000 nats**, or +0.000000 per reading. The two rules had equal measured loss. The 1,593 busy targets contributed +0.000 nats and the 2,532 quiet targets contributed +0.000.

Channel A is `pedestrian_northbound` and channel B is `pedestrian_southbound` (City resource `t8i6-tipf`). An A target is busy at 25 or more directly recorded pedestrian passages per hour. This site reuses the pinned round-seventeen source edition on a previously studied period. B was unavailable to every learner in the scored period. A was withheld on dates selected by a site-specific hash and otherwise released on its clock. The two clocks share the same targets. [Registered scoring rule](../OUTCOMES_PROTOCOL.md) · [Pre-score source census](../source/CENSUS.md)

## How the parent gate compared with fixed alternatives

All gains below are comparator loss minus guarded loss. Positive nats favor the guarded policy. Ranks use full-precision original probabilities and the same valid A readings for every arm within a site and clock.

| Feedback | Policy | Rank | Withheld raw loss | Gain vs guarded¹ | Busy contribution | Quiet contribution | Full audit gain range |
| --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | unguarded | 3 | 1,429.460 | +0.000 | +0.000 | +0.000 | [0.00, 0.00] |
| delayed | bank | 6 | 1,522.210 | +92.750 | +61.723 | +31.028 | [92.75, 92.75] |
| delayed | root | 5 | 1,429.998 | +0.539 | +56.742 | -56.203 | [0.54, 0.54] |
| delayed | immediate | 7 | 1,598.168 | +168.709 | +71.131 | +97.578 | [168.71, 168.71] |
| delayed | base | 2 | 1,410.177 | -19.283 | +170.457 | -189.740 | [-19.28, -19.28] |
| delayed | pooled | 8 | 1,641.651 | +212.192 | +221.381 | -9.189 | [212.19, 212.19] |
| delayed | month | 1 | 1,390.664 | -38.796 | +134.509 | -173.304 | [-38.80, -38.80] |
| delayed | rolling | 9 | 2,904.198 | +1,474.738 | +908.873 | +565.865 | [1,474.74, 1,474.74] |
| delayed | guarded | 3 | 1,429.460 | — | — | — | — |
| prompt | unguarded | 7 | 1,533.763 | +15.797 | +3.499 | +12.298 | [15.80, 15.80] |
| prompt | bank | 4 | 1,441.500 | -76.466 | +32.604 | -109.070 | [-76.47, -76.47] |
| prompt | root | 3 | 1,417.909 | -100.058 | -14.304 | -85.754 | [-100.06, -100.06] |
| prompt | immediate | 5 | 1,469.749 | -48.217 | +13.078 | -61.295 | [-48.22, -48.22] |
| prompt | base | 2 | 1,398.828 | -119.139 | +125.819 | -244.958 | [-119.14, -119.14] |
| prompt | pooled | 8 | 1,626.000 | +108.034 | +179.152 | -71.119 | [108.03, 108.03] |
| prompt | month | 1 | 1,385.906 | -132.060 | +98.795 | -230.855 | [-132.06, -132.06] |
| prompt | rolling | 9 | 2,782.195 | +1,264.228 | +828.746 | +435.483 | [1,264.23, 1,264.23] |
| prompt | guarded | 6 | 1,517.966 | — | — | — | — |

¹ Each gain equals this comparator’s loss minus guarded loss. The full range includes naturally missing A targets on audit dates and fixes the shared A outcome when comparing two forecasts. [All ranks and absolute scores](a_scores.csv) · [All 36 pairwise contrasts, including both classes](a_gains.csv)

**Delayed release.** Lowest measured loss: month. Guarded versus bank gained +92.750 nats; against the refittable root it gained +0.539. On the same withheld targets the guarded/unguarded gain was +0.000 nats; on all valid A readings it was +0.000.

**Prompt release.** Lowest measured loss: month. Guarded versus bank gained -76.466 nats; against the refittable root it gained -100.058. On the same withheld targets the guarded/unguarded gain was +15.797 nats; on all valid A readings it was +92.141.

## Coverage and timing of gains

| Period | Hours | A valid | B valid | Pairs valid | A recorded zeros | Audit hours | Audit valid | Audit busy | Audit quiet | Delayed gain | Prompt gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Full | 17540 | 17540 | 17540 | 17540 | 2551 | 4125 | 4125 | 1593 | 2532 | +0.000 | +15.797 |
| 2024 | 8782 | 8782 | 8782 | 8782 | 1354 | 2062 | 2062 | 798 | 1264 | +0.000 | +7.067 |
| 2025 | 8758 | 8758 | 8758 | 8758 | 1197 | 2063 | 2063 | 795 | 1268 | +0.000 | +8.730 |

A recorded zero is quiet. Missing or invalid counts are unobserved; administrative suppression of a known source value never makes it missing for assessment. [Source reasons and released counts](availability.csv) · [Monthly state frequencies, missingness and budgets](coverage.csv)

**Delayed monthly gains.** 0 positive, 0 negative, 24 tied, 0 unavailable. Positive: none. Negative: none. Unavailable: none. [Monthly raw losses and class-resolved comparisons](a_gains.csv)

**Prompt monthly gains.** 3 positive, 3 negative, 18 tied, 0 unavailable. Positive: 2024-06 (+7.07), 2025-11 (+8.91), 2025-12 (+11.19). Negative: 2025-08 (-7.46), 2025-09 (-3.10), 2025-10 (-0.82). Unavailable: none. [Monthly raw losses and class-resolved comparisons](a_gains.csv)

## Calibration on withheld readings

A calibrated forecast of 0.30 should be busy about 30% of the time among comparable issued hours. The signed calibration error is mean forecast minus observed frequency. The Brier score averages squared errors. Expected calibration error (ECE) averages absolute within-bin discrepancies using their observed sample sizes. These descriptive statistics retain dependence among hours and calendar days.

| Clock | Policy | Valid | Busy | Expected busy | Mean p | Observed rate | Signed error | Brier | ECE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | guarded | 4125 | 1593 | 1,697.52 | 0.4115 | 0.3862 | +0.0253 | 0.11561 | 0.03346 |
| delayed | unguarded | 4125 | 1593 | 1,697.52 | 0.4115 | 0.3862 | +0.0253 | 0.11561 | 0.03346 |
| delayed | bank | 4125 | 1593 | 1,681.25 | 0.4076 | 0.3862 | +0.0214 | 0.12450 | 0.03585 |
| delayed | root | 4125 | 1593 | 1,637.02 | 0.3969 | 0.3862 | +0.0107 | 0.11538 | 0.02713 |
| delayed | immediate | 4125 | 1593 | 1,700.23 | 0.4122 | 0.3862 | +0.0260 | 0.13202 | 0.05059 |
| delayed | base | 4125 | 1593 | 1,509.51 | 0.3659 | 0.3862 | -0.0202 | 0.11286 | 0.02986 |
| delayed | pooled | 4125 | 1593 | 1,563.77 | 0.3791 | 0.3862 | -0.0071 | 0.13546 | 0.02240 |
| delayed | month | 4125 | 1593 | 1,529.00 | 0.3707 | 0.3862 | -0.0155 | 0.10963 | 0.04112 |
| delayed | rolling | 4125 | 1593 | 1,720.78 | 0.4172 | 0.3862 | +0.0310 | 0.25456 | 0.11786 |
| prompt | guarded | 4125 | 1593 | 1,700.65 | 0.4123 | 0.3862 | +0.0261 | 0.12379 | 0.03072 |
| prompt | unguarded | 4125 | 1593 | 1,707.21 | 0.4139 | 0.3862 | +0.0277 | 0.12562 | 0.03640 |
| prompt | bank | 4125 | 1593 | 1,639.73 | 0.3975 | 0.3862 | +0.0113 | 0.11625 | 0.02004 |
| prompt | root | 4125 | 1593 | 1,670.96 | 0.4051 | 0.3862 | +0.0189 | 0.11421 | 0.02336 |
| prompt | immediate | 4125 | 1593 | 1,666.82 | 0.4041 | 0.3862 | +0.0179 | 0.12013 | 0.03206 |
| prompt | base | 4125 | 1593 | 1,517.14 | 0.3678 | 0.3862 | -0.0184 | 0.11170 | 0.03145 |
| prompt | pooled | 4125 | 1593 | 1,565.69 | 0.3796 | 0.3862 | -0.0066 | 0.13377 | 0.02181 |
| prompt | month | 4125 | 1593 | 1,529.41 | 0.3708 | 0.3862 | -0.0154 | 0.10917 | 0.04034 |
| prompt | rolling | 4125 | 1593 | 1,696.47 | 0.4113 | 0.3862 | +0.0251 | 0.24049 | 0.05839 |

| Guarded delayed bin | Readings | Busy | Mean p | Observed rate | Signed error | ECE contribution |
| --- | --- | --- | --- | --- | --- | --- |
| [0.0, 0.1) | 1523 | 4 | 0.0082 | 0.0026 | +0.0056 | 0.00206 |
| [0.1, 0.2) | 123 | 13 | 0.1432 | 0.1057 | +0.0375 | 0.00112 |
| [0.2, 0.3) | 108 | 21 | 0.2536 | 0.1944 | +0.0591 | 0.00155 |
| [0.3, 0.4) | 130 | 33 | 0.3561 | 0.2538 | +0.1022 | 0.00322 |
| [0.4, 0.5) | 222 | 96 | 0.4552 | 0.4324 | +0.0228 | 0.00122 |
| [0.5, 0.6) | 367 | 165 | 0.5452 | 0.4496 | +0.0956 | 0.00850 |
| [0.6, 0.7) | 420 | 250 | 0.6602 | 0.5952 | +0.0649 | 0.00661 |
| [0.7, 0.8) | 529 | 375 | 0.7487 | 0.7089 | +0.0399 | 0.00511 |
| [0.8, 0.9) | 422 | 366 | 0.8514 | 0.8673 | -0.0159 | 0.00162 |
| [0.9, 1.0] | 281 | 270 | 0.9251 | 0.9609 | -0.0358 | 0.00244 |

The ten probability bands were fixed before acquisition. Empty intervals have zero weight and no empirical rate. [Calibration by clock, policy, month and classifiable sample](calibration.csv) · [All fixed reliability bins](calibration_bins.csv)

## Observation schedules and shared-hour bounds

| Clock | Period | Schedule | Quota | G hits | G valid shifts | U hits | U valid shifts | Same slot | Opposite field on shared hour | Hours unique to each | Observed Δ hits | Full Δ interval |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Full | a | 1746 | 1,466 | 1746 | 1,466 | 1746 | 1746 | 0 | 0 | +0 | [0, 0] |
| delayed | Full | exclusive | 1746 | 499 | 1746 | 499 | 1746 | 1746 | 0 | 0 | +0 | [0, 0] |
| delayed | 2024 | a | 874 | 717 | 874 | 717 | 874 | 874 | 0 | 0 | +0 | [0, 0] |
| delayed | 2024 | exclusive | 874 | 282 | 874 | 282 | 874 | 874 | 0 | 0 | +0 | [0, 0] |
| delayed | 2025 | a | 872 | 749 | 872 | 749 | 872 | 872 | 0 | 0 | +0 | [0, 0] |
| delayed | 2025 | exclusive | 872 | 217 | 872 | 217 | 872 | 872 | 0 | 0 | +0 | [0, 0] |
| prompt | Full | a | 1746 | 1,382 | 1746 | 1,321 | 1746 | 1599 | 0 | 147 | +61 | [61, 61] |
| prompt | Full | exclusive | 1746 | 487 | 1746 | 443 | 1746 | 1604 | 0 | 142 | +44 | [44, 44] |
| prompt | 2024 | a | 874 | 667 | 874 | 667 | 874 | 874 | 0 | 0 | +0 | [0, 0] |
| prompt | 2024 | exclusive | 874 | 238 | 874 | 238 | 874 | 874 | 0 | 0 | +0 | [0, 0] |
| prompt | 2025 | a | 872 | 715 | 872 | 654 | 872 | 725 | 0 | 147 | +61 | [61, 61] |
| prompt | 2025 | exclusive | 872 | 249 | 872 | 205 | 872 | 730 | 0 | 142 | +44 | [44, 44] |

The A-only plan ranks the native probability for `pedestrian_northbound`. The exclusive plan earns a hit only when its chosen field alone was busy. Each monthly plan assigns floor(H/10) distinct hours. Equal choices cancel in every compatible completion. Each policy’s individual hit bounds and both policies’ changes by physical hour and field remain available. These retrospective shifts measure potential observation coverage. The replay did not dispatch observers. [Original assignments](schedule.csv.gz) · [All hourly choices](shift_choices.csv.gz) · [Pairwise matched-shift bounds](shift_gains.csv) · [Field-specific coverage](directional_shift_gains.csv) · [Primary completion witnesses](bounds_witness.csv.gz)

| Clock | Complete pairs | G joint loss | U joint loss | Joint gain | Full joint gain range | All-valid A gain | Full A gain range |
| --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | 17540 | 10,053.99 | 10,053.99 | +0.000 | [0.000, 0.000] | +0.000 | [0.000, 0.000] |
| prompt | 17540 | 10,338.14 | 10,430.28 | +92.141 | [92.141, 92.141] | +92.141 | [92.141, 92.141] |

Raw four-state scores use common complete assessments. State-specific paired gains preserve the shared B conditional on A, while different missingness masks can give the two observed subtotals different denominators. [Raw joint scores](joint_scores.csv) · [Pairwise joint scores and bounds](joint_gains.csv)

## Operational and data costs

The listed source-custody files occupy 370,729 bytes, and the listed original forecast, release and audit files occupy 14,286,924 bytes on disk. These retrospective storage scopes are separate from peak deployed model memory. [Data and audit storage by file](data_costs.csv)

Rebuild this site’s tables from the repository root after the original numerical and pricing receipts are present.

```sh
python3 -B research/growth_coordination_20261120/round_23/evaluation/make_report.py --site thomas
```

[Label-free original forecasts](panels.csv.gz) · [Native execution receipt](execution_receipt.json) · [Machine-readable scores](results.json)
