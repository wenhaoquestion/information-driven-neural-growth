# R6 upper author: a capacity-independent endpoint injection

P09-R6-SINGLE-HALVING-JUMP. Pure analytic author proof, 2026-10-27. This is not the independent formal review.

## 1. Result and dependency boundary

For every fixed actual P in O_a and every b>a, there exists Q in O_b with

\[
\boxed{D(P,Q)\le \beta/2.}
\tag{U1}
\]

Thus the frozen first-strict-halving question has the explicit answer K0=1/2. The endpoint theorem does not need the halving assumption; that assumption is needed for the legal delayed execution with factor-two intermediate outputs.

The proof uses two accepted R5 facts: local interval optimum values are discretely convex, and a maximum-common-cut exact fine optimum chosen relative to the fixed actual P has no common-boundary block losing cells, with equality blocks unchanged. The new step is a two-location uncrossing argument that rules out consecutive old exclusive cuts inside every positive-surplus common block. It yields a direct endpoint injection and does not charge an unexecuted adjacent-capacity comparison chain.

All U_k remain the original unrestricted deterministic at-most-k TOTAL Shannon minima. Accepted intervalization supplies the exact interval optimum sets O_k. No uniqueness is assumed; P is never replaced. Maximum overlap is an existence selection from the full O_b, not a restriction imposed on the minimum in the question.

Read: the frozen R6 QUESTION and OPERATION_PROTOCOL; accepted R5 THEORY, AUTHOR_STRUCTURE, COORDINATOR_ACCEPTANCE; and the strict interval inequality and actual injection execution in accepted R4 THEORY. The live STOP.json was absent at intake and before this author write. Scientific numerical evaluations, scans, simulations, training, external search, installation, payment, and uploads are all zero. Only this author file is written.

## 2. Local paths and one-location uncrossing

Fix a consecutive block B with n atoms and endpoints l<r. Write V(j) for its exact-j interval TOTAL optimum, with original unnormalized masses, for 1<=j<=n. The accepted R5 convexity says that V(j-1)-V(j) is nonincreasing in j.

Let two exact local optima have p<q cells, write d=q-p, and suppose they have no common internal cut. Denote their vertices

\[
l=p_0<p_1<\cdots<p_p=r,
\qquad
l=q_0<q_1<\cdots<q_q=r.
\]

The letter P below means an internal p_i, and Q means an internal q_j. Form their ordered color word. Its height starts at zero, increases by one at Q, decreases by one at P, and ends at d. A consecutive pair QQ or PP is called a defect, and its center height is the height between its two letters.

Every defect gives a strictly nested edge pair. For QQ, the edge (q_j,q_(j+1)) lies strictly inside (p_i,p_(i+1)); for PP, (p_i,p_(i+1)) lies strictly inside (q_j,q_(j+1)). In both cases its center height is

\[
h=j-i.
\]

At either defect, replace the nested edges by the two uncrossed edges and exchange suffixes. The accepted strict Shannon interval inequality

\[
c(u,z)+c(v,w)>c(u,w)+c(v,z)
\qquad(u<v<w<z)
\tag{U2}
\]

strictly lowers the combined risk. The two resulting increasing paths have, in an order that does not matter, exactly

\[
p+h,\qquad q-h
\tag{U3}
\]

cells. To check the count, the path with the P prefix through p_i and the Q suffix after q_(j+1) has i+1+(q-j-1)=q-h edges, and the other has p+h. These are genuine increasing comparison paths, so both counts are in [1,n].

Discrete convexity gives

\[
V(p+h)+V(q-h)\ge V(p)+V(q)
\quad\text{if }h\le0\text{ or }h\ge d.
\tag{U4}
\]

For example, if h=-t<=0, each of the t removal gains between p-t and p is at least the corresponding addition gain between q and q+t; the inequality follows by summation. The case h>=d is the same after interchanging the resulting counts. The strict risk decrease in (U2) would contradict (U4). Consequently every defect obeys

\[
\boxed{0<h<d.}
\tag{U5}
\]

No step here claims that one uncrossing preserves both original cardinalities. The cardinality change in (U3) is essential.

## 3. Two-location uncrossing rules out every PP defect

Suppose a PP defect has center height h. By (U5), h>=1. Before its first P, the height is h+1. At the first visit to height h+1, the preceding visit to height h must itself have arrived from h-1, since height h+1 had not yet been visited. Those two arrivals are consecutive Q steps. Thus an earlier QQ defect has the same center height h.

