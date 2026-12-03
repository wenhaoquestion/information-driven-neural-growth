# R8 participating-author assessment: the constant repair upper bound fails

P09-R8-APPROXIMATE-STEP-REPAIR. This is an author contribution, not the independent formal review. It assesses the explicit source communicated by the counterexample author through the parent author, and preserves the unsuccessful upper-bound approaches below. Only this author file is modified.

## 1. Source and raw-risk asymptotics

Fix an integer a≥3 and put N=2a. For a real parameter t>1, define

\[
L_i=t^{N+1-i},\qquad x_i=e^{-L_i},\qquad
c_i=\begin{cases}4&i\text{ odd},\\1&i\text{ even},\end{cases}
\]
\[
z_1=L_1^{-2},\qquad z_i=\frac{c_{i-1}}{L_{i-1}}\quad(2\le i\le N),
\qquad w_i=z_i e^{L_i},\qquad T=\sum_{i=1}^{N}w_i,
\qquad m_i=w_i/T.
\tag{1}
\]

Every fixed finite t gives a genuine source: positive normalized masses and strictly increasing posteriors 0<x_1<⋯<x_N<1. Its original singleton entropy H_0 is positive. All limits below first fix a, then let t tend to infinity. Choosing a finite sufficiently large t afterward is an analytic existence choice, not a numerical search.

For any nonempty subset A with p=min A and q=max A, define its raw mass W_A=Σ_A w_i and raw positive-label mass Z_A=Σ_A z_i. Its raw TOTAL risk is

\[
F_A=W_Ah(Z_A/W_A),\qquad r(A)=F_A/T.
\tag{2}
\]

The sequence w_i decreases with overwhelming exponential separation as t tends to infinity, while z_i increases polynomially. Specifically, for i≥2 the ratio z_(i+1)/z_i is (c_i/c_(i−1))t, while z_2/z_1=c_1 L_1. Therefore, for fixed p≤q,

\[
\log W_A=L_p+O(\log t),\qquad
Z_A=z_q(1+o(1)),\qquad
\log Z_A=O(\log t).
\tag{3}
\]

For a singleton the middle identity is exact. Since Z_A/W_A tends to zero, the elementary Shannon expansion gives

\[
F_A=Z_A\log(W_A/Z_A)+Z_A+O(Z_A^2/W_A)
     =z_qL_p(1+o(1)).
\tag{4}
\]

The relative error in the last equality also tends to zero for every singleton. Consequently:

\[
F_{\{1\}}\sim L_1^{-1}\to0,\qquad
F_{\{i\}}\sim c_{i-1}/t\to0\quad(i\ge2),
\tag{5}
\]
\[
F_{[i,i+1]}\longrightarrow c_i,
\tag{6}
\]
\[
F_{[p,q]}\sim c_{q-1}t^{q-p-1}\longrightarrow\infty
\quad(q-p\ge2).
\tag{7}
\]

The same calculation applies to an arbitrary two-atom set {i,j}, i<j:

\[
F_{\{i,j\}}\sim c_{j-1}t^{j-i-1}.
\tag{7a}
\]

The entropy perspective is superadditive: for disjoint nonempty sets A,B, concavity of h gives F_(A∪B)≥F_A+F_B≥F_A. Thus any cell containing a nonadjacent pair has risk at least that pair's risk. This provides a direct certificate for the original unrestricted denominator, without needing to invoke intervalization.

There are only finitely many atom pairs for the fixed a, so all the following bounds hold simultaneously after one finite sufficiently large choice t=t_a:

* Every raw singleton risk is at most ε=1/(100a).
* Every raw adjacent-pair risk lies in [c_i−ε,c_i+ε].
* Every raw nonadjacent-pair risk is greater than 8a, and hence so is every cell containing such a pair.

No uniform parameter choice over all a is required. The normalized comparison divides every candidate partition by the same positive T; it does not change either minimizers or the approximation factor.

## 2. Certification of the inherited state and a fine competitor

Let

\[
P=12\mid34\mid\cdots\mid(2a-1,2a).
\tag{8}
\]

Its a−1 permanent boundary tokens are at the even sites 2,4,…,2a−2, and its raw risk is at most (4+ε)a<8a.

