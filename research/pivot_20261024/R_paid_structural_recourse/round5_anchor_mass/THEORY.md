# R5: structural constraints on exact optimal anchors

P09-R5-ANCHOR-MASS-AMORTIZATION · 2026-10-27.

**Outcome: new structural partial results; the absolute bound on C_anchor remains unresolved.** No growing-source family with C_anchor tending to infinity is certified, and no new general sublinear mass bound is claimed. The proved results concern compatibility of nonadjacent exact optima, mass concentration at adjacent strict-halving anchors, and an entropy obstruction to a particular coupled lower-bound construction.

All source assumptions, original unrestricted at-most-k TOTAL minima U_k, exact optimum sets O_k, and first **strict** risk-halving anchors are those in QUESTION.md. In particular, this note never replaces the shared-anchor minimum by a sum of independently minimized edges.

## 1. Local interval values are discretely convex

For a consecutive block B of n original atoms, let V_B(j) be the minimum TOTAL risk of an exact-j interval partition of B, using its original, unnormalized positive masses. Then
\[
V_B(j-1)+V_B(j+1)\ge2V_B(j)\qquad(2\le j\le n-1).
\tag{1}
\]
Thus the successive benefits
\[
g_B(j)=V_B(j-1)-V_B(j)\qquad(2\le j\le n)
\]
are nonincreasing in j. Strict posterior order also makes them positive.

Here is a proof using the accepted strict Shannon interval inequality
\[
c(a,d)+c(b,c)>c(a,c)+c(b,d)\quad(a<b<c<d).
\tag{2}
\]
Take optimal local paths with j−1 and j+1 edges, total 2j. Whenever an edge strictly contains an edge of the other path, exchange their endpoints and suffixes as in R4. The total cost decreases, and the integer potential consisting of the sum of squared index lengths decreases by 2(b−a)(d−c). The procedure terminates.

Between consecutive common vertices of the terminal paths, exclusive vertices alternate, so the local edge-count difference is 0 or ±1. Since the total count 2j is even, the number of odd-difference blocks is even. Orient their subpaths at the common endpoints with equally many +1 and −1 signs. This restores j edges on each path without increasing combined cost. Each resulting risk is at least V_B(j), proving (1).

The intermediate comparison paths need not have their original separate cardinalities. Cardinalities are restored before comparison with V_B(j); these proof objects are not physical E/S execution states. This extends the parity-balancing argument to local value convexity, rather than assuming convexity of an arbitrary segmentation objective.

## 2. Nonadjacent compatibility with a fixed current optimum

**Theorem 1.** Fix any P in O_a and any b>a. Among Q in O_b choose one maximizing its number of common cut sites with P. Between consecutive common cuts, including endpoints 0,N, let p_B and q_B be the cell counts of the two restrictions. Then
\[
q_B\ge p_B
\quad\text{for every block }B,
\tag{3}
\]
and equality implies that the block is unchanged. Every changed block therefore gains at least one cell, and there are at most b−a changed blocks.

Both restrictions on a common-boundary block are local optima at their respective counts: otherwise a local replacement would contradict the corresponding original global optimum. Consequently their risk contributions are V_B(p_B), V_B(q_B).

Suppose a deficit block B had q_B<p_B. Some other block C must be a surplus, with q_C>p_C. Moving one unit of capacity from B to C in P and from C to B in Q gives, by the two global optimalities,
\[
g_B(p_B)\ge g_C(p_C+1),\qquad
g_C(q_C)\ge g_B(q_B+1).
\]
The local convexity (1) supplies the full chain
\[
g_B(q_B+1)\ge g_B(p_B)
\ge g_C(p_C+1)\ge g_C(q_C)
\ge g_B(q_B+1).
\tag{4}
\]
All quantities are therefore equal. Transferring one Q cell from C into B preserves Q's optimal value. Repeat, using available surplus blocks, until the deficit B reaches p_B. Such surplus remains until that happens because the total count of Q exceeds that of P.

At each transfer choose local minimizers and retain all the original shared block endpoints. At the final count on B, use the actual restriction of P. Because q_B originally was smaller, P has an internal cut in B; there were no common internal cuts in this original block. The replacement introduces at least one new shared cut and removes no old shared endpoint. It preserves Q's global cell count and risk U_b, contradicting maximal overlap. This proves (3).

If q_B=p_B but the restrictions differ, optimality forces equal local risks. Replacing Q's restriction by P's again adds a common cut without removing any, a contradiction. This proves the equality assertion.

This is a fixed-current statement: it can be applied successively from the actual previously selected exact anchor to produce one shared list of exact anchor outputs. It is stronger than independent pair existence. It does **not** show that a global minimizer of C_anchor may be restricted to overlap-maximizing choices; such a restriction would require a separate displacement argument.

