# How much loss can one issued correction add?

Fix an issue with $N\ge1$ intended hours. The bank probability $q_i$ and grown probability $g_i$ are both strictly between zero and one. They are the same frozen inputs for all four issuing policies. The registered allowance is $e=\log(21/20)$, the required retained probability of either outcome relative to its bank probability is $h=\exp(-e)=20/21$, and $a=1-h=1/21$. All prices here are excess **summed marginal Bernoulli log loss over the same hours and labels**. [Registration](../BRIEF.md)

## A single hour

Write $p=(1-u)q+ug$, $0\le u\le1$, and $M_p(1)=p, M_p(0)=1-p$. The realized excess is $d_y=\log[M_q(y)/M_p(y)]$. When $g>q$, the adverse label is zero. Its probability falls from $b=1-q$ to $b'=(1-q)-u(g-q)$. When $g<q$, the adverse label is one and its probability falls from $b=q$ to $b'=q-u(q-g)$. Set $s=|g-q|/b$ in these two cases and $s=0$ on a tie. Then
$$
\min_y\frac{M_p(y)}{M_q(y)}=1-us,\qquad c(u)=\max_y d_y=-\log(1-us).
$$
The adverse label attains the maximum. The other label gives a strictly negative excess for any actual move. If $p=q$, both labels give zero. The input assumptions give $0\le s<1$.

* **Uniform weight.** For $u=a$ every hour costs strictly less than $e$. The supremum over open-interval inputs equals $e$, as $s\uparrow1$. Any larger fixed weight $u$ fails for some interior $q,g$. Choose $a/u<s<1, q=1/2, g=q+s(1-q)$ and observe zero.
* **Casewise cap.** Requiring $M_p(y)\ge hM_q(y)$ for both labels gives the closed interval $[hq,1-h(1-q)]$. Clipping $g$ to this interval gives the furthest feasible forecast along the segment. With $s>0$ its weight is $u_i^*=\min(1,a/s)$, so the charge is $\min(c_i(1),e)$. If $s=a$, the original candidate is fully served and exactly spends $e$. If $s>a$, the candidate is partly served and exactly spends $e$. For $s<a$ it is fully served with slack. On $g=q$ use weight one by convention and copy $q$. No risk budget or directional exposure is used. All equality statements so far use exact arithmetic.

A positive allowance limits loss without ensuring benefit. On the one-hour design $q=1/2, g=3/4$, the cap issues $11/21$. Outcome zero costs exactly $e$ against the bank. Under the fair generating law the expected excess is $\tfrac12\log(441/440)=0.00113507$ nat. Every positive move here, including the uniform mixture, increases expected loss against the calibrated bank. No assumptions about labels were needed for the upper envelope.

## One weight shared by an issue

Sort the severities $s_{[1]}\ge\cdots\ge s_{[N]}$. The order of prices $c_i(u)$ is the same for every $u>0$. Write
$$
P_m(u)=\sum_{j=1}^m -\log(1-u s_{[j]}),\qquad P_0=0.
$$
For each integer $1\le m\le N$, the largest realized **total** excess over all binary label vectors and all $m$-subsets is exactly $P_m$. For a given subset $S$, its upper endpoint is exactly $C_S=\sum_{i\in S}c_i(u)$. Simply assign every moved row its adverse label. This one full label vector attains the maxima for all fixed subsets simultaneously. To attain $P_m$, select $m$ largest prices, with any choice at the cutoff tie. Equal forecasts impose no restriction on their labels. Conversely, equality requires each selected row to attain its price and, for the unrestricted $m$-subset maximum, the selected prices to sum to $P_m$.

The mean $P_m/m$ is nonincreasing in $m$ because the next price cannot exceed the previous average. The total $P_m$ is nondecreasing. This yields three distinct design requirements.

| Requested protection at mean allowance $e$ | Necessary and sufficient test at weight $u$ |
|---|---|
| Every individual hour, hence every nonempty subset | $P_1(u)\le e$ |
| Every exactly-$K$ subset, or every subset of size at least $K$ | $P_K(u)\le Ke$ |
| The single complete issue of size $N$ | $P_N(u)\le Ne$ |

