# Growing a second interaction factor on Seattle’s Fremont Bridge

Targeted factor birth saved 2.910 nats against fixed dense rank two across 17,529 hourly forecasts (-0.166 nats per 1,000 hours). Fixed four-feature additive had the lowest loss at 2,234.487 nats. [Registration](PROTOCOL.md) · [Official scores](results.json)

Keeping rank one throughout saved 6.627 nats against fixed rank two. The targeted birth gave back 3.716 nats of that advantage. It also lost 3.419 nats to the single confirmed pair and 0.003575 nats to the blind coordinate installed at the same time. This replay favors deferring a second factor over training it from the start. It supplies no accuracy gain from the registered endpoint selection.

All twelve policies used 52,572 eligible warm hours from 2017–2022 and were scored on the same 2023–2024 hours. The target was at least 100 combined sensor passages in the coming local hour. There were 6,867 positive and 10,662 negative hours. Each policy issued before seeing that hour’s label. The immediate-feedback replay assumes the valid count becomes available when its hour closes. [Source rules](source/PROTOCOL.md)

## Whole-deployment scores

The signed contrast is targeted minus the named policy. Negative values favor targeted. Natural-log loss for the nine comparison heads uses the issued unrounded logits. The three named historical controls use their native forecast probabilities after fitting anew to this window. The timing column gives median forecast-plus-update time over three rotated passes. [Full paired results](results.json) · [Machine-readable costs](costs.csv)

| Policy | Loss, nats | Targeted − policy, nats | Per 1,000 hours | Native µs/hour |
| --- | --- | --- | --- | --- |
| Confirmed endpoint, second factor | 2,280.538 | +0.000 | +0.000 | 41.70 |
| Blind coordinate, same review, second factor | 2,280.535 | +0.004 | +0.000204 | 39.11 |
| One explicit pair, same review | 2,277.119 | +3.419 | +0.195 | 38.41 |
| Fixed rank one | 2,276.822 | +3.716 | +0.212 | 27.25 |
| Fixed dense rank two | 2,283.449 | -2.910 | -0.166 | 34.69 |
| Blind singleton at deployment cut | 2,335.491 | -54.952 | -3.135 | 33.76 |
| Exact nomination, up to four explicit pairs | 2,268.119 | +12.419 | +0.709 | 35.11 |
| Main effects only | 2,268.000 | +12.538 | +0.715 | 20.60 |
| All 990 pairs, normalized step | 2,736.317 | -455.779 | -26.001 | 35.81 |
| FTRL | 2,299.833 | -19.294 | -1.101 | 3.36 |
| Fixed four-feature additive | 2,234.487 | +46.052 | +2.627 | 5.45 |
| Full one-feature bank with sharing | 2,273.864 | +6.675 | +0.381 | 23.86 |

The blind-at-review policy shares the targeted trigger and uses an independently predetermined coordinate. The explicit policy adds only the confirmed scalar pair at that same review. Dense rank two trains both factors from the first warm observation. Blind at cut learns a singleton second factor from the start of deployment. The four-pair grower uses the prior exact-residual procedure. [Frozen architectures](../prototype/API.md)

The targeted policy saved 54.952 nats against blind at cut. The four-feature additive policy saved 46.052 nats against targeted, with 5.45 µs per routed forecast/update and 832 bytes of numerical state. Targeted used 41.70 µs and 77,118 bytes. Both consume the chronological FTRL probability. The additive timing includes traversal of the frozen router, while the targeted head receives its route as an input.

## Time periods and routes

Each cell gives cumulative paired nats, targeted minus the column policy. A route is a leaf of the fixed warm router. Monthly counts in the final row include ties.

