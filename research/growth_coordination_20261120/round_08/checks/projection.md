# Was the gain caused by a new function?

Seven of the eight admitted pair terms lie in the span of the original main effects on their feasible warm routes. Those seven can change training speed and prediction while preserving the class of expressible logits. The eighth, admitted on Jersey City route 6 at local visit 4,992, contributed a genuinely new direction. Replacing that product with its projection, while keeping the two recorded admission times, **reduced** Jersey City loss by 0.565 nat. [Pre-score protocol](projection_protocol.md) · [Direct recurrences](projected_growth.py)

Let x include intercept and signed main effects, and let each admitted projected pair be a_kᵀx. The full forecast logit can then be expressed with a single main-effects coefficient vector θ. One update of size δ changes it by δ(x + Σ_k a_k(a_kᵀx)). Appending a zero coefficient leaves θ unchanged. I replayed this fixed-dimensional update and an explicit model with separate projected coefficients. Their maximum logit difference over all four streams was 5.4×10⁻¹⁵. Both use the projected model's own subsequent forecasts and gradients.

| Reused archive | Raw pairs admitted | Outside original main span | Raw grow minus main, nats | Projected grow minus main | Raw grow minus projected |
|---|---:|---:|---:|---:|---:|
| I‑94 | 3 | 0 | −0.535 | −0.535 | 0.000 |
| Beijing | 2 | 0 | +0.407 | +0.407 | 0.000 |
| Jersey City | 2 | 1 | +0.090 | −0.475 | +0.565 |
| Italian CO | 1 | 0 | −0.177 | −0.177 | 0.000 |

The design grid used every valid combination of calendar, day class and lag bucket on the trained route. Its equal row weights define the least-squares projection. A dependent column has an exact representation for every input on that grid under any positive weighting. For a nonredundant column the choice of weighting changes the projection. This control consumes the original learner's recorded admissions. Autonomous resource savings and future-trial effects were outside this calculation. [I‑94](projection_i94.json) · [Beijing](projection_beijing.json) · [Jersey City](projection_jc.json) · [Italian CO](projection_air.json)
