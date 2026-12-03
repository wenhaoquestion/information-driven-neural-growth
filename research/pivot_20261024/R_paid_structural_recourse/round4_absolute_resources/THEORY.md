# R4: a linear mass bound on one path of exact optimal outputs

P09-R4-ABSOLUTE-RESOURCE-PATH · 2026-10-27.

**Status: substantive general-N partial result; the frozen absolute-mass/linear-E question remains open.** The theorem below improves the general cumulative mass guarantee from quadratic to linear in N, on one actual legal path. It does not provide an absolute mass constant or a linear E bound. All work is analytic.

## 1. Main partial theorem

Keep every object and operation in QUESTION.md and OPERATION_PROTOCOL.md. In particular, the benchmark U_k is the unrestricted deterministic at-most-k Shannon TOTAL optimum; the source has positive masses and strictly increasing interior posteriors; old boundary tokens survive; every movement is charged; and every stage has exactly one S.

Write
\[
\beta=1-m_1-m_N,\qquad D_N=\left\lfloor\frac{(N-2)^2}{4}\right\rfloor.
\]

**Theorem.** For every legal source with N≥5 there is one complete legal path satisfying
\[
R(P_k)=U_k\quad(2\le k\le N-1),\qquad
\boxed{M\le\frac{N-3}{2}\beta,\quad J\le D_N,\quad S=N-3.}
\tag{1}
\]
The construction has W≤K within every stage and global resident peak at most N−1. It retains actual shared outputs and token identities. Thus, for the frozen joint objective,
\[
\Theta(\mathrm{source})\le
\max\!\left\{\frac{N-3}{2}\beta,\frac{D_N}{N-3}\right\}
\le\frac{N-3}{2}.
\tag{2}
\]

Equation (2) follows from one path meeting both budgets. It is not an inference from separately optimized mass and operation counts. We retain the definition of Θ as an infimum; the theorem provides an attained witness without asserting attainment of that whole infimum.

The new part is a source-specific compatibility theorem for successive exact optima. The already accepted arbitrary-family matching and gluing results alone do not imply (1). The fixed quality factor 2 is respected, although this particular construction achieves factor 1 and does not exploit the available slack.

## 2. Original denominators and strict interval inequality

For cut sites 0≤a<d≤N put
\[
c(a,d)=r((a,d])=
\left(\sum_{i=a+1}^{d}m_i\right)
h\!\left(\frac{\sum_{i=a+1}^{d}m_ix_i}
{\sum_{i=a+1}^{d}m_i}\right).
\]
An interval partition is an increasing path from 0 to N, whose edge costs sum to its TOTAL risk.

The accepted arbitrary-N flat-report argument preserves the original U_k: cross-entropy against q is affine in x, with slope decreasing in q; ordered minimum-loss assignment followed by refitting gives an interval optimum. Distinct posteriors allow a strictly improving split until exactly k cells, so an exact-k interval optimum attains U_k. Also U_k≥H_0:=Σ_i m_i h(x_i)>0. This is a flat-output fact and does not intervalize whole paths.

For strictly ordered cut sites a<b<c<d,
\[
c(a,d)+c(b,c)>c(a,c)+c(b,d).
\tag{3}
\]
To prove it, let the successive nonempty blocks (a,b], (b,c], (c,d] have masses l,v,r and posterior means u,q_0,z. Strict source order gives u<q_0<z. Set
\[
F(s,t)=(v+sl+tr)\,
h\!\left(\frac{vq_0+slu+trz}{v+sl+tr}\right).
\]
If q is the displayed mean, direct differentiation yields
\[
\frac{\partial^2F}{\partial s\,\partial t}
=-\frac{lr(u-q)(z-q)}{(v+sl+tr)q(1-q)}>0
\quad(0\le s,t\le1).
\tag{4}
\]
Integrating over the square gives (3). All costs are TOTAL; no excess-risk denominator is introduced.

