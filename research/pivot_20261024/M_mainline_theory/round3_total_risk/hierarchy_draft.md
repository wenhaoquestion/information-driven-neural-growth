# Complete total-risk hierarchy analysis for the fixed M3 family

Independent analytical derivation by `m3_hierarchy_math`. No numerical computation, parameter variation, or modification outside this file was used. This analyzes exactly the candidate in protocol.md.

## 1. Statement and notation

Put x=L^(1/4), S=sqrt(L)=x², w=e^(−L), epsilon=w², eta=e^(−S), v=w/(S eta), m=v/2, and a=(1−v−2w)/2. The ordered states A,E,F,C,D,B have masses

\[
(a,m,m,w,w,a)
\]

and posteriors

\[
(\epsilon,\eta,\eta+\epsilon,u,1-d,1-\epsilon),
\qquad u=x^{-1},\quad d=x^{-3}.
\]

For every sufficiently large L these posteriors are strictly ordered in (0,1). The masses sum to one; a tends to 1/2, m/w=e^S/(2S) tends to infinity, and the minimum mass is exactly w. Thus this is a genuine full-support binary joint law with gamma=w.

Let H0=H(Y|X), F3 and F4 denote the unrestricted flat **excess** optima at capacities at most three and four, respectively, and let tau_L be the unrestricted deterministic nested **total-risk** price. Then

\[
H_0\sim w,\qquad F_3\sim2wx,\qquad F_4\sim2w\log2,
\]

and

\[
\boxed{\displaystyle
\tau_L\sim\frac{x}{1+2\log2}
=\frac{L^{1/4}}{1+2\log2}.}
\tag{1}
\]

In particular, this family proves divergence of the six-state total-risk envelope. It gives only an Omega(log^(1/4)(1/gamma)) envelope lower bound; no sharp general envelope order follows.

## 2. Uniform simplification and entropy expansion

Write h(t)=−t log t−(1−t)log(1−t) and

\[
\Phi(M,z)=M h(z/M).
\]

For z/M tending to zero,

\[
\Phi(M,z)=z\log(M/z)+z+O(z^2/M).
\tag{2}
\]

The same formula applies to the negative-label mass when the cell mean tends to one. The remainder constant is absolute once the relevant ratio is at most 1/2.

For the following asymptotics only, one may replace A's posterior by 0, B's by 1, and F's by eta, with a uniform o(w) error in H0 and in the cost of **every** partition. This is an analysis device, not a change to the actual family. Indeed, the binary entropy modulus satisfies |h(s)−h(t)|≤h(|s−t|). For a change of one state's posterior by at most epsilon, the change of a cell's total entropy is at most M h(p_i epsilon/M)≤h(p_i epsilon)≤h(epsilon); the last two inequalities follow by concavity and monotonicity on [0,1/2]. Its contribution to the baseline changes by at most p_i h(epsilon). Three such changes therefore perturb every total or excess partition cost by O(h(epsilon))=O(w²L)=o(w). In particular, all leading terms below apply to the strictly interior, distinct original posteriors.

In the simplified cost calculation, A and B are pure, E and F coincide at eta, and their masses are unchanged. The true EF pair cost is consequently o(w). No Taylor approximation around eta after adding a rare state is used.

## 3. Bayes baseline and all fifteen pair costs

The E,F baseline contribution is

\[
v h(\eta)=v\eta\{S+1+O(\eta)\}
=w\{1+S^{-1}+O(\eta/S)\}\sim w.
\]

The C,D baseline contributions are w h(u)+w h(d)=o(w), and the endpoint corrections are o(w). Thus H0~w.

Let D(U) be the Jensen excess cost of a cell U. The complete pair table is

\[
\begin{array}{c|c}
\text{pair(s)}&\text{cost}\\\hline
EF&o(w)\\
CD&\sim 2w\log2\\
CE,CF,DB&\sim wx\\
AE,AF&\sim \tfrac12 wS\\
DE,DF&\sim wS\\
AC&\sim wx^3\\
AD,CB&\sim wL\\
EB,FB&\sim mL\\
AB&\longrightarrow\log2.
\end{array}
\tag{3}
\]

