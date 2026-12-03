# How much did the starting interaction change the Spokane clock comparison?

On the amended 2023–2024 Spokane replay, shortening the assumed publication delay changed protected growth from **91.19 nats better** than one-slot repair to **552.65 nats worse**. The delay affected both subsequent releases and the choice of the initial anchor. A follow-up replay gave the prompt-clock models the delayed-clock anchor, which could already have been computed from the earlier available data. Protection then cost **156.98 nats** against repair. The result still changes sign with the clock when the anchor is held fixed. [Code](clock_anchor.py) · [Monthly results and served states](clock_anchor.json)

| Release history and anchor | Protected growth | Single-slot repair | Growth minus repair |
|---|---:|---:|---:|
| Two-month delay, its original anchor | 3,719.309 | 3,810.496 | −91.187 |
| One-month delay, slower clock’s anchor | 3,787.897 | 3,630.918 | +156.979 |
| One-month delay, its original anchor | 4,305.295 | 3,752.647 | +552.648 |

Across these three paths, changing the issue-time information and subsequent release schedule with the older anchor held fixed accounts for +248.166 nats of the +643.835 swing. Switching the starting anchor on the prompt clock accounts for the remaining +395.669. The former anchor adds a +0.5 term for the signed product of hour ≥21 and month ≥8. The latter adds −1 for hour ≥1 and month ≥8. All four continuations in the sensitivity replay use the original prompt calendar bases, actual prompt releases and eligible outcomes, native nomination and test rules, and complete warm residual rescoring around the chosen anchor. The script checks each original warm-score vector and both registered winners. Computing the older anchor also requires the slower clock's warm scores.

This diagnostic was chosen after observing the discrepancy. It quantifies one feasible sequence of policy changes on these recorded panels. It gives neither the value of generally delaying data nor a guarantee that an earlier anchor will improve future forecasts. [Original clocks](../evaluation/RESULTS.md) · [Original versus amended source](../evaluation/SUPPLEMENTAL_REGISTRATION.md)
