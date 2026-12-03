# What the two mixtures cost

Both deployment leaves opened a new split on all 120 streams. The local and state-sharing global mixtures each made **9,152.775 calibrator visits** and **4,352.775 gate visits** per seed on average, with identical counts in the mixed and both homogeneous conditions. The local predictor retained two gate odds, while the global predictor retained one. This added eight bytes of numeric payload to the local model compared with a state-sharing global implementation.

| Per 4,800 scored rows, mean across 40 seeds in each condition | Calibrator forecast/update pairs | Gate forecast/update pairs | Candidate-side updates | Final counted bytes |
|---|---:|---:|---:|---:|
| Frozen routing | 4,800 | 0 | 0 | 1,008 |
| Hard growth | 4,800 | 0 | 9,600 | 2,000 |
| Local retained parents | 9,152.775 | 4,352.775 | 9,600 | 2,096 |
| Global, separate hard and frozen components | 9,600 | 4,800 | 9,600 | 3,016 |
| Global, sharing coincident states | 9,152.775 | 4,352.775 | 9,600 | 2,088 |

The frozen copy keeps its inactive search buffers. The global rows give the logical costs of evaluating each deployment predictor in isolation. The study reuses hard and frozen predictions for the global score while checking the local backbone independently. The runner verifies each frozen prediction against the local model's corresponding parent or coincident hard forecast. Thus sharing eliminates 447.225 redundant forecast/update pairs and gate operations per seed versus two separate global components. All three conditions had the same event times within each seed. [Scored runs](results.json) · [Machine-readable cost summary](cost_results.json)

Each growing strategy made 48,000 candidate shadow score additions and 158,400 null-grid score additions per stream. Only 447.225 visits per seed required the more expensive candidate likelihood reduction, on average. Both trained deployment leaves already had a varying eligible bit. After its split the two bits were constant on each child's route. The counter audit independently recovered every post-split visit from the event's route-local ordinal and final route visit count. It verified the eligible-reduction counts in all 120 streams. These are operation and storage counts. No wall-clock measurement was made for this round. [Cost audit and aggregation](cost.py)

## Accounting rules

A calibrator visit includes one five-offset forecast and its update after the label. A gate visit combines two pre-label probabilities and updates their relative log odds afterward. A candidate-side update advances the five shadow weights and one side count for a single candidate. This gives the following counts for any fixed post-cut stream.

| Implementation | Calibrator visits | Gate visits | Growing-tree searches |
|---|---:|---:|---:|
| Frozen routing | N | 0 | 0 |
| Hard growth | N | 0 | One search pass |
| Local retained parents | N + M | M | One search pass |
| Global hard/frozen, separate components | 2N | N | One search pass |
| Global hard/frozen, sharing coincident states | N + U | U | One search pass |

Here N counts scored rows. M sums the number of post-cut gates on each routed path, measured **before the label update**. U counts the rows encountering at least one such gate. Before a deployment leaf first splits, its hard and frozen predictions use identical states. On those visits a global mixture can predict and update the shared calibrator once, leaving its gate odds untouched since the log-likelihood difference is zero. When that deployment leaf first splits, the implementation can retain its five calibration weights to supply the frozen component on later visits. A deeper split under the same deployment leaf still needs just this one frozen calibrator for the global alternative. This state-sharing count is achievable even if further splits appear in other deployment leaves.

If B rows enter the hard tree's search below its leaf cap, each growing strategy pays JB candidate-side updates and 33B updates to the shared null-grid entries. Each candidate-side update changes five log weights, so the total candidate shadow score additions are 5JB. All these costs accrue on the single routed hard leaf. The likelihood-reduction step executes separately whenever a candidate meets the minimum counts. A search opportunity is counted even if no feature qualifies or the row ends without a promotion. Frozen-only routing still updates its five served weights on every row.

**Storage.** Let J be the number of candidate bits, L the final hard width, C the width at deployment, G the number of new promotions, and F the number of distinct deployment leaves that later split. The hard tree owns L × (304 + 96J) bytes in leaf arrays and an 8J-byte candidate index on this runtime. The 304 bytes comprise the five served float64 weights and the 33-value null grid. The 96J bytes hold two five-weight candidate shadows and two int64 side counts for each candidate. The local model adds 48G bytes for retained parent weights and local log odds. A full global hard/frozen pair adds C × (304 + 96J) + 8J + 8 bytes, including the frozen copy's dormant search buffers, index and one global log odds. A shared implementation needs 40F + 8 extra bytes of numeric payload. These counts exclude object headers, address maps, routing tuples, events, scalar bookkeeping and temporaries. [Leaf storage and update](../../../continuation_20261120/application/shared_offset/branch.py) · [Local gate implementation](../../reversible/reversible.py)
