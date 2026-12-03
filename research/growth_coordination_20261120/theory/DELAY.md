# Time to first growth after an interaction appears

## Statement

Let \(W\) be the number of root visits before the change. Condition on \(A_W\), the event that the root is still unsplit at the end of warm-up. Let \(T_W\) count post-change visits **through the update that promotes the root**, with \(T_W=\infty\) if it never promotes. The first forecast using the new route occurs on post-change visit \(T_W+1\). Root visits coincide with incoming records in this experiment. At a leaf, a delay in visits would require a separate model of its arrival times to convert to elapsed time.

Assume one fair binary gate \(B\), incoming probability \(1/2\), independent visits, permanent change at a fixed \(W\), and room for two leaves throughout. Warm-up labels are fair and independent of \(B\). After the change the side probabilities are \(1/2\pm d\), with the plus sign on gate 1. Equivalently the new logits are \(\pm a\), where \(d=\sigma(a)-1/2\), \(a\ge0\). The predictor keeps its entire warm history. Use the deployed root threshold, grids, and eligibility rules. [Controlled change](../../continuation_20261120/application/shared_offset/SHIFT_EN.md) · [Implementation](../../continuation_20261120/application/shared_offset/branch.py)

Write \(c=1/2048\), \(K_g=\log\cosh(g/2)\), and \(L=K_1+c=0.1206027882\). As \(W\) increases, the conditional delay has three regimes.

| Signal | First-promotion law given \(A_W\) |
|---|---|
| \(d>L\) | \(T_W/W\to L/(d-L)\) in probability. Every fixed finite warm-up is eventually followed by growth almost surely. |
| \(0\le d<L\) | \(\Pr(T_W<\infty\mid A_W)\to0\). |
| \(d=L\) | Every fixed finite warm-up is eventually followed by growth almost surely. \(T_W/W^2\) converges in distribution to the time at which a Brownian motion with variance rate \(1/4-L^2\) first hits \(L\). |

The critical logit magnitude is \(\log[(1/2+L)/(1/2-L)]=0.4921075\). The laws concern a fixed signal as \(W\to\infty\). In particular they supply no uniform near-critical approximation for a short warm-up.

## What the implementation accumulates

At constant incoming probability \(1/2\), one observation's log likelihood relative to the fair forecast is

\[
 \ell_g(Y)=g(Y-1/2)-K_g .
\]

Let \(n=W+k\), \(F_b(g)=\sum_{i\le n:B_i=b}\ell_g(Y_i)\), and \(F(h)=\sum_{i\le n}\ell_h(Y_i)\). For the five child offsets \(G=\{-2,-1,0,1,2\}\) and the 33 shared offsets \(H=\{-2,-1.875,\ldots,2\}\), the score is

\[
 S(W,k)=\sum_{b=0}^1\log\left(\tfrac15\sum_{g\in G}e^{F_b(g)}\right)
          -\max_{h\in H} F(h)-cn .
\]

The two log mixtures lie within \(2\log5\) of the best fitted pair. The test checks \(S\ge\tau=\log40\) and at least 16 visits on **each** side, including warm-up. The root allocation is 0.025, so \(\Pr(A_W)\ge0.975\) for every \(W\). We can keep evaluating the same root on a prospective stream after an imaginary crossing. Its first eligible crossing agrees with the actual tree up to promotion. [Grid envelope and false-split proof](../../continuation_20261120/application/shared_offset/THEORY.md) · [Stationary power calculation](../../continuation_20261120/application/shared_offset/POWER_EN.md)

## Derivation of the delay

Let \(u=k/(W+k)\) be the fraction of observations since the change. The pooled label stays fair, so the common log likelihood per visit is maximized at \(h=0\) in population. The population success rate within the positive side, pooled over both regimes, is \(1/2+ud\). By symmetry, maximizing the two expected side likelihoods gives the same magnitude \(g\) on both sides. The resulting score per visit, ignoring the bounded mixture cost, is

\[
 f(u)=\max_{g=0,1,2}\{gud-K_g\}-c .
\]

