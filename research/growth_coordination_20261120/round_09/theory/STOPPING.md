# What a low-evidence stop says about one pair

With a perfectly calibrated parent, a discarded probe has at most a **1/196** conditional probability of recovering to the admission threshold if continued. With the correct nonzero offset on the grid, the probability of discarding that probe is at most **1/4** from its start. The hypotheses and the conditioning events differ. A rare low crossing under a strong real signal can be followed by a very likely recovery. [Registered decisions](../BRIEF.md) · [Prototype interface](../prototype/API.md)

## One cold probe, including its counterfactual continuation

Work conditional on the history at the probe's start, including the candidate choice. Before label $Y_t$, its sign $v_t=z_i z_j$ and the backbone forecast $p_t\in(0,1)$ are known. The backbone can update from past observations. For $d\in\{-2,-1,1,2\}$, put $q_{d,t}=\sigma(\operatorname{logit}p_t+d v_t)$, write $p[y]=p^y(1-p)^{1-y}$, and set

$$
R_d(n)=\prod_{t=1}^n\frac{q_{d,t}[Y_t]}{p_t[Y_t]},\qquad
E_4(n)=\tfrac14\sum_d R_d(n),\qquad E_5(n)=\tfrac15(1+4E_4(n)).
$$

Let $D$ be the event that $E_4\le l=1/16$ on an eligible visit from 8 through 63, and let $\tau$ be the first such visit on $D$. Admission requires reaching visit 64 and $E_4(64)\ge u=49/4$, exactly equivalent to $E_5(64)\ge10$. Imagine continuing this **same** candidate and the specified predictable backbone after a drop, just for evaluating what its original 64-visit test could have done. The deployed scheduler actually devotes the next eligible visit to another candidate. All statements about recovery use the continued probe.

**Calibrated null.** Suppose the conditional law of every label, given the past and current covariates, is Bernoulli$(p_t)$. Each $R_d$ is then a nonnegative unit-initial martingale by normalization of the numerator. So is $E_4$. The maximal inequality bounds the probability of any crossing of $u$ in the cold probe by $1/u=4/49$. The final admission rule with early stops is a subset of this event. At a stopped history on $D$, apply the same inequality to the continuation divided by its current value.

$$
\Pr_0\!\left(\max_{\tau\le s\le64}E_4(s)\ge u\mid\mathcal F_\tau\right)
\le E_4(\tau)/u\le l/u=1/196 .
$$

Thus the probability, from the probe's start, of an early drop *and* a fixed-duration admission on that same path is at most $\Pr_0(D)/196$. This does not give a deployment-level comparison between two schedulers, whose later candidates and learned coefficients can differ.

**One included alternative.** Suppose the true conditional law throughout the probe is $q_{d,t}$ for one fixed nonzero $d$ on the grid. Then $1/R_d$ is a unit-initial martingale under this law. Dropping forces $R_d(\tau)\le4E_4(\tau)\le1/4$. Consequently $\Pr_d(D)\le1/4$ by the maximal inequality. An attempted pair can also reach 64 and fail the admission threshold without ever dropping. The one-quarter result concerns early dismissal only.

**Latent mixture.** For a likelihood comparison, give the parent law $P_0$ and the four alternatives $P_d$ the same conditional covariate-generation rule and predictable action rule. Draw $d$ uniformly once for the probe, forming $\bar P=\frac14\sum_d P_d$. On every prefix its likelihood ratio against $P_0$ is $E_4$. At the bounded stopping time given by the first drop or the terminal review, change of measure yields

$$
\bar P(D)=\mathbb E_0[{\bf1}_D E_4(\tau)]\le\tfrac1{16}P_0(D),\qquad
P_d(D)=\mathbb E_0[{\bf1}_D R_d(\tau)]\le\tfrac14 P_0(D).
$$

The $1/16$ is an average over four fixed-within-probe alternatives. Arbitrarily switching the true offset after each label defines a different distribution.

## An early drop that would later pass

For an explicit comparison, keep the parent fixed at $1/2$ and draw independent matches of the label with the candidate sign with probability $\sigma(\beta)$. After $k$ matches in $n$ visits,

