# M6: a conditional five-to-three compatibility lemma

Analytical contribution, 2026-10-25. No numerical experiment or old-result re-audit. This note studies a single nested five-to-four-to-three chain; it does not combine independently chosen two-level hierarchies.

## 1. Result and its exact remaining configurations

Write

\[
L=\log(1/\gamma),\quad \lambda=\log(L+1),\quad
t=(L+1)^{-1},\quad C=(L+1)/\lambda,\quad K=1+C.
\]

Consider five aggregate cells with masses at least gamma, total mass one, and interior binary means. Let their total entropy be H. Divide them into the three centroid buckets

\[
\mathcal L=\{x\le t\},\qquad
\mathcal M=\{t<x<1-t\},\qquad
\mathcal R=\{x\ge1-t\}.
\]

**Conditional compatibility lemma.** If at least one bucket contains three or more cells, there is one deterministic nested chain from the given five cells to four and then three cells satisfying

\[
R_4\le(1+B_L)H,\qquad R_3\le KH, \tag{1}
\]

where

\[
B_L=\max\left\{
\frac12\sqrt{C\left(1+\frac2\lambda\right)},
\frac{\lambda+2}{2\log2}
\right\}=O(\sqrt C). \tag{2}
\]

Thus a single additional compatibility condition improves the generic intermediate-level control from order C to order sqrt(C), while preserving the coordinator's one-factor final coarsening bound.

Among five cells the only uncovered bucket cardinalities are

\[
(|\mathcal L|,|\mathcal M|,|\mathcal R|)
\in\{(2,2,1),(2,1,2),(1,2,2)\}. \tag{3}
\]

The lemma does not claim that these remaining configurations are hard; it only isolates exactly where its within-bucket construction stops.

## 2. A cheap merge among three left-tail cells

Select three cells in the left bucket and order their means as
\(x_1\le x_2\le x_3\le t\). Set \(H_i=m_i h(x_i)\), \(H_{12}=H_1+H_2\), and \(s=\log(1/x_2)\ge\lambda\).

The accepted M5 tail estimate, applied on the original mass scale, gives

\[
J_{12}\le\frac{L+1}{s}H_{12}. \tag{4}
\]

For the other pair, evaluate its common Bernoulli report at x2. Since x2<=t<=1/2,

\[
\begin{aligned}
J_{23}
&\le m_3 d(x_3\Vert x_2)\\
&=m_3[-h(x_3)+x_3s-(1-x_3)\log(1-x_2)]\\
&\le m_3[x_3s+2x_2]
\le m_3x_3(s+2).
\end{aligned}
\]

All means in this bucket satisfy \(h(x_3)\ge x_3\log(1/x_3)\ge\lambda x_3\). Therefore

\[
J_{23}\le\frac{s+2}{\lambda}H_3. \tag{5}
\]

Taking the geometric mean of (4) and (5), using s>=lambda and then the arithmetic-geometric mean inequality, yields

\[
\begin{aligned}
\min(J_{12},J_{23})
&\le\sqrt{\frac{(L+1)(s+2)}{s\lambda}H_{12}H_3}\\
&\le\frac12\sqrt{C\left(1+\frac2\lambda\right)}
(H_1+H_2+H_3).
\end{aligned} \tag{6}
\]

Equivalently,

\[
\min(J_{12},J_{23})\le
\left[\tfrac12\sqrt{C(1+2/\lambda)}\right]
\sum_{i=1}^3 H_i. \tag{7}
\]

Reflection proves the same statement for three cells in the right bucket. Equal means give a zero merge gap and cause no difficulty.

## 3. A cheap merge among three middle cells

Among three middle means, at least two lie in the same closed half interval. By reflection it suffices to consider

\[
t<x\le y\le1/2.
\]

Let the corresponding masses be a,b. Evaluating the common report at x, just as above, gives

\[
J(a,b;x,y)\le b\,d(y\Vert x)
\le by\{\log(1/x)+2\}
\le by(\lambda+2). \tag{8}
\]

Concavity of h between 0 and 1/2 gives \(h(y)\ge2y\log2\). Hence

\[
J(a,b;x,y)\le\frac{\lambda+2}{2\log2}\,b h(y)
\le\frac{\lambda+2}{2\log2}\,H_{\rm selected}. \tag{9}
\]

