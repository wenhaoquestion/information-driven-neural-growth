# Thomas Street Overpass original tree decisions and service

On the delayed clock the two policies issued identical forecasts throughout the transfer window. Each installed the same two parent refits and served a single leaf in every scored month. They chose different trees when the December 2025 review closed during terminal processing. Neither choice could reach another issue. On the prompt clock the first live disagreement came in June 2024. The guarded parent beat the proposed split by 7.07 nats on the 120 withheld readings in that first issue. [Observed field outcomes](RESULTS.md) · [Independent switch paths on delayed feedback](switches/delayed/switches.csv) · [Independent switch paths on prompt feedback](switches/prompt/switches.csv)

## Which edits reached service?

| Clock | Original policy | Closed reviews | Installed edits | Splits / parent refits / ordinary refits / merges | Months serving distinct leaf outputs | Terminal qualified without service |
|---|---|---:|---:|---:|---:|---:|
| delayed | guarded | 12 | 2 | 0 / 2 / 0 / 0 | 0/24 | 1 |
| delayed | unguarded | 12 | 2 | 0 / 2 / 0 / 0 | 0/24 | 1 |
| delayed | root | 12 | 4 | 0 / 0 / 4 / 0 | 0/24 | 1 |
| delayed | immediate | 0 | 24 | 11 / 0 / 5 / 8 | 24/24 | 0 |
| prompt | guarded | 18 | 14 | 3 / 8 / 1 / 2 | 22/24 | 0 |
| prompt | unguarded | 18 | 14 | 6 / 3 / 2 / 3 | 22/24 | 1 |
| prompt | root | 17 | 7 | 0 / 0 / 7 / 0 | 0/24 | 1 |
| prompt | immediate | 0 | 24 | 8 / 0 / 11 / 5 | 24/24 | 0 |

The immediate policy edits at issue time. Each reported root edit is a change of coefficient in a single leaf. Months with distinct leaf outputs count actual served trees with at least two different offsets. The full ledger records the active tree, exact issue span and available A counts for each interval. Its fixed-coefficient suffix comparison uses the original changing calendar base. Each native path's suffix gains telescope to its total released-A gain over its starting tree. [Served-tree intervals](state_runs.csv) · [Reviews and after-install service](review_service.csv) · [Reconstructed totals](mechanism.json)

## Disagreements with a later issue to serve

Every row below is a closure where the two fixed rules pick different trees on that original history. G selects the previously fitted unsplit parent (P); U selects the proposed split (T). Confirmation uses only A readings released by the clock. The first-service gain is T’s loss minus P’s loss on the withheld dates in the issue that next receives the decision. Positive values favor P. The two prefix orders can share an event, so their rows must be read separately. [All original closures and no-op issues](switch_opportunities.csv) · [Held, released and all-valid first-service scores](issued_shadow_prices.csv)

| Clock | Native prefix | Effective issue | Nomination | Confirmation T vs incumbent | Confirmation T vs P | Confirmation P vs incumbent | Held A | First-service G gain | First 3 issues | Later issues | Entire suffix |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| prompt | guarded | 2024-06 | 2024-05 | +14.43 | -18.96 | +33.39 | 120 | +7.07 | +3.59 | +32.11 | +35.70 |
| prompt | guarded | 2024-07 | 2024-06 | +17.37 | -5.25 | +22.62 | 144 | +2.76 | +3.22 | -31.86 | -28.63 |
| prompt | guarded | 2025-08 | 2025-07 | +3.79 | +0.10 | +3.69 | 240 | -7.46 | -11.37 | +0.00 | -11.37 |
| prompt | guarded | 2025-11 | 2025-10 | +5.05 | -0.01 | +5.06 | 215 | +8.91 | +20.10 | +0.00 | +20.10 |
| prompt | unguarded | 2024-06 | 2024-05 | +14.43 | -18.96 | +33.39 | 120 | +7.07 | +7.07 | +0.00 | +7.07 |
| prompt | unguarded | 2025-08 | 2025-07 | +3.79 | +0.10 | +3.69 | 240 | -7.46 | -11.37 | +17.70 | +6.33 |
| prompt | unguarded | 2025-12 | 2025-11 | +7.08 | -0.50 | +7.58 | 168 | +2.40 | +2.40 | +0.00 | +2.40 |

The shared delayed parent refit for May 2024 saved 4.33 nats over the incumbent on 168 held readings. The shared September 2024 refit lost 0.52 on another 168 readings. The terminal December 2025 split passed the whole-proposal barrier (+48.20) and lost to its refitted parent (−19.20). On prompt feedback the parent won the first held issue in June 2024. In August 2025 it lost 7.46 nats to the alternative split on 240 held readings. These first-issue effects can change sign across later histories. [Fitted, confirmation and served comparisons](split_parent.csv) · [All original follow-up and retired shadows](stage_service.csv)

The independent switch program reissued both continuations after each intervention. Joining the native closures to those saved paths verified all 96 ordinary decisions across the two clocks and two prefix orders. For every changed transition, both the held-A and all-valid-A first-horizon gains matched direct prices from the original served I/P/T probabilities with zero observed difference. Continuing policies can later make different searches, edits and forecasts. The first-three and later columns use those entire independently generated paths. [Reconciliation receipt](service_reconciliation.json) · [Original service analysis seal](../service_analysis_lock.json)

## Search and follow-up work

| Clock | Policy | Rankings | Candidates scored | Eligible A split locations | Shadow hours issued | Shadow panels used / retired | Operational parent loss rows | Extra next-issue diagnostic loss rows |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| delayed | guarded | 12 | 37,884 | 312 | 17,540 | 13 / 11 | 7,271 | 9,575 |
| delayed | unguarded | 12 | 37,884 | 312 | 17,540 | 13 / 11 | 7,271 | 9,575 |
| prompt | guarded | 18 | 48,904 | 399 | 17,540 | 24 / 0 | 11,279 | 14,880 |
| prompt | unguarded | 18 | 41,242 | 335 | 17,540 | 24 / 0 | 9,599 | 12,672 |

The parent forecast can be needed operationally on either native path because both can install a fallback. The next-issue diagnostic compares the candidate, parent, incumbent and actually served tree after the choice. Scored B never releases, so complete scored joint evidence contributes zero to these decisions. Retired panels remain auditable at their original probabilities and have zero influence on a closed review. [Search support and ranking work](fit_support.csv) · [Native costs and separate timing](costs.csv) · [Source coverage and date masks](../source/CENSUS.md)
