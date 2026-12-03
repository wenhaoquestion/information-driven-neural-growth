# R3 unique formal independent review

Task: P09-R3-GENERAL-RECOURSE-COMPOSITION. Date: 2026-10-27.

Reviewer: `r3_unique_formal_review`, a separate agent that did not participate in the source proposal, proof construction, author checks, or preformal corrections. This is the batch's sole formal independent review. No additional reviewer was spawned. The review is of the stable inputs bound below, not an external-originality certification or a historical review of the entire project.

**Verdict: PASS.**

**Formal required corrections: blocking 0; scientific 0; wording 0. Total 0.** No proof-file revision was requested or performed during this review.

The frozen negative endpoint is met: for every sufficiently large real parameter (b), the displayed strictly interior seven-atom source has the exact values

\[
A_7=16e^{-b^3}/b>0,\qquad B_7=e^{-b^3},\qquad B_7/A_7=b/16\longrightarrow\infty.
\]

Thus no finite source-independent composition constant exists even at fixed (N=7). The conclusion uses the original unrestricted deterministic at-most Shannon TOTAL denominators and the fixed output factor 2 throughout.

## 1. Scope, method, and stop discipline

I read all eleven listed inputs, independently checked the source inequalities and entropy asymptotics, exhausted the required two-, three-, and four-cell output alternatives analytically, checked the final witnesses, and reconstructed the operation and token arguments. I also checked the general geometry note, including its separate abstract-family example and its conditional criterion.

`research/continuous_20261012/STOP.json` was absent at the start, at the hash check, and immediately before creating this record. The only file written by this reviewer is this `INDEPENDENT_REVIEW.md`. No frozen input, scientific manuscript, status file, global control, old source, or user chat was changed. No user chat was created or messaged.

Scientific numerical runs: 0. Parameter scans: 0. Training: 0. External searches: 0. Installations, uploads, and paid actions: 0. The executable checks were limited to text/file inspection and SHA256 metadata verification; no source entropy was evaluated numerically. All asymptotic and combinatorial checks below are analytic.

The four prior-source hashes were verified and the relevant source/scope passages inspected for bounded provenance and deduplication. Their earlier full acceptance and external originality were not re-reviewed. The present main proof is self-contained.

## 2. Independent source and denominator checks

With (w=e^{-b^3}), each of the first six masses tends to zero, including (we^{b^2}/b^2). Hence their sum is eventually less than one and the remaining mass tends to one. Every mass is strictly positive. For sufficiently large (b>16), (16w/b<w), while (\sqrt w>w) and (we^{b^2}/b^2>w); the remaining mass is larger as well. The stated smallest mass is therefore correct.

The posterior order follows from (e^{-2b^3}<b^{-2}<1/4<1-b^{-1}), then (e^{-b^2}<b^{-1}), and finally (e^{-2b^3}<e^{-2b^2}<e^{-b^2}). These comparisons hold on one sufficiently large real-parameter tail. All posteriors are strictly between zero and one. The added third atom is explicitly an original indivisible atom, with one-label mass (4w/b) and zero-label mass (12w/b); no execution-time atom subdivision is hidden in the construction.

The flat-report argument is valid for arbitrary finite (N). For a fixed interior report (q), the cross-entropy is affine in (x), with slope decreasing in (q). Ordered minimum-loss assignment therefore produces interval cells, with a consistent tie rule and empty reports discarded. Refit can only improve risk. Starting from an unrestricted optimum ensures equality with the original optimum. If fewer than (k) intervals remained, a nonsingleton interval with distinct posteriors would have a strictly improving split, contradicting at-most-(k) optimality. This establishes an exact-(k) interval optimum and nonempty (\mathcal F_k), without intervalizing a complete path or restricting the original competitor set.

