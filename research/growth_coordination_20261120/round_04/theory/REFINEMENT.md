# When a promoted child bank can improve on its trained parent

The proposal detector, the one-step bank and the served parent/child gate compare different predictors. The proposal asks whether one bit can improve a **single shared offset**. The fixed bank already forecasts with the incumbent and all of the one-bit alternatives. A promotion earns lower future loss against that bank only if the newly available forecasts do better on subsequent labels. [Round-four contract](../BRIEF.md) · [Original detector](../../../continuation_20261120/application/shared_offset/branch.py) · [Commissioned fixed bank](../../round_03/checks/fixed_bank.py)

## Approximation and proposal conditions

Work within one deployment leaf. Let \(X=(U,B_1,\ldots,B_J)\) contain the incoming probability and the candidate bits. Let \(p(X)=\Pr(Y=1\mid X)\) and \(q_g(U)=\sigma(\operatorname{logit}U+g)\). Assume for the population calculations that the future labeled visits are IID from a persistent law, with \(U\) bounded away from zero and one. For a forecast \(u\), write \(u[y]=u^y(1-u)^{1-y}\). Its population log loss satisfies

\[
 R(h)=\mathbb E[-\log h(X)[Y]]
     =H(Y\mid X)+\mathbb E D_{\rm Bern}\big(p(X)\Vert h(X)\big).
\]

**What the parent learns.** Its elementary forecast class \(\mathcal H_1\) consists of the five constant offsets \(q_g(U)\) and the \(25J\) one-bit choices \(q_{g_{B_j}}(U)\), using \(G=\{-2,-1,0,1,2\}\). Duplicates can be combined. On its future observations, the bank's sequence likelihood is exactly

\[
 Q_F=\sum_{h\in\mathcal H_1}\beta_h Q_h .
\]

At commissioning, a common state has mass one half times its warmed offset posterior. A one-bit state has mass \(1/(2J)\) times the two warmed side masses. On a later suffix use the updated posterior masses at its start. This identity follows by multiplying successive Bayesian forecasts, first within each side and then across candidate models. Although individual predictions are convex averages, the *sequence* log loss of this bank competes with a fixed one-bit explanation per leaf. With fixed positive starting masses, the finite-class strong law gives \(L_F/n\to R_1=\min_{\mathcal H_1}R(h)\) almost surely. Ties among minimizers require no convergence of their mixing weights.

**What a split adds.** If candidate \(k\) promotes, each side receives its own one-step bank. The least risk on the resulting two routes is

\[
 R_{2,k}=\sum_{s=0}^1\Pr(B_k=s)\min_{h\in\mathcal H_1}
                    \mathbb E[-\log h(X)[Y]\mid B_k=s].
\]

The approximation gain is \(R_1-R_{2,k}\ge0\), since the same elementary policy can be used on both sides. More precisely, suppose the first promotion is finite and selects \(k\), the same IID law continues, and both sides have positive mass. Compare local growth to the pruning that accepts this split and retains each child's original bank forever. Its likelihood in the local mixture has prior mass at least \(1/8\) for the outer choice and at most two future child stops. Each retained bank assigns positive mass to the best elementary policy on its own visits. The finite-class strong law on these subsequences therefore yields \(\limsup (L_{\rm local}-L_F)/n\le R_{2,k}-R_1\) over subsequent visits almost surely. A strict gap gives eventual lower average loss even if the detector proposes further splits. The result permits different useful one-bit corrections in different contexts. On many warm leaves, weight each conditional risk by its visit probability. A rare leaf may contribute little during a finite deployment.

**What permits the first split.** Let \(R_{j,1}\) be the minimum risk of the 25 assignments using bit \(j\), and \(R_{\rm common,H}\) the minimum shared risk on the actual fine null grid \(H=\{-2,-1.875,\ldots,2\}\). The prospective score per visit of candidate \(j\) has limit

\[
 \rho_j=R_{\rm common,H}-R_{j,1}-1/2048 .
\]

