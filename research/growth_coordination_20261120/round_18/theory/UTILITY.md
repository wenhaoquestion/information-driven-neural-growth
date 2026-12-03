# What the allowance buys on the replacement law

Give the proposal the correct replacement at once, let the reference retain the correct old interaction, and start a review-free issue with all 3.2 nats available. On a balanced 64-row panel from the new regime, the unrestricted proposal saves **4.5731 expected nats** over the reference. The registered wrapper can expose **11.08%** of the proposal and saves **1.0249 expected nats**, or 22.41% of the available gain. The same protected issue loses **0.0595 expected nat** if the old regime has already returned. These examples isolate the price of issuing a different forecast once the two corrections have been chosen. [Executable full-cube check](check_population.py)

## Expected marginal log loss

Condition on the complete design and both forecasts available at issue. Set \(\Delta_i=p_i-r_i\), \(m_i=r_i+\lambda\Delta_i\), and let \(\theta_i\) be the conditional probability of a positive outcome. The expected saving in nats against the reference is

\[
G(\lambda)=\sum_i[D(\theta_i\Vert r_i)-D(\theta_i\Vert m_i)],\qquad
G'(\lambda)=\sum_i\frac{\Delta_i(\theta_i-m_i)}{m_i(1-m_i)}.
\]

Here \(D\) is Bernoulli KL divergence. Differentiating again gives

\[
G''(\lambda)=-\sum_i\Delta_i^2\left[\frac{\theta_i}{m_i^2}
                     +\frac{1-\theta_i}{(1-m_i)^2}\right].
\]

The expression is strictly negative when the forecasts differ anywhere. No independence between rows is required to take this expectation of a sum of marginal scores. \(G(0)=0\). For positive available free capital and genuine disagreement, *some* positive exposure improves on the reference exactly when \(G'(0)>0\). On the feasible interval the risk-optimal exposure is the zero of \(G'\), clipped to the interval with the usual endpoint rule. The registered head chooses the largest **affordable** exposure. Its decision uses the costs of the worst possible outcomes, which depend only on \(r,p,\lambda\).

Concavity gives \(G(\lambda)\ge\lambda G(1)\). A genuinely better proposal on the conditional panel therefore improves the expected loss at every positive fraction. When \(\theta=p\), \(G\) increases to \(G(1)\). When \(\theta=r\), each nonzero deviation incurs expected KL loss. For a quantitative interior optimum, let a shared regime draw choose the new law with probability \(1/4\) and the old law otherwise. The conditional marginal truth is \(\theta_i=.75r_i+.25p_i\). The unconstrained optimum is exactly .25. In the balanced replacement example it saves .30183 nat, while completely switching **costs 2.28653 nats**. At the opening 3.2-nat budget, the feasible optimum is .11083 and saves .21163 nat under this uncertainty. The .25 exposure requires at least 7.50307 nats of free capital. Gains previously realized on issued protected forecasts can accumulate the 40 nats needed to afford a full switch. Affordability supplies no information about the current regime probability.

## Full-cube calculation

Use the registered independent signs \(E\) (exogenous), \(H\) (main), \(U=AB\), \(V=ABC\) and \(W=DEF\). These five signs are jointly independent and fair. Set \(x=.4E+.65H+U\). For the replacement compare \(r=\sigma(x-.625V)\) with \(p=\sigma(x-.625W)\). For reversal use \(p=\sigma(x+.625V)\). For emergence compare \(r=\sigma(x)\) with \(p=\sigma(x-.25V)\). This is an oracle calculation with the correct anchor and the two specified correction functions. The registered warm fit and H=8 proposal can choose different tuples and coefficients, including retaining their common initial state.

Construct one 64-row panel with two copies of every sign combination. It has positive probability under the controlled design. Direct enumeration of the 8,192 original input cells verifies the 32 equal-probability groups. For each budget \(B/M\) the table assumes no outstanding reservation and \(C=B\). The expected gains integrate the conditional labels on this balanced panel. The unrestricted worst-case charge \(W(1)\) is 20.000 for replacement, 40.000 for reversal and 8.37053 for emergence.

| Frozen change | \(B/M\) | Allowed \(\lambda\) | Expected saving under new law, nats | Fraction of unrestricted saving | Expected cost if old law returns, nats |
|---|---:|---:|---:|---:|---:|
| Replace \(ABC\) by \(DEF\) | .01 | .02268 | .22514 | 4.92% | .00258 |
| | .05 | .11083 | 1.02488 | 22.41% | .05946 |
| | .20 | .40676 | 3.01279 | 65.88% | .74634 |
| Reverse coefficient | .01 | .01137 | .22791 | 2.49% | .00130 |
| | .05 | .05622 | 1.08589 | 11.87% | .03122 |
| | .20 | .21537 | 3.67614 | 40.19% | .43503 |
| Weak emergence | .01 | .04125 | .02992 | 8.09% | .00063 |
| | .05 | .20378 | .13539 | 36.62% | .01535 |
| | .20 | .77895 | .35156 | 95.09% | .22433 |

