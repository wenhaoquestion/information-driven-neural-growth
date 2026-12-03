# Step size and overconfidence in the full interaction head

Reducing the full model's scalar step from 0.2 to 0.04214335 removed **88.5% to 91.4% of its excess deployment log loss over main alone**. The scaled full model still lost to main, growth and supervised fixed-four on every stream. Each row below includes the complete deployment. Positive differences mean scaled full incurred more loss. [Frozen auxiliary protocol](scale_protocol.md) · [Unrounded results and forecast digests](scale_results.json)

| Stream | Hours | Original full, nats | Scaled full, nats | Scaled − main | Scaled − growing | Scaled − fixed-four |
|---|---:|---:|---:|---:|---:|---:|
| I-94 traffic | 23,084 | 6,682.42 | 2,280.54 | +415.00 | +415.53 | +437.15 |
| Beijing PM2.5 | 39,724 | 21,859.26 | 8,844.11 | +1,582.54 | +1,582.13 | +1,537.98 |
| Jersey City trips | 17,516 | 7,695.64 | 2,834.98 | +532.70 | +532.61 | +514.13 |
| Italian CO | 4,414 | 6,267.56 | 1,887.67 | +570.34 | +570.51 | +541.53 |

Wrong forecasts made with at least 99% confidence fell on all four paths. Forecasts of exactly one under binary64 disappeared. Every loss in the table uses the pre-label logit, so rounding does not truncate the penalty for a confident error. [Confidence counts, endpoints and maximum absolute logits](scale_results.json)

| Stream | Wrong at ≥99%, original → scaled | Correct at ≥99%, original → scaled | Rounded to one, original → scaled | Maximum absolute logit, original → scaled |
|---|---:|---:|---:|---:|
| I-94 traffic | 447 → 101 | 21,458 → 19,463 | 951 → 0 | 108.95 → 29.21 |
| Beijing PM2.5 | 1,411 → 295 | 30,878 → 24,260 | 761 → 0 | 113.71 → 23.45 |
| Jersey City trips | 549 → 112 | 15,207 → 13,019 | 118 → 0 | 123.98 → 28.92 |
| Italian CO | 371 → 107 | 3,364 → 2,494 | 241 → 0 | 91.43 → 19.51 |

**Why this step.** Every coordinate of the signed design, including the intercept, has absolute value one. At a given residual and accumulator, the Euclidean length of a coefficient update grows with √D. Multiplying the original step by √(46/1,036) holds this length equal to main's. Even with that scaling, the next logit change on an identical design row, holding the baseline fixed, is √(1,036/46) ≈ 4.75 times as large as main's for the same residual and accumulator. Feature dependence and the feedback from changed forecasts into later gradients can further affect the actual trajectory. This single rate was frozen before inspecting round-eight results. It establishes sensitivity to optimizer scale on the four reused streams. The optimal rate and performance on new streams remain open. [Protocol and signed-design derivation](scale_protocol.md)

**Replay scope.** All five heads used the registered warm cut, historical FTRL baseline and final warm routing. Both dense variants trained all 990 interactions from their first warm row. The independently coded main and original full recurrences reproduced the registered prototype's logits and probabilities exactly on all 84,738 deployment hours. Scaled full changes only the scalar multiplier in that recurrence. Growing and supervised fixed-four use the registered prototype. Every deployment timestamp, base probability, label, route and local visit was checked against the round-seven ledger. The main totals agree with the previous independently checked all-bits head to within 4.6 × 10⁻¹³ nat. This auxiliary replay covers the four public streams. [Replay and checks](scale_replay.py) · [Registered public experiment](../evaluation/PROTOCOL.md)
