# R5 structural author: arbitrary-capacity compatibility and halving localization

P09-R5-ANCHOR-MASS-AMORTIZATION · 2026-10-27 · author analysis only.

**Status: new structural partial results; the absolute-constant question for C_anchor remains open.** No universal sublinear bound for the sum of anchor injections is proved here. The note proves (i) convexity of every local interval optimum value sequence and a fixed-current-optimum compatibility theorem across arbitrary capacity gaps, and (ii) strong mass localization at an adjacent strict risk-halving anchor. A matching obstruction gives a weaker localization statement for arbitrary anchor gaps. These are source statements for the original Shannon TOTAL objective, not claims about abstract cut masks.

Read: this round's frozen QUESTION.md and OPERATION_PROTOCOL.md; R4 THEORY.md, AUTHOR_EPOCH.md, AUTHOR_LOWER.md, AUTHOR_UPPER.md, and COORDINATOR_ACCEPTANCE.md; the standing collaboration protocol. The live STOP.json was absent at intake and immediately before the write. This author writes only this file, starts no formal independent review, sends no user-chat messages, and launches no numerical work or additional agents. Scientific numerical evaluations, scans, simulations, training, external searches, installations, and uploads: all zero.

## 1. Notation and accepted tools

Keep the original atoms, positive masses, strictly increasing interior posteriors, risks, and unrestricted minima U_k. For an interval I=(l,r] of n=r-l atoms, let

\[
V_I(j)=\min\{R_I(P):P\text{ is an exact }j\text{-cell interval partition of }I\},
\quad 1\le j\le n.
\tag{S1}
\]

The risk R_I is the sum of the original, unnormalized cell risks on I. Local masses are not silently renormalized in any global comparison. All local minima are attained because there are finitely many partitions. Localizing a global exact optimum at its own common-cut block gives a local exact optimum at that block's cell count: otherwise replacing that restriction would improve the global partition at the same total count.

Use the accepted strict interval inequality, for l<=a<b<c<d<=r,

\[
c(a,d)+c(b,c)>c(a,c)+c(b,d),\qquad c(u,v)=r((u,v]).
\tag{S2}
\]

We also use the accepted fixed-current-optimum one-block compatibility theorem at successive capacities, its legal ordered-token realization, and the R4 minimum-injection early-birth avoidance lemma. Their proofs are not re-reviewed here. Their structural proofs apply to a subinterval with its original positive masses, including subintervals with fewer than five atoms: the finite path argument has no N>=5 step. Equivalently one can normalize the local masses, apply that same proof, and multiply every local cost back by the interval mass.

## 2. Every local optimal value sequence is discretely convex

**Lemma 1.** For every interval I and 2<=j<=n-1,

\[
2V_I(j)\le V_I(j-1)+V_I(j+1).
\tag{S3}
\]

Consequently the marginal gains

\[
g_I(j)=V_I(j-1)-V_I(j),\qquad 2\le j\le n,
\tag{S4}
\]

are nonincreasing in j. Only non-strict convexity is asserted.

**Proof.** Take optimal local paths with j-1 and j+1 edges. If edges (a,d) and (b,c) of the two paths satisfy a<b<c<d, replace them by (a,c),(b,d), reconnecting the two suffixes. The combined risk decreases by (S2), the combined edge count 2j is preserved, and the separate edge counts are allowed to change in this comparison argument.

Repeat until no strict nesting remains. Termination follows from the same finite integer potential as in R4:

\[
\Phi=\sum_{\text{edges }(u,v)\text{ in both paths}}(v-u)^2,
\]

whose decrease at the displayed replacement is 2(b-a)(d-c)>0. Every original vertex multiplicity is preserved. In particular, every vertex occurring on both paths continues to occur on both paths.

At termination, between successive common vertices, the exclusive vertices alternate colors. Otherwise two consecutive exclusive vertices of one path determine an edge strictly nested inside an edge of the other. Thus the two local edge counts on each block differ by 0 or 1 in absolute value.

The number of blocks having odd exclusive-vertex count is even, because the combined edge count is 2j. Exchange complete subpaths independently at common vertices and orient half of those odd blocks each way. The total edge-count difference becomes zero. Hence the final two paths each have exactly j edges, and their combined cost is no greater than the starting cost V_I(j-1)+V_I(j+1). Each final path costs at least V_I(j), proving (S3). This proof uses only mathematical comparison paths, not proposed physical execution states. ∎

