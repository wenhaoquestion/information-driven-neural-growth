# What one residual can recover after a pair wins commission

With the correct warm coefficient \(+AB\), generating children of \(AB\) preserves the full population benefit of the shared triple \(-ABC\). When the new triple is \(-ACD\) or \(-CDE\), the restriction costs **0.087945102 nat per changed row**, or **900.56 expected nats over 10,240 rows**, relative to the best flat triple. If the new term is the pair \(-CD\), only the pair-residual arm and the named-term control among the adaptive libraries can recover the complete truth at this anchor. These are optima available immediately after the change. The gate, delay and finite search histories determine when a model actually serves an optimum. [Registered laws and arms](../BRIEF.md) · [Numerical population checker](check_population.py)

## Risk for every anchor, including a wrong one

Write \(M\) for the main coordinate, \(h=0.4L+0.65M\) for the base logit, and \(U=AB\) for the warm interaction. \(L\) and the twelve coordinate signs are independent and fair. In the four changed laws let \(V\) be the **unsigned** new product. The true probability is \(p_*=\sigma(h+U-V)\). The stationary and pre-change laws have \(p_*=\sigma(h+U)\). For a coordinate subset \(I\), \(W_I\) denotes the product of its signs. A commissioned pair contributes \(aW_I\) and a residual contributes \(bW_J\), with zero for an empty slot. Nonempty slots use distinct physical terms. Put \(\psi(x)=\log(1+e^x)\), \(R_0=E[\psi(h)-p_*h]\), and \(\mu_I=E[p_*W_I]\) for nonempty \(I\). For any real coefficients,

\[
 R(aI,bJ)=R_0+C_{|a|,|b|}-a\mu_I-b\mu_J,\qquad
 C_{x,y}=E[\psi(h+xS+yT)-\psi(h)],
\]

where \(S,T\) are independent fair signs independent of \(h\). An absent slot contributes zero to each linear term. Subtract the true expected log loss \(H_*\) to obtain mean Bernoulli KL divergence.

**Why the curvature reduction works.** Each candidate sign is fair and independent of \(M\). Distinct sign products are independent, but they need not be jointly independent of \(M\). The only dependent case is \(W_J=MW_I\), where the triple consists of a pair and the main coordinate. This follows because products multiply by symmetric difference of their index sets. In this case the three signs \((M,W_I,W_J)\) are uniform on the four configurations with product \(+1\). Simultaneous negation makes them uniform on the four configurations with product \(-1\). Averaging these two laws preserves the expected softplus because \(\psi(x)=x/2+\log(2\cosh(x/2))\), the logit is centered, and the independent exogenous sign \(L\) is symmetric. Their average is the uniform eight-point distribution. This establishes the reduction even for the exceptional triple. Conditional on one main-coordinate stratum, its dependence remains.

**Which terms correlate with the outcome.** On each changed law \(M,U,V\) are independent fair signs. A character outside their binary span has conditional mean zero given all three. After averaging \(L\), \(p_*-1/2\) is odd under joint reversal of \(M,U,V\), which makes its even-order moments vanish. The four remaining moments from the 16 equally weighted \((L,M,U,V)\) configurations are

| Character | \(M\) | \(U\) | \(V\) | \(MUV\) |
|---|---:|---:|---:|---:|
| \(E[p_*W]\) | +0.111533485 | +0.179062630 | −0.179062630 | +0.039942215 |

The last column matters when working with arbitrary warm pairs. On the shared law \(MUV=MC\), an eligible pair with a positive outcome moment although its logit coefficient is zero. On the one-overlap, disjoint and lower-order laws the same product has degree four, six and five, respectively. Those libraries have no such term. In the stationary law only \(M\) and \(U\) have nonzero moments, +0.124141544 and +0.207482196. The stable base risk and entropy are 0.652274561 and 0.551382712 nat per row. All four changed laws have base risk 0.663593864 and entropy 0.503176479.

## The common oracle rule and the price of missing a triple

For each registered anchor magnitude \(x\), the following entries are the cost of adding the indicated magnitude at a fixed anchor, before crediting its outcome moment. The last column subtracts the unit cost from the absolute changed-law moment of a true term.

| \(x=|a|\) | \(C_{x,0.5}-C_{x,0}\) | \(C_{x,1}-C_{x,0}\) | Benefit of the correct unit \(B_x\) |
|---:|---:|---:|---:|
| 0 | 0.027195894 | 0.106590347 | 0.072472283 |
| 0.5 | 0.026099280 | 0.102475754 | 0.076586876 |
| 1 | 0.023081301 | 0.091117528 | 0.087945102 |

Take any eligible true signed unit as the residual. If several are available they tie. If none is available, empty is the unique minimizing residual. Indeed a true unit gains more than a true half at every listed anchor size, using the moment 0.179062630, or 0.207482196 in the stable phase. Even the most favorable half-sized \(MC\) gains only \(0.5(0.039942215)=0.019971107\) from its label correlation, below the smallest half-step cost. A full \(MC\) also costs more than it gains. The discrete coefficient grid matters to this conclusion.

Consequently the generated-triple oracle's loss minus the flat-triple oracle's loss on any triple law is exactly

