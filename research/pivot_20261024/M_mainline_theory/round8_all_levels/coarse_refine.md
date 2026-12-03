# M8 coarse-two refinement and common-layer bridges

Final-status note: the subsequent same-half construction in THEORY.md and
full_upper.md proves the universal O(sqrt L) full-chain upper bound. The
provisional remaining-case discussion below is preserved as the history of
these auxiliary lemmas; it is superseded by that final theorem.

P09-M8-ALL-LEVELS, 2026-10-25. Pure analytic subtask; no numerical or training run. Only this file is written by this subtask. All risks below are TOTAL risks, including the original conditional-entropy baseline. A displayed hierarchy is one deterministic chain.

The principal new full-chain result in this note is Section 2: the entire class with incompatible flat-four/five optima admits price at most \(\sqrt{D_L}\). The construction was proposed by the root agent and independently checked here, including its common-refinement and exact-capacity details. Sections 3–6 give additional new coarse-two refinement lemmas. They do not, by themselves, close the compatible-bottom class. **Subsequent M8 closure:** the root's same-half merge construction does close the full class; its independent finite-parameter check is in [full_upper_check.md](full_upper_check.md), proving \(\tau_{2345}\leq(1+\sqrt{L+1})/\log2\). The partial bounds below remain valid intermediate results.

## 1. Notation and a two-cell coarsening bound

Let \(L=\log(1/\gamma)\),

\[
D_L=1+\frac{L+1}{\log 2},\qquad A_L=\sqrt{D_L}.
\]

Write \(H_0=\sum_i p_i h(t_i)\), \(R(P)=H_0+\sum_{S\in P}\Delta(S)\), and \(U_k=\min_{|P|\leq k}R(P)\). The six original posterior values are distinct and interior, and \(p_i\geq\gamma\), \(\sum_i p_i=1\). Thus the flat minima can be represented by exact-capacity partitions. The accepted scalar KL argument permits choosing contiguous flat optima. These facts are used as interfaces, not re-audited.

**Half-threshold lemma.** Any collection of at least two aggregate cells, each of mass at least \(\gamma\), total mass at most one, and total entropy \(H\), has an exact-two coarsening of risk at most \(D_LH\). Intermediate exact capacities can be inserted between that coarsening and the input partition with no larger risk. An additional fixed nonnegative outside baseline can be included on both sides of the inequality.

For completeness, consider the cells whose means lie at or below \(1/2\). Let their largest mean be \(x_*\), let \(s=\log(1/x_*)\geq\log2\), let \(M\leq1\) be their total mass, and let \(z\) be their total success mass. Since the cell attaining \(x_*\) has mass at least \(\gamma\), \(z\geq\gamma x_*\). Their input entropy is at least \(zs\), while their merged entropy is at most

\[
Mh(z/M)\leq z\{\log(M/z)+1\}
\leq z(L+s+1)\leq D_L H_{\rm left}.
\]

Reflect for the other half and add. If only one threshold group is occupied, split it along whole input cells to obtain exactly two. Such a split only lowers risk. Adding an outside baseline preserves the bound because \(D_L\geq1\).

## 2. The incompatible-bottom class has a full four-level bound

**Theorem.** If no flat-five optimum refines any flat-four optimum, there is one deterministic exact \(2/3/4/5\) chain with

\[
\max_{k=2,3,4,5}\frac{R(P_k)}{U_k}\leq A_L.
\tag{1}
\]

The accepted M7 local-exchange interface is used in its constructive form. In the stated class there is a contiguous flat-four partition \(Q\) with two flanking pairs \(ab,cd\) on four consecutive atoms \(a<b<c<d\), and a globally cheapest original pair \(e=bc\). The other two cells of \(Q\) are singletons. One can select a contiguous flat-three optimum \(P\) with at least one of these properties:

1. \(P\) contains \(e\); or
2. \(Q\) refines \(P\).

This is precisely the local dichotomy of M7, THEORY.md Sections 4.4–4.5. In the first outcome, retain \(e\) at level five and insert level four below \(P\). In the second, retain \(Q\) at level four and refine it to five. Either construction has three/four/five price at most \(\max\{b,c\}\), where

