# R8 unique independent formal review

Task: P09-R8-APPROXIMATE-STEP-REPAIR. Review date: 2026-10-28 UTC.

**Verdict: PASS.** The stable draft proves the complete negative endpoint of the frozen universal local-repair question. For every integer a≥3 it supplies a legal normalized source with N=2a, an actual old state P_a attaining the original unrestricted U_a, and

\[
\left\lceil\frac{2(a-1)}3\right\rceil
\le J_{\rm step}(P_a,a)\le a-1,
\qquad J_{\rm step}(P_a,a)>(a-1)/2.
\]

The weaker strict half bound in THEORY.md and RESULT_ZH.md is correct. The stronger integer bound retained in AUTHOR_GEOMETRY.md is also correct. The lower bound covers all qualified factor-two targets and every finite legal physical schedule, including S before E, interleavings, revisits, new-token movements, and unrestricted moved mass.

This reviewer did not participate in constructing the proof, did not edit any scientific input, and did not recruit another reviewer or author. This is the one allocated R8 formal review. At intake STATUS.json had `formal_reviews: 1`, `status: unique_formal_review_in_progress`, and an empty formal-correction list; no INDEPENDENT_REVIEW.md existed. That count allocated this review and did not denote an earlier completed review.

## 1. Authority, scope, and disposition counts

The first check found no live `research/continuous_20261012/STOP.json`. The current CONTROL.json records active RESUME13_AFTER_PAUSE, `research_paused: false`, and this task among its running task IDs. Live STOP was checked again before writing and remained absent at 2026-10-28T07:27:12.267926+00:00. Any future live STOP or newer direct human pause retains priority. Historical R7 pause wording was treated as historical, not edited.

All four frozen inputs and all eight scientific inputs listed in STATUS.json were read in full. The six SOURCE_BINDINGS.json files were read boundedly for their declared roles: R7 theory/failure/acceptance, R6 result and execution/scope sections, R4 result and execution/accounting sections, and R4 AUTHOR_EPOCH injection/execution/accounting sections. Their whole-file hashes were recomputed. R3–R8 protocol bytes were compared directly, not merely inferred from matching advertised hashes.

| Review disposition | Count |
| --- | ---: |
| Unique formal reviews completed in this task | 1 |
| Blocking issues | 0 |
| Required scientific corrections from this review | 0 |
| Required wording corrections from this review | 0 |
| Unresolved formal-review issues | 0 |
| Scientific failure increment | 0 |
| Preformal author-correction groups retained | 3 |
| Reported operational capacity interruptions retained | 1 |

This is an independent analytic document review, not a proof-assistant kernel certificate, a new scientific round, a global historical review, or an originality search. Only this review file is written by the reviewer.

## 2. Source and finite-parameter audit

I checked the source definition in THEORY.md (2)–(4) against the three author notes. With fixed N, L_i=t^(N+1−i), x_i=e^(−L_i), z_1=L_1^(−2), z_i=c_(i−1)/L_(i−1), w_i=z_i e^(L_i), and T=Σw_i give finite positive real masses m_i=w_i/T. For every finite t>1, they sum to one and the posteriors are strictly ordered interior points. Thus H_0>0. The use of raw masses is solely the identity r(A)=F_t(A)/T; neither TOTAL risk nor the singleton entropy baseline is replaced.

For singletons, multiplying the Shannon expansion by w_i yields

\[
F_t(\{i\})=z_iL_i+z_i+O(z_i e^{-L_i})\to0.
\]

For every i<j, including i=1 and pairs involving the last atoms, z_i/z_j→0 while w_j/w_i→0. The polynomial z ratios cannot counter the exponential separation of the w values. Hence Z∼z_j, W∼w_i, log(W/Z)=L_i+O(log t), and

\[
F_t(\{i,j\})\sim z_jL_i
=c_{j-1}t^{j-i-1}.
\]

The entropy expansion error is negligible because Z/W→0. The exponent is correct: adjacent pairs converge to c_i, while every nonadjacent pair diverges. All these limits fix N before choosing t; no unproved uniform error in growing N is needed.

At each fixed a, only finitely many singleton and pair conditions occur. Their limits therefore justify the least integer t≥2 satisfying the main draft's nonstrict singleton/pair tolerances ε=1/(100a) and strict nonadjacent barrier >8a. This least integer exists even though no threshold is computed. It defines an actual finite source for each a, not a numerical search or an efficient encoding claim. The geometry note's strictly smaller auxiliary tolerance inequalities are sufficient as written; its integer conclusion also holds for the main draft's nonstrict finite choice, as checked below.

