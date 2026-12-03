# Fremont 2015–16 · allocating protected growth

The allocator and the issue-time menu issued exactly the same direct A probabilities on all 17,540 delayed-clock hours. Their measured audit loss difference was exactly zero on 4,775 observations. The full 4,775-hour audit range is **[0.00000000, 0.00000000] nats**. Every compatible completion gives the same primary gain.

The source and all 22 original forecasts were known when this retrospective comparison was registered. A is the City counter `fremont_bridge_sb`, B is `fremont_bridge_nb`, and busy means at least 25 recorded passages per hour. The archive has 17,537 complete pairs among 17,540 intended targets. The audit has 2,574 measured busy, 2,201 measured quiet and 0 unobserved A readings. Delayed feedback follows two monthly blocks and prompt feedback follows one. [Source custody](../source/CUSTODY.md) · [Registered scoring rules](../OUTCOMES_PROTOCOL.md) · [Reusable original scores](../../../round_26/evaluation/fremont_2015/RESULTS.md)

## What changed in the measured forecasts?

Positive nats mean lower allocator loss. The sharp interval uses both possible outcomes for each missing A reading, with the same outcome for both forecasts. An unmeasured period retains its interval and an undefined empirical price.

| Clock | Period | Measured | Missing | Measured gain | Quiet gain | Busy gain | Full range | Changed A, all hours |
|---|---|---|---|---|---|---|---|---|
| delayed | All | 4775 | 0 | 0.0000000 | 0.0000000 | 0.0000000 | [0.0000000, 0.0000000] | 0 |
| delayed | 2015 | 2279 | 0 | 0.0000000 | 0.0000000 | 0.0000000 | [0.0000000, 0.0000000] | 0 |
| delayed | 2016 | 2496 | 0 | 0.0000000 | 0.0000000 | 0.0000000 | [0.0000000, 0.0000000] | 0 |
| prompt | All | 4775 | 0 | 0.0000000 | 0.0000000 | 0.0000000 | [0.0000000, 0.0000000] | 0 |
| prompt | 2015 | 2279 | 0 | 0.0000000 | 0.0000000 | 0.0000000 | [0.0000000, 0.0000000] | 0 |
| prompt | 2016 | 2496 | 0 | 0.0000000 | 0.0000000 | 0.0000000 | [0.0000000, 0.0000000] | 0 |

Delayed had 0 favorable, 24 measured-zero, 0 adverse and 0 unmeasured months. On 4,775 measured audit hours the direct A probabilities matched exactly.

Prompt had 0 favorable, 24 measured-zero, 0 adverse and 0 unmeasured months. On 4,775 measured audit hours the direct A probabilities matched exactly.

[All 24 monthly and annual primary prices](primary_by_period.csv) · [All 276 pairwise and class-specific sharp gain bounds](paired_gains.csv.gz) · [Absolute raw class loss bounds](absolute_class_bounds.csv.gz) · [Original hourly completion witnesses](bounds_witness.csv.gz)

## Missing-outcome sensitivity

For each count of missing busy hours, the smallest and largest attainable gains sort the hourly differences between a busy and a quiet completion. A count with a negative lower endpoint permits a loss. A positive upper endpoint permits a gain. The table gives the first such count, including zero when appropriate. A dash means no such completion exists.

| Clock | Unknown set | Size | Allocator and menu differ | All quiet, nats | First possible loss | First possible gain | First zero endpoint |
|---|---|---|---|---|---|---|---|
| delayed | all_missing_audit | 0 | 0 | 0.00000000 | — | — | 0 |
| prompt | all_missing_audit | 0 | 0 | 0.00000000 | — | — | 0 |

[Every exact missing-busy count and its two endpoints](missing_cardinality.csv.gz) · [Original missing timestamp commitments](../source/verification.json)

## The grown model’s valuation and what received service

