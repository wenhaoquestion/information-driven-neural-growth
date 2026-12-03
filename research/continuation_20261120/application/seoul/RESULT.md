# A second city with the same 200-rental alert

On 4,380 consecutive Seoul hours, the residual tree lowered mean log loss from **0.109950 to 0.103505 nat per hour** relative to the online logistic model it adjusted. The prespecified paired difference was −0.006446, a 5.86% reduction. Its mean loss was lower in each of the six scored calendar months. The raw tree also improved when allowed to grow, reducing log loss from **0.138528 to 0.132671** against the copy with frozen routing (−0.005857, or 4.23%).

The Washington feature code, lag cutoffs, target and model settings were reused. Each model started from scratch in Seoul, with 4,380 hours of warm-up from December 1, 2017 through June 1, 2018 at 11:00 local time. Evaluation covered June 1 at 12:00 through November 30 at 23:00. Working days were weekdays without a public holiday. Every forecast preceded its label update. All service-closure hours were retained. No model used the functioning-day flag, observed weather or contemporaneous count. [Design recorded before looking at the rental counts](DESIGN.md)

| Predictor | Mean log loss (nats) | Brier score | Accuracy |
|---|---:|---:|---:|
| Growing raw tree | 0.132671 | 0.037137 | 95.07% |
| Raw tree with routing frozen after warm-up | 0.138528 | 0.039743 | 94.32% |
| Calendar/lag logistic (FTRL) | 0.109950 | 0.028570 | 96.67% |
| FTRL plus residual tree | **0.103505** | **0.027488** | **96.69%** |
| FTRL plus one global offset mixture | 0.109950 | 0.028570 | 96.67% |

The residual tree grew from 7 to 10 leaves during evaluation by adding splits at lag thresholds of 50, 300 and 150 rentals. The raw tree grew from 12 to 15 leaves. The global offset mixture's hourly probabilities matched FTRL to the numerical precision of the saved trace. Our comparison tests the full residual learner against its FTRL input. It does not isolate how much of its gain came from routes learned during warm-up versus the three later splits.

| Month scored | Hours | Residual minus FTRL log loss | Raw minus frozen log loss |
|---|---:|---:|---:|
| June, from the 1st at midday | 708 | −0.005438 | −0.001280 |
| July | 744 | −0.012475 | −0.003661 |
| August | 744 | −0.002654 | −0.005484 |
| September | 720 | −0.004966 | +0.004243 |
| October | 744 | −0.009117 | −0.011324 |
| November | 720 | −0.003844 | −0.017460 |

**What changed in Seoul.** In warm-up, 63.31% of hours met the alert target. In evaluation, 3,715 met it and 665 did not (84.82% positive). The previous count fell in the top lag bucket of 450+ for 3,143 of 4,380 scored hours (71.76%), up from 33.32% of observed warm-up lags. This limits the visibility of differences between moderate and very high demand and makes accuracy alone a weak comparison. As a post-run breakdown, the residual learner's mean log loss on positive hours fell from 0.05430 to 0.04648, while loss on negative hours rose slightly from 0.42082 to 0.42206. Thus the overall gain mainly came from the majority class. This is one separate city and a single chronological half-year evaluation. Deployment in another place or season remains untested.

The raw tree tested 197,100 feature candidates over the scored half. The residual learner updated 197,100 candidate sides, each tracking five offsets, and updated 11,394 deployed edges. FTRL updated 35,040 active coordinates. The verified run with final checkpoint export took 1.61 seconds after interpreter startup with 40.0 MiB peak RSS. [Detailed metrics and split timestamps](metrics.json) · [Hourly forecasts](hourly.csv) · [Run environment](run_receipt.json)

## Reproduce

From the project root, the first command uses the source archive and shared Washington implementation. The second checks all 8,760 source rows, reconstructs the 4,380 held-out labels, lags and overall scores, then replays every model in a separate temporary directory. The replay matched the hourly trace, aggregate metrics and final portable predictor byte for byte. The checkpoint contains the FTRL parameters, global offset posterior, residual routing and local posteriors, and the previous timestamp and count needed for the next prediction. [Resumable Seoul model](state_2018.json). [Verification record](verification.json)

~~~sh
.venv/bin/python -B research/continuation_20261120/application/seoul/run.py
.venv/bin/python -B research/continuation_20261120/application/seoul/verify.py
~~~

The unmodified archive has SHA-256 139e9908f0a3544bb222386855c9ce107e96467306bb8e4ce936aab59e7baac4. Source data are by Sathishkumar Veerappampalayam Easwaramoorthy, *Seoul Bike Sharing Demand* (2020), DOI 10.24432/C5F62R, licensed by UCI under CC BY 4.0. [Official data and license](https://archive.ics.uci.edu/dataset/560/seoul%2Bbike%2Bsharing%2Bdemand)