| Period or leaf | Hours or months | Dense rank two | Blind at review | Explicit pair | Rank one | Blind at cut | Four-pair grower | Four features |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2023 | 8747 | -6.569 | +0.000 | +0.000 | +0.000 | -47.129 | +3.381 | +19.032 |
| 2024 | 8782 | +3.659 | +0.004 | +3.419 | +3.716 | -7.823 | +9.039 | +27.020 |
| Route 8 | 1064 | -0.516 | +0.000 | +0.000 | +0.000 | -5.374 | +0.383 | +9.991 |
| Route 9 | 5076 | +2.821 | +0.004 | +3.419 | +3.716 | -0.739 | +4.567 | +4.556 |
| Route 11 | 179 | -0.352 | +0.000 | +0.000 | +0.000 | -8.692 | +0.223 | +1.171 |
| Route 12 | 1433 | +0.037 | +0.000 | +0.000 | +0.000 | -8.919 | +0.305 | -1.741 |
| Route 14 | 911 | -0.012 | +0.000 | +0.000 | +0.000 | +0.000 | -0.008 | -0.269 |
| Route 16 | 1906 | -0.482 | +0.000 | +0.000 | +0.000 | -5.689 | +0.867 | +10.390 |
| Route 18 | 432 | +0.703 | +0.000 | +0.000 | +0.000 | -5.709 | +2.072 | -2.741 |
| Route 19 | 2185 | -0.870 | +0.000 | +0.000 | +0.000 | -7.017 | +2.257 | +7.663 |
| Route 20 | 642 | -1.069 | +0.000 | +0.000 | +0.000 | -4.955 | +2.068 | +8.956 |
| Route 21 | 668 | -0.480 | +0.000 | +0.000 | +0.000 | -1.269 | -0.155 | +2.747 |
| Route 22 | 2117 | +0.017 | +0.000 | +0.000 | +0.000 | -0.021 | +0.042 | +0.416 |
| Route 23 | 875 | -0.264 | +0.000 | +0.000 | +0.000 | -3.457 | -0.076 | +1.681 |
| Route 24 | 41 | -2.442 | +0.000 | +0.000 | +0.000 | -3.111 | -0.127 | +3.231 |
| Months better / tied / worse | 24 | 14 / 0 / 10 | 3 / 16 / 5 | 5 / 16 / 3 | 2 / 16 / 6 | 23 / 0 / 1 | 7 / 0 / 17 | 9 / 0 / 15 |

The most favorable monthly primary difference was -2.230 nats in 2023-05. The least favorable was +3.843 nats in 2024-05. Each number describes one observed chronology. [Monthly and route records](results.json)

<details><summary>All 24 monthly contrasts, targeted minus comparator in nats</summary>

| Month | Hours | Dense rank two | Blind at review | Explicit pair | Rank one | Blind at cut | Four-pair grower | Four features |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2023-01 | 744 | -0.932 | +0.000 | +0.000 | +0.000 | -11.302 | +1.451 | +0.843 |
| 2023-02 | 672 | -0.666 | +0.000 | +0.000 | +0.000 | -0.363 | +0.411 | +2.030 |
| 2023-03 | 743 | -0.386 | +0.000 | +0.000 | +0.000 | -4.062 | +0.279 | -3.674 |
| 2023-04 | 709 | +0.761 | +0.000 | +0.000 | +0.000 | -0.565 | +0.226 | +4.749 |
| 2023-05 | 744 | -2.230 | +0.000 | +0.000 | +0.000 | -13.910 | +0.062 | +5.007 |
| 2023-06 | 720 | -0.676 | +0.000 | +0.000 | +0.000 | -6.830 | -0.826 | +6.493 |
| 2023-07 | 744 | -0.932 | +0.000 | +0.000 | +0.000 | -1.999 | -0.029 | -2.250 |
| 2023-08 | 744 | -1.023 | +0.000 | +0.000 | +0.000 | -1.186 | -0.308 | +1.150 |
| 2023-09 | 720 | -0.161 | +0.000 | +0.000 | +0.000 | -2.178 | +0.687 | +7.200 |
| 2023-10 | 744 | +1.112 | +0.000 | +0.000 | +0.000 | -0.884 | +1.734 | +3.291 |
| 2023-11 | 719 | -1.678 | +0.000 | +0.000 | +0.000 | -0.970 | -0.202 | -1.610 |
| 2023-12 | 744 | +0.241 | +0.000 | +0.000 | +0.000 | -2.881 | -0.106 | -4.195 |
| 2024-01 | 744 | -0.420 | +0.000 | +0.000 | +0.000 | -0.052 | +0.730 | -2.917 |
| 2024-02 | 696 | -0.450 | +0.000 | +0.000 | +0.000 | -1.287 | -0.304 | +1.323 |
| 2024-03 | 743 | +0.312 | +0.000 | +0.000 | +0.000 | -0.465 | +0.152 | -1.044 |
| 2024-04 | 720 | -0.094 | +0.000 | +0.000 | +0.000 | -1.463 | +0.656 | +5.449 |
| 2024-05 | 744 | +3.843 | +0.000 | +3.340 | +3.369 | +2.251 | +4.085 | +12.876 |
| 2024-06 | 720 | +0.115 | -0.000 | +0.230 | +0.314 | -0.205 | +0.814 | +6.044 |
| 2024-07 | 744 | -0.161 | +0.000 | -0.066 | +0.024 | -0.967 | +0.277 | -0.146 |
| 2024-08 | 744 | +0.432 | -0.000 | -0.024 | +0.008 | -0.474 | +0.898 | +5.970 |
| 2024-09 | 720 | +0.046 | -0.000 | -0.047 | -0.002 | -1.735 | +1.763 | +7.496 |
| 2024-10 | 744 | +0.166 | +0.000 | +0.025 | -0.000 | -0.104 | +0.027 | -7.580 |
| 2024-11 | 719 | -0.308 | +0.000 | -0.038 | +0.000 | -1.282 | +0.286 | -1.239 |
| 2024-12 | 744 | +0.179 | +0.004 | -0.001 | +0.004 | -2.041 | -0.344 | +0.787 |

