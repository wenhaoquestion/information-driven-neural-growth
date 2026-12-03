# What a linear logit can learn from parity

Under the registered parity law, the best main-effects head with the specified baseline has expected loss **0.6785218877 nats per post-change visit**. A head knowing the true interaction and its coefficients attains **0.4145817319**. Adding any subset of the other 65 pair products leaves the first optimum unchanged. The resulting **0.2639401557 nats per visit** is an approximation cost for the intact population law. The learned growing and dense heads also incur estimation loss. [Controlled design](../prototype/PROTOCOL.md) · [Linear backbone](../../round_07/checks/all_bits_model.py)

## One-step prediction with coefficients chosen from the past

Use the study's single route, independent fair signs $Z_1,\ldots,Z_{12}$ and independent fair baseline logit $L\in\{-0.4,+0.4\}$. Fix the distinct IDs of the warm anchor $S$ and hidden pair $A,B$. Write $W=Z_AZ_B$, $v=L+0.65Z_S$ and $p_\pm(v)=\sigma(v\pm1.8)$. The success probability on a post-change visit is $p_W(v)$. The available bits include both $Z_A$ and $Z_B$. The restriction concerns the form of the issued logit. The coefficient on $L$ is fixed at one. All other coefficients may be any real numbers chosen using the past, including the complete warm history.

Condition on this history, $L$ and all signs except $Z_A,Z_B$. Any affine logit using the main effects and arbitrary *wrong* pair products reduces on the remaining four cells to $u=c+aZ_A+bZ_B$. A term such as $Z_AZ_S$ contributes to $a$. In each of the two parity classes the two logits have average $c$. For truth $p$, the conditional expected log loss $\ell(p,u)=\log(1+e^u)-pu$ is convex in the issued logit. Jensen's inequality within each class gives

$$
\mathbb E[\ell(p_W(v),u)\mid L,Z_{-\{A,B\}},\mathrm{past}]
 \ \ge\ \ell(m(v),c),\qquad m(v)=\tfrac12[p_+(v)+p_-(v)] .
$$

Average again over the nuisance signs while holding $(L,Z_S)$ fixed. The remaining logits have mean $L+\beta+\gamma Z_S$ because every other surviving monomial has mean zero. Convexity gives the same lower bound with this mean in place of $c$. Taking just an intercept and anchor already realizes every such reduced logit. Thus both reductions give the exact minimum over the original class, with no bound on coefficient size. Conditioning on a roster selected from earlier labels preserves the argument because the next row is independent of that history.

## Exact minimizing coefficients and risk

Sign symmetry makes the risk even in the intercept $\beta$ for fixed $\gamma$, so an optimum has $\beta=0$. Strict convexity gives a unique anchor coefficient. Its score equation is

$$
\sigma(\gamma+0.4)+\sigma(\gamma-0.4)=m(1.05)+m(0.25).
$$

With $d=m(1.05)+m(0.25)-1$, the left side minus one is $\sinh\gamma/(\cosh\gamma+\cosh0.4)$. Solving gives

$$
\gamma=\log\frac{d\cosh0.4+\sqrt{1+d^2\sinh^2(0.4)}}{1-d}
       =0.3433877494\ldots .
$$

Let $h$ denote binary entropy in nats. Averaging $\ell(m(v),L+\gamma Z_S)$ over the four equally likely $(L,Z_S)$ gives the linear risk $R_1=0.678521887683$. The fully informed risk is $R_*=\mathbb E h(p_W(v))=0.414581731937$. The correct pair represents this law with intercept zero, anchor coefficient 0.65 and pair coefficient 1.8.

Allowing the head to refit a coefficient on $L$ changes this answer slightly. Then $\operatorname{logit}m(v)$ can be fit at all four support points with baseline coefficient 0.5289877308 and anchor coefficient 0.3338147788. The resulting risk $\mathbb E h(m(v))=0.674292497313$ is an attainable relaxation. The registered head's unit baseline coefficient accounts for the remaining 0.0042293904 nats per visit.

