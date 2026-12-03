# Broadway 2019–20 · allocating protected growth

The allocator changed 2,927 delayed-clock direct A probabilities relative to the menu. The allocator’s measured audit gain over the menu was +0.1773319 nats on 2,976 observations. The full 4,175-hour audit range is **[-1.19287527, +22.09976191] nats**. Missing outcomes can reverse the sign.

The source and all 22 original forecasts were known when this retrospective comparison was registered. A is the City counter `nb`, B is `sb`, and busy means at least 25 recorded passages per hour. The archive has 12,453 complete pairs among 17,540 intended targets. The audit has 66 measured busy, 2,910 measured quiet and 1,199 unobserved A readings. Delayed feedback follows two monthly blocks and prompt feedback follows one. [Source custody](../source/CUSTODY.md) · [Registered scoring rules](../OUTCOMES_PROTOCOL.md) · [Reusable original scores](../../../round_26/evaluation/broadway_2019/RESULTS.md)

## What changed in the measured forecasts?

Positive nats mean lower allocator loss. The sharp interval uses both possible outcomes for each missing A reading, with the same outcome for both forecasts. An unmeasured period retains its interval and an undefined empirical price.

| Clock | Period | Measured | Missing | Measured gain | Quiet gain | Busy gain | Full range | Changed A, all hours |
|---|---|---|---|---|---|---|---|---|
| delayed | All | 2976 | 1199 | +0.1773319 | +0.1773319 | 0.0000000 | [-1.1928753, +22.0997619] | 2927 |
| delayed | 2019 | 1920 | 432 | 0.0000000 | 0.0000000 | 0.0000000 | [0.0000000, 0.0000000] | 0 |
| delayed | 2020 | 1056 | 767 | +0.1773319 | +0.1773319 | 0.0000000 | [-1.1928753, +22.0997619] | 2927 |
| prompt | All | 2976 | 1199 | +0.1006456 | +0.1006456 | 0.0000000 | [-0.7947619, +19.8330428] | 2927 |
| prompt | 2019 | 1920 | 432 | 0.0000000 | 0.0000000 | 0.0000000 | [0.0000000, 0.0000000] | 0 |
| prompt | 2020 | 1056 | 767 | +0.1006456 | +0.1006456 | 0.0000000 | [-0.7947619, +19.8330428] | 2927 |

Delayed had 1 favorable, 16 measured-zero, 0 adverse and 7 unmeasured months. On 2,880 measured audit hours the direct A probabilities matched exactly. Missing months were 2019-02, 2019-07, 2020-07, 2020-08, 2020-09, 2020-10, 2020-11.

Prompt had 1 favorable, 16 measured-zero, 0 adverse and 7 unmeasured months. On 2,880 measured audit hours the direct A probabilities matched exactly. Missing months were 2019-02, 2019-07, 2020-07, 2020-08, 2020-09, 2020-10, 2020-11.

[All 24 monthly and annual primary prices](primary_by_period.csv) · [All 276 pairwise and class-specific sharp gain bounds](paired_gains.csv.gz) · [Absolute raw class loss bounds](absolute_class_bounds.csv.gz) · [Original hourly completion witnesses](bounds_witness.csv.gz)

## Missing-outcome sensitivity

For each count of missing busy hours, the smallest and largest attainable gains sort the hourly differences between a busy and a quiet completion. A count with a negative lower endpoint permits a loss. A positive upper endpoint permits a gain. The table gives the first such count, including zero when appropriate. A dash means no such completion exists.

| Clock | Unknown set | Size | Allocator and menu differ | All quiet, nats | First possible loss | First possible gain | First zero endpoint |
|---|---|---|---|---|---|---|---|
| delayed | all_missing_audit | 1199 | 455 | +0.33146429 | 3 | 0 | — |
| delayed | original_moved_missing_audit | 455 | 455 | +0.33146429 | 3 | 0 | — |
| prompt | all_missing_audit | 1199 | 455 | +0.34346946 | 4 | 0 | — |
| prompt | original_moved_missing_audit | 455 | 455 | +0.34346946 | 4 | 0 | — |

The original candidate differed from bank on 455 unobserved date-held hours in September–November 2020. Their timestamps reconcile to both R26 clock commitments. For the subset cardinality curve, the other 744 unknown audit labels stay quiet. The separate all-missing curve frees all 1,199. The prior nine-hour finding addressed R26’s casewise and uniform comparison.