In particular, (3) is a statement about cell counts on common-boundary blocks. It neither says Q refines P nor rules out every geometric nesting inside a block. Each changed block may still require substantial token movement. No constant estimate for D(P,Q) follows from (3) alone.

There is a useful localized certificate. For B=(l,r], put β_B=Σ_(l+1<i<r)m_i and d_B=q_B−p_B. Within each changed block, select the fine restriction using the accepted local compatible exact-optimum chain from the actual p_B-cell restriction of P to q_B cells. It has the same local optimum value as Q. Replacing Q's restriction by this endpoint preserves global optimality and all common endpoints; any new common internal cut would contradict maximal overlap, so the replacement still has the same common-block decomposition.

If p_B≥2, that comparison chain costs at most d_B β_B/2. Following its old internal tokens and taking the minimum endpoint injection can only lower that charge. If p_B=1 there are no old internal tokens to move. Fixing every common token and combining the internal injections proves that an endpoint Q with the theorem's properties can be chosen with
\[
\boxed{D(P,Q)\le\frac12
\sum_{\substack{B\text{ changed}\\p_B\ge2}}d_B\beta_B.}
\tag{3a}
\]
Recursively choosing these endpoints at the actual frozen anchors gives one shared list, and hence
\[
C_{\rm anchor}\le\frac12\sum_{s<L}
\sum_{\substack{B\text{ changed in epoch }s\\p_B\ge2}}d_{s,B}\beta_B.
\tag{3b}
\]
This is a source- and selection-dependent certificate, not a universal improved asymptotic bound. In particular, repeated blocks across anchors are still paid again. If every changed block of one epoch gains exactly one cell, (3a) is at most β/2 even for a large capacity gap; no general bound on these gains is asserted.

## 3. Strong mass localization for an adjacent strict-halving anchor

**Theorem 2.** Suppose a next frozen anchor is adjacent, b=a+1, so U_b<U_a/2. Let any Q in O_b have ordered cells A_1,…,A_b. Write
\[
w_j=m_{A_j},\quad q_j=\bar x_{A_j},\quad
e_j=w_jh(q_j),\quad \alpha_j=e_j/U_b.
\]
The means are strictly increasing and Σ_j α_j=1. If q_j<q_(j+1)≤1/2, then
\[
\frac{w_{j+1}}{w_j}
<\frac{\alpha_{j+1}}{1+\alpha_j}.
\tag{5}
\]
If 1/2≤q_j<q_(j+1), then
\[
\frac{w_j}{w_{j+1}}
<\frac{\alpha_j}{1+\alpha_{j+1}}.
\tag{6}
\]

To prove this, coarsen Q by merging its jth and (j+1)st cells. That is a legitimate a-cell competitor for original U_a. Its merge penalty Δ_j therefore satisfies
\[
\Delta_j\ge U_a-U_b>U_b.
\tag{7}
\]
On the left half, the merged mean is at most q_(j+1), and h is increasing there. Thus
\[
\Delta_j\le
\frac{w_j}{w_{j+1}}e_{j+1}-e_j.
\]
Combining with (7) proves (5). Reflection proves (6). The coarsening is an optimum comparison, not a free legal execution or a deletion of a permanent token.

For a left-half cell with j≥2, multiplying (5) from the outer end and applying AM–GM gives
\[
w_j<w_1\prod_{i=2}^{j}\alpha_i
\le w_1(j-1)^{-(j-1)}.
\tag{8}
\]
The corresponding right-half bound is
\[
w_j<w_b(b-j)^{-(b-j)}\quad(j\le b-1).
\tag{9}
\]
Only the applicable half is used for a cell. The means are ordered, so every intervening mean in that product is on the same half.

Consequently, after discarding r cells from each end of Q, the remaining mass satisfies, for every integer r≥2,
\[
\boxed{\sum_{j=r+1}^{b-r}w_j
\le(w_1+w_b)\sum_{t=r}^{\infty}t^{-t}
\le2r^{-r}.}
\tag{10}
\]
An empty sum is zero. For the last inequality, w_1+w_b≤1 and the successive terms t^(−t) have ratio at most 1/(t+1)≤1/3 for t≥2, so even the factor 3/2 would suffice.

This strong concentration applies to **every** exact Q at an adjacent strict-halving anchor; it does not require selecting a favorable tie-break. It does not apply to an arbitrary nonadjacent first-halving pair: in that case a one-cell coarsening is compared to U_(b−1), which need not exceed 2U_b. Nor does concentration of the new cells bound cumulative repeated token crossings. These distinctions prevent turning (10) into an unproved mass-amortization theorem.

