# M9: interval residuals and a three-cell entropy tradeoff

2026-10-25. Pure analysis. This note uses the root's separately checked two-level interval-witness lemma; it does not assert that an arbitrary complete hierarchy can be made interval. It sharpens the containment-exchange residuals and proves an independent scale-sensitive entropy inequality that rules out one proposed guard mechanism. The unrestricted uniform-composition question remains open.

## 1. What the adjacent interval reduction supplies

The proved adjacent lemma states that for nonnegative weights lambda,mu, the minimum of lambda R(P_k)+mu R(P_{k+1}) admits an interval two-level hierarchy after ordering the original six posterior means. Taking normalized weights 1/U_k and 1/U_{k+1}, a minimax-optimal adjacent witness of price at most T bounds the weighted minimum by 2T. Each of the two nonnegative summands is consequently at most 2T at an interval minimizer.

Thus one may select an interval witness (P2,P3) for A3(2T), an interval witness (Q4,Q5) for B4(2T), and a separate interval 3/4 witness of price at most 2T. These are still different hierarchies. In particular, this reduction does not force Q4 to refine P2 or P3.

The containment exchange in `threshold_sets.md` applies to these interval witnesses, with t=2T. Whenever its shared-parent hypotheses hold it constructs a full chain of price at most 4T; whenever its two-step containment hypotheses hold it constructs one of price at most 6T. These are sufficient conditions, not a proof that the conditions always hold.

## 2. The remaining interval shapes under a shared two-cell parent

Assume Q4 refines P2, so the two adjacent interval witnesses share the top coarse parent. Let S be the P2-cell that P3 splits into two, and let O be the other P2-cell, which is whole at level three. The containment theorem already succeeds unless Q4 has one whole cell O and three cells inside S, and neither P3-cell in S contains two complete Q4-cells.

The earlier unrestricted-cell classification then leaves only |S|=4 or 5. Interval order reduces these residuals further. The labels below are local positions within S; O lies wholly to one side of S. Reflection gives the opposite orientations.

### Quartet: one middle crossing pair

When |S|=4, |O|=2, the only failure is

\[
P_3|_S=12\mid34,\qquad Q_4|_S=1\mid23\mid4. \tag{1}
\]

The crossing pair must be the adjacent middle pair 23. Noninterval crossings such as 13 or 24 are excluded. Globally P3 has shape 2+2+2 and Q4 has shape 2+2+1+1. Its interval Q5 witness retains either pair 23 or the two-atom O-cell.

### Five atoms: a central triple or one crossing pair

When |S|=5, |O|=1, orient the shorter P3-cell first:

\[
P_3|_S=12\mid345.
\]

There are exactly two interval containment failures:

\[
Q_4|_S=1\mid234\mid5,
\qquad\text{or}\qquad
Q_4|_S=1\mid23\mid45. \tag{2}
\]

For the first, the only crossing triple consists of one atom from the short side and two from the long side. The Q5 witness retains either pair 23, which crosses P3's cut, or pair 34, which lies inside the long side.

For the second, pair 23 crosses the P3 cut and pair 45 lies inside the long side. The Q5 witness retains one of these two pairs. The unrestricted pattern with two disjoint crossing pairs is impossible for intervals: only one disjoint interval cell can cross a fixed cut.

For completeness, the other possible three-cell interval decompositions of five atoms are safe. A triple contained in 345 leaves both singleton cells in 12; a triple containing all of 12 leaves both singleton cells in 345. A pair equal to 12 leaves two whole Q4-cells inside 345. The remaining unsafe placements are exactly (2). When the shorter P3-cell is on the right, reflect every local label.

Therefore a shared interval P2 of shape 3+3 always gives a full chain of price at most 4T. The only failures of this particular certificate are the quartet (1) and the two five-atom patterns (2), up to reflection. These are failures of a sufficient exchange condition, not counterexamples to M9. A different witness or a different exchange may remove them.

## 3. A mass-floor-free three-cell entropy tradeoff

**Theorem.** Let three aggregate cells have positive masses m1,m2,m3 and ordered interior means

\[
0<x_1\le x_2\le x_3\le1/2.
\]

Put

\[
M=\sum_i m_i,\quad Z=\sum_i m_i x_i,\quad
H=\sum_i m_i h(x_i),\quad R=Mh(Z/M).
\]

Here H is their input total entropy and R is the risk of merging all three. Then some pair satisfies

\[
\boxed{
\min_{i<j} R(i\cup j)
\le C_0\sqrt{HR},\qquad
C_0=1+\frac1{2\log2}<2.
} \tag{3}
\]