Concavity of h gives the exact homogeneous inequality F(A∪B)≥F(A)+F(B) for disjoint nonempty sets. All terms are nonnegative. Therefore any cell containing a nonadjacent pair has raw risk >8a. This excludes all noncontiguous cells of size at least two and all cells of size at least three, not only long intervals.

## 3. Original unrestricted at-most denominators

Write d=a−1 and let P=12|34|…|(2a−1,2a), Q_*=1|23|45|…|(2a−2,2a−1)|2a. Their raw costs satisfy

\[
4a-a\varepsilon\le\mathcal F(P)\le4a+a\varepsilon<8a,
\qquad
\mathcal F(Q_*)\le d+(a+1)\varepsilon<a.
\]

Every unrestricted deterministic partition with a bad cell loses to these witnesses. Without a bad cell, all cells are singletons or adjacent pairs. At most a cells covering 2a atoms requires exactly a adjacent pairs; the unique cover is P. Thus TU_a=F(P), with uniqueness up to display labels, against every original at-most candidate.

At capacity a+1, a good candidate has either a cells, hence is P and loses to Q_*, or a+1 cells with d pairs and two singletons. If p pairs start at odd indices, its raw cost is at least d+3p−dε. For p≥1 its excess over the displayed upper bound for Q_* is at least 3−2aε=3−1/50>0. For p=0, all d possible even-start pairs are present and the endpoint singletons are forced. Consequently TU_(a+1)=F(Q_*), again uniquely over the original unrestricted at-most objective.

This is a direct certification, not an appeal to intervalization or a replacement by restricted denominators. These are precisely the two original denominator values needed for the local interface. All actual risks and both denominators are positive. Since a≥3, N=2a≥6 and 2≤a≤N−2, so the construction meets the frozen capacity domain. The old state's permanent tokens at 2,4,…,2a−2 are actual supplied tokens, not a new free initialization.

## 4. All approximate targets and all legal paths

For any qualified exact (a+1)-cell target Q, F(Q)≤2F(Q_*)<2a, so no bad cell occurs. Counting atoms and cells forces d adjacent pairs and exactly two singletons. With p odd-start pairs and e=d−p even-start pairs, comparison of the lower target cost with twice the fine-optimum upper bound gives

\[
3p\le d+(3a+1)\varepsilon.
\]

The error δ=(3a+1)ε≤1/30 is less than one. Since 3p and d are integers, this implies 3p≤d, p≤⌊d/3⌋, and e≥⌈2d/3⌉. This independently checks the geometry author's stronger bound for the same main-draft finite source. It also implies e>d/2 because d≥2. The alternative G8 argument is valid: its accumulated error 3(a+1)ε is below one, leaving a positive integer margin.

Each even-start pair (2i,2i+1) omits the original even cut site 2i, and different such pairs omit different old sites. If the original token at an omitted site never undergoes E, it stays at that site and is a final boundary, a contradiction. S neither moves nor deletes it. Each E acts on exactly one permanent token. Thus every legal finite path to every qualified Q has J≥e, regardless of which token later occupies any other site.

This reasoning does not assume an injection chosen in advance, minimum transport, target optimality, monotone motion, or an E-before-S order. Moving a new token cannot discharge a missing original token's obligation. Repeated moves and rollbacks remain charged. In particular the argument covers the entire original W≤K+1 path class, rather than excluding S-first schedules through a smaller occupancy limit. Minimizing over that full class proves the asserted lower bound. The feasible witness below also makes the minimum finite; its integer-valued action set has a minimum.

## 5. Legal witnesses, mass, risks, and buffers

**Main left-moving witness.** Execute 2j→2j−1 for j=1,…,a−1 in increasing order. Initially the adjacent cells are [1,2] and [3,4]; their true merge and resplit at 1 give {1}|[2,4]. Before every later move j, the cells are [2j−2,2j] and [2j+1,2j+2]. Their merge and resplit at 2j−1 produce [2j−2,2j−1] and [2j,2j+2]. The target site lies strictly between the current neighboring cuts; the old token is preserved. At the end, S at 2a−1 splits [2a−2,2a] into [2a−2,2a−1] and {2a}, committing Q_*.

Every move crosses precisely atom 2j, so this witness has J=a−1, S=1, and M=Σ_(j=1)^(a−1)m_(2j). There are no hidden free deletions or replacements. This proves the upper bound without restricting the lower-bound class.