Every arbitrary deterministic partition into at most a cells other than P contains a cell with a nonadjacent atom pair. Indeed, if no cell contains a nonadjacent pair, each cell is a singleton or an adjacent pair. Covering 2a atoms with at most a such cells forces exactly a cells all of size two. The path of 2a ordered atoms has only one perfect matching by adjacent pairs, namely P. Thus P is the unique optimizer for the original unrestricted deterministic at-most-a objective. Hence

\[
R(P)=U_a\le2U_a.
\tag{9}
\]

This is an especially strong instance of the frozen arbitrary-approximate-old-state premise: the supplied old state is exactly optimal.

The interval competitor

\[
Q_*=1\mid23\mid45\mid\cdots\mid(2a-2,2a-1)\mid2a
\tag{10}
\]

has a+1 cells, a−1 even-start pairs and two singletons. It gives an upper bound on the original minimum without any restricted-denominator substitution:

\[
T U_{a+1}\le T R(Q_*)
\le(1+\varepsilon)(a-1)+2\varepsilon.
\tag{11}
\]

The original unrestricted optimizer at at-most a+1 cells is also uniquely Q_* (up to irrelevant cell labels). A competitor containing a nonadjacent pair costs more than 8a. Any remaining competitor consists of adjacent pairs and singletons, so it has at least a cells. At a cells it is P, whose raw risk is at least (4−ε)a, greater than the upper bound in (11). At a+1 cells it has a−1 pairs and two singletons. If r≥1 pairs start at odd indices, its raw risk minus the upper bound in (11) is at least

\[
3r-2a\varepsilon\ge3-2a\varepsilon>0.
\tag{11a}
\]

If all pairs start at even indices, all a−1 possible even-start pairs are used and the remaining two atoms are the endpoints, giving Q_*. Thus both original optima have direct certification against all deterministic cells. The all-target lower bound below would already follow from the upper bound (11); no assumption about a minimum-mass ordered injection appears.

## 3. Every factor-two fine target deletes many old boundary sites

Take any exact continuous (a+1)-cell target Q satisfying R(Q)≤2U_(a+1). Equations (11) and ε=1/(100a) give

\[
T R(Q)\le2(1+\varepsilon)(a-1)+4\varepsilon<8a.
\tag{12}
\]

Therefore Q has no cell containing a nonadjacent pair. Counting its 2a atoms and a+1 cells forces exactly a−1 adjacent pairs and two singletons. This statement in fact covers arbitrary deterministic fine targets as well as the physical continuous targets required in R8.

Let s be the number of those pairs whose first atom has an even index. The other a−1−s pairs start at odd indices. Nonnegativity of singleton risks and the pair lower bounds imply

\[
T R(Q)\ge(4-\varepsilon)(a-1-s)+(1-\varepsilon)s
=(4-\varepsilon)(a-1)-3s.
\tag{13}
\]

Combining (12) and (13),

\[
3s\ge2(a-1)-(3a+1)\varepsilon.
\tag{14}
\]

Equivalently, writing r=a−1−s for the number of odd-start pairs gives 3r≤(a−1)+(3a+1)ε. Since ε=1/(100a) and a≥3, (3a+1)ε<(a−1)/2, and hence r<(a−1)/2 and s>(a−1)/2. Each even-start pair [2j,2j+1] contains the original boundary site 2j in its interior. Thus Q omits more than (a−1)/2 distinct original even boundary sites. This conclusion covers all factor-two targets, including ties and nonoptimal targets.

## 4. Actual E/S paths, token identities, and scope

Under the frozen protocol, a token initially at a boundary site that is absent from the submitted Q must have participated in at least one nontrivial E. An S only adds a new permanent token, and never moves, deletes or renames an existing token. Each E acts on one existing token. Consequently every legal finite path from this P to any qualifying Q obeys

\[
J(\sigma)\ge s>\frac{a-1}{2},\qquad
J_{\rm step}(P,a)>\frac{a-1}{2}\longrightarrow\infty.
\tag{15}
\]

The counting argument remains valid when S is performed first, between E actions or last; when newly created tokens are moved; and when old tokens revisit sites. It also survives the resident-object ceiling, because it applies to the full set of paths before any restriction to W≤K+1. The lower argument does not replace or simulate a physical path.

