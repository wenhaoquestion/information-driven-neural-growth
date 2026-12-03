# When can a served pair grow the right triple?

Keeping the correct warm term $+AB$ and offering one child $ABk$ reduces the search from **880 to 40 signed triple proposals** in 12 coordinates. It retains the entire population improvement if the new signal is $-ABC$. If the new signal is $-CDE$, its optimal decision is to keep the warm forecast. A flat search can recover **0.0879451 nats per row** in either case. The restriction therefore makes a testable assumption about which interactions will appear. [Round-fourteen input law](../prototype/study.py) · [Numerical results](parent_extension.json)

| New signal | Available children | Optimal added term | Expected log loss, nats/row | Excess over Bayes, nats/row |
|---|---|---|---:|---:|
| $-ABC$ | Extend AB | $-ABC$ | 0.503176479 | 0 |
| $-ABC$ | All triples | $-ABC$ | 0.503176479 | 0 |
| $-CDE$ | Extend AB | None | 0.591121580 | 0.087945102 |
| $-CDE$ | All triples | $-CDE$ | 0.503176479 | 0 |

## Where the risk gap comes from

Let $B_0$ be the exogenous fair sign, $H$ the independent baseline coordinate, and $A,B,C,D,E$ distinct fair feature coordinates independent of both. The warm logit is $s=0.4B_0+0.65H+U$ with $U=AB$. The new conditional probability is $p_*=\sigma(s-V)$, where $V=ABC$ or $CDE$. In either law $V$ is a fair sign independent of $(B_0,H,U)$. The held parent coefficient is +1. Each candidate may add one product of three distinct feature coordinates with coefficient −1, −0.5, +0.5 or +1. The no-child state is also available.

Let $m(s)=[\sigma(s-1)+\sigma(s+1)]/2$ and let $H_b$ denote binary entropy in nats. Averaging over the eight equally weighted $(B_0,H,U)$ sign configurations gives Bayes risk $E[H_b(p_*)]=0.503176479$ after also averaging $V$. The fixed warm predictor has risk $E[-m\log\sigma(s)-(1-m)\log(1-\sigma(s))]=0.591121580$. A family containing the true triple attains Bayes risk because it can issue $p_*$ exactly.

For the disjoint law, write $W=Uk$ for a possible child. Given the warm coordinates and any eligible $k$, at least two of $C,D,E$ remain independent fair signs, so $E[p_*\mid B_0,H,U,k]=m(s)$. The derivative of the risk of $s+dW$ at $d=0$ is $E[W(\sigma(s)-m(s))]$. It vanishes for every $k$ independent of $(B_0,H,U)$ by averaging $k$. For $k=H$, simultaneously flipping $B_0,H,U$ leaves $UH$ unchanged and reverses the sign of the residual. The second derivative is strictly positive for all finite $d$, since $W^2=1$ and the logistic variance is positive. Thus even allowing any real child coefficient gives the unique optimum $d=0$ for every available child. The best nonempty registered disjoint-law extension has risk 0.614202881.

An unrestricted recalibration using $B_0,H,U$ and any **one** candidate child could issue $m(s)$, with risk $E[H_b(m)]=0.587471148$. The disjoint gap consists of **0.084294669** nats per row from missing conditional information about the outcome, plus **0.003650433** from the calibration error of the frozen warm logit. The total equals 5.62849 expected nats per 64 independent rows. This calculation fixes the served parent and allows one child. Switching parents, jointly using many children, correlated predictors, or relearning the baseline changes the family.

## Exact chance that a parent can cover a triple

In $d$ eligible coordinates, a given pair extends to $d-2$ triples. An independent uniformly drawn triple has three possible parent pairs, giving coverage probability $(d-2)/\binom d3=3/\binom d2$. In 12 coordinates this is **10/220 = 1/22**, regardless of the distribution of a *single* parent chosen independently of that triple. If the baseline coordinate is excluded from the draw, a parent contained in the remaining 11 coordinates has coverage 9/165 = 3/55. A parent containing the excluded coordinate has zero coverage.

For a particular future signal, the selection probability of each of its three parent pairs adds directly. For example, suppose AB wins the parent slot with probability $\pi$ and on a miss the winner is uniform among the other 65 pairs. Coverage of ABC is $\pi+(1-\pi)2/65$. Coverage of CDE is $(1-\pi)3/65$. Conditional on serving the correct AB throughout, these probabilities become one and zero respectively. These are coverage probabilities only. If another pair occupies the sole warm slot, accurately representing the persistent $+AB$ main correction is a separate requirement.

If all members of a parent set $G$ can propose, count distinct covered triples. With vertex degrees $d_v$ and triangle count $t(G)$, inclusion–exclusion gives $|G|(d-2)-\sum_v\binom{d_v}{2}+t(G)$. Two adjacent parents cover 19 of 220 triples, two disjoint parents cover 20. For $m$ uniformly sampled distinct parents, the probability is $1-\binom{\binom d2-3}{m}/\binom{\binom d2}{m}$. It is 64/715 for two parents in 12 dimensions. A system that permits only the single winner of a parent contest to propose has the single-parent probability when that winner is independent of the future triple.

The reproduction script checked every candidate on all 8,192 equally weighted sign configurations against a separate sufficient-sign expectation. It also counted the parent–triple incidences directly. Candidate counts measure search breadth. Timing, finite-sample selection, validation delays and service outcomes require a separate experiment. [Reproducible calculation](parent_extension.py) · [Computed risks and coverage](parent_extension.json)