$$
R_d(n)=\exp\{d(k-n/2)-n\log\cosh(d/2)\}.
$$

Alternating matches and mismatches for 18 visits first triggers a drop at $k=9$, with $E_4=0.05774706$. The original 64-visit test passes exactly when the final count is at most 20 or at least 44. Given this precise stopped prefix, let $X\sim\mathrm{Binomial}(46,\sigma(\beta))$. Its recovery probability is $\Pr(X\le11)+\Pr(X\ge35)$. This is **0.00053559** under the null and **0.99353688** under $\beta=2$. For example, 46 subsequent matches give a final count of 55. The small *unconditional* chance of stopping under the strong included signal is compatible with a large chance of recovery on this particular stopped history. [Full path enumeration](check_paths.py)

Some late drops make recovery impossible even on favorable labels. On every visit the realized-label probability ratio for an offset of magnitude at most two is at most $\exp(2)$, since the Bernoulli log likelihood has logit derivative of absolute value at most one. The ratio $E_4(t+1)/E_4(t)$ is a weighted average of these factors. Starting at $E_4\le1/16$ requires a growth factor of at least 196. With two or fewer visits left this exceeds $\exp(4)$. At constant parent $1/2$, the corresponding per-visit maximum is $2\sigma(2)$, so at least ten remaining visits are necessary.

## Misspecified parents and repeated probes

The constant-parent example also quantifies a weak off-grid signal. At $\beta=0.75$, the exact drop probability is **0.28735589**, exceeding one quarter. The fixed-duration admission probability is 0.50295815 and the early rule admits with probability 0.47212535. Leaving the grid affects dismissal and final admission differently. These numbers pertain to the constant-parent model. The registered backbone learns throughout the probe. [Exact binomial-path calculation](check_paths.py)

A misspecification bound is possible when the discrepancy is known. Suppose the true conditional label logit is within $\epsilon$ of $\operatorname{logit}p_t+d v_t$ for the same included $d$ throughout the 63 visits that can affect $D$. Give both laws the same covariate kernel. The curvature of the logistic log partition is at most $1/4$, so one step's relative entropy is at most $\epsilon^2/8$. The chain rule and Pinsker's inequality give

$$
P_{\rm true}(D)\le \min\{1,\ 1/4+\epsilon\sqrt{63}/4\}.
$$

A sharper value follows from binary data processing. If $P_{\rm true}(D)\ge1/4$, then $D_{\rm Bern}(P_{\rm true}(D)\Vert1/4)\le63\epsilon^2/8$. For $\epsilon=0.25$ this gives 0.723149 as an upper bound. A generating interaction coefficient close to a grid point does not establish the required approximation when the learned parent is itself miscalibrated. Neither admission nor early rejection certifies future predictive value.

The probes start adaptively. The per-probe null guarantee holds conditional on any start where its null assumptions hold prospectively. With a deterministic upper bound of $M$ potential null trials, a union bound gives $\min(1,4M/49)$ for any null admission. More generally, sum the conditional admission bounds over *started* eligible trials, taking expectations. Conditioning only on the observed count that survived to their terminal reviews can select unusually strong evidence. Fixed cutoffs, extra trials opened by redirection, and competition for four served slots all matter. Repeated independent constant-parent null probes each have positive acceptance probability, so repeating them indefinitely until the first pass yields an eventual false admission with probability one. The fixed threshold gives no lifetime error budget.

Likewise, if the same included signal remains valid and gets $m$ fresh trials under the same prospective conditions, iterated conditioning bounds the joint event of $m$ starts and early drops on all $m$ by $(1/4)^m$. This does not bound the probability of $m$ terminal misses or ensure that the schedule offers $m$ trials before saturation or a regime change. An early drop releases visits for another candidate. It need not reduce the number of per-row shadow forecasts while the route keeps searching.

To reproduce the constant-parent probabilities, run the standard-library path enumeration from the project root.

~~~sh
python3 -B research/growth_coordination_20261120/round_09/theory/check_paths.py
~~~
