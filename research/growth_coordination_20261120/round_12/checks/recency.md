# Forgetting changed the estimated rates but cost forecast accuracy

With two months of publication delay, giving historical counts a two-year half-life **added 126.67 nats** to Seattle's fixed seasonal calendar over all 8,758 eligible 2025 hours. Discounting improved loss in four of twelve months. At the 0.50 alert threshold it produced 20 more false alarms and 28 more misses. Both policies used exactly the same calendar features, available blocks, event threshold and output rows. The half-life was specified after the source was pinned and before the lead examined the 2025 model losses. [Protocol](recency_protocol.md) · [Monthly losses and all alert thresholds](recency.json)

| Count policy | Delayed loss | Prompt loss |
|---|---:|---:|
| Lifetime counts | 2,276.93 | 2,272.77 |
| Two-year half-life | 2,403.61 | 2,389.90 |
| Lifetime rates at discounted count totals | 2,458.12 | 2,456.61 |

The last comparison separates two effects. Reducing totals while retaining the old event rates increases shrinkage toward the pooled prior, costing 181.19 nats on the delayed clock. Within those reduced totals, updating the estimated rates toward recent observations recovered 54.51 nats. That partial recovery leaves discounting behind the lifetime control and every registered correction policy under both release scenarios. The linear decomposition follows this particular ordering of changes. It does not determine a best decay rate. [Verified policy losses](recency.json)

Each fixed seasonal policy can keep 1,872 count values (14,976 numeric bytes) and compute 72 probabilities per monthly issue. The literal discounting implementation scales all 1,872 values at each release. Calendar generation, timestamp alignment and scoring cost extra. The joint in-memory comparison over both clocks took approximately 0.004 s on this run, including the independent direct-sum check and excluding file reading. Both lifetime paths matched every published 2025 base probability exactly, and direct age-weighted sums agreed with the recursive discounted probabilities within 8 × 10⁻¹⁶. [Reproduction script](recency.py) · [Source coverage](../evaluation/source/coverage.json)
