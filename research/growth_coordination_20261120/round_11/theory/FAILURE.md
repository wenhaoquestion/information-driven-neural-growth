# A correct pair confirmation can open an unproductive factor

On a stationary five-bit law with two disjoint interactions, the registered gate can confirm a genuinely missing pair and seed a correct endpoint, yet the resulting factor can increase expected loss on the next two visits. The explicit pair opened at the same review reduces expected loss. Under a stronger interaction the selected factor helps, and the explicit pair helps more. Both statements condition on the same specified, positive-probability history. [Executable certificate](check_failure.py) · [Public birth interface](../prototype/API.md)

## Population and confirming history

Let the signs \(Z_0,\ldots,Z_4\) be independent fair signs, take external base \(1/2\), route 1, and use all ten eligible pairs. Draw visits independently, from the first warm visit onward, with

\[
q_b(z)=\Pr(Y=1\mid Z=z)=\sigma(1.2z_2z_4+bz_0z_1).
\]

Consider \(b=0.22\) and \(b=1.2\). The specified history has eight consecutive balanced cubes of 32 visits. Start from the lexicographic list of binary inputs and shuffle that list in place for each cube using Python's generator seeded at 503. On the first six cubes, supply the label \(1\{z_2z_4=1\}\) and use those 192 visits as warm data. On the last two, supply \(1\{z_0z_1=1\}\) during deployment. Each specified input-label pair has probability at least \(1/[32(1+\exp(1.2+b))]\). The event comprising the entire ordered history therefore has positive probability under each stationary law. Conditioning on this event leaves all subsequent visits independent with the original law.

The native rank-one head trains on every history label. Its effective coefficients immediately after the 64th deployment update are 1.229427794493 on (2,4) and 0.000005208099 on (0,1). Its prescribed opening probe (0,1) reaches log evidence 48.080817032440 against a threshold of \(\log 10\). All three gated heads open. The selected coordinate is 1 and the registered blind draw is 3. This example exercises the cold opener; scored re-nominations play no role. [Optimizer](../../round_10/prototype/factor_head.py) · [Gate and endpoint assignments](../prototype/API.md)

The confirmed edge improves the incumbent's population log loss. Holding all other coefficients fixed, adding \(b z_0z_1\) reduces loss by 0.004369593557 at \(b=0.22\) and 0.125175296802 at \(b=1.2\). Even the gate's actual \(+1\) offset reduces loss by 0.121376433502 for the strong law. On the weak law that offset increases loss by 0.047922118217, despite passing on the specified history. A correct edge and a well-sized fixed offset are distinct claims.

## Conditional expected loss of the actual updates

The first post-review forecast agrees on every input across the four interventions. Its newly revealed label trains all live parameters. The table gives the expected log loss, in nats, of the **second post-review forecast**, averaging over both fresh inputs and both fresh labels. The first forecast's equality makes each difference exactly the difference in total expected loss over the two visits as well.

| True (0,1) coefficient | Continue rank one | Selected factor, anchor 1 | Blind factor, anchor 3 | Explicit pair (0,1) |
| ---: | ---: | ---: | ---: | ---: |
| 0.22 | 0.544264829603 | 0.544283017237 | 0.544318892641 | 0.544247793042 |
| 1.20 | 0.615232958661 | 0.614268875465 | 0.615296734079 | 0.611743402444 |

At \(b=0.22\), opening the selected factor costs 0.000018187634 nats compared with continuing rank one. Opening its explicit pair instead saves 0.000017036561 nats. At \(b=1.2\) the selected factor improves on rank one, yet costs 0.002525473021 nats relative to the explicit pair. The blind anchor costs expected loss relative to the parent under both laws.

To calculate the table, let \(p_H(x)\) be the first common probability after the confirming history. Update the retained parameters of the rank-one head exactly once on each possible \((x,y)\) using its native scalar main accumulator and coordinate factor accumulators. Let \(p^h_{xy}(u)\) be the resulting second probability for intervention \(h\). With \(\ell(q,p)=-q\log p-(1-q)\log(1-p)\), its risk is the finite sum

\[
R_h=\frac{1}{32^2}\sum_{x,u}\sum_{y=0}^1
 q_b(x)^y(1-q_b(x))^{1-y}\,\ell(q_b(u),p^h_{xy}(u)).
\]

The checker independently adds each new parameter's registered update to the native parent branch, then replays each branch through public commissioning, forecasting and updating. All 8,192 second logits agree exactly. For the eight displayed risks, 30-decimal interval arithmetic encloses the finite sum using the **issued probabilities** within \(10^{-12}\) of the tabulated values. [Reproduce the calculation](check_failure.py)

## What being disjoint implies

On this cube the population main-effect correlations \(E[(Y-1/2)Z_j]\) vanish by simultaneous sign reversal. The pair correlation \(E[(Y-1/2)Z_0Z_1]=[\sigma(1.2+b)-\sigma(1.2-b)]/2\) is positive. Seeding an endpoint exposes this pair in a first *parameter derivative*, even though every first-degree *feature correlation* is zero. Seeding coordinate 3 exposes only the pairs incident to 3. At an ideal incumbent using only the old pair, the expected likelihood gradient on each of those directions vanishes by flipping \(Z_3\). The fitted incumbent in the table evolves under its actual optimizer and can break this symmetry.

The sample update can still create a coefficient on the disjoint pair. From \(v=ce_k\), \(c=1/2\), with fresh unit accumulators and residual \(r=y-p_H(x)\), write \(a=0.1rc/\sqrt{1+r^2c^2}\). After one update, each nonanchor entry equals \(a x_kx_j\), and the anchor equals \(c-0.1(10^{-4})c/\sqrt{1+(10^{-4}c)^2}\). At \(k=3\) the new factor's coefficient on (0,1) equals \(a^2 x_0x_1\), already nonzero on every sample because \(0<p_H(x)<1\). Its sign on that update is set by the input. The explicit coefficient uses the signed residual directly. Later labels can train either factor on the target. The certificate establishes a finite conditional cost and gives no frequency or long-horizon ranking. [One-step derivation](../../round_10/checks/factor_birth.md)

Run the full certificate from the project root.

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_11/theory/check_failure.py --certify
~~~
