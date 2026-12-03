# Independent check of the full M8 square-root upper bound

P09-M8-ALL-LEVELS, 2026-10-25. Independent analytic check by the coarse-refinement subtask of the root agent's new same-half merge construction. No numerical/training run, no old-certificate rerun, and no change to M1–M7. The conclusion is a full four-level upper bound, not merely a bound for a restricted optimal-partition class.

## 1. Statement and finite-parameter constants

Fix six distinct interior binary posteriors, positive masses \(p_i\geq\gamma\), \(\sum_i p_i=1\), and natural-log binary Shannon risk. Let \(U_2,U_3,U_4,U_5\) be the separate flat TOTAL-risk minima, including the original conditional-entropy baseline. Hierarchies may have arbitrary noncontiguous cells but must be one deterministic chain. Then

\[
\boxed{\tau_{2345}\leq
B_L:=\frac{1+\sqrt{L+1}}{\log2},
\qquad L=\log(1/\gamma).}
\tag{1}
\]

In particular this is \(O(\sqrt L)\), uniformly over the stated six-state source class. Since feasibility requires \(\gamma\leq1/6\), the proof covers every feasible finite parameter \(L\geq\log6\); it is not an asymptotic-only argument.

Set

\[
s=\sqrt{L+1},\quad \alpha=e^{-s},\quad
D_L=1+\frac{L+1}{\log2},\quad A_L=\sqrt{D_L}.
\]

Here \(0<\alpha<1/2\). Also \(B_L>A_L\), since with \(\ell=\log2\in(0,1)\),

\[
\ell^2(B_L^2-D_L)
=(1-\ell)s^2+2s+1-\ell^2>0.
\tag{2}
\]

## 2. Three aggregates on one half admit a controlled within-half merge

**Lemma.** Suppose three aggregates have masses at least \(\gamma\), combined mass at most one, and means all in \((0,1/2]\). There are two of these aggregates whose merged TOTAL entropy is at most \(B_L\) times their two original aggregate entropies. Their merged mean remains in the same half. The reflected statement holds for three means in \((1/2,1)\).

Aggregate means may coincide; no distinctness assumption is needed in this auxiliary lemma. Order the three as \(x_1\leq x_2\leq x_3\). Write \(H_{ij}=m_i h(x_i)+m_j h(x_j)\), and let \(R_{ij}\) denote their merged entropy.

If \(x_2\leq\alpha\), choose aggregates 1 and 2. Let \(M=m_1+m_2\leq1\), \(z=m_1x_1+m_2x_2\), and \(t=\log(1/x_2)\geq s\). The raw mass floor gives \(z\geq\gamma x_2\), while

\[
H_{12}\geq zt.
\]

Using \(h(q)\leq q\{\log(1/q)+1\}\),

\[
\begin{aligned}
R_{12}=Mh(z/M)
&\leq z\{\log(M/z)+1\}\\
&\leq z(L+t+1)\\
&\leq\left(1+\frac{L+1}{s}\right)H_{12}
=(1+s)H_{12}\leq B_LH_{12}.
\end{aligned}
\tag{3}
\]

There is no renormalization of the pair masses; \(M\leq1\) and the original-scale floor \(m_2\geq\gamma\) are exactly the hypotheses used.

If \(x_2\geq\alpha\), choose aggregates 2 and 3. Their mean \(q\) lies in \([\alpha,1/2]\). With their combined success mass \(z\),

\[
R_{23}=Mh(q)
\leq z\{\log(1/q)+1\}
\leq z(s+1).
\]

Meanwhile, each selected \(x_i\leq1/2\) gives \(h(x_i)\geq x_i\log2\), so

\[
H_{23}\geq z\log2,
\qquad R_{23}\leq\frac{s+1}{\log2}H_{23}=B_LH_{23}.
\tag{4}
\]

The equality case \(x_2=\alpha\) can use either branch. Both selected means lie in the original half, so the merged mean does also. Reflection \(x\mapsto1-x\) proves the right-half assertion without changing masses or entropy. This proves the lemma.

## 3. A cheap four-cell merge compatible with the original half grouping

Choose a flat-five optimum \(S\). It has exactly five nonempty cells: the original posteriors are distinct, and splitting an extreme-posterior atom from any nonsingleton cell strictly decreases entropy. Each aggregate cell of \(S\) has mass at least \(\gamma\), total mass remains one, every aggregate mean is interior, and its total aggregate entropy is exactly \(U_5\).

Assign means at \(1/2\) to the left half. Among five aggregates, at least three belong to the same one of the two halves. Apply Section 2 to any such triple, and merge its selected pair. This produces an exact-four partition \(Q\) with

