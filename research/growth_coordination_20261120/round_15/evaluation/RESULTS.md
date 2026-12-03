# Testing removals and additions separately on the Burke-Gilman Trail

On the registered delayed clock, the separate test with deletion fallback lost 115.096 nats against the standard joint gate over 33,464 settled direction-hours. On the prompt clock it lost 84.119 nats against the standard joint gate. Lower cumulative natural-log loss is better. [Registration](PROTOCOL.md) · [Official outcomes](results.json)

Across all completions of the missing directional labels, delayed separate-minus-joint loss lies between +62.433 and +128.433 nats. Its sign favors the standard gate throughout. Prompt bounds span -244.712 to +499.288 nats, so either gate could have lower full-panel loss. The seasonal calendar tied the two warm-selected controls for the lowest observed loss on both clocks.

The City counter north of NE 70th Street supplied direction-specific bicycle counts. The event was at least 25 recorded bicycle passages in the target direction in one hour. Models warmed on January 2017 through December 2022. The January 2023 through December 2024 holdout contained 35,080 issued direction-hours, 9,139 settled busy cases, 24,325 settled cases below 25, and 1,616 missing labels. Each local month was issued in full before outcomes or label availability were used. Pedestrian counts enter source quality checks. Each forecast uses calendar, direction and feedback from earlier releases. The delayed clock releases a month’s observations two month-starts later, and the prompt clock releases them one month-start later. [Source rules](source/PROTOCOL.md)

## Loss by policy, direction and period

North and south are paired observations from the same counter and release month. The pooled contrast sums their losses. Both directions share an issue and a release, so they do not provide independent replications. Negative signed differences favor the separate gate with fallback. Fixed controls select once at the warm cut, immediate mutates without a fresh test, and the fixed 50:50 probability mixture serves and updates both gated constituent paths.

| Policy | Delayed loss | Per 1,000 valid | Separate Δ | Prompt loss | Per 1,000 valid | Separate Δ |
| --- | --- | --- | --- | --- | --- | --- |
| Separate tests with fallback | 9,752.385 | 291.429 | +0.000 | 9,724.267 | 290.589 | +0.000 |
| Standard joint gate | 9,637.289 | 287.990 | +115.096 | 9,640.148 | 288.075 | +84.119 |
| Stricter joint gate | 9,637.289 | 287.990 | +115.096 | 9,640.148 | 288.075 | +84.119 |
| Separate tests without fallback | 9,554.251 | 285.508 | +198.134 | 9,633.328 | 287.871 | +90.939 |
| Immediate mutable two | 10,087.525 | 301.444 | -335.140 | 9,693.759 | 289.677 | +30.508 |
| 50:50 mixture | 10,066.453 | 300.814 | -314.068 | 9,748.457 | 291.312 | -24.190 |
| Protected two | 10,066.453 | 300.814 | -314.068 | 9,748.457 | 291.312 | -24.190 |
| Mutable one | 10,066.453 | 300.814 | -314.068 | 9,748.457 | 291.312 | -24.190 |
| Up to two fixed warm terms | 9,366.391 | 279.895 | +385.994 | 9,348.267 | 279.353 | +376.000 |
| Fixed warm anchor | 9,366.391 | 279.895 | +385.994 | 9,348.267 | 279.353 | +376.000 |
| Seasonal calendar | 9,366.391 | 279.895 | +385.994 | 9,348.267 | 279.353 | +376.000 |
| Quarter-smoothed calendar | 9,604.780 | 287.018 | +147.605 | 9,558.559 | 285.637 | +165.708 |
| Pooled 144-cell calendar | 12,452.811 | 372.126 | -2,700.426 | 12,348.457 | 369.007 | -2,624.189 |

| Stratum | Valid | Missing | ≥25 | Delayed Δ joint | Δ stricter joint | Δ no fallback | Prompt Δ joint | Δ stricter joint | Δ no fallback |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| All target hours | 33464 | 1616 | 9139 | +115.096 | +115.096 | +198.134 | +84.119 | +84.119 | +90.939 |
| Northbound | 16732 | 808 | 4537 | +78.985 | +78.985 | +124.594 | +54.617 | +54.617 | +66.111 |
| Southbound | 16732 | 808 | 4602 | +36.111 | +36.111 | +73.540 | +29.502 | +29.502 | +24.828 |
| 2023 | 17516 | 0 | 4751 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 |
| 2024 | 15948 | 1616 | 4388 | +115.096 | +115.096 | +198.134 | +84.119 | +84.119 | +90.939 |

