# How often does the controlled warm cut freeze the wrong pair?

Under the registered IID warm law, a wrong physical parent or an empty parent has probability below **\(2.08\times10^{-8}\)** on the delayed clock and **\(1.84\times10^{-8}\)** on the prompt clock. Choosing the right pair at only half strength is much more likely. An importance-sampling calculation puts the probability of *any* incorrect signed warm anchor between **0.1409% and 0.1526%** with 23 arrived blocks, and between **0.1368% and 0.1482%** with 24. The two intervals have joint Monte Carlo confidence of at least 99%, up to numerical precision. These are prospective probabilities over repeated controlled warm samples with fixed coordinates. The 24 registered seeded outcomes have their own realized anchors. [Warm selection implementation](../prototype/generator_head.py) · [Executable calculation](check_commission.py)

## A bound for all warm competitors

Write \(U=z_1z_2\) for the true unit pair and \(h=0.4E+0.65z_0\). Condition on the shuffled coordinate assignment. Every warm row has independent fair coordinates, and its outcome has probability \(\sigma(h+U)\). Feedback at the first scored issue supplies \(m=23\) complete blocks at lag two, or \(m=24\) at lag one. Their 64 rows all have valid labels. A block of age \(j\) receives weight \(w_j=2^{-j/4}\). The original warm score accumulates block **sums** relative to the shared base. Consequently the score difference between a fixed rival \(b\) and \(U\) is

\[
 Z_b=\sum_{j=0}^{m-1}\sum_{i=1}^{64}w_j
 \log\frac{P_b(Y_{ji}\mid X_{ji})}{P_U(Y_{ji}\mid X_{ji})}.
\]

The native cut rounds the two accumulated scores to twelve decimals before applying its ID tie break. A rival can win in the mathematical rule only if \(Z_b\ge-\epsilon\), for \(\epsilon=10^{-8}\), allowing more than a full rounding unit. Conversely \(Z_b>\epsilon\) is sufficient to displace the signed truth. The calculation uses real-valued logistic probabilities and a numerical buffer, without assuming a platform-wide error bound for arbitrary implementations.

For \(a>0\) define the one-row moment

\[
 M_b(t)=E_X\sum_{y=0}^1 P_U(y\mid X)^{1-t}P_b(y\mid X)^t .
\]

Independence across warm rows, followed by Markov's inequality, gives

\[
 \Pr(Z_b\ge-\epsilon)\le e^{a\epsilon}\prod_{j=0}^{m-1}M_b(aw_j)^{64}.
\]

The full dictionary has 264 rivals to the true signed entry. Three use the true physical pair with a different coefficient and one is empty. The 65 remaining pairs give 130 rivals of each nonzero magnitude when both signs are counted. For any other physical pair \(W\), the three characters \(z_0,U,W\) are independent fair signs. Their only possible relation would require \(W=z_0U\), which is a triple. The checker also counts every sign cell directly for all 65 choices. Reversing a rival sign preserves its one-row law. These equalities make the following union bound small enough to distinguish choosing a wrong physical pair from shrinking the right one.

| Rival class | Count | 23 blocks, upper bound | 24 blocks, upper bound |
|---|---:|---:|---:|
| Empty | 1 | \(9.981\times10^{-9}\) | \(8.968\times10^{-9}\) |
| Correct pair at \(+0.5\) | 1 | 0.012153 | 0.011844 |
| Correct pair at \(-0.5\) or \(-1\) | 2 | \(3.988\times10^{-19}\) | \(3.119\times10^{-19}\) |
| Other pair, magnitude \(0.5\) | 130 | \(1.079\times10^{-8}\) | \(9.415\times10^{-9}\) |
| Other pair, magnitude \(1\) | 130 | \(1.114\times10^{-14}\) | \(8.944\times10^{-15}\) |

The class limits are rounded upward. The sums use unrounded values. The fixed tilts are 0.9044 for 23 blocks and 0.9069 for 24. The script evaluates the finite products with 50-digit interval arithmetic. Dependence between rivals and between the two clocks does not affect the union bound. The five continuations share one actual warm sample within a seed.

## Resolving the most likely error

For the half-strength rival, let \(z=\log(P_b/P_U)\) on one random row, abbreviating its label and inputs. Within a block of age \(j\), replace the original discrete atom probability \(p(z)\) by \(p(z)e^{aw_jz}/M_b(aw_j)\). Sample all rows in each of 131,072 independent tilted warm histories per clock. For any score event \(D\), the change of measure gives

\[
 \Pr_U(Z_b\in D)=C\,E_{\rm tilt}[e^{-aZ_b}{\bf1}_{Z_b\in D}],
 \qquad C=\prod_j M_b(aw_j)^{64}.
\]

For \(D=\{Z_b>\epsilon\}\) and \(D=\{Z_b\ge-\epsilon\}\), each estimator lies in \([0,Ce^{a\epsilon}]\). Hoeffding's one-sided bound at error probability \(0.01/4\) gives radius \(Ce^{a\epsilon}\sqrt{\log(400)/(2\cdot131072)}\). Use one lower and one upper tail at each of the two clocks. The lower endpoint bounds any signed-anchor mistake because the half rival beat the truth. For the upper endpoint add the deterministic union bound for all other rivals, at most \(2.08\times10^{-8}\). The delayed half-rival estimate was 0.00146714 with radius 0.00005810. The prompt estimate was 0.00142535 with radius 0.00005662. The exact-score and buffered estimates agreed to the displayed precision. [Reproduction and fixed random seeds](check_commission.py)

When a half-strength true pair wins, its generated children have exactly the same physical IDs as the unit pair's children. A captured true triple can then coexist with the wrong frozen coefficient. When empty wins, the served-parent library has no nonempty candidate, while the ranked-generator library can still use the best nonempty warm pair. The finite-cube risk calculation covers both possibilities. Seattle’s warm commissioning scores come from its directional calendar. [Risk conditional on every anchor](POPULATION.md) · [Seattle’s actual two warm cuts](../checks/warm_parent.md)
