# Local versus global weighting under cumulative log loss

## What is scored

Start at a deployment cut with an arbitrary trained hard tree. Keep all its existing routes. \(F\) freezes that topology and continues updating its live leaves. \(H\) keeps searching and accepts every hard promotion. The **global** predictor chooses between these two entire trajectories with equal initial weights, updating by each forecast's probability of the observed label. The **local** predictor retains the live parent at each *new* promotion and initializes a fresh equal-prior parent/child gate there. Old deployment splits are compulsory in all comparisons. [First synthesis](../../SYNTHESIS.md) · [Deployment implementation](../../reversible/reversible.py)

Use \(Q_X=\prod_t p_{X,t}(y_t)\) for policy \(X\)'s likelihood on the full scored prefix and \(L_X=-\log Q_X\). All forecasts precede the current label. All logs are natural. Our sign convention is

\[
 \boxed{\Delta=L_{\rm local}-L_{\rm global}
              =\log(Q_{\rm global}/Q_{\rm local}).}
\]

Thus negative values favor local weighting. The global likelihood is \(Q_{\rm global}=(Q_F+Q_H)/2\). This is a sequential probability mixture with posterior updates, so its cumulative loss follows from the two trajectory likelihoods.

**Assumptions.** Both policy paths use the same incoming forecasts, hard routing tests, split times, inherited states and unweighted local updates on the realized data. The retained parent continues learning on every visit to its region. Ancestors compare with the *served child*, including any descendant mixture. Selection and covariates may depend on past labels. No independence between routes, visits or labels is required. The opening label is scored with the pre-split forecast. A gate first contributes to a prediction on its next local visit. A changed search, feedback that changes the data stream across policies, or different warm state would require a different comparison. [Gate identity and update rules](../../reversible/theory.md)

## Different deployment leaves

Suppose \(m\) deployment leaves each open one gate and have no further promotions. On the post-opening visits to route \(i\), define \(F_i,H_i\) as the parent and hard-child likelihoods and let \(x_i=\log(H_i/F_i)=L_{F,i}-L_{H,i}\). A positive \(x_i\) means that hard growth helped that route. Everything before each opening, and every visit elsewhere, has a common likelihood \(C\). Even if the visits interleave chronologically,

\[
 Q_{\rm local}=C\prod_i(F_i+H_i)/2^m,\quad
 Q_{\rm global}=\tfrac C2\left(\prod_i F_i+\prod_i H_i\right).
\]

Here \(2^m\) divides the entire product. Each local gate telescopes on its own visit subsequence. The global choice applies the same endpoint everywhere. Canceling \(C\prod_i F_i\) and writing \(1+e^x=2e^{x/2}\cosh(x/2)\) gives the exact sign criterion

\[
 \boxed{\Delta=\log\cosh\!\left(\tfrac12\sum_i x_i\right)
                  -\sum_i\log\cosh(x_i/2).}
\]

For **two** disjoint gates this reduces to

\[
 \Delta=\log[1+\tanh(x_1/2)\tanh(x_2/2)] .
\]

Opposite signs give a strict local win, matching nonzero signs give a strict global win, and a zero gives a tie. At zero or one gate the two forecasters coincide at every visit. For three or more gates, mixed signs alone are insufficient. With route likelihood ratios \(H_i/F_i=(3,3,3/4)\), the local and global likelihoods relative to \(C\prod_i F_i\) are \(7/2\) and \(31/8\). Thus \(\Delta=\log(31/28)=+0.10178\) nats despite one route preferring its parent.

### What each new gate costs

For an equal-prior gate whose two expert losses differ by \(s\ge0\), the exact excess over the better expert is

\[
 k(s)=\log2-\log(1+e^{-s}).
\]

It is zero at a tie and approaches \(\log2\) when one expert wins decisively. Put \(P=\sum_i\max(x_i,0)\), \(N=\sum_i\max(-x_i,0)\). The pruning that takes the better expert on each route saves \(\min(P,N)\) nats over the better global endpoint. The local and global mixtures pay their own prices over these comparators. Consequently

\[
 \Delta=\sum_i k(|x_i|)-k(|P-N|)-\min(P,N).
\]

This prices every gate on the observed horizon. Local weighting pays when the route-specific savings exceed the difference between the two mixture prices. With \(m\) strongly aligned routes the global predictor can save almost \((m-1)\log2\) nats. In the checked two-route reversal, \(x_1=129.07089,\ x_2=-24.94034\). The local price over the best mixed pruning is 1.38629 nats and the global price over hard growth is 0.69315, giving \(\Delta=-24.24719\). [Actual-tree replays](check_mixtures.json)

## Nested promotions

