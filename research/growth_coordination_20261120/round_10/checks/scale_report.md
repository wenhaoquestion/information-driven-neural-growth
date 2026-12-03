# The frozen smaller step removed 91.1% of the dense model’s excess loss on Seattle

On 17,516 held-forward Fremont Bridge hours in 2021–2022, applying Round 8’s prescribed rate to the full 990-interaction head reduced cumulative log loss from **7,940.235 to 2,933.659 nats**. It removed **5,006.576 nats**, or 91.1% of the original gap above the main-effects head. The normalized model still lost 488.283 nats to main effects, 492.653 to compressed nomination, and 511.578 to the fixed four-bit additive model. The 14 registered Round 10 outcomes were known before this secondary comparison. The earlier prescription fixes the rate from the first 2017 warm row through the last 2022 update. [Frozen Round 8 rule](../../round_08/checks/scale_protocol.md) · [Registered Seattle comparison](../evaluation/RESULTS.md) · [Transfer receipt](scale_results.json)

## Complete comparison

All losses use the same 17,516 hours, including 6,092 positives. The last column subtracts each comparator’s loss from the normalized full head’s loss. Stable logit arithmetic preserves the penalty on rounded endpoint probabilities. [Forecast ledger](../evaluation/ledgers/seattle.csv.gz) · [Normalized forecasts in matching row order](scale_forecasts.npz)

| Model | Total loss, nats | Normalized full minus model, nats |
|---|---:|---:|
| Normalized full 990 pairs | 2,933.659 | 0.000 |
| Original full 990 pairs | 7,940.235 | −5,006.576 |
| Main effects | 2,445.376 | +488.283 |
| Warm-selected four pairs | 2,456.324 | +477.335 |
| Lexicographic 64 | 2,443.967 | +489.692 |
| Lexicographic early rejection | 2,443.893 | +489.766 |
| Fixed permutation | 2,444.070 | +489.589 |
| Compressed nomination | 2,441.007 | +492.653 |
| Exact nomination | 2,439.527 | +494.132 |
| Rank-one factorization machine | 2,450.002 | +483.657 |
| FTRL | 2,447.462 | +486.198 |
| Calendar/lag table | 2,549.350 | +384.309 |
| Full one-feature bank with sharing | 2,433.824 | +499.835 |
| Fixed four-bit additive | 2,422.081 | +511.578 |
| Dense common-clock search | 2,442.486 | +491.173 |

| Model | Correct at ≥99% confidence | Wrong at ≥99% confidence | Rounded to zero / one | Maximum absolute logit |
|---|---:|---:|---:|---:|
| Main effects | 11,573 | 17 | 0 / 0 | 16.426 |
| Original full | 15,178 | 630 | 0 / 1,433 | 154.843 |
| Normalized full | 13,009 | 64 | 0 / 0 | 34.940 |

## Prediction, update and resource use

There are 11 warm-defined routes. On each, the model starts with zero weights and accumulator \(A=1\). The signed design \(x\) has 1,036 coordinates comprising the intercept, 45 signed predicates and all 990 distinct pair products. Before observing \(y\) the head issues \(\eta=\operatorname{logit}(p_{\rm FTRL})+w^\top x\) and \(p=\sigma(\eta)\). Afterward it sets \(r=y-p\), updates \(A\leftarrow A+r^2\) and adds \(0.2\sqrt{46/1036}\,r x/\sqrt A\) to \(w\). The fixed multiplier is 0.04214335. This matches the Euclidean step length of the 46-coordinate main head at a given residual and accumulator. At those same values, the immediate change to the fitted logit on an identical design row is still about 4.75 times the main head’s. [Original step derivation](../../round_08/checks/scale_protocol.md)

The native full head computed and updated **34,705,440 pair terms** across 35,056 warm rows and **17,340,840** across deployment. It retained **265,496 numeric bytes** for 11,396 coefficients, 11 accumulators and route-specific pair indices. The retained-byte count excludes temporary arrays and Python objects. Across three byte-identical scaled passes, the median warm fit took 0.827 seconds and deployment forecast plus update took 34.01 μs per hour (19.71 μs forecast and 14.30 μs update). Timing includes feature validation, pair construction, ticket handling and accounting. Data reconstruction, the shared router, the FTRL baseline and scoring run outside this timer. [Work and timing](scale_results.json)

The replay used route IDs and pre-label baseline probabilities from the two released ledgers. The pinned source reader supplied the 45 feature bits, which the ledgers omit. Every row matched in timestamp, label and warm/deployment membership. Using the original scalar rate, the native head reproduced every recorded full-model deployment logit and probability bit for bit. Independent scoring matched all 14 published totals exactly at binary64 precision. This comparison measures the effect of one fixed rate on the dated archive under immediate post-hour feedback. It leaves the best attainable dense-model fit and prospective performance open. [Replay](scale_transfer.py) · [Warm ledger](../evaluation/ledgers/seattle_warm.csv.gz) · [Source coverage](../evaluation/source/coverage.json)
