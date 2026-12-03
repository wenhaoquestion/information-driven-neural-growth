# Decisions from the archived round-nine forecasts

On the new Fremont Bridge series, early rejection in the filtered dictionary changed **one, seven and five decisions out of 17,540 hours** at the 0.20, 0.50 and 0.80 thresholds. At 0.50 the seven changes produced one fewer missed hour with at least 100 passages and the same false-alarm count. At each of the other thresholds the early policy produced one extra false alarm and the same number of misses. [Complete decision changes](utility_results.json)

The thresholds correspond to false-positive versus false-negative cost ratios of 1:4, 1:1 and 4:1. For each threshold t, a false positive costs t and a false negative costs 1−t. The unit is illustrative. The study assigns no monetary value or agency-specific threshold. At every threshold on each of the five streams, filtered early incurred lower weighted error than both constant actions. [Protocol frozen before score inspection](utility_protocol.md)

### Fremont Bridge

Costs below are weighted errors per 1,000 retained deployment hours. “Added” and “removed” count how often filtered early changed the decision of filtered 64. In each pair of counts the event occurred first and did not occur second. The unrounded comparison charges the change in false alarms and misses at that row's costs.

| Threshold | Filtered early FP / FN | Filtered early cost | Always act | Never act | Added, event / no event | Removed, event / no event | Early − 64 cost |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.20 | 1,149 / 202 | 22.31 | 124.79 | 300.84 | 0 / 1 | 0 / 0 | +0.011 |
| 0.50 | 500 / 546 | 29.82 | 311.97 | 188.03 | 2 / 2 | 1 / 2 | −0.029 |
| 0.80 | 204 / 1,055 | 21.33 | 499.16 | 75.21 | 2 / 1 | 2 / 0 | +0.046 |

Main effects alone had the lowest log loss of the fixed predictors on Fremont. Filtered early changed 1, 7 and 6 of its decisions across the three thresholds. Their mean Brier scores were 0.043262 for filtered early and 0.043257 for main. All ten reliability bins had at least 100 hours. In the [0.10, 0.20) bin, filtered early’s mean forecast was 0.147 and the observed fraction was 0.206 (597 hours). Main gave the same rounded rates (598 hours). [All policies, thresholds and reliability bins](utility_results.json)

### Four reused deployments

Each entry gives **number of changed decisions / change in weighted error per 1,000 hours** for filtered early against the named comparator. A positive difference means filtered early incurred greater error. The strongest fixed comparator is the fixed-architecture forecast with the lowest deployment log loss on that stream, identified retrospectively. The shared bank serves every one-feature expert and periodically shares posterior mass.

| Stream | Comparator | At 0.20 | At 0.50 | At 0.80 |
|---|---|---:|---:|---:|
| I-94 traffic | Filtered 64 | 6 / −0.026 | 6 / −0.043 | 3 / −0.061 |
| I-94 traffic | Supervised fixed four pairs | 141 / +0.286 | 127 / +0.368 | 141 / +0.121 |
| Beijing PM2.5 | Filtered 64 | 80 / −0.010 | 4 / −0.025 | 109 / −0.025 |
| Beijing PM2.5 | Full shared bank | 1,255 / +0.644 | 269 / +1.271 | 1,352 / +0.060 |
| Jersey City trips | Filtered 64 | 5 / −0.011 | 4 / −0.057 | 1 / −0.046 |
| Jersey City trips | Full shared bank | 364 / −0.400 | 307 / +0.371 | 329 / +0.365 |
| Italian CO | Filtered 64 | 3 / +0.045 | 10 / +0.227 | 3 / +0.045 |
| Italian CO | Full shared bank | 229 / +2.220 | 229 / +0.113 | 247 / +4.395 |

Across the five streams, filtered early incurred less weighted error than the fixed log-loss winner at two of the 15 stream–threshold combinations, Fremont at 0.50 and Jersey City at 0.20. If the fixed comparator is instead chosen by *realized decision cost* separately for each threshold, only Fremont at 0.50 favors filtered early. Both comparisons use hindsight. The repeated thresholds on a stream reuse the same hours. [Full fixed candidate sets and costs](utility_results.json)

The audit read all 102,278 issued forecasts per common policy, checked ledger hashes, matched timestamps and labels to the registered Fremont source reader or the preceding archive for each reused series, and reproduced every reported 0.50 action count and every issued arm’s log loss. Direction-by-label changes include raw early, raw 64, supervised fixed four, each prior control and the two constant actions. Model fitting was outside this audit. [Independent scoring script](utility_score.py)
