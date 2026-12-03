# R8 participating author: a full all-target action lower bound

P09-R8-APPROXIMATE-STEP-REPAIR. Pure analysis, 2026-10-28. This is an author contribution, not the one formal independent review.

## Result

For every integer a≥3 there is a normalized, strictly positive, strictly ordered interior binary source on N=2a atoms, with k=a, and an actual exact optimum P_a such that

\[
R(P_a)=U_a\le 2U_a,\qquad
\frac{a-1}{2}<J_{\rm step}(P_a,a)\le a-1.
\tag{A1}
\]

The lower bound covers **every** exact (a+1)-cell interval target with risk at most 2U_(a+1), and every legal physical path to any such target, with arbitrary E/S ordering, finite revisits, and unrestricted moved mass. The original unrestricted deterministic at-most-a and at-most-(a+1) minima are certified directly, without replacing their denominators by interval-restricted minima. Thus there is no universal finite C in the frozen R8 question.

This does not show that P_a is forced along any path initialized at capacity 2, and does not refute a selectable full-path mechanism with linear total action count. It is exactly a counterexample to repairing every allowed actual old state in uniformly bounded E actions; in fact the old state here is exact optimal.

## 1. An actual Shannon source realizing arbitrary adjacent-pair costs

Fix N and positive numbers c_1,…,c_(N−1). Let t>1 be a parameter and set

\[
L_i=t^{N+1-i},\qquad x_i=e^{-L_i},\qquad
z_1=L_1^{-2},\qquad z_i=\frac{c_{i-1}}{L_{i-1}}\quad(2\le i\le N).
\tag{A2}
\]

Define raw positive masses w_i=z_i e^(L_i), total T=Σ_i w_i, and actual masses m_i=w_i/T. Every fixed t gives a finite, genuine normalized source with

\[
m_i>0,\quad\sum_i m_i=1,\quad 0<x_1<\cdots<x_N<1.
\]

For a nonempty set A of atoms, write W_A=Σ_(i∈A)w_i and Z_A=Σ_(i∈A)z_i, and define its raw Shannon cost

\[
F_t(A)=W_Ah(Z_A/W_A).
\tag{A3}
\]

The actual cell cost is exactly F_t(A)/T; multiplying every partition risk by the same T preserves all comparisons and every factor-2 inequality. The raw masses are only an algebraic device for constructing normalized legal masses; no source with nonunit total mass is substituted into the question.

For fixed N and i<j, as t→∞,

\[
F_t(\{i\})\longrightarrow0,
\qquad F_t(\{i,j\})\sim c_{j-1}\,t^{j-i-1}.
\tag{A4}
\]

In particular, F_t({i,i+1})→c_i, whereas every nonadjacent pair has cost diverging to infinity.

Proof: for i≥2, z_i L_i=c_(i−1)/t→0, and z_1L_1=1/L_1→0. Since h(u)=u log(1/u)+u+O(u²) as u↓0,

\[
F_t(\{i\})=z_iL_i+z_i+O(z_i e^{-L_i})\to0.
\]

For i<j, z_i/z_j→0, while w_j/w_i→0: the z ratios are polynomial in t and e^(L_j−L_i) tends to zero faster than any such polynomial. Therefore Z=z_i+z_j~z_j and W=w_i+w_j~w_i. With N fixed, log z_i and log z_j are O(log t), hence

\[
\log(W/Z)=L_i+O(\log t),\qquad
F_t(\{i,j\})
=Z\log(W/Z)+Z+O(Z^2/W)
\sim z_jL_i
=c_{j-1}t^{j-i-1}.
\]

All parameter limits here keep N fixed; after a finite valid t is chosen the next family member may use a larger N. No uniform asymptotic error in N is presumed.

We also use the exact homogeneous concavity inequality

\[
F_t(A\cup B)\ge F_t(A)+F_t(B)
\tag{A5}
\]

