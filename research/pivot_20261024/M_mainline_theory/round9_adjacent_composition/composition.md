# M9: fine-pair insertion and the remaining ancestor crossing

2026-10-25. Pure analytic positive-composition subtask. Fixed model: six distinct interior binary posteriors, original masses at least gamma summing to one, Shannon TOTAL risks, the original flat denominators U2/U3/U4/U5, and arbitrary noncontiguous deterministic partitions. This note proves a new fine-pair insertion lemma and two quantitative composition consequences. It does not prove a source-independent full bound tau2345 <= C max(tau23,tau34,tau45), and does not construct a counterexample to that bound.

Only this M9 directory is written. M1–M8 are used at accepted interfaces without re-audit. Numerical and training runs: zero.

## 1. Notation and exact capacities

Write

\[
H_0=\sum_i p_i h(t_i),\qquad
R(P)=H_0+\sum_{S\in P}\Delta(S),
\]

where Delta(S) is a cell's nonnegative Jensen excess. For an original atom pair e write d_e=Delta(e). An exact-five partition S_e retains exactly one pair e and has risk H0+d_e. An exact-four partition has either one triple or two disjoint pairs.

The whole-chain exactification proposition in threshold_sets.md is valid: exactify the finest partition, then work downward, merging two current cells lying within a cell of the corresponding original at-most partition. It preserves all refinement relations and decreases each evaluated risk. Thus exact capacities may be used for both the adjacent and full objectives here; levels are not exactified independently.

A useful elementary inequality is

\[
F\subseteq S\quad\Longrightarrow\quad \Delta(F)\leq\Delta(S).
\tag{1}
\]

For example, partition S into F and its remaining singleton atoms. Its nonnegative between-cell excess gives (1). This is distinct from bounding the risk of a union from an arbitrary intersection.

## 2. A specified fine pair can usually be inserted into a four-cell refinement

**Lemma 1 (fine-pair insertion).** Let Q4 refine an exact-three partition P3, and let e be an original pair contained in one P3-cell. Except in the configuration described below, there is an exact-four Q4-prime refining P3, containing e, and satisfying