For an arbitrary gap d=b−a with U_b<U_a/2, a weaker valid statement remains. Any d pairwise cell-disjoint adjacent merges of Q produce an a-cell competitor, so their penalties obey
\[
\sum_{j\in E}\Delta_j\ge U_a-U_b>U_b.
\tag{10a}
\]
Thus the path of Q cells has at most 2d−2 edges with Δ_j≤U_b/d: more edges would contain a matching of d such edges, violating (10a). If no such matching can exist for the given b,d, this numerical bound is automatically vacuous.

For counting directional contraction, classify cells disjointly as q_j≤1/2 on the left and q_j>1/2 on the right. Count the unique edge between these sets, if present, as a midpoint exception; this convention also covers an exact mean 1/2. On any noncheap same-half edge, the derivation of (5) or (6) gives an inward mass ratio less than d times the inward target cell's α. At most 2d−1 cells have α>1/(2d), and each is an inward target of at most one edge under this convention. Combining these cells, the cheap edges, and the midpoint edge shows:

> Except for at most 4d−2 adjacencies, masses decrease by a factor strictly smaller than 1/2 when moving toward the posterior midpoint.

This bound may also be vacuous for a large gap. It does not grant the stronger adjacent-anchor estimate to all gaps.

## 4. A general entropy envelope for ordered partitions

Let H_0=Σ_i m_i h(x_i), I(A)=Σ_(i in A)m_i h(x_i), and E(A)=r(A)−I(A)≥0. For any interval partition P and 0<d≤1/4,
\[
\left[\ E(A)\le d\text{ for every }A\in P\ \right]
\quad\Longrightarrow\quad
\boxed{R(P)\le \mathrm e H_0+d(3\log(1/d)+4).}
\tag{11}
\]
Here the upright e is the base of natural logarithms.

To prove it, use the posterior logit coordinate ℓ(x)=log(x/(1−x)). Cells wholly in either posterior tail (0,d] or [1−d,1) have combined risk at most h(d), since their combined mass is at most one. At most two other cells cross a boundary of [d,1−d].

For the remaining central cells, their posterior intervals are disjoint. The number with logit span greater than one is less than
\[
\ell(1-d)-\ell(d)<2\log(1/d).
\]
Each such cell, or boundary-crossing cell, has risk at most I(A)+d. In a central cell of logit span at most one, the mean q and every posterior x obey
\[
\max\{q/x,(1-q)/(1-x)\}\le\mathrm e.
\]
Concavity with the endpoints h(0)=h(1)=0 implies
\[
h(q)\le\max\{q/x,(1-q)/(1-x)\}\,h(x),
\]
so that cell's risk is at most e I(A). Sum these bounds and use
h(d)≤d log(1/d)+d to obtain (11), with one unit of slack in its final constant.

Order is essential to the count of wide cells. The hypothesis bounds the **whole** Jensen excess of every cell; a bound on one split gain cannot be substituted.

## 5. A rigorous obstruction to one coupled-clock construction

The following source-level statement has deliberately limited hypotheses. Let B be a consecutive atom block of mass w≥1/2, whose posteriors lie in [t,2t] with 0<t≤1/8. Suppose an exact optimum P in O_k:

- has no cell crossing an outer boundary of B;
- uses at least two cells inside B;
- has only singleton or two-atom cells outside B.

Then
\[
\boxed{U_k<6H_0.}
\tag{12}
\]
If k is an actual frozen anchor, at most two further strict-halving anchors can follow.

On [t,2t], −h''≤4/(3t). The variance bound on an interval of width t gives E(A)≤m_A t/6 for every cell inside B, and the whole block's one-cell excess is at most wt/6. Let V_j be its exact local optimum. If P uses q≥2 cells there,
\[
0\le V_{q-1}-V_q\le wt/6.
\]
For any outside two-atom cell A, compare the true exact optimum with a partition using one fewer cell in B and splitting A into singletons. This preserves the global cell count and shows
\[
E(A)\le V_{q-1}-V_q\le t/6.
\]
Outside singleton excess is zero. Therefore every cell of P satisfies (11) with d=t/6:
\[
U_k\le\mathrm e H_0+\frac t6(3\log(6/t)+4).
\]
Writing L_t=log(1/t), we have log 6<L_t, 4<2L_t, and
\[
H_0\ge w h(t)\ge\tfrac12tL_t.
\]
It follows that U_k≤(e+8/3)H_0<6H_0. Three subsequent strict halvings would force the optimum below 6H_0/8<H_0, impossible.

