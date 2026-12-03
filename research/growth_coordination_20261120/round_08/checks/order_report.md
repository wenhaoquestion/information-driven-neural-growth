# How much does pair-search order change archived loss?

On these four archives, permuting the interaction candidates sometimes improved the growing head and sometimes worsened it. The mean across the eight frozen permutations was slightly worse than lexicographic order on each stream. All individual changes were within 0.102 nat per 1,000 scored hours. Each individual order still reviewed only 28 to 275 of the 990 possible pairs on any route. [Protocol](order_protocol.md) · [Before-scoring freeze](order_lock.json)

Each cell gives cumulative log loss in nats for shuffled growth minus canonical growth. Negative values favor the shuffle. Each seed permutes the unordered pair IDs directly, with the same permutation shared across all routes and all four streams. The label order, 45 main coefficients, feature order, warm data, 64-visit review windows, threshold, four-slot cap and optimizer are the registered ones. The table includes all eight seeds with equal weight.

| Pair-order seed | I-94 | Beijing | Jersey City | Italian CO |
|---|---:|---:|---:|---:|
| 908100 | +0.933 | +2.718 | +1.027 | +0.107 |
| 908101 | +1.196 | +0.554 | +0.140 | +0.177 |
| 908102 | +1.084 | +1.347 | +0.332 | +0.450 |
| 908103 | +0.802 | −0.108 | −0.268 | +0.177 |
| 908104 | +1.268 | +0.761 | −0.090 | +0.177 |
| 908105 | +0.581 | +0.165 | +0.455 | +0.177 |
| 908106 | +0.682 | −0.648 | −0.005 | +0.177 |
| 908107 | −1.416 | −0.407 | −0.090 | −0.317 |
| **Equal-weight mean** | **+0.641** | **+0.548** | **+0.188** | **+0.141** |
| Shuffles with lower loss | 1/8 | 3/8 | 4/8 | 1/8 |

Canonical cumulative losses were 1,865.008, 7,261.975, 2,302.365 and 1,317.154 nats over 23,084, 39,724, 17,516 and 4,414 scored hours respectively. The experiment assesses eight specified alternative candidate schedules on four already observed paths. Every one of the eight shuffled growers also reproduced the canonical direction against the supervised fixed-four-pair head. Growth lost to fixed four on I-94 and beat it on Beijing, Jersey City and Italian CO. Against the main-effects-only head, the numbers of shuffles with lower loss were 1/8, 1/8, 1/8 and 2/8 respectively, with 0, 1, 2 and 5 ties at 10⁻⁸ nat. [All orders](order_permutations.json) · [All results and events](order_results.json)

| Stream | Distinct pairs reviewed in any route, each order | Distinct pairs across eight separate replays | Admissions, canonical / shuffled range | Served pair products, canonical / shuffled range | Shadow pair products, canonical / shuffled range |
|---|---:|---:|---:|---:|---:|
| I-94 | 119 | 646 | 3 / 2–5 | 17,293 / 3,491–21,231 | 23,084 / 21,467–23,084 |
| Beijing | 275 | 916 | 2 / 0–4 | 22,609 / 0–22,267 | 39,724 / 39,724 |
| Jersey City | 138 | 697 | 2 / 0–3 | 4,426 / 0–14,348 | 17,516 / 17,516 |
| Italian CO | 28 | 203 | 1 / 0–2 | 295 / 0–1,629 | 4,414 / 4,414 |

Admissions are summed across routes. On I-94 one ordering filled a route before the archive ended and avoided 1,617 subsequent shadow evaluations. The other three archives continued probing through deployment on every route under every tested order. Five of the eight Italian shuffles admitted nothing. The distinct-pair union across replays describes eight different deployments' exposure. A single deployed head only obtains the opportunities in its own order. [Per-route coverage, complete reviews and state](order_results.json)

Each cold proposal requires one pair product and five alternative predictions and evidence updates. Serving one admitted pair costs one product and one coefficient update on every subsequent visit to that route. Every order fits the same 45 main effects on the same warm path and reads 45 bits for forecasting and 45 for update validation. The shuffled adapter stores a single 990 × 2 byte array shared by all routes, an extra 1,980 persistent bytes per deployed order; the canonical code steps through the pair indices arithmetically. The acquisition code materializes an ID permutation and a pair list during setup. Execution times include the numerical head and ticket validation, with common routing and external audit bookkeeping excluded. Full counters and timings are preserved for each order. [Adapter](order_adapter.py) · [Costs](order_results.json)

The adapter's identity ordering yielded exactly the same sequence of forecast probabilities and logits, admission events and work as the unmodified head on all 84,738 hours. A second implementation reconstructed all 36 order-by-stream work traces from route lengths and admission times. The identity-order probabilities, logits and admission events matched the four released primary ledgers exactly. [Verification receipt](order_verification.json) · [Verification code](order_verify.py)

```sh
.venv/bin/python -B research/growth_coordination_20261120/round_08/checks/order_study.py
.venv/bin/python -B research/growth_coordination_20261120/round_08/checks/order_verify.py
```