The menu pays for both original forecasts and selects the lower forecast-weighted loss on all intended hours of each issue. The allocator minimizes the same quantity under the top-K budget. Actual binary observations are excluded from this valuation. The field provides no generating-rate oracle.

| Clock | Menu casewise | Menu subset-common | Allocator paths (issues) | Different A hours | Candidate-valued gain over menu | Largest numerical gap bound | Largest repair cost |
|---|---|---|---|---|---|---|---|
| delayed | 24 | 0 | equal_cap 19, neutral 5 | 0 | 0.00000000 | 1.26e-14 | 0.0000000 |
| prompt | 24 | 0 | equal_cap 4, neutral 20 | 0 | 0.00000000 | 4.96e-15 | 0.0000000 |

| Clock | Equal-cap tests passed | Equal-cap tests failed | Repaired issues | Repair steps | Above declared gap target | Fallback reasons and counts |
|---|---|---|---|---|---|---|
| delayed | 19 | 0 | 0 | 0 | 0 | none |
| prompt | 4 | 0 | 0 | 0 | 0 | none |

| Clock | Rule | Bank and growth agree | Full correction | Partial | No move on disagreement | Measured gain over bank | Raw growth gain over bank |
|---|---|---|---|---|---|---|---|
| delayed | allocator | 3623 | 4922 | 8995 | 0 | -6.09504 | -100.31403 |
| delayed | menu | 3623 | 4922 | 8995 | 0 | -6.09504 | -100.31403 |
| prompt | allocator | 14613 | 993 | 1934 | 0 | -7.73816 | -23.04685 |
| prompt | menu | 14613 | 993 | 1934 | 0 | -7.73816 | -23.04685 |

| Clock | Hours | Greater allocator charge | Smaller charge | Equal charge | Extra worst-charge nats | Removed worst-charge nats |
|---|---|---|---|---|---|---|
| delayed | all | 0 | 0 | 17540 | 0.00000 | 0.00000 |
| delayed | audit_valid | 0 | 0 | 4775 | 0.00000 | 0.00000 |
| delayed | audit_missing | 0 | 0 | 0 | 0.00000 | 0.00000 |
| prompt | all | 0 | 0 | 17540 | 0.00000 | 0.00000 |
| prompt | audit_valid | 0 | 0 | 4775 | 0.00000 | 0.00000 |
| prompt | audit_missing | 0 | 0 | 0 | 0.00000 | 0.00000 |

[Monthly reallocation of worst-case charges](allocation_movement.csv) · [All original-issue valuations versus all 24 alternatives](valuation.csv.gz) · [Emitted risks, 75-digit paired objective checks, solver paths and work](issue_risk.csv.gz) · [Service and class exposure](exposure.csv.gz) · [Native field paths](../FIELD_PATHS.md)

## Protection on the same hours

The allowance is ln(1.05) nats per hour for sets with at least K members, where K=max(1, floor(N/10)) on each original issue. For a specified set, add the maximum of the two actual binary excess losses at each selected timestamp. For any set of its size, add the largest prices in that issue. Below K, an exact set can still have a small cost even though the general average guarantee does not apply.

| Clock | Rule | Worst single hour | Largest top-K excess above allowance | Actual valid audit worst | Size-only valid audit worst | Intended audit worst | Observed own excess vs bank | Short valid sets | Empty sets |
|---|---|---|---|---|---|---|---|---|---|
| delayed | allocator | 0.04879016 | 0.00000 | 141.3196 | 188.4764 | 141.3196 | +6.095042 | 0 | 0 |
| delayed | menu | 0.04879016 | 0.00000 | 141.3196 | 188.4764 | 141.3196 | +6.095042 | 0 | 0 |
| prompt | allocator | 0.04879016 | -1.33e-15 | 29.4728 | 40.9837 | 29.4728 | +7.738157 | 0 | 0 |
| prompt | menu | 0.04879016 | -1.33e-15 | 29.4728 | 40.9837 | 29.4728 | +7.738157 | 0 | 0 |

