# What the first training label wrote into the newborn

The frozen controlled ledgers contain 102 births in 120 streams. For every birth, the first subsequent training label's contribution to the AB and CD coefficients in the selected, blind and explicit arms can be isolated by subtracting the rank-one coefficient. The closed-form optimizer update reproduced all **612 differences** within \(1.11\times10^{-16}\). [Ledger verification](../prototype/ledger_verification.json) · [Read-only checker](check_first_label.py)

## Which visits identify the new coefficient?

A birth at the close of one-based visit \(b\) installs a singleton factor or a zero explicit coefficient. The three gated arms and rank one issue the same probability at \(b+1\). Their retained parameters still start that update in the same state, so its label gives the same update to their retained parameters. The ledgers record effective coefficients **before** each visit's update. Thus the gated-minus-rank-one effective coefficient at \(b+2\) isolates the newborn immediately after its first training label. This identity uses one update. Different forecasts can drive different incumbent updates from \(b+2\) onward. [Ledger convention](../prototype/study.py) · [Birth interface](../prototype/API.md)

| Law | Streams | Births | Born before onset | No birth by horizon | Born with fewer than two later visits | Measured births |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Strong disjoint | 24 | 24 | 6 | 0 | 0 | 24 |
| Weak disjoint | 24 | 24 | 6 | 0 | 0 | 24 |
| Linear C | 24 | 15 | 6 | 9 | 0 | 15 |
| Reverse AB | 24 | 24 | 6 | 0 | 0 | 24 |
| Stationary | 24 | 15 | 6 | 9 | 0 | 15 |
| **All** | **120** | **102** | **30** | **18** | **0** | **102** |

No gate closed with a birth at the final or penultimate visit. Counts are per seed and law. The laws share underlying draws and pre-onset histories.

## Reconstruction

Write \(z\) for the signed input on visit \(b+1\), \(r=y-p\) for its issued residual, \(c=1/\sqrt{11}\), \(d=0.1rc/\sqrt{1+r^2c^2}\) and \(a=c-0.1(10^{-4})c/\sqrt{1+(10^{-4}c)^2}\). A newborn factor anchored at \(k\) writes \(ad\,z_i z_j\) on an incident edge \((i,j)\), and \(d^2 z_i z_j\) on a disjoint edge. The explicit arm writes \(0.1r z_i z_j/\sqrt{1+r^2}\) on the confirmed pair and zero on every other edge. These expressions use fresh unit accumulators and the registered coordinate update. [Optimizer derivation](OPTIMIZER.md)

The checker verifies the archived freeze, metadata and five ledger hashes. For each stream it reconstructs the named endpoints, decodes the feature masks, checks the input digest, and verifies the forecast and coefficient digests of all four arms. It reproduces the assigned endpoint and blind coordinate from the registered route seeds and checks them against the birth record, concluding probe ID and terminal evidence. Every gated trajectory matches the archived rank-one probabilities and both coefficients through \(b+1\), or the horizon if censored. Each \(b+1\) issued residual uses the logged probability. Applying the logistic function to the logged parent logit reproduced that probability within \(5.56\times10^{-17}\).

| Maximum absolute coefficient error | AB | CD |
| --- | ---: | ---: |
| Selected factor | \(1.109\times10^{-16}\) | \(1.735\times10^{-18}\) |
| Blind factor | \(1.109\times10^{-16}\) | \(8.674\times10^{-19}\) |
| Explicit pair | \(5.551\times10^{-17}\) | 0 |

## First CD update after a correct strong-shift confirmation

Of the 24 strong-shift streams, six gates opened before onset and 17 opened after onset on CD. One opened after onset on another pair. The table restricts all three arms to the same 17 CD confirmations. For this law the planted CD coefficient is negative. The selected coordinate was C in ten streams and D in seven. The blind coordinate was fixed at feature index 2 for route zero and happened to lie on CD in two streams.

| Newborn and subset | Births | Mean CD coefficient written | Negative CD updates |
| --- | ---: | ---: | ---: |
| Selected factor, all confirmed CD | 17 | −0.00214537 | 12 / 17 |
| Explicit pair, same births | 17 | −0.02057599 | 12 / 17 |
| Blind factor, same births | 17 | +0.00003740 | 9 / 17 |
| Blind factor, coordinate disjoint from CD | 15 | +0.00004909 | 8 / 15 |

The selected and explicit CD updates had the same sign in each of the 17 streams. Their per-birth magnitude ratio (selected divided by explicit) averaged 0.09824, ranging from 0.09124 to 0.11689. Both signs follow the same \(r z_Cz_D\), while the per-coordinate AdaGrad denominators differ. In the 15 births with a disjoint blind anchor the CD contribution was nonzero in **all 15**, ranging from −0.00065320 to +0.00043272. Its sign follows \(z_Cz_D\) because \(d\) is squared. The sample average is conditional on the observed confirmations, parent forecasts and next labels. A zero population mean in the idealized fair-parent example is consistent with these nonzero sample updates. [Population and sample distinction](GEOMETRY.md)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_11/theory/check_first_label.py
~~~