| Month | Valid | Missing | Delayed Δ joint | North | South | Prompt Δ joint | North | South |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2023-01 | 1488 | 0 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 |
| 2023-02 | 1344 | 0 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 |
| 2023-03 | 1486 | 0 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 |
| 2023-04 | 1440 | 0 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 |
| 2023-05 | 1488 | 0 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 |
| 2023-06 | 1440 | 0 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 |
| 2023-07 | 1488 | 0 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 |
| 2023-08 | 1488 | 0 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 |
| 2023-09 | 1440 | 0 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 |
| 2023-10 | 1488 | 0 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 |
| 2023-11 | 1438 | 0 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 |
| 2023-12 | 1488 | 0 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 |
| 2024-01 | 1488 | 0 | +0.000 | +0.000 | +0.000 | -27.970 | -13.728 | -14.242 |
| 2024-02 | 1392 | 0 | +0.000 | +0.000 | +0.000 | -7.086 | -3.135 | -3.951 |
| 2024-03 | 1486 | 0 | +0.000 | +0.000 | +0.000 | +11.349 | +4.243 | +7.106 |
| 2024-04 | 1440 | 0 | +12.070 | +6.542 | +5.529 | +12.078 | +6.537 | +5.541 |
| 2024-05 | 1488 | 0 | +20.935 | +13.832 | +7.104 | +20.856 | +13.783 | +7.073 |
| 2024-06 | 1440 | 0 | +14.467 | +13.029 | +1.437 | +14.283 | +12.928 | +1.355 |
| 2024-07 | 1488 | 0 | +29.923 | +24.686 | +5.236 | +0.000 | +0.000 | +0.000 |
| 2024-08 | 1488 | 0 | +33.246 | +22.051 | +11.195 | +0.000 | +0.000 | +0.000 |
| 2024-09 | 1440 | 0 | +0.000 | +0.000 | +0.000 | +22.028 | +12.646 | +9.382 |
| 2024-10 | 1488 | 0 | -0.488 | -4.494 | +4.005 | +38.582 | +21.344 | +17.238 |
| 2024-11 | 1310 | 128 | +4.943 | +3.339 | +1.604 | +0.000 | +0.000 | +0.000 |
| 2024-12 | 0 | 1488 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 |

The primary gates tied throughout 2023 under both release schedules. The aggregate adverse differences arose in 2024 and were larger northbound. The stricter joint gate issued the same probabilities as the standard gate on every target. The two individual mixture constituents also issued the same probabilities as their mixture throughout, while the mixture maintained and priced both independent learners.

The underlying tables retain all 13 policies and all 78 pairwise comparisons for the whole holdout, each year and month, and their direction-specific strata. Undefined valid-case rates are blank. [Policy scores](scores.csv) · [All paired losses](contrasts.csv)

## What would have changed in service

On the delayed clock, the lowest observed loss was 9,366.391 nats (up to two fixed warm terms, fixed warm anchor, seasonal calendar). The separate gate lost 385.994 nats against the lowest-loss standalone calendar (seasonal calendar). It differed from the standard joint gate on 7,524 settled predictions and recorded lower, equal and higher loss in 1, 17 and 6 months, respectively. A month with zero valid directional outcomes contributes zero loss to both models. Its measured head-plus-base issue cost was 4.632 µs per intended direction-hour, against 4.667 µs for the standard gate and 0.007 µs for the standalone seasonal calendar.

On the prompt clock, the lowest observed loss was 9,348.267 nats (up to two fixed warm terms, fixed warm anchor, seasonal calendar). The separate gate lost 376.000 nats against the lowest-loss standalone calendar (seasonal calendar). It differed from the standard joint gate on 11,662 settled predictions and recorded lower, equal and higher loss in 2, 16 and 6 months, respectively. A month with zero valid directional outcomes contributes zero loss to both models. Its measured head-plus-base issue cost was 9.117 µs per intended direction-hour, against 9.125 µs for the standard gate and 0.007 µs for the standalone seasonal calendar.

The warm anchor search selected the empty state. The fixed second-term search also retained empty, reproducing the seasonal calendar. Disabling the deletion fallback saved 198.134 nats against the separate gate on delayed release and 90.939 on prompt release. Immediate edits and the two-path mixture were worse than the separate gate on delayed release. On prompt release, immediate edits had lower loss while the mixture remained worse.

A threshold decision and a probability forecast answer different operational questions. The illustrative alert costs rely on settled counts and the chosen thresholds. Actual intervention costs and original issue-date data vintages are unavailable. Both clocks reuse this site and the same two-year holdout.

