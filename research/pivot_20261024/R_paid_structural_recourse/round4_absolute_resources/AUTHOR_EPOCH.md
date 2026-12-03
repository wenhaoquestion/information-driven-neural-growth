# R4 author epoch note: factor-2 slack permits delayed rebuilding

P09-R4-ABSOLUTE-RESOURCE-PATH · author analysis, not formal independent review.

The frozen QUESTION and OPERATION_PROTOCOL, accepted R3 AUTHOR_GEOMETRY, and this round's AUTHOR_UPPER were read. STOP was absent before the write. This author writes only this file. Scientific numerical evaluations, scans, simulations, training, external searches, installations, and uploads: all zero.

## 1. Result and explicit scope

The main absolute-mass/linear-operation question remains open. There is a supplemental, source-adaptive operation bound that uses the fixed factor-2 slack, while preserving the linear mass bound of AUTHOR_UPPER **on the same constructed path**.

Write

\[
\beta=1-m_1-m_N,\qquad D_N=\left\lfloor\frac{(N-2)^2}{4}\right\rfloor.
\]

Starting at \(a_0=2\), define risk-drop anchors recursively. If an integer \(j>a_s\), \(j\le N-1\), satisfies \(U_j<U_{a_s}/2\), let \(a_{s+1}\) be the first such integer. Otherwise stop. Let \(L\) be the number of rebuilds, so the anchor list is \(a_0,\ldots,a_L\). Define

\[
T=\sum_{s=0}^{L-1}(a_s-1),
\]

with the empty sum equal to zero. The epoch construction below has

\[
\boxed{M\le\frac{\beta}{2}(a_L-2)\le\frac{\beta}{2}(N-3),\quad
J\le T,\quad S=N-3.}
\tag{E1}
\]

Every output is in its original Shannon TOTAL factor-2 family. In particular, if there is no risk drop below \(U_2/2\) through capacity \(N-1\), there is a full path with \(M=J=0\).

Since the source has positive intrinsic entropy, the number of rebuilds satisfies

\[
L\le\min\!\left\{N-3,\left\lfloor\log_2\frac{U_2}{U_{N-1}}\right\rfloor\right\},
\quad T\le (N-3)L.
\tag{E2}
\]

There is no source-independent bound on the displayed entropy ratio in this note. Thus (E2) is not a universal logarithmic bound in N and is not a solution of the main question. It can substantially reduce the operation guarantee on sources with long risk plateaus.

For a combined general-source statement, choose either the complete construction of AUTHOR_UPPER or the epoch construction according to which operation bound is smaller. Both alternatives obey the same mass ceiling, so this choice yields **one path** with

\[
M\le\frac{\beta}{2}(N-3),\qquad
J\le\min\{D_N,T\},\qquad S=N-3.
\tag{E3}
\]

This is not a claim that low-M and low-J witnesses can be combined after the fact. Each of the two alternatives already satisfies the common mass bound; the selected alternative is executed in its entirety.

## 2. Minimum injections with several future births

This geometric lemma is independent of Shannon optimality. Let A and B be cut sets of respective sizes p and q, with q>p. Use the strictly increasing mass coordinates \(z_j=\sum_{i\le j}m_i\). Among all order-preserving injections of the p source cuts into B, choose one minimizing

\[
D(A,B)=\sum_{i=1}^p |z_{a_i}-z_{t_i}|,
\qquad t_1<\cdots<t_p,\quad t_i\in B.
\tag{E4}
\]

Existence follows from finiteness. Let \(V=B\setminus\{t_1,\ldots,t_p\}\) be the unmatched target cuts.

**No unmatched cut obstructs an old token.** For every \(u\in V\) and every i, u is outside the closed interval with endpoints \(a_i,t_i\). In particular \(V\cap A=\varnothing\).

Indeed, if u were between these endpoints, it could not equal \(t_i\), since u is unmatched. Reassigning source \(a_i\) to u would strictly decrease its positive-mass distance. This may produce an unsorted injection, but sorting the matching cannot increase total absolute distance: repeatedly uncrossing pairs uses