This curve controls a *first* crossing. To see this, couple the experiments at all \(W\) to prefixes of one IID warm stream and one independent IID post-change stream. For each of the 25 fixed expert pairs and 33 null offsets, the centered warm sum is \(o(W)\) almost surely. If \(E_k\) is the centered post-change sum, then \(\sup_{k\ge0}|E_k|/(W+k)\to0\) almost surely. The strong law controls large \(k\), and division by \(W\) controls the finitely many remaining terms. Taking finite maxima and including the bounded mixture cost gives

\[
 \sup_{k\ge0}\left|\frac{S(W,k)}{W+k}-f\!\left(\frac{k}{W+k}\right)\right|\to0 .
\]

Both warm side counts exceed 16 eventually almost surely. Conditioning on warm survival preserves convergence in probability because \(\Pr(A_W)\ge0.975\).

* **Above threshold.** The first zero occurs when \(ud=\min_{g=1,2}(K_g+c)/g=L\). The competing value for \(g=2\) is \(0.2171346\). The curve is strictly negative up to every fixed margin before \(u=L/d\) and strictly positive at any fixed point after it. Uniform convergence excludes all early crossings and forces one by the later point because \(\tau/n\to0\). Solving \(k/(W+k)=L/d\) proves the ratio law. For a fixed \(W\), the stationary post-change slope \(f(1)>0\) ensures eventual growth. Even at true offsets \(\pm2\), the \(\pm1\) experts determine the first crossing for long warm-ups.
* **Below threshold.** Here \(f(u)\le f(1)<0\) for every \(u\). Uniformity over the entire prospective future proves that the probability of *ever* crossing after a surviving warm-up tends to zero. For example \(a=0.2\) gives \(d=0.04983\) and strictly positive gate information. This is a counterexample to an eventual-growth guarantee based on positive information alone.
* **At threshold.** For each finite \(R\), the curve is strictly negative on \(0\le k\le RW\), so the conditional probability of crossing there tends to zero. For the longer time scale, take \(R>K_1/c\). Then for every \(k\ge RW\) the pooled signal \(ud\) stays strictly above \(K_1\), and each signed unit expert beats zero by a uniform positive margin per visit. Magnitude two and wrong-sign experts are also uniformly worse over this interval. The fine-grid null has its unique population optimum at zero with a uniform gap. The same uniform strong law thus gives the signed unit pair and null zero as empirical maximizers for all \(k\ge RW\), with probability tending to one. The log mixture for this pair equals its log likelihood minus \(2\log5\), up to an error tending uniformly to zero because every other weight is exponentially smaller.

  Let \(M_i=\mathbf1\{B_i=Y_i\}\). For the signed unit pair the per-visit log likelihood relative to zero is \(M_i-1/2-K_1\). On that long interval the score is therefore

  \[
  \sum_{\rm post}^{k}(M_i-1/2-L) -LW
    +\sum_{\rm warm}^{W}(M_i-1/2)-2\log5+o(1).
  \]

  The centered warm sum divided by \(W\) vanishes, including under \(A_W\). The post sum is independent of \(A_W\). At \(k=\lfloor tW^2\rfloor\), dividing the post sum by \(W\) yields the functional central limit theorem with variance rate \(v=1/4-L^2\). Its first \(RW\) increments have maximum absolute partial sum \(o_p(W)\). The Brownian maximum over \([0,t]\) has a continuous distribution at \(L>0\), giving, for \(t>0\),

  \[
  \lim_{W\to\infty}\Pr(T_W/W^2\le t\mid A_W)
     =2\{1-\Phi(L/\sqrt{vt})\}.
  \]

  The resulting asymptotic median is \(0.13579\,W^2\). For a *fixed* finite \(W\) the null eventually selects zero almost surely. The signed pair lower bound then contains an oscillating zero-mean random walk with unbounded limsup, proving eventual crossing. The distributional calculation is separate from any claim about the mean delay.

## A finite-sample deadline for the controlled change