## Decisions at the three thresholds

An alert is an issued probability at least t. The illustrative cost weights each false alarm by t and each miss by (1−t). The switch directions below are for separate-with-fallback compared with the standard joint gate. Counts of missed busy cases and false alarms require a known directional outcome.

| Clock | t | Issued alerts | Valid alerts | Missing alerts | False alarms | Misses | Valid switches | On y=0 / 1 | Off y=0 / 1 | Missing on / off | Cost Δ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | 0.20 | 16089 | 15644 | 445 | 6763 | 258 | 383 | 166 / 29 | 144 / 44 | 24 / 8 | +16.40 |
| delayed | 0.50 | 8445 | 8352 | 93 | 1874 | 2661 | 703 | 99 / 206 | 135 / 263 | 0 / 0 | +10.50 |
| delayed | 0.80 | 1558 | 1558 | 0 | 147 | 7728 | 538 | 16 / 136 | 36 / 350 | 0 / 0 | +26.80 |
| prompt | 0.20 | 14879 | 14550 | 329 | 5795 | 384 | 728 | 222 / 32 | 401 / 73 | 8 / 128 | -3.00 |
| prompt | 0.50 | 8462 | 8341 | 121 | 1944 | 2742 | 845 | 237 / 167 | 204 / 237 | 8 / 20 | +51.50 |
| prompt | 0.80 | 1988 | 1988 | 0 | 223 | 7374 | 538 | 53 / 205 | 58 / 222 | 0 / 30 | -0.60 |

The separate gate’s illustrative alert cost was higher at all three thresholds on delayed release. The prompt gate saved 3.0 cost units at 0.20 and 0.6 at 0.80, while adding 51.5 at 0.50. December 2024 alert choices are observable even though none of its outcomes settled.

Action receipts preserve every threshold, arm and policy pair by direction and time period, including issued decisions on missing labels. Monetary or intervention costs were unobserved. [All threshold decisions](decisions.csv) · [All paired switches](action_switches.csv)

## Missing-label bounds on separate minus joint

On each unsettled direction-hour the two issued policies share the same unknown label. For each possible label, subtract joint loss from separate loss. An unrestricted full-panel lower bound adds the smaller difference to the accepted-label total, and the upper bound adds the larger difference. The endpoints are sharp over all completions allowed by this assumption. North and south remain separate target labels issued and released as a pair. No missing label is used to train a policy.

| Clock | Period | Direction | Issued | Missing | Accepted Δ | Full lower Δ | Full upper Δ | Ordering |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | 2023–2024 | both | 35080 | 1616 | +115.096 | +62.433 | +128.433 | Joint lower for every completion |
| delayed | 2023 | both | 17516 | 0 | +0.000 | +0.000 | +0.000 | Exact tie |
| delayed | 2024 | both | 17564 | 1616 | +115.096 | +62.433 | +128.433 | Joint lower for every completion |
| delayed | 2023–2024 | north | 17540 | 808 | +78.985 | +53.387 | +86.387 | Joint lower for every completion |
| delayed | 2023–2024 | south | 17540 | 808 | +36.111 | +9.047 | +42.047 | Joint lower for every completion |
| prompt | 2023–2024 | both | 35080 | 1616 | +84.119 | -244.712 | +499.288 | Either could be lower |
| prompt | 2023 | both | 17516 | 0 | +0.000 | +0.000 | +0.000 | Exact tie |
| prompt | 2024 | both | 17564 | 1616 | +84.119 | -244.712 | +499.288 | Either could be lower |
| prompt | 2023–2024 | north | 17540 | 808 | +54.617 | -107.524 | +264.476 | Either could be lower |
| prompt | 2023–2024 | south | 17540 | 808 | +29.502 | -137.188 | +234.812 | Either could be lower |

The bound ledger covers direction-by-month and direction-by-year strata as well as both directions together. Its witness gives the minimizing and maximizing choices for every missing label. [All bounds](bounds.csv) · [Missing-hour witnesses](bounds_witness.csv.gz)

## What the gates actually installed

The search dictionary contains 95 pairs across hour, day type and direction, four signed offsets per pair and one empty state. The seasonal base smooths the same month’s labels toward the pooled probability for its hour, day type and direction, with 32 pseudo-observations. Each nomination freezes the incumbent S, the proposed one-edit state T and their intersection K. A replacement on the same physical pair with a different signed offset removes the whole pair from K. All three gains use losses on the same original valid rows. The ordinary joint gate requires a gain of ln 10 for T. The stricter joint gate uses ln 20 for replacements. Both separate gates require replacement gains of at least ln 20 for T versus S and ln 10 for T versus K. If that fails, only the fallback policy can install K, when removing the displaced term gains at least ln 20. Insertions and deletions retain ln 10 for every tested gate.

