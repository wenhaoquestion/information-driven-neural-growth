# False promotions and late-change delay for logarithmic epochs

## Search contract and error spending

At commissioning, keep the trained binary routing tree and the live calibration posteriors. Clear the search bank of each warm leaf. At absolute binary address \(v\) of inherited depth \(d\), epoch \(e=1,2,\ldots\) spans up to \(m_e=\lceil128(1+\log e)\rceil\) **local labeled visits**. On each visit use the original \(J\) candidates, five alternative offsets, 33 common offsets, linear envelope charge \(c=1/2048\), both side counts at least 16, and the existing capacity cap. Test the last label of the epoch before resetting. On promotion the children inherit that epoch's side predictors and begin fresh searches. A failed epoch leaves the served predictor learning continuously. Only one bank is active at each leaf. [Contract](../BRIEF.md) · [Implemented schedule](../prototype/epoch.py)

**Theorem.** Write \(\alpha_v=\alpha/[2^d(d+1)(d+2)]\), with \(\alpha=0.05\). Use threshold \(b_{v,e}=\log(J/\alpha_v)+\log[e(e+1)]\). Conditional on the information at a fixed or stopping-time commissioning cut, the probability of ever promoting any leaf during a valid shared-offset null epoch after that cut is at most \(0.05\).

The null requires that the true conditional success probability on the epoch's tested visits is \(\sigma(\operatorname{logit} b_t+h_*)\), with a common \(h_*\in[-2,2]\) fixed at epoch start. The incoming probability, route, bits and eligibility to observe the case must be known before its outcome, or the assumed law must hold on the observed-label stream itself. Birth and reset times may be adaptive. The guarantee applies to epochs governed by this law at their starts. It does not assign causal meaning to the winning bit on an alternative.

**Proof.** Fix an address, epoch, and candidate. Conditional on its start, the numerator \(Q_j\) is the product of the normalized, pre-label probabilities from the two fresh side mixtures. Dividing by the true common-offset likelihood \(Q_*\) gives a nonnegative martingale starting at one under the null. Use factor one on inactive rows or after the bank closes. For an interior maximum of the common log likelihood, curvature has magnitude at most \(n/4\) and the grid has spacing \(1/8\). Rounding its maximum costs at most \(n(1/8)^2/32=cn\). Endpoints are on the grid. The implemented denominator therefore upper-bounds \(Q_*\) at every prefix. Ville's inequality bounds the probability of a score crossing by \(\alpha_v/[J e(e+1)]\). The side-count and capacity checks can only reduce promotions. [Original continuous-null argument](../../../continuation_20261120/application/shared_offset/THEORY.md)

Sum over the \(J\) candidates, then over epochs using \(\sum_{e\ge1}1/[e(e+1)]=1\), then over fixed binary addresses. At most \(2^d\) addresses exist at depth \(d\), and \(\sum_{d\ge0}1/[(d+1)(d+2)]=1\). Conditioning first on each random start and then on the cut justifies summation even for epochs never reached. A particular deployed forest with warm leaves \(u\) only uses addresses in those subtrees, giving the sharper cap \(\sum_u\alpha/[2^{d_u}(d_u+1)]\). A root alone spends at most 0.025 across its epochs.

This is a **post-cut** statement. Historical warm-up testing at 5% followed by a separate post-cut allocation at 5% has a whole-run union bound of 10%. A 5% whole-run design must allocate across both periods. The lifetime comparator continues its partly observed statistic and retains its original from-birth guarantee. Its conditional error allowance given an arbitrary cut state need not equal a fresh 5%. Reporting the union of promotions across different detector variants also requires accounting for the variants.

## Power model and the all-history comparator

For delay, consider a single monitored root with one candidate and room to promote throughout. Put \(b_t=1/2\) and draw independent fair gate bits \(B\). Before the change \(Y\) is an independent fair coin. After an unknown-to-the-detector permanent change, independently across visits, \(M=\mathbf1\{Y=B\}\) has probability \(p\in[1/2,1)\), independently of \(B\). The two side probabilities are \(1-p,p\) and the common marginal is still fair. Write \(d=p-1/2\),

