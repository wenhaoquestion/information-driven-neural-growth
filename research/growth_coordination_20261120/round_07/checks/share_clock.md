# Separating weight sharing from discovery

The primary pairs use the same 5% transition after each actual review. Sparse search changes **when** these transitions occur. Even when neither policy promotes a single new expert, changing the review clock can change all subsequent forecasts by repeatedly pulling the weights back toward the prior. The primary difference estimates the complete scheduling policy's effect.

Before examining round-seven deployment scores, fix a diagnostic on all four registered archives. Keep the three warm experts resident on each route for the entire replay and reject every proposal. Use the exact warm incumbent and candidate posteriors. At the end of each complete window for an initially nonresident ID, apply the 5% transition on the dense or square clock, regardless of outcomes. Hold the four component forecasts and their side updates identical in both policies. Integrate their sequential label likelihoods within each window. Add a third diagnostic with no sharing. The isolated loss difference can only arise from the sharing clock. This is a fixed-membership diagnostic, so no promotion benefit can be inferred from it. The computation can omit the shadow's likelihood, since its review outcome is fixed by design.

| Deployment | Dense / square transitions | Square minus dense, cumulative nats |
|---|---:|---:|
| I‑94 | 335 / 284 | +0.580 |
| Beijing | 578 / 377 | −0.995 |
| Jersey City | 254 / 209 | −0.005 |
| Italian CO | 57 / 57 | 0.000 |

Changing the clock alone moved loss in both directions. On Beijing, nearly one nat of improvement was possible without acquiring any new feature. On Italian CO both schedules are identical on every route. The no-sharing arm reproduced the independent warm-top-three loss on each deployment to within 1e−8 nat. This diagnostic and the freely changing membership study follow different prediction paths, so their differences cannot be subtracted to isolate a causal admission effect. [All results](share_clock.json) · [Calculation](share_clock.py)
