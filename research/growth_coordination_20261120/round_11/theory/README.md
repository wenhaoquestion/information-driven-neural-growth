# What a factor learns after a confirmed birth

Confirmation chooses a **pair**, but the newborn factor inherits just **one endpoint**. Its initial logit is zero on every signed input. When the first local label after installation has nonzero forecast error, the optimizer spreads that signed error across all pairs touching the endpoint and also creates coefficients on every pair of other coordinates. The confirmed pair gets one of those updates. The explicit-pair alternative puts its entire new update on the confirmed interaction. [Registered interventions](../BRIEF.md) · [Frozen numerical interface](../prototype/API.md)

## The first two forecasts after a birth

If the gate closes at route visit \(b\), its label finishes training the incumbent. Selected, blind, explicit and continuing rank one issue the same forecast on visit \(b+1\). That label trains the incumbents identically one more time and gives each addition its first update. Visit \(b+2\) is the earliest forecast they can change. A route with no subsequent label receives no fitted contribution from the birth. If selected and blind pick the same coordinate, their future predictions agree on every common row.

Write \(k\) for the seed, \(x\) for the first training input, \(r=y-p\), and \(c=1/\sqrt{J-1}\). The registered coordinate AdaGrad step gives the new anchor value \(a=c-0.1(10^{-4})c/\sqrt{1+(10^{-4}c)^2}\) and signed leaf scale \(d=0.1rc/\sqrt{1+r^2c^2}\). The new coefficient is \(ad\,x_kx_j\) on an incident pair, and \(d^2x_i x_j\) on a pair of leaves. With a fixed query, averaging these two terms requires the first and second conditional moments of \(d\). Using only the mean forecast residual can miss both optimizer drift and the induced leaf interactions. [Conditional expectation, including the incumbent update](OPTIMIZER.md)

| Finding | Quantitative example |
|---|---|
| The endpoint determines which signal appears in the first mean update. | With the exact warm rank-one parent on the width-12 strong disjoint shift, an endpoint of \(CD\) gives the newborn a mean \(CD\) coefficient of **−0.00177609** after one label. An outside endpoint gives it mean zero. On a stationary law, AdaGrad can still give an incident \(AB\) coefficient nonzero mean despite the raw score being zero. [All five laws](OPTIMIZER.md) |
| An outside endpoint can learn later. | In a four-sign example the first \(CD\) coefficient has mean zero and RMS \(0.00076923\). After two stochastic updates its mean is \(+0.00003194\) for a positive signal and \(−0.00003194\) for the opposite one. The local loss has a downhill direction involving two leaves even when every first derivative on them vanishes. [Geometry and exact two-row enumeration](GEOMETRY.md) |
| A correct gate can still spend the additional capacity poorly. | On a stationary five-sign law, a genuine missing pair passed the registered gate and the selected seed touched it. Conditional on that specified history, the selected factor cost **0.00001819 nats** versus continuing rank one over the next two visits. The explicit pair saved **0.00001704**. All 8,192 second-forecast logits matched the native implementation. [Forward-confirmed counterexample](FAILURE.md) |
| Dimension normalization matches the gradient norm at birth. | At \(J=45\) and first residual \(−0.5\), the added factor raises the training input's logit by **0.003588**, while the explicit edge lowers it by **0.044721**. The many leaf-pair terms all contribute with the same sign on that input. For a fresh independent uniform input their signed contributions tend to cancel. [Norms, finite updates and worst case](NORMALIZATION.md) |

On the full cube a nonzero function-preserving initializer must be a singleton. Its \(J-1\) first-order directions can overlap the incumbent’s. When the incumbent already represents one isolated edge, the combined factor tangent gains only \(J-2\) dimensions. On a restricted route, distinct coordinates can select the same sequence of functions in exact arithmetic when their values always agree up to a fixed sign. [Full-cube and restricted-support proofs](GEOMETRY.md)

The published synthetic ledgers contain 102 births across 120 streams. The first-update formulas recovered all **612** newborn contributions to the two tracked pair coefficients, with maximum absolute error below \(1.2\times10^{-16}\). Among the 17 strong-shift births that correctly confirmed \(CD\) after onset, the selected factor and explicit pair moved the target coefficient in the same direction on every first update. The selected factor's update had **9.82%** of the explicit update's magnitude on average. Its mean signed change was −0.002145, compared with −0.020576 for the explicit pair. [First-label ledger audit](FIRST_LABEL.md)

## Cost and interpretation

At \(J=12\) with all 66 pairs eligible, the selected head retains **2,060 numerical array bytes before birth and 2,212 after**, compared with **496** for fixed rank two. Every live 64-row probe computes 4,224 exact residual products in addition to 64 candidate products. After birth, search computation stops, but the implementation retains the dictionary, score arrays, mask and endpoint assignments. Each trained factor adds \(J\) projection terms and \(J\) norm terms per forecast, and \(J\) coordinate updates per label. An explicit addition uses a single product and accumulator. The width-45 calculation and filtered-dictionary formulas give the costs under other route geometries. [Measured array counts and operation accounting](NORMALIZATION.md)

The examples condition either on a specified pre-birth parent or on an explicitly replayable confirmation history. Over a full stream, timing and later training can dominate the first update. On the registered strong disjoint law all 24 routes opened, six before the change, and 17 confirmed the new pair. Selected birth saved a mean of 391.61 nats per 12,288-visit stream against fixed dense rank two, 38.49 against blind same-time birth and 213.66 against the single explicit pair. Among the 17 strong-shift seeds that confirmed the new pair after onset, the single explicit pair beat the selected factor on every seed. The same 17-of-17 result held on the weak shift. The inherited grower with up to four explicit pairs saved a further 37.17 nats over selected birth on the full strong-shift sample. [Registered results and paired intervals](../prototype/results/tables.md) · [Lead’s full-horizon loss attribution](../checks/attribution.md)

The final handoff reconciles these controlled results with the independently reproduced Seattle forecasts. In the 17,529-hour Seattle continuation, selected birth saved 2.910 nats against dense rank two, but continuing rank one saved 3.716 more and the fixed four-feature predictor saved 46.052 more than selected birth. Only one of 13 routes opened. [Final synthesis](../SYNTHESIS.md) · [Seattle outcomes](../evaluation/RESULTS.md) · [Isolated reproduction](../evaluation/reproduction.json)

## Reproduce

From the project root, these commands enumerate the theoretical examples and check the calculations against the native optimizer or public forecasting interface. The last command encloses all eight expected losses with interval arithmetic.

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_11/theory/check_geometry.py --prototype
.venv/bin/python -B research/growth_coordination_20261120/round_11/theory/check_optimizer.py
.venv/bin/python -B research/growth_coordination_20261120/round_11/theory/check_normalization.py --prototype
.venv/bin/python -B research/growth_coordination_20261120/round_11/theory/check_first_label.py
.venv/bin/python -B research/growth_coordination_20261120/round_11/theory/check_failure.py --certify
~~~