\[
 K_g=\log\cosh(g/2),\qquad k_g=K_g+c,\qquad
 \rho(p)=\max_{g=0,1,2}(gd-k_g),\qquad b_e=\log40+\log[e(e+1)] .
\]

A signed magnitude-\(g\) pair earns log likelihood relative to zero minus the charge of \(g(M-1/2)-k_g\) per observation. Its numerator prior costs at most \(2\log5\). The fine-grid null maximizes at zero in population. Thus \(\rho\) is the clean stationary score slope. Use prospective root visits until first eligible crossing. This yields the same triggering label as the actual tree. All time units below are local labeled visits, with the next visit receiving the first forecast from the new structure.

Let \(W\) be post-cut quiet visits and \(W_0\) the old pre-cut history at this root. Its epoch index at onset obeys \(\sum_{j<e}m_j=128e\log e+O(e)\), so \(\log e\sim\log W\). With no earlier promotion and \(d>k_1\), the all-history delay is asymptotically \(k_1(W_0+W)/(d-k_1)\) in probability under the fair warm-up model. Reset-once gives the same coefficient times \(W\) when its bank has accumulated \(W\) fair visits. Both assume the respective warm lengths grow. Round one gives their subcritical and critical cases as well. [All-history result](../../theory/DELAY.md)

## How long a strong shift waits

The clean-epoch boundary is \(p_{\rm fast}=1/2+k_1+2/128=0.6362277882\). Above it, \(\rho>2/128\). In a fresh epoch starting at the change, the first-promotion delay divided by \(\log e\) tends in probability to \(h(0)=2/\rho(p)<128\). The threshold grows like \(2\log e\). Both side counts become eligible with probability tending to one.

The *position* of the change matters. Suppose it occurs after \((s+o(1))\log e\) warm visits in the current epoch, \(0\le s\le128\). Set

\[
 h(s)=\min_{g:\,gd>k_g}\frac{2+s k_g}{gd-k_g}.
\]

For a deterministic late onset, conditional on the root still being unsplit, the delay divided by \(\log e\) converges in probability to

| Current epoch | Delay coefficient |
|---|---:|
| \(h(s)<128-s\) | \(h(s)\) |
| \(h(s)>128-s\) | \(128-s+h(0)\) |

At equality, fluctuations can move the trigger across the reset, so these strict cases do not specify a single coefficient there. For arbitrary onset phase, waiting through the rest of this epoch and the first \(h(0)+\epsilon\) units of the next clean epoch gives an upper delay of \((128+2/\rho+\epsilon)\log e\) with probability tending to one. This upper bound also applies given the current history if future labels follow the fresh IID law and capacity remains available.

**Derivation.** At \(t\log e\) post-change visits before reset, the prospective score divided by \(\log e\) converges uniformly in \(0\le t\le128-s\) to \(\max_g[tgd-(s+t)k_g]\). The two finite log mixtures are within \(2\log5\) of their maximizers. The finitely many centered warm, post and pooled-null partial sums have maxima \(o_p(\log e)\) on these \(O(\log e)\) intervals by a bounded-increment maximal inequality. The population common optimum is zero. The first crossing of level two solves the displayed \(h(s)\), and a strict miss restarts the calculation in a clean window. The prospective calculation may ignore warm survival first and divide the resulting failure probability by a positive lower bound on survival under the null warm-up. A stopping time chosen for an atypical current bank need not have the deterministic-phase coefficient.

At the documented ±1 shift \(p=\sigma(1)=0.7310586\), \(\rho=0.11045579\) and \(h(0)=18.10679\). If \(s=32\), the old epoch can cross after \(53.04647\log e\) visits. If \(s=64\), it typically expires, giving \(82.10679\log e\) visits instead. The all-history coefficient on its pre-change length is 1.091865.

## Weak signals and repeated opportunities

