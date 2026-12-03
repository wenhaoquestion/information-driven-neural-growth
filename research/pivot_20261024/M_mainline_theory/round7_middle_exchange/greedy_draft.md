# Five aggregate cells: retaining a cheapest first merge costs at most 8K at three cells

Root derivation within M7, 2026-10-25. Pure analysis. Three independent checks completed without a blocking issue; the integrated theorem is in THEORY.md. This lemma concerns a cheapest merge of **five aggregate cells**; it does not insist on the globally cheapest original six-state pair throughout the hierarchy.

## Statement

Let five cells have masses m_i>=gamma, total mass one, and interior binary means x_i. Ties are permitted. Put

\[
H_i=m_i h(x_i),\quad H=\sum_iH_i,
\quad L=\log(1/\gamma),\quad\lambda=\log(L+1),
\quad C=\frac{L+1}{\lambda},\quad K=1+C,\quad t=\frac1{L+1}.
\]

Here L>=log5>1. Fix **any** pair e attaining the smallest pair Jensen gap among these five cells. Let Q4 be the four-cell partition obtained by merging e. There is an exact-three partition P3 coarser than this fixed Q4 such that

\[
\boxed{R(P_3)\le8KH.} \tag{1}
\]

No original mass is renormalized. The other aggregate cells need not be contiguous subsets of a larger original source.

## Preparations

For two cells, the merge increment is

\[
J(a,b;x,y)=\min_q\{a\,d(x\Vert q)+b\,d(y\Vert q)\},
\]

where d is binary KL. At the minimizing weighted mean mu it is the sum of the two KL terms. Therefore it is at most either report-evaluation bound, such as b d(y||x), and at least each nonnegative KL summand at mu.

If ordered means x<y<z have respective masses a,b,c, set q=(ax+cz)/(a+c). If y<=q,

\[
J(a,b;x,y)\le a d(x\Vert y)\le a d(x\Vert q)<J(a,c;x,z).
\]

If y>=q, use J(b,c;y,z)<=c d(z||y)<=c d(z||q)<J(a,c;x,z). The monotonicity follows from the report derivative (q-x)/[q(1-q)] of d(x||q). Consequently a positive globally cheapest pair is adjacent in sorted mean order. If any means coincide, the global minimum is zero, and any zero-gap selected pair has equal means and lies in a single threshold interval. Thus whenever the selected e crosses threshold intervals, it must be an adjacent pair with distinct means.

For any group of cell means <=a0<1, with maximum x*, let z=sum m_i x_i, M=sum m_i, s=log(1/x*)>=log(1/a0). The accepted M5 tail subtraction, in its group form, gives

\[
R(\text{group})-\sum H_i\le
\frac{L+1}{\log(1/a_0)}\sum H_i. \tag{2}
\]

Indeed z>=gamma x*, M<=1, merged risk<=z(L+s+1), and original entropy>=zs. This proves (2) without re-normalizing the group. Reflection gives the right-tail version. At a0=t its coefficient is C. Two means in the middle interval (t,1-t) also have merge increment <=C times their entropy sum, by the M5 middle entropy bound.

## Small C

If C<4, select any four of the original five cells and apply M5's accepted four-cell lemma. Since e is globally cheapest, its increment is at most C times the selected entropy, hence at most CH. Thus R(Q4)<=KH. Its four new cell masses are still at least gamma. One further M5 merge gives an exact-three coarsening of risk at most K²H<5KH<=8KH. This preserves the already fixed first merge e.

Henceforth C>=4.

## Threshold cases and their reduction

Divide the original five cell means into

\[
\mathcal L=(0,t],\qquad\mathcal M=(t,1-t),\qquad
\mathcal R=[1-t,1).
\]

If e lies in one interval, the threshold grouping is a coarsening of Q4 and has risk at most KH by the accepted M6 threshold lemma. If fewer than three groups are nonempty, refine along whole Q4 cells to obtain exactly three without raising risk.

Suppose e crosses intervals. If two of the three cells outside e lie in one interval, call that pair f. Its gap satisfies J_f<=C H_f by (2) or the middle bound, and J_e<=J_f by cheapestness. Merge e and f, leaving the last cell alone. This exact-three partition has risk

\[
H+J_e+J_f\le H+2J_f\le(1+2C)H\le2KH. \tag{3}
\]

It remains that the three cells outside e occupy three different intervals. Since a cross-interval minimum pair is adjacent in mean order, e cannot connect L to R across the remaining middle cell. By reflection we may take e to connect L to M. The sorted configuration is necessarily

\[
x_1\le x_2\le t<x_3\le x_4<1-t\le x_5,
\qquad e=\{2,3\}. \tag{4}
\]

This is the only remaining case (up to reflection).

## Enlarged threshold

Set