\[
a=U_2/U_3,\qquad b=U_3/U_4,\qquad c=U_4/U_5.
\]

All three ratios are at least one. We now add level two while preserving the actual three-cell layer.

**Large last ratio.** If \(c\geq A_L\), retain any flat-five optimum and apply the half-threshold lemma to its five cells. Insert exact-three and exact-four levels between the resulting exact-two partition and the retained five-cell partition. Every coarser risk is at most \(D_LU_5\), so their largest ratio is at most \(D_L/c\leq A_L\).

**Large middle ratio.** If \(c<A_L\) but \(b\geq A_L\), retain any flat-four optimum. Half-threshold coarsen it to two, insert level three, and refine level four once to five. Its price is at most

\[
\max\{D_L/b,c\}\leq A_L.
\]

It remains to consider \(b,c<A_L\).

**Large first ratio.** If \(a\geq A_L\), use the particular flat-three \(P\) and its M7 local fine chain above. Apply the half-threshold lemma to the three cells of this same \(P\). The new two-cell ratio is at most \(D_L/a\leq A_L\), while the other ratios are at most \(\max\{b,c\}<A_L\). This is a single chain.

**All three ratios small.** Suppose also \(a<A_L\). Choose a contiguous flat-two optimum \(T\). For partitions \(X,Y\), write \(X\wedge Y\) for their common refinement by nonempty intersections. A common refinement of contiguous exact \(r\)- and \(s\)-cell partitions has at most \(r+s-1\) cells, by union of their boundary sets.

If \(T\) separates \(b,c\), its sole boundary is exactly \(b\mid c\). Hence both flanking pairs, and every singleton of \(Q\), lie within cells of \(T\): \(Q\) refines \(T\). Insert a three-cell level between \(T,Q\), and refine \(Q\) to five. The risks satisfy

\[
R_2=U_2,\quad R_3\leq U_2,\quad R_4=U_4,\quad R_5\leq U_4,
\]

so the price is at most \(\max\{a,c\}\).

Otherwise \(T\) contains \(e\). In local-exchange outcome 1, \(W=T\wedge P\) has at most four cells and contains \(e\). Its risk is at most \(U_3\). The exact-five partition retaining only \(e\) refines \(W\) and has risk \(U_5\). Insert exact-three and exact-four layers between \(T,W\), and that five-cell partition, preserving \(W\) at its own cardinality. This gives

\[
R_2=U_2,\quad R_3\leq U_2,\quad R_4\leq U_3,\quad R_5=U_5,
\]

and price at most \(\max\{a,b\}\).

In local-exchange outcome 2, set

\[
W=T\wedge P,\qquad Z=T\wedge Q.
\]

Then \(Z\) refines \(W\), which refines \(T\). Moreover

\[
|W|\leq4,\quad |Z|\leq5,\quad R(W)\leq U_3,\quad R(Z)\leq U_4.
\]

Since \(P,Q\) have exactly three/four cells, \(|W|\geq3\), \(|Z|\geq4\). Insert missing levels between these partitions and, if \(|Z|=4\), split one of its cells for level five. If \(|W|=3\), level four can be inserted between \(W,Z\); its risk remains at most \(U_3\). If \(|W|=4\), it is already the level-four partition. The level-three risk is at most \(U_2\), because that layer refines \(T\). Consequently

\[
R_2=U_2,\quad R_3\leq U_2,\quad R_4\leq U_3,\quad R_5\leq U_4.
\]

The price is at most \(\max\{a,b,c\}<A_L\). This exhausts the cases and proves (1). It uses common refinements to construct compatible levels; it does not substitute unrelated three-cell optimizers.

## 3. A fixed two-cell partition of shape 3+3 has no internal nesting loss

Fix any exact-two partition \(T=\{T_1,T_2\}\), with three atoms in each cell. It need not be globally optimal or contiguous. Let

\[
V_j(T)=\min\{R(Q): |Q|=j,\ Q\text{ refines }T\}.
\]

