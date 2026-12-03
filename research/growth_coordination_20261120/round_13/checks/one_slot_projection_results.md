# Serving the closest single correction improved Spokane loss on both clocks

At issue, the projection used the protected model's complete forecast for the month to choose a single correction minimizing its Bernoulli KL divergence from that forecast. Its selection used every intended hour, including later missing labels. On the 15,585 settled hours of the amended Spokane replay, the projection **saved 52.39 nats on the delayed clock and 295.90 on the prompt clock** against serving the original protected model. The best registered fixed control on each clock still had lower loss. [Pre-scoring design](one_slot_projection.md) · [Code](one_slot_projection.py) · [Monthly projections and receipt](one_slot_projection.json)

| Quantity | Delayed | Prompt |
|---|---:|---:|
| Original protected model, nats | 3,719.309 | 4,305.295 |
| Projected single term, nats | 3,666.923 | 4,009.394 |
| Forecast divergence on settled hours | +79.651 | +90.960 |
| Contribution of outcomes differing from teacher probabilities | −132.036 | −386.861 |
| Projected minus original, nats | −52.386 | −295.901 |
| Months exactly reproduced to probability tolerance 10⁻¹² | 2 / 24 | 16 / 24 |

Two independent calendar directions were active in 22 delayed months and five prompt months. Three additional prompt months used collinear terms whose combined magnitude was outside the one-slot menu. Thus approximating the teacher changed some predictions under both clocks. At an alert threshold of 0.50, the delayed projection issued 424 different decisions, adding 43 settled false alarms and avoiding 26 misses. The prompt projection changed 191 issued actions, avoided two false alarms and avoided 119 misses. [Calendar geometry](calendar_capacity.md) · [Action breakdown](one_slot_projection.json)

The protected learner still trains and makes its original forecasts. Projection evaluates 1,421 logical entries over the intended calendar and combines the 381 distinct monthly profiles across 72 calendar cells. Only the selected correction is needed in the final served model. The log-loss reduction measures what happened when the projected probabilities met the observed labels. The positive divergence is the penalty one would instead expect if the teacher were calibrated at each hour.