\[
|x-y|+|x'-y'|\le |x-y'|+|x'-y|\quad(x\le x',\ y\le y').
\]

The sorted new injection would therefore be strictly cheaper than (E4), a contradiction. The argument includes u=\(a_i\), which would reduce that source's nonzero distance to zero. If \(a_i=t_i\), an unmatched u cannot equal their common site.

Consequently any subset of V can be inserted first by genuine S actions without obstructing the eventual movement of an old token. The inserted tokens are already at their final targets and remain fixed. Then move the p old tokens to their t targets by the accepted direct schedule: right-moving tokens from right to left, followed by left-moving tokens from left to right. The old token targets are ordered, and no fixed token from V lies on an old token's closed movement interval. Thus each direct move lies strictly between the moving token's current neighbors and is a valid E. At most p nontrivial E actions are used, with total charge exactly D(A,B).

This lemma does not assert that intermediate coarsenings of B meet any risk constraint. Its purpose is to make early births and a later actual rebuild compatible with permanent token order.

## 3. Choice of anchor partitions and their endpoint mass bound

Fix any exact two-cell interval optimum P_2. For a current anchor a with exact optimal output P_a, use AUTHOR_UPPER's fixed-current-optimum compatibility construction to select a chain of exact optima from a to the next anchor b. Denote the last member by P_b. This mathematical chain is used for endpoint selection and its cost certificate; it is not simultaneously executed as a second physical model.

The selected chain has mass at most

\[
\frac{\beta}{2}(b-a).
\tag{E5}
\]

Let A be the cuts of P_a and B those of this selected P_b. Track only the a-1 tokens initially present at P_a along that chain. Their final locations form an order-preserving injection into B, since the accepted operations preserve every old token and its order. Their endpoint displacement sum is no greater than their actual cumulative motion, which is no greater than (E5). Therefore the minimum injection in (E4) satisfies

\[
\boxed{D(A,B)\le\frac{\beta}{2}(b-a).}
\tag{E6}
\]

The requirement that P_b be selected along this compatible chain matters. Neither (E6) nor harmless early insertion is inferred merely by declaring two arbitrary optimal endpoints to be compatible. The construction can be iterated from the actual P_b selected at the end of the epoch, because AUTHOR_UPPER's compatibility statement holds for every fixed current exact optimum.

## 4. One complete epoch and every committed output

Suppose a and b are consecutive anchors. Their cut-set sizes are p=a-1 and q=b-1. Choose the minimum injection of Section 2 and list its unmatched cuts in increasing order,

\[
V=\{v_1<\cdots<v_{b-a}\}.
\]

For each capacity \(t=a+1,\ldots,b-1\), perform exactly one S at \(v_{t-a}\). The actual output cut set is

\[
C_t=A\cup\{v_1,\ldots,v_{t-a}\}.
\tag{E7}
\]

It has exactly t-1 distinct cuts, because V is disjoint from A. Every such output is a refinement of the old exact optimum P_a. Concavity therefore gives

\[
R(C_t)\le U_a\le2U_t,
\tag{E8}
\]

where the last inequality is precisely the first-drop definition of b. Thus every intermediate capacity receives a genuine admissible output, with no skipped stage and one actual birth per stage.

At stage \(b-1\to b\), the actual entry state is A together with the first b-a-1 unmatched cuts; it has b-1 complete cells. Move the old a-1 tokens to their selected t targets using Section 2's legal E schedule, fixing every already born unmatched token. Then perform the stage's unique S at \(v_{b-a}\). The committed output is exactly P_b. This remains valid when b=a+1: there are no early births, and the epoch is a single E-then-S stage.

The epoch has b-a S actions, at most a-1 nontrivial E actions, and mass D(A,B). Every created token survives. The actual final geometry and ordered token identities pass to the next epoch without any reset.

After the last anchor \(a_L\), if there are remaining capacities, repeatedly insert an unused cut, for example the lowest unused cut, until N-1 cells are reached. There is always an unused cut because the final capacity is at most N-1. Every output refines P_(a_L), and the absence of a further anchor gives \(R\le U_{a_L}\le2U_t\). This final unfinished epoch uses only the required S actions and no E.

