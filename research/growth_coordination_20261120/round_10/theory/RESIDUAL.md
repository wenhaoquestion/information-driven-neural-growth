# What a residual pair nomination estimates

For a fixed warm-law parent on the independent cube, the sole population residual pair score is **0.333840** for the strong interaction and **0.159306** for the weak interaction. For two opposite disjoint interactions, the two scores are **+0.199130 and −0.199130**. At 128 changed observations, with 2,048 quiet observations still in the exponentially weighted history, the probability that any wrong pair ties or beats the strong pair under *exact* scoring is at most **2.275%**. This is a finite ranking guarantee for the stated parent. The state's update, the score presented to the ranking algorithm, the forward test, and the eventual trained coefficient are distinct stages. [Common design](../BRIEF.md) · [Executable calculation](check_residual.py)

## Population target and chronology

Use a single route's local label clock. At visit \(s\), let \(F_{s-1}\) contain past observations, previous decisions, model state and any fixed sketch. Let \(W_{ij,s}=z_{i,s}z_{j,s}\), \(p_s\) be the current arm's issued probability, and \(q_s=\Pr(Y_s=1\mid F_{s-1},\text{current inputs})\). The head may use the current features before issuing its forecast. Then

\[
 m_{ij,s}=\mathbb E[(Y_s-p_s)W_{ij,s}\mid F_{s-1}]
         =\mathbb E[(q_s-p_s)W_{ij,s}\mid F_{s-1}] .
\]

This equality needs correct temporal ordering, not calibration. It holds on constrained grids too. On an independent uniform signed cube, \(m_{ij,s}\) is the degree-two Walsh coefficient of the probability residual, averaged over any exogenous input. Equivalently it is the **negative derivative of the frozen parent's expected log loss** with respect to adding a coefficient \(bW_{ij}\) to its logit, at \(b=0\). The truth can contain an interaction while a parent that already issues \(q_s\) has zero residual score. An underfit parent can expose a residual product even when the true logit is additive. Correlated or deterministic predicates can assign large scores to proxy pairs.

For the numerical reference let \(L=\pm0.4\), \(a\) be the warm anchor sign, \(U=z_Az_B,\ V=z_Cz_D\) distinct disjoint pairs of nonanchor signs, and \(e=L+0.65a\). Use \(p=\sigma(e)\) on **every** row. In a changed pair law \(q=\sigma(e+gU+hV)\), the score on the first edge is

\[
 \mu_U(g,h)=\tfrac12\mathbb E_{L,a,V}
       [\sigma(e+g+hV)-\sigma(e-g+hV)] .
\]

The expression for \(\mu_V\) swaps the pairs. For every wrong pair its product has zero conditional mean given \(L,a,U,V\), except that when a designated pair is itself uninformative the expression above simply yields zero. One can see the cancellation by flipping both signs of each planted edge, or flipping an unrelated nuisance sign. For the stationary law the residual vanishes. In the registered linear-change law, flipping all signs and \(L\) negates \(q-p\) while preserving each product, so all pair scores vanish in expectation. The checker enumerates every one of the 66 pair moments over 8,192 baseline/sign configurations in each of the five laws. For a changing parent the subtraction of its own Walsh coefficients must be made anew.

## Finite data, carryover and stopping

Set \(\alpha=2^{-1/256}\), \(\rho=1-\alpha\), and \(w_{t,s}=\rho\alpha^{t-s}\). Starting at zero, an exact score after the closing label \(t\) is \(A_{ij,t}=\sum_{s\le t}w_{t,s}(Y_s-p_s)W_{ij,s}\). Its predictable target is the weighted sequence \(M_{ij,t}=\sum_{s\le t}w_{t,s}m_{ij,s}\). This can be a random matrix depending on feedback. At a fixed \(t\), the differences come from a bounded martingale-difference sequence. Each uncentered observation is in \([-1,1]\). Conditional Hoeffding and a union over \(P\) pairs give

\[
 \Pr\{\max_{ij}|A_{ij,t}-M_{ij,t}|\ge b\}
 \le 2P\exp[-b^2/(2V_t)],\qquad
 V_t=\sum_{s\le t}w_{t,s}^2
 =\frac{\rho}{2-\rho}(1-\alpha^{2t}).
\]

For \(R\) prespecified review times, union over those times as well, using \(V_{\max}\). For an unrestricted stopping time use all times in the finite horizon or a time-uniform bound. This avoids conditioning after the fact on an unusually favorable nomination or on surviving to capacity. A hypothetical continuation of a stopped statistic may be used in the proof to cover all actual nominations in its live prefix. In the new controls every forward test uses 64 local visits, the latest label contributes to the next nomination, and none of its evidence carries into the next test.