**Geometry note's right-moving witness.** Execute 2j→2j+1 in decreasing j, then S at 1. The first move, j=a−1, uses [2a−3,2a−2] and [2a−1,2a], producing [2a−3,2a−1]|{2a}. Each subsequent move j uses [2j−1,2j] and [2j+1,2j+3], producing [2j−1,2j+1]|[2j+2,2j+3]. The already moved right neighbor is beyond the target; the left neighbor remains left of it. The final triple [1,3] is split at 1. Thus this schedule also legally reaches Q_*, preserves all old tokens, and charges exactly Σ_(j=1)^(a−1)m_(2j+1).

**Risk reporting.** For either explicit schedule, its specified actual adjacent cells A,B and children A′,B′ give

\[
R(P)=T^{-1}\sum_{C\in P}F_t(C),
\quad R(P^-)=R(P)+[F_t(A\cup B)-F_t(A)-F_t(B)]/T,
\]
\[
R(P')=R(P)+[F_t(A')+F_t(B')-F_t(A)-F_t(B)]/T.
\]

These are exact analytic reports, not asymptotic stand-ins for the actual risks. They cover the first four-atom merge and each later five-atom merge. For the main witness's final S, the raw change is F_t([2a−2,2a−1])+F_t({2a})−F_t([2a−2,2a]); for the right witness it is F_t({1})+F_t([2,3])−F_t([1,3]). Thus both S pre- and post-states are determined as well.

Every stage-entry, E, repeated buffer, and S serving state uses the unchanged original U_(a+1)=F(Q_*)/T. Equivalently, each normalized risk is its raw partition sum divided by F(Q_*). No denominator indexed by the temporary merged cell count is used. Large intermediate triple/merged risks are permitted because the protocol has no transient risk ceiling.

With q=a complete cells, the E resident sequence q,q+1,q+1,q,q−1,q,q agrees with the frozen one-buffer protocol. Buffer creation serves the pre-state; merged-route commit, old-cell retirement, and report preparation serve P^-; resplit commits P′. Final S serves the old state until its refinement commits and raises the complete count to a+1. Each explicit E-before-S witness therefore has W≤a+1=K and no residual transaction at output. This witness-specific bound is not imposed on general schedules; E after S may use K+1 exactly as allowed.

## 6. Prior-source scope and retained history

R7's exact-target result alone does not prove this all-approximate-target theorem. The R8 proof supplies a new direct source and target barrier, and nowhere uses R7 exact-target uniqueness as a substitute for the factor-two target quantifier. R6's different full shared-anchor path and its M≤βL/2 statement remain separate. No action bound here is combined with a mass bound on another path.

The optional R7 extra-margin shortcut is correctly separated and unused. Its conditional rationale is consistent with the cited R7 expansion: if an inherited approximate target has strict slack Δ=2U_fine−R(Q_tilde)>0, keeping the new coarse pair adds O(v) while the inherited slack scales to λΔ. With λ fixed, an additionally small v preserves that slack. Starting from the exact fine seed gives positive slack. This explains why that observation requires additional parameter margins; it is not a claim about every R7 parameter selection and is not a premise of any R8 lower-bound step.

The following three preformal groups remain in FAILED.md, RESOURCE_LEDGER.json, and STATUS.json and are not recounted as formal-review corrections:

1. Strengthening interval-long-cell exclusion to all nonadjacent atom pairs, directly certifying unrestricted denominators.
2. Replacing early ε=1/16 and 10a conventions by ε_a=1/(100a) and 8a, and simplifying the target count to even-start pairs/absent old cuts while retaining the stronger integer result.
3. Changing two author files' provenance wording from “coordinator” to “parent author”, with the recorded before/after hashes retained. This was wording only.

The reported model-capacity interruption for turn 01a1814c-d4cd-7063-a77f-23dbae58245a remains one operational interruption, not a scientific failure, new round, or additional formal review. The reviewer has not independently reconstructed runtime logs; the review preserves the explicit source attribution of that report. No correction was requested in this formal review, so the original correction history and counts remain unchanged.

The conclusion refutes uniform local repair for every allowed inherited state. It does not show that every complete path from the single free P_2 must reach P_a, nor that every selectable complete factor-two path has superlinear total J. Universal cumulative mass, R4's joint objective, external originality, efficient finite precision, training advantages, and practical network quality/scale/total cost remain outside this certificate.

## 7. Recomputed input and source bindings

All 12 SHA-256 values below matched the corresponding frozen/scientific maps in the intake STATUS.json. The files were read in full and were not edited by this reviewer.

| R8 input | SHA-256 |
| --- | --- |
| QUESTION.md | 2788d2b709b977085aa87fd4db1e1e2ea77ce14cf885aac57ed1c12dcb58858a |
| OPERATION_PROTOCOL.md | beb4fc8233e62ff341223c3db778985039abbd30c21c4b4bc3080c1324f9a6b7 |
| DISPATCH.json | f83d6e73427fa048fb64bd8fd439c6755f2054b2ff4d553931d89f70db4cbab3 |
| DISPATCH_MESSAGE.md | d0f76056f8d851c6ba701d1af01334bebf776791fec6d48c5bd422c9d248dec0 |
| THEORY.md | 4f23864d4fab9a838ab58a099aa423a37b7468b4763e28385a4a57716b0e655a |
| RESULT_ZH.md | 82d06dca0191393bee4976ff6d5259cc812efc4e7cd4444e761d318456b85fde |
| AUTHOR_ALL_TARGET_LOWER.md | 6a4339586f668790bd17363e4478a723722f64ca0f91917752f7d09ebf045901 |
| AUTHOR_REPAIR_UPPER.md | 264920a368bc101d3efb2bb55a4543aaac9679468c244422b95518da9a4c7cb4 |
| AUTHOR_GEOMETRY.md | 308d60ddefa663b25c2e2efc5783a2074435c152b6d089ca24188b1afc36bf21 |
| FAILED.md | c767fe2c67076cbb81648162f0b3155a011ed6d1759ece781849b02f0bd2dc24 |
| SOURCE_BINDINGS.json | 9c598a33bc8b5e0024b226f41856306f18eb1b2e53d4654022cb5f13be424dcc |
| RESOURCE_LEDGER.json | 3ebc3b83770896d5d049aac4d1ff1d8725fa92614ce0eea1c4f8690f31a09c79 |

The following source paths are relative to `research/pivot_20261024/R_paid_structural_recourse/`. All six recomputed whole-file hashes matched SOURCE_BINDINGS.json.

| Bounded prior source | SHA-256 |
| --- | --- |
| round7_jump_action_count/THEORY.md | 3f68304f57fd6e90d4945a48e15fe66a743aafe5c67ceece85080ec384cf4e0e |
| round7_jump_action_count/FAILED.md | 6271bd2f47dc048d50c24bae1708245ecdc6d517b93fbca750dde6399f133e5f |
| round7_jump_action_count/COORDINATOR_ACCEPTANCE.md | 9b68088a51f7b1380175470dc4932603400bb2d208b333a4ddb4973eb8deda4c |
| round6_single_halving_jump/THEORY.md | b33d081d1ce00a8c9c413e0f14c91bb3365f1a92cd9d417fe9a77ddd5335a32c |
| round4_absolute_resources/THEORY.md | 7850b1da806d55666c3fd3dc4c64f17e831ea479f610372a3f1856fd023a548b |
| round4_absolute_resources/AUTHOR_EPOCH.md | a085c8b7e2cebc1b1b71f1ab416407d4d329e210534125be65b50903516db7c9 |

The OPERATION_PROTOCOL.md bytes in round3_general_composition, round4_absolute_resources, round5_anchor_mass, round6_single_halving_jump, round7_jump_action_count, and this R8 directory are all identical. Each has SHA-256 `beb4fc8233e62ff341223c3db778985039abbd30c21c4b4bc3080c1324f9a6b7`. The inherited R3 heading is provenance, not a changed protocol.

## 8. Resource record and stable review hash

Reviewer scientific numerical risk evaluations, parameter searches/scans, simulations, training runs, external searches, installations, paid actions, uploads, new user chats, messages to other user chats, extra agents/reviewers, frozen-input edits, prior-source edits, and global-control edits: all zero. Local shell/Python work performed only administrative presence, JSON/text, file-length, and SHA/byte checks; it did not evaluate the scientific source or any risk table. Analytic checking of the displayed formulas and finite integer inequalities was performed directly.

The separate source-access, finite-parameter certification, precision, risk/report computation, proposal/rejection, routing, token, logging, and storage costs retained by the authors remain outside M/J/W and are not declared free.

This review's own SHA-256 is reported externally after the final write and readback, so no self-referential hash is inserted into this file. The parent may bind that stable hash in its final manifest and acceptance records. No successor task is authorized or started by this review.