for disjoint nonempty A,B. It follows immediately by applying concavity of h to the two reports, weighted by W_A and W_B. Consequently any cell containing a specified pair has cost at least that pair's cost. This applies to noncontiguous cells as well as intervals.

## 2. Fix a real growing family with explicit finite tolerances

For a≥3, take N=2a and

\[
c_i=\begin{cases}4,&i\text{ odd},\\1,&i\text{ even},\end{cases}
\qquad \epsilon_a=\frac1{100a}.
\tag{A6}
\]

Choose t_a to be the least integer t≥2 for which all of the following finite inequalities hold:

\[
\begin{aligned}
&0<F_t(\{i\})\le\epsilon_a &&(1\le i\le 2a),\\
&|F_t(\{i,i+1\})-c_i|\le\epsilon_a &&(1\le i<2a),\\
&F_t(\{i,j\})>8a &&(1\le i<j\le2a,\ j-i\ge2).
\end{aligned}
\tag{A7}
\]

Equation (A4), and the fact that these are finitely many inequalities for each fixed a, show that every sufficiently large t satisfies them. Thus the least integer exists. This is an analytic specification of a finite actual source for every a, not an executed search or numerical algorithm. All later costs use t=t_a and the corresponding T=T_a.

Call a cell bad if it contains a nonadjacent pair of original atoms. By (A5) and (A7), every bad cell costs more than 8a in raw units. A cell that is not bad is necessarily either a singleton or a pair of consecutive atoms. In particular, every cell of size at least three is bad. Every partition of total raw risk at most 8a therefore consists entirely of singletons and adjacent pairs, even if arbitrary noncontiguous deterministic cells were initially allowed.

## 3. Certify the original unrestricted denominators

Let

\[
P_a=12\mid34\mid\cdots\mid(2a-1,2a),
\qquad
Q_a^*=1\mid23\mid45\mid\cdots\mid(2a-2,2a-1)\mid2a.
\tag{A8}
\]

Write \(\mathcal F(P)=\sum_{A\in P}F_t(A)=TR(P)\). Then

\[
4a-a\epsilon_a\le\mathcal F(P_a)\le4a+a\epsilon_a<8a,
\tag{A9}
\]

and

\[
\mathcal F(Q_a^*)\le(a-1)+(a+1)\epsilon_a<a.
\tag{A10}
\]

Every unrestricted partition into at most a cells that contains a bad cell has cost more than 8a and loses to P_a. If it has no bad cell, every cell has size at most two, so covering 2a atoms with at most a cells requires exactly a pairs. The only disjoint adjacent-pair cover of the ordered atoms is P_a (atom 1 must pair with 2, then atom 3 with 4, and so on). Therefore

\[
TU_a=\mathcal F(P_a),
\tag{A11}
\]

and P_a is the unique optimal partition up to display labels. This directly covers all original noncontinuous deterministic at-most-a candidates.

At capacity a+1, every optimizer again has no bad cell because Q_a^* costs less than a. Such a partition has either a cells, in which case it is P_a and loses to Q_a^*, or exactly a+1 cells. In the latter case counting atoms gives precisely two singleton cells and a−1 adjacent pairs. Let p be the number of its pairs that start at an odd index, and s the number starting at an even index; p+s=a−1. Its raw risk obeys

\[
\mathcal F(Q)\ge4p+s-(a-1)\epsilon_a
=(a-1)+3p-(a-1)\epsilon_a.
\tag{A12}
\]

For p≥1, subtracting (A10) gives

\[
\mathcal F(Q)-\mathcal F(Q_a^*)
\ge3-2a\epsilon_a=3-\frac1{50}>0.
\tag{A13}
\]

If p=0, all a−1 possible even-start pairs must occur, leaving exactly the endpoint singletons; this is Q_a^*. Thus

\[
TU_{a+1}=\mathcal F(Q_a^*),
\tag{A14}
\]