On replacement, half the design has \(V=W\) and the two forecasts agree there. On reversal they disagree on all rows. Symmetry also gives the two exact integer charges. Pair cells with opposite exogenous, main and anchor signs and with the two old/new shifts interchanged appropriately, or pair baseline \(x\) with \(-x\) for a fixed orientation. For the reversal on a disagreeing row, write \(a=.625\), and orient by old-low/new-high so that the maximum loss is \(\psi(x+a)-\psi(x-a)\) with \(\psi(v)=\log(1+e^v)\). For an old-high/new-low row use the complemented logit. The oriented base is symmetric. The identity \(\psi(v)-\psi(-v)=v\) then gives an average charge \(a\). There are 64 disagreeing rows for reversal and 32 for replacement. The balanced calculation gives the same \(C\) and \(\lambda\) on either clock only when the available free balance at the issue is the same.

## Missing outcomes change the expected capital gain

The preceding utility is for all intended rows with complete outcomes. If row \(i\) settles valid with probability \(v_i\), compute its expected valid contribution by weighting its gain by \(v_i\) and taking \(\theta_i\) conditional on validity. Its expected contribution to primary capital is \(v_iG_i(\lambda)-(1-v_i)w_i(\lambda)\). Holding one exposure fixed, this formula tolerates dependence across row masks. Clipping a *panel's* net gain for the no-reinvestment control must be applied before taking its expectation.

For a common validity probability \(v\) and a proposal correct on valid rows, the expected capital change is \(vG(\lambda)-(1-v)W(\lambda)\). Concavity and its zero intercept imply that some feasible positive exposure yields positive expected capital change exactly when

\[
 v>\frac{\sum_i d_i}{\sum_i d_i+\sum_i (p_i-r_i)^2/[r_i(1-r_i)]}.
\]

At any particular positive exposure the threshold is instead \(W(\lambda)/(W(\lambda)+G(\lambda))\). On the balanced replacement panel the two cutoffs are **58.10%** for infinitesimal exposure and **60.96%** at the primary opening exposure. On the weak emergence panel they are **91.26%** and **92.20%**. Thus even a proposal that is exactly correct on observed rows can lose future spending capacity in expectation when outcomes are frequently missing. These are conditional examples, with no missingness model imposed on the public archive.

## A fixed number of shifts can still cover different outcomes

Let \(S_r,S_m\) maximize the respective sums of forecast probabilities over the same feasible schedules. Since the selected mixture schedule has at least as high a mixture score as the reference schedule,

\[
0\le\sum_{i\in S_r}r_i-\sum_{i\in S_m}r_i
\le\sum_{i\in S_r\triangle S_m}|m_i-r_i|
\le\sum_i[-\log(1-\lambda d_i)]=W(\lambda).
\]

The last inequality uses \(|m_i-r_i|\le\lambda d_i\le-\log(1-\lambda d_i)\). This controls the difference in *reference-assigned* expected hits on one panel. It gives an expected hit interpretation under correct conditional reference probabilities. Realized hit counts can differ even for an arbitrarily small positive budget. With one slot, take tied reference forecasts \((.5,.5)\), break the tie toward the first row, and set \(p=(.4,.6)\). For any positive feasible exposure the second row wins. At \(B=.001\) the opening \(\lambda=.00124984\) loses one hit on labels \((1,0)\) and its exact excess log loss is only .0005 nat. The lead's analysis handles the full assignment geometry, tie order and actual monthly budgets. [Original schedule analysis](../checks/shift_breakpoints.md)

## A consequence when the reference is the true law

Assume complete binary outcomes and a true data-generating conditional law in which the reference probabilities give the sequential conditionals. Across delayed issues this condition is imposed on a valid reveal order, including information exposed since issue. Independent outcomes given the known features and the reference history are one sufficient case. Model and wrapper choices are predictable. Let \(G_t\) be the cumulative realized saving on a chronological prefix. Then \(Z_t=\exp(G_t)\) is the product likelihood ratio of the issued mixture to the reference. It is a martingale starting at one. The all-completions invariant gives \(Z_t\ge e^{-B}\). Thus \((Z_t-e^{-B})/(1-e^{-B})\) is a nonnegative martingale. For \(x>0,B>0\), stopping at the first gain of \(x\) gives

\[
  \Pr_r\{\sup_t G_t\ge x\}\ \le\ \frac{1-e^{-B}}{e^x-e^{-B}}.
\]

The bound also holds for an unbounded observation horizon by increasing the finite horizon. For a gain of \(\log 10\), the upper bound is .09632 when \(B=3.2\) and .01046 when \(B=.1\). With \(B=0\), any nonzero disagreement costs a positive amount and the policy always issues the reference function.

Moreover, under this reference law \(E_r[-G_T]=E_r\sum_{t,i}D(r_{ti}\Vert m_{ti})\le B\) for every finite horizon. The equality follows by conditioning at each scored row. The upper bound follows from the pathwise allowance. The KL inequality \(D(r\Vert m)\ge 2(r-m)^2\) therefore bounds expected cumulative squared deviation by \(B/2\). In particular, a different predictor cannot dominate the reference in log loss for every complete outcome sequence with strict improvement on a positive-probability sequence under a full-support reference. Its expected gain under that reference is negative whenever it issues a different probability with positive probability. These optional probability and risk statements have stronger assumptions than the deterministic protection, which also covers dependent and missing outcomes.

The checker enumerates a five-issue stopped binary tree at \(B=.1\) with an adaptive proposal, a changing reference and actual reservation accounting. Its stopped likelihood ratio has mean one. The expected cumulative log loss above reference and expected sum of Bernoulli KL divergences both equal **.00394911 nat**. [Deterministic all-completions proof](INVARIANT.md)