Consider a newly opened outer gate with one later inner gate. Let \(M\) accept the outer split and retain the parent at the inner split. \(F\) stops at the outer gate and \(H\) accepts both. Count common forecasts up to each respective opening in the policy likelihoods. Recursively mixing the branches gives

\[
 Q_{\rm local}=\tfrac12 Q_F+\tfrac14 Q_M+\tfrac14 Q_H,\qquad
 Q_{\rm global}=\tfrac12 Q_F+\tfrac12 Q_H .
\]

The local policy therefore wins precisely if \(Q_M>Q_H\), loses if \(Q_M<Q_H\), and ties at equality. The ordering of \(Q_F\) affects the size of the gap. On the 149-visit reversal fixture \(L_F=107.69001<L_M=108.11043<L_H=115.59392\), yet \(\Delta=-0.28374\). Both successive hard splits lost to their own shorter pruning. A disjoint-route sign test applied here would give the wrong verdict. [Reversal and lasting fixtures](check_mixtures.json)

### Any realized tree

Let \(V\) be all post-deployment gates with at least one subsequent visit by the horizon. Let \(R\subseteq V\) be the first such gates in the original deployment leaves. Thus \(|V|-|R|\) counts visited gates nested under new splits. Record unvisited newborn promotions separately for physical capacity. Their initial weights also give neutral factors in the identity below.

A pruning \(\pi\) stops or continues at each exposed gate. Stopping removes every decision beneath it. If \(m(\pi)\) choices are exposed, the local prior mass of that pruning is \(2^{-m(\pi)}\). On this realized tree,

\[
 Q_{\rm local}=\sum_\pi 2^{-m(\pi)}Q_\pi,\qquad
 L_{\rm local}\le L_\pi+m(\pi)\log2 .
\]

To prove this, factor out all common forecasts through the next opening. At that opening average the likelihood of the live parent and the likelihood of the adaptive branch. The latter factors across the two children, whose visit subsequences are disjoint. Recurse, then multiply across the original deployment leaves. The recursion conditions actions on ancestors, which prevents double-counting the same labels. It remains valid for a data-dependent realized tree because all potential comparator forecasts follow the same learning and search trajectories on each prefix. A pruning selected in hindsight satisfies the same bound.

There is a direct diagnostic that avoids enumerating prunings. Let \(u_v\) be gate \(v\)'s final posterior child probability. At any gate, twice the posterior weight on an option equals its likelihood divided by that gate's mixture likelihood. These ratios telescope along the exposed choices of a pruning. The frozen endpoint stops at \(R\), while the hard endpoint continues at \(V\). Hence

\[
 \boxed{\Delta=
 \log\!\left[
 \tfrac12 \prod_{v\in R}2(1-u_v)
 +\tfrac12 \prod_{v\in V}2u_v\right].}
\]

In particular, for two nested gates with outer and inner weights \(u,v\) the expression is \(\log[1+u(2v-1)]\). An ancestor's odds already include its descendant mixtures. Compute the two products in log space directly from stored log odds, since a reported probability rounded to one can hide a small parent probability. If the scored window starts with existing probabilistic gates, use the ratios of final to initial weights on exposed choices and ensure the endpoint policies agree with that window's comparators. The equal-prior deployment result assumes gates start fresh at the new promotions.

For \(|V|\ge1\), the local prior allocates mass \(2^{-|R|}\) to \(F\) and \(2^{-|V|}\) to \(H\). These two pruning terms alone give \(\Delta\le (|V|-1)\log2\). The aligned disjoint and lasting nested fixtures each reach the two-gate ceiling to numerical precision.

### Decomposing a deployment that has both kinds of splits

Give each *original deployment leaf* its own equal-prior mixture of the full hard and frozen trajectories on that leaf. Call this predictor \(D\). With \(F_j,H_j,A_j\) the likelihoods of frozen, hard and local restricted to visits of original leaf \(j\), including all descendant visits, \(Q_D=\prod_j[(F_j+H_j)/2]\) and \(Q_{\rm local}=\prod_j A_j\). Split the reported difference into two cumulative quantities with the same orientation,

\[
 \Delta=\underbrace{(L_D-L_{\rm global})}_{\text{separate weights across deployment leaves}}
       +\underbrace{(L_{\rm local}-L_D)}_{\text{intermediate prunings within leaves}}.
\]

The first term is the disjoint-route log-cosh formula with \(x_j=\log(H_j/F_j)\), even if \(H_j\) grows several descendants. The second is
\(\sum_j\log[(F_j+H_j)/(2A_j)]\). A leaf with at most one visited new gate contributes zero to this second term. With one original leaf the first term vanishes. These identities separate cross-route evidence for sharing from the gains or losses due to nesting.

## How large can the local advantage be with the actual experts?