Let \(P_e\) denote the probability of a crossing at any eligible prefix of one **clean** post-change epoch. For \(p<p_{\rm fast}\), \(P_e\to0\). Indeed the maximum score divided by \(m_e\) converges in probability to \(\max(0,\rho)\), strictly below \(b_e/m_e\to1/64\). This also excludes a typical crossing within any fixed number of late epochs. It does not decide whether \(\sum_e P_e\) is finite. For \(p=p_{\rm fast}\), the signed unit pair has a unique population optimum and zero is the unique common-grid optimum. At the endpoint \(m_e\rho-b_e=O(1)\). The match-count central limit theorem then gives endpoint crossing probability tending to \(1/2\). Consequently a fixed number of clean windows suffices for any fixed confidence if that number is chosen large enough.

**Sharp eventual boundary for this fair-gate family.** Define \(a=1/2+k_1\) and

\[
 p_*=\frac{\exp(a/2)-1}{\exp(1/2)-1}=0.5608512019 .
\]

* If \(1/2\le p<p_*\), the probability of ever promoting after a sufficiently late deterministic change tends to zero, conditional on reaching it unsplit.
* If \(p\ge p_*\), every surviving root with an infinite IID post-change stream and spare capacity eventually promotes almost surely. For \(p_*<p<p_{\rm fast}\) the number of windows required grows with age. [Rates within the weak-signal interval](WEAK_RATES.md)
* At \(p=p_*\), \(P_e=\Theta(1/e)\). For a change starting at a late fresh epoch, any fixed interior delay quantile is of order \(W\), and the mean delay is infinite. Thus an almost-sure lifetime crossing can coexist with very poor operational deadlines.

**Upper bound.** The numerator never exceeds the best of 25 pair likelihoods, and the null includes zero. For a correctly oriented magnitude \(g=1,2\), the exponential moment of its charged increment at \(\theta>0\) is

\[
 m_g(\theta,p)=e^{-\theta(g/2+k_g)}(1-p+p e^{\theta g}).
\]

The reversed orientation has a smaller or equal moment, and zero has moment \(\exp(-\theta c)<1\). An arbitrary pair has the average of the moments on its two equiprobable sides. At \(\theta=1/2\), the unit magnitude reaches moment one at \(p_*\). Magnitude two reaches it only at \(p=0.61023445\). For \(p<p_*\), by continuity some \(\theta>1/2\) keeps every moment at most one. Ville applied to the 25 exponentiated pair walks then gives \(P_e\le25\exp(-\theta b_e)=O(1/e^{2\theta})\) for epoch index \(e\). The series converges. The one partly pre-change epoch obeys the same bound from its fresh start since the fair warm-up moments are no higher. Summing the tail and conditioning on survival proves the late-change claim. For a fixed arbitrary history *inside* the onset bank, an immediate crossing may already be close.

**Lower bound, including equality.** For the signed unit pair put \(X=M-a\). At \(p=p_*\), \(\mathbb E\exp(X/2)=1\). Tilt the match law by this likelihood factor. The tilted match probability is \(0.67800471\), giving mean increment \(0.05740192>1/64\). The tilted walk therefore hits \(h_e=b_e+2\log5\) before the epoch ends with probability tending to one. Its overshoot is at most \(1-a\). Under the tilt the gate bits remain independent fair coins. Conditional on the entire match path and its hitting time \(n\), the sequences \(B\) and \(Y\) are each IID fair. They need not be independent of each other. Since \(n\ge h_e/(1-a)\to\infty\), eligibility and maximization of the fine null at zero hold together with probability tending to one. On this joint event the actual score crosses. Reversing the tilt at the hitting time yields

\[
 P_e\ge(1-o(1))\exp[-(h_e+1-a)/2]=\Omega(1/e).
\]

For \(p>p_*\) the unit-pair moment at \(1/2\) exceeds one and its tilted drift increases. The reverse change of measure now includes the factor \(m_1(1/2,p)^n\ge1\), so the same harmonic lower bound applies. Prospective clean epochs are independent on the specified stream. Their non-summable crossing probabilities imply eventual promotion from any surviving cut state. This uses monitored *prefixes*, including the endpoint.

