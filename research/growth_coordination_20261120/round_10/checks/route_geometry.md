# Which interaction survives compression on Seattle’s calendar and lag grid?

The exact residual score recovered the planted interaction direction in **1,680 of 1,680** cases. The four-column sketch recovered it in **551**. In 29 cases the sketch chose a pair with zero correlation with the planted signal, even with exact population moments. These are constructed cases on eight Seattle route grids. They describe how the selector handles related inputs before it sees sampling noise. They do not estimate how often interactions occur in Seattle traffic. [Prespecified question](route_geometry_protocol.md) · [Per-target choices](route_geometry.json)

| Population ranking on the eligible pairs | Exact score | Four-column sketch |
|---|---:|---:|
| Planted pair chosen by ID | 1,655 / 1,680 | 538 / 1,680 |
| Chosen direction proportional to the target | 1,680 / 1,680 | 551 / 1,680 |
| Planted pair among the highest-scoring candidates | 1,680 / 1,680 | 565 / 1,680 |
| Multiple candidates tied for first | 50 / 1,680 | 96 / 1,680 |
| Chosen direction orthogonal to the target | 0 / 1,680 | 29 / 1,680 |
| Mean recoverable fraction of local log-loss improvement | 100% | 63.93% |
| Median recoverable fraction | 100% | 66.67% |

Each route from the 2017–2018 warm router defines a Cartesian grid of feasible hour, month, day type and prior-hour lag values. The construction gives each cell equal mass within a route. Each pair outside the span of the additive predictor becomes the planted pair once. For an eligible pair (i,j), its residual after fitting all additive effects is u = (zᵢ − E zᵢ)(zⱼ − E zⱼ). We set the true event probability to ½ + εu and the forecast to ½. The exact two-feature residual score factors into a product of within-axis covariances. The four-column selector sums these moments after projecting onto the registered route signs. Related threshold features can accumulate in that sum. On route 7 the planted interaction between hour ≥12 and February-or-later had a unique highest exact score. The sketch’s unique choice combined hour ≥12 with Sunday, giving zero correlation under this grid distribution. [Warm router and allowed pairs](../../round_09/evaluation/new_source/results.json) · [Feature encoding](../../../continuation_20261120/application/features.py)

For a candidate’s centered direction v, optimizing its coefficient captures the fraction E[uv]²/(E[u²] E[v²]) of the available squared signal. Bernoulli log loss around ½ has constant quadratic curvature, so the same fraction holds for its leading small-ε improvement when the augmented model can refit. Forecasting, testing for 64 visits, fitting the added coefficient and repeated nominations introduce further costs. The average weights each eligible target–route combination equally. It uses the old route partition and a single fixed sketch for each route. The new historical deployment uses a newly trained router and its observed, unequal cell frequencies.

The first implementation constructs exact integer scores from factor-level covariances. A separate implementation enumerates local timestamps and lag values through the forecasting feature encoder, ranks all pairs directly on all feasible rows and independently computes correlations. It matched all 3,360 method-by-case choices, tie counts and fractions. [Factorized calculation](route_geometry.py) · [Direct verification](verify_route_geometry.py)

```sh
.venv/bin/python -B research/growth_coordination_20261120/round_10/checks/route_geometry.py
.venv/bin/python -B research/growth_coordination_20261120/round_10/checks/verify_route_geometry.py
```
