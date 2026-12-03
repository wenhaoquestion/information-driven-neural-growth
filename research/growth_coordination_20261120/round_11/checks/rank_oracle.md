# A sharper population bound for a single interaction factor

Keeping just the original AB interaction and refitting its coefficient and the anchor gives a rank-one predictor with excess log loss **0.11007403 nat per shifted visit** under the strong disjoint law and **0.03006933** under the weak law. Combining this construction with the existing round-eleven lower bounds places the best full rank-one excess over 10,240 shifted visits in **[152.59, 1,127.16] nats** and **[105.50, 307.91] nats**, respectively, with endpoints rounded outwards. The previous constructive upper bounds were 1,199.53 and 313.34 nats. [Previously established lower bounds and warm construction](capacity.md) · [New numerical results](rank_oracle.json)

| Population quantity | Weak CD, −0.6 | Strong CD, −1.2 |
|---|---:|---:|
| Full-information Bayes loss per visit | 0.50709268 | 0.46734416 |
| Existing full rank-one lower bound on excess | 0.01030345 | 0.01490188 |
| Excess for unrestricted probabilities given warm logit and AB | 0.03000652 | 0.10928927 |
| **Excess for refitted logistic AB head** | **0.03006933** | **0.11007403** |
| Excess keeping the warm coefficients on AB and anchor | 0.03059882 | 0.11714080 |
| Fitted intercept, anchor and AB coefficient | 0, 0.61189743, 1.12093454 | 0, 0.51836815, 0.92580771 |

Two disjoint two-coordinate factors can represent the generating logit exactly, so the full-information Bayes risk is attainable at rank two. The refitted AB head is attainable at rank one by setting both AB factor coordinates to the square root of its positive pair coefficient and all other factor coordinates to zero. The general rank-one head also admits larger supports. Its global optimum remains between the capacity lower bound and the new construction. [Registered model and laws](../BRIEF.md) · [Population calculation](rank_oracle.py)

### Solving the one-edge fit

Write $o=0.4B$, let $K$ be the anchor sign, and let $U$ and $V$ be the AB and CD products. Then $B,K,U,V$ are four independent fair signs. The truth is $p=\sigma(o+0.65K+1.2U-\delta V)$ with $\delta=0.6$ or $1.2$. The candidate probability is $q=\sigma(o+c+aK+bU)$. In both expressions the coefficient on the exogenous baseline logit $o$ is fixed at one. The expected logistic loss is the uniform mean of $\log(1+e^\eta)-p\eta$ over the sixteen sign categories, with $\eta=o+c+aK+bU$. [Controlled-study specification](../prototype/PROTOCOL.md)

For $x=(1,K,U)$ the gradient is $E[(q-p)x]$ and the Hessian is $E[q(1-q)xx^\top]$. It is positive definite for every finite parameter vector because $E[xx^\top]=I$ and all fitted probabilities are interior. Simultaneous sign reversal of all four signs exchanges $p$ with $1-p$ and makes the risk even in $c$. Consequently $c=0$ at the unique optimum.

For $s=\pm1$, define $t_s=a+sb$ and $r_s=E_{B,V}[\sigma(0.4B+0.65+1.2s-\delta V)]$. Score balance in the two strata $K=1,U=s$ suffices, since the sign-reversed strata give the same equations. Thus each $t_s$ solves

$$
\frac{\sigma(t_s-0.4)+\sigma(t_s+0.4)}{2}=r_s.
$$

Writing $C=\cosh(0.4)$ and $w=e^{t_s}$ turns this into $(1-r_s)w^2+C(1-2r_s)w-r_s=0$. Its unique positive root gives $t_s=\log w$, then $a=(t_++t_-)/2$ and $b=(t_+-t_-)/2$. These coefficients balance all three score moments and therefore give the global optimum within the AB logistic family. Keeping CD alone instead gives excess 0.12973396 on the weak law and ties AB on the strong law. A product other than AB or CD has zero mean conditional on $B,K,U,V$, so its score at the optimized main-only head vanishes. The same conditional symmetry gives zero scores to all remaining individual coordinates. Thus allowing the other main effects to refit or selecting another single edge cannot improve the AB solution. [Coefficients and CD cross-check](rank_oracle.json)

### Why the conditional oracle is a different bound

With $h=o+0.65K$, the optimal unrestricted probability using only $h,U$ is the mean of $\sigma(h+1.2U-\delta)$ and $\sigma(h+1.2U+\delta)$. It is free to use a separate probability at each of eight input values. The AB logistic fit costs an additional 0.00006281 nat per visit on the weak law and 0.00078476 on the strong law. Those conditional excesses are lower bounds for predictors restricted to this information. Full rank one can also respond to CD or cross products, so its lower bound in the table comes from the pair-coefficient constraint. [Conditional risks](rank_oracle.json) · [Full-family bound](capacity.md)

The code evaluates the closed-form solution with 75-digit decimal arithmetic and verifies the objective a second way. For the fitted probability $q$, let $g=E[(q-p)x]$ and set $r=q-x^\top g$. Orthogonality gives $E[(r-p)x]=0$. With $r$ interior, the Bernoulli entropy inequality gives the global logistic-family lower certificate $E[H(r)+(r-p)o]$. The calculated primal risk and this lower certificate agree within $3.1\times10^{-75}$ nat on both AB fits. All calculations use the registered population laws. The bounds describe known-law representation and omit nomination delay, estimation error and online optimizer dynamics. [Reproducible calculation](rank_oracle.py)
