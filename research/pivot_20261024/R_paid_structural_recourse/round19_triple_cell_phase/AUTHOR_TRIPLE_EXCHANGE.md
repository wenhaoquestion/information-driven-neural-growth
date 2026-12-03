# R19 author: bounded-cell compatibility and an actual submodular chain batch

P09-R19-TRIPLE-CELL-PHASE. Author derivation, not a formal independent review.

**Main result.** Fix an actual exact old optimum P with a cells, every cell containing at most three original atoms. If an exact b-cell optimum of this kind exists, b>a, then there is such an exact target Q and one real a-to-b batch with the following properties:

1. It performs exactly b-a stages, each with genuine E actions followed by exactly one S.
2. For every j=0,...,b-a, its completed output has original TOTAL risk at most
   \[
   (1-j/(b-a))U_a+(j/(b-a))U_b.
   \tag{X1}
   \]
3. Its actual cumulative crossed original mass is at most 1/2.
4. Its initial state is the given P with its actual token identities; its final state is the selected exact Q. It has no resets, replacement tokens, or uncharged comparison execution.

The new mechanism is a decomposition into alternating cut chains and a submodular function of the set of processed chains. Unlike a matching deletion component, two neighboring chains can meet in one original triple. The exact three-atom interaction has the sign needed for greedy current gains. Only actual risks from one original source are used.

The proof below includes the bounded-cell versions of the local convexity and fixed-current compatibility arguments. These versions are needed to keep the chosen target inside the source premise. The accepted unbounded arguments in R5 AUTHOR_STRUCTURE.md and R6 AUTHOR_GEOMETRY.md supplied the starting method; the bounded versions and the actual chain batching are proved here.

## 1. Original interval risks and strict Monge inequality

Write
\[
c(u,v)=\frac{v-u}{N}h\left(\frac1{v-u}\sum_{u<i\le v}x_i\right),
\qquad 0\le u<v\le N.
\]
Every risk below uses these original masses, without local renormalization. Strictly ordered interior posteriors give, for u<s<t<v,
\[
c(u,v)+c(s,t)>c(u,t)+c(s,v).
\tag{X2}
\]

Here is a direct proof. Let X=(u,s], Y=(s,t], Z=(t,v], with original masses A,B,C and means x<y<z. For 0<=r,tau<=1 set
\[
\Phi(r,\tau)=(B+rA+\tau C)
h\left(\frac{By+rAx+\tau Cz}{B+rA+\tau C}\right).
\]
If m is the displayed mean and T=B+rA+tau C, then
\[
\frac{\partial^2\Phi}{\partial r\,\partial\tau}
=\frac{AC}{T}h''(m)(x-m)(z-m)>0.
\tag{X3}
\]
Indeed h''(m)<0, x<m<z, and B>0. Integrating this strictly positive mixed derivative on the unit square yields exactly (X2). This is an analytic identity, not numerical quadrature.

## 2. Local optima with the three-atom cap remain discretely convex

For an interval I=(l,r] of n atoms, define
\[
W_I(j)=\min\left\{\sum c(t_{i-1},t_i):
l=t_0<\cdots<t_j=r,\quad 1\le t_i-t_{i-1}\le3\right\}.
\tag{X4}
\]
Its feasible integer domain is ceil(n/3)<=j<=n. Feasibility follows by composing n into j positive parts at most three. All minima are attained.

For every j whose two neighbors are in this domain,
\[
2W_I(j)\le W_I(j-1)+W_I(j+1).
\tag{X5}
\]
To prove this, take minimum paths with j-1 and j+1 edges. Whenever one path has an edge (u,v) strictly containing an edge (s,t) of the other, replace the pair by (u,t),(s,v), exchanging the two suffixes. The total cost strictly decreases by (X2). Both new edges are shorter than the old containing edge, so both still have at most three atoms. All untouched edges retain their lengths. Thus the comparison paths remain inside the capped class.

The sum of squared integer edge lengths strictly decreases: its decrease at this replacement is
\[
2(s-u)(v-t)>0.
\]
Consequently this uncrossing terminates. Vertex multiplicities across the pair of paths are preserved. A vertex common to both remains common, because a strictly increasing path cannot contain two copies of it.

