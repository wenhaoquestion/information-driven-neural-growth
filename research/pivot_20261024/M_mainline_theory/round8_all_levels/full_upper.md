# M8: a complete four-level upper bound from a common three-cell bridge

Analytical proof, 2026-10-25. The root agent identified the global construction using this subtask's same-half triple lemma; this file independently checks the construction, exact capacities, total-risk bounds, and common hierarchy. No numerical evidence or old-certificate rerun is used.

## 1. Model and finite-parameter theorem

There are exactly six original atoms with distinct binary posterior means in (0,1), positive masses at least gamma summing to one, and arbitrary deterministic partition cells. All four flat denominators are total Shannon risks, including the original Bayes entropy. Write

\[
h(x)=-x\log x-(1-x)\log(1-x),\qquad
R(S)=m_S h(x_S),\qquad R(\Pi)=\sum_{S\in\Pi}R(S),
\]
\[
U_k=\min_{|\Pi|\le k}R(\Pi),\qquad k=2,3,4,5,
\]

and let tau2345 be the minimum over a single nested hierarchy of the maximum of its four ratios R(Pi_k)/U_k. Finer partitions are denoted by \(\preceq\). Set

\[
L=\log(1/\gamma),\qquad
s=\sqrt{L+1},\qquad
D=1+\frac{L+1}{\log2},\qquad
B=\frac{1+\sqrt{L+1}}{\log2}.
\]

**Theorem.** For every admissible 0<gamma<=1/6,

\[
\boxed{\tau_{2345}\le B
=\frac{1+\sqrt{L+1}}{\log2}=O(\sqrt L).} \tag{1}
\]

All four levels in each candidate are one common deterministic chain. No source masses are changed, no state is padded, and no flat denominator is replaced by excess risk. This theorem proves the upper side only; the separate lawful six-state lower interface supplies the matching lower order. The constants obey B>sqrt D because, writing ell=log2 in (0,1),

\[
B^2-D=\frac{(1-\ell)s^2+2s+1-\ell^2}{\ell^2}>0.
\]

Flat optima at capacities below six can be chosen with exact capacity: splitting a nonsingleton cell along an extreme original posterior strictly lowers its risk. The accepted one-dimensional Bernoulli-report argument also permits contiguous flat optima. We use contiguity only in a constructive upper bound, without restricting the admissible comparison class.

## 2. A tail bound and a universal two-group coarsening

Consider any collection of aggregate cells, each mass at least gamma and with total mass at most one. Suppose all its means are at most alpha<1. Let x* be their largest mean, sigma=log(1/x*), M their total mass, z their total label-one mass, and H their original aggregate total entropy. Then

\[
z\ge\gamma x_*,\qquad
H\ge z\sigma,\qquad
\log(M/z)\le L+\sigma.
\]

Using h(u)<=u[log(1/u)+1] gives

\[
R(\text{merged collection})
\le z(L+\sigma+1)
\le\left(1+\frac{L+1}{\log(1/\alpha)}\right)H. \tag{2}
\]

Reflection proves the analogous right-tail statement. In particular, dividing any aggregate partition into means <=1/2 and >1/2 and merging each nonempty group gives at most two cells, with total risk at most D times the input risk. All aggregate masses retain their original scale and are at least gamma.

If all means lie in one half, (2) bounds their completely merged risk by D times the input risk. Any partition into two collections of whole input cells has no larger total risk, by entropy concavity. Thus the same bound is available with exactly two cells whenever at least two input cells exist.

## 3. Three cells in one half have a cheap internal merge

**Lemma.** Among any three aggregate cells whose means are all in the same half of (0,1), there is a pair whose merged total risk is at most B times that pair's original total entropy.

It suffices by reflection to consider ordered means

\[
0<x_1\le x_2\le x_3\le1/2.
\]

Let alpha=exp(−s), where s=sqrt(L+1). Since L>=log6, alpha<1/2. If x2<=alpha, apply (2) to cells 1 and 2 to obtain

\[
R(12)\le(1+s)[R(1)+R(2)]\le B[R(1)+R(2)]. \tag{3}
\]

If x2>alpha, use cells 2 and 3. Let their combined mass be M and combined label-one mass z, so their mean mu=z/M lies in [alpha,1/2]. Then

\[
R(23)=M h(\mu)\le z(s+1),
\]
\[
R(2)+R(3)\ge
m_2x_2\log(1/x_2)+m_3x_3\log(1/x_3)
\ge z\log2.
\]

Consequently

\[
R(23)\le\frac{s+1}{\log2}[R(2)+R(3)]
=B[R(2)+R(3)]. \tag{4}
\]

Equations (3) and (4) prove the lemma. Tied aggregate means are allowed. The selected pair remains in its original half after merging.

