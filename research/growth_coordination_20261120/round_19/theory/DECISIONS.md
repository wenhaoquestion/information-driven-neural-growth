# Which forecast changes can alter an observer's assignment?

**On the controlled design, every registered conditional tree gives every $V=-1$ hour higher exclusive-event priority than every $V=+1$ hour.** Within that first group, even a one-leaf refit can switch all six selected hours. Conversely, a legal split can gain **1.516 nats in expected joint log score while losing 2.240 expected exclusive hits** on one 64-hour panel. These conclusions follow from the issued probability model and the shift rule. [Registered design](../BRIEF.md) · [Finite calculations](check_decisions.py)

## Ranking hours and choosing directions

Write $t=q_{11}$ for both-busy probability, $d=q_{10}+q_{01}$ for discordance and $u=\operatorname{logit}(q_{10}/d)$. A leaf offset $b$ gives north a share $\sigma(u+b)$ of the discordance. The preferred direction for *both* tasks is north when $u+b>0$ and south when $u+b<0$. At zero use the registered direction tie rank. The hour priorities are

$$
E=d\,\sigma(|u+b|),\qquad B=t+E
$$

for exclusive and busy coverage, respectively. Choosing the best direction at each hour and taking the top $K$ hours maximizes predicted expected hits by an exchange argument. This requires no independence across hours. Taking top $K$ under true probabilities gives the population oracle. If every hour has the same $t$, the two tasks select identical assignments. More generally a pair's strict ordering reverses when the difference in $t$ opposes, and exceeds, its difference in $E$.

For a fixed analysis of two issued trees, first choose each hour's direction under each tree and update that assignment's tie rank. The selected hour set changes exactly when some formerly excluded hour outranks a formerly selected one under the new ordered keys. The directed schedule also changes when a retained hour changes direction. A tie at the cutoff can change which hour wins when a newly chosen direction carries a different hash rank. A sufficient margin test uses $\epsilon_i=d_i|\sigma(u_i+b'_i)-\sigma(u_i+b_i)|$. Each hour priority moves by at most $\epsilon_i$ for either task. Every selected–excluded gap strictly above $\epsilon_i+\epsilon_j$ preserves the hours. Preserving the winning direction on those selected hours also preserves the assignments. The discrepancy is at most $d_i\tanh(|b'_i-b_i|/4)$, by maximizing the sigmoid difference over its midpoint.

Under a common root offset, all breakpoints can also be located analytically. Put $z=e^b$, $a_i=e^{u_i}$ and use $c_i=0$ for the exclusive schedule or $c_i=t_i$ for the busy schedule. Direction changes are possible at $z=1/a_i$. Between successive such points, put $n_i(z)=\max(1,a_i z)$, a fixed affine function on the interval. Hour $i$ ties hour $j$ exactly when

$$
(c_i-c_j)(1+a_i z)(1+a_j z)
+d_i n_i(z)(1+a_j z)-d_j n_j(z)(1+a_i z)=0 .
$$

This is at most quadratic on each interval. Identically zero pieces retain a score tie throughout. Evaluate the prescribed keys at each boundary and keep only crossings that affect the top $K$ or the chosen directions. For a tree edit one can always evaluate its actual two endpoint schedules directly.

## What the controlled aggregate law forces

The registered $V=-1,+1$ signs give discordant probabilities $0.673058,0.293602$ and both-busy probabilities $0.101361,0.487397$. Thus even the *minimum* exclusive priority at $V=-1$ is $0.336529$, above the *maximum possible* $0.293602$ at $V=+1$. With six shifts, a tree can serve a $V=+1$ hour only if fewer than six $V=-1$ hours are available. That has probability $\sum_{j=0}^5 {64\choose j}2^{-64}=4.5014\times10^{-13}$ on an IID fair-sign panel. This ordering applies to tree forecasts on every law, including the volume shift, because their forecast aggregates remain native.

The unedited base's busy priorities order the strata oppositely. The true busy oracle also prefers every $V=+1$ hour to every $V=-1$ hour on all five laws. The true busy-score ranges give the separation directly.

| True law | Busy priority at $V=-1$ | Busy priority at $V=+1$ |
|---|---:|---:|
| Stable or stationary | 0.479738–0.512356 | 0.652453–0.666681 |
| Post-change offsets ±1 or constant +1 | 0.528170–0.646536 | 0.673580–0.725214 |
| Shared volume shift | 0.556909–0.584689 | 0.810857–0.818601 |

The middle row encloses the attained priorities across the listed direction laws. The arbitrary fitted grid admits overlapping busy-score ranges, $[0.437889,0.690586]$ and $[0.634198,0.744429]$. A fitted tree therefore need not preserve the busy oracle's ordering.

**All six hours can switch with one root.** At $V=-1$, $H=+1$ has $u=+0.25$ and $H=-1$ has $u=-0.45$. For $-0.25<b<0.45$ their preferred directions stay north and south. Their exclusive priorities tie at $b=0.10$. With six hours of each kind and 52 hours at $V=+1$, changing the common offset from 0 to the legal $+0.125$ replaces all six south assignments with six north assignments at different hours. The within-hour preferred direction stays unchanged everywhere on the checker's panel.

**An improved forecast can lose hits.** On the heterogeneous law take six hours with $(V,H,A)=(-1,+1,+1)$ and 58 with $(+1,+1,-1)$. This covariate configuration has positive probability. Compare root offset zero with a split on $A$ issuing $-0.5$ on $A=+1$ and $-1$ on $A=-1$. Both functions select the first six hours. At those hours the root chooses north and the split chooses south, giving **3.139005** and **0.899340** expected exclusive hits under the true law. The split loses 0.559916 nats of expected joint log score on those six, gains 2.075690 on the other 58, and earns **1.515774 nats overall**. The true split issuing $+1,-1$ on these branches improves joint score by **2.484815 nats** and keeps the root's six north assignments. The checker evaluates all four true event probabilities. These comparisons concern possible issued functions on the registered grid. Selection and confirmation depend on their historical and future evidence.