At termination, between consecutive common vertices the exclusive vertices of the two paths alternate colors. Otherwise an edge between two consecutive same-color exclusive vertices would be strictly nested in an edge of the other path. Their edge counts on each such block therefore differ by at most one. Since the combined count is 2j, there are an even number of blocks with an odd count difference. Exchange entire block subpaths, orienting half of these odd blocks each way. The resulting paths both have j edges, preserve the three-atom cap, and have no greater combined cost than the original pair. This proves (X5).

Thus the local gains
\[
g_I(j)=W_I(j-1)-W_I(j)
\tag{X6}
\]
are nonincreasing wherever defined. No assertion is made outside the feasible domain. All counts used in subsequent comparisons are either between two known feasible counts or are realized by explicit capped paths.

## 3. A capped exact target compatible with the fixed actual old optimum

Let P be the fixed actual exact a-cell optimum, with cells of at most three atoms. Among exact b-cell optima with the same cap, choose Q maximizing the number of common internal cuts with P. The class is nonempty by hypothesis. Include 0,N among their common cuts and let B run over the intervals between consecutive common cuts. Write p_B,q_B for their local cell counts.

Each restriction realizes W_B at its own count. Otherwise a better capped local partition would improve the original unrestricted global optimum at the same total cell count.

**Claim.** Every block satisfies q_B>=p_B. If q_B=p_B, their restrictions coincide, and hence p_B=q_B=1.

Suppose first that q_B<p_B. There is a surplus block C with q_C>p_C because b>a. Optimality of P, applied to the comparison which removes one cell from B and adds one to C, gives
\[
g_B(p_B)\ge g_C(p_C+1).
\tag{X7}
\]
Optimality of Q gives, by the reverse transfer,
\[
g_C(q_C)\ge g_B(q_B+1).
\tag{X8}
\]
All four arguments lie between the original local counts in their respective intervals. In particular they are within the feasible capped domains. Discrete convexity gives
\[
g_B(q_B+1)\ge g_B(p_B)
\ge g_C(p_C+1)\ge g_C(q_C)
\ge g_B(q_B+1).
\tag{X9}
\]
Every inequality is equality. Transferring one Q cell from C to B therefore preserves exact global optimality and the cap.

Keep P and the original common-endpoint blocks fixed. Continue such zero-cost transfers into B until its Q count equals p_B, taking cells only from blocks whose current Q count exceeds its P count. There is sufficient surplus because its excess over the remaining deficit stays b-a>0. At each step the same optimality and convexity argument applies, and all local counts remain between the current feasible endpoints. No old common cut is lost.

At equality replace the local Q partition on B by the actual local P partition. This preserves the risk and cell count and adds at least one common internal P cut: the initial deficit implies p_B>=2. The old common cuts were all retained. This contradicts maximum overlap.

If p_B=q_B, replacing Q's local restriction by P's likewise preserves its optimum and cap. Any difference would add a common cut, again a contradiction. Since B has no common internal cut, identical restrictions have one cell. This proves the claim.

Thus every changed block has d_B=q_B-p_B>0 and
\[
\sum_{\text{changed }B}d_B=b-a.
\tag{X10}
\]
This entire selection is a mathematical endpoint choice. It does not execute a transfer, move P, or grant an uncharged model copy.

## 4. Geometry of a changed block inside the capped class

Fix a changed block B=(l,r]. Write the two exact capped local paths as
\[
l=v_0<v_1<\cdots<v_p=r,\qquad
l=w_0<w_1<\cdots<w_q=r,\qquad d=q-p>0.
\]
They have no common internal cuts. In the spatial word of exclusive cuts write P for each v_i and Q for each w_j. The prefix walk adds one for Q and subtracts one for P; it starts at zero and ends at d.