Entropy concavity gives (R(P)\ge H_0=\sum_i m_i h(x_i)>0) for every partition, including every noncontiguous competitor. The baseline is retained: the fifth atom has minority mass (w/b^2), entropy logarithm (b^2), and (H_5\sim w). The other six singleton entropies are (o(w)), including (H_3=(16w/b)h(1/4)). Thus (H_0\sim w), rather than zero.

## 3. Independent entropy and output-family checks

The expansion (Mh(z/M)=z[\log(M/z)+1]+O(z^2/M)) applies whenever (z/M\to0); vanishing total mass is no obstacle. I checked the uses against the actual total and minority masses. In particular:

- For 123, the positive mass is (4w/b+w/b^2+o(w/b^2)), the total mass is asymptotic to (\sqrt w), and the logarithm is (b^3/2+O(\log b)). Hence (r(123)\sim2wb^2).
- For 34567, the negative mass is (13w/b+w/b^2+o(w/b^2)), against total mass tending to one, giving (13wb^2).
- For 345 and 3456, that negative mass is compared with (we^{b^2}/b^2), giving (13wb).
- The corresponding minority masses of 4567 and 567 are (w/b+w/b^2+o(w/b^2)) and (w/b^2+o(w/b^2)), yielding (wb^2) and (wb).
- Cells 12 and 1234 have positive masses asymptotic to (w/b^2) and (w), respectively, against (\sqrt w), yielding (wb/2) and (wb^3/2).
- Cells 2345 and 23456 have negative mass asymptotic to (w) against (we^{b^2}/b^2), yielding (wb^2). Cell 234567 has the same leading minority mass against mass tending to one, yielding (wb^3).
- Cell 234 has mass (2w+16w/b) and posterior tending to (1/2), giving (2w\log2). The small minority fractions of 23 and 34 give (O(w\log b/b)=o(w)). Cell 67 has minority mass (we^{-2b^2}+O(w^2)) and entropy (o(w)).

These calculations verify all entries used in THEORY's cell table. The pair lower bound for cuts 5 and 6 is also valid: (r(15)\sim we^{b^2}b/2), and adding atoms to a cell cannot reduce its risk below that of a subset.

For two cells, all six cuts were checked. Relative to (wb^2), the cut-3 value tends to 3, cut 2 tends to 13, and cuts 1,4,5,6 diverge. The ratio (13/3>2) is strict. Therefore, eventually,

\[
U_2\sim3wb^2,\qquad\mathcal F_2=\{\{3\}\}.
\]

For three cells, the fifteen cut pairs are covered without an omitted case. Pairs 14,24,25,26 have risk coefficients (1,3/2,27/2,27/2) at scale (wb); pairs 12,13,15,16,23 are of order (wb^2); pairs 34,35,36 contain 123; pairs 45,46 contain 1234; pair 56 contains 15. The singleton entropies do not change these leading orders. Thus the strict factor-2 decisions give

\[
U_3\sim wb,\qquad\mathcal F_3=\{\{1,4\},\{2,4\}\}.
\]

For four cells, (145=1\mid234\mid5\mid67) and (146=1\mid234\mid56\mid7) both have risk asymptotic to (c_0w), where (c_0=1+2\log2) and (r(56)\sim w). The exclusion is exhaustive for interval outputs. An (O(w)) partition must leave atom 1 singleton. Atom 5 cannot share with any of 2,3,4,7, since the pair costs have orders (wb^2,12wb,wb,wb), respectively. Interval contiguity also prevents a cell containing 7 from containing 2,3,4 while omitting 5. Of the remaining three cells, two must contain separated 5 and 7; all of 234 must occupy the third, and 6 must join 5 or 7. Hence precisely 145 and 146 survive, and all other interval four-cell risks divided by (w) diverge. Consequently

\[
U_4\sim c_0w,\qquad\mathcal F_4=\{\{1,4,5\},\{1,4,6\}\}.
\]