## 3. Uncrossing with explicit recovery of both cardinalities

Take any exact optimal k-cell path P and exact optimal (k+1)-cell path Q. Suppose an edge (a,d) of one strictly contains an edge (b,c) of the other, with a<b<c<d. Replace those edges by (a,c),(b,d) and exchange the suffixes. This produces two increasing paths, preserves their total edge count 2k+1 and vertex multiplicities, and strictly lowers their combined cost by (3).

The separate edge counts can change at this step. These are proof objects, not legal execution states; we do not quietly assume that a tail exchange preserves both capacities.

Continue removing strict nestings. This terminates because the nonnegative integer potential
\[
\Phi=\sum_{\text{edges of both paths }(a,d)}(d-a)^2
\]
decreases at a replacement by
\[
(d-a)^2+(c-b)^2-(c-a)^2-(d-b)^2
=2(b-a)(d-c)>0.
\tag{5}
\]

Between successive common vertices of the terminal two paths, exclusive vertices must alternate colors: two consecutive vertices of one color would give a strictly nested edge. Hence the two local edge counts on each such block differ by 0 or 1 in absolute value. Entire subpaths can be exchanged independently at their common block endpoints, preserving total cost.

There are an odd number of blocks with odd exclusive-vertex count, because the total edge count is odd. Orient those blocks so that their signed local count differences sum to 1. The resulting paths then have exactly k and k+1 edges. If the original pair contained a strict nesting, their combined cost would still be strictly below U_k+U_(k+1), impossible.

We have proved:

> Every pair of consecutive exact interval optima has no strictly nested edges. Within a block between successive common cuts, its exclusive cuts alternate.

The temporary cardinality changes in this comparison proof are unrelated to the execution, which is constructed separately below.

## 4. Compatibility with each actual current optimum

Fix any already chosen exact optimum P_k. Choose an exact optimum Q with k+1 cells maximizing the number of common cuts with P_k. A maximum exists among finitely many partitions. For definiteness, break ties lexicographically.

Between their successive common cuts, write p_B,q_B for the two local cell counts. Section 3 gives
\[
q_B-p_B\in\{-1,0,1\},\qquad \sum_B(q_B-p_B)=1.
\tag{6}
\]

A zero-difference block with different internal cuts is impossible. Exchanging the restrictions on just that block preserves the total cardinality of either partition. Optimality in both directions forces equal block risks; replacing Q's restriction by P_k's would add common cuts without losing any, contradicting maximal overlap.

A +1 block and a −1 block cannot both occur. Simultaneously replacing Q's restrictions on those two blocks by P_k's preserves total cardinality. The reverse replacement in P_k is also feasible; the two cost changes are opposites. Optimality forces both changes to be zero. The replacement adds at least one common cut from the −1 block and loses no existing common cut, again contradicting maximal overlap.

Therefore there is precisely one block on which the outputs differ, with one extra Q cell. If the old internal cuts in that block are a_1,…,a_c and the new cuts are b_1,…,b_(c+1), then
\[
b_1<a_1<b_2<a_2<\cdots<b_c<a_c<b_{c+1}.
\tag{7}
\]
For c=0 this is just a refinement by one split. All other cuts are shared. The union of cut sets has k+c elements inside a universe of N−1 sites, so
\[
c\le \min\{k-1,N-k-1\}.
\tag{8}
\]

This assertion holds for every fixed current optimum. It is therefore suitable for induction through one real path; it does not merely select incompatible optimal pairs at separate stages.

## 5. The legal stage, cumulative charges, and induction

Let z_j=Σ_(i≤j)m_i. Keep all common tokens fixed. In (7) either move each old token a_i left to b_i and birth b_(c+1), or move each right to b_(i+1) and birth b_1. The respective masses are
\[
L=\sum_{i=1}^{c}(z_{a_i}-z_{b_i}),\qquad
T=\sum_{i=1}^{c}(z_{b_{i+1}}-z_{a_i}).
\]
For c≥1,
\[
L+T=z_{b_{c+1}}-z_{b_1}\le\beta.
\tag{9}
\]
Choose the cheaper direction, breaking a tie to the left. The stage's charge is e_k=min{L,T}≤β/2. For c=0, e_k=0.