This is an additional consequence of strict interval Monge structure. It was not necessary to the accepted adjacent-capacity mass bound.

## 3. Fixed-P compatibility across an arbitrary capacity gap

Fix any exact P∈O_a, and any b>a. Among exact Q∈O_b choose one maximizing its number of common internal cuts with P. Include 0,N among the common endpoints and decompose the source into the intervals B between consecutive common endpoints. Write p_B and q_B for the cell counts of the restrictions of P and Q on B.

**Theorem 2.** Every such maximum-overlap Q satisfies

\[
q_B\ge p_B\quad\text{on every common-endpoint block }B.
\tag{S5}
\]

Moreover, if q_B=p_B, the restrictions are identical. Since B is bounded by consecutive common cuts, this means p_B=q_B=1. Every changed block therefore has

\[
d_B=q_B-p_B\ge1,\qquad
\sum_{B\text{ changed}}d_B=b-a.
\tag{S6}
\]

In particular at most b-a disjoint common-endpoint blocks change. This holds for each fixed actual P, not merely for a favorable independently selected pair.

**Proof of no deficit block.** On every B, both restrictions are local optima at their respective counts. Put V_B=V_I and g_B=g_I from Section 2. Suppose that q_B<p_B for some B. Since the total count of Q exceeds that of P, there is a surplus block C with q_C>p_C.

Remove one cell from B and add one to C in the P allocation, using local optima at the new counts. Global optimality of P gives

\[
g_B(p_B)\ge g_C(p_C+1).
\tag{S7}
\]

Conversely add one cell to B and remove one from C in the Q allocation. Global optimality of Q gives

\[
g_C(q_C)\ge g_B(q_B+1).
\tag{S8}
\]

All counts used here are valid: p_B>=2 and q_C>=2, while q_B+1<=p_B and p_C+1<=q_C. By Lemma 1,

\[
\begin{split}
g_B(q_B+1)&\ge g_B(p_B)
\ge g_C(p_C+1)\\
&\ge g_C(q_C)
\ge g_B(q_B+1).
\end{split}
\tag{S9}
\]

Thus all four gains are equal. The transfer of one Q cell from C to B costs exactly zero. Execute this only as a local-partition comparison, retaining every original common endpoint and using exact local optima in the altered blocks. The resulting global partition is still in O_b.

Keep P and the original common-endpoint blocks fixed. Repeat the zero-cost transfer into B while its current Q count is below p_B, taking cells only from blocks whose current Q count exceeds their P count. Enough surplus remains: total surplus minus total deficit is always b-a>0. At every step the current Q remains globally optimal, so (S7)-(S9) apply anew. After finitely many transfers, the count in B equals p_B.

Now replace the restriction in B by **the actual restriction of P on B**. This is allowed at the same local optimum value V_B(p_B). All original common cuts are retained throughout. Because q_B<p_B initially, p_B>=2, and at least one internal P cut in B was absent from the original Q. Restoring the actual P restriction adds this cut, without losing any old common cut. This yields an exact b-cell optimum with strictly larger overlap than the originally chosen Q, a contradiction. This last geometric restoration, beyond equality of count-allocation objectives, is essential.

**Proof for equality blocks.** If p_B=q_B, their restrictions have the same local optimal value. Replace Q's restriction by P's restriction on B. If they differed, at least one internal P cut would become common and no previous common cut would be lost. Maximum overlap forbids this. Since the endpoints of B are consecutive common cuts, identical restrictions can have no internal cuts, so p_B=q_B=1. Summing q_B-p_B now proves (S6). ∎

The same argument works with an additional prescribed set F of common cuts: if at least one exact b-cell optimum contains F⊆P_cut, maximize overlap only within that nonempty class. Every comparison above preserves the original common endpoints, hence preserves F. No feasibility of arbitrary prescribed barriers is asserted.

## 4. A compatible local certificate for the anchor injection

Theorem 2 can be strengthened by choosing the endpoint within each changed block, without changing its assigned count. This gives a localized certificate, although not a new worst-case asymptotic bound.

For B=(l,r], define

\[
\beta_B=\sum_{l+1<i<r}m_i,
\tag{S10}
\]

with an empty sum equal to zero. Thus β_B is the block mass minus the masses of its two extreme atoms when it has at least two atoms. Let A be the changed blocks with p_B>=2; a changed block with p_B=1 contains no old internal token and has zero internal injection cost.