For a larger input partition of total risk H, merging this selected pair produces a partition with total risk at most BH: if Hpair is the pair's original entropy, the new risk is at most H−Hpair+B Hpair<=BH. This is a bound on total risk, including the input baseline.

## 4. A fine-optimum chain whose four-cell layer respects the two-group coarsening

Choose a flat-five optimum S5 and write H=R(S5)=U5. Among its five aggregate means, at least three lie in one of the two halves. Apply Section 3 to three such cells and merge the resulting same-half pair. The exact-four result Q4 satisfies

\[
R(Q_4)\le B U_5. \tag{5}
\]

Half-group the original five S5-cells. If both halves are nonempty, this gives an exact-two partition P2. Because the selected pair lies in one half, this P2 also coarsens Q4. Its risk is at most D U5 by Section 2.

If all five means lie in one half, split the four Q4-cells into any two nonempty collections to define P2. This still coarsens Q4. Its risk is no larger than completely merging the original five cells, so it is again at most D U5. The selected pair stays indivisible in this step.

In either case Q4 refines an exact-two P2. Some P2-cell contains at least two Q4-cells; merge two of those Q4-cells and leave the other two alone. The resulting exact-three P3 lies between Q4 and P2 and satisfies R(P3)<=R(P2). We have obtained the single chain

\[
S_5\preceq Q_4\preceq P_3\preceq P_2,
\]
\[
R(S_5)=U_5,\qquad R(Q_4)\le B U_5,
\qquad R(P_3),R(P_2)\le D U_5. \tag{6}
\]

Put p=U3/U5 and c=U4/U5. Since U2>=U3 and c>=1, the price of this chain is at most

\[
\boxed{\max\{D/p,B/c,1\}.} \tag{7}
\]

The four-cell partition is selected for its compatibility with the coarse grouping, not required to be a flat-four optimum or a cheapest pair merge. This is the freedom needed to avoid the fixed-first-merge obstruction.

If p>=sqrt D, (7) is at most max(sqrt D,B)=B, proving (1) throughout this regime.

## 5. The complementary regime uses a common refinement of flat two and flat three

For completeness, the common-refinement bridge from three_bridge.md is reproduced here. Set r=U2/U3, retaining p=U3/U5.

Select contiguous flat optima T2 and T3. Their common refinement W uses the union of one cut and two cuts, so it has three or four cells. It refines both optima and satisfies R(W)<=U3. There is an exact-three partition between W and T2: when W has four cells, merge two W-cells within one T2-cell; when W has three cells, retain W itself. Use W as level four when it has four cells, and otherwise split one nonsingleton W-cell to get level four. Refine once more to level five. The six original atoms guarantee all required splits.

This is one complete chain with risks at most U2,U2,U3,U3 at capacities 2,3,4,5. Its price is therefore at most

\[
\max\{r,p\}. \tag{8}
\]

A second complete chain retains the flat-three optimum T3, half-groups its three aggregate cells to obtain exactly two with risk at most D U3, and refines T3 arbitrarily to exact four and five. Its price is at most

\[
\max\{D/r,p\}. \tag{9}
\]

Selecting the better whole chain, without joining levels from different chains, gives

\[
\begin{aligned}
\tau_{2345}
&\le\min\{\max(r,p),\max(D/r,p)\}\\
&=\max\{p,\min(r,D/r)\}\\
&\le\max\{p,\sqrt D\}.
\end{aligned} \tag{10}
\]

If p<=sqrt D, this is at most sqrt D. Together with Section 4, this exhausts all possible positive values of p and proves (1).

## 6. Scope and verification

The new global step is to choose a same-half pair inside the flat-five partition, with pair cost O(sqrt L), so its four-cell result automatically refines a two-group partition of cost O(L). An intermediate three-cell level then exists on that same chain. The two regimes balance at U3/U5=sqrt D.

The proof uses arbitrary noncontiguous deterministic cells where useful, exact capacities feasible within the stated at-most model, the original mass floor, and all four total-risk denominators. The selected pair need not be the cheapest one, and the four-cell level need not be flat optimal. No randomization, source extension, padding, rescaling, or excess-risk substitution is used.

The accepted tail estimate and scalar contiguity interface are sufficient; the M7 branch theorem and greedy continuation need no re-audit and are not required for this shorter upper proof. The matching six-state lower bound is a separate proof obligation, handled in lower_interface.md. No optimal leading constant, other loss, larger state count, or training benefit is claimed here.

Analytical checks completed: both same-half cases, whole-partition risk after the selected merge, both-half and one-half exact-two constructions, existence of a compatible exact-three layer, all four ratios, and both p regimes. Numerical and training runs: zero. Only the currently authorized M8 files were written.