For left movements process tokens left to right; for right movements process right to left. Alternation in (7) makes each target vacant and strictly between its current neighboring boundaries. Each move is a legal E on the two current adjacent cells sharing that token: truly merge them, then resplit at the target with the same token. Execute the one S only after all these moves. There are exactly c nontrivial E actions, one S, and no free deletion, crossing, relabeling, or reset.

Choose a lexicographically first exact P_2 once, then apply Sections 4–5 to the actual P_k at every stage. Commit Q as P_(k+1). The permanent tokens and actual geometry carry forward; all transactions finish and their buffers are released at outputs.

The exact costs of this constructed path are
\[
M=\sum_{k=2}^{N-2}e_k,\qquad J=\sum_{k=2}^{N-2}c_k.
\tag{10}
\]
Repeated motion in different stages remains in these sums. Equations (8)–(9) give (1), since
\[
\sum_{k=2}^{N-2}\min\{k-1,N-k-1\}=D_N.
\]
For N=5, D_N/(N−3)=1=(N−3)/2; for N≥6 the same inequality follows from (N−2)^2≤2(N−3)^2. This proves (2).

## 6. Every real serving state and resource clock

All E actions in stage k→k+1 occur on k complete cells. One E's sequence of resident counts is
\[
k,\ k+1,\ k+1,\ k,\ k-1,\ k,\ k.
\]
These correspond to the pre-state, buffer creation, merged-route submission, sequential retirement of the old cells, replacement preparation, and resplit. The single final S reaches k+1 cells. Thus W≤k+1=K, within the permitted K+1 ceiling; globally W≤N−1.