with uniqueness again certified against the original unrestricted deterministic at-most-(a+1) candidates. In particular all denominators are positive, since all actual posteriors lie strictly inside (0,1). The intrinsic entropy H0=Σm_i h(x_i) is strictly positive as required.

Only the two original denominator values used in this local interface are required or claimed here. No modified denominator, constrained comparator, or irreducible-entropy subtraction is used.

## 4. A barrier covering every factor-2 target

Consider an arbitrary exact (a+1)-cell interval output Q satisfying R(Q)≤2U_(a+1). Its raw risk satisfies

\[
\mathcal F(Q)\le2\mathcal F(Q_a^*)<2a<8a.
\tag{A15}
\]

Therefore Q has no bad cell. It has exactly two singleton cells and a−1 adjacent pairs, and its p,s counts satisfy (A12). Combining (A10), (A12), and (A15),

\[
3p\le(a-1)+(3a+1)\epsilon_a,
\qquad
s\ge\frac{2(a-1)-(3a+1)\epsilon_a}{3}.
\tag{A16}
\]

For a≥3 and ε_a=1/(100a),

\[
(3a+1)\epsilon_a\le\frac1{30}<\frac{a-1}{2},
\]

so

\[
p<\frac{a-1}{2},\qquad s>\frac{a-1}{2}.
\tag{A17}
\]

This conclusion was proved for an arbitrary qualified target. Exact optimality of the final target is not assumed. In fact the quantitative bound in (A16) is asymptotically (2/3)(a−1), but the weaker half bound is sufficient for divergence.

## 5. Convert the target barrier to an all-schedule physical lower bound

The actual old state P_a has one permanent boundary token at each even site 2,4,…,2a−2. Every even-start pair {2i,2i+1} in Q contains the old cut site 2i in its interior, so Q has no boundary there. The s such pairs identify s distinct old token sites absent from the final geometric state.

For each such original token, its location must have changed at least once. The protocol does not allow deletion, renaming, replacement, or a free global reset. S adds a new token and does not change the location of any old token. Each E moves exactly its selected existing token, and each nontrivial repeated move is separately counted. Thus every finite legal σ ending at Q satisfies

\[
J(\sigma)\ge s>\frac{a-1}{2}.
\tag{A18}
\]

This argument is independent of whether E occurs before or after S; it allows any finite revisits, rollback, old/new token routing, and all moved masses. It does not select or restrict an injection, impose minimal transport, or assume M≤β/2. It is a conservation-of-existing-token-sites argument valid for every legal path. Minimizing over the frozen T(P_a,a) yields the lower inequality in (A1).

## 6. Explicit legal reachability, actual fees and risk reporting

For completeness, a specific path to Q_a^* uses exactly a−1 E actions and one S. Move the old tokens in increasing index order:

\[
2\mapsto1,\quad4\mapsto3,\quad\ldots,\quad2a-2\mapsto2a-3.
\tag{A19}
\]

The first E merges [1,2] and [3,4], then splits at 1, leaving singleton 1 and triple [2,4]. For j=2,…,a−1 the j-th E merges the current triple [2j−2,2j] with its adjacent old pair [2j+1,2j+2], then splits at 2j−1. It leaves the desired pair [2j−2,2j−1] and moves the triple to [2j,2j+2]. Every move uses the same old token, lies strictly between its current neighbors, and is a genuine adjacent merge-resplit. The final triple is [2a−2,2a]; one S at 2a−1 gives Q_a^*.

The path has

\[
J=a-1,\qquad S=1,\qquad M=\sum_{j=1}^{a-1}m_{2j}.
\tag{A20}
\]

The mass formula charges the atom crossed in each unit-left move. This finite upper bound establishes that T(P_a,a) is nonempty without introducing a free initialization or replacement. Nothing in the lower bound relies on this particular execution.

For each j let P^(j−1) be the actual pre-E state, let A_j,B_j be the adjacent cells just specified, and let A'_j,B'_j be its two post-E children. Its exact risk report is