This does not exclude all low-risk noncontiguous partitions. I separately checked the example (1\mid2346\mid5\mid7): its coefficient is (1+3\log3-2\log2>c_0), but its risk remains (O(w)). The manuscripts correctly distinguish this fact from the interval-output exclusion. The general flat-report lemma, not a false enumeration of noncontiguous states, supplies the original (U_4).

For the final outputs, (Q_5=1245) has risk (H_0+d_{34}+d_{67}\sim w), and (Q_6=12345) has risk (H_0+d_{67}\sim w). Nonnegative merge gaps satisfy (d_{34},d_{67}=o(w)). The unrestricted sandwich (H_0\le U_k\le R(Q_k)) proves (U_5\sim U_6\sim w) and eventual factor-2 membership of these actual outputs. No unproved uniqueness at capacities 5 or 6 is used.

Only finitely many comparisons are involved, with strict limiting margins at each inclusion/exclusion. A single finite threshold (b_0) therefore exists for every real (b\ge b_0). A numeric value of (b_0) is unnecessary for the frozen asymptotic endpoint; no parameter was selected by testing.

## 4. Exact independent and serial fees

An E moves exactly one permanent boundary token from cut (j) to cut (d) and charges (|z_j-z_d|), where (z_j=\sum_{i\le j}m_i). Thus the cumulative charge of an individual surviving token is at least its displacement between any two completed outputs. This remains true with arbitrary finite reversals, repeated crossings, or S timing.

At the first output the sole old token is at 3. Its possible sites at a three-cell output are 1,2,4, with distances (w+16w/b,16w/b,w). For (b>16), every first stage therefore costs at least (16w/b). The path (3\xrightarrow{S_4}34\xrightarrow{E_{3\to2}}24) attains this: its E acts on adjacent cells 123 and 4, truly merges 1234, and moves exactly atom 3. Hence (a_2=16w/b>0).

The independent edges (14\to145\to1245\to12345) are each single S operations between certified outputs. Nonnegative charges give (a_3=a_4=a_5=0), so (A_7=16w/b) exactly. The first edge's minimizing endpoint 24 differs from the next independent edge's starting endpoint 14, as allowed only in (A_7).

For an arbitrary complete legal path, the same initial token must survive to the actual four-cell output 145 or 146. Its possible sites there are 1,4,5,6. The least displacement from 3 is exactly (m_4=w); the distance to 1 is (w+16w/b), and those to 5 or 6 are larger than (w). This gives (B_7\ge w) over all allowed operation sequences. It neither imposes an E-count budget nor assumes shortest stages, monotone motion, or specific last outputs.

The displayed shared path (3\to13\to14\to145\to1245\to12345) attains (w). Its initial token moves from 3 to 4, the token born at 1 remains distinct, and later tokens are born at 5,2,3. Each of four stages has exactly one S. The unique E merges 23 with 4567 into 234567, then resplits at 4. Every later step is a genuine split: 567 at 5, 234 at 2, and 34 at 3. No boundary is replaced or reset. Outputs are the actual next-stage states, with completed transactions and no leftover buffer. Therefore (B_7=w) exactly.

## 5. Real merge, residence, and denominator clock

The shared witness's E has exact before/merge/after risks

\[
H_1+r(23)+r(4567),\quad H_1+r(234567),\quad H_1+r(234)+r(567).
\]

They have respective orders (wb^2,wb^3,wb). All use original (U_3), including the real two-cell merge. Initial (P_2) first uses (U_2); on stage entry the unchanged (P_2) immediately uses (U_3). The later inherited outputs use (U_4,U_5,U_6) on entry. The entry ratios are (3b(1+o(1))) in the first stage and (b/c_0,c_0,1), respectively, in the next three. The shared E merge divided by (U_3) is asymptotic to (b^2). These are reports, not a hidden transient factor-2 requirement.

