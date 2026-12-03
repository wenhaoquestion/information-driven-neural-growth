# Independent proof check: a cheapest first merge can be extended to three cells

M7, 2026-10-25. This note independently checks the parent's new greedy five-to-three lemma. It does not re-investigate the fixed-original-pair counterexample. Verdict: the lemma is correct, including the fixed-minimizer quantifier, threshold classification, unnormalized intermediate masses, and all KL estimates.

## 1. Precise lemma

Take five aggregate binary cells with positive masses m_i>=gamma, sum_i m_i=1, and interior means x_i. Their total entropy is

\[
H=\sum_{i=1}^5m_i h(x_i),\qquad
h(x)=-x\log x-(1-x)\log(1-x).
\]

Use natural logarithms and define

\[
L=\log(1/\gamma),\quad\lambda=\log(L+1),\quad
t=(L+1)^{-1},\quad C=(L+1)/\lambda,\quad K=1+C.
\]

Existence of five masses already implies gamma<=1/5, hence L>1. For two of the initial cells, let J_ij be their entropy merge increment. Fix **any** global minimizer e of the ten pair increments, and perform that merge, producing a prescribed four-cell partition Q.

**Claim.** There exists an exact three-cell coarsening P of that particular Q with

\[
\boxed{R(P)\le8K H.} \tag{1}
\]

Thus the cheapest first merge is not changed when choosing the second step. The input cells can themselves be arbitrary noncontiguous cells of an underlying source; the argument uses only their masses and means.

## 2. Accepted entropy inputs and the simple cases

Use the accepted M5 pair bound and the accepted M6 threshold-coarsening bound. In their current notation:

1. For two cells whose means lie in one of the intervals
   \[
   \mathcal L=(0,t],\quad\mathcal M=(t,1-t),\quad
   \mathcal R=[1-t,1),
   \]
   their merge gap is at most C times their own entropy sum.
2. Grouping any input cells by these three intervals produces total risk at most K times their input entropy. Empty groups may be omitted.
3. Among any four cells of masses at least gamma and total mass at most one, some pair merge costs at most C times their entropy sum.

These statements use original masses, not normalized selected-cell masses. In a tail the cancellation of old entropy gives the gap bound; in the middle h(x)>=h(t)>=1/C and h(x)<=log2 suffice.

If e's means lie in one threshold interval, the threshold coarse partition is already a coarsening of Q. Its risk is at most K H. If it has fewer than three nonempty groups, split groups along whole Q-cells to reach exactly three; Q has four cells, so this is possible and only decreases risk. This proves (1) in this case.

Otherwise e crosses threshold intervals. Inspect the other three initial cells. If any two, forming f, share an interval, then e and f are disjoint pairs and

\[
J_e\le J_f\le C H_f.
\]

After merging e first and f second, the total risk is

\[
H+J_e+J_f\le H+2C H_f\le(1+2C)H\le8KH.
\tag{2}
\]

This construction preserves the specified first merge and gives exactly three cells.

## 3. The residual threshold configuration is exactly 221 up to reflection

Suppose neither simple case applies. Then e crosses threshold intervals, and the other three means lie in three different intervals, one in each of L,M,R.

We need the elementary nearest-pair assertion in this setting. For three distinct ordered means x<y<z with positive masses a,b,c, let q=(ax+cz)/(a+c). If y<=q, evaluating the x,y merge at report y gives

\[
J(a,b;x,y)\le a d(x\Vert y)\le a d(x\Vert q)
< a d(x\Vert q)+c d(z\Vert q)=J(a,c;x,z).
\]

The second inequality follows from
\(\partial_r d(x\Vert r)=(r-x)/(r(1-r))\) for r>x. If y>=q, the reflected argument gives J(b,c;y,z)<J(a,c;x,z). Thus every global minimum pair is adjacent when all means are distinct.