The reflected argument handles two means in [1/2,1-t). Thus any middle bucket with at least three cells supplies a within-bucket merge obeying the second coefficient in (2). This argument does not assume equal masses.

## 4. The two bounds belong to one chain

Choose the within-bucket pair provided by Section 2 or 3 and merge it. Its gap is at most B_L times the entropy of the selected cells, hence at most B_L H. This establishes the four-cell risk bound in (1).

Now use the coordinator's threshold-coarsening lemma from COORDINATOR_ADDITION.md: coarsening the original five cells into their nonempty centroid buckets gives total risk at most KH. The first merge occurred wholly within one bucket, so this bucket partition is a coarsening of the newly constructed four-cell partition. The two steps are therefore compatible.

If fewer than three buckets are nonempty, split one or more bucket groups along the current four-cell blocks until there are exactly three coarse cells. Such a split can only decrease risk and retains compatibility with the four-cell level. This proves both inequalities in (1) for a single exact-five/four/three chain, allowing arbitrary noncontiguous original cell memberships.

The asymptotic bound in (2) follows because the first coefficient is asymptotic to sqrt(C)/2 and

\[
\frac{(\lambda+2)^2}{C}
=\frac{\lambda(\lambda+2)^2}{L+1}\longrightarrow0.
\]

## 5. Consequence for the actual six-state hierarchy problem

Suppose the six-state source has a flat five-cell optimum Q5 whose aggregate centroid buckets satisfy the lemma's condition. Apply (1) with H=U5. This gives one chain retaining Q5 with

\[
\frac{R_4}{U_4}\le1+B_L,
\qquad
\frac{R_3}{U_3}\le\frac{K}{U_3/U_5},
\qquad R_5/U_5=1,
\]

where U4>=U5 was used at the middle level. A different complete chain can retain a flat3 optimum and refine twice; all its risks are at most U3, so its price is at most U3/U5.

If U3/U5<=sqrt(K), choose the latter chain. Otherwise choose the Q5-based chain. This proves the conditional finite bound

\[
\boxed{\quad
\tau_{345}\le\max\{\sqrt K,1+B_L\}=O(\sqrt C).
\quad} \tag{10}
\]

Both candidates are single deterministic chains. No independent pairwise hierarchies are stitched together. Their risks include H0 throughout. The five-cell optimum's masses are the original aggregate masses, each at least gamma; no normalization changes the mass floor.

The sufficient condition is existence of one flat5 optimum with the bucket property. It is not claimed for all sources. By (3), any source not covered by this result must have every relevant flat5 optimum distributed as one of the three 2/2/1 bucket patterns.

## 6. Adversarial exploration and exact limitations

A proposed two-conflict mechanism tried to make the cheapest original pair central, while a four-cell optimum paired each of its members with an opposite-side buffer. Two distinct escape mechanisms invalidate a quick lower-bound inference:

- Making buffer-to-anchor merge costs large simultaneously adds buffer entropy. A scale comparison that treats that entropy as negligible can give a false fine-five denominator.
- More decisively, a central triple can retain the cheapest pair while combining both central states with one buffer. Splitting the outer pair above that triple supplies a compatible four-cell level. A proposed lower bound based only on the two separate buffer pairs omits this admissible chain.

No new source lower bound is claimed from those exploratory comparisons, and no parameter family was tuned or run. The proved contribution of this note is instead the nested compatibility lemma (1) and its actual six-state consequence (10).

The exact remaining issue for this route is to handle the three 2/2/1 bucket patterns. Each bucket then contains at most one candidate within-bucket pair, so the geometric-mean choice between two different merges used in (4)–(7), or the same-half choice among three middle cells, is unavailable. A cheap cross-bucket merge may destroy compatibility with the fixed threshold partition. Bounding its repair cost, or using the globally cheapest original-pair structure of Q5, requires an additional argument not supplied here.

## 7. Provenance and cost

The threshold coarsening and general K^(2/3) baseline come from the coordinator's COORDINATOR_ADDITION.md. The two-cell tail estimate (4) is an accepted M5 input; no M4/M5 theorem or certificate is re-audited. The new content is the same-bucket merge choice, its compatibility with the threshold coarse level, and the conditional matched-order consequence. No claim of external originality, global matched order, or training benefit is made. Numerical and training runs: zero.