**Corollary 3.** For every fixed P∈O_a there exists a maximum-overlap exact Q∈O_b satisfying Theorem 2 and

\[
\boxed{D(P,Q)\le\frac12\sum_{B\in A}d_B\beta_B.}
\tag{S11}
\]

Within each changed block one may also require, at every cut coordinate t in that block,

\[
0\le F_{Q,B}(t)-F_{P,B}(t)\le d_B,
\tag{S12}
\]

where F counts internal cuts up to t.

**Proof.** Start with the maximum-overlap Q of Theorem 2. In a changed block B, start from its actual P restriction and select a local compatible exact-optimum chain from p_B to q_B using the accepted adjacent theorem. Each step changes one alternating block; its fine-minus-coarse prefix cut count is either 0 or 1. Telescoping gives (S12) for the endpoint.

Replace Q's restriction on B by that endpoint. The endpoint has the same q_B cells and local risk V_B(q_B), so global risk and count are unchanged. Every original common endpoint is retained. If this replacement introduced any additional common internal P cut, it would contradict maximum overlap. Therefore after doing this in every changed block, the resulting Q is still maximum-overlap, with the same common-block decomposition and the same p_B,q_B.

For p_B>=2, the unexecuted local comparison chain has cumulative mass at most d_B β_B/2 by R4. Following just its p_B-1 original internal tokens gives an ordered endpoint injection whose displacement sum is no greater than this comparison-chain charge. The minimum internal injection is no more expensive. For p_B=1 there is no old internal cut, so its cost is zero. Fix all common boundary tokens and combine the internal injections in order; this is an admissible global ordered injection. The global minimum D(P,Q) is no greater, proving (S11). ∎

This comparison chain is not being executed or granted a free copy of the model. It certifies only existence of an endpoint injection; the R4 delayed construction is the actual execution when the resulting anchors are used.

For example, if every changed block has d_B=1, the certificate becomes

\[
D(P,Q)\le\frac12\sum_{B\in A}\beta_B\le\frac\beta2,
\tag{S13}
\]

even when b-a is large. In general a single changed block can have d_B=b-a, and (S11) then recovers only the old linear-in-gap ceiling. No universal distribution of the d_B over the blocks is proved.

**Shared anchors.** Choose an initial P_2 once. At each fixed anchor a_s, apply Corollary 3 with this actual P_(a_s) and b=a_(s+1), and retain its resulting Q as the actual P_(a_(s+1)). Induction yields one shared anchor list and the valid bound

\[
C_{\rm anchor}(\mu)
\le\sum_{s<L}D(P_{a_s},P_{a_{s+1}})
\le\frac12\sum_{s<L}\sum_{B\in A_s}d_{s,B}\beta_B.
\tag{S14}
\]

The same middle anchor is used on both sides of its index. This is not a sum of independently minimized endpoint pairs. The sums in (S14) are not proved uniformly bounded or sublinear in N.

## 5. Supporting invariant: singleton cells can persist

The accepted adjacent compatibility construction preserves every singleton cell of its fixed old optimum. In its one changed block, the new cuts and old internal cuts strictly alternate, beginning and ending with new cuts. If a singleton's two boundaries were both internal old cuts, a new cut would have to lie strictly between the two consecutive integer sites defining the singleton. If just one boundary were internal and the other were a common block endpoint, the first or last new cut would again have to lie strictly between those consecutive sites. Both are impossible. Endpoint singleton cells have the same argument using the fixed endpoint 0 or N.

Therefore a complete compatible exact-optimum chain starting from P preserves all its singleton cells, and an exact finer optimum with these boundaries exists at every later capacity. In Theorem 2 one may consequently require all current singleton boundaries in the feasible set F described after the proof. Local comparisons then preserve them. Applying this choice at successive anchors yields shared exact anchors in which an already isolated atom never loses its singleton output cell.

This is an output-geometry invariant. It does not bound how often a nonsingleton atom is crossed before isolation, and it is not by itself a mass amortization theorem. No free preservation of arbitrary nonsingleton cells is inferred.

## 6. Adjacent strict-halving anchors force rapid mass contraction

This section requires **b=a+1** and U_b<U_a/2. In particular it applies when two consecutive frozen anchors happen to be consecutive capacities. It does not apply unchanged to a larger anchor gap.

Take any exact Q∈O_b, with its b consecutive cells numbered left to right. Write