| Clock | Policy | Initial anchor | Reviews | Replacements proposed | Keep S | Approve T | Approve K | Passed at end | Edits later served | Fallback deletions served | Months with two terms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Separate tests with fallback | empty | 11 | 5 | 6 | 4 | 1 | 0 | 5 | 1 | 10 |
| delayed | Standard joint gate | empty | 12 | 8 | 8 | 4 | 0 | 0 | 4 | 0 | 15 |
| delayed | Stricter joint gate | empty | 12 | 8 | 8 | 4 | 0 | 0 | 4 | 0 | 15 |
| delayed | Separate tests without fallback | empty | 12 | 8 | 10 | 2 | 0 | 0 | 2 | 0 | 15 |
| delayed | Protected two | empty | 11 | 7 | 4 | 7 | 0 | 0 | 7 | 0 | 0 |
| delayed | Mutable one | empty | 11 | 7 | 4 | 7 | 0 | 0 | 7 | 0 | 0 |
| delayed | Immediate mutable two | empty | 0 | 0 | 0 | 0 | 0 | 0 | 17 | 0 | 22 |
| prompt | Separate tests with fallback | empty | 21 | 11 | 11 | 7 | 3 | 0 | 10 | 3 | 13 |
| prompt | Standard joint gate | empty | 22 | 20 | 14 | 8 | 0 | 0 | 8 | 0 | 22 |
| prompt | Stricter joint gate | empty | 22 | 20 | 14 | 8 | 0 | 0 | 8 | 0 | 22 |
| prompt | Separate tests without fallback | empty | 19 | 17 | 14 | 5 | 0 | 0 | 5 | 0 | 22 |
| prompt | Protected two | empty | 18 | 15 | 8 | 10 | 0 | 0 | 10 | 0 | 0 |
| prompt | Mutable one | empty | 18 | 15 | 8 | 10 | 0 | 0 | 10 | 0 | 0 |
| prompt | Immediate mutable two | empty | 0 | 0 | 0 | 0 | 0 | 0 | 18 | 0 | 23 |

On the delayed clock, the separate gate tested 5 replacements. Applying the standard and stricter joint thresholds to those same frozen comparisons would approve T on 2 and 2, respectively. The incremental test rejected 1 of the stricter joint approvals. Fallback approvals of K numbered 1. This comparison isolates the test on a common nomination. The operational baselines rerank their own subsequent histories as their states diverge.

On the prompt clock, the separate gate tested 11 replacements. Applying the standard and stricter joint thresholds to those same frozen comparisons would approve T on 5 and 5, respectively. The incremental test rejected 2 of the stricter joint approvals. Fallback approvals of K numbered 3. This comparison isolates the test on a common nomination. The operational baselines rerank their own subsequent histories as their states diverge.

| Clock | Test month | S | K | T | Valid | S to T gain | S to K gain | K to T gain | Choice | Reason | First service |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | 2023-10 | [7,102] | [102] | [102,106] | 1488 | -121.13 | -51.83 | -69.30 | S | retain | — |
| delayed | 2023-12 | [7,102] | [102] | [66,102] | 1488 | -28.64 | -47.35 | +18.70 | S | retain | — |
| delayed | 2024-02 | [7,102] | [7] | [7,150] | 1392 | +18.08 | +25.39 | -7.30 | K | fallback | 2024-04 |
| delayed | 2024-09 | [7,150] | [7] | [7,102] | 1440 | +11.18 | -22.71 | +33.89 | T | incremental | 2024-11 |
| delayed | 2024-11 | [7,102] | [102] | [66,102] | 1310 | -26.91 | -42.48 | +15.58 | S | retain | — |
| prompt | 2023-03 | [7,11] | [11] | [8,11] | 1486 | -32.30 | +1.63 | -33.93 | S | retain | — |
| prompt | 2023-06 | [7,11] | [7] | [7,166] | 1440 | +120.66 | +107.21 | +13.44 | T | incremental | 2023-07 |
| prompt | 2023-07 | [7,166] | [7] | [7,102] | 1488 | +64.06 | -19.23 | +83.29 | T | incremental | 2023-08 |
| prompt | 2023-08 | [7,102] | [102] | [102,106] | 1488 | -14.61 | -6.70 | -7.91 | S | retain | — |
| prompt | 2023-09 | [7,102] | [102] | [102,106] | 1440 | -41.63 | -17.63 | -24.00 | S | retain | — |
| prompt | 2023-10 | [7,102] | [102] | [102,106] | 1488 | -121.42 | -51.94 | -69.49 | S | retain | — |
| prompt | 2023-11 | [7,102] | [102] | [66,102] | 1438 | -26.09 | -51.91 | +25.82 | S | retain | — |
| prompt | 2023-12 | [7,102] | [7] | [7,118] | 1488 | +4.97 | +12.76 | -7.79 | K | fallback | 2024-01 |
| prompt | 2024-07 | [7,150] | [7] | [7,118] | 1488 | +28.64 | -29.74 | +58.38 | T | incremental | 2024-08 |
| prompt | 2024-08 | [7,118] | [118] | [66,118] | 1488 | +18.52 | +20.99 | -2.47 | K | fallback | 2024-09 |
| prompt | 2024-11 | [66,118] | [66] | [66,102] | 1310 | -5.55 | +13.97 | -19.51 | K | fallback | 2024-12 |