For \(d>L\), a bound that includes the fixed threshold and both side counts complements the ratio limit. At a specified \(k\) the signed unit pair gives a lower bound on the numerator within \(2\log5\). Its centered match sum has expectation \(kd\), and Hoeffding bounds its shortfall by \(\sqrt{n\log(1/\eta)/2}\) with failure probability \(\eta\). The labels are independent fair coins marginally in both regimes. The best common grid log likelihood over zero is at most \(nD(\bar Y\|1/2)\), which exceeds \(\log(2/\eta)\) with probability at most \(\eta\) by the two binomial Chernoff tails. Thus

\[
 B(W,k;\eta)=kd-nL-2\log5-\sqrt{n\log(1/\eta)/2}-\log(2/\eta)
\]

is a lower bound on \(S(W,k)\) with probability at least \(1-2\eta\). Whenever \(B(W,k;\eta)\ge\log40\),

\[
 \Pr(T_W>k\mid A_W)\ \le\
 \frac{2\eta+2\Pr\{\operatorname{Bin}(n,1/2)<16\}}{0.975}.
\]

This follows by a union bound at the deadline. An earlier crossing also meets the deadline. For \(W=256,a=1,\eta=0.024\), \(k=781\) gives \(B=3.7744>\log40\), so the conditional probability of crossing by visit 781 is at least 95%. In the original 40 runs the median was 292 and the maximum was 587. Replacing the empirical counts by their expectations inside the exact score gives 342. Individual streams can cross before or after this deterministic reference curve. [Controlled observations](../../continuation_20261120/application/shared_offset/SHIFT_EN.md) · [Count-based check](check_delay.py)

## When the unsplit predictor already helps

**A learned calibration correction.** Set the incoming logit to \(-1\), keep the warm rate \(1/2\), and change the true logits to \(\pm1\). The root learns the shared \(+1\) correction, worth \(K_1=0.120115\) nats per warm visit in population against its incoming forecast. The effective forecast logits are now \(\{-3,-2,-1,0,1\}\). The common grid includes zero and the two aligned unit logits are available. Throughout the pooled change the target logits stay between \(-1\) and \(1\), so additional outer grid members cannot improve the population maximum. The same \(1.091865\,W\) law applies. [Calibrated replay](check_delay.py)

**An informative incoming forecast.** Let \(Z\) take \(-z,+z\) with equal probabilities, independently of the fair gate on each IID visit, and let \(U=\sigma(Z)\) be the incoming probability. During warm-up the conditional truth equals \(U\). After the change it is \(\sigma(Z+(2B-1)a)\). Write \(\psi(x)=\log(1+e^x)\) and set

\[
 d_z(a)=\mathbb E[\sigma(Z+a)]-\tfrac12,\qquad
 K_{z,g}=\mathbb E[\psi(Z+g)-\psi(Z)]-g/2,\qquad
 L_z=\min_{g=1,2}(K_{z,g}+c)/g .
\]

Subtracting the common incoming log likelihood gives the increment \(gY-\psi(Z+g)+\psi(Z)\). Symmetry gives marginal mean \(1/2\) throughout, \(K_{z,g}=K_{z,-g}\), and a common optimum at zero by strict concavity. Conditional on the positive gate, the pooled success rate is \(1/2+u d_z(a)\). The preceding finite-family proof now gives \(T_W/W\to L_z/(d_z(a)-L_z)\) for \(d_z(a)>L_z\), conditional on warm survival.

At \(z=a=1\) the already calibrated input saves \(0.110944\) expected warm nats per observation over predicting \(1/2\). With \(d_z=0.190399\) and \(L_z=0.0972642\), the predicted ratio is **1.044343**. A deterministic replay cycling through the four input/gate strata rounds each stratum's cumulative successes to the nearest target count within each phase. It keeps empirical discrepancies bounded while exercising the deployed predictor. At \(W=16{,}384\) it saved 0.110744 warm nats per visit and promoted after 17,184 further visits, a ratio of **1.048828**. This checks the quantitative prediction on a controlled sequence. The theorem itself assumes IID visits. [Informative-input replay](check_informative.py)