This is a complete obstruction to the R8 universal constant C, with direct certification of the original unrestricted minima, to be incorporated and checked in the parent author's final proof. It does not establish a superlinear lower bound on every full path from a freely chosen initial P_2: the construction specifies the actual inherited state at capacity a, and does not force its appearance along all prior histories. It also does not combine any mass estimate from a different path with this action lower bound.

For an explicit finite reachability witness, move original tokens 2j→2j−1 in the order j=1,…,a−1. At the first move the adjacent cells are [1,2] and [3,4]; at every later move they are [2j−2,2j] and [2j+1,2j+2]. Merging them and resplitting at 2j−1 preserves the same token strictly between its current neighbors. This yields

\[
\{1\}\mid[2,3]\mid\cdots\mid[2a-4,2a-3]\mid[2a-2,2a].
\tag{16}
\]

The single S at 2a−1 produces Q_*. This actual witness has J=a−1, one S, and M=Σ_(j=1)^(a−1)m_(2j). During every E it has q=a complete cells and at most one merge buffer, so W≤a+1=K; the lower bound still covers all paths under the more permissive W≤K+1.

For each E, with A_j=[1,2] when j=1 and A_j=[2j−2,2j] when j≥2, and B_j=[2j+1,2j+2], the risk report is

\[
R(P_j^-)=R(P_j)-r(A_j)-r(B_j)+r(A_j\cup B_j),
\tag{17}
\]

followed by the exact corresponding risk of resplitting their union at 2j−1. All cells in these expressions are the actual current physical cells. The reports use the original U_(a+1), equivalently raw risks divided by T U_(a+1), even for the high-risk triple cells and true merged states. Buffer creation repeats the old service state; merged-route commit, old-cell release and report preparation repeat the merged state; the resplit commits the new state. The final S serves the old state until its refinement commits. Each movement crosses precisely atom 2j and is charged m_(2j); repeated movements on other possible paths remain chargeable. No new transient risk ceiling or changed denominator is introduced.

## 5. Upper approaches considered and rejected

1. **Already-qualified old states.** If R(P)≤2U_(k+1), an arbitrary legal split gives a zero-E transition because Shannon risk cannot increase under refinement. This elementary branch does not address the hard states and was not treated as a new general upper theorem.
2. **Risk gain from a constant number of exchanges.** I considered whether the factor-two invariant could force one split plus a fixed number of neighboring-boundary improvements to reach the next factor-two level. No quantitative exchange lemma was proved. The construction above disproves any such lemma with a universal constant for the frozen quantifiers.
3. **Small mass or the old exact-target example.** The R7 minimum-mass injection and exact-target divergence by themselves say nothing about all approximate targets. Neither was used as an R8 argument.
4. **Distributed excess-risk gadgets.** Before receiving (1), I suggested a possible obstruction with many locally misplaced cuts and a separate capacity-gain core. I did not certify a source, block separation, or capacity allocation for that idea. It is unnecessary: (1) directly makes every nonadjacent atom pair prohibitively costly while adjacent-pair costs alternate between 4 and 1, yielding an exhaustive all-target count with an exactly optimal inherited state.

The initial author assessment used ε=1/16, a 10a barrier, and inherited intervalization to certify U_a. After the counterexample author supplied the direct arbitrary-pair argument, this participating check was strengthened to certify both original unrestricted optima, with the common ε=1/(100a), 8a-barrier convention. This is a pre-review author improvement, not a correction from formal review.

## 6. Resource and role record

Read only R8 QUESTION/OPERATION_PROTOCOL and the bounded R7 THEORY/FAILED/COORDINATOR_ACCEPTANCE, plus checks for live STOP. Live STOP was absent immediately before this write. No scientific numerical computation, scan, simulation, training, external search, installation, payment, upload, or user-chat creation/message was performed. All parameter choices are analytic. This author did not start a formal review or alter frozen or global files.

Source access, exact-risk evaluation and certification, parameter precision, selection and routing of a finite reachability path, all logs and token records remain separate costs. The rapidly separated finite parameters are not asserted to yield a practical network-training or low-total-computation advantage.