| Clock | Gate | First service | Effective edit | Reason | Old IDs | Installed IDs | Valid before next edit | New − old until next | New − old through end |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Separate tests with fallback | 2023-04 | insert | direct | [] | [7] | 8784 | +246.46 | +300.75 |
| delayed | Standard joint gate | 2023-04 | insert | direct | [] | [7] | 8784 | +246.46 | +300.75 |
| delayed | Separate tests with fallback | 2023-10 | insert | direct | [7] | [7,102] | 8780 | +96.71 | -112.89 |
| delayed | Standard joint gate | 2023-10 | insert | direct | [7] | [7,102] | 8780 | +96.71 | -112.89 |
| delayed | Separate tests with fallback | 2024-04 | delete | fallback | [7,102] | [7] | 7344 | +196.19 | +209.60 |
| delayed | Standard joint gate | 2024-04 | replace_pair | joint | [7,102] | [7,150] | 8784 | +96.73 | +83.18 |
| delayed | Separate tests with fallback | 2024-09 | insert | direct | [7] | [7,150] | 2928 | -21.10 | -15.78 |
| delayed | Standard joint gate | 2024-10 | replace_pair | joint | [7,150] | [7,118] | 2798 | -0.14 | -0.14 |
| delayed | Separate tests with fallback | 2024-11 | replace_pair | incremental | [7,150] | [7,102] | 1310 | +4.32 | +4.32 |
| prompt | Separate tests with fallback | 2023-02 | insert | direct | [] | [7] | 1344 | -36.96 | +246.81 |
| prompt | Standard joint gate | 2023-02 | insert | direct | [] | [7] | 1344 | -36.96 | +246.81 |
| prompt | Separate tests with fallback | 2023-03 | insert | direct | [7] | [7,11] | 5854 | +216.25 | +642.69 |
| prompt | Standard joint gate | 2023-03 | insert | direct | [7] | [7,11] | 5854 | +216.25 | +642.69 |
| prompt | Separate tests with fallback | 2023-07 | replace_pair | incremental | [7,11] | [7,166] | 1488 | -117.66 | -527.84 |
| prompt | Standard joint gate | 2023-07 | replace_pair | joint | [7,11] | [7,166] | 1488 | -117.66 | -527.84 |
| prompt | Separate tests with fallback | 2023-08 | replace_pair | incremental | [7,166] | [7,102] | 7342 | -25.92 | -97.94 |
| prompt | Standard joint gate | 2023-08 | replace_pair | joint | [7,166] | [7,102] | 7342 | -25.92 | -97.94 |
| prompt | Separate tests with fallback | 2024-01 | delete | fallback | [7,102] | [7] | 8734 | +0.90 | +147.10 |
| prompt | Standard joint gate | 2024-01 | replace_pair | joint | [7,102] | [7,118] | 1488 | -6.85 | -25.15 |
| prompt | Standard joint gate | 2024-02 | replace_pair | joint | [7,118] | [7,150] | 8734 | +34.29 | +70.64 |
| prompt | Separate tests with fallback | 2024-07 | insert | direct | [7] | [7,150] | 1488 | -29.74 | -78.11 |
| prompt | Separate tests with fallback | 2024-08 | replace_pair | incremental | [7,150] | [7,118] | 1488 | -22.34 | -36.35 |
| prompt | Standard joint gate | 2024-08 | replace_pair | joint | [7,150] | [7,118] | 1488 | -22.34 | -36.35 |
| prompt | Separate tests with fallback | 2024-09 | delete | fallback | [7,118] | [118] | 2928 | +53.37 | +91.93 |
| prompt | Standard joint gate | 2024-09 | replace_pair | joint | [7,118] | [66,118] | 4238 | +19.03 | +19.03 |
| prompt | Separate tests with fallback | 2024-11 | insert | direct | [118] | [66,118] | 1310 | -12.29 | -12.29 |
| prompt | Separate tests with fallback | 2024-12 | delete | fallback | [66,118] | [66] | 0 | +0.00 | +0.00 |