The exchange of maxima uses the full binary cube as the possible label set. It therefore also covers an outcome-dependent selection of $S$. A specified selector may be unable to attain that maximum. For a known smaller set of admissible label vectors, $C_S$ remains an upper bound, and equality requires an admissible completion achieving the adverse labels on the moved selected rows. No stochastic independence assumption enters this argument.

The greatest hourly-capped common weight is $u_1=\min(1,a/s_{[1]})$ if there is disagreement, and one otherwise. For general $k$, define $u_k$ to be one when $P_k(1)\le ke$. Otherwise $u_k$ is the unique interior solution of
$$
\prod_{j=1}^k(1-u_k s_{[j]})=h^k.
$$
The product is continuous and strictly decreasing whenever at least one severity is positive. Thus $a\le u_1\le u_k\le u_N\le1$, with $u_k$ nondecreasing in $k$. A full issue can spend its entire budget at $u=1$ without requiring any numerical solve. Equal positive severities make all these weights coincide. More generally, in the binding hourly case $0<u_1<1$, $u_k=u_1$ exactly when the first $k$ severities all equal $s_{[1]}$. Casewise moves at least as far as the shared hourly rule on every row. A binding subset cap can move further than the casewise cap on expensive rows and less far on inexpensive ones. The extremal property of $u_k$ concerns one common coefficient, with no forecast-accuracy optimality claim.

## Audits of different sizes

The registered $K=\max(1,\lfloor N/10\rfloor)$ uses intended hours before any label or audit join. On any nonempty actual $m$-hour subset $S$ of that issue, compute $C_S$ from the forecasts it really included. If only its size is known, use $P_m$. Without individual prices, the strongest uniform size-only total and mean bounds for the subset-capped arm are
$$
C_S\le P_m\le \max(K,m)e,\qquad \frac{C_S}{m}\le \max(1,K/m)e .
$$
For $m<K$, nonnegative prices give $P_m\le P_K\le Ke$. For $m\ge K$, apply monotonicity of the top mean. To see sharpness for $m\le K$, choose one severity $s\in(1-h^K,1)$, all others zero, and retain $u_K=(1-h^K)/s$. The single disputed row costs $Ke$. To see sharpness for $m\ge K$, choose every severity equal to some $s>a$. Every price is then $e$. Either example can be realized with $q_i=1/2, g_i=q_i+s_i(1-q_i)$. For $m<K$, equality in the size-only total requires $P_K=Ke$ and no positive prices beyond the first $m$. For $m>K$, equality requires every one of the first $m$ prices to equal $e$. For an empty set report total zero and an undefined mean.

Two issue summaries already sharpen the short-audit bound. If the largest price is $c_{[1]}$ and the $K$th price is $c_{[K]}$, any $m\le K$ selected hours cost at most $\min\{m c_{[1]},\,Ke-(K-m)c_{[K]}\}$. Every omitted member of the first $K$ costs at least $c_{[K]}$. Sorting the actual prices gives the exact size-only bound $P_m$.

