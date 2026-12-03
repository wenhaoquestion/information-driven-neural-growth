# Log loss when a month's hourly probabilities are issued together

## Which predictions are scored

For each target month, the issue process takes one trained snapshot. Calendar features and the missing-lag setting can give each target hour a different forecast. The snapshot's FTRL, routes, bank parameters and gate odds stay fixed throughout issuance. Only contiguous, settled archives allowed by the target-month-minus-two cutoff can enter the snapshot. In particular, the December 2026 panel uses gates trained since commissioning in November 2025. A gate's issue weight may differ substantially from its birth weight of one half. When the archive arrives, score the sealed hourly probabilities. Training replay then uses newly revealed labels in order, which affects later snapshots. [Trial contract](../BRIEF.md) · [Gate forecast and update](../../round_04/prototype/bank_growth.py)

Fix one panel of \(m\) hours and condition on its information at issue. For arm \(i\) let \(p_{it}\in(0,1)\) be its issued probability for hour \(t\), and write \(a_{it}=p_{it}^{y_t}(1-p_{it})^{1-y_t}\) once its label is known. Let \(\pi_i>0,\ \sum_i\pi_i=1\) be the frozen mixture weights. For the global guard the two arms are the issued fixed and hard bank forecasts. For the local guard the appropriate arms are the prunings of the topology at issue, defined below. These identities are pathwise. They require no assumption that the hourly labels are independent.

## Exact identity for the issued marginal score

The outcome probability at hour \(t\) is \(q_t=\sum_i\pi_i a_{it}\) because the Bernoulli outcome likelihood is affine in the success probability. The primary score therefore uses

\[
 \boxed{L_{\rm issued}=-\sum_{t=1}^m\log q_t,\qquad
 e^{-L_{\rm issued}}=\sum_{i_1,\ldots,i_m}
                \prod_{t=1}^m \pi_{i_t}a_{i_t t}.}
\]

The expansion sums over a separate arm choice at each hour. It is one mathematical representation of the product of issued marginals. Submitting marginal probabilities does not specify dependence between the future outcomes.

In contrast, choose one arm for the entire panel, give that arm a product law for the vector of labels, and marginalize its identity. This defines a different joint model,

\[
 Q_{\rm joint}=\sum_i\pi_i\prod_t a_{it},\qquad
 -\log Q_{\rm joint}\le L_i-\log\pi_i,\qquad
 L_i=-\sum_t\log a_{it}.
\]

This joint model **does** have the submitted one-hour marginals. Its distinct joint score is also what a sequential forecaster would accumulate if it started at \(\pi\), updated the *arm weights* after each hypothetical label, and kept the arm forecast tables themselves fixed. To see this, the virtual weight at row \(t\) is \(v_{ti}\propto\pi_i\prod_{s<t}a_{is}\). Multiplying \(\sum_i v_{ti}a_{it}\) across rows cancels successive normalizers and gives \(Q_{\rm joint}\). The difference between the two scores is exactly

\[
 L_{\rm issued}+\log Q_{\rm joint}
 =\sum_t\log\frac{\sum_i v_{ti}a_{it}}{\sum_i\pi_i a_{it}} .
\]

This correction can have either sign. Actual settlement replay can produce a *third* score, because it updates the base, the arm forecasts, gate weights and possibly the topology. The immediate-feedback gate identity still holds on its own replay trajectories with their replay starting weights. Applying it to frozen issue probabilities changes the estimand.

### Exactly what can be charged to a comparator

Define \(b_{ti}=\pi_i a_{it}/q_t\). This is the hypothetical posterior from **hour \(t\)'s label alone** at the issue prior. It gives the exact difference and bound

\[
 L_{\rm issued}-L_i=\sum_t\log(b_{ti}/\pi_i)\le -m\log\pi_i .
\]

More generally for any probability vector \(\nu\),

\[
 L_{\rm issued}=\sum_i\nu_iL_i +mD(\nu\Vert\pi)
                     -\sum_tD(\nu\Vert b_t).
\]

This follows by expanding each \(D(\nu\Vert b_t)\). Minimizing the first two terms using \(\nu_i\propto\pi_i\exp(-L_i/m)\) yields a sharper comparator based on the panel's arm totals,

\[
 \boxed{L_{\rm issued}\le -m\log\sum_i\pi_i\exp(-L_i/m)
                   \le\min_i(L_i-m\log\pi_i).}
\]

The first inequality is tight when the hourly vectors of outcome likelihoods are proportional across hours, including repeated identical rows with identical outcomes. Equal arms have zero price on every row. For multiple issued panels apply these identities with their **actual** \(\pi_b\), arm probabilities and row counts, and add the contributions. Nothing in the specified update equates a later \(\pi_b\) to a posterior over earlier *sealed* component scores. The cutoff can exclude recent target labels, and the training stream includes other months.

## Sharp counterexamples

