# How often can the sealed challenger pass with the incumbent's hourly marginals fixed?

Across the two Seattle release clocks, the gated policies made 19 reviews of 13 distinct issued comparisons. Their **sharp largest pass probabilities under arbitrary dependence** range from 0.61954 to 0.94534, while fixing every incumbent probability at its actual issued value. Eleven comparisons have constant nonzero logit-gap magnitude. For the other two, explicit conditional label laws attain the weighted upper bound. These are hypothetical dependence envelopes for a single fresh panel. The realized pass or rejection is a separate observation. [Sealed-ledger receipt](../evaluation/execution_receipt.json) · [Executable audit](check_marginal_audit.py)

## Fixed issued probabilities

Condition on the information at nomination, all issued covariates and forecasts, and the realized set \(V\) of valid outcomes. Assume specifically that \(\Pr(Y_i=1\mid\text{that information},V)=p_i\) for each valid hour, where \(p_i\) is its issued incumbent probability. The observed validity set is available only at settlement. Use of that set here requires calibration **conditional on validity** as stated. Allow any joint dependence among the valid labels with these marginals.

Write \(a_i\) for the issued challenger probability and \(\Delta_i=\operatorname{logit}(a_i)-\operatorname{logit}(p_i)\). Omit zero gaps, which contribute zero evidence for either label. For the remaining \(n\) hours, set \(d_i=|\Delta_i|\). The favorable indicator \(X_i\) equals \(Y_i\) for \(\Delta_i>0\) and \(1-Y_i\) for \(\Delta_i<0\). Its specified marginal \(b_i\) is respectively \(p_i\) or \(1-p_i\). The log gain is

\[
G=\sum_{i=1}^{n}\big[d_i X_i-\log(1-b_i+b_i e^{d_i})\big].
\]

Define \(C=\log 10+\sum_i\log(1-b_i+b_i e^{d_i})\). A block with at least one valid outcome qualifies iff \(\sum_i d_iX_i\ge C\). No informative hour implies no qualifying outcome. The transformation keeps the actual incumbent marginals and offsets. The earlier ceiling allowing arbitrary incumbent marginals maximizes over a larger family. [Fresh-block assumptions and free-marginal ceiling](BLOCK_TEST.md)

## Sharp result for a common nonzero gap

When every \(d_i=d>0\), qualification requires at least \(k=\lceil C/d\rceil\) favorable labels. This includes all fills and deletions, and any swap with constant magnitude on its informative hours. If \(k>n\), the maximum pass probability is zero. Otherwise let \(s_*\) be the largest \(s\in[0,1]\) satisfying

\[
ks\le\sum_i\min(b_i,s).
\]

Then **\(s_*\) is the sharp maximum over joint laws with exactly these marginals**. Indeed, on the pass event \(A\), \(k\Pr(A)\le\sum_i\Pr(X_i=1,A)\le\sum_i\min(b_i,\Pr(A))\). Conversely, on a branch of mass \(s_*>0\) prescribe conditional marginals \(u_i=\min(1,b_i/s_*)\). They belong to the polytope \(0\le u_i\le1,\ \sum_i u_i\ge k\). Every vertex is integral. If the sum constraint is slack a fractional coordinate can move in both directions. If it binds, a fractional coordinate forces at least one other fractional coordinate, since \(k\) is an integer, and the two can move oppositely. A convex combination of vertices therefore gives the required conditional law supported entirely on passing vectors. On the complement use any law with marginals \((b_i-s_*u_i)/(1-s_*)\), which are in \([0,1]\). The combination preserves all marginals and attains at least \(s_*\). The necessary inequality rules out additional pass mass. At \(s_*=1\) only the first branch is needed.

Sorting \(b_{(1)}\ge\cdots\ge b_{(n)}\) yields the finite expression

\[
s_*=\min\left(1,\min_{0\le j<k}\frac{\sum_{i>j}b_{(i)}}{k-j}\right).
\]

