# R4 unique formal independent review

P09-R4-ABSOLUTE-RESOURCE-PATH · 2026-10-27.

**Verdict: PASS — verified substantive general-N partial science only. The frozen absolute-mass/linear-operation main question remains UNRESOLVED.**

This is the batch's single formal independent review, by an agent that did not participate in the author proofs. No second reviewer was spawned. The review covers the 12 inputs bound in Section 8 and the relevant statements in the three prior sources bound in Section 9. The reviewer wrote only this file. STOP.json was absent at entry and at the final pre-write check.

Required corrections: **0 blocking; 0 scientific; 0 wording; 0 total.** No scientific file or frozen input was changed during this review. The author-stage cardinality-recovery pressure test remains recorded as an author pressure test, not a formal-review correction. PASS does not certify external originality, the full historical project, computational efficiency, training advantage, or resolution of any wider project obligation.

## 1. Accepted result and preserved quantifiers

For every legal source and every N≥5, the exact-optimum construction gives one complete legal path with

\[
R(P_k)=U_k\quad(2\le k\le N-1),\qquad
M\le\frac{N-3}{2}(1-m_1-m_N),\qquad
J\le\left\lfloor\frac{(N-2)^2}{4}\right\rfloor,
\qquad S=N-3.
\]

Both resource bounds hold on the same executed path. Consequently the stated bound Θ(source)≤(N−3)/2 is valid. Its dependence on N is essential to the claim as proved: it supplies neither an absolute mass constant nor a linear operation guarantee.

The supplemental epoch construction is also verified, including its source-dependent bounds and selection of one whole construction to obtain the common mass ceiling together with J≤min{D_N,T}. The controlled clone lift and fixed-affine-copy calculation are verified as bounded anti-amplification evidence. Neither is an R4 negative endpoint.

The original unrestricted deterministic at-most-k TOTAL-risk minima remain the denominators. Strictly positive masses and strictly increasing interior posteriors are retained. The fixed quality factor remains 2; achieving factor 1 in the first construction does not change the admissible model. No restriction involving A_N is introduced. The definition of Θ remains an infimum. Existence of the displayed witnesses is proved without assuming that the general joint infimum is attained.

## 2. Strict Monge inequality and cardinality recovery

The accepted flat-report argument is used only to identify an exact-k interval optimum attaining the original U_k. Fixed-report binary cross-entropy is affine in the posterior, with slope decreasing in the report. Ordered minimum-loss assignment and refitting therefore preserve the unrestricted optimum. Strict posterior order gives a strictly improving split of any nonsingleton interval; an at-most-k optimum thus has exactly k cells. Also U_k≥H_0>0.

For a<b<c<d, decompose the outer interval into three nonempty consecutive blocks. Their positive masses and strictly increasing posterior means give u<q<z throughout the interpolation square. The mixed derivative in THEORY (4) is

\[
-\frac{lr(u-q)(z-q)}{(v+sl+tr)q(1-q)}>0.
\]

Integrating gives the claimed strict inequality c(a,d)+c(b,c)>c(a,c)+c(b,d). The sign, the TOTAL-risk convention, and strictness at the square's boundary all check: the positive middle mass keeps q strictly between u and z.

The tail-exchange argument correctly acknowledges that a single exchange can alter the two separate path cardinalities. Replacing nested edges (a,d),(b,c) with (a,c),(b,d) and swapping suffixes preserves two increasing 0-to-N paths, their total edge count 2k+1, and vertex multiplicities. It strictly decreases total risk. The potential decrement is exactly 2(b−a)(d−c)>0, so the nonnegative integer potential terminates the procedure.

At termination, take two successive common vertices. Two consecutive exclusive vertices of the same color in their union would form an edge strictly inside an edge of the other color. Thus the exclusive vertices alternate. The two local edge counts differ by at most one. Their combined local edge count has the parity of the number of exclusive vertices, so an odd total edge count implies an odd number of blocks with local difference ±1. Entire subpaths can be exchanged independently at common endpoints. Choosing their signs to sum to 1 recovers exactly k and k+1 edges while preserving the improved combined risk. The resulting contradiction with U_k+U_(k+1) is valid.

This verifies the difficult claim for every pair of consecutive exact interval optima. The proof does not compare an incorrectly sized intermediate path directly with U_k or U_(k+1), and its mathematical comparison paths are not treated as legal execution states.

## 3. Fixed-current compatibility and the exact-optimum path