Take two constant experts \(1-\epsilon,\epsilon\) with equal weights and \(m\) success labels. The mixture issues \(1/2\) each time, for excess \(m\log[2(1-\epsilon)]\) over the first expert. As \(\epsilon\downarrow0\) this approaches \(m\log2\). Thus the general price from weights alone is sharp even **within one panel**. For eight successes with \(\epsilon=0.1\), the issued loss is 5.54518 nats, the one-draw joint loss is 1.53603, and the better expert pays 0.84288. With four successes and four failures, the same issued loss beats the joint loss of 9.63178. [Synthetic arithmetic check](check_panel.json)

The implemented five-offset bank also exhibits linear excess under repetition. Train its two-bit synthetic fixture to the first root promotion at label 32 and freeze it immediately. For base 0.5 and bits \((1,0)\), the fixed arm issues 0.874474101, hard issues 0.687237073, and the fresh local and global guards both issue 0.780855587. Repeating this query without updates and observing successes incurs **0.792627 nats local minus fixed after seven visits**, exceeding \(\log2\). At 744 visits the excess is **84.244945 nats**. The initial gate is equal-weight, so stale historical odds are unnecessary for this failure. The fixture uses possible synthetic covariates and outcomes to test a universal claim. [Implementation replay](check_panel.py)

## Local parent/child gates and overlapping descendants

At any issue-time gate \(v\) let \(u_v\) be its fixed continue probability. Stop returns its retained bank. Continue enters the routed child and uses its local mixture. A fixed pruning chooses at each exposed gate and ignores all descendants under a stop. Its panel prior mass is the product of \(u_v\) or \(1-u_v\) on its exposed decisions. These masses sum to one by binary recursion. For a single hour, summing pruning forecasts with these masses gives exactly the issued local forecast because unvisited choices integrate out. Thus the panel formulas apply with this pruning family even when nested visits overlap. Local can lie above both fixed and hard probabilities when an intermediate retained bank predicts higher than either endpoint. The global two-arm mixture always lies between its two arms.

For a particular comparator pruning \(P\), let \(S_{P,t}\) consist only of the gates traversed by that pruning on hour \(t\). Write \(w_v(P)\) for the probability of its selected option. Its terminal bank has coefficient at least \(\prod_{v\in S_{P,t}}w_v(P)\) in the local forecast. Therefore

\[
 L_{\rm local}-L_P\le
 \sum_t\sum_{v\in S_{P,t}}-\log w_v(P)
 =\sum_v N_{v,P}[-\log w_v(P)].
\]

The count \(N_{v,P}\) is the number of panel hours on which that choice is exposed and visited. To compare with the fixed bank, stop at the first post-commission gate on the original leaf and charge only that stop on its visits. To compare with hard, continue at all post-commission gates on the route. A row reaching no gate gives identical hard, fixed and local forecasts. At settlement there is also an exact signed decomposition. For each traversed gate take \(\log[a_{\rm selected\ option}/a_{\rm gate\ mixture}]\) using its issued outcome probabilities, with the served child mixture as the continue option. The intermediate terms cancel within the row, so summing rows gives \(L_{\rm local}-L_P\). A gate does not telescope **across** hours without updates.

All calibrated bank forecasts at hour \(t\) lie between \(\sigma(\operatorname{logit}U_t-2)\) and \(\sigma(\operatorname{logit}U_t+2)\) because they mix these bounded-offset predictions. This can tighten a gate-weight-only price. For example, if \(a\) is the coefficient of a comparator bank on this row and \(\underline f_t(y)\) the smallest allowable outcome probability, the local outcome probability is at least \(a f_{P,t}(y)+(1-a)\underline f_t(y)\). The following certificate is exact when the issued probabilities themselves are available.

## A check the trial can use before or during settlement

Let \(l_t,f_t\) be the sealed probabilities of local growth and the fixed bank. The primary difference on timely, common, eligible hours is **cumulative local minus fixed log loss**. For each pending label its contribution is one of just two numbers,

\[
 d_t(1)=\log(f_t/l_t),\qquad
 d_t(0)=\log[(1-f_t)/(1-l_t)] .
\]

Add the already observed signed contributions to \(\sum_{\rm pending}\min(d_t(0),d_t(1))\) for the lower endpoint and to the sum of maxima for the upper endpoint. The result is a **sharp deterministic range** over binary completions of those sealed rows. Choosing each extremizing label realizes the corresponding endpoint. This requires neither gate-state logs nor target outcomes at issue. When the probabilities agree, the row drops out exactly. The range covers common issued rows. Report missing issues in the coverage count.

On the 744-row implementation fixture this range is **[−414.57081, +84.24495]** nats. A separate 96-row nested fixture gives issued local loss 95.09372, one-pruning joint loss 92.68874, and updated replay local loss 90.89199, all on the same labels. The checks reconstructed the nested pruning weights and both endpoint label sequences and confirmed that repeated issuance left the model state unchanged. [Numerical results](check_panel.json)

A different, explicitly delayed policy can recover a bounded price across panels by scaling archived *issued* losses before updating and dividing panels into chains that respect actual label availability. The specified shadow trial keeps its own replay updates. [Timing-dependent comparator and reproducible checks](DELAYED_COMPARATOR.md)
