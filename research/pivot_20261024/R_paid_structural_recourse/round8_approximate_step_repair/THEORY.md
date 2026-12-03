# R8: no constant-action repair for every factor-two old state

P09-R8-APPROXIMATE-STEP-REPAIR · 2026-10-28 · pure analysis.

**The frozen question has a complete negative answer.** For every integer a≥3, there is a genuine normalized source on N=2a atoms and an actual old state P_a such that
\[
R(P_a)=U_a,\qquad
\boxed{\ (a-1)/2<J_{\rm step}(P_a,a)\le a-1.\ }
\tag{1}
\]
The lower bound covers every exact (a+1)-cell target with R(Q)≤2U_(a+1) and every legal path to it, including all E/S orders, finite revisits, and unrestricted moved mass. Both original unrestricted deterministic at-most denominators are certified directly. The old state is even exactly optimal, so it satisfies the required approximate premise.

This refutes the universal local constant C. It does not establish that all full paths initialized at capacity 2 must encounter P_a, or that every selectable full path has superlinear total actions. The R6 mass certificate for its different path remains intact; no mass/action bounds from different paths are combined.

## 1. A normalized source with controlled two-atom costs

Fix N and positive constants c_1,…,c_(N−1). For t>1, define
\[
L_i=t^{N+1-i},\quad x_i=e^{-L_i},\quad
z_1=L_1^{-2},\quad z_i=c_{i-1}/L_{i-1}\ (i\ge2),
\tag{2}
\]
\[
w_i=z_i e^{L_i},\qquad T=\sum_{i=1}^Nw_i,\qquad m_i=w_i/T.
\tag{3}
\]
For every finite t these masses are positive and sum to one, and
0<x_1<⋯<x_N<1. In particular H_0>0. The raw masses w_i are only a device for defining the normalized source.

For any nonempty atom subset A, including a noncontiguous subset, set
\[
W_A=\sum_{i\in A}w_i,\quad Z_A=\sum_{i\in A}z_i,\quad
F_t(A)=W_Ah(Z_A/W_A).
\tag{4}
\]
Its actual cell risk is exactly r(A)=F_t(A)/T. For any partition P write
\(\mathcal F(P)=\sum_{A\in P}F_t(A)=TR(P)\).
All comparisons use this same positive T; no denominator or irreducible entropy baseline is changed.

For fixed N, as t→∞,
\[
F_t(\{i\})\to0,\qquad
F_t(\{i,j\})\sim c_{j-1}t^{j-i-1}\quad(i<j).
\tag{5}
\]
To verify the first limit, the expansion
\(h(u)=u\log(1/u)+u+O(u^2)\) gives
\[
F_t(\{i\})=z_iL_i+z_i+O(z_ie^{-L_i}).
\]
Here z_1L_1=1/L_1→0 and z_iL_i=c_(i−1)/t→0 for i≥2.

For i<j, z_i/z_j→0, whereas
\[
w_j/w_i=(z_j/z_i)e^{L_j-L_i}\to0.
\]
Polynomial ratios of z cannot offset the exponential mass separation. Therefore
Z=z_i+z_j∼z_j, W=w_i+w_j∼w_i, and
\(\log(W/Z)=L_i+O(\log t)\).
The entropy expansion now gives
\[
F_t(\{i,j\})=Z\log(W/Z)+Z+O(Z^2/W)
\sim z_jL_i=c_{j-1}t^{j-i-1}.
\]
Thus adjacent-pair costs converge to c_i, but every nonadjacent-pair cost diverges. Each limit fixes N first; a finite parameter is chosen before N is increased.

For disjoint nonempty A,B, entropy concavity yields
\[
F_t(A\cup B)\ge F_t(A)+F_t(B)\ge F_t(A).
\tag{6}
\]
Hence a cell containing a specified nonadjacent pair costs at least that pair. This exact inequality will exclude arbitrary noncontiguous competitors as well as long interval cells.

## 2. A finite source for each growing N

For each a≥3, put N=2a,
\[
c_i=\begin{cases}4&i\text{ odd},\\1&i\text{ even},\end{cases}
\qquad \varepsilon=\frac1{100a}.
\tag{7}
\]
Choose t_a as the least integer t≥2 satisfying the finite conditions
\[
\begin{aligned}
0<F_t(\{i\})&\le\varepsilon &&\text{for every }i,\\
|F_t(\{i,i+1\})-c_i|&\le\varepsilon &&\text{for every adjacent pair},\\
F_t(\{i,j\})&>8a &&\text{if }j-i\ge2.
\end{aligned}
\tag{8}
\]
The limits (5) prove that every sufficiently large t satisfies all these conditions at the fixed a, so the least integer exists. This is an exact analytic definition of an actual finite source, not an executed parameter search, numerical evaluation, or algorithmic-efficiency claim. Use t=t_a and its corresponding T in the remaining proof.

