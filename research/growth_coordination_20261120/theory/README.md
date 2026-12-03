# Growth delay after deployment

**Verdict for the research lead.** At the permanent ±1 logit change in the controlled experiment, an unsplit root with \(W\) warm-up visits needs about **\(1.092W\) additional visits** to promote as \(W\) grows. A delay estimate based only on the stationary evidence rate fails. The branch experts pay for their fit to every pre-change label. This cost persists when the root had already learned a useful shared correction. A separate case with an informative incoming forecast gives **\(1.044W\)**. [Statement and proof](DELAY.md)

For a fair gate, constant incoming probability 0.5 and post-change probabilities \(0.5\pm d\), the limiting delay per warm-up visit is \(L/(d-L)\), where \(L=0.1206028\) and \(d>L\). A weak but real interaction can remain undetected. For fixed \(0<d<L\), the probability of *ever* promoting after a surviving warm-up tends to zero as warm-up grows. Exactly at \(d=L\) the delay has a quadratic scale. All three statements concern this accumulated-evidence rule and count visits through the triggering label. The next visit receives the first routed forecast. [Derivation, boundary case and finite-sample deadline](DELAY.md)

## Independent quantitative checks

The historical run at \(W=256\), signal magnitude \(a=1\), had a median delay of **292** (range 82–587). On 96 fresh seeds the median was **306** (interquartile range 238–370). At \(W=8192\), the same signal took a median **8645.5** visits. Each of the eight new settings had 96 post-change promotions, zero warm-up promotions and zero censored paths. Seeds were reused across settings. [Historical protocol](../../continuation_20261120/application/shared_offset/SHIFT_EN.md) · [All new results, horizons and quartiles](check_delay.json)

| True post-change logits | \(W\) | Limiting \(T/W\) | Observed median \(T/W\) |
|---|---:|---:|---:|
| ±0.75 | 8192 | 2.059 | 1.953 |
| ±1 | 8192 | 1.092 | 1.055 |
| ±2 | 8192 | 0.464 | 0.450 |

The check computed the first eligible crossing from branch counts at **every prefix** and compared it with the deployed tree on the first seed of each setting and two deterministic calibrated tracks. All ten triggering visits agreed exactly. The largest difference in trigger evidence was \(1.41\times10^{-10}\) nats. The separate calculation that inserts expected counts into the score gives 342 visits for \(W=256,a=1\). The median also depends on fluctuations along the path to the first crossing. A probabilistic deadline from the proof gives at least 95% chance of growth within **781** post-change visits at this setting, conditional on warm survival. [Count-based replay](check_delay.py) · [Finite-sample bound](DELAY.md)

Two deterministic checks exercised predictors that helped before the change.

| Warm predictor | \(W\) | Warm log loss saved per visit | Predicted post-change delay | Deployed trigger |
|---|---:|---:|---:|---:|
| Learned +1 correction to a biased incoming logit | 4096 | 0.11972 nats vs. incoming | 4535, expected-count crossing | 4531 |
| Incoming probabilities \(\sigma(-1),\sigma(1)\) on distinct cases | 16384 | 0.11074 nats vs. 0.5 | 17111, leading asymptotic term | 17184 |

These examples use a single gate, fixed incoming forecast policy, spare capacity and known onset. Elapsed time at a rarely visited leaf, growing-versus-frozen forecast benefit, and deployment performance require their own measurements. [Calibrated check](check_delay.py) · [Informative-input check](check_informative.py)

## Reproduce

Run from the project root using the project Python environment with NumPy. The first command prints the saved JSON results. The second prints the deterministic informative-input replays at three warm-up lengths.

~~~sh
.venv/bin/python research/growth_coordination_20261120/theory/check_delay.py
.venv/bin/python research/growth_coordination_20261120/theory/check_informative.py
~~~