[Min/max fixed-set charges at every size 0 through N](size_envelopes.csv.gz) · [Every actual fixed set, class, schedule union, intersection and difference](same_set_budgets.csv.gz) · [Annual and whole-window budgets](budget_totals.csv.gz)

## Equal-budget shifts

The A-busy plan picks the highest direct A probabilities. The exclusive plan chooses one direction based on the larger exactly-one-direction probability. The quota is floor(N/10) distinct hours per month. Unknown labels preserve both possibilities at an eligible physical timestamp. The loss guarantee on a fixed set does not guarantee more hits across different selections.

| Clock | Plan | Quota | Observed allocator / menu shifts | Observed hits | Allocator-only hours | Opposite direction on shared hours | Hit gain | Sharp range |
|---|---|---|---|---|---|---|---|---|
| delayed | a | 1746 | 1746 / 1746 | 1691 / 1691 | 0 | 0 | 0 | [0, 0] |
| delayed | exclusive | 1746 | 1746 / 1746 | 195 / 195 | 0 | 0 | 0 | [0, 0] |
| prompt | a | 1746 | 1746 / 1746 | 1707 / 1707 | 0 | 0 | 0 | [0, 0] |
| prompt | exclusive | 1746 | 1745 / 1745 | 230 / 230 | 0 | 0 | 0 | [0, 0] |

[Every assigned hour, probability, original tie key and direction](schedules.csv.gz) · [All shift comparisons](shift_comparisons.csv.gz) · [Budget-edge ties](schedule_ties.csv.gz)

## Strong controls and operating cost

The lowest delayed audit loss was 1,473.3629 nats for base. In the table, a positive candidate-valued gain means the allocator has lower cross entropy under the grown model than the named alternative. The raw domain_direct forecast may exceed the registered risk budget. Ranks use unrounded absolute measured losses on the same valid audit hours.

| Policy | Delayed audit loss | Rank | Valued gain vs policy | Brier | Prompt audit loss | Rank | Valued gain vs policy | Brier |
|---|---|---|---|---|---|---|---|---|
| base | 1,473.36291 | 1 | +595.418673 | 0.09357 | 1,402.83469 | 15 | +567.416016 | 0.09100 |
| root | 1,495.93061 | 2 | +537.554086 | 0.09497 | 1,527.63321 | 18 | +384.251105 | 0.10025 |
| month | 1,500.66544 | 3 | +696.072429 | 0.09498 | 1,478.35320 | 17 | +790.643657 | 0.09429 |
| unguarded | 1,539.86654 | 4 | +670.604965 | 0.09776 | 1,377.77001 | 6 | +553.952052 | 0.08831 |
| immediate | 1,541.00167 | 5 | +368.319054 | 0.09808 | 1,376.75347 | 5 | +356.535073 | 0.08928 |
| guarded | 1,542.62634 | 6 | +685.412929 | 0.09780 | 1,380.89277 | 10 | +543.549405 | 0.08824 |
| global | 1,594.99144 | 7 | +82.862484 | 0.10126 | 1,395.22409 | 11 | -2.291230 | 0.09017 |
| bank | 1,606.25159 | 8 | +93.489529 | 0.10163 | 1,372.17724 | 1 | +3.550023 | 0.08899 |
| uniform | 1,608.94235 | 9 | +76.713408 | 0.10180 | 1,373.15379 | 2 | +3.014165 | 0.08904 |
| hourly_common | 1,611.08563 | 10 | +61.313181 | 0.10197 | 1,376.71957 | 3 | +1.309776 | 0.08923 |
| subset_common | 1,611.08943 | 11 | +61.298326 | 0.10197 | 1,376.73090 | 4 | +1.304032 | 0.08923 |
| allocator | 1,612.34663 | 12 | 0.000000 | 0.10225 | 1,379.91540 | 7 | 0.000000 | 0.08944 |
| menu | 1,612.34663 | 12 | 0.000000 | 0.10225 | 1,379.91540 | 7 | 0.000000 | 0.08944 |
| casewise | 1,612.34663 | 12 | 0.000000 | 0.10225 | 1,379.91540 | 7 | 0.000000 | 0.08944 |
| domain_staged | 1,616.85821 | 15 | +33.851026 | 0.10202 | 1,395.22409 | 11 | -2.291230 | 0.09017 |
| staged | 1,616.85821 | 15 | +33.851026 | 0.10202 | 1,395.22409 | 11 | -2.291230 | 0.09017 |
| pooled | 1,687.13904 | 17 | +793.182796 | 0.10817 | 1,644.12168 | 20 | +1,085.557960 | 0.10643 |
| domain_direct | 1,706.56562 | 18 | -65.909012 | 0.10777 | 1,395.22409 | 11 | -2.291230 | 0.09017 |
| direct | 1,706.56562 | 18 | -65.909012 | 0.10777 | 1,415.24842 | 16 | +180.845507 | 0.09083 |
| fixed_pair | 1,991.45266 | 20 | +903.083611 | 0.12124 | 1,577.42559 | 19 | +562.262474 | 0.09837 |
| fixed_stump | 2,008.55058 | 21 | +673.158769 | 0.12294 | 1,645.90813 | 21 | +524.819573 | 0.10433 |
| domain_fixed_pair | 2,069.53743 | 22 | +1,090.426776 | 0.12384 | 1,653.09651 | 22 | +645.391086 | 0.10291 |
| band | 2,109.05923 | 23 | +1,017.796792 | 0.12585 | 1,664.55492 | 23 | +559.254378 | 0.10404 |
| rolling | 3,420.16971 | 24 | +7,197.959449 | 0.26120 | 3,305.20155 | 24 | +7,413.555324 | 0.24944 |