\[
\begin{aligned}
R(P^{(j-1)})&=T^{-1}\mathcal F(P^{(j-1)}),\\
R(P_j^-)&=R(P^{(j-1)})+T^{-1}\{F_t(A_j\cup B_j)-F_t(A_j)-F_t(B_j)\},\\
R(P^{(j)})&=R(P^{(j-1)})+T^{-1}\{F_t(A'_j)+F_t(B'_j)-F_t(A_j)-F_t(B_j)\}.
\end{aligned}
\tag{A21}
\]

Every F_t is given explicitly by (A3), so these are exact actual-state reports, including the real four-atom first merge and subsequent five-atom merges. No transient risk ceiling is imposed; such merge risks can be very large relative to U_(a+1). Stage entry and every report in (A21), buffer state, and S state are normalized by the unchanged original U_(a+1)=F(Q_a^*)/T. No temporary cell-count denominator is substituted.

During each E there are q=a complete cells and at most one merge buffer. The protocol resident counts are q,q+1,q+1,q,q−1,q,q; buffer creation serves the old state, the merge commit and preparation serve P_j^−, and resplit commits P^(j). Therefore W≤a+1=K≤K+1. The final ordinary S serves the old state until the refinement commits, uses at most a+1 resident cells, and leaves no unfinished transaction. The lower bound also covers the full legal class with E after S, where the protocol may use K+1 resident cells; it does not replace that allowance by the smaller occupancy of this example path.

Source access and construction, exact risk comparisons, finite-t certification, precision, routing, proposal/rejection comparisons, token records, prefix/report computation, logs and storage remain separate offline costs. The huge scale separation can require substantial precision. No computational, neural-training, or total-system-cost advantage follows from this existence result.

## 7. Preserved exploration and author corrections

1. Initial exploration considered deliberately suboptimal near-threshold P with distributed errors or a capacity token that would need long transport. No proof from that approach was completed or used. The successful construction instead gives an exact-optimal old P and a direct all-target forbidden-cell barrier.
2. The R7 recursive source was considered only as a warning: its old exact-target action lower bound leaves factor-2 shortcuts open. No R7 endpoint lower bound is reused as proof for R8.
3. The first successful derivation excluded interval cells of size at least three and intended to invoke accepted intervalization for original U values. The finalized author proof strengthens the asymptotic lemma to **every nonadjacent pair**, hence excludes all cheap noncontiguous competitors directly. This is a proof strengthening before formal review, not a change of source or target quantifier.
4. An early counting observation identified how the two singleton positions delimit a switched pairing segment. The final proof only counts even-start target pairs and absent old cut sites, so it does not require that positional classification or a particular token injection.
5. The finite tolerance ε_a=1/(100a) makes both exact optimum certificates and the approximate-target action bound explicit. A fixed tolerance would suffice for the coarse half-action bound but would not by itself give the displayed uniform accumulated-error proof of unique fine optimality. The finalized proof uses the decreasing tolerance throughout.

All corrections above are author-stage refinements retained here; no independent formal review has been performed by this author.

## 8. Scope, input and resource record

Read the frozen R8 QUESTION and OPERATION_PROTOCOL, R7 THEORY/FAILED/COORDINATOR_ACCEPTANCE, and the R8 dispatch records. The live research/continuous_20261012/STOP.json was checked absent before writing; the frozen dispatch records RESUME13_AFTER_PAUSE and preserves the priority of any later pause.

Scientific numerical evaluation, parameter scans, simulation, training, external search, installation, payment, upload, user-chat creation/messaging, and formal-review spawning: all zero. Local tools were used only to read task material, inspect live STOP presence, and write this author file. No frozen/old/global file was modified.

The construction answers only the frozen local R8 interface. R6's different full-path mass bound remains intact; no new joint mass/action certificate is claimed. External novelty, whole-project historical audit, practical finite precision, actual model quality, network scale, and total computation remain outside this author result.
