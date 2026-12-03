# Does growth improve on a trained one-step bank?

**Recommendation for the research lead.** Keep the fixed one-step bank as the deployment reference. Local bank growth beat it on all 24 nested-interaction streams, saving **288.53 cumulative nats per 4,096 forecasts** (paired 95% interval for savings 281.30–295.75). When the full eight-cell partition was available from the start, that fixed predictor beat local growth on every seed by a further **36.30 nats** [32.64, 39.95] and used less computation. On the one-step signal, growth added loss on every seed. These results support adding conditional capacity when the one-step bank is insufficient and keeping a tractable fixed joint predictor in any comparison.

## Full-horizon forecast loss

Each cell gives the seed mean of cumulative natural log loss, followed in parentheses by mean nats per visit. All 24 seeds in each condition contributed all 4,096 pre-label forecasts. The fixed bank was already trained at commissioning. Within each of the two original routes it learned an incumbent offset and a separate two-sided predictor for each of the three candidate bits.

| Predictor | Nested interaction | One-step interaction | No change |
|---|---:|---:|---:|
| Online FTRL | 2814.178 (0.687055) | 2799.913 (0.683573) | 2442.048 (0.596203) |
| Frozen routing, single adaptive calibrator | 2814.178 (0.687055) | 2799.914 (0.683573) | 2442.048 (0.596203) |
| Fixed one-step bank | 2532.889 (0.618381) | 2396.148 (0.584997) | 2442.049 (0.596203) |
| Hard bank growth | 2245.234 (0.548153) | 2398.332 (0.585530) | 2442.049 (0.596203) |
| Global hard/fixed bank guard | 2245.927 (0.548322) | 2396.734 (0.585140) | 2442.049 (0.596203) |
| Local retained-bank growth | 2244.361 (0.547940) | 2396.955 (0.585194) | 2442.049 (0.596203) |
| Eight preallocated joint cells | 2208.066 (0.539079) | 2397.227 (0.585260) | 2442.879 (0.596406) |

Local minus fixed cumulative loss was **−288.528** [−295.752, −281.303] nats on nested streams, **+0.807** [+0.802, +0.813] on one-step streams, and exactly zero on null streams. The win/tie/loss counts for local were 24/0/0, 0/0/24 and 0/24/0. The intervals use paired seed standard errors. Per-seed losses and every frozen-route contribution are retained. [Locked protocol](PROTOCOL.md) · [Scorer](study.py) · [All losses, intervals, event histories and costs](results.json)

![Cumulative natural log loss relative to the original fixed bank. Under the nested signal, both growing banks and preallocated cells save loss, with the fixed cells ahead. Under the one-step signal both end slightly behind the fixed bank.](loss_paths.png)

## Which capacity paid?

The 288 warm observations trained one root split on C. Deployment supplied C and two parity bits A and B. The nested stream's log-odds offsets were −2, 0, 0 and +2 on the four (A,B) cells within each C route. Each one-step candidate pools cells with different risks. After a route splits on one bit, its child banks can use the other bit. The eight-cell control learned a five-offset posterior per (C,A,B) cell on the same warm and deployment data. It received the bits and incoming FTRL probability, and learned every offset from labels.

Every nested stream opened six post-cut splits. Two refined the original deployment leaves, and four refined their descendants. The median first opening across seeds was deployment visit 448.5 (312–681). The median visit at which all eight leaves existed was 1,283.5 (1,004–2,154). Every one-step stream opened two splits, one on each original route, and stopped at four leaves. All 24 null streams stayed at the original two leaves. The lifetime detector compares branch evidence against a single common calibration. A promotion can therefore occur when the fixed bank already models the detected association, as the one-step control shows.

To isolate weighting choices, compute an equal-prior hard/fixed mixture separately within each original route. This counterfactual is computable from its two component loss sums. With R denoting that route-specific loss, the identity (local − global) = (R − global) + (local − R) gives this full-period decomposition in cumulative nats.

| Condition | Separate route weights minus global | Nested local gates minus separate route weights | Local minus global |
|---|---:|---:|---:|
| Nested interaction | +0.693 | −2.259 | −1.566 |
| One-step interaction | +0.221 | 0.000 | +0.221 |
| No change | 0.000 | 0.000 | 0.000 |