The sum of the minima is the minimum of \(js+\sum_{i>j} b_{(i)}\) over the prefixes \(j=0,\ldots,n\), which gives this formula. For a 64-row native fill with repeating incumbent marginals \(0.2,0.4,0.6,0.8\), all positive unit gaps, the cutoff is 41 and the sharp maximum is 0.768. Driving all favorable indicators with a common uniform random variable yields only 0.400 for this example. [Production check and independent small linear programs](check_marginal_audit.py)

## Unequal gaps

The registered gaps have half-integer magnitudes. Let \(g\) be the greatest common lattice step of the nonzero \(d_i\), let \(w_i=d_i/g\) be positive integers, and round the cutoff up to \(k=\lceil C/g\rceil\). If \(k>\sum_iw_i\) the event is impossible. Otherwise, with the same descending marginal ordering and the corresponding weights, the worst-case probability \(S\) obeys

\[
 b_{(j_*)}\ \le\ S\ \le\
 \max\{s\in[0,1]:ks\le\sum_i w_i\min(b_i,s)\},\qquad
 j_*=\min\{j:\sum_{i\le j}w_{(i)}\ge k\}.
\]

For the lower bound take one uniform \(U\) and \(X_i=1\{U\le b_i\}\). The weighted count reaches \(k\) precisely when \(U\le b_{(j_*)}\). The upper bound follows by weighting the event-wise marginal inequalities as above. The fractional weighted covering polytope can have nonintegral vertices, so the constant-gap attainability argument does not automatically apply. In a seven-row fixture, exhaustive linear programming gives \(S=0.20\) with lower and upper bounds of 0.20 and 0.25. Here a lower bound means that **some** compatible dependence law attains that probability. It gives no positive lower bound on the pass rate under every compatible law.

A second constructive lower bound is the largest mass satisfying the upper-bound inequality with \(k\) replaced by \(k+\max_iw_i-1\). On that branch the capped conditional marginals have weighted sum at least this larger threshold. Decompose them into vertices of the box intersected with that weighted half-space. At each vertex at most one coordinate is fractional. Rounding that coordinate randomly to preserve its mean reduces the weighted sum by strictly less than \(\max_iw_i\), so every resulting integer sum remains at least \(k\). This gives lower bounds of 0.89996 and 0.93863 on the two mixed Seattle panels before using their sharper certificates below.

### Attainment on the two Seattle mixed-gap panels

Both panels have two integer weights, 1 and 3 (logit gaps 0.5 and 1.5). Let \(s\) equal the weighted upper bound and set \(u_i=\min(1,b_i/s)\) on the branch of mass \(s\). In each case \(\sum_iw_i u_i=k\) exactly. A passing law at this equality must put all its conditional mass on count pairs \((x,y)\) satisfying \(x+3y=k\). Find the adjacent two such integer pairs bracketing the desired mean counts \((\sum_{w_i=1}u_i,\sum_{w_i=3}u_i)\). Let \(\lambda\) be the conditional probability assigned to the first pair.

For each weight group let \(n_0,n_1\) be its counts in the two pairs. Allocate mass \(v_i\) from each marginal to the first pair. Feasibility reduces to the interval test

\[
 \sum_i\max(0,u_i-1+\lambda)\ \le\ \lambda n_0\
 \le\ \sum_i\min(\lambda,u_i).
\]

When it holds, allocate each \(v_i\) first its lower endpoint, then fill any remaining required mass up to the upper endpoints. Conditional on the first pair the marginals \(v_i/\lambda\) lie in \([0,1]\) and sum to \(n_0\). Conditional on the second pair use \((u_i-v_i)/(1-\lambda)\), which sum to \(n_1\). The fixed-integer-count polytope has only integral vertices, by the same opposite-perturbation argument as above. Thus each branch supports an exact-count joint law within each group, and the two groups can be drawn independently conditional on the pair choice. Mix the two branches and then fill the outside marginals as in the constant-gap proof. This realizes the upper bound.

| Panel | Group sizes (weight 1, weight 3) | \(k\) | Conditional mean counts | First and second count pairs | \(\lambda\) | Sharp maximum \(s\) |
| --- | --- | ---: | --- | --- | ---: | ---: |
| Delayed November | (510, 209) | 805 | (267.942009, 179.019330) | (265, 180), (268, 179) | 0.01933038 | 0.908609804669 |
| Prompt September | (510, 210) | 903 | (362.955572, 180.014809) | (360, 181), (363, 180) | 0.01480924 | 0.945339267522 |