Tied means do not invalidate this use. A pair of tied means would have zero gap, whereas e's cross-interval gap is strictly positive. Thus the residual case contains no ties among any of the five means. The adjacency assertion therefore applies to the fixed e, even if several positive-gap pair minimizers exist.

Since the other three cells include a middle cell, an adjacent e cannot join a left-tail cell to a right-tail cell. It crosses either L/M or M/R. Reflect if necessary, so it crosses L/M. Sorting all five means then gives exactly

\[
x_1<x_2\le t<x_3<x_4<1-t\le x_5,
\qquad e=\{2,3\}.
\tag{3}
\]

Weak inequalities between x3,x4 would also suffice; strictness here just follows from the no-ties observation. The group counts are (2,2,1). This classification does not assume that the initial cells consist of contiguous original atoms.

## 4. Large-C proof, preserving e=23 in every branch

Assume C>=4 and put

\[
\alpha=C^{-1/2},\qquad \sigma=\log(1/\alpha)=\tfrac12\log C.
\]

The following parameter bounds hold:

\[
t\le\alpha\le1/2,\qquad
\sigma\ge\lambda/4,\qquad \sigma\ge\log2>1/2.
\tag{4}
\]

For t<=alpha, use lambda(L+1)>=2 log2>1 since L>=1. The second inequality follows from
\(\log C=\lambda-\log\lambda\ge\lambda/2\); equivalently, \(\lambda\ge2\log\lambda\), whose left-minus-right has positive minimum 2-2 log2 at lambda=2. The other statements follow from C>=4.

### 4.1 The third mean is still near zero

If x3<=alpha, all means in 123 are at most alpha. Let M be their total mass, z their total positive-label mass, and s0=log(1/x3)>=sigma. Since z>=gamma*x3 and M<=1, the usual tail estimate gives

\[
R(123)\le\left(1+\frac{L+1}{s_0}\right)(H_1+H_2+H_3)
\le(1+4C)(H_1+H_2+H_3).
\]

Merge 23 first, as prescribed, then merge its aggregate with cell 1. Keeping cells 4 and 5 separate gives

\[
R(P)\le(1+4C)H\le8K H.
\tag{5}
\]

The label-mass bound uses the actual original m3>=gamma. It does not assume the triple has fixed positive mass.

### 4.2 The fourth mean is near one

If x4>=1-alpha, then x5>=x4 and the pair 45 lies in the corresponding right tail. Reflection of the previous two-cell estimate gives

\[
J_{45}\le\frac{L+1}{\sigma}(H_4+H_5)
\le4C(H_4+H_5).
\]

Global minimality of the fixed e gives J23<=J45. These pairs are disjoint, so merging 23 then 45 yields

\[
R(P)=H+J_{23}+J_{45}
\le H+8C(H_4+H_5)
\le(1+8C)H\le8K H.
\tag{6}
\]

If both 4.1 and 4.2 apply, either construction is valid.

### 4.3 Both middle means are bounded away from the endpoints

The only remaining case is

\[
\alpha<x_3\le x_4<1-\alpha.
\]

Let mu=(m2*x2+m3*x3)/(m2+m3), the actual mean of the already merged cell 23. Since x2<=t<=alpha<x3,

\[
0<\mu<x_3\le x_4<1-\alpha,
\qquad 1-\mu>\alpha.
\tag{7}
\]

Global minimality and evaluation of the 34 merge at report x4 give

\[
J_{23}\le J_{34}\le m_3 d(x_3\Vert x_4)\le m_3\sigma.
\tag{8}
\]

The last inequality is valid because x4 belongs to [alpha,1-alpha]: for any Bernoulli posterior y,
\(d(y\Vert x_4)\le-y\log x_4-(1-y)\log(1-x_4)\le\sigma\).

On the other hand,

\[
J_{23}\ge m_3d(x_3\Vert\mu)
\ge m_3[x_3\log(x_3/\mu)-x_3].
\tag{9}
\]

For the last step, the second KL coordinate is at least
\((1-x_3)\log(1-x_3)\ge-x_3\). Combining (8) and (9), then using x3>=alpha and log(1/x3)<=sigma, yields