| Clock | Original missing subgroup | New policy differences | Subgroup min nats | Subgroup max nats | Original known subgroup | New policy differences | Other unknown | New differences there |
|---|---|---|---|---|---|---|---|---|
| delayed | 455 | 455 | -1.37020716 | +21.92243002 | 96 | 96 | 744 | 0 |
| prompt | 455 | 455 | -0.89540752 | +19.73239723 | 96 | 96 | 744 | 0 |

[Every exact missing-busy count and its two endpoints](missing_cardinality.csv.gz) · [Original missing timestamp commitments](../source/verification.json)

## The grown model’s valuation and what received service

The menu pays for both original forecasts and selects the lower forecast-weighted loss on all intended hours of each issue. The allocator minimizes the same quantity under the top-K budget. Actual binary observations are excluded from this valuation. The field provides no generating-rate oracle.

| Clock | Menu casewise | Menu subset-common | Allocator paths (issues) | Different A hours | Candidate-valued gain over menu | Largest numerical gap bound | Largest repair cost |
|---|---|---|---|---|---|---|---|
| delayed | 24 | 0 | general 4, neutral 20 | 2927 | +0.39438251 | 7.59e-16 | 5.84e-16 |
| prompt | 24 | 0 | general 4, neutral 20 | 2927 | +0.09778035 | 1.45e-15 | 3.62e-16 |

| Clock | Equal-cap tests passed | Equal-cap tests failed | Repaired issues | Repair steps | Above declared gap target | Fallback reasons and counts |
|---|---|---|---|---|---|---|
| delayed | 0 | 4 | 3 | 3 | 0 | none |
| prompt | 0 | 4 | 3 | 3 | 0 | none |

| Clock | Rule | Bank and growth agree | Full correction | Partial | No move on disagreement | Measured gain over bank | Raw growth gain over bank |
|---|---|---|---|---|---|---|---|
| delayed | allocator | 14613 | 0 | 111 | 2816 | +0.40319 | +1.34565 |
| delayed | menu | 14613 | 0 | 2927 | 0 | +0.22586 | +1.34565 |
| prompt | allocator | 14613 | 0 | 2227 | 700 | +0.32651 | +0.73452 |
| prompt | menu | 14613 | 0 | 2927 | 0 | +0.22586 | +0.73452 |

| Clock | Hours | Greater allocator charge | Smaller charge | Equal charge | Extra worst-charge nats | Removed worst-charge nats |
|---|---|---|---|---|---|---|
| delayed | all | 88 | 2839 | 14613 | 9.64339 | 138.25427 |
| delayed | audit_valid | 4 | 92 | 2880 | 0.38735 | 4.44330 |
| delayed | audit_missing | 11 | 444 | 744 | 1.26474 | 21.66283 |
| prompt | all | 132 | 2795 | 14613 | 6.21095 | 119.85669 |
| prompt | audit_valid | 8 | 88 | 2880 | 0.20710 | 3.74267 |
| prompt | audit_missing | 17 | 438 | 744 | 0.80288 | 19.39705 |

[Monthly reallocation of worst-case charges](allocation_movement.csv) · [All original-issue valuations versus all 24 alternatives](valuation.csv.gz) · [Emitted risks, 75-digit paired objective checks, solver paths and work](issue_risk.csv.gz) · [Service and class exposure](exposure.csv.gz) · [Native field paths](../FIELD_PATHS.md)

## Protection on the same hours

The allowance is ln(1.05) nats per hour for sets with at least K members, where K=max(1, floor(N/10)) on each original issue. For a specified set, add the maximum of the two actual binary excess losses at each selected timestamp. For any set of its size, add the largest prices in that issue. Below K, an exact set can still have a small cost even though the general average guarantee does not apply.