Fixing the actual current optimum P_k before maximizing overlap is sufficient and necessary for the claimed induction. The finite set of next-layer optima contains an overlap maximizer.

For a zero-difference block, exchanging its restriction preserves each global cardinality. The two cost changes are opposites, so optimality forces equality. If its internal cuts differed, replacing Q's block with P_k's would increase common cuts without deleting a common cut. This rules out a nontrivial zero-difference block.

For a +1 block and a −1 block, simultaneous replacement likewise preserves cardinality and forces zero total cost change. The −1 block contains a P_k internal cut; replacing the pair introduces that common cut while preserving all existing common boundaries. This contradicts maximal overlap. Since all block differences sum to 1, exactly one nontrivial block remains, with Q having one extra cell. Alternation then forces

\[
b_1<a_1<b_2<\cdots<b_c<a_c<b_{c+1}.
\]

The union has k+c cut sites, so c≤min{k−1,N−k−1}. This is a statement about every fixed current optimum, not an independently selected compatible pair at each stage.

In mass coordinates, the left and right matching costs telescope to

\[
L+T=z_{b_{c+1}}-z_{b_1}\le z_{N-1}-z_1=1-m_1-m_N.
\]

For c>0 both directional matchings use c nontrivial moves; choosing the cheaper costs at most β/2. For c=0 the single S suffices. Left moves processed left to right, or right moves processed right to left, always place the moving token strictly between its current neighbors. Thus each move is one permissible E with a true merge and resplit, and the omitted endpoint cut can be born by the final S. Common tokens stay fixed; no existing token is crossed, replaced, or deleted.

Induction from one initial P_2 gives actual shared outputs and permanent token continuation. Summing the actual stage charges includes all repeated cross-stage motion. Algebraically,

\[
\sum_{k=2}^{N-2}\min\{k-1,N-k-1\}
=\left\lfloor\frac{(N-2)^2}{4}\right\rfloor.
\]

Here the new interlacing proof bounds the number of executed E transactions itself. It does not mistake the prior geometry note's edge-crossing coefficient for an operation count. The final inequality D_N/(N−3)≤(N−3)/2 is correct at N=5 by the floor and for N≥6 by (N−2)^2≤2(N−3)^2.

## 4. Minimum injections and delayed rebuilding

For a minimum-cost ordered injection of old cuts A into a larger target set B, an unmatched target u cannot lie in any closed old-token motion span. Reassigning that old source to u strictly reduces its distance, since u differs from the matched target and all atom masses are positive. The resulting injection may be unordered, but sorting an absolute-distance matching cannot increase cost. This contradicts minimality. The proof covers u equal to an old source site, and gives V∩A=∅.

Therefore early-born unmatched cuts are fixed tokens outside every eventual old-token motion span. With ordered old targets, processing right movers from right to left and then left movers from left to right is legal even with those fixed tokens present. The cost is exactly the injection displacement, with at most a−1 E actions at an anchor of capacity a.

The future anchor P_b is selected by a compatible exact-optimum chain starting from the actual current P_a. Tracking only the a−1 old anchor tokens in that comparison chain supplies an ordered final injection. Their endpoint displacement is bounded by their cumulative motion, hence by β(b−a)/2. Minimizing over injections preserves that bound. This step does not assume compatibility of arbitrary independent endpoint choices, and the unexecuted chain is a proof certificate with separately acknowledged computation/storage costs.

At each early stage t<b, the actual cut set A∪{v_1,…,v_(t−a)} has exactly t−1 distinct cuts and refines P_a. The first-halving definition gives R≤U_a≤2U_t. At the final stage b−1→b, the old tokens move legally while all early births remain fixed, then the last unmatched site is born. This commits the actual exact P_b. The b=a+1 case has no early births and is covered. After the last anchor, S-only refinements remain admissible by the absence of a further halving.

Epoch mass bounds telescope to β(a_L−2)/2, operation counts sum to T, and the full path has exactly N−3 births. Strict halving implies 2^L<U_2/U_(a_L)≤U_2/U_(N−1) when L>0; the stated floor-log bound is a valid, slightly loose integer bound, including exact-power endpoint cases. L=0 is handled separately and gives M=J=0.

Both full constructions independently satisfy the mass ceiling β(N−3)/2. Selecting the entire construction with the smaller operation upper bound therefore legitimately gives J≤min{D_N,T} on the same path. No independent-witness mixing occurs. No universal bound on the source entropy ratio, no capacity-doubling claim, and no universal nested factor-2 hierarchy is inferred.