Here mL is much larger than wL and wS because m/w=e^S/(2S) tends to infinity. All entries outside the three pairs CE,CF,DB and the two cheap pairs EF,CD are therefore at least (1/2−o(1))wS.

The table follows directly from (2), as detailed next. CD has total mass 2w and mean (1+u−d)/2 tending to 1/2, while h(u),h(d) tend to zero, giving its displayed cost. AC and AD have label mass wq against constant mass a, q=u or 1−d; subtracting w h(q) gives leading term wqL. DB and CB follow from their negative-label masses wd and w(1−u).

For AE, the positive-label mass is m eta=w/(2S), its total mass tends to a, and (2) gives

\[
D(AE)=\frac{w}{2S}\{L+O(\log L)\}-m h(\eta)+O(w/S)
\sim\tfrac12 wS.
\]

For EB, the negative-label mass is m(1−eta)~m, its total mass tends to a, and log(1/m)=L−S+log(2S)~L. Thus D(EB)~mL. AF and FB have the same leading terms by the uniform simplification.

For one or two medium states, write their total mass as jm, where j=1 or 2. Add a rare state of mass w and posterior q=u or 1−d. The exact cell mass and positive-label mass are

\[
M=jm+w,\qquad z=w\left(q+\frac{j}{2S}\right),
\]

and

\[
\log(M/z)=S-\log S+\log(j/2)
-\log\left(q+\frac{j}{2S}\right)+o(1).
\tag{4}
\]

The term j w/2 in zS cancels the leading medium-state baseline jm h(eta)~j w/2. When q=u=1/x, the resulting cost is wx+O(w log(x)/x)+o(w), hence ~wx. When q=1−d, it is wS+O(w log(x))+o(wS), hence ~wS. The remainder z²/M is o(w) in both cases. Equation (4) explicitly handles the centroid shift: for q=u, the new mean is of order x eta; for q=1−d it is of order S eta. Neither is an o(eta) displacement.

## 4. Further cells required by the hierarchy comparison

The same calculation, for j=2, yields

\[
D(EFC)\sim wx,\qquad D(EFD)\sim wS.
\tag{5}
\]

When both rare states are added to one or two medium states, the positive-label mass is

\[
z=w\left(1+u-d+\frac{j}{2S}\right)\sim w,
\]

while the cell mass is jm+2w. Equation (2), after subtracting the medium and rare baseline terms, therefore gives

\[
D(ECD)\sim D(FCD)\sim D(EFCD)\sim wS.
\tag{6}
\]

For AEF, the positive-label mass is v eta=w/S, the total mass tends to a, and the medium baseline is asymptotic to w. Hence

\[
D(AEF)\sim wL/S=wS.
\tag{7}
\]

For EFB, the negative-label mass is asymptotic to v, giving D(EFB)~vL. Finally, the positive-label mass of ACD is w(1+u−d)~w, and the negative-label mass of BCD is w(1−u+d)~w. Thus

\[
D(ACD)\sim D(BCD)\sim wL.
\tag{8}
\]

All costs are evaluated on original cells. The useful subset monotonicity is exact: if U contains V, Jensen aggregation gives D(U)=D(V)+D(U\V)+a nonnegative merge gap, so D(U)≥D(V).

## 5. Flat optima over all partitions

An exact four-cell partition of six states has either two pairs or one triple. Define

\[
Q_0=A\mid EF\mid CD\mid B.
\]

Its cost is D(EF)+D(CD)~2w log2. Any different two-pair partition contains a pair other than EF and CD; any triple also contains such a pair. By (3), the minimum cost of these other pairs is asymptotic to wx, much larger than w. Thus Q0 is the unique flat four-cell optimum for every sufficiently large L, and F4~2w log2.

An exact three-cell partition has one four-point cell, a triple and a pair, or three pairs. Define

\[
P_0=A\mid EFC\mid DB,
\]

whose cost is asymptotic to 2wx by (3) and (5). We now exclude every competing type, without imposing contiguity.