A QQ or PP pair of consecutive letters is a defect. Its center height is the walk height after the first letter. For a QQ defect, it has the form
\[
v_i<w_j<w_{j+1}<v_{i+1},\qquad h=j-i.
\]
For a PP defect it has the form
\[
w_j<v_i<v_{i+1}<w_{j+1},\qquad h=j-i.
\]
Uncross the two nested edges and exchange suffixes. The resulting two paths have counts q-h and p+h; their combined cost is strictly smaller. Their new edges remain at most three atoms because each is shorter than the old containing edge.

If h<=0 or h>=d, the unordered new counts are {p-t,q+t} for some t>=0. These counts are feasible because the construction realizes capped paths. Convexity of W_B on its feasible interval implies
\[
W_B(p-t)+W_B(q+t)\ge W_B(p)+W_B(q),
\]
contradicting the strict reduction. Therefore every defect has
\[
0<h<d.
\tag{X11}
\]

There also cannot be a QQ defect followed by a PP defect at the same center height. Suppose the first uses i,j above and the later PP has
\[
w_\ell<v_k<v_{k+1}<w_{\ell+1},\qquad
j-i=\ell-k.
\]
Because the defects are spatially ordered, k>=i+1 and ell>=j+1, so the two affected edges in each original path are distinct, although they can be adjacent.

Uncross both pairs simultaneously. The first new path follows P through v_i, crosses to w_{j+1}, follows Q to w_ell, crosses to v_{k+1}, and follows the P suffix. Its count is
\[
i+1+(\ell-j-1)+1+(p-k-1)
=p+(\ell-k)-(j-i)=p.
\]
The complementary path has count
\[
j+1+(k-i-1)+1+(q-\ell-1)=q.
\]
Zero-edge middle segments are allowed in these formulas. All new edges point right, are shorter than their old containing edges, and satisfy the three-atom cap. Both uncrossings strictly reduce total risk. The two new paths still have counts p,q, contradicting their exact local minima.

Now suppose a PP defect exists at center height h. By (X11), 1<=h<=d-1. Before that pair the walk is at h+1. Consider its first arrival at h+1 and the last visit to h-1 before that arrival. The two subsequent steps must be QQ: the first goes to h, and a following P would revisit h-1. This is an earlier QQ defect with the same center height h, which was just ruled out. Thus there is no PP.

If the word began P, reaching -1 before its eventual positive endpoint would force a QQ defect at center zero, by the same last-visit argument. If it ended P, the preceding height d+1 would force a QQ defect at center d. Both contradict (X11). We have proved:

**The changed-block word begins Q, ends Q, and has no PP.**

It also has no QQQ: three consecutive Q cuts would lie strictly inside one old P cell, which would then contain at least four atoms. This is the decisive use of the old three-atom cap in the next step.

## 5. Alternating tasks and all mixed subsets

Split every changed-block word between the two letters of each QQ defect. Each resulting chain is
\[
q_0<p_1<q_1<\cdots<p_r<q_r,
\tag{X12}
\]
with r>=0. It contains one more Q than P. There are exactly d_B chains in the block and exactly d=b-a chains globally. A chain with r=0 is a single Q cut. An interior chain cannot have r=0, since that would give QQQ; such zero-P chains are possible at block ends.

Associate one task with each chain. For a subset S of tasks define a mixed partition P(S) by retaining all common cuts, taking all Q cuts in chains belonging to S, and all P cuts in chains outside S. These are distinct ordered integer gaps. It is therefore a genuine partition, with exactly a+|S| cells. In particular P(empty)=P and P(all)=Q.

The mixed partitions are merely the possible completed states at this point; Section 7 gives a real operation route for any order of tasks. No simultaneous copies or free replacements are required.

## 6. Exact triple interfaces make the gain submodular

For two neighboring chains in a block, their adjacent Q cuts q_L,q_R form the QQ defect between them. They lie inside the same old P cell. Since that cell has at most three atoms, it has exactly three and
\[
u<q_L=u+1<q_R=u+2<v=u+3.
\tag{X13}
\]
Here u,v are its old cell boundaries. Boundary u is the last P cut of the left chain, unless that chain has no P cut at the block's left end, in which case u is the fixed block endpoint. Boundary v is analogous on the right.