The initial S raises complete residence from 2 to 3. E then uses counts (3,4,4,3,2,3,3) through preparation, merged routing, old-cell retirement, new-cell preparation, and resplit. Buffer creation still serves the pre-E partition; merge submission and subsequent preparation serve the true merged partition; resplit serves the post-E partition. The maximum is 4 in that stage. Later S operations reach 4,5,6 cells, respecting the four ceilings 4,5,6,7 and giving global peak 6. The independent first-stage witness likewise has peak 4 and the stated exact E risks, all under (U_3).

The manuscript separates source access, exact risk comparisons, prefix statistics, reports, token metadata, routing, and storage from mass, E count, S count, and resident cell objects. It does not claim those offline costs are free or measured as runtime. No transient optimum, trained algorithm, or network advantage follows from this witness, and none is asserted.

## 6. Auxiliary geometry and conditional criterion

The ordered matching formula (G1) is correct. On any local path, deleting the one born token's final site leaves the order-preserving destinations of the old tokens, and total variation bounds their costs. For attainment, right-moving tokens processed right-to-left and then left-moving tokens processed left-to-right always have destinations strictly between their neighboring boundaries. Each move is one legal E, followed by a final S at the omitted destination. The common-site omission can be replaced by an omission in (Q\setminus P): the matching path from an unmatched common target ends outside (P), can be replaced by self-matches, and can then be sorted without increasing absolute-distance cost.

The prefix imbalance identity (G2) counts actual crossings of each internal mass edge. The resulting local distance is independent of arbitrary display labels. The gluing proof in (G4) carries actual ordered identities through committed stage endpoints, so minimizing over shared geometric outputs genuinely gives an attainable complete path. It is not merely a sum of incompatible independently minimized stages. The action bound, all-E-before-S residence bound, and merged-risk accounting in Section 4 follow from that construction.

The abstract (N=6) example also checks out: its independent fees are (0,0,\epsilon); choosing shared middle output 12 costs (1/6+\epsilon), while choosing 34 costs (1/3+\epsilon). Thus its stated exact ratio holds for those abstract families. The note explicitly supplies no Shannon realizability for them, and the main source-level conclusion does not rely on that example.

For the conditional criterion, I checked the coefficient bound

\[
|C_P(e)-C_T(e)|\le |P\setminus Q|\le\min(k-1,N-k-1),\qquad
D_N=\sum_{k=2}^{N-2}\min(k-1,N-k-1)=\left\lfloor (N-2)^2/4\right\rfloor.
\]

Both fixed-mask objectives are minima of finitely many nonnegative integer linear forms with these bounded coefficients. If (A(w)=u\cdot w), zeroing the support of (u) in an auxiliary weight vector and using the assumed zero-cost composition property gives a shared coefficient vector supported there; this proves (B(w)\le D_NA(w)). Conversely, failure at a nonnegative vector (t), followed by (t+\epsilon\mathbf1), yields positive denominators tending to zero and a numerator tending to a positive value whenever the positive domain is nonempty. This proves the stated equivalence for a fixed abstract family system.

Zero edge weights are algebraic contractions only. Holding a family mask fixed while changing masses does not establish that it remains a Shannon factor-2 mask. The note explicitly retains that condition and does not assert an unconditional positive Shannon theorem. Its earlier outstanding-work paragraph is an author chronology, followed by a conditional operation check of the later seven-atom proposal; the main integrated THEORY supplies the completed source certification. No correction is required for that scope separation.

## 7. Provenance, retained corrections, and limits

The M15 source inspected here is the six-atom precursor with the same entropy scales, before the specified third atom is inserted. Its factor-2 outputs permit zero-cost independent refinements, so it cannot itself establish a positive-denominator R3 result. R3 recomputes the changed denominators and output families; arbitrary padding is not used. The bound R1 proves on four cut sites at (N=5) and the transient result R2 proves for its own five-atom source do not supply or contradict this seven-atom separation.