Call a cell bad if it contains a nonadjacent pair. By (6)–(8), its raw risk exceeds 8a. A cell that is not bad is necessarily a singleton or a pair of consecutive original atoms. This statement applies to all deterministic cells, regardless of interval assumptions.

## 3. Direct certification of the original U_a and U_(a+1)

Define
\[
P_a=12|34|\cdots|(2a-1,2a),\qquad
Q_* =1|23|45|\cdots|(2a-2,2a-1)|2a.
\tag{9}
\]
Their raw risks obey
\[
4a-a\varepsilon\le\mathcal F(P_a)\le4a+a\varepsilon<8a,
\tag{10}
\]
\[
\mathcal F(Q_*)\le(a-1)+(a+1)\varepsilon<a.
\tag{11}
\]

Consider every unrestricted deterministic partition into at most a nonempty cells. If it contains a bad cell, it loses to P_a. Otherwise all cells have size at most two. Covering 2a atoms then requires exactly a adjacent pairs. There is only one such perfect cover: atom 1 must pair with 2, then 3 with 4, and so on. Thus
\[
TU_a=\mathcal F(P_a),
\tag{12}
\]
with unique partition geometry, up to irrelevant display labels.

At capacity a+1, every optimizer again avoids bad cells, because Q_* costs less than a. Such a partition has at least a cells. With a cells it is P_a, which loses to Q_* by (10)–(11). With a+1 cells it has exactly two singletons and a−1 adjacent pairs. If p of these pairs start at odd indices and s at even indices, then p+s=a−1 and
\[
\mathcal F(Q)\ge4p+s-(a-1)\varepsilon
=(a-1)+3p-(a-1)\varepsilon.
\tag{13}
\]
For p≥1, subtracting (11) gives a positive gap at least
\[
3-2a\varepsilon=3-\frac1{50}>0.
\tag{14}
\]
If p=0, all a−1 possible even-start pairs must occur; the remaining atoms are the two endpoints, so Q=Q_*. Consequently
\[
TU_{a+1}=\mathcal F(Q_*).
\tag{15}
\]
This comparison certifies the original unrestricted at-most objectives, including every noncontinuous deterministic partition. It does not replace them with interval-restricted minima. Only these two denominator values used in the local interface are needed or claimed. Both are positive; the singleton baseline remains present throughout.

The supplied P_a is an actual continuous a-cell state carrying the old permanent tokens at sites 2,4,…,2a−2. Equation (12) certifies its required R(P_a)≤2U_a premise.

## 4. Every factor-two target omits many old sites

Let Q be any exact (a+1)-cell interval target with R(Q)≤2U_(a+1). Its raw risk is bounded by
\[
\mathcal F(Q)\le2\mathcal F(Q_*)<2a<8a.
\tag{16}
\]
Thus Q contains no bad cell. It has exactly two singletons and a−1 adjacent pairs, so its p,s counts satisfy (13). Combining (11), (13) and (16) yields
\[
3p\le(a-1)+(3a+1)\varepsilon.
\tag{17}
\]
For a≥3,
\[
(3a+1)\varepsilon\le1/30<(a-1)/2.
\]
It follows that
\[
p<(a-1)/2,\qquad s=a-1-p>(a-1)/2.
\tag{18}
\]
No exact optimality, target tie-break, or mass condition has been imposed on Q. This bound holds for every qualified approximate output. The author geometry note also records a stronger integer bound from the same inequality; the weaker (18) suffices for the frozen negative endpoint.

Every even-start target pair (2i,2i+1) contains an original even boundary site 2i in its interior. Its final state therefore has no boundary at that site. The s even-start pairs identify s distinct old sites absent from Q.

## 5. A physical lower bound for all E/S schedules

For any legal path from P_a to Q, each old token whose initial site is absent finally must have participated in at least one nontrivial E. Otherwise it would remain forever at its original site, which would still be a final boundary. S only adds a token; it does not move, delete or rename any old token. Each E moves exactly its selected existing token.