The side mixtures are within \(2\log5\) of their best pair, and finite-grid maxima converge under the same law. A positive slope on a bit with positive probability on each side ensures eventual promotion of *some* bit when the leaf receives infinitely many visits and has a free slot. Each side must first have at least 16 visits. Finite warm sufficient statistics remain in the lifetime search and can delay promotion. The largest limiting slope need not win a random first crossing. A power claim for a *useful* split must address all possible winners or the chance that the selected winner is useful. The proposal compares to \(R_{\rm common,H}\), whereas prediction gain compares to \(R_1\). [Stationary proposal power](../../../continuation_20261120/application/shared_offset/POWER_EN.md) · [Warm-up delay](../../theory/DELAY.md)

## A detectable example with a positive future gain

Use one unsplit commissioned root, spare capacity, \(J=2\), \(U=1/2\), and independent fair bits \(A,B\). Following a finite warm-up, draw fresh IID labels with the following success probabilities. Set \(r=\sigma(-2)=0.1192029220\).

| \(A\) | \(B=0\) | \(B=1\) |
|---|---:|---:|
| 0 | \(r\) | \(r\) |
| 1 | \(r\) | \(1-r\) |

Writing \(h\) for binary entropy, each one-bit model sees branch means \(r\) and \(1/2\). Both lie on its offset grid. The best common alternative cannot do better than the best one-bit model. Thus

\[
 R_1=\tfrac12[h(r)+\log2]=0.5292405178,\qquad
 R_{2,A}=R_{2,B}=h(r)=0.3653338551 .
\]

**Refinement saves 0.1639066627 nats per visit asymptotically.** The pooled mean is \((r+1/2)/2=0.3096014610\). Its best fine-grid shared offset is \(-0.75\), giving \(\rho_A=\rho_B=0.0893433028\) nats per visit. The root must eventually open under the stated conditions, and either winner works. In its zero side the truth is constant. In its one side the other bit selects the two true offsets. The new child bank starts learning separate offsets for this second bit **on its first visit**. Its initial side weights agree, and later forecasts can use what each side has learned without waiting for a second hard promotion. If search continues, the varying bit on the interacting side has slope \(0.3273250442\); the constant-risk side's varying bit has slope \(-1/2048\). These slopes use the original hard detector, regardless of the probabilities served by the banks.

**Why the long-run result survives further growth.** On each child, put positive weight on the correct state in its first bank. If it promotes later, the local gate can retain that entire bank at a cost of at most \(\log2\) on future label likelihood. Each child only needs to retain its first bank once. The true probabilities also remain representable in every reachable hard child because only two bits exist and repeating a constant bit fails eligibility. The eventual finite tree, finite opening times and positive priors give the hard path the same entropy rate. For the local path, a single retained pruning already upper-bounds its cumulative loss by oracle loss plus a finite cost from the first promotion. Conversely, any normalized pre-label predictor has \(\mathbb E[Q/Q_*]=1\) on a fixed future length under the true law. Markov's inequality and summation over lengths give \(\liminf (L-L_*)/n\ge0\) almost surely. These arguments prove the loss rate without assuming which candidate wins or fitting an oracle on the scored suffix.

## A finite-horizon generalization guarantee

Suppose the root promotes at time \(\tau\) during the persistent AND regime. Conditional on its entire history including the triggering label, the next \(n\) observations are fresh under this IID law. Let \(Q_F,Q_C\) be the suffix likelihoods of its retained adaptive parent bank and the **served child path**, including any later gates. Since the equal-prior guard opens after the triggering prediction,

\[
 L_{\rm local}-L_F=\log2-\log(1+Q_C/Q_F).
\]

This is also the full deployment difference up to \(\tau+n\), because all earlier forecasts agree. Thus a strict future win is equivalent to \(Q_C>Q_F\). A common cap of at least two suffices once the first promotion has taken place.

For either root winner, the homogeneous child can select the now constant routing bit as its bank component and put offset \(-2\) on the only visited side. Its other side integrates to one. This contributes mass at least \((1/4)(1/5)=1/20\). The interacting child selects the other bit with its correct pair at mass \((1/4)(1/25)=1/100\). These are *new* candidate banks, initialized exactly as specified. The detector-inherited incumbent can have arbitrary positive weights. Retain each of the two initial child banks if it ever promotes, at a combined mass cost of at most a factor four. Therefore, on every future prefix,

\[
 Q_C\ge\pi_* Q_*,\quad \pi_*=1/8000,\qquad
 L_{\rm local}\le L_*+\log16000
\]

