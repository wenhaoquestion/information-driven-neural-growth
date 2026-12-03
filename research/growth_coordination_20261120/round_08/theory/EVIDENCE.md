# When a screened interaction has valid evidence

The threshold of 10 tests a particular parent's issued probabilities. Under conditional calibration, a fresh block has admission probability at most **\(4/49=8.16\%\)**. In the exactly fair-parent special case the actual 64-visit probability is **0.3690%**. Repeated tests can eventually fill all four slots under that same null. These are claims about admissions, which initialize a zero coefficient; deployment loss measures whether subsequent learning pays. [Screening contract](../prototype/API.md)

## The normalized block

At labeled local visit \(t\), let \(p_t\in(0,1)\) be the served parent probability and \(v_t=z_i z_j\in\{-1,+1\}\) the chosen product, both available before \(Y_t\). Write \(p[y]=p^y(1-p)^{1-y}\) and \(q_{td}=\sigma(\operatorname{logit}p_t+d v_t)\) for \(d\in\{-2,-1,0,1,2\}\). From one fresh block start, define

\[
 R_{nd}=\prod_{t\le n}q_{td}[Y_t]/p_t[Y_t],\qquad
 E_n=\tfrac15\sum_d R_{nd}.
\]

Before each label the shadow predicts with weights \(R_{t-1,d}/\sum_eR_{t-1,e}\). Dividing its assigned probability by the parent's and multiplying over time telescopes to \(E_n\). The same offset is carried across the block in each component. The closing label participates in the unrounded comparison \(E_{64}\ge10\). An unfinished block cannot admit.

**Strong null.** Conditional on the block-start history and all information used before each label, suppose \(\Pr(Y_t=1)=p_t\). Then each \(R_{nd}\) is a nonnegative unit-initial martingale by normalization. The parent, candidate choice and route can depend on previous labels. The hypothesis must apply on the selected, observed-label visits. With \(R_{n0}=1\) identically, \(E_n=1/5+(4/5)E'_n\), where \(E'_n\) mixes the four nonzero offsets. Admission needs \(E'_n\ge49/4\). Ville's inequality therefore gives a conditional probability of at most \(4/49\) even for the maximum within this one block. The implementation tests the endpoint.

**Weaker, candidate-specific null.** It suffices that the parent is calibrated given the block's initial history, past block observations and current \((p_t,v_t)\). Information outside that filtration may still contain signal. A further sufficient condition before seeing the current covariates is that for each nonzero \(d\), conditional on this coarser past,

\[
 \mathbb E\!\left[(Y_t-p_t)\frac{q_{td}-p_t}{p_t(1-p_t)}\right]\le0 .
\]

Indeed the one-step likelihood ratio equals one plus the integrand, so the component products are supermartingales. At \(p_t=1/2\) it suffices that the new match \((2Y_t-1)v_t\) is conditionally fair given the past. Pooled calibration given \(p_t\) alone and a zero pair coefficient in the true logit are insufficient in general.

**Many blocks.** For a deterministic ceiling \(M\) on initiated valid-null opportunities, the probability of any such false admission is at most \(1-(1-4/49)^M\) by sequential conditioning. No independence between different pairs is needed. The expected number of false admissions is at most \((4/49)\) times the expected number of initiated valid-null blocks, and at most the capacity. Null status must be justified from the block start; conditioning after the fact on which blocks completed or which terms survived can change the probabilities. Signal blocks can consume slots, and a partially misspecified parent can invalidate the claimed null on other blocks. A semantic count of “nongenerating pairs admitted” in the simulation need not obey this error bound. On an observational stream, candidate correlation can make such labels unidentifiable.

## Exact fair-parent reference over repeated sweeps

Assume that the issued \(p_t=1/2\) throughout, including after admissions, and that the match indicators are fresh conditional fair coins. In \(B=64\) visits the match count \(K=\sum_t\mathbf1\{(2Y_t-1)v_t=1\}\) is binomial \((64,1/2)\) whatever the predictable chosen signs. With \(K_d=\log\cosh(d/2)\),

\[
 E_{64}(k)=\tfrac15\sum_d \exp\{(k-32)d-64K_d\}.
\]

Symmetry and monotonicity away from 32 give admission for \(k\le20\) or \(k\ge44\). At \(k=43,44\) the wealths are 5.69231 and 15.13257. Thus \(q=2\sum_{k=0}^{20}{64\choose k}2^{-64}=0.0036899643\). Since each tested block has the same success probability conditional on its start, prospective Bernoulli(\(q\)) outcomes can be assigned independently to calendar slots, including unused slots. A pair with \(m_j\) nominal slots is admitted at its first success while capacity remains. Total occupancy has exactly the law of \(\min(4,\sum_j U_j)\) with independent \(U_j\sim\mathrm{Bernoulli}(1-(1-q)^{m_j})\). This accounts for already-served pair slots being skipped.

| Complete calendar blocks on one route with 66 pairs | Chance of any fill | Chance of all four filled | Expected slots filled |
|---|---:|---:|---:|
| 32, through the 2,048 quiet visits before registered onset | 0.1115681 | 0.000006138 | 0.1180787 |
| 66, one sweep | 0.2165030 | 0.000111316 | 0.2435324 |
| 192, through 12,288 visits if all remain null | 0.5082493 | 0.005567438 | 0.7051304 |

In the last row 60 pairs have three slots each and six have two. Given indefinitely many full sweeps, four false fills occur almost surely. On average this takes \(4/q=1084.02\) **tested blocks**, plus calendar slots skipped on the way. These exact frequencies describe the fair-parent reference. Fair outcomes do not by themselves keep a fitted AdaGrad parent's issued \(p_t\) at \(1/2\), and the registered warm anchor and exogenous baseline differ from this reference.

## A calibrated mean can still admit a nongenerating pair

Draw two independent fair signs. Let the true logit be the purely additive \(-5+5z_1+5z_2\). The product \(v=z_1z_2\) has conditional success probabilities 0.496654 on its positive side and 0.006693 on its negative side. Suppose the underfit parent issues their exact overall mean \(p=0.2516733\) throughout one block. The offset \(d=+1\) on the product gains 0.151923 expected nats per visit over this parent. Directly summing the multinomial probabilities for the actual five-component gate gives **97.9513%** probability of admission in 64 visits. The candidate helps correct the deficient forecast even though the data-generating logit has no interaction. This example concerns evidence validity under a misspecified parent; it does not estimate the admission rate of the registered linear-change arm.

The check sums the null distribution of block wealth (mean one), enumerates repeated-sweep occupancy and evaluates the additive counterexample. Its production replay uses a predictable incoming logit that offsets the fitted correction to keep \(p_t=1/2\). At match counts 20, 21, 43 and 44, the product of issued shadow-to-parent likelihood ratios and the closing review both matched the closed form within \(10^{-9}\) in log units. The outer two counts admitted and the inner two declined. [Executable check](check_evidence.py) · [Production evidence updates](../prototype/pair_head.py)

~~~sh
python3 -B research/growth_coordination_20261120/round_08/theory/check_evidence.py
.venv/bin/python -B research/growth_coordination_20261120/round_08/theory/check_evidence.py --prototype
~~~
