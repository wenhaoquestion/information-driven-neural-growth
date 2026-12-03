# What can a root, a stump bank and a depth-two A tree learn?

The registered subgroup drift needs **one split on X**. A single fixed stump and an A-support tree can both express its true probabilities. Compared with the best grid root, that split saves **6.80193 A-log-loss nats per 64 hours** and raises the expected number of busy A hours among six assignments from **3.80561 to 5.05834**. The uniform drift needs only a root refit and leaves the assignment order unchanged.

The parity drift needs two levels. A tree can represent it exactly, but **every initial population split fails to improve on the zero root**. Even the best possible probability mixture of the fixed A stumps loses **6.71948 nats/64** against the depth-two tree. A bank deliberately weighted for assignments can recover many of the six hits despite that likelihood limitation. [Registered laws and methods](../BRIEF.md) · [Finite enumeration](check_capacity.py)

## Finite risks under the five laws

Meter A is the target and B is the other physical meter. X and Z are the independent fair split covariates. H is the base direction covariate and V is an independent exogenous sign. Put q weights for quiet, both and discordance proportional to 1, exp(.8V) and 2 exp(−.4V), and split discordance by north share σ(.35H+.10V), with the first direction called A. Then m=q₁₁+q₁₀. Write f_b(m)=σ(logit(m)+b). A candidate’s risk at true busy probability p is −p log f − (1−p) log(1−f). The lift preserves the issued B-given-A conditionals for all these predictors, so their full-joint loss differences on the same complete outcomes equal their A-loss differences.

The table averages the four H,V cells and the independent fair X,Z signs during the persistent post-change period. Each loss is expected over 64 independent physical hours before any A holdout. The bank column is the **minimum over all constant convex weights**, including point masses. A historical four-release estimate is a particular random choice of weights. The counts in the last two columns are A-busy hits among six chosen hours. Under parity, the bank entry uses weights that minimize log loss.

| Post-change law | Best grid root | Root loss | Best single fixed function and loss | Best bank mixture loss | Best depth-two tree loss | Hits at root | Hits at loss-optimal bank / tree |
|---|---:|---:|---|---:|---:|---:|---:|
| Subgroup, +X | 0 | 43.19349 | X stump, 36.39156 | 36.39156 | 36.39156 | 3.80561 | 5.05834 / 5.05834 |
| Uniform A drift, +1 | +1 | 34.88757 | +1 root, 34.88757 | 34.88757 | 34.88757 | 5.06786 | 5.06786 / 5.06786 |
| B-only drift | 0 | 42.40332 | Base, 42.40332 | 42.40332 | 42.40332 | 4.00006 | 4.00006 / 4.00006 |
| Parity, +XZ | 0 | 43.19349 | Base, 43.19349 | 43.11104 | 36.39156 | 3.80561 | 3.80561 / 5.05834 |
| Stationary | 0 | 42.40332 | Base, 42.40332 | 42.40332 | 42.40332 | 4.00006 | 4.00006 / 4.00006 |

In the subgroup law, the X stump with offsets (−1,+1) predicts the true A rate at every input. Strict propriety makes every change in these predictions costly in population. A balanced split on another independent covariate cannot recover which hours need +1. With independent 75% A visibility the mean visible improvement over base is 5.10145 nats/64, and the complementary 25% audit has mean improvement 1.70048 nats/64 for a named correctly fitted stump. These are random-design expectations. The actual deterministic hash selects a fixed number of A readings in each registered panel. Under permanent loss of B, an A-support split can meet the branch-support requirement on two children with known A values. The correctly named split is available to the full fixed bank even when legacy support blocks a new tree branch. A legacy tree that already carries an X split can also refit its children during the outage. Installation and posterior concentration rely on finite histories. In the uniform law, +1 alone saves 6.54912 nats/64 over m, while monotonicity of f_b keeps the same top six under any common root offset.

**B-only drift and stationary.** These laws have identical A marginals at each input. With common draws, their realized A bits and holdout masks agree as well. Conditional on a clock, a controlled algorithm using only q, features and released A will follow identical paths in both laws. This includes the A-support learner, root and A-score bank. The legacy eligibility rule can additionally depend on B when available. Under the permanent outage, its last observed B precedes the change and the legacy paths agree across these two laws too. A genuinely altered B-given-A conditional can still increase full-joint loss against truth, even when A loss and expected A hits are unchanged. The synthetic identity uses the common exogenous q.

## What a greedy search sees under parity

Put p₊=f₊₁(m), p₋=f₋₁(m), and c(m)=(p₊+p₋)/2. Given H,V, either X or Z alone leaves XZ fair. A one-coordinate predictor sees c(m). The fair mixture of opposite *logit* shifts changes the marginal A probability because the sigmoid is nonlinear. Independent nuisance splits cannot acquire parity signal. H could in principle allow separate corrections to c(m), since it helps determine m. The four attainable base cells give the following check.

| H | V | m | c(m) | logit c(m) − logit m |
|---:|---:|---:|---:|---:|
| −1 | −1 | .363423 | .390850 | +.116798 |
| −1 | +1 | .615942 | .592242 | −.099120 |
| +1 | −1 | .479738 | .484059 | +.017309 |
| +1 | +1 | .666681 | .634273 | −.142622 |