on the post-promotion suffix. \(Q_*\) is the likelihood under the true four-cell law. The outer gate costs one additional \(\log2\) in this oracle bound. Its exact sign comparison above uses no such extra charge.

For \(h\in\mathcal H_1\), define the one-observation probability affinity

\[
 a_h=\tfrac14\sum_{x\in\{0,1\}^2}
 [\sqrt{p(x)h(x)}+\sqrt{(1-p(x))(1-h(x))}] .
\]

Independence gives \(\mathbb E\sqrt{Q_h/Q_*}=a_h^n\) conditional on \(\mathcal F_\tau\). If the fixed bank ties or wins, \(Q_F/Q_*\ge\pi_*\). For *any* normalized parent posterior \(\beta\), Markov's inequality, subadditivity of the square root and Cauchy–Schwarz give

\[
 \Pr(L_{\rm local}\ge L_F\mid\mathcal F_\tau)
 \ \le\ \pi_*^{-1/2}\sum_h\sqrt{\beta_h}\,a_h^n
 \ \le\ \sqrt{\pi_*^{-1}\sum_h a_h^{2n}}.
\]

The one-step class has 45 distinct tables after the five constants shared between candidates are deduplicated. The largest affinity is 0.953879702353. Enumerating the tables gives upper bounds **0.051380 at \(n=166\)** and **0.048979 at \(n=167\)**. Thus 167 fresh visits guarantee at least 95% probability of a strictly lower full-deployment local loss, conditional on this first promotion and continuation of the stated law. The horizon can be a fixed deployment end \(T\) with \(T-\tau\ge167\). If growth occurs late or never occurs by \(T\), this conditional guarantee does not by itself establish a primary win. In particular, ties on missed paths belong in the full-deployment comparison. [Independent enumeration](check_horizon.py)

## What a future-loss comparison must assume

For arbitrary predictable bank forecasts \(q_F,q_L\), the expected one-step saving conditional on the history and current covariates is \(D(p_t\Vert q_F)-D(p_t\Vert q_L)\). Sum these across the entire prespecified future horizon, including zero contributions before the opening. This identity still holds for adaptive forecasts with dependent data if \(p_t\) denotes their true conditional label law. The particular IID slopes, affinity calculation and numerical margin above require their stronger assumptions. Pre-change history that grows with the scoring horizon can make warmed prior costs of order the horizon. A changed post-promotion law can reverse the sign even after the detector has earned a large score.

As a positive-detection control, let the truth depend only on \(A\), via offsets \(\pm2\). The detector for \(A\) has positive slope, but the fixed bank already has an exact component. Its approximation gap is zero. Resetting some offsets at child birth can still change finite-horizon loss after a shift. At the other extreme, parity leaves an approximation gap but gives the individual proposal coordinates an exact marginal null. With the documented balanced warm state of 8,192 visits, its chance of *ever* opening is at most \(0.00001832\). These examples separate an attainable predictor from a detector that can reach it. [Parity proof and warm-state calculation](PARITY.md)

## What a larger fixed alternative changes

A fixed bank with one independent five-offset predictor in each of the four \((A,B)\) cells contains the exact truth for both AND and parity. From fresh uniform cell priors its cumulative loss is within \(4\log5=6.43775\) nats of any fixed four-offset assignment on every prefix. Only visited cells need to pay this price. From warmed cells the charge is the sum of negative log posterior masses of the chosen offsets in those cells, which can be much larger. The four-cell table begins forecasting with its full representation and needs no threshold crossing. Its different state at commissioning can still produce different finite-horizon results.

For \(J\) possible bits, a prespecified uniform mixture over all unordered pairs and their four-cell tables has a comparator bound \(\log\binom{J}{2}+4\log5\) from fresh equal priors if some pair represents the law. Another fixed alternative would allocate all \(2^J\) bit patterns. The cost depends on the dictionary: a known pair needs just four five-offset arrays, while explicit evaluation of every pair uses \(\binom{J}{2}\) tables. Structural refinement can allocate capacity only where useful routes were proposed; it also pays for its search, retained parents and delayed activation. A gain over the one-step incumbent demonstrates an approximation benefit for that class. Comparing with a registered, adequately sized fixed alternative and measuring storage, active evaluations and forecast time are necessary to establish an advantage of allocating capacity online.