</details>

On leaves that never opened, targeted minus dense rank two totaled -5.731 nats. On the leaf that opened, it totaled +2.821 nats over its full scored history. The comparison also changed sign between years, from -6.569 nats before any birth in 2023 to +3.659 nats in 2024.

## When the second factor opened

1 of 13 leaves reached the registered confirmation threshold. The 12 leaves without a birth contributed 12,453 scored hours. Across all leaves, 15,909 forecasts came before or on a birth and 1,620 followed a birth. All three gated policies equaled fixed rank one for 15,910 common-prefix forecasts, including each observed first same-route issue after installation.

| Leaf | Scored hours | Eligible pairs | Closed tests | Open test age / 64 | Closing local timestamp | Global hour | Leaf visit | Post-birth hours |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 8 | 1,064 | 92 | 16 | 40 | Censored at end | — | — | 0 |
| 9 | 5,076 | 157 | 54 | 0 | 2024-05-12T01:00:00-07:00 | 11916 | 3456 | 1620 |
| 11 | 179 | 249 | 2 | 51 | Censored at end | — | — | 0 |
| 12 | 1,433 | 199 | 22 | 25 | Censored at end | — | — | 0 |
| 14 | 911 | 242 | 14 | 15 | Censored at end | — | — | 0 |
| 16 | 1,906 | 167 | 29 | 50 | Censored at end | — | — | 0 |
| 18 | 432 | 77 | 6 | 48 | Censored at end | — | — | 0 |
| 19 | 2,185 | 107 | 34 | 9 | Censored at end | — | — | 0 |
| 20 | 642 | 62 | 10 | 2 | Censored at end | — | — | 0 |
| 21 | 668 | 109 | 10 | 28 | Censored at end | — | — | 0 |
| 22 | 2,117 | 253 | 33 | 5 | Censored at end | — | — | 0 |
| 23 | 875 | 161 | 13 | 43 | Censored at end | — | — | 0 |
| 24 | 41 | 77 | 0 | 41 | Censored at end | — | — | 0 |

Every complete test used 64 fresh labels after nomination. A passing test had log E₅ ≥ log(10). An incomplete test at the data boundary had no admission decision. Each gated policy allowed one birth per leaf.

| Leaf | Confirmed pair ID and features | Selected anchor | Blind anchor | First test visit | Closing log E₅ |
| --- | --- | --- | --- | --- | --- |
| 9 | 927 · 33 (month≥12), 37 (prior hour≥25) | 33 (month≥12) | 26 (month≥5) | 3393 | 3.0796 |

At installation the second factor had one coordinate equal to 1/√44 and 44 zeros. The explicit pair had coefficient zero. All new accumulators started at one. The first forecast after each birth had zero added logit. Its label provided the first training opportunity. The following table gives local visit numbers. Material influence means an absolute probability difference of at least 10⁻¹². A dash means the event was unobserved by the end of the replay.

| Leaf | Born policy | Later hours | First training | First nonzero effect | First material effect | First material Δp | First path divergence | Same-state Δloss | Full path − rank one |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 9 | Targeted | 1620 | 3457 | 3458 | 3458 | -1.34e-11 | 3458 | +3.910 | +3.716 |
| 9 | Blind at review | 1620 | 3457 | 3458 | 3458 | -1.34e-11 | 3458 | +3.906 | +3.713 |
| 9 | Explicit pair | 1620 | 3457 | 3458 | 3458 | -1.4e-11 | 3458 | +0.327 | +0.297 |