At equality the aligned pair is the unique one with moment one at \(1/2\). Each other pair allows a strictly larger common \(\theta>1/2\), so a sharper union bound is \(P_e\le \exp(-b_e/2)+o(1/e)\). In particular \(\limsup eP_e\le1/\sqrt{40}<1\). The lower and upper harmonic bounds show that, from epoch \(E\), survival to epoch \(\lceil kE\rceil\) is bounded between powers of \(1/k\) for fixed \(k>1\). Choosing \(k\) close to one or sufficiently large brackets each fixed interior quantile by constant multiples of \(E\log E\) visits. For the mean, from any sufficiently late clean epoch the survival tail is at least a constant times \(j^{-C}\) through epoch \(j\) for some \(C<1\), by the product of \(1-P_i\). It has divergent sum. Earlier finite fresh starting epochs have positive probability of reaching that tail, for example via all-zero labels.

## Finite horizons and verification

For clean epochs entirely within a horizon the miss probability is the product \(\prod_e(1-P_e)\) conditional on their first fresh start. A partial final epoch uses only prefixes available by the deadline. A second way to see the horizon limitation is the universal fair-base bound \(S_n\le n[\log(2\sigma(2))-c]\). Every single-step alternative improvement over the fair forecast is at most \(\log(2\sigma(2))\) and the common denominator includes zero. Thus even perfect labels cannot trigger a fresh late epoch by a fixed visit deadline once its threshold exceeds that maximum cumulative score. This is a delay result on observed leaf visits. The cap, a disappearing signal or missing local arrivals can eliminate a forecast opportunity entirely.

For a constructive finite-horizon guarantee, take \(n\le m_e\) clean visits and \(0<\eta<1/2\). With probability at least \(1-2\eta\), the signed unit pair gives

\[
 S_n\ \ge\ n(p-a)-\sqrt{n\log(1/\eta)/2}-2\log5-\log(2/\eta).
\]

Hoeffding bounds the match-count shortfall. The pooled common-grid log likelihood over zero is at most \(nD(\bar Y\|1/2)\), which exceeds \(\log(2/\eta)\) with probability at most \(\eta\) by the two binomial Chernoff tails. Thus if this display exceeds \(b_e\), the chance of missing the deadline is at most \(2\eta+2\Pr\{\operatorname{Bin}(n,1/2)<16\}\). For the strong shift at the phase in the check below, epoch 22 is the first clean window. At its visit 409 and \(\eta=0.024\) the bound is 9.91724 nats against a threshold of 9.91542. Counting the 314 remaining visits of epoch 21 gives **at least 95% conditional probability of growth by post-change visit 723**, including any earlier trigger. This bound holds given the onset history of an eligible, still-unsplit root under the stated future law.

With 4,096 pre-cut warm visits and 8,192 more quiet visits, the change falls 204 visits into epoch 21, with 314 left. Substitution of expected counts into the exact implemented score predicts a strong epoch trigger after \(314+119=433\) visits. On the deterministic rounded track the online prototype triggered there exactly. The analogous predicted/observed delays are 13,480/13,477 for lifetime and 9,008/9,007 for reset-once. The expected-count calculation is a deterministic trajectory check. Independent IID paths and their right-censoring are summarized in the [lead handoff](README.md). [Count calculation and prototype replay](check_delay.py) · [Saved observations](check_delay.json)

At \(p_*\) a separate binomial dynamic program computes the probability of the first sufficient match-count crossing. At each possible crossing time it includes the exact fine-null center band for fair \(Y\) and subtracts the two fair-binomial side-count tails. It checks the critical tilt by independently recovering the match-walk hitting probability to relative error below \(10^{-10}\). At epoch \(10^4\) the resulting lower bound on actual crossing probability is \(1.38348\times10^{-6}\). At epoch \(10^{16}\) it is \(2.18321\times10^{-18}\). These finite values illustrate the small coefficient on the harmonic opportunity rate. [Critical-probability check](check_critical.py)