## 5. True merges, serving risks, residency, and stage clock

For the exact-optimum construction, E runs before S on k complete cells. Its resident counts are k,k+1,k+1,k,k−1,k,k; the final S reaches k+1. The epoch rebuild uses the same sequence with k=b−1. Hence both constructions satisfy W≤K, stronger than the frozen W≤K+1, and have global peak at most N−1. Comparison paths, metadata, and candidate calculations are not hidden resident model copies.

For every executed E, the before, real merged, and resplit risks are respectively R(P), R(P)−r(A)−r(B)+r(A∪B), and R(P)−r(A)−r(B)+r(A′)+r(B′). Buffer creation serves the pre-state. Merged-route submission, sequential retirement, and report preparation serve the true merge. Resplit commits the post-state. An S serves its old state until refinement commits. Thus all repeated serving states are assigned their proper risks, and outputs have no unfinished transaction or buffer.

The initial state uses U_2. Every stage entry immediately switches to its original new-capacity U_K, and that denominator applies to inherited outputs, true merged states, buffer repetitions, and S states. In particular, the temporary reduction in active cell count never changes the denominator. The generic exact formulas and the ordered construction determine the full risk log for any input source. No constant normalized transient guarantee is claimed or needed; R≤H(Y) is only an absolute-risk observation.

Source access, exact optimum selection, entropy evaluation, overlap search, rejected candidates, endpoint certificates, risk-drop tests, injection optimization, prefix statistics, reports, token data, routing, and logs remain separate offline resources. The ledger does not turn M or J into a total running-time, memory-bit, or physical-write bound.

## 6. Lower-source checks and restricted failure evidence

The cloning lemma preserves every unrestricted at-most-k minimum in the equal-posterior auxiliary source: assign identical children together to a minimum-loss existing report and refit, yielding a valid deterministic original-source assignment without increasing risk. No fractional original atom is admitted.

For fixed masses, changing every posterior by at most δ≤1/2 changes each partition's TOTAL risk by at most h(δ), uniformly over partitions and the number of clones. Taking minima gives the same bound for U_k. Singleton weighting gives the H_0 bound. The binary entropy modulus used in this argument follows from decreasing h′ and reflection. Therefore each factor-2 or 2H_0 gap is preserved when 3h(δ) is smaller than its original positive margin.

The required R3 gaps are supported by the bound R3 THEORY: F_2={3}; the relevant forbidden cell risks r(12),r(45),r(567) have order wb while U_4 has order w; the five selected outputs have strictly positive factor-2 margins; and R(P_6)∼H_0∼w. In the equal-clone source, an internal clone-block two-cell cut has risk at least the original cut-6 risk. For a four-cell output containing cut 2 or 3, either cut 1 is absent and 12 shares a cell, or cut 4 is absent and 45 shares a cell, or both cuts 1 and 4 are present and the final cell contains 567 with every clone. This proves the claimed uniform exclusions.

A single positive δ independent of N can preserve all these finite strict margins. The specified perturbations then give positive indivisible masses, total mass one, and strictly ordered interior posteriors for every N≥7. Their initial F_2 is exactly {3}, and F_4 excludes cuts 2 and 3. Thus the original token must move at least w on every complete path and at least one E is required. The displayed S/E sequence pays exactly w once; its P_6 satisfies R≤2H_0, so all later refinements are accepted. Its S count is N−3. Both lower bounds apply to every path and the witness attains both, establishing exactly Θ_N=max{w,1/(N−3)}. Its own S-before-E first stage correctly permits peak W=4=K+1; this is not confused with the stronger W≤K of the two upper constructions.

For a fixed proper affine embedding with upper endpoint c<1, the intrinsic entropy and total label entropy both converge to h(c)>0, so eventually every interval partition is accepted. For c=1 and a>0, the isolated first atom contributes ∼√w h(a), while the rest contributes ∼(1−a)wb^3=o(√w); hence cut 1 reaches R<2H_0 and admits S-only completion. The strict-order and interior conditions survive both cases. These calculations are correctly limited to fixed proper affine copies and do not cover parameter-dependent embeddings, nonlinear changes, or other growing mechanisms.