The reflected result holds for three means in [1/2,1). There is no minimum-mass assumption and no normalization of M is required. This is a merged TOTAL-risk inequality, stronger for this purpose than an assertion only about the merge excess.

**Proof.** Let c=2 log 2. Concavity of h on [0,1/2] gives the chord bound h(x)>=c x. Hence

\[
cZ\le H\le R.
\]

Define

\[
u=H/R\in(0,1],\quad S=R/Z,\quad
q=\log(1/x_2),\quad q_0=S\sqrt u.
\]

We have uS=H/Z>=c and sqrt(HR)=Z q0.

If q<=q0, choose cells 2 and 3. Their mean is at least x2, and the bound h(y)<=y[log(1/y)+1] gives

\[
R(2\cup3)\le Z(q+1)
\le\sqrt{HR}+Z
\le\left(1+\frac1c\right)\sqrt{HR}. \tag{4}
\]

The last step uses Z<=H/c<=sqrt(HR)/c.

If q>=q0, choose cells 1 and 2 and let z12=m1 x1+m2 x2. Their input entropy is at least z12 q, so

\[
z_{12}\le H/q\le H/q_0=Z\sqrt u\le M/2.
\]

The function f(z)=z log(eM/z) is increasing for 0<z<=M. The same elementary entropy bound, followed by the preceding estimate, gives

\[
\begin{aligned}
R(1\cup2)
&\le f(z_{12})\le f(Z\sqrt u)\\
&=Z\sqrt u\left[1+\log(M/Z)+\tfrac12\log(1/u)\right]\\
&\le\sqrt{HR}
\left[1+\frac{1+\tfrac12\log(1/u)}S\right].
\end{aligned} \tag{5}
\]

Here log(M/Z)<=R/Z=S, because the other term in binary entropy is nonnegative. Since uS>=c,

\[
\frac{1+\tfrac12\log(1/u)}S
\le\frac{u[1+\tfrac12\log(1/u)]}{c}
\le\frac1c. \tag{6}
\]

The final scalar inequality holds for 0<u<=1: its numerator is increasing in u, with derivative (1+log(1/u))/2>0, and equals one at u=1. Equations (5)–(6) prove the same bound as (4). Reflection preserves all entropy quantities. □

The argument also supplies a constructive pair choice: compare log(1/x2) with sqrt(HR)/Z, then merge the lower or upper adjacent pair. Thus the theorem is compatible with interval cells.

## 4. A proposed guard mechanism that this tradeoff rules out

An unconstructed candidate mechanism placed six ordered states A,C,D,B,E,F, with a cheap central pair CD at scale w and a high-end three-cell guard B,E,F. The intended guard requirements were

\[
H_{BEF}=O(w),\qquad R(BEF)=O(rw),\qquad
R(BE),R(BF),R(EF)=\Omega(rw),\qquad r\to\infty.
\tag{7}
\]

The hope was to use one hierarchy for each adjacent problem while forcing every complete chain either to retain CD too far upward or to pay a large finest-level price. No legal parameter family satisfying these requirements was established.

For B,E,F in the same posterior half, requirements (7) are impossible. Theorem (3) gives

\[
\min\{R(BE),R(BF),R(EF)\}
=O(\sqrt r\,w)=o(rw). \tag{8}
\]

The same contradiction applies if the claimed lower bounds in (7) concern merge excesses, because a merge excess is at most its merged total risk. A global baseline H0=O(w) also implies H_BEF=O(w), so global bookkeeping does not evade the argument.

This rules out the stated low-baseline, equal-high-pair-scale guard construction. It does not rule out every possible counterexample with other scales or a different mechanism, and (3) alone does not prove a uniform tau2345/T bound. The unconstructed guard is retained here as a failed candidate, not as a legal six-state source or a lower bound.

## 5. Exact remaining gap

The adjacent interval reduction, the containment exchange, and the residual analysis give concrete sufficient conditions and leave only (1)–(2) once a shared coarse parent has been achieved. A general composition proof must still align the top and bottom interval witnesses at capacity two, or bypass that alignment, and use the independent low-price 3/4 witness to settle any surviving crossing pattern.

The three-cell entropy tradeoff is a new quantitative obstruction to one candidate counterexample, rather than a solution of those remaining steps. No numerical search, parameter sweep, training run, installation, upload, or old-certificate rerun was performed. Only this new-directory note was written in this subtask. External originality and neural-network implications are not asserted.