\[
w_j=m(Q_j),\quad q_j=\bar x(Q_j),\quad
e_j=w_jh(q_j),\quad \alpha_j=e_j/U_b.
\tag{S15}
\]

All w_j,e_j,α_j are positive; the q_j are strictly increasing; Σw_j=Σα_j=1. The w_j are masses of entire Q cells, not the original atom masses m_i.

Let Δ_j be the true entropy increase from merging Q_j and Q_(j+1), with all other cells fixed. This gives an a-cell partition, so

\[
U_b+\Delta_j\ge U_a>2U_b,
\qquad \Delta_j>U_b.
\tag{S16}
\]

**Lemma 4 (directional ratio).** If q_j<q_(j+1)<=1/2, then

\[
\frac{w_{j+1}}{w_j}
<\frac{\alpha_{j+1}}{1+\alpha_j}.
\tag{S17}
\]

If 1/2<=q_j<q_(j+1), then

\[
\frac{w_j}{w_{j+1}}
<\frac{\alpha_j}{1+\alpha_{j+1}}.
\tag{S18}
\]

**Proof.** In the left-half case, the merged mean is at most q_(j+1)<=1/2 and h is increasing there. Hence

\[
\begin{split}
\Delta_j
&\le(w_j+w_{j+1})h(q_{j+1})-e_j-e_{j+1}\\
&=\frac{w_j}{w_{j+1}}e_{j+1}-e_j.
\end{split}
\tag{S19}
\]

Combining with Δ_j>U_b and dividing by U_b gives (S17). In the right-half case the merged mean is at least q_j>=1/2 and h is decreasing there. Thus

\[
\Delta_j\le\frac{w_{j+1}}{w_j}e_j-e_{j+1},
\tag{S20}
\]

which gives (S18). ∎

In particular the Q-cell masses strictly decrease while moving right within the left half of the posterior line, and strictly decrease while moving left within the right half. The ratio inequalities are stronger than this monotonicity.

**Corollary 5 (same-half run).** Along r>=1 consecutive edges lying in one posterior half, the mass contracts toward the center by a factor strictly smaller than r^(-r).

For example if q_i<...<q_(i+r)<=1/2, multiplying (S17) gives

\[
\frac{w_{i+r}}{w_i}
<\prod_{t=i}^{i+r-1}\frac{\alpha_{t+1}}{1+\alpha_t}
\le\prod_{t=i+1}^{i+r}\alpha_t
\le r^{-r}.
\tag{S21}
\]

The last inequality is AM–GM and Σα=1. The right-half proof reverses the indices and uses (S18).

**Corollary 6 (mass beyond the outer cells).** For an integer r>=2, delete the first r and last r Q cells, interpreting the remaining set as empty if 2r>=b. The mass of the remaining cells obeys

\[
\sum_{r<j\le b-r}w_j
\le (w_1+w_b)\sum_{t=r}^{\infty}t^{-t}
\le 2(w_1+w_b)r^{-r}
\le 2r^{-r}.
\tag{S22}
\]

**Proof.** Let ℓ be the number of Q reports at most 1/2. For 2<=j<=ℓ, apply (S21) to the run starting at the first cell:

\[
w_j<w_1(j-1)^{-(j-1)}.
\]

For ℓ<j<=b-1, its right-half version gives

\[
w_j<w_b(b-j)^{-(b-j)}.
\]

These inequalities also cover the cases ℓ=0 or ℓ=b by using only the applicable side. In the retained index range, the exponent on either applicable side is at least r. Summing proves the first inequality of (S22). With f_t=t^(-t),

\[
\frac{f_{t+1}}{f_t}
=\frac{1}{t+1}\left(\frac{t}{t+1}\right)^t
\le\frac12\qquad(t\ge1).
\]

Therefore the tail sum is at most 2f_r. Finally w_1+w_b<=1. ∎

This is a statement about every exact fine optimum at an adjacent strict-halving anchor, so it survives all optimal ties. It does not depend on selecting a particular bad or good matching.

## 7. A weaker, arbitrary-gap anchor obstruction

Let a<b be any two frozen consecutive anchors and d=b-a. The next claim only uses U_b<U_a/2, so it also holds for any capacities with this strict inequality. For Q∈O_b retain the notation (S15) and merge penalties Δ_j.

**Lemma 7.** For every set E of d pairwise cell-disjoint adjacent pairs of Q cells,