FAILED.md and RESOURCE_LEDGER.json retain two preformal author correction items: one cut-set/partition transcription correction that also repaired the displayed path, and one provenance-terminology clarification. In particular, 145 is (1\mid234\mid5\mid67), while 146 is (1\mid234\mid56\mid7); the latter cannot reach 1245 by one S. The reviewed current path uses 145 correctly. These recorded author-stage corrections are not formal required corrections raised by this review and have not been erased or reclassified.

The result negates comparison to the independent optimum sum. Since both fees tend to zero, it does not negate an unrelated absolute (O(1)) mass allowance with (O(N)) actions. External originality, whole-history acceptance, practical quality/scale/total-cost obligations, and neural-training claims remain outside this review. None is certified by this PASS.

## 8. SHA256-bound reviewed inputs

All eleven actual digests below matched the corresponding frozen/scientific entries in STATUS.json at review. The embedded protocol digest in DISPATCH.json also matched OPERATION_PROTOCOL.md.

| Input | SHA256 |
|---|---|
| QUESTION.md | `b16642a4f99d737ebb2fc708da3dc7a43359ee8fce415208d5309c970770a380` |
| OPERATION_PROTOCOL.md | `beb4fc8233e62ff341223c3db778985039abbd30c21c4b4bc3080c1324f9a6b7` |
| DISPATCH.json | `08ab7732eeedae606c602c0d3e52ee6d820b4ed99cfd669b473c5a7a1d335bb6` |
| DISPATCH_MESSAGE.md | `e9e60c3d03919508e5885a708f47e39db72ef973b26a28510b0fb08ecddb51b0` |
| THEORY.md | `da9a00109ce5633e5373c3b365574f00877805b161fb1ab74b6d2e395d6e1f84` |
| RESULT_ZH.md | `de06bcea39b10d5f98bd526ed583490a6464712fb6bc0d61b80c7da9925d7d7b` |
| AUTHOR_COUNTEREXAMPLE.md | `28d11b5d7fc68180a899703f15586f2af22c96abb28d61c3606a619104e0f941` |
| AUTHOR_GEOMETRY.md | `56b5ba735f2de8ebd314139f8d2981959135ddbfac0cce3d22b6857b1a868dc8` |
| FAILED.md | `eea59cdc373bd44b6e3e9afdf1480a8ade5498f2749e8f52bbf93384e783dbe1` |
| SOURCE_BINDINGS.json | `d253d77c7a279825ca7f2f033e80e406cf26bdcbaf75988ef8dd28502dd1a45b` |
| RESOURCE_LEDGER.json | `b6f6e0b8db48cfa3d8af799a6f9d345cff7d933a776772e0c15eb54f43f561ff` |

All four actual prior-source digests matched SOURCE_BINDINGS.json. Paths below are relative to the workspace root.

| Bound old source | Verified SHA256 |
|---|---|
| research/pivot_20261024/M_mainline_theory/round15_costly_middle/THEORY.md | `3bdf4e05c4337ce9706388d0921a2399738d96b5742df4e53f86ea472ad6fb6d` |
| research/pivot_20261024/M_mainline_theory/round15_costly_middle/RESULT_ZH.md | `9e8e276d2d4d9bbd5dfd89bfc15ffc7a0050afc03ede804548f7f66370724077` |
| research/pivot_20261024/R_paid_structural_recourse/round1_five_atom_composition/THEORY.md | `d24c90dd3f531b067c46ca03032476e6aaec9e8cc1cb4a013806245aae75d530` |
| research/pivot_20261024/R_paid_structural_recourse/round2_all_path_transient/FINITE_COROLLARY.md | `8dddff2f8820209feaadd5a59b9c7e0bc7d29f8e1dbb867ed0f1c8c0f81428f3` |

This record binds the reviewed contents; a later scientific edit requires explicit handling in this same unique review record. The record's own final SHA256 is reported separately to the parent for the final manifest, avoiding a self-referential digest.