The optimum constant b over the real line solves E f_b(m)=E c(m) and equals −.025905. On the registered grid the best root is zero. The checker evaluates all 1,331 distinct functions, comprising 11 roots and 12 choices of split times 11×10 unequal-child pairs. Independently optimizing each H child on this grid also returns zero. The best genuinely unequal H split costs .003102 nats/64 compared with zero. For each X, Z or nuisance split the smallest such cost is .034485. An equal-child split cannot improve the incumbent under the retain-on-tie rule. These strict comparisons prove that greedily minimizing exact population loss from the best root cannot take the first step. Once an X branch exists, a Z split inside that branch has a genuine effect, with the signs of its two children reversed between the two X branches. The full depth-two tree uses four legal offsets and achieves the true law. Finite-history nuisance openings or previously acquired topology can make this second step reachable.

**Spurious structure on an A-only panel.** On stationary data an unrelated fair feature W with child offsets (−1.5,+1.5) costs **15.73684 nats/64** in population. Yet a finite available history with H=V=+1, all other candidate bits constant, both W values represented and measured A equal to the W bit favors precisely these extreme child offsets. At zero parent and with B absent it is eligible under A support. A fresh comparison with 32 known A=0 in the low child and 32 known A=1 in the high child yields **32.93874 nats** over that correct zero parent and crosses ln 10. All these binary outcomes have positive probability at the stated stationary m. The count pattern is an illustrative available-panel design, independent of the registered hash realization. It shows why extra eligibility can admit a harmful branch even with separate fitting and confirmation data.

## Sharp likelihood limit for a stump mixture

Fix the history determining the bank weights, H, V and all features except X,Z. Each stump’s emitted A probability is constant in X,Z, a function of X, or a function of Z. Hence any common-weight probability mixture has the form a+uX+vZ on this four-cell slice. The two forecasts for the XZ=+1 cells have mean a, and the two forecasts for the XZ=−1 cells have the same mean a. True probabilities are respectively p₊ and p₋. Convexity of Bernoulli log loss in the forecast gives the lower bound

$$
\tfrac12\,\mathrm{CE}(p_+,a)+\tfrac12\,\mathrm{CE}(p_-,a)
\ \ge\ \mathrm{H}_{\rm Bern}(c(m)).
$$

Equality requires predictions c(m) in all four cells. A 50:50 probability mixture of the registered +1 and −1 roots realizes c(m) simultaneously at every m. The exact bank gap is the conditional A information carried by parity given m, namely the average of KL(Bern(p₊)‖Bern(c)) and KL(Bern(p₋)‖Bern(c)). This equals **6.71948 nats/64**. The argument applies after every past history when future features are independent of it. It also applies to a much larger class of probability mixtures of arbitrary one-feature functions of X or Z at fixed m. Allowing weights to depend jointly on a new row’s X,Z would give the predictor an additional interaction mechanism.

The registered bank assigns prior 1/2 to the base and 1/2660 to any named nonbase expert. When the true subgroup stump is named in advance, its posterior odds against base after four blocks equal exp(G)/1330, where G is their log-likelihood gain on the A readings actually observed in those blocks. Under independent 75% visibility and the persistent subgroup law the expected G is 20.40579 nats. The remaining experts compete through the common normalization. Neither oracle membership nor this mean makes the registered rolling bank concentrate on every recent window.

## A finite limit for top-six busy coverage under parity

The log-loss minimizer c(m) is increasing in m. It ranks hours exactly as the base. A mixture with different weights can improve the assignments: give equal weight to an X stump and a Z stump, each with offsets (−1,+1). It favors (X,Z)=(+1,+1) while underrating the equally favorable (−1,−1) cell. It delivers **4.96473 expected hits**, well above the likelihood-optimal bank’s 3.80561, while its own A log loss rises to 46.60757 nats/64. The following bound holds even for a bank that chooses its historical weights to maximize hits.

At the highest base cell m=.66668149, the true positive-parity hours have A probability p₁=.84464635, the highest rate across the entire sign cube. Every other hour has true probability at most p₂=.81341599. Given this m, any stump-mixture score is an intercept plus a weighted sum of independent fair signs. Conditional on parity, the X and Z contributions are a single symmetric two-point variable, independent of the nuisance-sign sum. Both parity classes therefore have score distributions symmetric around **the same center**. Ties in expected coverage can be represented by independent, arbitrarily small symmetric jitter that preserves all strict score orders. This gives the same expectation as the fixed index-based priority because the hour draws are exchangeable.

Among 64 iid hours, define G_hi and G_lo as counts of positive-parity hours at this highest base cell above and below the common score center. Define B_hi as the count of its negative-parity hours above the center. Each category has probability 1/16. All of G_hi and B_hi precede any G_lo. Thus at most min(6,G_hi)+min(G_lo,(6−G_hi−B_hi)₊) of the highest-rate hours can be selected. The oracle selects min(6,G_hi+G_lo). With C(u)=E min(6,Binomial(64,u)), the expected oracle shortfall in highest-rate hours is at least

$$
2C(2/16)-C(1/16)-C(3/16) \simeq 1.58613910.
$$

Each omitted highest-rate hour costs at least p₁−p₂ in expectation. Consequently every history-weighted stump mixture has **at most 5.008801 expected A hits**, more than .04953 below the tree’s 5.058337. The explicit two-stump mixture gives a lower bound of 4.964730 on the best scheduling performance in that class. The likelihood gap is exact. The scheduling maximum is bounded between these two numbers.

For each reported score in the table, the checker sorts groups with identical emitted probabilities. If a group ends at cumulative mass u and the strictly higher groups have mass v, its expected number of assignments is C(u)−C(v). Multiplication by the group’s mean true A rate handles score ties. A small direct enumeration checks the formula, including ties between different true rates. All numbers in this document describe population capacities, a stated finite witness or expected iid panel decisions. Run the standard-library checker from the workspace root with the command below. [Reproducible calculation](check_capacity.py)

~~~sh
python3 -B research/growth_coordination_20261120/round_21/theory/check_capacity.py
~~~
