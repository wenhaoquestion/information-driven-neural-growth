# Sensitivity of directional coverage to tied forecasts

Across 1,746 shifts, the separate gate covers **3.44 more events in expectation** than the standard joint gate on the delayed clock after averaging over tied schedules. Missing labels cancel in that contrast. On the prompt clock, the sharp range is **[-13.50, 6.50] events**. All between-gate differences in inclusion probabilities occur in 2024. An event is a direction-hour with at least 25 reported bicycle passages.

Each month, hours tied at the probability cutoff share the remaining shifts equally in expectation. An eligible direction tie splits that hour’s selection probability equally. Every realized schedule uses the full monthly budget. [Registered tie rule](allocation_ties_protocol.md) · [Calculation and sharp bounds](allocation_ties_method.md)

## Separate gate minus standard joint gate

| Release clock | Window | Shifts | Months with different inclusion weights | Expected known-hit difference | Sharp expected-hit difference | Deterministic paired bounds |
|---|---|---:|---:|---:|---:|---:|
| Delayed | 2023 | 872 | 0/12 | 0.00 | 0.00 | 0.00 |
| Delayed | 2024 | 874 | 6/12 | 3.44 | 3.44 | 5.00 |
| Delayed | combined | 1,746 | 6/24 | 3.44 | 3.44 | 5.00 |
| Prompt | 2023 | 872 | 0/12 | 0.00 | 0.00 | 0.00 |
| Prompt | 2024 | 874 | 9/12 | -3.50 | [-13.50, 6.50] | [-13.00, 7.00] |
| Prompt | combined | 1,746 | 9/24 | -3.50 | [-13.50, 6.50] | [-13.00, 7.00] |

Expected differences average over tie-breaking, conditional on the realized label panel. Unknown labels vary over all binary completions. Shared inclusion mass cancels in the paired interval. Bounds for deterministic shifts use the registered hash tie rule. [Deterministic analysis](allocation.json) · [Exact rational results, including all pairwise contrasts](allocation_ties.json)

## Coverage across all 24 issues

Expected coverage bounds vary the missing labels and average over tied optimal schedules. Attainable hit ranges allow both a favorable or unfavorable optimal schedule and a completion of missing labels. They describe how far outcomes could range if the ties were resolved with outcome knowledge.

| Arm | Delayed expected hits | Delayed attainable hits | Prompt expected hits | Prompt attainable hits |
|---|---:|---:|---:|---:|
| separate | [1,256.51, 1,332.23] | 1,228–1,374 | [1,240.54, 1,314.54] | 1,225–1,337 |
| joint | [1,253.08, 1,328.79] | 1,224–1,364 | [1,244.04, 1,318.04] | 1,221–1,339 |
| base | [1,246.55, 1,322.27] | 1,219–1,354 | [1,245.95, 1,321.67] | 1,217–1,352 |
| anchor | [1,246.55, 1,322.27] | 1,219–1,354 | [1,245.95, 1,321.67] | 1,217–1,352 |
| fixed | [1,246.55, 1,322.27] | 1,219–1,354 | [1,245.95, 1,321.67] | 1,217–1,352 |
| immediate | [1,215.47, 1,289.47] | 1,192–1,322 | [1,200.13, 1,274.13] | 1,177–1,299 |
| mixture | [1,226.75, 1,302.46] | 1,200–1,348 | [1,219.39, 1,296.39] | 1,198–1,326 |
| protected two | [1,226.75, 1,302.46] | 1,200–1,348 | [1,219.39, 1,296.39] | 1,198–1,326 |
| mutable one | [1,226.75, 1,302.46] | 1,200–1,348 | [1,219.39, 1,296.39] | 1,198–1,326 |
| strict | [1,253.08, 1,328.79] | 1,224–1,364 | [1,244.04, 1,318.04] | 1,221–1,339 |
| no fallback | [1,252.52, 1,328.24] | 1,224–1,364 | [1,247.01, 1,321.01] | 1,224–1,346 |
| quarter | [1,233.52, 1,309.95] | 1,204–1,332 | [1,230.24, 1,307.24] | 1,203–1,329 |
| cell144 | [1,253.46, 1,330.46] | 1,233–1,347 | [1,252.85, 1,329.85] | 1,231–1,348 |
| uniform | [455.24, 535.56] | 0–1,668 | [455.24, 535.56] | 0–1,668 |

## Where choices were tied

| Clock | Gate | Months with a partially selected cutoff group | Hours at monthly cutoffs, summed | Slots in cutoff groups, summed | Eligible hours with a direction tie |
|---|---|---:|---:|---:|---:|
| Delayed | separate | 21/24 | 398 | 251 | 0 |
| Delayed | joint | 20/24 | 365 | 216 | 0 |
| Prompt | separate | 21/24 | 323 | 158 | 0 |
| Prompt | joint | 19/24 | 307 | 144 | 0 |

The exact file includes these quantities, cutoff probabilities, north/south inclusion totals, attainable endpoints and expected unknown shifts for every arm and month. Comparisons share one completion within each interval. Different arms’ absolute extrema can require different schedules and completions. The uniform reference assigns equal probability to every hour and direction. [Exact results](allocation_ties.json) · [Sealed forecast receipt](../evaluation/execution_receipt.json) · [Finite exhaustive checks](allocation_ties_fixture.json)
