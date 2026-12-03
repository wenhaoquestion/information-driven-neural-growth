# Sensitivity of the allocation to the grower's probability estimates

On the registered 64-hour rare-correction issue, choosing a separate weight for each hour improves the expected score by **0.00016767 nats** if the grower is exactly right. A coordinated change of **0.06647 percentage points** in the hourly event probabilities suffices to produce a tie. This is the smallest maximum change over the 64 rates. In a more structured test, if every correction is overstated by the same fraction, the tie occurs after moving **43.36%** of the way from the grower's rates back to the bank. These quantify different forms of error. The frequency and direction of real errors remain unknown. [Design and timing](valuation_radius_protocol.md) · [Numeric results](valuation_radius_fixture.json)

| Registered fixture | Changed forecasts | Expected gain at grower's rates, nats | Expected gain at generating rates, nats | Smallest total KL to tie, nats |
|---|---:|---:|---:|---:|
| Near-uniform correction | 0 of 64 | 0 | 0 | 0, always tied |
| Rare correction, aligned | 64 of 64 | +0.00016767 | +0.00016767 | 0.000063372 |
| Same forecasts, reversed generating rates | 64 of 64 | +0.00016767 | −0.00060570 | 0.000063372 |

Both rare fixtures issue identical forecasts. The positive sign measures expected log loss saved relative to the better of the two predeclared feasible policies, selected by the grower's rates before the outcomes. The original bank, native grower and individual protected policies with CPU times are available in the [fixture score table](../prototype/stress.md).

## Derivation

For a fixed menu forecast m and allocator forecast a, let z = log((1−a)/(1−m)) and o = log(a/m). At event rate r the expected gain is (1−r)z + ro. Sum this expression over hours to get D(r). The estimate g supplies the reference rates. Removing any coordinates where a = m leaves the sign unchanged.

When D(g) is positive and some forecasts differ, each changed coordinate admits both a positive and a negative endpoint gain. Thus D takes both signs. The closest point with D(r) ≤ 0 in summed Bernoulli KL lies on D(r) = 0. Differentiating the convex constrained objective gives logit(rᵢ) = logit(gᵢ) − λ(oᵢ−zᵢ). Its expected gain decreases strictly with λ, with derivative −Σ rᵢ(1−rᵢ)(oᵢ−zᵢ)². Solving for the unique root gives the KL result. For a maximum absolute deviation δ, each rate moves independently in its adverse direction until it hits 0 or 1. The first δ producing a zero total gain is the uniform radius. These statements require only the marginal event probabilities. A product Bernoulli law gives the summed KL its joint-law interpretation.

On the prescribed straight path from grower to bank the expected gain is affine in the common fraction moved. In the rare case its two endpoints are +0.000167673 and −0.000219011 nats. Each policy retains its original worst-subset loss allowance along this sensitivity analysis.

The one-hour analytic solution, a mixed-sign validation, independent constrained optimization, and direct LP all reproduce the margins. Run the repository Python on `valuation_radius.py fixture` or `valuation_radius_crosscheck.py` from this directory. The historical Broadway calculation uses `valuation_radius.py broadway` after the field allocation receipt binds the original issued probabilities. [Calculation](valuation_radius.py) · [Independent numerical witness](valuation_radius_crosscheck.json)

## What the four measured Broadway days can show

Of the 551 audit hours where the bank and native grower disagreed, the 96 measured hours all fell on December 3, 9, 22 and 24, 2020. All were quiet. On those dates the bank expected 3.206 busy hours. The grower expected 2.219 on the delayed clock and 2.681 on the prompt clock. The count expectation uses only the issued marginal probabilities. [Original forecasts and source hashes](broadway_event_counts.json)

| December probability estimates | Expected busy hours | Chance all 96 are quiet if hours are independent | Sharp range with unrestricted hourly dependence |
|---|---:|---:|---:|
| Fixed bank, either clock | 3.206 | 2.08% | 0–56.93% |
| Grower, delayed | 2.219 | 7.98% | 0–68.55% |
| Grower, prompt | 2.681 | 4.33% | 0–62.93% |

For given marginal rates pᵢ the largest possible chance of all quiet is 1−max pᵢ, attained by nesting the busy events. The smallest is max(0,1−Σpᵢ), attained by arranging the events to cover as much of the unit interval as possible. A product calculation makes the observed four-day pattern 3.84 times as likely under the delayed grower as under the bank. The marginal forecasts alone allow both models to put substantial probability on that pattern. The other 455 affected audit hours have no northbound observation. These are previously assessed dates, and the four-day outcome was known when this diagnostic was chosen. [Reproducible calculation](broadway_event_counts.py)