**Lemma.** There is a single refinement chain of \(T\) attaining \(V_3(T),V_4(T),V_5(T)\) simultaneously.

For each triple let \(d_i=\Delta(T_i)\), and let \(r_i\) be its cheapest pair gap. Its best excess costs with one, two, and three internal cells are \(d_i,r_i,0\). Choose one cheapest pair, making these three solutions nested. The accepted strict ordered-three-point inequality gives \(d_i>2r_i\). Thus its two successive refinement benefits are nonincreasing:

\[
g_{i1}=d_i-r_i\geq g_{i2}=r_i.
\]

Sort the four benefits from the two triples in descending order, breaking within-triple ties so that the first benefit precedes the second. Taking the first \(m\) benefits always respects the prerequisites, and it maximizes the sum of benefits among every feasible allocation of \(m\) additional cells. For \(m=1,2,3\), this gives the three claimed restricted minima on one chain.

**Cardinality-shift interface.** If \(T\) is contiguous and \(Q_k\) is a contiguous flat-\(k\) optimum, their common refinement has at most \(k+1\) cells and risk at most \(U_k\). Splitting further if necessary gives

\[
V_{k+1}(T)\leq U_k,\qquad k=2,3,4.
\tag{2}
\]

Therefore, when some contiguous flat-two optimum has shape 3+3, a single complete chain has price at most

\[
\max\{U_2/U_3,U_3/U_4,U_4/U_5\}.
\tag{3}
\]

This is an actual shared-three-cell construction. Equation (2) alone would not justify simultaneous attainment; the decreasing-benefit lemma supplies that missing compatibility.

## 4. A five-atom auxiliary hierarchy with an outside baseline

Consider five ordered distinct interior binary atoms, masses at least \(\gamma\), total mass at most one, and an arbitrary fixed nonnegative outside baseline \(B\). Let \(W_2,W_3,W_4\) be the local flat total minima including \(B\).

**Lemma.** A single local \(2/3/4\) chain has price at most \(A_L\) relative to these three totals.

Choose contiguous local flat-two \(P\) and flat-three \(Q\). Their common refinement has at most four cells and hence contains a pair \(e\). This pair lies inside both \(P\) and \(Q\). Its Jensen gap is at most the total excess of \(Q\), by nonnegative within/between decomposition. The four-cell partition retaining only \(e\) therefore refines \(P\) and has risk at most \(W_3\). Insert level three between it and \(P\). Writing \(u=W_2/W_3\), \(v=W_3/W_4\), this whole chain has price at most \(\max\{u,v\}\).

Two other whole chains are available. Retaining flat four and half-threshold coarsening to two, with a middle layer inserted, gives price at most \(\max\{1,D_L/v\}\). Retaining flat three, half-threshold coarsening to two, and refining to four gives price at most \(\max\{D_L/u,v\}\). If \(v\geq A_L\), choose the first threshold chain. If \(v<A_L\) but \(u\geq A_L\), choose the second threshold chain. If both are below \(A_L\), choose the common-pair chain. This proves the claim, with the outside baseline included throughout.

For a fixed six-state two-cell partition of shape 1+5, its singleton entropy is the outside baseline. Thus this lemma gives one refinement chain with

\[
R_j\leq A_LV_j(T),\qquad j=3,4,5.
\tag{4}
\]

The denominators here are the restricted \(V_j(T)\), not the global \(U_j\).

## 5. A quartet convex-profile lemma and the fixed 2+4 shape

This section records a stronger internal refinement fact, useful independently of the full-bound split in Section 2. For a local quartet sorted as \(1<2<3<4\), let \(d\) be its one-cell excess, \(b\) its flat-two excess, and \(r\) its cheapest pair gap, the flat-three excess. Let \(G\geq0\) denote its original entropy plus any fixed outside baseline.