\[
R(Q)\leq B_L U_5.
\tag{5}
\]

Indeed, the unaffected aggregate entropy is nonnegative and \(B_L\geq1\), so it can be added to the pair bound. The selected pair is not required to be a globally cheapest pair. Its crucial property is that both members are in the same half.

Let \(T\) initially be the half-threshold grouping of the **original five aggregates of \(S\)**. The half-threshold entropy bound gives

\[
R(T)\leq D_LU_5.
\tag{6}
\]

The selected merge stays inside a threshold half, so \(Q\) refines \(T\). This is the key compatibility point: (6) is charged to \(U_5\), not to \(R(Q)\). No extra factor of \(B_L\) occurs.

For clarity, the threshold bound in (6) uses the same calculation as (3). In an occupied left half let \(x_*\leq1/2\) be the largest mean, \(t=\log(1/x_*)\geq\log2\), and \(z\) its total success mass. Then \(z\geq\gamma x_*\), input entropy is at least \(zt\), and the merged entropy is at most \(z(L+t+1)\). Thus the factor is at most \(1+(L+1)/\log2=D_L\). Reflect for the right half and add.

If both halves are occupied, \(T\) already has exactly two cells. If only one is occupied, its one-cell grouping can be split along whole cells of \(Q\) into exactly two cells; \(Q\) has four cells, so such a split exists. The split only reduces entropy and retains \(Q\) as a refinement. Denote this exact-two partition by \(T_2\).

Insert an exact-three partition \(T_3\) between \(T_2\) and \(Q\). At least one cell of \(T_2\) contains two or more of the four \(Q\)-cells, so merging appropriate \(Q\)-cells supplies such an intermediate partition. Then

\[
S\text{ refines }Q\text{ refines }T_3\text{ refines }T_2,
\]

and

\[
R(T_2),R(T_3)\leq D_LU_5,
\quad R(Q)\leq B_LU_5,
\quad R(S)=U_5.
\tag{7}
\]

All four levels are one deterministic chain. Original atoms, original masses, and all four global denominators are unchanged. The construction allows noncontiguous unions of original atoms, as the model permits.

Put

\[
p=U_3/U_5\geq1,\qquad c=U_4/U_5\geq1.
\]

Since \(U_2\geq U_3\), the price of this complete chain is at most

\[
\boxed{\max\{D_L/p,B_L/c,1\}.}
\tag{8}
\]

## 4. The complementary complete-chain bound

The new M8 common-refinement bridge gives

\[
\tau_{2345}\leq\max\{A_L,p\}.
\tag{9}
\]

Its short construction is included here to check the use of a common three-cell layer. Choose contiguous flat optima \(P_2,P_3\). Their common refinement \(W\) has three or four cells and risk at most \(U_3\). Insert level three between \(P_2,W\), and refine \(W\) as necessary to exact four and five. This complete chain has risks bounded by \(U_2,U_2,U_3,U_3\), so, writing \(r=U_2/U_3\), its price is at most \(\max\{r,p\}\).

A second complete chain retains a flat-three optimum, half-threshold coarsens its three aggregates to exactly two, and refines it to four and five. Its price is at most \(\max\{D_L/r,p\}\). Select the first chain if \(r\leq A_L\), otherwise the second. This proves (9). It selects one whole chain; it does not splice a level-three partition from one chain into the other.

The only accepted scalar quantization interface used here is the availability of contiguous flat optima. The original source has six atoms, so all requested refinements to exact four/five exist. The threshold coarsening has the same raw aggregate mass floor as before.

## 5. Closure and audit outcome

If \(p\geq A_L\), use the same-half flat-five chain (8). Then

\[
D_L/p\leq A_L,\qquad B_L/c\leq B_L,
\]

so its price is at most \(\max\{A_L,B_L\}=B_L\), by (2). If \(p<A_L\), use the complete common-refinement chain (9), whose price is at most \(A_L<B_L\). This proves (1) for every feasible finite \(\gamma\).

No issue was found in the finite-parameter inequalities, aggregate mass floor, possible equality of aggregate means, threshold boundary \(1/2\), one occupied half, exact-capacity insertion, arbitrary original cell membership, or the common three-cell layer. All calculations use total risks; no excess-risk denominator is substituted.

The proof establishes the upper side \(O(\sqrt L)\) independently of the older M7 greedy continuation or its fixed-first-merge restriction. Together with a separately verified lawful six-distinct-state lower bound \(\Omega(\sqrt L)\), it closes the full four-level order at \(\Theta(\sqrt L)\). The lower construction is not re-audited in this check.