\[
\alpha=C^{-1/2},\qquad \sigma=\log(1/\alpha)=\tfrac12\log C.
\]

Then t<=alpha<=1/2. The first inequality follows from lambda(L+1)>=2log2>1 for L>=1. Also

\[
\sigma=\tfrac12(\lambda-\log\lambda)\ge\lambda/4,\qquad
\sigma\ge\log2. \tag{5}
\]

For the first bound use log(lambda)<=lambda/2 for every lambda>0; the minimum of lambda/2-log(lambda) occurs at lambda=2 and equals 1-log2>0.

### Case A: x3<=alpha

All three means x1,x2,x3 are at most alpha. Coarsen Q4 by adjoining cell 1 to the retained pair 23. By (2),

\[
R(123\mid4\mid5)
\le H+\frac{L+1}{\sigma}(H_1+H_2+H_3)
\le(1+4C)H\le4KH. \tag{6}
\]

### Case B: x4>=1-alpha

Both x4,x5 lie in the enlarged right tail. Merge pair 45 in addition to 23. Equation (2) and cheapestness give

\[
J_{23}\le J_{45}\le\frac{L+1}{\sigma}(H_4+H_5)
\le4C(H_4+H_5).
\]

Consequently

\[
R(1\mid23\mid45)\le H+2J_{45}\le(1+8C)H\le8KH. \tag{7}
\]

### Case C: alpha<x3<=x4<1-alpha

Let mu=(m2 x2+m3 x3)/(m2+m3), the centroid of the already merged pair 23. Compare its gap with the available original pair 34. Because both x4 and 1-x4 exceed alpha,

\[
J_{23}\le J_{34}\le m_3 d(x_3\Vert x_4)\le m_3\sigma. \tag{8}
\]

The last bound drops -h(x3) from KL and bounds both cross-entropy logarithms by sigma. On the other hand,

\[
J_{23}\ge m_3d(x_3\Vert\mu)
\ge m_3[x_3\log(x_3/\mu)-x_3], \tag{9}
\]

since (1-x3)log((1-x3)/(1-mu))>=(1-x3)log(1-x3)>=-x3. Equations (8)–(9) imply

\[
\log(1/\mu)\le\log(1/x_3)+\sigma/x_3+1
\le\sigma+\sigma/\alpha+1. \tag{10}
\]

Moreover mu<=x3<=x4<1-alpha, so 1-mu>=alpha. Evaluating the second merge, between the retained pair 23 and cell 4, at the report mu yields

\[
\begin{aligned}
J_{23,4}
&\le m_4d(x_4\Vert\mu)\\
&\le m_4[\log(1/\mu)+\log(1/(1-\mu))]\\
&\le m_4[\sigma/\alpha+2\sigma+1]
\le m_4(3\sigma/\alpha).
\end{aligned} \tag{11}
\]

For the last step, alpha<=1/2 implies 2sigma<=sigma/alpha; sigma>=log2 and alpha<=1/2 imply 1<=sigma/alpha. Since x4 is in [alpha,1-alpha],

\[
h(x_4)\ge h(\alpha)\ge\alpha\sigma,
\qquad J_{23,4}\le3\alpha^{-2}H_4=3CH_4. \tag{12}
\]

Similarly h(x3)>=alpha sigma, so (8) gives

\[
J_{23}\le H_3/\alpha\le C H_3. \tag{13}
\]

Therefore the compatible coarsening 1|234|5 has

\[
R(1\mid234\mid5)=H+J_{23}+J_{23,4}
\le H+C H_3+3C H_4
\le(1+3C)H\le3KH. \tag{14}
\]

The cases exhaust (4). Together with the preliminary cases this proves (1) for every selected globally cheapest first merge, with no restriction on original cell memberships.

## Consequence when flat-four and flat-five optima are compatible

Suppose Q5 is flat optimal and Q4 is a flat optimum coarsening Q5. Since exact capacities differ by one, Q4 is obtained by one pair merge. That merge must be globally cheapest among Q5's five cells: any cheaper one would yield a lower four-cell total risk, contradicting flat optimality.

Apply (1) with H=U5 and this fixed first merge. It gives Q5 refining Q4 refining P3, with R5=U5, R4=U4 and R3<=8K U5. Its price is at most max(1,8K/p), p=U3/U5. A coarse-optimum-refinement chain has price at most p. Choosing between them yields

\[
\tau_{345}\le\min\{p,\max(1,8K/p)\}\le\sqrt{8K}. \tag{15}
\]

The separately checked pair_repair.md theorem handles the complementary case of no compatible flat-four/five optima, with bound sqrtK. Combining the two verified arguments, (15) yields the uniform upper sqrt(8K) in the original six-state model, matching the accepted lower order sqrt(L/logL). The constant eight is a proof allowance, not an optimality claim.