| Clock | Separate edits vs anchor | Joint edits vs anchor | Difference of edit sums | Observed separate − joint |
| --- | --- | --- | --- | --- |
| delayed | +385.994 | +270.898 | +115.096 | +115.096 |
| prompt | +376.000 | +291.881 | +84.119 | +84.119 |

**Delayed fallback outcomes.** The deletion first served in 2024-04 had gained 25.39 nats on its validation block, while adding the proposed term to K had gained -7.30. Against keeping the old state, the deletion lost 196.189 nats over its next 7,344 valid direction-hours.

**Prompt fallback outcomes.** The deletion first served in 2024-01 had gained 12.76 nats on its validation block, while adding the proposed term to K had gained -7.79. Against keeping the old state, the deletion lost 0.904 nats over its next 8,734 valid direction-hours. The deletion first served in 2024-09 had gained 20.99 nats on its validation block, while adding the proposed term to K had gained -2.47. Against keeping the old state, the deletion lost 53.374 nats over its next 2,928 valid direction-hours. The 2024-12 fallback had zero valid later direction-hours before the horizon.

Each prospective validation gain is positive when the challenger is better. The later service columns use the opposite sign and compare the effective new state with its predecessor at the original future calendar probabilities. Summing the full-suffix differences across a policy’s sequence of edits recovers its realized difference against the fixed warm anchor. A terminal qualification has no later service. The station records do not identify a true interaction, an interaction’s retirement date or a causal effect. [Issued states and nominations](service.csv) · [Every validation and branch](reviews.csv) · [Effective edits and later exposure](edits.csv) · [Interaction dictionary](domain.json)

## What the measured counts cover

| Period | Direction | Issued | Settled | Busy | Explicit zeros | Missing | Both missing hours | Only this direction valid | Longest zero run h | Longest missing run h |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| warm | north | 52572 | 41138 | 10523 | 11238 | 11434 | 11434 | 0 | 70 | 8757 |
| warm | south | 52572 | 41138 | 11979 | 9783 | 11434 | 11434 | 0 | 50 | 8757 |
| deployment | north | 17540 | 16732 | 4537 | 4528 | 808 | 808 | 0 | 15 | 744 |
| deployment | south | 17540 | 16732 | 4602 | 3311 | 808 | 808 | 0 | 12 | 744 |

Both directional bike counts were missing in the same 808 physical hours. Of these, 744 lacked a source row and 64 had unusable bicycle-channel values. The following months contained no valid directional outcomes: 2024-12. The holdout contained 0 hours with all five numeric channels, restricting the all-component consistency check. The two directions were scored wherever their own bicycle counts were valid.

The source rule preserves directly observed nonnegative bicycle counts independently by direction. Exact repeated records collapse. An hour with conflicting records, a non-hourly sibling or a mismatch between a complete numeric total and its four components contributes neither label. The replay excludes ambiguous and nonexistent Seattle wall hours and retains forecasts for all other hours, including source gaps. An explicit zero supplies a valid below-threshold case. Its status as a sensor reading leaves actual traffic uncertain during long zero runs. The City archive provides retrospective observations, while the experiments impose one- and two-month release schedules. [Source documentation](source/README.md) · [Coverage and run lengths](source/coverage.json) · [Reason for each direction-hour](source/direction_reasons.csv.gz)

## Work and retained memory