The normalized effective sample size is \(n_{\rm eff}=(1-\alpha^t)^2/V_t\), tending to **738.66**. At a single-pair change after quiet history the expected unnormalized true score after \(n\) changed labels is \((1-\alpha^n)\mu_U\) with this frozen parent. The preceding noise has not been erased. In a drifting law \(M_{ij,t}\) averages earlier residuals; matching it perfectly can select a pair whose effect has ended.

### A sharper bound at a specified nomination time

Keep the parent fixed as above, use independent rows with 2,048 quiet visits then \(n\) one-edge visits, and continue scoring every pair. For any wrong pair \(W\), its sign is fair independent of \((L,a,U,Y)\), even when the pair shares one endpoint with \(U\). Both \(D_\pm=(Y-p)(U\pm W)\) therefore have the same row distribution: zero with probability one half, and \(2U(Y-p)\) with probability one half. Set \(\epsilon=10^{-12}\), one unit of the registered rounding of absolute scores. If both \(A_U-A_W>\epsilon\) and \(A_U+A_W>\epsilon\) for all 65 competitors, the true pair also wins after rounding. For any positive \(c\), multiplying the independent one-row moments gives

\[
 \Pr(\text{incorrect exact top, including ties})
 \le \min\!\left\{1,\ 130\exp(c\epsilon/\rho)\prod_{s=1}^{2048+n}
       \mathbb E\exp[-c\,\alpha^{2048+n-s}D_{+,s}]\right\}.
\]

Each moment uses its own quiet or changed law. Dividing the score differences by the common scale \(\rho\) leaves the margin \(\epsilon/\rho\). The script sums over every baseline, anchor, parity and label value and chooses a scalar \(c\) that gives a useful bound. It assumes no independence between competing pair scores. The probability calculation uses the mathematical EWMA; floating-point errors in a particular implementation are outside the bound.

| Changed labels \(n\) | Strong \(g=1.8\), probability of a ranking failure at most | Weak \(g=0.75\), probability at most |
|---:|---:|---:|
| 64 | 1 | 1 |
| 128 | 0.022747 | 1 |
| 256 | \(4.97\times10^{-10}\) | 0.547335 |
| 512 | \(3.31\times10^{-25}\) | 0.000546 |

The value 1 is uninformative. These claims apply to the exact score vector at the specified time. Turning first place into a nomination requires that the pair be eligible, unserved, available under the no-immediate-repeat rule, and that a slot remain open. Turning a nomination into an admission takes a separate fresh block. Applying the independent-row moment product to an adapting parent or to the compressed rankings would require new assumptions. [Score and feedback analysis](SKETCH.md) · [Forward confirmation](CONFIRMATION.md)

## A larger exact score can nominate the worse grid offset

Use four independent fair signs \(z\) and two candidate products \(U=z_1z_2,\ V=z_3z_4\). Freeze a valid main-effects parent \(p=\sigma(1+z_1+z_2)\). Take the stationary conditional truth \(q=p-0.13+0.085U+0.081V\), which lies between 0.14294 and 0.98858 over all 16 cells. Exact population scores give 0.085 for \(U\), 0.081 for \(V\), and zero for all other pairs. No sampling or projection error is involved.

For any pair \(W\) the expected one-row log likelihood gain of a fixed confirmation offset \(d\) is

\[
 B_W(d)=\mathbb E[q\,dW-\log(1+p(e^{dW}-1))].
\]

There is a sufficient link from a derivative to a tested offset. The log-partition function \(\psi(x)=\log(1+e^x)\) has \(0<\psi''(x)\le1/4\). Applying Taylor's theorem at the parent logit and using \(W^2=1\) bounds the gain by \(d\,m_W-d^2/8\le B_W(d)\le d\,m_W\). Thus the registered offset \(d=\operatorname{sign}(m_W)\) has positive expected one-row gain whenever \(|m_W|>1/8\). The strong, weak and two-edge frozen-parent true scores all clear that sufficient threshold. The 64-label confirmation also depends on variation in the individual likelihood ratios.

Enumeration gives \(B_U(+1)=-0.00245517\) nats, and the other three nonzero offsets do worse. The runner-up has \(B_V(+1)=+0.00243016\) nats. Thus even on the same unchanged population, ranking the largest derivative at zero can select a candidate for which **every tested nonzero offset has negative expected gain**, ahead of a candidate with a positive one. The zero component remains available to the mixture. Individual 64-label outcomes can still cross or miss the threshold. The signed score measures local loss slope; the positive or negative value of training an appended coefficient also depends on its learned size, future data and the displaced use of a finite slot. [Sixteen-cell checker](check_residual.py)