Let z_L,z_R indicate whether these two tasks have been processed. The cell spanning their interface has left boundary u or q_L according as z_L=0 or 1, and right boundary v or q_R according as z_R=0 or 1. Its four risks are exactly
\[
\begin{array}{c|cc}
 &z_R=0&z_R=1\\ \hline
z_L=0&c(u,v)&c(u,q_R)\\
z_L=1&c(q_L,v)&c(q_L,q_R).
\end{array}
\tag{X14}
\]
All are actual original interval risks.

Other cells depend on only one task. More explicitly, in an interior chain its unprocessed core consists of the old cells between its first and last P cuts; its processed core consists of the target cells between q_0 and q_r. At a block end the fixed block endpoint supplies that side of the core. An empty core contributes zero. The interface cells (X14), these cores, and unchanged common blocks partition the complete risk without overlap. No interface couples nonneighboring chains.

Hence R(S)=R(P(S)) is the sum of unary terms and neighboring two-variable terms. The mixed second difference of each latter term is
\[
\eta=c(u,v)+c(q_L,q_R)-c(u,q_R)-c(q_L,v)>0
\tag{X15}
\]
by (X2). The values q_L,q_R are adjacent gaps, but the inequality is the true triple-plus-middle versus two-overlapping-pairs inequality; no independent edge-cost model was introduced.

Consequently R(S) is supermodular, and
\[
G(S)=R(P)-R(P(S))
\tag{X16}
\]
is submodular. In particular, for S contained in T and e outside T,
\[
G(S\cup\{e\})-G(S)\ge G(T\cup\{e\})-G(T).
\tag{X17}
\]

Process at each stage a remaining task with greatest current gain
\[
G(S\cup\{e\})-G(S).
\]
No positivity of an individual task gain is required. Let C=G(all)=U_a-U_b. By adding the remaining tasks in any comparison order and applying (X17),
\[
\sum_{e\notin S}\bigl(G(S\cup\{e\})-G(S)\bigr)
\ge C-G(S).
\tag{X18}
\]
If |S|=j, the chosen task thus gains at least (C-G(S))/(d-j). Induction gives
\[
G(S)\ge jC/d.
\tag{X19}
\]
Indeed the next gain bound transforms the lower bound jC/d into at least (j+1)C/d; its coefficient on the old G is (d-j-1)/(d-j)>=0. The final step has coefficient zero and reaches the exact endpoint. Equation (X19) is precisely the chord-risk bound (X1).

This is a greedy selection of the actual tasks being executed. It is not an optimization of a certificate for an unrelated fixed history.

## 7. Legal one-stage execution and actual batch mass

At the time task (X12) is chosen, none of its old P tokens has yet moved in this batch and none of its Q cuts has been inserted. Tasks in neighboring chains may have been processed, but all their current boundary positions remain strictly outside [q_0,q_r]. Thus the following two routes are both legal, for any task order.

**Left route.** For i=1,...,r, move the same old token p_i to q_{i-1} by a genuine adjacent E, in increasing order of i. Each destination lies strictly between the current neighboring tokens. Then perform the stage's one S at q_r.

**Right route.** For i=r,...,1, move token p_i to q_i by a genuine adjacent E, in decreasing order of i. Then perform the stage's one S at q_0.

The other current cuts remain fixed. Each E acts only on the two cells adjacent to its old token and uses the merged union of those two cells; it cannot cross an exterior neighboring token. After the stated moves the final S gap is strictly inside its current cell. A zero-P chain uses S alone. Both routes finish at exactly P(S union {task}), independent of the chosen direction.

The route charges are
\[
L=\frac1N\sum_{i=1}^r(p_i-q_{i-1}),\qquad
R=\frac1N\sum_{i=1}^r(q_i-p_i).
\]
They satisfy
\[
L+R=\frac{q_r-q_0}{N}.
\tag{X20}
\]
Choose the cheaper route for each task; this does not change its mixed endpoint or current risk gain. Chain spans [q_0,q_r] are mutually disjoint in spatial order, separated at QQ defects, and different common-cut blocks are disjoint. Thus
\[
M_{\rm batch}
\le \frac1{2N}\sum_{\rm tasks}(q_r-q_0)
\le\frac12.
\tag{X21}
\]
Every old moved token is charged for its complete crossed original interval. Each old token moves at most once in this batch, but a token moved again in a later batch is charged again. This is an actual sum of E costs, not an endpoint distance used in place of an unexecuted route.

