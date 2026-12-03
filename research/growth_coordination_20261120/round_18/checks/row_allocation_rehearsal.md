# Concentrating the loss allowance on individual forecasts cost accuracy on the older Seattle replay

The same worst-case allowance can support many sets of forecast probabilities. On the 2024–2025 Thomas Street archive, the allocation that was optimal under the adaptive model’s probabilities raised observed log loss by **28.87 nats delayed and 15.30 prompt** relative to using one mixture weight per month. It covered five fewer busy shifts under each release clock. All 35,080 direction-hours settled. The calculation used each original scalar issue's exact charge and frozen starting forecasts. Later monthly charges came from the original scalar history. [Paired monthly results, input digests and timings](row_allocation_public_r17.json) · [Scalar exposure history](../../round_17/checks/protected_mix.md)

| Row-specific minus scalar | Delayed | Prompt |
|---|---:|---:|
| Observed log loss, nats | +28.87 | +15.30 |
| Expected log loss if the proposal is correct | −5.94 | −3.83 |
| Expected log loss if the reference is correct | +9.36 | +11.52 |
| Rows kept at the exact reference probability | 9,277 | 5,748 |
| Reassigned shifts out of 1,746 | 111 | 65 |
| Busy shifts covered, row-specific / scalar | 1,630 / 1,635 | 1,626 / 1,631 |

**Optimal allocation for a given proposal.** For each binary case, call the outcome whose probability increases the favored outcome. Its reference probability is a, its proposal probability is b≥a, and its issued probability is u between them. Its worst-case log-loss charge is t=log[(1−a)/(1−u)]. At that charge, expected log gain assuming b is the true probability equals b log(u/a)−(1−b)t. Its derivative with respect to t is b/u−1, decreasing in u. Choose a common marginal value θ≥0, and set u=max(a,b/(1+θ)). Rows for which b/a≤1+θ receive zero charge. The other rows have the same marginal expected gain. If the full proposal fits the allowance θ is zero. Otherwise choose θ to attain the budget. Concavity gives a global optimum, and the uniform-weight issue is a feasible competitor. [Allocation method and scope](row_allocation_protocol.md) · [Solver](row_allocation.py)

**Dependence on forecast reliability.** If the true probability on every row were (1−γ)r+γp with the same γ, expected log-loss differences for these two *already fixed* forecast sets would be affine in γ. The row-specific allocation would improve expected loss only for γ above **0.612 delayed or 0.751 prompt** in these archives. Those values are sensitivity thresholds and do not estimate the true pedestrian event probabilities. The realized deterioration shows that an optimal allocation under the proposal and an identical worst-case charge can still yield worse forecasts and schedules on the same data. [Public replay code](row_allocation_public.py)