\[
\sum_{j\in E}\Delta_j\ge U_a-U_b>U_b.
\tag{S23}
\]

Such a set may not exist when d is large, in which case the assertion about it is vacuous. If it exists, merging its d disjoint pairs gives exactly a cells. Their risk increments add because their affected cells are disjoint. Comparing to the original U_a proves the claim.

Call an adjacency cheap if Δ_j<=U_b/d. By (S23), the cheap edges in the path of b Q cells cannot have a matching of size d. Every edge subset of a path has a matching of size at least half its number of edges, rounded up: partition it into runs and select alternating edges in each run. Therefore

\[
\#\{j:\Delta_j\le U_b/d\}\le 2d-2.
\tag{S24}
\]

As a concrete consequence, apart from at most 4d-2 exceptional adjacencies, the Q-cell masses decrease by a factor strictly smaller than 1/2 when moving toward the posterior midpoint. For this counting argument use the disjoint convention: left cells have q_j<=1/2, and right cells have q_j>1/2. Classify the at most one edge joining the two sets, including an edge from a report exactly 1/2 to a report greater than 1/2, as the midpoint exception. Indeed, for a noncheap edge entirely within the left set, (S19) implies

\[
\frac{w_{j+1}}{w_j}<d\alpha_{j+1}.
\tag{S25}
\]

If α_(j+1)<=1/(2d), this gives w_(j+1)<w_j/2. The argument for an edge entirely within the right set is symmetric. There are at most 2d-1 cells with α_j>1/(2d), since the positive α_j sum to one; under the disjoint convention each can be the inward target of at most one same-set adjacency. Add the at most 2d-2 cheap edges and the at most one midpoint exception. This gives the stated 4d-2 exception count. The bound can be vacuous for large d, and is not claimed to be sharp.

Preformal author clarification: the parent author's reading identified that the non-disjoint half conventions allowed by (S17)-(S18) could count a report exactly 1/2 as the inward target of two edges. The explicit disjoint convention above resolves this counting edge case without changing the inequalities or the 4d-2 bound. This wording clarification was made before the unique formal independent review; it is not a formal-review correction.

For d=1 the much stronger exact ratio and tail estimates of Section 6 apply. For d>1, it would be incorrect to assert Δ_j>U_b separately for every adjacent merge; that merge leaves b-1 cells, not a cells. The matching argument above is the valid replacement.

## 8. What these results do and do not settle

Theorem 2 establishes an actual fixed-P selection principle across arbitrary capacities: after common cuts are fixed, the finer optimum can be chosen with no block losing cells, and equality blocks are identical. Corollary 3 adds a localized mass certificate and can be iterated through the exact fixed anchor list with genuinely shared middle outputs. The adjacent strict-halving estimates show that large capacity and substantial mass in many central fine cells are incompatible with a one-step risk drop by more than two. Lemma 7 supplies an explicit obstruction and limited mass contraction for larger gaps.

These facts do **not** yet prove constant or sublinear C_anchor. In (S14), active blocks may be revisited at later anchors, and no laminarity or summability of their β_B is proved. In (S22), the outer r cells may still carry almost all the source mass, and their positions and internal structure may change at later anchors. A small central fine-cell mass does not by itself control the cost of assigning old cuts to fine cuts inside the large outer cells. Singleton persistence begins only after an atom is isolated; no bound on its prior crossing count is supplied. These are precise missing steps, not licenses to charge repeat motion only once.

If the selected anchor outputs are executed, use exactly the accepted R4 delayed construction with a minimum global injection at each epoch. Its early S births refine the actual old exact anchor and have original TOTAL risk at most U_(a_s)<=2U_t before the first strict drop. Its endpoint is the actual selected next anchor; its mass is the actual D, its E count is at most a_s-1, and its S count across all capacities is N-3. The terminal suffix uses S only. All true merged and buffer serving states retain the original new-capacity denominator, and residency remains within the frozen allowance. This note does not impose a new transient ceiling or add a free execution of any comparison chain.

Source access, exact local/global optimum selection, maximum-overlap choices, local comparison chains, marginal comparisons, minimum injections, reports, token records, routing, and logging are separate offline computation/storage costs. No efficient numerical algorithm, training advantage, external originality claim, or full R4 joint-endpoint claim follows. The constant C_anchor question, and hence the sought constant-mass half of the R4 objective through this mechanism, remain unresolved.