All E actions occur before the one S of their stage. If the stage's new capacity is K, there are q=K-1 completed cells before each E. The prescribed true buffer transaction has resident counts
\[
q,\ q+1,\ q+1,\ q,\ q-1,\ q,\ q,
\]
then S reaches K. Hence the witness uses at most K resident cells, inside the unchanged allowance K+1.

For each E on neighboring cells A,B and resulting A',B', record the actual old risk R, merged risk
\[
R^-=R-r(A)-r(B)+r(A\cup B),
\]
and resplit risk
\[
R'=R-r(A)-r(B)+r(A')+r(B').
\]
Buffer creation serves the old state; merge commitment, releases and report preparation serve the true merged state; final resplit serves the new state. S serves its old state until refinement commits. All stage entries and transient states use the original new-stage U_K denominator, regardless of their temporary number of cells. No additional transient quality ceiling or J constraint is imposed.

## 8. Use in a shared-endpoint approximation schedule

For any fixed actual exact small-cell anchor P at a, apply the construction to the desired next capacity b and retain its selected Q as the next actual anchor. It still has cells of at most three atoms, so the same theorem can be applied again from that very Q. Original global optimality is preserved at every anchor.

If the original optimum curve on a chosen integer interval [a,b] obeys
\[
(1-j/(b-a))U_a+(j/(b-a))U_b-U_{a+j}
\le\delta
\]
for every j, this batch gives R(P_{a+j})<=U_{a+j}+delta. In particular delta=epsilon H0 gives original (1+epsilon) quality, since U_k>=H0. The endpoint is exact, so an error allowance does not accumulate across batches.

This note proves the new endpoint-compatible batch, not by itself the number of required batches. The companion entropy/convex-chord schedule is needed for the complete quarter-power tail theorem. Its use must retain the actual endpoints just described, not select incompatible paths separately.

For N=5,6 and k0=2 there is no paid prefix: the initial exact capped P2 is the permitted one free state. For larger N an actual exact prefix must be supplied and paid separately before this batch construction begins. No free k0 initialization is asserted here.

## 9. Failure boundary, provenance and resources

The direct R18 symmetric-difference argument does not apply: a common-cut component between a triple tiling and another fine tiling can have many more fine cells. Treating that component as one unit-cardinality deletion path is false as a combinatorial assertion. Merely switching its entire geometry would skip required capacities. The present proof instead separates its QQ defects into one-capacity tasks, retains their shared-triple interactions, and uses current submodular gains. Sorting static endpoint gains would not replace (X18).

The bounded compatibility proof must use W_I only on its feasible capped domain. Unbounded compatibility alone would not certify a capped target, and an arbitrary exact target can have unfavorable common-cut deficits. Maximum overlap is selected within capped exact optima, with all old P geometry held fixed.

Read-only sources: the five R19 frozen inputs; R5 round5_anchor_mass/AUTHOR_STRUCTURE.md and R6 round6_single_halving_jump/AUTHOR_GEOMETRY.md in this research tree. The two old author files were read in full for their exact convexity/compatibility methods; their old claims are not re-reviewed or changed. The root and companion authors exchanged derivations, so this note is not an independent formal review.

Live research/continuous_20261012/STOP.json was absent at intake and immediately before first write. Only this current-round author file is written. No M69 material or global controls were read or altered. Scientific numerical/source-instance/candidate evaluations, enumeration, parameter scans, simulations, training, external searches, installations, payments and uploads are all zero. Source access, exact optimum and maximum-overlap selection, rejected candidates, current-gain evaluation, comparison precision, sorting, route choice, refitting, risk reports, token records, routing writes, logs and storage remain separate costs.

This actual first-written author file is to be archived before any later edit. No formal review has been started by this author.