\[
\log(1/\mu)
\le\sigma+\sigma/\alpha+1.
\tag{10}
\]

By (7), log(1/(1-mu))<=sigma. Dropping the nonnegative entropy from KL and bounding its coordinate coefficients by one therefore gives

\[
d(x_4\Vert\mu)
\le\sigma/\alpha+2\sigma+1
\le3\sigma/\alpha.
\tag{11}
\]

The final step follows from alpha<=1/2 and sigma>=log2>1/2:
\(2\sigma+1\le4\sigma\le2\sigma/\alpha\).

Also x4 in [alpha,1-alpha] implies
\(h(x_4)\ge h(\alpha)\ge\alpha\sigma\). Evaluate the merge of aggregate 23 with cell 4 at report mu. This gives

\[
J(23,4)\le m_4d(x_4\Vert\mu)
\le3C H_4.
\tag{12}
\]

The first merge itself obeys, from (8) and the same entropy floor for x3,

\[
J_{23}\le m_3\sigma\le H_3/\alpha\le C H_3.
\tag{13}
\]

Thus merging 23 first and then cell 4 produces 1|234|5 with

\[
R(P)=H+J_{23}+J(23,4)
\le H+C H_3+3C H_4
\le(1+3C)H\le8K H.
\tag{14}
\]

Every mass and entropy in these bounds retains its original scale; no intermediate normalization changes gamma.

## 5. Small-C case

If C<4, select any four of the original five aggregate cells and apply the accepted M5 lemma. Since e is globally cheapest among all ten pairs,

\[
J_e\le C H,
\qquad R(Q)=H+J_e\le K H.
\]

The four cells after this prescribed merge still have masses at least gamma and total mass one. Apply M5 once more to obtain a three-cell coarsening with

\[
R(P)\le K R(Q)\le K^2H<5K H<8K H,
\]

because K=1+C<5. The first merge remains unchanged. Together with Sections 2–4, this proves the claim for all feasible gamma and any fixed globally cheapest first pair.

## 6. Checked interface to the complete M7 closure

The new local lemma applies exactly to the compatible-bottom branch of pair_repair.md. Suppose an original six-state source admits a flat-five S refining a flat-four Q. Since their exact cell counts differ by one, Q is obtained by merging a single pair of S-cells. That pair is globally cheapest among S's ten aggregate pair merges: a cheaper merge would contradict the unrestricted flat-four optimality of Q.

Apply (1) to these five S-cells with H=U5 and the particular first merge defining Q. The constructed chain retains both optimal lower levels and has coarse risk at most 8K U5. Its price is at most max(1,8K/p), where p=U3/U5>=1. A different complete chain retaining a flat-three optimum and refining twice has price at most p. Choosing the better gives

\[
\min\{p,\max(1,8K/p)\}\le\sqrt{8K}.
\tag{15}
\]

The independently established incompatible-bottom branch in pair_repair.md gives the stronger bound sqrt K there. Thus the two cases cover every source and supply the uniform three-level upper bound sqrt(8K), conditional only on that separately proved exchange theorem. The accepted M4 lower-bound interface then matches its growth order. This note's main independent verification is the full greedy lemma and the compatible-branch interface; it does not rerun any old lower-bound certificate.

## 7. Verification outcome

No blocking flaw was found. In particular:

- The minimum first pair is fixed throughout, including ties in pair cost.
- Centroid ties are harmless in the simple same-interval case and impossible in the residual cross-interval positive-gap case.
- The residual group counts and pair positions follow from adjacency, rather than being assumed.
- The s-dependent entropy subtraction, mu lower bound, and both KL directions have the correct signs.
- Every second merge is compatible with the prescribed four-cell partition.
- Exact capacities, original mass floors, interior centroids, and total-risk entropy are preserved.

All checking was symbolic. Numerical and training runs and their runtime remain zero. No external originality or training-benefit claim is made.