A conditional log-score guarantee relative to the *true* direction shares does give a one-sided utility bound when forecast discordance $d_i$ is correct. Put $\Delta_i=d_i\,{\rm KL}(\mathrm{Bern}(s_i^*)\Vert \mathrm{Bern}(\hat s_i))$. For either exclusive direction the per-hour probability error is $\epsilon_i=d_i|s_i^*-\hat s_i|\le\sqrt{d_i\Delta_i/2}$. The inequality follows from the curvature $1/[s(1-s)]\ge4$ of Bernoulli KL in its first argument. Remove assignments common to the forecast and oracle schedules, and let $c_i$ count the remaining assignments on hour $i$ across both. Forecast optimality and Cauchy–Schwarz yield

$$
0\le R_{\rm hits}\le \sum_i c_i\epsilon_i
 \le \sqrt{(\sum_i c_i^2 d_i)(\sum_i\Delta_i)/2}
 \le \sqrt{2K\sum_i\Delta_i}.
$$

Here $c_i\le2$ and $\sum c_i\le2K$. A conditional score alone cannot certify the hour ranking if the discordance masses can be wrong.

## What is identified by two busy marginals?

For marginal busy probabilities $a,b$ any four-state law has $t=P(11)$ in $[\max(0,a+b-1),\min(a,b)]$. Its cells in $(00,10,01,11)$ order are $(1-a-b+t,a-t,b-t,t)$. The north-minus-south exclusive difference is always $a-b$. Thus every compatible law gives the same preferred direction, including the identical tie, on any *fixed* hour. Busy priorities $\max(a,b)$ are fully identified. The sharp interval for best exclusive priority is

$$
L=|a-b|\ \le E=\max(a,b)-t\le U=\min(\max(a,b),1-\min(a,b)).
$$

Independence chooses $t=ab$. It preserves the observed marginal forecast and every busy assignment. For exclusive ranking, the plug-in score minus the true score is $t-ab$, the within-hour covariance. Common covariance across hours preserves every order. With variable covariance any selected–excluded plug-in score gap exceeding the difference of their covariances in the adverse direction preserves that ordering.

These identities use real arithmetic. If a program first rounds all four product cells and then adds them to recover busy probabilities, a tie can split. For example, two original north margins of 0.4, with south margins 0.29 and 0.18 and both-busy probability 0.125 on each hour, give binary64 product north margins 0.39999999999999997 and 0.4000000000000001. If the first hour had won the original tie, the busy assignment changes. An empirical claim of identical service can be checked on the original predictions and tie ranks.

A guarantee based on the marginals *alone* is sharp. Given a proposed set $S$ of $K$ distinct hours, it is selected by every compatible joint table exactly when $L_i>U_j$ for every $i\in S,j\notin S$, allowing equality precisely if $i$ has the better predetermined tie rank. All intervals can attain their endpoints together, by choosing each hour's overlap separately. The exact worst expected hit regret of using this fixed set and its identified directions is

$$
\sum_{h=1}^{\min(K,H-K)}(U^{\rm outside}_{(h)}-L^{\rm inside}_{[h]})_+ ,
$$

where outside uppers descend and inside lowers ascend. Set selected scores to their lower endpoints and excluded scores to their upper endpoints. Every candidate exchange is then as favorable to the oracle as possible. Exchanging the best outsiders for the worst insiders until the difference becomes nonpositive proves the formula, including ties.

**Both marginals can be exactly right and the exclusive schedule wrong.** Use ten hours with one assignment. The first two hours have the following true tables. The other eight have $(00,10,01,11)=(.83,.08,.08,.01)$.

| Hour | 00 | 10 | 01 | 11 | Best busy | Best exclusive | Independence exclusive |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | .39 | .16 | .01 | .44 | .60 | .16 | .3300 |
| B | .02 | .53 | .43 | .02 | .55 | .53 | .3025 |

Both the busy rule and the independence exclusive rule select A north. The true exclusive oracle selects B north, gaining **0.37 expected hits**. The independent tables incur **0.815862 nats** of additional expected joint log loss over the ten hours. On every possible outcome their binary marginal scores equal the true tables' marginal scores exactly.

More generally $|t-ab|\le1/4$ by Cauchy–Schwarz on the two Bernoulli indicators. Any pair swapped out of a plug-in ranking can cost at most $1/2$ expected hit, hence at most $\min(K,H-K)/2$ total. To attain this uniform bound, give all hours both marginals $1/2$ and send overlaps $1/2$ on the predetermined selected set and 0 elsewhere. Strict rankings and positive cells can approach the same cost per exchanged hour. For $0<e<1/10$ take $(a,b,t)=(1/2+2e,1/2-e,1/2-2e)$ on A and $(1/2+e,1/2-e,e)$ on B. Both prefer north, the plug-in strictly prefers A, and the true benefit of exchanging A for B is $1/2-4e$. Copies of these two types give the analogous multi-slot construction.

The standard-library checker evaluates the controlled probabilities, expected scores and assignments, verifies the rational counterexamples, and checks the sharp ordering and regret formulas for every candidate subset against all 16 interval vertices on a four-hour fixture. Its optional native check reproduces the five controlled fixture functions and their exclusive assignments using the registered stateless predictor and SHA-256 tie ranks. [Executable check](check_decisions.py) · [Native predictor](../prototype/tree_head.py) · [Controlled ranking](../prototype/analysis_common.py)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_19/theory/check_decisions.py --native
~~~