There are two canonical local hierarchies. The coarse-first one retains a contiguous flat-two solution and then its best three-cell refinement of excess \(r'\), yielding the profile

\[
d,b,r',0.
\]

The fine-first one retains a cheapest original pair at three cells and chooses the best two-cell coarsening of those three aggregates, of excess \(b'\), yielding

\[
d,b',r,0.
\]

**Convex-profile claim.** In both profiles the three successive decreases are nonincreasing.

For the coarse-first profile, \(b-r'\geq r'\) follows directly from either a 2+2 split or the strict three-point inequality in a 1+3 split. To prove \(d-b\geq b-r'\), first consider a 2+2 optimum \(12|34\). Then \(b=d_{12}+d_{34}\), \(r'=\min(d_{12},d_{34})\), and optimality gives \(\Delta(123),\Delta(234)\geq b\). The accepted endpoint-extension monotonicity gives

\[
d\geq\Delta(123)+d_{34}\geq b+d_{34},\qquad
d\geq\Delta(234)+d_{12}\geq b+d_{12}.
\]

Thus \(d-b\geq\max(d_{12},d_{34})=b-r'\).

For a 3+1 optimum \(123|4\), choose a cheapest adjacent pair in the triple. If \(r'=d_{12}\), optimality of the two-cell partition implies \(b\leq d_{12}+d_{34}\), while endpoint extension gives \(d-b=J(123,4)\geq d_{34}\). If \(r'=d_{23}\), use instead \(b\leq\Delta(234)\) and

\[
d-b=J(123,4)\geq J(23,4)=\Delta(234)-d_{23}\geq b-r'.
\]

Reflection handles the other 1+3 split.

For the fine-first profile, put \(\delta=b'-r\). This is the cheapest pair merge among the three aggregates after retaining the original cheapest adjacent pair. The strict three-point inequality on those three aggregate means gives \(d-r\geq2\delta\), hence \(d-b'\geq\delta\). Every candidate merge of those aggregates costs at least \(r\): a merge of two untouched singletons is an original pair, and a merge involving the retained adjacent pair has gap at least one of its constituent original cross-pairs by endpoint extension. Hence \(\delta\geq r\), completing the claim. All these statements allow minimizing ties.

**Approximation claim.** One of the two canonical profiles satisfies, simultaneously,

\[
G+\text{cost at two}\leq A_L(G+b),\qquad
G+\text{cost at three}\leq A_L(G+r).
\tag{5}
\]

Indeed, set \(u=(G+b)/(G+r)\). The coarse-first profile has its two-cell cost exact and three-cell ratio at most \(u\), because \(r'\leq b\). The fine-first profile has its three-cell cost exact. Applying the half-threshold lemma to those three aggregates, including the fixed outside baseline, gives \(G+b'\leq D_L(G+r)\), so its two-cell ratio is at most \(D_L/u\). Choose coarse-first when \(u\leq A_L\), otherwise fine-first. The one-cell and four-cell costs are exact in either profile.

Now fix a six-state two-cell partition \(T\) of shape 2+4. Let \(e\) be the excess of its two-atom cell, and choose the quartet profile in (5), taking \(G=H_0\) for all six original atoms. Interleave the quartet's three nonincreasing refinement benefits with the single benefit \(e\) from splitting the two-atom cell. Descending-benefit order is feasible and minimizes the selected-profile risk at every total cardinality. For every allocation of cells between the two components, (5) and the exact endpoint costs give at most \(A_L\) times that allocation's unrestricted risk; an unsplit-pair excess \(e\geq0\) can be added to both sides. Comparing at each cardinality with the best unrestricted allocation proves (4) also for shape 2+4, on one chain.

## 6. Additional source classes covered at the square-root scale

The common-refinement construction in Section 2 has two useful consequences independent of its flanking-pair premise.

**Nested contiguous flat-three/four optima suffice.** Suppose contiguous flat optima \(P_3,Q_4\) can be selected with \(Q_4\) refining \(P_3\). Then \(\tau_{2345}\leq A_L\). The large-\(c\) and large-\(b\) branches of Section 2 apply without any further hypothesis. When \(b,c<A_L\) but \(a\geq A_L\), retain \(P_3,Q_4\), refine to five, and half-threshold coarsen \(P_3\) to two; the price is at most \(\max\{D_L/a,c\}\). When \(a,b,c<A_L\), take any contiguous flat-two \(T\), and apply exactly the \(W=T\wedge P_3\), \(Z=T\wedge Q_4\) construction of Section 2. Its price is at most \(\max\{a,b,c\}\). No optimality or containment assumption is required at level five.

**A shared cheapest pair in contiguous flat-two/three optima suffices.** Suppose contiguous flat optima \(T_2,P_3\) both contain the same globally cheapest original pair \(e\). Then again \(\tau_{2345}\leq A_L\). The large-\(b\) or large-\(c\) branches are unchanged. In the remaining case, if \(a\geq A_L\), half-threshold coarsen \(P_3\), retain its optimal-five refinement containing \(e\), and insert four; this has price at most \(\max\{D_L/a,b\}\). If \(a<A_L\), the common refinement \(T_2\wedge P_3\) contains \(e\) and has at most four cells; Section 2's outcome-1 construction gives price at most \(\max\{a,b\}\).

These statements are genuine additional subclasses of the compatible-bottom regime. They are not assumptions that all sources have such optima. The simultaneity and contiguity qualifications in the first statement are explicit: independently selecting two contiguous flat optima does not itself prove their nesting.

## 7. What the fixed-coarse results establish, and what they do not

Every fixed exact-two partition of six atoms has shape 1+5, 2+4, or 3+3. Sections 3–5 therefore establish a universal fixed-coarse internal result:

\[
\boxed{\text{For every fixed }T_2,\text{ one refinement chain satisfies }
R_j\leq A_LV_j(T_2),\quad j=3,4,5.}
\tag{6}
\]

For shape 3+3 the factor in (6) is one. These are internal, total-risk statements, and permit arbitrary original cell membership. For a contiguous flat-two anchor, (2) remains the valid global interface. Multiplying (6) by that interface only gives a product with adjacent flat ratios; it does not prove the unrestricted \(O(\sqrt L)\) target in the remaining cases.

The full result (1) instead avoids that multiplication by using the special M7 flanking exchange and common refinements of the *same* two- and three-cell partitions. Section 6 also resolves the two explicit optimal-partition compatibility classes. Before the subsequent same-half merge proof, these constructions left sources admitting compatible flat-four/five optima outside the stated subclasses unresolved; the fixed-coarse denominators alone do not close that gap. The new proof in full_upper_check.md now supplies the uniform square-root bound without imposing optimal-partition compatibility. No claim that exact flat-four/five retention always suffices is made.

The root's additional global comparison, independently checked here, is

\[
\tau_{2345}\leq
\min\left\{
\max\{\sqrt{D_L},bc\},\ 
\max\{1,D_L/c\},\ 
\max\{D_L/b,c\}
\right\}
\leq D_L^{2/3}.
\tag{7}
\]

The first term is the common-flat-two/three bridge and its alternative half-threshold chain from three_bridge.md; the second and third are the whole flat-five and flat-four anchored chains in Section 2. For the final inequality put \(q=D_L^{1/3}\). If \(c\geq q\), use the second term. If \(c<q\) and \(b\geq q\), use the third. If \(b,c<q\), use the first, noting \(\sqrt{D_L}\leq D_L^{2/3}\). This is a global four-level upper bound, with no mismatch of the three-cell layer inside any candidate chain.

The former remaining interface was a common-layer replacement inside the compatible-bottom class. The subsequent same-half merge construction resolves it by choosing a controlled four-cell merge within the half-threshold groups of a flat-five optimum: the two- and three-cell risks are charged directly to \(D_LU_5\), while the four-cell risk is charged to \(O(\sqrt L)U_5\). This avoids requiring a globally cheapest first merge, whose preservation to two cells was independently refuted. The fixed-coarse profile lemmas and (2) remain useful structural facts, but are no longer needed to close the global denominator comparison.

Validation status: the Section 2 construction was independently checked from the accepted M7 interface, including boundary location, containment, common-refinement counts, and exactification. Sections 3–5 are direct analytic proofs written here; no numerical evidence is invoked. Zero runs, zero artifact-producing diagnostics, and no modification of M1–M7.