The checker subtracts the lower endpoint from \(\lambda n_0\) and subtracts \(\lambda n_0\) from the upper endpoint. Those two slacks for the weight-1 group are (3.962728, 3.880774) in November and (3.876681, 1.643462) in September. For the weight-3 group the slacks are exactly \((\lambda,0)\) in both cases. All count and allocation equalities, including that zero upper slack, are checked using exact fractions built from the issued binary64 incumbent probabilities and their complements. An interval check of the raw sealed incumbent and challenger odds verifies that every possible assignment passes exactly when its lattice total reaches \(k\).

The model's native review sums losses from stored logits. The checker reconstructs those logits from the originally issued base and signed offsets, evaluates both possible binary64 per-hour losses, and reproduces all 19 recorded gains exactly. Exact rational sums of those loss values and a conservative binary64 summation bound give at most \(5.66\times10^{-10}\) nats of discrepancy from a panel-specific constant plus its lattice count. Even after allowing that discrepancy, the minimum separation of the cutoff's two neighboring lattice levels from the native threshold is 0.01445879 nats across all reviews. Thus the native review and the sealed-probability model have identical passing assignments on these panels. The sharp probabilities use the original issued binary64 incumbent marginals.

## All Seattle 2025 fresh reviews

The audit verifies the execution-receipt hashes for the panel and issue ledgers and dictionary. It rebuilds each signed logit gap from the issued calendar predicates and the two dictionary IDs, reproduces the sealed probabilities, and checks every gain against its own recorded valid labels. “Both” denotes identical reviews by permanent and replaceable. “R” denotes a replaceable-only review. Every probability in the table is an attainable maximum for that panel. Gain is the observed incumbent loss minus challenger loss, in nats. Terminal reviews settle after the last issue.

| Clock | Issue month | Arm | Incumbent → nominee ID | Informative / valid hours | Worst-case pass probability | Observed gain | Qualified |
| --- | --- | --- | --- | ---: | ---: | ---: | --- |
| Delayed | January | Both | 0 → 374 | 744 / 744 | 0.90080 | +0.353 | No |
| Delayed | March | Both | 0 → 374 | 743 / 743 | 0.90424 | −1.719 | No |
| Delayed | May | Both | 0 → 1054 | 744 / 744 | 0.91320 | +4.476 | Yes |
| Delayed | July | R | 1054 → 374 | 372 / 744 | 0.85109 | +17.415 | Yes |
| Delayed | September | R | 374 → 1238 | 240 / 720 | 0.61954 | +5.620 | Yes |
| Delayed | November | R | 1238 → 288 | 719 / 719 | 0.90861 | −21.427 | No, terminal |
| Prompt | January | Both | 0 → 374 | 744 / 744 | 0.89927 | +0.522 | No |
| Prompt | February | Both | 0 → 374 | 672 / 672 | 0.89391 | −23.575 | No |
| Prompt | March | Both | 0 → 1054 | 743 / 743 | 0.89766 | +8.167 | Yes |
| Prompt | May | R | 1054 → 374 | 372 / 744 | 0.81904 | +20.499 | Yes |
| Prompt | July | R | 374 → 1238 | 248 / 744 | 0.71946 | +8.317 | Yes |
| Prompt | September | R | 1238 → 288 | 720 / 720 | 0.94534 | +16.351 | Yes |
| Prompt | December | R | 288 → 287 | 744 / 744 | 0.89304 | +32.629 | Yes, terminal |

Counting the shared arms separately gives nine delayed reviews with four passes and ten prompt reviews with six passes. Counting distinct comparisons gives three of six delayed passes and five of seven prompt passes. Each envelope conditions on that particular nomination and panel. The maximizing joint label law can differ by panel. These bounds neither estimate Seattle's dependence structure nor assign a probability to the full sequence of reviews.

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_12/theory/check_marginal_audit.py
.venv/bin/python -B research/growth_coordination_20261120/round_12/theory/check_marginal_audit.py --seattle research/growth_coordination_20261120/round_12/evaluation
~~~