| Clock | Rule | Worst single hour | Largest top-K excess above allowance | Actual valid audit worst | Size-only valid audit worst | Intended audit worst | Observed own excess vs bank | Short valid sets | Empty sets |
|---|---|---|---|---|---|---|---|---|---|
| delayed | allocator | 0.16495722 | -2.66e-15 | 0.6279 | 3.6105 | 2.4293 | -0.403193 | 1 | 7 |
| delayed | menu | 0.04879016 | -4.44e-16 | 4.6839 | 4.6839 | 26.8834 | -0.225861 | 1 | 7 |
| prompt | allocator | 0.13667811 | -2.22e-15 | 1.1483 | 3.7482 | 4.7536 | -0.326506 | 1 | 7 |
| prompt | menu | 0.04879016 | -4.44e-16 | 4.6839 | 4.6839 | 26.8834 | -0.225861 | 1 | 7 |

| Clock | Rule | Month with short audit | Valid / K | Fixed-set worst | Size-only worst | Allowance × size |
|---|---|---|---|---|---|---|
| delayed | allocator | 2020-05 | 72 / 74 | 0.0000000 | 0.0000000 | 3.5128918 |
| delayed | menu | 2020-05 | 72 / 74 | 0.0000000 | 0.0000000 | 3.5128918 |
| prompt | allocator | 2020-05 | 72 / 74 | 0.0000000 | 0.0000000 | 3.5128918 |
| prompt | menu | 2020-05 | 72 / 74 | 0.0000000 | 0.0000000 | 3.5128918 |

[Min/max fixed-set charges at every size 0 through N](size_envelopes.csv.gz) · [Every actual fixed set, class, schedule union, intersection and difference](same_set_budgets.csv.gz) · [Annual and whole-window budgets](budget_totals.csv.gz)

## Equal-budget shifts

The A-busy plan picks the highest direct A probabilities. The exclusive plan chooses one direction based on the larger exactly-one-direction probability. The quota is floor(N/10) distinct hours per month. Unknown labels preserve both possibilities at an eligible physical timestamp. The loss guarantee on a fixed set does not guarantee more hits across different selections.

| Clock | Plan | Quota | Observed allocator / menu shifts | Observed hits | Allocator-only hours | Opposite direction on shared hours | Hit gain | Sharp range |
|---|---|---|---|---|---|---|---|---|
| delayed | a | 1746 | 1240 / 1240 | 258 / 258 | 0 | 0 | 0 | [0, 0] |
| delayed | exclusive | 1746 | 1240 / 1240 | 257 / 257 | 0 | 0 | 0 | [0, 0] |
| prompt | a | 1746 | 1240 / 1240 | 256 / 256 | 0 | 0 | 0 | [0, 0] |
| prompt | exclusive | 1746 | 1240 / 1240 | 272 / 272 | 0 | 0 | 0 | [0, 0] |

[Every assigned hour, probability, original tie key and direction](schedules.csv.gz) · [All shift comparisons](shift_comparisons.csv.gz) · [Budget-edge ties](schedule_ties.csv.gz)

## Strong controls and operating cost

The lowest delayed audit loss was 142.0143 nats for month. In the table, a positive candidate-valued gain means the allocator has lower cross entropy under the grown model than the named alternative. The raw domain_direct forecast may exceed the registered risk budget. Ranks use unrounded absolute measured losses on the same valid audit hours.