The same-state contrast is served loss minus loss after deleting only the new term from that hour’s fitted predictor. The path contrast compares with the separately trained fixed rank-one policy. The latter includes all later changes to incumbent coefficients. Negative nats favor the added structure. Seattle provides no ground-truth causal interaction labels. [Per-route births and complete parameter vectors](results.json) · [Row forecasts and same-state terms](ledgers/seattle.csv.gz)

The targeted and blind anchors were different predicates. Their probabilities first differed by at least 10⁻¹² on 2024-12-01, more than six months after both factors began influencing their own forecasts. Across 217 such hours their maximum difference was 0.001328. Their alerts matched at all three thresholds. On the sole birth leaf, retaining the targeted second term raised cumulative loss by 3.910 nats relative to removing it from the same evolving state. [Birth and censoring ledger](births.csv)

## Cost of training and serving

The table separates numerical warm commissioning, pair-filter construction, and forecast/update time. A routed policy running by itself must obtain chronological FTRL forecasts and fit its warm router. Numerical head times omit the shared FTRL channel. The nine experimental policies also receive their frozen route as input. The two routed historical controls measure their own route traversal inside forecast. Filtered policies each pay the full filter construction cost when considered individually. The retained state columns count numerical buffers. The FTRL memory figure is a numeric lower bound and omits the Python dictionary and keys. [Detailed counters](costs.csv) · [Timing receipts](timing.json)

| Policy | Head warm s | Filter s | Final state B | Peak retained B | Forecast µs | Update µs | Traced warm peak B | Traced deploy peak above warm B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Targeted | 0.8674 | 0.2000 | 77,118 | 77,118 | 18.46 | 23.26 | 141,659 | 26,258 |
| Blind at review | 0.8582 | 0.2000 | 64,248 | 64,248 | 17.13 | 21.98 | 124,888 | 26,258 |
| Explicit pair | 0.8484 | 0.2000 | 63,544 | 63,568 | 16.96 | 21.45 | 123,989 | 25,442 |
| Rank one | 0.8469 | 0.0000 | 14,248 | 14,248 | 11.25 | 16.00 | 36,957 | 2,829 |
| Dense rank two | 1.2073 | 0.0000 | 23,608 | 23,608 | 13.11 | 21.39 | 61,182 | 3,277 |
| Blind at cut | 0.8568 | 0.2000 | 23,608 | 23,608 | 12.68 | 20.96 | 112,341 | 3,381 |
| Four-pair grower | 0.5231 | 0.2000 | 54,232 | 54,232 | 17.84 | 17.47 | 100,186 | 37,269 |
| Main | 0.5303 | 0.0000 | 4,888 | 4,888 | 10.56 | 10.04 | 20,283 | 2,557 |
| Normalized all pairs | 1.2364 | 0.0000 | 313,768 | 313,768 | 21.28 | 14.62 | 416,509 | 19,382 |
| FTRL | 0.1466 | 0.0000 | ≥8,328 | — | 1.21 | 2.17 | — | — |
| Four features | 0.4632 | 0.0000 | 832 | 832 | 3.06 | 2.38 | — | — |
| Full bank | 0.0001 | 0.0000 | 52,704 | 52,704 | 16.14 | 7.72 | — | — |

Summing separately measured warm components gives 3.164 s for targeted and 3.304 s for dense rank two, including FTRL, router fitting, retrospective leaf assignment and any filter. For the four-feature control, the median sum of the three components within the same timing pass was 2.536 s. At deployment, adding the common FTRL path and frozen traversal to the experimental heads costs 3.42 µs per hour on the separate preparation pass. Timings reflect this machine and these native implementations. Nine experimental heads have separate traced passes. Native-control traces were unmeasured.

The static dictionary drew on the supported 7,776 calendar/lag states. Its timed construction took 0.2000 s, retained 31,232 bytes of pair IDs and had a separately traced peak of 7,515,074 additional bytes. That state is shared within a joint evaluation. The individual warm cost above charges each registered user of the filter. Cut releases its packed dictionary after drawing the blind coordinate. [Dictionary and work](results.json)