For each actual E with adjacent current cells A,B and resplit children A',B', record
\[
\begin{aligned}
R(P^-)&=R(P)-r(A)-r(B)+r(A\cup B),\\
R(P')&=R(P)-r(A)-r(B)+r(A')+r(B').
\end{aligned}
\tag{11}
\]
Buffer creation still serves P. Merged routing, old-cell retirement and report preparation serve P^-. Resplit commits P'. The S serves its old state until its refinement commits. These formulas determine every serving risk from the selected source and the explicitly ordered token moves, including all repeated buffer states.

Initial P_2 uses U_2. On entering k→k+1, inherited P_k and all states in that stage immediately use original U_(k+1), including the true (k−1)-cell merge. There is no substitution of U_(k−1). The exact normalized peak of this constructed path is the maximum of these recorded ratios and the initial ratio. No constant bound on that peak is proved or assumed. Absolute serving risks are at most H(Y) by concavity.

Source access, prefix mass and class sums, exact optimum selection, overlap maximization, rejected candidates, reports, token metadata, routing and logs remain separate offline costs. Neither (1) nor a small number of E actions bounds those costs, establishes finite-precision complexity, or proves a training advantage.

## 7. A second same-path bound using the fixed factor-2 slack

There is also a source-adaptive refinement of the operation bound. Set a_0=2. Given a_s, let a_(s+1) be the first j≤N−1 with j>a_s and U_j<U_(a_s)/2, if one exists. Stop otherwise. Let L be the number of such rebuilds and put
\[
T=\sum_{s=0}^{L-1}(a_s-1).
\]
The empty sum is zero. A second complete legal path satisfies
\[
\boxed{M\le\frac{\beta}{2}(a_L-2),\qquad J\le T,\qquad S=N-3.}
\tag{12}
\]
Its outputs meet factor 2, and need not all be exact optima. The full author derivation is in AUTHOR_EPOCH.md; the essential argument follows.

For an anchor a with actual exact output P_a and next anchor b, first select a future exact P_b using the compatible exact-optimum chain of Sections 4–5. That unexecuted comparison chain certifies mass at most β(b−a)/2. The a−1 old tokens survive along it, so their final positions give an ordered injection into the cuts of P_b with total endpoint displacement no larger than that mass. A minimum-displacement ordered injection therefore has cost
\[
D(P_a,P_b)\le\beta(b-a)/2.
\tag{13}
\]
This bound is not asserted for arbitrary independently chosen endpoints.

Let V be the b−a unmatched target cuts of that minimum injection. No v∈V lies in the closed movement interval of an old token. If it did, assigning that token to v would strictly reduce its distance; sorting the resulting injection cannot increase the total absolute distance, contradicting minimality. This also shows V is disjoint from the old cut set. Consequently any subset of V can be born early and remain fixed without obstructing the eventual old-token moves.

In increasing order, insert one of these unmatched cuts at every intermediate capacity t=a+1,…,b−1. Each actual output is a refinement of P_a, with risk at most U_a≤2U_t by the first-drop definition of b. At the last stage b−1→b, move only the a−1 old anchor tokens to their injection targets, right movers from right to left then left movers from left to right, and perform the final S at the remaining unmatched cut. All early-born tokens stay fixed. Every E is legal by the preceding avoidance property and ordered targets. The final output is exactly P_b.

The epoch has mass D(P_a,P_b), at most a−1 E actions, and exactly b−a S actions. It ends with no buffer and the actual token geometry of P_b. After the final anchor, insert unused cuts with S only: every output refines that anchor and remains admissible because there is no further halving event. Summing (13) telescopes to (12).

Early S stages have W≤K. In a rebuild stage b−1→b, E acts on b−1 complete cells, so its buffer gives W≤b=K, and the final S has b cells. Every before/merge/after risk is given by (11) for its actual current adjacent cells; all those states, the inherited entry state and S states use original U_b. At other stages the corresponding original new-capacity denominator applies. Transients need not meet factor 2. The comparison chain and injection search are separately recorded offline costs, not additional uncounted model copies.

Each rebuild strictly halves anchor risk, so
\[
L\le\min\!\left\{N-3,\left\lfloor\log_2(U_2/U_{N-1})\right\rfloor\right\},
\qquad T\le(N-3)L.
\tag{14}
\]
This entropy ratio has no source-independent bound established here. Thus (14) does not turn (12) into a universal constant-mass/linear-E theorem.

Choosing the whole exact-optimum construction when D_N≤T and the whole epoch construction otherwise yields one path with
\[
M\le\frac{\beta}{2}(N-3),\qquad J\le\min\{D_N,T\}.
\tag{15}
\]
Both candidate paths independently satisfy the common mass ceiling; selecting one complete path is legitimate. There is no mixing of incompatible low-mass and low-operation witnesses. If no anchor rebuild occurs, (12) gives M=J=0.

## 8. What remains unresolved

The new structural theorem controls each stage's mass by β/2 but does not make the sum constant. It controls the number of moved tokens by min{k−1,N−k−1}, whose sum is still quadratic. No proof here makes the active blocks' masses summable independently of N or their token counts sum to O(N).

A factor-2 path might improve on exact optima, but replacing the exact-optimality hypotheses in the exchange proof by approximate optimality is not justified. Conversely, no N-growing actual Shannon family has been found whose full-path Θ diverges.

The lower-source author records carefully certified failures of two amplification routes: cloning the heavy final atom of the R3 source, and placing the asymptotic R3 gadget in a fixed proper affine posterior subinterval. Those are anti-amplification evidence, not a new lower endpoint. They do not rule out more general N-dependent constructions.

The batch therefore delivers an explicitly N-dependent joint partial bound and retains the frozen main question as open. It does not recycle R3's B/A divergence as an absolute-resource result, alter the factor 2, or open a new batch. External originality and the project's wider quality/scale/total-cost obligations are not certified.