| Clock | Policy | Warm s | First scored head issue s | All issue µs/direction-hour | Later head issue µs/direction-hour | Release µs/direction-hour | Peak numeric bound B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Separate tests with fallback | 0.114 | 0.0073 | 4.632 | 4.604 | 0.131 | 388,232 |
| delayed | Standard joint gate | 0.114 | 0.0074 | 4.667 | 4.647 | 0.134 | 388,232 |
| delayed | Stricter joint gate | 0.114 | 0.0074 | 4.677 | 4.652 | 0.132 | 388,232 |
| delayed | Separate tests without fallback | 0.114 | 0.0073 | 4.661 | 4.638 | 0.132 | 388,232 |
| delayed | Immediate mutable two | 0.115 | 0.0075 | 8.848 | 9.007 | 0.111 | 352,520 |
| delayed | 50:50 mixture | 0.223 | 0.0149 | 5.775 | 5.579 | 0.187 | 743,396 |
| delayed | Protected two | 0.115 | 0.0074 | 2.872 | 2.773 | 0.132 | 388,162 |
| delayed | Mutable one | 0.114 | 0.0073 | 2.866 | 2.767 | 0.133 | 388,162 |
| delayed | Up to two fixed warm terms | 0.115 | 0.1018 | 2.952 | 0.038 | 0.105 | 3,825,760 |
| delayed | Fixed warm anchor | 0.115 | 0.0004 | 0.062 | 0.043 | 0.105 | 141,656 |
| delayed | Seasonal calendar | 0.008 | 0.0000 | 0.007 | 0.032 | 0.089 | 32,928 |
| delayed | Quarter-smoothed calendar | 0.008 | — | 0.007 | — | 0.088 | 14,496 |
| delayed | Pooled 144-cell calendar | 0.005 | — | 0.004 | — | 0.046 | 5,280 |
| prompt | Separate tests with fallback | 0.116 | 0.0076 | 9.117 | 9.288 | 0.151 | 334,616 |
| prompt | Standard joint gate | 0.117 | 0.0076 | 9.125 | 9.295 | 0.159 | 334,616 |
| prompt | Stricter joint gate | 0.117 | 0.0076 | 9.148 | 9.319 | 0.157 | 334,616 |
| prompt | Separate tests without fallback | 0.117 | 0.0077 | 9.190 | 9.360 | 0.149 | 334,616 |
| prompt | Immediate mutable two | 0.117 | 0.0075 | 9.112 | 9.285 | 0.113 | 298,952 |
| prompt | 50:50 mixture | 0.228 | 0.0151 | 9.919 | 9.901 | 0.230 | 637,792 |
| prompt | Protected two | 0.117 | 0.0077 | 4.959 | 4.940 | 0.150 | 334,616 |
| prompt | Mutable one | 0.117 | 0.0076 | 4.951 | 4.936 | 0.148 | 334,616 |
| prompt | Up to two fixed warm terms | 0.118 | 0.1049 | 3.035 | 0.040 | 0.107 | 3,825,760 |
| prompt | Fixed warm anchor | 0.117 | 0.0005 | 0.060 | 0.042 | 0.106 | 88,088 |
| prompt | Seasonal calendar | 0.009 | 0.0001 | 0.007 | 0.045 | 0.089 | 31,440 |
| prompt | Quarter-smoothed calendar | 0.009 | — | 0.007 | — | 0.088 | 13,008 |
| prompt | Pooled 144-cell calendar | 0.005 | — | 0.004 | — | 0.047 | 3,792 |

The timing columns use three native replays. Warm time covers construction, warm issues and release of their labels. January 2023 head issue includes warm commissioning and any required archive reread. All-issue time includes that first issue. Release time includes terminal settlement. The head uses precomputed signs and the common seasonal probability. Head-plus-calendar totals add independently measured components, as do the peak retained numeric byte bounds. Each standalone calendar matched all issued warm and scored probabilities. Peak Python-traced call allocations come from separate untimed replays. Source parsing, building calendar panels, audit export and process-wide memory are outside the per-arm measurements.