| Policy | Delayed audit loss | Rank | Valued gain vs policy | Brier | Prompt audit loss | Rank | Valued gain vs policy | Brier |
|---|---|---|---|---|---|---|---|---|
| month | 142.01432 | 1 | +118.361417 | 0.01427 | 142.00796 | 1 | +109.534477 | 0.01428 |
| pooled | 143.48126 | 2 | +93.787667 | 0.01363 | 143.33011 | 2 | +93.956307 | 0.01363 |
| base | 147.44167 | 3 | +85.666389 | 0.01503 | 147.55731 | 3 | +72.508461 | 0.01500 |
| domain_direct | 151.25249 | 4 | -2.215545 | 0.01517 | 155.10429 | 4 | -0.530346 | 0.01526 |
| direct | 151.25249 | 4 | -2.215545 | 0.01517 | 155.10429 | 4 | -0.530346 | 0.01526 |
| domain_staged | 151.25249 | 4 | -2.215545 | 0.01517 | 155.10429 | 4 | -0.530346 | 0.01526 |
| staged | 151.25249 | 4 | -2.215545 | 0.01517 | 155.10429 | 4 | -0.530346 | 0.01526 |
| global | 151.25249 | 4 | -2.215545 | 0.01517 | 155.10429 | 4 | -0.530346 | 0.01526 |
| allocator | 152.19495 | 9 | 0.000000 | 0.01527 | 155.51231 | 9 | 0.000000 | 0.01530 |
| menu | 152.37228 | 10 | +0.394383 | 0.01530 | 155.61295 | 10 | +0.097780 | 0.01532 |
| casewise | 152.37228 | 10 | +0.394383 | 0.01530 | 155.61295 | 10 | +0.097780 | 0.01532 |
| subset_common | 152.42542 | 12 | +0.520568 | 0.01531 | 155.67618 | 12 | +0.202360 | 0.01533 |
| hourly_common | 152.42542 | 12 | +0.520569 | 0.01531 | 155.67618 | 12 | +0.202361 | 0.01533 |
| uniform | 152.52984 | 14 | +0.951518 | 0.01532 | 155.80262 | 14 | +0.532937 | 0.01534 |
| bank | 152.59814 | 15 | +1.245035 | 0.01533 | 155.83881 | 16 | +0.637089 | 0.01535 |
| root | 152.69366 | 16 | +83.210960 | 0.01565 | 155.80652 | 15 | +45.399600 | 0.01555 |
| immediate | 155.46221 | 17 | +34.530368 | 0.01535 | 157.31351 | 17 | +42.113526 | 0.01516 |
| guarded | 158.20009 | 18 | +140.260806 | 0.01623 | 160.38607 | 19 | +75.744415 | 0.01611 |
| unguarded | 161.83779 | 19 | +139.999542 | 0.01648 | 159.40801 | 18 | +84.995159 | 0.01582 |
| fixed_stump | 168.62618 | 20 | +71.530539 | 0.01708 | 165.20531 | 20 | +60.217484 | 0.01625 |
| fixed_pair | 174.41114 | 21 | +85.325359 | 0.01765 | 167.27071 | 21 | +68.768550 | 0.01647 |
| band | 175.56669 | 22 | +96.023958 | 0.01760 | 169.49448 | 23 | +66.847795 | 0.01655 |
| domain_fixed_pair | 175.98236 | 23 | +98.086744 | 0.01767 | 168.15089 | 22 | +69.982698 | 0.01655 |
| rolling | 392.37266 | 24 | +1,409.147984 | 0.02998 | 390.44494 | 24 | +1,841.258700 | 0.02992 |

[Absolute prices, competition ranks and calibration](policy_scores.csv.gz) · [Complete scored groups, joint prices, all calibration bins and all 276 pairs](score_groups.json.gz)

The two standalone estimates add the newly measured issue-only algorithm to one copy of the original calendar, updating bank and growth learner. The menu’s incremental measurement runs both original options. Both rules retain zero bytes between issues. Earlier policies retain their original measurement scopes. The peak allocation sum is a component upper estimate; retrospective score and schedule processing are measured separately.

| Clock | Policy | Full issue µs / hour | Release µs / hour | Increment µs / hour | Peak MB or component upper estimate |
|---|---|---|---|---|---|
| delayed | allocator | 81.597 | 0.549 | 44.899 | 3.296 |
| delayed | menu | 44.913 | 0.549 | 8.215 | 3.312 |
| delayed | casewise | 38.702 | 0.538 | 1.241 | 2.914 |
| delayed | subset_common | 39.338 | 0.559 | 1.705 | 2.914 |
| delayed | domain_direct | 36.698 | 0.549 | 36.120 | 2.970 |
| delayed | bank | 0.569 | 0.420 | 0.000 | 2.660 |
| prompt | allocator | 102.815 | 0.546 | 58.949 | 3.235 |
| prompt | menu | 53.988 | 0.546 | 10.122 | 3.255 |
| prompt | casewise | 47.634 | 0.583 | 1.147 | 2.831 |
| prompt | subset_common | 47.042 | 0.585 | 1.586 | 2.831 |
| prompt | domain_direct | 43.866 | 0.546 | 43.270 | 2.913 |
| prompt | bank | 0.558 | 0.392 | 0.000 | 2.608 |

[All standalone prices and their scopes](costs.csv) · [Native incremental timing](incremental_costs.json) · [Component estimates](allocation_costs.json) · [Ranking work](ranking_costs.csv) · [Solver and assessment work](work_counts.csv.gz) · [Separate archive sizes](storage.csv) · [Issuance receipt](allocation_receipt.json)