On the nested streams, hard growth beat the fixed bank by means of 140.35 and 147.30 nats on the two respective original routes. Sharing a single hard/fixed weight across routes helped by 0.693 nats, while retaining intermediate banks at the deeper splits helped local weighting by 2.259 nats over separate route weights. That last difference measures how the opened tree was weighted. The first split on an original route already allows its two child banks to model the two-bit interaction. The primary comparison alone cannot assign the total gain to the four later openings. [Every seed's signed route losses and attribution](attribution.csv)

## Computation and numerical checks

The implementation runs the original lifetime hard-tree update once per label to propose splits. All predictive bank constructors, forecasts and updates use the unchanged round-three FixedBank code. A newborn bank's incumbent inherits the detector's selected side posterior. Its candidate-side posteriors start fresh. The old bank continues learning, and its gate starts comparing outcomes on the next visit. The original deployment leaf's retained bank supplies the fixed forecast. The reached leaf supplies the hard forecast. Recursive local gates use the next child's served forecast. [Callable API and state accounting](API.md) · [Implementation](bank_growth.py)

| Per 4,096-visit stream, mean over seeds | Nested | One-step | No change |
|---|---:|---:|---:|
| Post-cut promotions / nested promotions | 6 / 4 | 2 / 0 | 0 / 0 |
| Proposal candidate-side updates | 12,288 | 12,288 | 12,288 |
| Rows requiring eligible evidence reductions | 946.25 | 3,954.83 | 4,096 |
| Bank visits for fixed or hard forecasts | 4,096 | 4,096 | 4,096 |
| Bank visits for global guard with shared states | 7,631.88 | 7,733 | 4,096 |
| Bank visits for recursive local forecasts | 10,642.08 | 7,733 | 4,096 |
| Final predictive banks / retained parents | 14 / 6 | 6 / 2 | 2 / 0 |
| Predictive bank arrays | 4,368 B | 1,872 B | 624 B |
| Proposal tree arrays, including search | 4,760 B | 2,392 B | 1,208 B |
| Search arrays alone, included above | 4,416 B | 2,208 B | 1,104 B |

One bank visit evaluates and updates four five-offset components. The nested local arm therefore averaged 42,568 component visits, against 16,384 for the fixed bank. The eight-cell predictor needed 4,096 component visits and 320 B of trained weights. It did no proposal searches. Model bytes above exclude object headers, temporary allocations and FTRL. The proposal total includes its candidate index. Each predictor also uses a shared offset grid, and the joint bank-growth implementation holds one numeric log odds per local gate plus one for the global guard. All arms share the same FTRL input stream with 20,480 coordinate updates. The eight-cell state is affordable here because there are three binary candidates; a full cross-product has up to 2ᴶ cells for J bits.

On seed 84600, the nested stream's median forecast-plus-update wall time was **65.88 μs per visit** for the implementation serving hard, global and local bank growth together, **17.42 μs** for a stand-alone fixed bank and **7.48 μs** for the eight fixed cells. On the one-step stream the corresponding medians were 59.12, 17.24 and 7.44 μs. On the null they were 42.37, 16.98 and 7.50 μs. Five order rotations used pre-generated common inputs, with FTRL and scoring outside the model timers. Timings describe this implementation and host. [Timing method](timing.py) · [Raw timings, footprint and score checks](timing.json)

Four deterministic tests covered nested, disjoint and capped trees. They checked all eight permanent pruning choices in a fixture with three new gates and verified exact agreement through each first opening and local/global agreement with one new gate. An independent batch audit rebuilt the FTRL stream, proposals, per-bank posterior likelihoods and all seven forecast paths from scratch. Across 294,984 prefixes per arm including initialization, the maximum discrepancy was below 2.64 × 10⁻¹¹ cumulative nats. All post-cut events, route totals and work counters matched. [Unit checks](unit_checks.json) · [Independent verifier](audit.py) · [Audit receipt](audit.json)

## Reproduce

Run from the project root using the NumPy-enabled environment. Matplotlib produces the figure.

```sh
work=research/growth_coordination_20261120/round_04/prototype
.venv/bin/python -B "$work/test_bank_growth.py"
.venv/bin/python -B "$work/study.py"
.venv/bin/python -B "$work/audit.py"
.venv/bin/python -B "$work/timing.py"
.venv/bin/python -B "$work/exhibits.py"
```