| Clock | Policy | Searches | Neighbors summed | History valid rows reread | Neighbor × valid rows | Decision K forecasts (rows) | Decision K valid rows scored | Decision K buffer bytes written | Audit-only K forecast rows | Audit-only K valid rows scored | Mixture sums |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Separate tests with fallback | 13 | 9,069 | 75,770 | 52,875,786 | 7,246 | 7,118 | 57,968 | 0 | 0 | 0 |
| delayed | Standard joint gate | 13 | 9,057 | 75,914 | 52,914,546 | 0 | 0 | 0 | 11,712 | 10,224 | 0 |
| delayed | Stricter joint gate | 13 | 9,057 | 75,914 | 52,914,546 | 0 | 0 | 0 | 11,712 | 10,224 | 0 |
| delayed | Separate tests without fallback | 13 | 9,057 | 75,914 | 52,914,546 | 11,712 | 10,224 | 93,696 | 0 | 0 | 0 |
| delayed | Protected two | 14 | 5,334 | 81,626 | 31,099,506 | 0 | 0 | 0 | 10,128 | 10,128 | 0 |
| delayed | Mutable one | 14 | 5,334 | 81,626 | 31,099,506 | 0 | 0 | 0 | 10,128 | 10,128 | 0 |
| delayed | Immediate mutable two | 24 | 17,332 | 140,220 | 101,291,092 | 0 | 0 | 0 | 0 | 0 | 0 |
| delayed | 50:50 mixture | 28 | 10,668 | 163,252 | 62,199,012 | 0 | 0 | 0 | 20,256 | 20,256 | 35,080 |
| delayed | Up to two fixed warm terms | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | Separate tests with fallback | 24 | 17,740 | 140,142 | 103,601,502 | 16,170 | 16,042 | 129,360 | 0 | 0 | 0 |
| prompt | Standard joint gate | 24 | 17,704 | 140,142 | 103,391,446 | 0 | 0 | 0 | 29,320 | 27,704 | 0 |
| prompt | Stricter joint gate | 24 | 17,704 | 140,142 | 103,391,446 | 0 | 0 | 0 | 29,320 | 27,704 | 0 |
| prompt | Separate tests without fallback | 24 | 17,704 | 140,142 | 103,391,446 | 24,954 | 23,466 | 199,632 | 0 | 0 | 0 |
| prompt | Protected two | 24 | 9,144 | 140,142 | 53,394,102 | 0 | 0 | 0 | 22,024 | 20,408 | 0 |
| prompt | Mutable one | 24 | 9,144 | 140,142 | 53,394,102 | 0 | 0 | 0 | 22,024 | 20,408 | 0 |
| prompt | Immediate mutable two | 24 | 17,704 | 140,142 | 103,391,446 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | 50:50 mixture | 48 | 18,288 | 280,284 | 106,788,204 | 0 | 0 | 0 | 44,048 | 40,816 | 35,080 |
| prompt | Up to two fixed warm terms | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| Clock | Policy | Valid warm rows reread at cut | Warm payload bytes reread | Commission subset of first issue s | Cut tracked bytes above call entry | Cut temporary bytes above both endpoints |
| --- | --- | --- | --- | --- | --- | --- |
| delayed | Separate tests with fallback | 0 | 0 | 0.0003 | 2,136,736 | 1,954,936 |
| delayed | Standard joint gate | 0 | 0 | 0.0004 | 2,136,736 | 1,954,936 |
| delayed | 50:50 mixture | 0 | 0 | 0.0008 | 2,318,808 | 1,943,840 |
| delayed | Up to two fixed warm terms | 80788 | 3,731,616 | 0.1017 | 620,675 | 620,675 |
| prompt | Separate tests with fallback | 0 | 0 | 0.0004 | 2,136,720 | 1,918,648 |
| prompt | Standard joint gate | 0 | 0 | 0.0004 | 2,136,720 | 1,918,648 |
| prompt | 50:50 mixture | 0 | 0 | 0.0008 | 2,355,008 | 1,907,672 |
| prompt | Up to two fixed warm terms | 82276 | 3,785,184 | 0.1048 | 620,675 | 620,675 |

A replacement can require an extra issued K forecast, a retained logit array and its future loss. For insertion and deletion, K aliases an existing forecast. The standard and stricter joint gates record analogous audit-only K work for replacements. Their measured physical timings and retained memory include this audit work. The mixture maintains and prices two complete learner paths, plus one addition and one multiplication per direction-hour. Its paths share the base calendar. [All 26 cost records](costs.csv) · [Native work and checkpoints](work.json) · [Native timing](timing.json) · [Native allocation traces](allocations.json) · [Standalone calendar benchmark](base_costs.json)

The run’s original compressed and plain numerical audit files totalled 11,582,312 bytes on disk and 122,224,978 bytes when decoded. These totals cover both clocks and all policies and are separate from operating memory. [Audit storage inventory](audit_storage.json) · [Historical neighbor losses](neighbor_losses.csv.gz) · [Warm commissioning](commission.json)

## Reproduction

The postprocessor reads the original numerical receipts, writes the tables and generates this report. From this directory run `python3 make_report.py`. Reproduce the independent base benchmark with `python3 base_costs.py --directory .`. [Registered evaluation](PROTOCOL.md) · [Execution receipt](execution_receipt.json) · [Independent verifier](verify.py) · [Source verification](source/source_verification.json) · [Issued directional probabilities](panels.csv.gz) · [Monthly chronology](issues.jsonl.gz)