Reflection gives the same statement near posterior 1. The comparison partition in this proof is not an allowed free structural action. The result is about original U_k because P attains that unrestricted minimum.

This rules out the specified “heavy narrow block plus unresolved pair cells” mechanism for supplying arbitrarily many later risk-halving events once it meets these conditions at an anchor. It does not apply to unresolved cells with more than two atoms, unproved component separation, parameter-dependent alternative mechanisms, or arbitrary sources. It is not a general bound on C_anchor or an all-choice divergent lower example.

## 6. Auxiliary scalar anchor bounds and the missing mass step

The upper-route note proves the following supplementary estimates. Let ε_i=min{x_i,1−x_i}, ε=Σ_i m_i ε_i. Thresholding x at 1/2 gives a deterministic at-most-two-cell competitor, with binary prediction error ε, hence
\[
U_2\le h(\varepsilon)
\le h\!\left(\frac{H_0}{2\log2}\right).
\tag{13}
\]
The last inequality uses h(x)≥2 log(2) min{x,1−x}.

Directly bounding the two threshold cells' Jensen excess also gives
\[
U_2\le H_0+
\sum_i m_i\varepsilon_i(1+\log(1/m_i)).
\]
With
\[
W_H=\frac{\sum_i m_i h(x_i)\log(1/m_i)}{H_0},
\]
we obtain the source-dependent anchor-count estimate
\[
L\le\min\left\{N-3,
\left\lfloor\log_2\left(1+\frac{1+W_H}{2\log2}\right)\right\rfloor\right\}.
\tag{14}
\]
It remains valid with W_H replaced by log(1/m_min). Polynomially bounded atom masses therefore give L=O(log log N) **as an anchor-count statement only**. The frozen domain does not impose such a mass bound, and no constant per-anchor displacement has been proved.

For example, either of the fixed-current assertions
\[
\forall P\in O_a\ \exists Q\in O_b:
\quad D(P,Q)\le K U_a^\alpha
\quad\text{or}\quad
D(P,Q)\le K(H_0/U_a)^\alpha
\tag{15}
\]
with universal K and α>0 would suffice for constant amortization. Induction would preserve shared anchors, and geometric summation would give respectively
\[
C_{\rm anchor}\le
\frac{K(\log2)^\alpha}{1-2^{-\alpha}}
\quad\text{or}\quad
\frac{K}{2^\alpha-1}.
\]
**Neither assertion (15) has been proved.** These conditional calculations identify a missing displacement estimate; they are not conclusions about the source family.

## 7. Shared anchors, legal execution, and the unresolved endpoint

Theorem 1 can recursively select actual shared exact anchors with its no-count-loss block structure. Their total ordered injection cost is still unknown beyond the accepted R4 linear guarantee for a suitably chosen list. Theorem 2 and (11) have not supplied a summable charge for their repeated movements. In particular, none of these results authorizes minimizing every edge independently or asserting that a mass-minimizing anchor list maximizes overlap.

For any one selected shared anchor list, the accepted R4 minimum-injection avoidance argument implements an epoch exactly at its D cost: unmatched target cuts are born by the required S actions at intermediate capacities, old tokens move only at the rebuild, and the last S commits the new exact anchor. Intermediate outputs refine the old anchor and obey U_a≤2U_t until the fixed first strict halving. After the final anchor, S-only refinements finish through N−1 cells. Thus the implementation has
\[
M=\sum_sD(P_{a_s},P_{a_{s+1}}),\quad J\le T,\quad S=N-3.
\]
This preserves the actual geometry and old token identities. The equality does not make the unknown sum constant.

All E moves in a rebuild operate on K−1 complete cells, with one buffer, so W≤K. For actual neighboring cells A,B, the pre/merge/post risks are
\[
R(P),\quad R(P)-r(A)-r(B)+r(A\cup B),\quad R(P').
\]
Buffer creation serves the pre-state; merged routing, old-cell release and preparation serve the real merged state; resplit commits the post-state. Every stage entry and all E/S states use its original new-capacity U_K, including repeated buffer states; initial P_2 uses U_2. No transient quality bound is assumed. These are retained implementation obligations, not new R5 resource improvements.

Source access, exact risks and optima, anchor certification, overlap or injection selection, proof comparisons, reports, routes, logs and storage remain separate costs. Mathematical coarsenings and local capacity transfers are comparison arguments, not executed token deletions or free candidate models.

The frozen constant-C question is therefore open after this batch. There is no certified negative family, no new universal sublinear C_anchor bound, no linear-E conclusion, and no resolution of R4's joint goal. The new structural lemmas and the restricted clock exclusion are the scientific partial delivery. External originality, whole-history review and practical training/total-cost claims remain outside it.