Write this earlier QQ as the strict nesting

\[
p_i<q_j<q_{j+1}<p_{i+1},
\qquad j-i=h,
\]

and the later PP as

\[
q_s<p_t<p_{t+1}<q_{s+1},
\qquad s-t=h.
\]

Their spatial order ensures t>=i+1 and s>=j+1. Therefore the two affected P edges are distinct, the two affected Q edges are distinct, and the middle subpaths described next are valid even when one is empty.

Construct a first comparison path from the P prefix through p_i, the new edge (p_i,q_(j+1)), the Q subpath from q_(j+1) to q_s, the new edge (q_s,p_(t+1)), and the P suffix after p_(t+1). Construct the second from the complementary Q prefix, edge (q_j,p_(i+1)), P middle subpath, edge (p_t,q_(s+1)), and Q suffix.

The first path has

\[
i+1+(s-j-1)+1+(p-t-1)
=p+(s-t)-(j-i)=p
\tag{U6}
\]

edges. The second has q edges. At each of the two locations, (U2) gives a strict reduction, so their combined cost is strictly smaller than V(p)+V(q). Both separate cardinalities are now exactly restored, a contradiction.

This construction also covers consecutive QQPP: then s=j+1 and t=i+1, the middle subpaths are empty, and the four original edges remain distinct. Shared endpoints of consecutive edges cause no double counting.

We have proved that the color word has no PP.

It also begins and ends with Q. If it began with P, the first subsequent visit to height 1, which must occur because the final height d is positive, would create QQ centered at 0, contrary to (U5). If it ended with P, the word would previously have reached d+1; its first such visit creates QQ centered at d, again contrary to (U5).

Therefore:

> For two local optima with p<q cells and no common internal cut, every old internal cut has a new internal cut on both sides, and between any two consecutive old internal cuts there is a new internal cut. Multiple consecutive new cuts are allowed.

The argument uses only exact local optimality, discrete convexity, and the strict interval inequality. It applies to all such local pairs, including ties.

## 4. Direct ordered injections on a changed block

For a block B=(l,r], put

\[
\beta_B=\sum_{l+1<v<r}m_v.
\]

If p=1, there are no old internal tokens and the internal injection cost is zero. Otherwise, for each old internal cut p_i, let L_i and R_i be its nearest Q cuts strictly to the left and right. Section 3 ensures that both are internal Q cuts, that the sequences (L_i) and (R_i) are strictly increasing, and that

\[
R_i\le L_{i+1}.
\tag{U7}
\]

Thus each of the all-left and all-right choices is an ordered injection. In cumulative mass coordinates z_v=sum_(u<=v)m_u, their costs C_L,C_R satisfy

\[
C_L+C_R
=\sum_{i=1}^{p-1}(z_{R_i}-z_{L_i})
\le z_{r-1}-z_{l+1}=\beta_B.
\tag{U8}
\]

The inequality follows from the pairwise disjoint interiors in (U7), and from l+1<=L_1 and R_(p-1)<=r-1. Choosing the cheaper injection gives cost at most beta_B/2. All old token identities retain their order.

Now fix any actual P in O_a. Choose Q in O_b maximizing its common cut count with this P; a choice exists because O_b is finite. The accepted R5 no-deficit theorem says that each changed common-boundary block has q_B>p_B, while equality blocks are unchanged. The restrictions of P and Q are exact local optima, since otherwise their global optima could be improved at fixed count.

Apply (U8) separately on each changed block, and fix every shared boundary token. These block injections combine into one valid global ordered injection. The blocks have disjoint atom interiors, and their interior masses exclude the global first and last atoms, so

\[
D(P,Q)
\le\frac12\sum_{B\text{ changed},\ p_B\ge2}\beta_B
\le\frac\beta2.
\tag{U9}
\]

This proves (U1). In fact every maximum-overlap Q has the needed block geometry. There is no claim that every exact fine Q must maximize overlap, nor that lower-bound claims may ignore other exact Q.

## 5. Actual delayed execution at a first strict-halving pair

For a legal frozen pair a,b with U_b<U_a/2 and U_t>=U_a/2 for a<t<b, start from the actual P and select the above Q. Compute a minimum ordered injection of the a-1 old cuts into Q's b-1 cuts. Its actual endpoint displacement is D(P,Q)<=beta/2. The following is the accepted R4 execution, with the new endpoint theorem replacing its old linear-in-gap certificate.