At a *fixed* one-level split, let \(w(g)\) be the learned parent weights at opening and \(w_0(g),w_1(g)\) the two starting child posteriors. All are strictly positive. Let \(D_s(g)\) be the future likelihood assigned by offset \(g\) on side \(s\). With no descendant splits, Bayesian updating gives

\[
 Q_H=\prod_s\sum_g w_s(g)D_s(g)
 \ \ge\ \sum_g w_0(g)w_1(g)D_0(g)D_1(g)
 \ \ge\ \gamma Q_F,\qquad
 \gamma=\min_g\frac{w_0(g)w_1(g)}{w(g)}>0 .
\]

The first inequality retains the terms that use the same offset on both sides. Therefore this fixed hard split can lose at most \(-\log\gamma\) cumulative nats relative to its live parent on any prefix **measured from that birth**. The constant depends on the birth state.

Across possible birth histories, the actual model admits arbitrarily large local wins, even with just two disjoint gates. The following deterministic construction also links the comparison to [round one's accumulated-evidence result](../../theory/DELAY.md).

1. Use input probability 0.5, two binary features and cap four. Seed a split on the site bit \(x\) using 32 visits with alternating \(x\), second bit zero and \(y=x\). Deploy the fitted two-leaf tree. Give each site \(W\) visits in balanced four-cycles of the second bit and the label. The common learner at each site comes to favor offset zero. Each side sees balanced labels with at most one unmatched visit, so warm score excursions stay below threshold.
2. Set \(y\) equal to the alternating second bit on both sites until promotion. The two searches began fresh at the original root split, see identical per-site sufficient statistics and cross at the same local visit \(n\ge W\). The persistent deterministic interaction has positive limiting score, so they both promote. The two sites can interleave in wall-clock time. Through the triggering visit their hard and frozen forecasts coincide.
3. On one site keep \(y\) equal to the second bit. Its hard/frozen likelihood ratio \(r_{\rm good}\to\infty\), since the children can assign higher probability to the deterministic labels while the common mean stays fair. On the other site return to four-cycles balanced within each side. Relative to forecasting 0.5, every nonzero fixed offset then loses exponentially and offset zero has likelihood ratio one. Thus \(r_{\rm bad}\to b=w_0(0)w_1(0)/w(0)\) there.

At gate birth the children's zero logits have zero cumulative log likelihood relative to the fair forecast. If \(Z_s\) is the sum of the five exponentiated shadow scores on side \(s\), \(w_s(0)=1/Z_s\). The actual trigger therefore implies

\[
 -\log[w_0(0)w_1(0)]=\log Z_0+\log Z_1
 \ \ge\ \tau+2\log5+n/2048 .
\]

Here \(\tau\) is the configured depth-one threshold and the fine-grid maximum relative to zero is nonnegative. The parent's center mass \(w(0)\to1\) as \(W\) grows because the pooled labels stay balanced to within one visit and its inherited logits were fixed after the first 32 records. Thus \(b\to0\) across histories. For fixed \(W\), the disjoint two-gate formula tends on the suffix to

\[
 \Delta\longrightarrow\log[2b/(1+b)] .
\]

Taking a sufficiently long finite suffix for each \(W\) makes \(\Delta\) arbitrarily negative across these deployments. The production check used the **same 1,024 suffix visits per site** at all four \(W\)'s. At \(W=256\) it observed \(-9.21972\) nats, and at \(W=65{,}536\) it observed \(-51.13414\) nats. All four gaps agreed with the predictions calculated from the birth posteriors to within \(10^{-8}\) nats. The construction uses a reversal immediately after the opening update to establish a sharp possibility. [Reproducible birth-state check](check_birth_cost.py)

## A test of sharing across routes

For disjoint gates the global prior makes all stop/continue decisions agree, while the local prior makes them independent before observing labels. A policy that puts prior mass \(\lambda\) on global and \(1-\lambda\) on local has likelihood \(Q_\lambda=\lambda Q_{\rm global}+(1-\lambda)Q_{\rm local}\). Sequentially update the two policy weights using each prediction's likelihood. Across two disjoint routes, their latent binary choices then have prior correlation \(\lambda\). At \(\lambda=1/2\), agreeing assignments each receive mass \(3/8\) and disagreeing assignments each receive \(1/8\).

With equal weights the cumulative price over the better policy is \(k(|\Delta|)\le\log2\) for the whole deployment. This tests sharing of *split preferences*. Both component predictors must still issue forecasts and receive updates. The historical one-gate tie gives no evidence to choose the degree of sharing. Two disjoint post-deployment gates make sharing testable. Nested gates test whether an intermediate pruning merits mass, as the reversal fixture illustrates. [Round-two decision criterion](../BRIEF.md)