Summing (E6) over completed epochs telescopes \(\sum_s(a_{s+1}-a_s)=a_L-2\), proving the mass part of (E1). Summing their a_s-1 operation bounds proves its J part. The S count is exactly N-3 throughout the full capacity range.

Finally, each completed rebuild satisfies \(U_{a_{s+1}}<U_{a_s}/2\). For L>0 this implies \(2^L<U_2/U_{a_L}\le U_2/U_{N-1}\), and hence the slightly loose integer bound in (E2). For L=0 the same stated bound follows from \(U_2\ge U_{N-1}>0\).

## 5. Residency and true serving-risk accounting

At an early-birth stage, one S increases the number of resident complete cells from t-1 to t, so W is at most its permitted capacity K=t. During the rebuild stage, every E operates on b-1 complete cells; its one-buffer implementation has at most b=K resident objects. After each E its transaction finishes and the buffer is released. The final S produces b cells. Thus all stages satisfy the stronger ceiling W<=K, and therefore the frozen W<=K+1. Outputs have no residual buffer.

All risks are original TOTAL risks. The output formula (E7), followed by P_b at a rebuild, specifies every committed partition. For each executed E on adjacent current cells D and E, with current partition C and resplit partition C', report exactly

\[
R(C),\qquad R(C^-)=R(C)-r(D)-r(E)+r(D\cup E),\qquad R(C').
\tag{E9}
\]

Buffer creation serves C. Merged-route submission, release of the old cells, and preparation of replacement reports serve C^-. Resplit commit serves C'. Every S serves its pre-state until its refined post-state commits. These statements assign every buffer creation/release repetition its actual serving risk.

At stage \(t-1\to t\), the inherited entry state, all E states including their true merges, and both S states are normalized by the original U_t; the initial P_2 uses U_2. At a rebuild b the entry refinement may have risk exceeding 2U_b, and the merge/resplit states may also do so. This is allowed by the frozen protocol, which imposes no constant transient-risk constraint. No transient state or change of denominator is omitted. The exact recorded values are the corresponding sums of r(A) and (E9), divided by that original stage denominator. No normalized transient ceiling is claimed.

Candidate endpoint selection, the unexecuted compatible chain used to certify (E6), exact entropy calculations, risk-drop tests, injection optimization, source access, report preparation, token records, routing, and logging are separate offline computation and storage costs. They are not counted as free resident cell objects or as free executable model copies. This existence proof does not establish training or computational advantages.

## 6. Failed stronger shortcuts and frozen endpoint

* Risk-drop epochs alone do not bound L or T independently of the source. If drops occur at many consecutive capacities, the displayed operation guarantee can remain quadratic. No claim that halving risks forces doubling capacities has been proved.
* Merely overlaying arbitrary old and future optimal cuts can exceed capacity and can trap old tokens behind early-born tokens. Section 2 addresses the latter issue by a proved minimum-injection property; Section 4 respects the exact capacity at every stage.
* A universal nested factor-2 hierarchy, or a claim that every exact fine optimum has a factor-2 admissible coarsening, is already excluded by the accepted R3 source masks \(F_2=\{\{3\}\}\) and \(F_3=\{\{1,4\},\{2,4\}\}\). No member of F_3 contains the only admissible two-cell cut. This is only a warning against that stronger lemma, not a new R4 lower bound.
* The endpoint bound (E6) requires the compatible exact-optimum chain of AUTHOR_UPPER. Without it, the geometric epoch construction is still legal, but this note only has the crude bound D(A,B)<=a-1 and does not claim linear total mass.

The constructive partial result (E1)-(E3) is complete subject to the explicitly cited AUTHOR_UPPER theorem. The absolute constant-mass/linear-operation endpoint remains unresolved. This author freezes this route after the present note, starts no formal review, makes no external originality claim, and does not substitute a fixed-N obstruction for the required N-growing all-path lower bound.
