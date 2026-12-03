# Fremont Bridge original tree decisions and service

On the delayed clock both policies served the same tree until May 2016. That month the guarded policy took a parent refit and the unguarded policy took the split. The refit saved 0.24 nats on the 192 held A readings in its first month. Across all eight issues from May through December, the guarded path lost 2.76 nats on withheld readings. The first three issues contributed −3.56 nats and the later five contributed +0.80. Both prefix orders agree because there was one effective disagreement on this clock. [Observed field outcomes](RESULTS.md) · [Independent switch paths on delayed feedback](switches/delayed/switches.csv) · [Independent switch paths on prompt feedback](switches/prompt/switches.csv)

## Which edits reached service?

| Clock | Original policy | Closed reviews | Installed edits | Splits / parent refits / ordinary refits / merges | Months serving distinct leaf outputs | Terminal qualified without service |
|---|---|---:|---:|---:|---:|---:|
| delayed | guarded | 10 | 4 | 2 / 1 / 1 / 0 | 22/24 | 0 |
| delayed | unguarded | 10 | 4 | 3 / 0 / 1 / 0 | 22/24 | 1 |
| delayed | root | 12 | 2 | 0 / 0 / 2 / 0 | 0/24 | 0 |
| delayed | immediate | 0 | 23 | 8 / 0 / 10 / 5 | 24/24 | 0 |
| prompt | guarded | 17 | 8 | 3 / 2 / 3 / 0 | 23/24 | 1 |
| prompt | unguarded | 19 | 10 | 5 / 0 / 3 / 2 | 23/24 | 1 |
| prompt | root | 17 | 11 | 0 / 0 / 11 / 0 | 0/24 | 1 |
| prompt | immediate | 0 | 22 | 8 / 0 / 9 / 5 | 24/24 | 0 |

The immediate policy edits at issue time. Each reported root edit is a change of coefficient in a single leaf. Months with distinct leaf outputs count actual served trees with at least two different offsets. The full ledger records the active tree, exact issue span and available A counts for each interval. Its fixed-coefficient suffix comparison uses the original changing calendar base. Each native path's suffix gains telescope to its total released-A gain over its starting tree. [Served-tree intervals](state_runs.csv) · [Reviews and after-install service](review_service.csv) · [Reconstructed totals](mechanism.json)

## Disagreements with a later issue to serve

Every row below is a closure where the two fixed rules pick different trees on that original history. G selects the previously fitted unsplit parent (P); U selects the proposed split (T). Confirmation uses only A readings released by the clock. The first-service gain is T’s loss minus P’s loss on the withheld dates in the issue that next receives the decision. Positive values favor P. The two prefix orders can share an event, so their rows must be read separately. [All original closures and no-op issues](switch_opportunities.csv) · [Held, released and all-valid first-service scores](issued_shadow_prices.csv)

| Clock | Native prefix | Effective issue | Nomination | Confirmation T vs incumbent | Confirmation T vs P | Confirmation P vs incumbent | Held A | First-service G gain | First 3 issues | Later issues | Entire suffix |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| delayed | guarded | 2016-05 | 2015-12 | +3.85 | -19.58 | +23.43 | 192 | +0.24 | -3.56 | +0.80 | -2.76 |
| delayed | unguarded | 2016-05 | 2015-12 | +3.85 | -19.58 | +23.43 | 192 | +0.24 | -3.56 | +0.80 | -2.76 |
| prompt | guarded | 2015-08 | 2015-05 | +3.03 | -3.72 | +6.75 | 96 | +0.00 | -0.26 | +9.96 | +9.71 |
| prompt | guarded | 2016-03 | 2015-12 | +4.10 | -1.46 | +5.56 | 120 | +0.24 | -1.16 | -11.67 | -12.83 |
| prompt | unguarded | 2015-08 | 2015-05 | +3.03 | -3.72 | +6.75 | 96 | +0.00 | -0.26 | +0.90 | +0.65 |
| prompt | unguarded | 2016-02 | 2016-01 | +5.91 | +0.19 | +5.72 | 240 | -1.95 | -1.43 | -2.34 | -3.77 |

The December 2015 split beat its current incumbent by 3.85 nats in delayed confirmation, but the parent beat the incumbent by 23.43. On released A the split had beaten that parent by 7.52 nats in the fitting window, then lost to it by 19.58 during confirmation. At first service the parent beat the split by 1.36 nats on released A and 0.24 on held A. Other confirmations served poorly: the split accepted for October 2015 lost 3.65 nats to its parent on the first 168 held readings, despite a 6.99-nat confirmation gain. On prompt feedback, both rules’ August 2015 choices produced the same held loss on 96 readings; the later field forecasts still diverged. [Fitted, confirmation and served comparisons](split_parent.csv) · [All original follow-up and retired shadows](stage_service.csv)

The independent switch program reissued both continuations after each intervention. Joining the native closures to those saved paths verified all 96 ordinary decisions across the two clocks and two prefix orders. For every changed transition, both the held-A and all-valid-A first-horizon gains matched direct prices from the original served I/P/T probabilities with zero observed difference. Continuing policies can later make different searches, edits and forecasts. The first-three and later columns use those entire independently generated paths. [Reconciliation receipt](service_reconciliation.json) · [Original service analysis seal](../service_analysis_lock.json)

## Search and follow-up work

| Clock | Policy | Rankings | Candidates scored | Eligible A split locations | Shadow hours issued | Shadow panels used / retired | Operational parent loss rows | Extra next-issue diagnostic loss rows |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| delayed | guarded | 10 | 39,079 | 320 | 16,820 | 15 / 8 | 6,983 | 6,814 |
| delayed | unguarded | 11 | 27,126 | 220 | 16,100 | 14 / 8 | 4,367 | 3,646 |
| prompt | guarded | 17 | 42,986 | 349 | 17,540 | 24 / 0 | 9,499 | 11,079 |
| prompt | unguarded | 19 | 28,092 | 224 | 17,540 | 24 / 0 | 4,676 | 6,977 |

The parent forecast can be needed operationally on either native path because both can install a fallback. The next-issue diagnostic compares the candidate, parent, incumbent and actually served tree after the choice. Scored B never releases, so complete scored joint evidence contributes zero to these decisions. Retired panels remain auditable at their original probabilities and have zero influence on a closed review. [Search support and ranking work](fit_support.csv) · [Native costs and separate timing](costs.csv) · [Source coverage and date masks](../source/CENSUS.md)