\[
 B_{|a|}\,\mathbf 1\{V\text{ is absent from the generated library}\}.
\]

This holds for every signed commissioned pair and for an empty anchor. The inherited cost of freezing an incorrect term cancels from this contrast. For the served generator, coverage requires a nonempty anchor physically contained in \(V\). For the shifted generator apply the cyclic shift in the *original* coordinate order before checking containment. For the ranked generator use the warm nonempty winner \(P\). If the served anchor is empty, the ranked generator may still recover \(-V\) while \(+U\) is missing. If the anchor is nonempty the ranked and served libraries agree. On the stationary and lower-order laws all three generated libraries and flat have empty as their best triple. [Native library definitions](../prototype/API.md)

The next table shows changed-law excess risk above truth. The two columns give the best risk when no true signed residual is accessible and when at least one is accessible. Here \(W\) is any zero-moment pair. On the lower-order law, a warm coefficient on \(CD\) can be read as an equally strong coefficient on its oriented true term \(-CD\). The \(MC\) row applies only to the shared law.

| Frozen anchor | No true residual | A true residual is available |
|---|---:|---:|
| Empty | 0.160417 | 0.087945 |
| \(+U\) | 0.087945 | 0 |
| \(+0.5U\) | 0.098082 | 0.021495 |
| \(-0.5U\) | 0.277145 | 0.200558 |
| \(-U\) | 0.446070 | 0.358125 |
| \(\pm0.5W\) | 0.187613 | 0.111026 |
| \(\pm W\) | 0.267008 | 0.179063 |
| \(+0.5MC\), \(-0.5MC\) | 0.167642, 0.207584 | 0.091055, 0.130998 |
| \(+MC\), \(-MC\) | 0.227066, 0.306950 | 0.139120, 0.219005 |

For instance, with \(+0.5U\) on the shared law, the served library admits \(-ABC\) and its best risk remains 0.021495 nat/row above truth. With an unrelated unit pair that happens to be contained in the true triple, the best generated forecast retains 0.179063 excess. Naming the correct residual cannot repair either frozen coefficient. If the anchor is empty, naming a single true unit or choosing it as an unrestricted single-term oracle gives risk 0.591121580. Both true units tie at that risk in the changed phase. The complete two-term truth has risk 0.503176479.

## Whole-function equality and the controls

On the full signed cube the logit difference is a sum of distinct orthogonal characters. Its squared mean is the sum of squared coefficient errors. Since the sigmoid is injective and all inputs have positive probability, exact prediction requires equality of every coefficient.

| True correction | Triple-residual family exact when | Pair-residual family exact when |
|---|---|---|
| \(+U-V\), \(V\) a triple | Anchor is \(+U\) and the library contains \(-V\). | No anchor supplies the triple. |
| \(+U-CD\) | A single frozen pair leaves a second pair missing. | Anchor is \(+U\) with residual \(-CD\), or anchor is \(-CD\) with residual \(+U\). |
| \(+U\) | Anchor is \(+U\) and residual is empty. | Anchor is \(+U\) with empty residual, or empty anchor with residual \(+U\). |

At a fixed anchor the full cube distinguishes all 881 flat states, all 41 states from a nonempty generator, and the sole state of an empty generator. Pair residuals give 261 states at a nonempty anchor and 265 at empty. A fully specified public calendar or a finite feature panel has its own support and can admit equal forecast columns.

The base control serves no correction, while warm-anchor serves only its selected pair. Neither can equal the two-term changed truth. Warm-anchor alone is exact in the stable phase when \(+U\) wins. Warm-two, warm-child and warm-flat serve the *particular residual selected at commission*. Their loss follows the first formula with that fixed entry throughout. Exactness requires that entry to be the residual shown in the table. Immediate flat reselection shares flat's attainable functions. The prototype's named control is told the physical new term and still has to select among its four coefficients and empty, pass a future test, and wait for release. With a hypothetical instantly optimal choice, it adds \(-V\) whenever physically legal. The lower-order law excludes \(CD\) as a residual if \(CD\) itself is frozen, even with another coefficient. [Native named arm](../prototype/study.py) · [Prototype population audit](../prototype/population.py)

For a data-selected anchor with IID future inputs given the hidden mapping and warm history, averaging the oracle formula over the actual joint commissioning distribution of \((a,I,P)\) gives the expected approximation cost. On any fresh block the risk of a selected residual equals the library minimum plus its nonnegative selection excess. A pairwise comparison of actual algorithms also includes the difference of those selection excesses, which can favor either arm.

## Verification

The checker sums conditional Bernoulli losses over all 8,192 exogenous-sign and feature configurations and all 302,369 legal anchor/residual states in each law. It computes the sign-cell counts and positive-label masses directly from the cube, independently of the reduced curvature and target moments. For each of 265 signed or empty anchors it checks every minimizing residual of all 66 generator libraries, the flat and pair libraries and the named control. A separate comparison with the prototype’s Walsh-transform implementation checks every legal residual at seven anchors per law, including empty, wrong-sign, half-strength, main-coordinate and induced-pair cases. The canonical coordinates used for display preserve the five overlap patterns. The shifted generator must be evaluated under each seed’s own coordinate labels. [Executable receipt](check_population.py)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_16/theory/check_population.py
~~~