* **An identified set or a partially measured set.** If the two marginal forecasts on a fixed set $S$ are frozen, define $b_i^- =\min_y d_{iy}$. The smallest interval containing every possible total excess is $[\sum_S b_i^-,\ C_S]$. Intermediate totals can be discrete. For a subset $O\subseteq S$ with known outcomes, take its realized excess and add each endpoint sum over $S\setminus O$. The same endpoint method prices a difference between any two frozen probabilities by taking the logarithm of the likelihood ratio $M_{\rm comparator}/M_{\rm issued}$. The two policies must use the same hours. Differences in busy hits on different selected schedules have a separate estimand.
* **Several issues.** Add the $C_{S_t}$ of their actual selected rows. A sufficient rule for a pooled mean at most $e$ is $m_t\ge K_t$ in every nonempty selected issue. Aggregate size alone does not suffice. On two 30-hour issues with $K=3$, take one $3e$-priced row of the concentrated example and five $e$-priced rows of the homogeneous example. Six selected hours can then cost $8e$. Additive upper bounds hold even for adaptive sequences of issued forecasts. An across-time assertion that both extrema can be attained on a single counterfactual path additionally requires the proposed completion to preserve those forecasts, or an explicit argument on the resulting adaptive path.
* **Which risk is shared.** For any common generating probability $r_i$, conditional expected excess on a fixed design and fixed set is the sum of $(1-r_i)d_{i0}+r_i d_{i1}$. Only the marginal means conditional on that information are needed. For an outcome-selected set, the pointwise envelope persists, but unconditional marginal means cannot generally be inserted after selection. Summed marginal log loss does not in general score the joint time-series likelihood. Within an hour, if both bank and issued forecasts use the same bank conditional $Q(B\mid A)$, full $(A,B)$ likelihood ratios equal their $A$ likelihood ratios on every atom of positive bank mass. A $B$-only likelihood ratio is a bank-posterior-weighted average of the two $A$ ratios and also satisfies the envelope. If the conditional changes, a bound on $A$ alone need not bound joint loss.

## Numerical certification

Compute prices using the original unrounded probability inputs. For small movements, use $-\operatorname{log1p}(-us)$. Near a completely removed adverse mass, compute its log ratio directly from the original adverse bank and candidate masses $b,t$, using $(1-u)b+ut$ or log-sum-exp. For example, $q=0.5, g=10^{-300}$ has finite endpoint excess although computing $(q-g)/q$ in binary64 rounds the severity to one. Return the original $q$ on exact ties and the original $g$ when fully serving. Avoid evaluating $q+(g-q)$ as a substitute for copying $g$.

Once the largest severities are identified, a binding root needs only their $k$ terms per bisection step. Retain a feasible lower endpoint $l$ and an infeasible upper endpoint $r$. In exact arithmetic the coefficient uncertainty is at most $r-l$, and the unused total budget satisfies
$$
0\le ke-P_k(l)\le P_k(r)-P_k(l)\le(r-l)\sum_{j=1}^k\frac{s_{[j]}}{1-rs_{[j]}} .
$$
Record the achieved excess against budget as well as any positive numerical violation at the probabilities actually returned. A root tolerance alone does not certify those probabilities.

There is a concrete representability issue. Set $U=2^{-53}, q=1-11U, g=1-U$. The exact casewise upper bound is $q+(11/21)U$. Nearest binary64 moves a full $U$, costing $\log(11/10)=0.09531018$ on zero, above $e=0.04879016$. The largest feasible binary64 forecast here is $q$. Even a uniform mixture can have this problem. With $q=1-12U$ and the same $g$, rounding the exact uniform forecast costs $\log(12/11)=0.08701138$. For literal stored-probability certification, rounding an exact protected interpolation inward toward $q$ can only reduce each row's worst price. For common weights, this certifies a discretization of the real-valued common-coefficient rule. Rechecking or reducing the common coefficient using the actual returned probabilities also works, with the rounding convention recorded. When represented values may change the order of nearly equal prices, calculate the final largest-$K$ check on the actual probabilities. For finite binary64 inputs the represented fractions are exact rationals, and the product-of-ratios test against $(20/21)^k$ offers an independent reference without subtracting two nearly equal logs. The production interface reports nominal and effective weights separately and guards the emitted direct-A probabilities. At an extreme subnormal marginal, underflow in an auxiliary joint cell can break the exact-arithmetic cancellation for a jointly scored label. [Transformer API](../prototype/API.md)

Run `python3 -B research/growth_coordination_20261120/round_26/theory/check_envelopes.py` from the repository root. It exhausts 3,968 subset/label completions at four weights on a five-row rational fixture with opposing directions, a severity tie and a zero move. It checks both endpoints, every maximizing assignment, every subset size, exact feasibility brackets, both 30-hour sharpness constructions, the shared-conditional lift and the floating-point witnesses. The five-row exercise varies mathematical $k$ from one to five. Only the 30-hour examples use the registered $K=3$. [Independent executable](check_envelopes.py)