| Search policy | Labels updating statistic | Pair scores updated | Scores ranked | Nominations | Closed tests | Rejected | Admitted | Offset forecasts | Second-factor updates | Born scalar updates |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Targeted | 15,909 | 2,568,290 | 38,910 | 255 | 243 | 242 | 1 | 79,545 | 1,620 | 0 |
| Blind at review | 15,909 | 2,568,290 | 38,910 | 255 | 243 | 242 | 1 | 79,545 | 1,620 | 0 |
| Explicit pair | 15,909 | 2,568,290 | 38,910 | 255 | 243 | 242 | 1 | 79,545 | 0 | 1,620 |
| Four-pair grower | 17,529 | 2,822,630 | 42,941 | 281 | 268 | 267 | 1 | 87,645 | 0 | 0 |

Targeted preassigned 12,870 endpoint bits and used 1 of them at births. Blind at review read 3,904 eligible endpoints and drew 13 coordinates. Blind at cut installed 13 singletons. Fixed rank two updated its second factor 52,572 times during warm fitting and 17,529 times during deployment. The original exact grower tabulates its confirmed coefficients as served pair work in the cost ledger. [Operation counts by policy](costs.csv)

Targeted took 42.25 µs per forecast/update on 15,909 pre-birth or closing hours and 36.33 µs on 1,620 later hours. Search ends at birth. Phase-specific timings also reflect which routes and hours fell into each phase. Shared FTRL and routing costs, workspace bounds and the three measured pass clocks are listed separately. [Warm and deployment timing](timing.json) · [Allocation pass](allocations.json)

## Operational thresholds

Alerts flag a forecast probability at least equal to the listed threshold. The illustrative cost assigns weight t to a false alarm and 1−t to a missed busy hour. Monetary operating costs are unknown. Switched alerts and counts in individual periods remain separate from the registered log-loss comparison.

| Threshold | Policy | Alerts | False alarms | Misses | Changed vs targeted | Illustrative cost |
| --- | --- | --- | --- | --- | --- | --- |
| 0.20 | Targeted | 7,700 | 1,008 | 175 | 0 | 341.6 |
| 0.20 | Blind at review | 7,700 | 1,008 | 175 | 0 | 341.6 |
| 0.20 | Explicit pair | 7,701 | 1,009 | 175 | 1 | 341.8 |
| 0.20 | Rank one | 7,700 | 1,008 | 175 | 0 | 341.6 |
| 0.20 | Dense rank two | 7,715 | 1,018 | 170 | 51 | 339.6 |
| 0.20 | Four features | 7,784 | 1,064 | 147 | 318 | 330.4 |
| 0.50 | Targeted | 6,887 | 491 | 471 | 0 | 481.0 |
| 0.50 | Blind at review | 6,887 | 491 | 471 | 0 | 481.0 |
| 0.50 | Explicit pair | 6,887 | 491 | 471 | 0 | 481.0 |
| 0.50 | Rank one | 6,889 | 491 | 469 | 2 | 480.0 |
| 0.50 | Dense rank two | 6,866 | 482 | 483 | 57 | 482.5 |
| 0.50 | Four features | 6,897 | 495 | 465 | 296 | 480.0 |
| 0.80 | Targeted | 5,981 | 185 | 1,071 | 0 | 362.2 |
| 0.80 | Blind at review | 5,981 | 185 | 1,071 | 0 | 362.2 |
| 0.80 | Explicit pair | 5,978 | 183 | 1,072 | 3 | 360.8 |
| 0.80 | Rank one | 5,978 | 183 | 1,072 | 3 | 360.8 |
| 0.80 | Dense rank two | 5,986 | 186 | 1,067 | 65 | 362.2 |
| 0.80 | Four features | 5,863 | 160 | 1,164 | 356 | 360.8 |

Targeted changed 51, 57, 65 decisions against dense rank two at the three thresholds, respectively. Its illustrative cost changed by +2.00, -1.50 and +0.00. The preferred alert rule therefore depends on the relative cost of a missed busy hour and a false alarm. [Decision changes, direction and outcomes](DECISIONS.md)

The separate monthly calendar evaluation issues full panels under two assumed release schedules. Its forecasts use calendar information available at those issue times. [Monthly-release results](monthly/RESULTS.md) · [Model reconstruction](verification.json) · [Source verification](source/source_verification.json)

The independent reconstruction checked all twelve forecasts at every scored hour and the birth, censoring and outcome records. To reproduce the tables from the official JSON receipts, run `python3 make_report.py` from the evaluation directory. [Independent verification](verification.json) · [Report generator](make_report.py)