[Absolute prices, competition ranks and calibration](policy_scores.csv.gz) · [Complete scored groups, joint prices, all calibration bins and all 276 pairs](score_groups.json.gz)

The two standalone estimates add the newly measured issue-only algorithm to one copy of the original calendar, updating bank and growth learner. The menu’s incremental measurement runs both original options. Both rules retain zero bytes between issues. Earlier policies retain their original measurement scopes. The peak allocation sum is a component upper estimate; retrospective score and schedule processing are measured separately.

| Clock | Policy | Full issue µs / hour | Release µs / hour | Increment µs / hour | Peak MB or component upper estimate |
|---|---|---|---|---|---|
| delayed | allocator | 71.173 | 0.668 | 50.206 | 3.070 |
| delayed | menu | 60.410 | 0.668 | 39.442 | 3.183 |
| delayed | casewise | 26.687 | 0.668 | 5.720 | 3.089 |
| delayed | subset_common | 29.192 | 0.668 | 8.225 | 3.102 |
| delayed | domain_direct | 20.967 | 0.668 | 20.407 | 2.838 |
| delayed | bank | 1.337 | 0.595 | 0.000 | 2.664 |
| prompt | allocator | 75.464 | 0.638 | 24.757 | 3.150 |
| prompt | menu | 60.135 | 0.638 | 9.428 | 3.263 |
| prompt | casewise | 51.949 | 0.638 | 1.242 | 3.169 |
| prompt | subset_common | 52.516 | 0.638 | 1.809 | 3.182 |
| prompt | domain_direct | 50.707 | 0.638 | 50.123 | 2.922 |
| prompt | bank | 0.567 | 0.485 | 0.000 | 2.611 |

[All standalone prices and their scopes](costs.csv) · [Native incremental timing](incremental_costs.json) · [Component estimates](allocation_costs.json) · [Ranking work](ranking_costs.csv) · [Solver and assessment work](work_counts.csv.gz) · [Separate archive sizes](storage.csv) · [Issuance receipt](allocation_receipt.json)