## Finite deployment and discovery

Let $N_0$ count post-change forecasts where the true pair is missing or its coefficient is zero **before** that prediction. Conditional on the past on each such visit, the expected excess above the oracle is at least $R_1-R_*$. On every other visit expected excess is nonnegative by propriety of log loss. Summation gives

$$
\mathbb E[L_{\rm head}-L_*]\ \ge\ (R_1-R_*)\,\mathbb E N_0 .
$$

For a main-effects-only model on all 10,240 post-change visits, the right side is **2,702.7472 nats**. The sum may also include the 2,048 earlier deployment visits if the oracle uses the correct earlier law there. A fresh admission on label $t$ gives the new coefficient value zero. Its first gradient uses label $t+1$, and its first possible nonzero contribution is to forecast $t+2$. This representation bound is independent of which candidate passes the block test or whether all slots have already filled.

Under the random-permutation population design, conditional on the anchor, the true pair is uniform among the $\binom{11}{2}=55$ nonanchor pairs and independent of the warm observations. If the warm-only fixed-four roster contains $k$ nonanchor pairs, its conditional probability of including the true pair is $k/55$. The expected post-change excess of this control is therefore at least $10240(1-4/55)(R_1-R_*)=2506.1838$ nats. This averages over hidden IDs and independent rows. For the specified 24 pseudorandom seed replays, the actual roster, coverage and realized losses are measured outcomes. A learned full-pair head contains the oracle but can still incur substantial online loss. In the stationary and linear-change controls, the true coefficients already fit the main-effects class, so the minimum approximation excess there is zero.

## A realized-loss guarantee with no bounded-slope assumption

There is also a weaker bound on the realized excess, simultaneous over post-change prefixes. It avoids assuming bounded per-row losses. For Bernoulli probabilities define the affinity $a(p,q)=\sqrt{pq}+\sqrt{(1-p)(1-q)}$. In the four-cell comparison above, at least one plus-parity forecast probability $q_+$ is at most one minus-parity forecast probability $q_-$, because the two classes have the same average logit. The true probabilities satisfy $p_+>p_-$. Over the constraint $q_+\le q_-$ the maximum of $a(p_+,q_+)+a(p_-,q_-)$ occurs at equality because each term is concave and the unconstrained maxima are in the opposite order. At a common $q$ the maximum by Cauchy–Schwarz is $\sqrt{2+2a(p_+,p_-)}$. Each of the two remaining cells has affinity at most one.

Consequently, on a visit counted in $N_0$, the conditional mean square root of the head-to-oracle observed-label likelihood ratio is at most

$$
\rho=\mathbb E_v\frac{2+\sqrt{2+2a(p_+(v),p_-(v))}}{4}
     =0.963941440699\ldots .
$$

On other visits this conditional expectation is at most one. The ratio $\exp[-(L_{\rm head}-L_*)/2]\,\rho^{-N_0}$ is therefore a nonnegative supermartingale starting at one. The maximal inequality gives, with probability at least $1-\delta$, on every post-change prefix,

$$
L_{\rm head}-L_* \ \ge\ (-2\log\rho)N_0-2\log(1/\delta).
$$

At $\delta=0.05$ this is **746.1311 nats** at 10,240 missing-pair visits. It compares realized sums against the true-law forecast on the same labels. Its coverage is for a specified predictable head. Simultaneous coverage across multiple arms or independent replications requires accounting for those comparisons.

The checker enumerates all 8,192 baseline/bit states. At the analytic optimum it tests all 78 logistic gradients, including the 65 incorrect pair coordinates, then calculates the risks and finite-horizon bounds. [Standard-library checker](check_linear_projection.py)

~~~sh
python3 -B research/growth_coordination_20261120/round_08/theory/check_linear_projection.py
~~~