Let V consist of the b-a unmatched Q cuts. Minimum-injection optimality implies that no v in V lies in a closed old-token movement interval. If it did, replacing that token's assigned target by v strictly reduces its distance; sorting the targets cannot increase the total absolute displacement, contradicting minimality. In particular V is disjoint from the old P cuts.

At each intermediate capacity t=a+1,...,b-1, perform one S at an unused v in V, in increasing order. These births refine the actual P, so each committed output has risk at most U_a<=2U_t. At the last stage b-1 to b, move the original a-1 tokens to their injected targets, processing right movers from right to left, then left movers from left to right. Early-born tokens remain fixed. Ordered targets and the preceding avoidance property make every movement a legal E on currently adjacent cells. Perform the final S at the remaining unmatched target. The committed endpoint is the selected actual Q.

This execution has exactly b-a S actions, at most a-1 nontrivial E actions, and mass exactly D(P,Q). It does not execute any comparison path used in Sections 2-3.

For each actual E on current adjacent cells A,C, record the real serving risks

\[
R(P^{\rm cur}),\quad
R(P^-)=R(P^{\rm cur})-r(A)-r(C)+r(A\cup C),\quad
R(P^{\rm next}).
\]

The buffer's old-service and merged-service repetitions retain these same risks at their respective times. At a rebuild they all use the original new-stage denominator U_b, including the inherited entry state and both sides of every S. At an intermediate stage t they use U_t. No transient quality ceiling is added. At rebuild, b-1 complete cells plus one merge buffer give W<=b=K; the final S also gives b cells. Earlier S stages have W<=K. The buffer is released at every committed output, and identities and geometry continue into the next stage. Every movement and any repeated crossing is paid; no rollback or hidden comparison execution is used.

If a is not the globally initial capacity, this is only a continuation from the given actual a-cell endpoint. It grants no free initial reset.

## 6. One shared anchor list and its precise scope

Choose P_2 once. At each actual frozen strict-halving anchor a_s, apply (U1) to the actual selected P_(a_s) and the next anchor a_(s+1); retain its selected endpoint as the next actual anchor. The fixed-current quantifier gives one compatible shared list. Execute Section 5 on every epoch; after the final anchor use S only through N-1.

With L rebuilds and T=sum_(s<L)(a_s-1), this one path satisfies

\[
\boxed{
M=\sum_{s<L}D(P_{a_s},P_{a_{s+1}})
\le\frac\beta2L,\quad
J\le T,\quad S=N-3,\quad W\le K_{\rm stage}.
}
\tag{U10}
\]

All committed outputs are within twice the original U_k. With L=0, M=J=0. The terminal suffix uses no E. No independently minimized, incompatible middle endpoints are spliced together.

The accepted R5 entropy envelope gives

\[
L\le\min\left\{N-3,
\left\lfloor\log_2\left(1+
\frac{1+\log(1/m_{\min})}{2\log2}\right)\right\rfloor
\right\}.
\tag{U11}
\]

Consequently, only on the restricted class m_min>=N^(-p) for a fixed p does (U10) yield M=O(beta log log N), hence O(log log N). The unrestricted L remains source-dependent. This author proof does not establish an absolute bound on C_anchor, does not establish J=O(N), and does not solve the R4 constant-mass/linear-action joint objective. It also does not claim that 1/2 is the sharp optimal constant.

Source access, exact original and local optimum computation, maximum-overlap selection, prefix masses, injection computation, report preparation, rejected candidates, token and source records, route writes, and logs remain separately charged offline computation/storage obligations. No neural training, network-quality, scale, total-cost, or external-originality claim follows from the existence proof.

## 7. Author exploration record

The first attempted shortcut was to apply adjacent no-nesting directly to unequal capacities. That is invalid: one suffix exchange changes both counts, and a balanced pair may have lower total optimum risk. Section 2 records the exact count change and uses convexity only for outward changes.

A weaker intermediate route considered two PP defects and a bounded interval-count deficit, aiming for K0=1 or 2. It was not needed after the parent author identified the earlier QQ at the same height. The equal-height QQ-to-PP exchange was independently checked here with explicit edge counts, including adjacent QQPP and empty middle subpaths, before writing this proof.

No numerical experiment or purported source counterexample was used to support these arguments. Formal review remains the parent author's separately arranged single-review step.
