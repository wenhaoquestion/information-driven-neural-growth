# What a single meter concealed in the controlled reviews

Under the heterogeneous law and independent random outages, the withheld direction favored the incumbent on average on all four archived paths. On the primary two-block-delay, observed-likelihood path, challengers lost **54.75 nats per seed** to incumbents when both latent outcomes were scored. They lost **36.14 nats** on the visible readings and **14.13 nats** on retained complete pairs alone. Full and visible scoring disagreed on the first decision or its timing in **417 of 1,048** reviews on that path. Five produced opposite first barriers within the available record. [Registered diagnostic](shadow_protocol.md) · [Primary simulation protocol](../prototype/PROTOCOL.md)

| Feedback delay and original fit/gate | Reviews | Consumed panels | Full gain | Visible gain | Complete-only gain | Realized omitted gain | Expected omitted gain |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2 blocks, complete/complete | 1,074 | 3,555 | −199.02 | −126.02 | −45.40 | −73.00 | −69.88 |
| 2 blocks, observed/observed | 1,048 | 3,581 | −54.75 | −36.14 | −14.13 | −18.61 | −17.33 |
| 1 block, complete/complete | 1,386 | 4,608 | −274.24 | −177.22 | −70.43 | −97.02 | −94.93 |
| 1 block, observed/observed | 1,353 | 4,604 | −85.14 | −55.22 | −21.80 | −29.92 | −28.40 |

Gains are natural-log likelihood ratios in favor of the challenger, summed along each original path and averaged across 24 seeds. The same two issued probability vectors enter all three columns within each comparison. Each original fit/gate combination chose its own candidates and determined which panels were consumed. The columns answer a common-forecast question within a path. Differences in these totals across paths also reflect different candidates, stopping times and review counts. [Per-seed and per-review receipt](synthetic_shadow.json)

## Expected evidence in the hidden direction

For a retained reading, let E contain its compatible joint states, and let θ be the four-state generating law on that original hour. The archived random mask was chosen independently of the outcome, so the conditional probability of state y in E is θ(y)/θ(E). The expected omitted gain is the average of log[T(y)/T(E)] − log[S(y)/S(E)] under those weights, with T the nominee and S the incumbent. It is zero on complete readings. The realized omitted gain is the corresponding term for the latent state that occurred. This expectation conditions on the hour's issued inputs, visible outcome and retained side. [Generating law and archive definitions](../prototype/STUDY_API.md)

On the primary path, the realized minus conditional-expected omitted gain had mean −1.29 nats per seed with a descriptive 95% interval of [−4.37, +1.80]. The intervals were [−9.21, +2.98] for delay-two complete/complete, [−8.85, +4.67] for delay-one complete/complete and [−4.70, +1.65] for delay-one observed/observed. Each uses the 24 seed totals and 1.96 sample standard errors. The conditional expectation itself can have either sign depending on which forecast better predicts the withheld bit.

| Visible reading | Single-meter visits across paths | Realized omitted nats | Conditional-expected omitted nats | Realized positive / tied / negative |
|---|---:|---:|---:|---:|
| North, 0 | 182,330 | −1,317.20 | −1,303.58 | 46,309 / 89,688 / 46,333 |
| North, 1 | 209,021 | −1,293.82 | −1,197.28 | 52,782 / 103,513 / 52,726 |
| South, 0 | 179,765 | −1,476.94 | −1,425.31 | 45,436 / 89,046 / 45,283 |
| South, 1 | 212,467 | −1,157.26 | −1,126.72 | 54,202 / 104,562 / 53,703 |

## First decisions on identical prefixes

| Original path | Full vs visible, different first status or stage | Opposite first barriers | Either full/visible path truncated at original stop | Visible vs complete-only, different status or stage |
|---|---:|---:|---:|---:|
| 2 blocks, complete/complete | 458 | 29 | 56 | 672 |
| 2 blocks, observed/observed | 417 | 5 | 51 | 416 |
| 1 block, complete/complete | 632 | 35 | 71 | 819 |
| 1 block, observed/observed | 567 | 3 | 74 | 566 |

Across 16,348 cumulative release prefixes, full and visible gains had opposite signs 2,614 times and different upper/inside/lower classifications 3,211 times. On 12,152 releases that began with both rules still open, classifications differed 2,074 times. Among 4,861 reviews, 72 had opposite first barriers. A further 252 reviews exhausted the original comparison before at least one of these rules could resolve. On exactly the same panels, visible versus complete-only first decisions differed in 2,473 reviews, including 35 verified opposite barriers. All calculations preserve the original ≤4-stage time limit, inclusive ±ln(10) barriers and terminal drain. Earlier alternative stops have no authority to change subsequent issued forecasts. [Chronological review ledger and counts](synthetic_shadow.json)

The original rules produced 452 upper crossings. Of these, 446 took effect before a later issue and six qualified in terminal processing with zero subsequent service. The remaining original reviews ended on 1,721 lower crossings, 2,627 four-release expiries and 61 terminal censorings. Seven hundred and two already issued overlap panels were retired and excluded from every gain and prefix. The native objective, first decision, installation time and terminal flag reproduced for every review. Maximum absolute error in a native single-panel or cumulative gain was 3.54 × 10⁻¹⁴ nat.

## Reproduction and work

The audit consumed 1,046,272 hour visits, 262,689 with both readings and 783,583 with one. These are 294,912 distinct seed/block/hour positions shared across policies and clocks, including 220,905 distinct positions with a single visible meter. Each visit used two archived four-state forecasts and the original generating probabilities. Each single-meter visit required a compatible-state sum for each forecast, a two-state normalization for the law, and a two-state conditional log-ratio average. The fixture checks a hand-computable nonuniform posterior and the separate early-close, terminal and fourth-release cases. The code verifies the publication receipt, both compressed archives and all eight loaded arrays per seed. Run `.venv/bin/python -B research/growth_coordination_20261120/round_20/checks/synthetic_shadow.py` from the project root, or add `--fixture` for the deterministic check alone. [Code](synthetic_shadow.py) · [Archive manifest](../prototype/results/controlled.json)