**Four-point cell.** In the graph whose edges are the pairs EF,CD,CE,CF,DB, the only triangle is EFC and there is no four-vertex clique. Thus every four-point cell contains a pair outside those five edges, of cost at least (1/2−o(1))wS. This is much larger than wx.

**Triple and pair.** The same graph argument shows that the only triple avoiding an expensive pair is EFC. Its complementary states are A,D,B. Among their three pairs, only DB has cost of order wx; AD has order wL and AB has a positive limit. Thus P0 is the sole partition of this type with cost O(wx).

**Three pairs.** State A must be paired with another state. Every pair involving A costs at least (1/2−o(1))wS by (3). Hence all partitions of this type cost much more than wx.

Consequently P0 is the unique eventual three-cell flat optimum, and

\[
F_3=D(EFC)+D(DB)\sim2wx.
\tag{9}
\]

The at-most convention does not alter either flat optimum: distinct positive-weight posteriors allow a strict improvement by isolating an extremal point of a nonsingleton cell until capacity is filled.

## 6. All compatible two-level hierarchies

At-most-capacity hierarchies may be reduced to exact capacities without increasing either cost: refine the fine partition within its coarse cells to four cells, then split coarse cells along unions of those fine cells until three cells are reached. Nesting and the original states are preserved. Thus it suffices to control all exact hierarchies.

If H4 is not Q0, Section 5 gives

\[
\frac{H_0+D(H_4)}{H_0+F_4}
\ge (1-o(1))\frac{x}{1+2\log2}.
\tag{10}
\]

If H4=Q0, an exact three-cell coarse partition merges two of its four cells. All six choices are:

\[
\begin{array}{c|c}
\text{merged fine cells}&D(H_3)\\\hline
A,EF&D(AEF)+D(CD)\sim wS\\
A,CD&D(ACD)+D(EF)\sim wL\\
A,B&D(AB)+D(EF)+D(CD)\to\log2\\
EF,CD&D(EFCD)\sim wS\\
EF,B&D(EFB)+D(CD)\sim vL\\
CD,B&D(BCD)+D(EF)\sim wL.
\end{array}
\]

Its minimum is asymptotic to wS. Since H0~w and F3~2wx, every such hierarchy satisfies

\[
\frac{H_0+D(H_3)}{H_0+F_3}\ge(1-o(1))\frac{x}{2}.
\tag{11}
\]

Combining the two exhaustive alternatives gives

\[
\tau_L\ge(1-o(1))x
\min\left\{\frac1{1+2\log2},\frac12\right\}
=(1-o(1))\frac{x}{1+2\log2},
\]

because log2>1/2. To attain the reverse asymptotic, retain the coarse optimum P0 and use its fine refinement

\[
H_3=A\mid EFC\mid DB,\qquad
H_4=A\mid EF\mid C\mid DB.
\]

The coarse ratio is one; the fine excess cost D(EF)+D(DB) is asymptotic to wx. Its total-risk ratio is therefore asymptotic to x/(1+2log2), proving (1).

## 7. Interpretation and precise scope

This single candidate succeeds. The Bayes baseline is comparable to the optimal fine excess cost, rather than overwhelming it. It changes the leading ratio and the asymptotically preferred branch: the lower bound from keeping the fine optimum has coefficient 1/2, whereas preserving the coarse optimum has the smaller coefficient 1/(1+2log2).

For every sufficiently small gamma choose L=log(1/gamma); the family's minimum mass is exactly gamma. Hence

\[
\liminf_{\gamma\downarrow0}
\frac{T_6(\gamma)}{\log^{1/4}(1/\gamma)}
\ge\frac1{1+2\log2}.
\]

Together with the inherited M2 excess upper bound this leaves the general envelope between an Omega(log^(1/4)) lower bound and an O(sqrt(log)) upper bound. It proves that no mass-independent uniform constant can bound T6, but does not establish the sharp worst-case order, optimal leading constant, stochastic extension, or neural training guarantee. No alternative parameter family has been tried here.
