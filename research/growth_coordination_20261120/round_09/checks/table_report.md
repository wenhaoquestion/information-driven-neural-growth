# A fixed calendar-and-lag table sets a stronger Beijing baseline

The table earned 6,901.35 nats on Beijing PM2.5. That is 114.15 nats below the best previously registered comparator on those same 39,724 hours. On the newly pinned Fremont Bridge stream the table earned 2,690.27 nats, 249.34 above raw fixed-duration interaction search and 55.41 above FTRL alone. This exploratory control was specified after the round-nine study design and frozen before reading any round-nine public forecast scores. [Frozen model and protocol](table_lock.json) · [Seattle source registration](../evaluation/new_source/PROTOCOL.md)

| Stream | Scored hours | Table loss, nats | Table minus FTRL | Table minus raw 64-visit search | Table minus filtered early search | Table minus supervised fixed four pairs |
|---|---:|---:|---:|---:|---:|---:|
| **Seattle Fremont Bridge** | **17,540** | **2,690.27** | **+55.41** | **+249.34** | **+248.96** | **+237.50** |
| I-94 | 23,084 | 1,854.03 | −13.54 | −10.98 | −11.30 | +10.64 |
| Beijing | 39,724 | 6,901.35 | −181.75 | −360.63 | −361.78 | −404.78 |
| Jersey City | 17,516 | 2,541.73 | +246.26 | +239.36 | +240.52 | +220.88 |
| Italian CO | 4,414 | 1,305.24 | +13.17 | −11.92 | −12.64 | −40.90 |

Differences sum paired one-step natural log losses, with negative values favoring the table. On Italian CO, the earlier full one-feature bank with periodic sharing beat the table by 37.78 nats. On Jersey City, that bank beat it by 275.46. The table was below all 18 registered Beijing reference losses. All registered controls, monthly totals and decisions at probability 0.5 are preserved. [All comparisons and costs](table_results.json) · [Issued probabilities](table_forecasts.npz)

**Forecast rule.** The table decodes hour, Monday–Friday indicator, prior-hour bucket and quarter of year from the existing 45 predicates. A missing prior hour has its own bucket. Two context trees place lag first or hour and workday first, then share their most specific cells. At every node a Beta(½,½) stop expert pools the labels observed in that cell. A Bayesian mixture weights stopping against splitting according to each choice's likelihood so far. A second mixture combines the two tree orders. Both orders and every stop/split decision start at equal prior mass. After each label the counts and mixture weights update. The predictor uses one chronological warm pass, and runs directly from the declared input bits without FTRL or learned routing. All five replays assume immediate feedback and the registered prior-hour observations. [Model](table_model.py) · [Pre-scoring rationale](table_protocol.md)

| Stream | Warm hours | Warm training time, s | Deployment forecast / update, µs | Occupied count cells at cut / end | Occupied numeric bytes at end |
|---|---:|---:|---:|---:|---:|
| Seattle Fremont Bridge | 17,516 | 0.106 | 4.52 / 1.76 | 1,185 / 1,360 | 14,864 |
| I-94 | 17,491 | 0.107 | 4.55 / 1.74 | 1,247 / 1,416 | 15,424 |
| Beijing | 2,033 | 0.012 | 4.50 / 1.72 | 1,002 / 2,349 | 24,584 |
| Jersey City | 17,540 | 0.107 | 4.53 / 1.71 | 1,612 / 1,892 | 20,144 |
| Italian CO | 3,257 | 0.020 | 4.50 / 1.72 | 1,106 / 1,687 | 18,592 |

The fixed layout allocates **25,520 numeric bytes** per stream for 2,458 pairs of 32-bit outcome counts and 732 double-precision posterior log odds. Each prediction reads seven count cells and computes eight probability mixtures. After observing the outcome the model increments seven counts and updates eight log odds. Binary search of the ordered input predicates took 11.55–11.67 bit reads per scored hour on average. The serving times are median phase means from three byte-identical passes. They include feature decoding, arithmetic and ticket handling. Source I/O, upstream predicate creation and output accounting are outside the timer. The occupied-byte count covers reached cells and their mixture odds. The allocated number covers every slot. [Warm and deployment timing](table_timing.json) · [Allocation and read counts](table_results.json)

Independent categorical-tree marginalization using log-beta functions reproduced all five total losses within 1.60 × 10⁻¹¹ nats and every one of the 146 monthly losses within 3.45 × 10⁻¹¹ nats. It recovered 40 held prefix probabilities from before/after evidence ratios and independently decoded all four categories. [Verification receipt](table_verification.json)

```sh
.venv/bin/python -B research/growth_coordination_20261120/round_09/checks/table_study.py
.venv/bin/python -B research/growth_coordination_20261120/round_09/checks/table_verify.py
```