\[
\boxed{R(Q'_4)\leq R(Q_4)+d_e.}
\tag{2}
\]

Consequently the exact-five partition S_e refines Q4-prime. Neither P3 nor Q4 nor e is assumed contiguous, optimal, or globally cheapest.

The sole possible exception to this particular construction is:

- Q4 has two pairs f and g;
- e has one endpoint in f and one endpoint in g;
- the four atoms of f union g lie in a single P3-cell.

The last property is forced by the first two together with e being contained in P3. Since P3 has three cells on six atoms, it then has shape 4+1+1, and that four-atom cell is exactly f union g.

**Proof.** If Q4 already contains e, take Q4-prime=Q4. Otherwise suppose first that Q4 has a triple S and three singletons. The pair e contains at most one atom of S, since two atoms in S would mean it was already contained. Select any pair f in S disjoint from e. The partition with pairs e,f and two remaining singletons has exactly four cells. Both pairs lie inside P3-cells: this was assumed for e, and f lies inside a Q4-cell. Therefore it refines P3. Moreover

\[
R(Q'_4)=H_0+d_e+d_f
\leq H_0+d_e+\Delta(S)=R(Q_4)+d_e,
\]

by (1).

Now suppose Q4 has two pairs f,g and two singletons. If e does not meet both f and g, at least one of those pairs is disjoint from e. Retain that disjoint pair and insert e, making all other atoms singletons. This again refines P3, and its risk is bounded by R(Q4)+d_e. If e meets both pairs, no such disjoint retained pair exists. Because Q4 refines P3 and e lies in a single P3-cell, that P3-cell must contain both f and g, hence all four atoms. This gives exactly the stated exception. The lemma asserts a sufficient construction, not impossibility of other repairs in that exceptional case. QED.

In particular the exception is impossible when P3 has shape 2+2+2 or 3+2+1. The lemma is quantitative: it preserves the actual P3 rather than replacing it with an unrelated good three-cell partition.

## 3. A contained fine pair composes the three fine levels at factor two

**Theorem 2.** Suppose (P3,Q4) and (B4,S_e) are two adjacent witnesses with

\[
R(P_3)\leq tU_3,\quad R(Q_4)\leq tU_4,
\quad R(B_4)\leq tU_4,\quad R(S_e)\leq tU_5,
\tag{3}
\]

where Q4 refines P3 and S_e refines B4. If e is contained in a P3-cell, then

\[
\boxed{\tau_{345}\leq2t.}
\tag{4}
\]

If Lemma 1 has no exception, its Q4-prime and S_e can be attached to the same P3. Since d_e <= R(S_e) <= tU5 and U5 <= U4, (2) gives

\[
R(Q'_4)\leq t(U_4+U_5)\leq2tU_4.
\]

The other two levels retain their t bounds.

In the exceptional case P3 has one four-atom cell S and two singleton cells x,y. At most two of the four B4-cells can meet the two outside atoms x,y. Hence at least two whole B4-cells lie inside S. Merge two such cells, retaining the other B4-cells, to obtain an exact-three P3-prime. The total entropy of the merged cell is at most R(S), so

\[
R(P'_3)\leq R(B_4)+R(S)
\leq tU_4+R(P_3)
\leq2tU_3.
\tag{5}
\]

The original B4,S_e remain nested below P3-prime and retain their t bounds. This proves (4), including the exceptional shape. All arguments concern whole cells and are valid for noncontiguous witnesses.

The containment of e in P3 is a real hypothesis. The theorem does not infer it from three-cell and five-cell risk bounds alone. It therefore does not yet compare unrestricted tau345 with max(tau34,tau45) on every source.

## 4. What can be retained at capacity two

Suppose, in addition to (3), the same P3 refines an exact-two P2 with R(P2)<=tU2. In other words, the three-cell endpoint of the 3/4 witness is already in A3(t). This shared endpoint is a hypothesis, not a consequence of the existence of separate 2/3 and 3/4 witnesses.

If Lemma 1 applies directly, it retains P3, so P2 can also be retained. It follows that

\[
\boxed{\tau_{2345}\leq2t.}
\tag{6}
\]

In its 4+1+1 exception, retain the notation P3=S|x|y. The two-cell parent has one of two types.

**A 5+1 parent.** Suppose P2=(S union x)|y, or the reflected choice. After constructing P3-prime in (5), at most one of its three cells contains the isolated parent atom y. The other two whole cells lie inside S union x. Merge those two. This gives a two-cell P2-prime coarser than P3-prime and

\[
R(P'_2)\leq R(P_2)+R(P'_3)
\leq t(U_2+U_3+U_4)\leq3tU_2.
\]

Thus the complete chain P2-prime,P3-prime,B4,S_e has price at most 3t. This is an automatic ancestor repair for the 5+1 parent; no contiguity is required.

**A 4+2 parent.** The remaining possibility is P2=S|xy. If B4 refines this P2, the merge inside S in (5) also preserves that parent, giving the same factor-two construction. More generally, the second containment condition of threshold_sets.md Theorem 3 gives a factor-three chain whenever two whole cells of the constructed P3-prime lie within a P2-cell.

Only a specific crossed-ancestor arrangement can obstruct these repairs. Because B4 coarsens S_e by one merge, either:

1. its retained e is enlarged to a triple with one of x,y; or
2. it retains e and has a second pair joining one of the two atoms of S outside e to one of x,y.

In both cases the other outside atom is singleton. The two whole B4-cells inside S can be merged, but the resulting three cells consist of one cell wholly in S, one cell crossing S and xy, and one singleton in xy. No old P2-cell then contains two whole new three-cell cells. This is the precise point where the previous risk certificates stop; it is not a proof that another low-price hierarchy does not exist.

If neither of these crossing forms occurs, the parent repair above works. For example, if the additional B4 merge is xy, then B4 already refines P2. If it is wholly inside S, the same is true. A B4-cell containing both x and y and some of S is impossible here: only one merge is available after retaining the pair e, and e is wholly within S.

## 5. The interval-witness interface and one canonical residual

The independent interval-witness argument in interval_witness.md was checked. For an adjacent k/k+1 weighted-sum minimizer with positive weights, first choose the cheapest merge of the ordered fine-cell means. A cheapest pair can be chosen adjacent, including a zero-gap tie. Parent means are then nondecreasing in fine-mean order. The frozen affine report loss for leaf j has slope determined by

\[
\beta_j=\lambda\operatorname{logit}(q_{{\rm parent}(j)})
+\mu\operatorname{logit}(q_j),
\]

which is nondecreasing. Assigning atoms to the lowest frozen affine report cost therefore gives interval fine cells and interval parents. Equal beta values in this ordered configuration have equal fine and parent reports and hence identical affine lines; empty leaves are permissible at this intermediate step. Reoptimize reports, split fine interval cells to k+1, and split parents along whole fine cells to k. Both risks weakly decrease. For normalized weights, the sum of the two original ratios is at most 2 tau_adj, giving a joint interval witness at factor two.

This reduction is valid only for each adjacent problem. It does not establish that a full four-level optimum is interval, or that separately produced interval witnesses have common endpoints.

Under the additional common-P3 hypotheses of Section 4, suppose all displayed witnesses are intervals in the same original posterior order. Then the unresolved 4+2 ancestor configuration simplifies further. Up to reflection and relabeling in increasing order, it is

\[
\begin{aligned}
P_2&=1234\mid56,\\
P_3&=1234\mid5\mid6,\\
Q_4&=12\mid34\mid5\mid6,\\
B_4&=1\mid23\mid45\mid6,\\
S_e&=1\mid23\mid4\mid5\mid6.
\end{aligned}
\tag{7}
\]

To see this, the exceptional Q4 has two interval pairs covering the four-atom P3-cell, so these pairs are 12 and 34. An interval pair meeting both is necessarily e=23. The old P2 has an interval four-atom cell and an interval two-atom cell, so the four-atom cell is at one end. A triple enlarging e to an outside atom would skip atom 4 and is not an interval. The only interval second pair that crosses this ancestor boundary is 45. All other interval extensions of S_e stay within P2 and are already handled.

The natural containment repair of B4 in (7) merges 1 with 23 and gives 123|45|6. Its cells lie respectively inside, across, and outside the old four-atom parent. Thus the second containment step really has no certified pair to merge. Equation (7) is a combinatorial residual pattern, not a legal-source asymptotic counterexample or a claim that its risk inequalities can force divergence. A replacement of either the three-cell or fine-pair witness could still resolve it.

## 6. Independent check of the separate containment theorem

Theorem 3 of threshold_sets.md and its common-parent residual census were independently checked without a blocking issue.

- The first merge uses two whole Q4-cells inside a P3-cell, so its risk is at most t(U3+U4). If Q4 refines P2, this merge also preserves the parent.
- Without that common parent, the second merge is valid only under the stated two-whole-cell containment in a P2-cell. Its risk is at most t(U2+U3+U4). An intersection does not suffice.
- In the common-parent failure census, the unmodified parent cell must contain exactly one Q4-cell, and the split parent cell must contain three. If a P3-child there is singleton, the other two Q4-cells lie wholly in its sibling, so no residual remains.
- The remaining four-atom case is exactly two P3-pairs crossed by the unique local Q4 pair.
- For five atoms split as A of size two and B of size three, the triple pattern fails only when it contains one A atom and two B atoms. With two pairs, failure occurs only for a B-internal pair plus a crossing pair and an A singleton, or for two crossing pairs and a B singleton. The other allocations contain two whole Q4-cells in one P3-child.

These are proofs about arbitrary memberships. The interval specialization in Section 5 is imposed only after the separate interval-witness argument, and it remains conditional on shared endpoints.

## 7. Failed inference and exact remaining gap

The false shortcut would be: insert any low-risk finest pair into a low-risk middle chain, then keep its coarse ancestor. Lemma 1 shows exactly why pair insertion can fail locally: two middle pairs can both meet the desired pair. The alternative B4-based repair solves the 3/4/5 part when that fine pair lies inside P3, but can move a new cell across the old two-cell ancestor, as in (7). No bounded merge cost follows from the old ancestor entropy when only intersections, rather than whole-cell containment, remain.

Two distinct alignment requirements are still unproved in the unrestricted M9 problem:

1. the low-price 2/3 and 3/4 witnesses must be aligned to a three-cell partition with both a controlled coarse extension and a controlled four-cell refinement;
2. the low-price 4/5 witness's retained pair must either lie in a suitable such three-cell partition, or be replaced while preserving the same quantitative ancestor bounds.

Even after both properties hold, the explicit crossed 4+2 ancestor residual must be repaired or avoided. The new lemma removes every other specified fine-pair insertion obstruction, and the interval reduction narrows one residual to (7), but none of these facts establishes a global C or divergent tau2345/T.

One substantive next question is therefore whether the low-price 3/4 witness can force a bounded-risk replacement of the coarse ancestor or fine pair in the crossed-ancestor configuration, while also supplying the shared-three-cell alignment above. This should be addressed by an actual entropy exchange inequality, not by assuming flat or adjacent interval witnesses already form one hierarchy.
