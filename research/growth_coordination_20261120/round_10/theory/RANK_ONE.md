# What a rank-one interaction head can learn

A fixed rank-one factorization machine can express either registered single-pair signal exactly. For the two disjoint terms \(+1.2z_Az_B-1.2z_Cz_D\), every such machine has **at least 0.01490194 nats of expected excess log loss per post-change visit** against the true conditional probabilities. This holds for arbitrary main effects, intercept and factor sizes, conditional on any past training state. The bound concerns the independent signed inputs and exogenous baseline in the [controlled design](../BRIEF.md).

## Exact representation and its limits

For independent fair signs \(z_i\), the rank-one interaction logit is

\[
 Q_v(z)=\tfrac12[(v^\top z)^2-\|v\|^2]
       =\sum_{i<j}v_i v_j z_i z_j .
\]

The constant, individual signs and distinct sign products are orthonormal under the uniform cube. Thus the coefficient of each pair is identifiable from the full logit, even when the intercept and main effects may be refitted. The name *rank one* refers to the Gram factorization \(vv^\top\), whose off-diagonal entries supply the pair coefficients. [Rendle, *Factorization Machines* (2010)](https://www.ismll.uni-hildesheim.de/pub/pdfs/Rendle2010FM.pdf)

- The support of the nonzero pair coefficients is a complete graph on the nonzero factor coordinates, together with isolated vertices. Either sign of a single edge \(a\) is attainable using just \(\sqrt{|a|}\) and \(\operatorname{sign}(a)\sqrt{|a|}\). Every nonzero triangle has positive sign product because \(\beta_{ij}\beta_{ik}\beta_{jk}=v_i^2v_j^2v_k^2\).
- To test a proposed nonzero complete subgraph of at least three vertices, choose distinct \(i,j,k\) there. Require \(s=\beta_{ij}\beta_{ik}/\beta_{jk}>0\), then set \(v_i=\sqrt{s}\), \(v_h=\beta_{ih}/v_i\) on the remaining vertices, and verify every edge product. This is necessary and sufficient, including magnitude constraints such as \(\beta_{ij}\beta_{k\ell}=\beta_{ik}\beta_{j\ell}\) on four distinct vertices.
- Allowing diverging factors adds exactly weighted stars to the closure of the representable pair coefficients. If a sequence of all off-diagonal products converges, bounded factors have a convergent subsequence. Otherwise pass to a subsequence with \(|v_i|\to\infty\) at one vertex. Bounded \(v_i v_j\) then forces all other \(v_j\to0\), so only edges incident to \(i\) can survive. Conversely, setting \(v_i=t,\ v_j=\beta_{ij}/t\) approximates any star as \(t\to\infty\). Two disjoint nonzero edges remain outside this closure.

## Two sharp distances on the independent cube

Write the target pair coefficients as \(a\) on 12, \(b\) on 34 and zero on the other edges. Put \(A=|a|,\ B=|b|>0\). After conditioning on nuisance signs and the base, terms involving one of the four relevant signs and a nuisance sign become main effects on this four-sign cube. Let \(\Delta\) denote the fitted logit minus the true logit.

**Squared logit error.** Put \(s=|v_1v_2|,\ t=|v_3v_4|\) and take \(A\ge B\) by relabeling. The sum of squared spurious cross coefficients is \((v_1^2+v_2^2)(v_3^2+v_4^2)\ge4st\). Orthogonality gives

\[
 \mathbb E[\Delta^2]\ \ge\ (s-A)^2+(t-B)^2+4st
 =B^2+(s+t-A)^2+2st+2(A-B)t.
\]

Keeping the stronger edge, setting other factors to zero and matching the true main effects attains equality at \(s=A,\ t=0\). The exact minimum is therefore \(\min(A^2,B^2)\), or **1.44** in the registered two-edge law.

**Largest pair-coefficient error.** Let \(e\) be the maximum absolute error over the six pair coefficients. If \(e<\min(A,B)\), the identity \(|v_1v_2||v_3v_4|=|v_1v_3||v_2v_4|\) implies \((A-e)(B-e)\le e^2\). Hence \(e\ge AB/(A+B)\), which also holds when \(e\ge\min(A,B)\). Equality is achieved by \(v=(A,a,B,b)/\sqrt{A+B}\). Each pair-coefficient error is \(\mathbb E[\Delta z_i z_j]\) on the four-sign cube, so \(\mathbb E|\Delta|\ge AB/(A+B)\), or **0.6** here. This lower bound survives arbitrary main-effect refitting and unbounded factors.

## From logits to log loss without bounding the fitted parameters

Let \(\psi(x)=\log(1+e^x)\) and \(\sigma=\psi'\). For true logit \(x\) and fitted logit \(x+\delta\), expected excess loss is the Bernoulli relative entropy \(\psi(x+\delta)-\psi(x)-\sigma(x)\delta\). If \(|x|\le M\), the integral remainder is at least \(g_M(|\delta|)\), where

\[
 g_M(u)=\int_0^u (u-t)\psi''(M+t)\,dt
       =\psi(M+u)-\psi(M)-\sigma(M)u .
\]

Indeed \(\psi''\) is even and decreases with absolute logit, and \(|x\pm t|\le M+t\). The function \(g_M\) is convex and increasing on \(u\ge0\). Jensen's inequality and the preceding absolute-error bound give conditional expected KL at least \(g_M(0.6)\).

Condition on the independent base logit \(\pm0.4\), anchor effect \(\pm0.65\), all other nuisance inputs, and the training history. The four remaining signs are still independent and fair. The true absolute logit is bounded by \(M=2.4+|\pm0.4\pm0.65|\). The two equally likely strata have bounds 2.65 and 3.45. Thus the curvature argument alone gives \([g_{2.65}(0.6)+g_{3.45}(0.6)]/2=0.0069246021\) nats per visit.

The signed coefficient error yields a stronger bound using the same sixteen cases in each stratum. Write \(D(t\|q)\) for Bernoulli relative entropy. Put \(c=\text{base}+\text{anchor}\), let \(q=\sigma(c+1.2z_1z_2-1.2z_3z_4)\), and let \(p\) be the fitted probability. For some signed edge \(W=\pm z_i z_j\), the coefficient bound above gives \(\mathbb E[W\Delta]\ge0.6\). For any \(\lambda>0\) for which \(t=q+\lambda W\) lies in \((0,1)\) in all cells, expansion of the Bernoulli logarithms gives

\[
 D(q\|p)=D(t\|p)+\lambda W\Delta-D(t\|q).
\]

Dropping the first nonnegative term and averaging gives \(\mathbb E D(q\|p)\ge0.6\lambda-\mathbb E D(q+\lambda W\|q)\) for that signed edge. Ten signed directions suffice. If \(\beta_{12}\le0.6\) use \(W=-z_1z_2\), and if \(\beta_{34}\ge-0.6\) use \(W=+z_3z_4\). Otherwise \(|\beta_{13}\beta_{24}|=|\beta_{12}\beta_{34}|>0.36\), so a signed cross edge witnesses error at least 0.6. Take the smallest bound across the two indicated planted directions and both signs of the four cross edges. With \(\lambda=0.0294\) when \(|c|=1.05\) and \(0.0556\) when \(|c|=0.25\), enumeration gives respective lower bounds 0.0112271540 and 0.0185767325. Both choices keep every tilted probability interior. Averaging the strata gives **0.01490194333 nats per visit**, or **at least 152.59 expected nats over 10,240 shifted visits**. This bound needs only the two specified values of \(\lambda\) and a finite sum.

Enumerating the 64 combinations of baseline, anchor and four signs gives oracle risk 0.4673442 nats per visit. A feasible rank-one head retaining the \(+1.2\) edge and matching the anchor and base has risk 0.5844850. Thus the best rank-one population excess is between **0.01490194 and 0.1171408** nats. A head with separate coefficients on both true pairs can represent the oracle. Its realized forecasts still depend on when those coefficients become available and how well they are estimated. Historical routes may occupy restricted feature grids, where different pair patterns describe the same function.

## Training and cost

The factor derivative before updating is \(\partial Q_v/\partial v_i=z_i(v^\top z)-v_i\). An exactly zero vector stays at zero under the specified likelihood-plus-ridge gradient, regardless of how revealing the labels are. Nonzero initialization avoids this particular stationary point. Global sign reversal of \(v\) preserves every forecast. The objective is nonconvex in \(v\), and initialization, coordinate AdaGrad history, ridge and gradient clipping can affect acquisition even for a perfectly representable single edge. The registered head starts each coordinate uniformly in \([-0.05,0.05]\) with an exact-zero fallback, uses ridge \(10^{-4}\), clips each factor gradient at \(\pm2\) and uses factor step scale 0.1. The main and factor gradients share the same pre-update prediction. [Optimizer contract](../prototype/FACTOR.md)

The quadratic identity costs two length-\(J\) dot products for the interaction and \(J\) coordinate gradients per training row. Per route there are \(2J+1\) fitted scalars and \(J+1\) optimizer scalars, giving \(8(3J+2)\) persistent numerical bytes (304 at \(J=12\), 1,096 at \(J=45\)). This head reads all signs and performs no per-pair evidence tests. Timing, input preparation and transient storage remain distinct costs.

The checker verifies both sharp witnesses, explicit-pair versus linear-work logits, Parseval's identity on signed cubes, a diverging star sequence, coordinate derivatives and the population risk certificate. An independent explicit-pair optimizer on 256 rows at width 12 reproduced the production probabilities within \(2.23\times10^{-16}\), its final parameters and accumulators within \(10^{-11}\), and the 304-byte persistent state. [Executable check](check_rank_one.py) · [Production head](../prototype/factor_head.py)

~~~sh
python3 -B research/growth_coordination_20261120/round_10/theory/check_rank_one.py
.venv/bin/python -B research/growth_coordination_20261120/round_10/theory/check_rank_one.py --prototype
~~~