Hence every legal finite σ to every qualified Q satisfies
\[
J(\sigma)\ge\#\{p\in P_a^{\rm cut}:p\notin Q^{\rm cut}\}
\ge s>(a-1)/2.
\tag{19}
\]
Repeated movement or rollback only increases J. Moving the new token cannot substitute for moving a required old token. This counts all paths with S first, last, or interleaved, and all finite revisits. It does not assume a particular correspondence, a minimum injection, an E-before-S schedule, or any ceiling on moved mass.

The argument applies to every protocol-valid path under the original W≤K+1 allowance. In particular, it does not exclude S-first paths by replacing their possible K+1 buffer occupancy with K. Minimizing (19) over the full frozen T(P_a,a) proves the lower half of (1), and diverges as N=2a→∞.

## 6. An explicit feasible physical path and its full costs

To show nonemptiness directly, move the old tokens
\[
2j\mapsto2j-1,\qquad j=1,\ldots,a-1,
\tag{20}
\]
in increasing j order, then perform S at site 2a−1.

For j=1 the E merges [1,2] and [3,4] and resplits at 1, leaving singleton 1 and triple [2,4]. For j≥2 the current adjacent cells are
\[
A_j=[2j-2,2j],\qquad B_j=[2j+1,2j+2].
\]
The E genuinely merges them and resplits at 2j−1, leaving the desired pair [2j−2,2j−1] and the new triple [2j,2j+2]. The same old token always stays strictly between its current neighbors. The final triple [2a−2,2a] is split once at 2a−1, producing Q_*.

Thus this specific path has
\[
J=a-1,\qquad S=1,\qquad M=\sum_{j=1}^{a-1}m_{2j}.
\tag{21}
\]
Each move crosses precisely atom 2j and is charged its actual mass. This proves the upper half of (1); it is only a reachability witness, not a restriction on the lower-bound path class or a new general O(k) claim.

Let P^(j−1) and P^(j) be its actual pre- and post-E partitions; define A_1=[1,2], B_1=[3,4], and use the cells above for later j. If A'_j,B'_j are the children after the resplit, record exactly
\[
\begin{aligned}
R(P^{(j-1)})&=\mathcal F(P^{(j-1)})/T,\\
R(P_j^-)&=R(P^{(j-1)})
 +[F_t(A_j\cup B_j)-F_t(A_j)-F_t(B_j)]/T,\\
R(P^{(j)})&=R(P^{(j-1)})
 +[F_t(A'_j)+F_t(B'_j)-F_t(A_j)-F_t(B_j)]/T.
\end{aligned}
\tag{22}
\]
These formulas, with (4) and the specified cells, determine every actual risk, including the first four-atom merge and the later five-atom merges. Buffer creation serves the old state; merge commit, old-cell releases and report preparation serve P_j^-; resplit commits P^(j). S serves its old state until refinement commits.

The stage entry, all E/S and all repeated buffer states use original U_(a+1)=\(\mathcal F(Q_*)/T>0\). True merge states do not change to a lower-capacity denominator. Intermediate triples and merged cells may have large ratios; no new transient quality ceiling is imposed.

For this designated E-before-S witness, q=a complete cells give resident counts q,q+1,q+1,q,q−1,q,q through each E, and final S gives K=a+1 cells. Thus its W≤K. General paths in the lower bound still have the full W≤K+1 allowance; after S an E can require K+1. All output transactions and buffers are closed, and actual geometry and permanent token identities persist.

Source construction/access, normalization, prefixes, exact risk and approximate-target certification, finite-t predicates, parameter/report precision, rejected proposals, route selection/writes, token records, logs and storage remain separate offline costs. The source may require extremely small numbers and high precision. No efficient numerical implementation, low total computation, or training advantage is asserted.

## 7. Scope and current-batch completion

The result answers R8 for its universal local-state quantifier, even using exactly optimal old states. It does not force these states along every history from the single free P_2. Therefore it does not negate the existence of a differently chosen complete factor-two path with linear total J. The cumulative-mass question and R4's general joint objective remain open; R6 and the earlier R7 result remain valid.

All science was analytic; numerical runs, scans, simulation, training, external search, installation, payment and upload were zero. The model-capacity failure reported during this batch is an operational interruption, not a scientific failure or a new round. Existing author work was resumed without duplicate authors or review. The unique formal review is performed only after this consolidated draft is stable. No successor task is started here; current resume remains subject to any newer live STOP or human pause.