The clone lift has bounded Θ and the affine copies eventually have zero recourse. They are explicitly retained as failures of particular amplification routes, not substituted for the required N-growing all-path divergent lower family. The failed-route and author pressure-test records remain intact.

## 7. Review method and outstanding obligations

This review used text reads, analytic reasoning, and SHA256/file-equality checks only. Scientific numerical evaluation, parameter scans, simulation, training, external searches, installations, paid actions, and uploads performed by this reviewer: all 0. No user chat was created or messaged, and no global control file was edited. Author resource-zero declarations were checked for consistency with the delivered record; this is not a forensic audit of unrelated historical activity.

The proof resolves the stated partial results. The frozen main problem still requires either absolute constants C_M,C_E for one full path on every source, or a genuine N-growing source family with Θ→∞ over all legal paths. The delivered arguments prove neither endpoint, and all outcome files consistently say so. Formal PASS means the partial mathematical claims and their operation/resource accounting survive this review.

## 8. Exact bindings of the 12 reviewed inputs

All paths below are relative to `research/pivot_20261024/R_paid_structural_recourse/round4_absolute_resources/`. Each actual SHA256 matched STATUS.json at review time. STATUS itself was read for binding and state verification but is not one of these 12 scientific/frozen inputs.

| Input | SHA256 |
|---|---|
| QUESTION.md | `9e13d98b118eefa979ddfd56917673c1ea43700e1db2de05088e15a131fd9d1b` |
| OPERATION_PROTOCOL.md | `beb4fc8233e62ff341223c3db778985039abbd30c21c4b4bc3080c1324f9a6b7` |
| DISPATCH.json | `53c2c591e420a39a9095914197cd88fd97d69456dc3ff8cde2b25c53fc5dc2fa` |
| DISPATCH_MESSAGE.md | `9916bc405c246be3c0579312b4099cfebf866f4d9a0137a79e3b734c65399be0` |
| THEORY.md | `7850b1da806d55666c3fd3dc4c64f17e831ea479f610372a3f1856fd023a548b` |
| RESULT_ZH.md | `27230cb4db2f263370af26d7c401e5a9f6de080013d6bc51f0eff98ddd4579b3` |
| AUTHOR_UPPER.md | `b429feed21aa5c9983ba2e0ba7a715aeb10420d051475f15c2c53eb822a085eb` |
| AUTHOR_EPOCH.md | `a085c8b7e2cebc1b1b71f1ab416407d4d329e210534125be65b50903516db7c9` |
| AUTHOR_LOWER.md | `8423f3b5d0231e7db56069b4b3c9db0b4e8b6b5d12d982b65c7ac2b1867ef874` |
| FAILED.md | `63befb60e4bbaa391ad30ec8950491976561ec5cf85f9ff06a3e978b1d6191fa` |
| SOURCE_BINDINGS.json | `ea64a36b76ccd682a06429b7725752b5ce5c64140356e572c961ddc229b88645` |
| RESOURCE_LEDGER.json | `2f772d8e3ddc7ce949f4557ef3a7e5b364a2c63c78df353887d6bc60cc7348e0` |

## 9. Verification of the three old source hashes

Each actual digest below matched SOURCE_BINDINGS.json. Source paths are relative to the workspace root.

| Prior source | SHA256 | Relevant use checked |
|---|---|---|
| research/pivot_20261024/R_paid_structural_recourse/round3_general_composition/THEORY.md | `da9a00109ce5633e5373c3b365574f00877805b161fb1ab74b6d2e395d6e1f84` | Original flat denominator argument, legal R3 source, strict masks/gaps, selected later outputs, bounded single-E precursor |
| research/pivot_20261024/R_paid_structural_recourse/round3_general_composition/AUTHOR_GEOMETRY.md | `56b5ba735f2de8ebd314139f8d2981959135ddbfac0cce3d22b6857b1a868dc8` | Ordered transport schedule, actual token gluing, residency/risk clock, distinction between crossing coefficients and E counts |
| research/pivot_20261024/context_reset_20261027/recourse_intake.md | `c847fc59cbbbc07bb5777419572ada8ed1e316bb3a90202e01661e6fa1b20f89` | Bounded prior-work scope, cumulative charges, unchanged representation and cost obligations |

The R4 OPERATION_PROTOCOL.md was additionally compared byte-for-byte with R3's OPERATION_PROTOCOL.md and is identical. All frozen inputs retain their declared hashes. The reviewer requests no correction; the review file is the sole new artifact of this formal review.
