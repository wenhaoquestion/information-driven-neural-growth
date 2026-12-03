# HB03 — bounded semantic-inventory audit

Audit snapshot: 2026-10-13 05:08:31 UTC. This is a read-only independent review of the inventory already produced by the formal owner, not a new whole-project inventory or a proof review. `CONTROL.json` was active and `STOP.json` was absent. Only this report and its companion JSON were written; no training, Lean build, web access, or worker-thread messages were performed.

**Decision:** accept the measured progress toward a semantic denominator, while keeping the full-coverage gate unmet. The current classification does meaningful work beyond counting theorem environments, but its finite reviewed subset and unresolved dispositions do not establish that every mathematical derivation in the project is accounted for.

## Exact inputs

Paths below are relative to the project root. The companion `HB03_SEMANTIC_INVENTORY_AUDIT.json` stores the input hashes, all source-check results, candidate dispositions, and the manually examined source passages.

| Input | SHA-256 |
|---|---|
| `formal_verification_20261011/round4/source_semantic_inventory.json` | `ef8445c2f54ffc576f8748b40c87a9ff78311a6830c869eeda48d2c242855eaf` |
| `formal_verification_20261011/round4/manual_semantic_reviews.json` | `48e91da9de8295246dacd8ea32ad6cb5f284bd791316298fbd54ad2c74d3f3d2` |
| `formal_verification_20261011/audit/claim_registry.json` | `cd52758592eae2d7d4621420dd1d76ad46cfed67c6f7d67d4dcc7be600a33f88` |
| `formal_verification_20261011/checkpoints/accepted_20261011/audit/claim_registry.json` | `5e81101b62f801940adb157c42338a882ac711820aa87946b2512d1075b578cb` |
| `formal_verification_20261011/audit/SCOPE_AND_DENOMINATOR.md` | `57ca206619e402a13c749e5a21f90be9f90a3cd25ce00d5d65a39dfad6fe645d` |

The scope document is at the live audit path; there is no `SCOPE_AND_DENOMINATOR.md` under the accepted checkpoint's audit directory. The accepted registry has 179 records. The current bound registry has 188, with 17 `kernel_checked_faithful` statuses and one checked refutation. These are registry assertions observed here, not independently re-certified proof counts by this audit.

## Mechanical checks

- The generated inventory covers **17 source files, 5,381 lines and 570 disjoint classified segments**. Every source line appears exactly once: no gaps, overlaps, or line-count mismatch.
- All 17 recorded source hashes match actual bytes. All segment passages and their passage hashes match the corresponding complete source slices. Referenced frozen copies match. The **25 distinct paths** declared as exact source copies also match their source hash.
- Manual and generated source/segment classifications agree on the fields supplied by the manual reviews. There are no duplicate segment IDs.
- The 472 identified staged items include 63 registered assertion occurrences, 133 derived proof obligations, 32 standalone-assertion candidates awaiting global deduplication, 34 executable contracts awaiting numeric verification, definitions, scope nodes and duplicate passages. These categories are not interchangeable mathematical-denominator units.
- All 63 `existing_registered_assertion` IDs resolve in the current registry. All parent and dependency references resolve to a registry ID, staged source ID, or one of 51 explicit external nodes. There are 675 dependency edges: 164 to registry claims, 359 to staged source nodes and 152 to external nodes.
- All 472 staged items still have empty `lean_mapping` and `paper_mapping` arrays. This means the inventory has not yet been joined to the proof/paper disposition system. It does **not** mean that related completed registry proofs are absent.

The source inventory explicitly says `semantic_denominator_complete: false` and `mathematical_correctness_certified: false`. Its use of `full_file_semantic_inventory_pass` is supported as a complete line partition for each listed file; this review does not validate that flag as a complete semantic audit of every sentence in all 17 files.

## Manual source samples

The following samples were read with their hypotheses, scope notes and dependency links; the assessment concerns classification fidelity, not a fresh kernel proof.

1. **Finite-representation canonical manuscript.** `phase4/publication/finite/manuscript/main.tex`, lines 172–243, separately identifies the finite model, conditional log-loss/KL identities, exact versus at-most budgets, actual stochastic channels and random-function-table representation. The inventory explicitly warns that arbitrary zero predictions require extended-valued loss/KL or support restrictions; using real `log 0 = 0` would not model infinite loss. This is a consequential inline obligation correctly retained.
2. **Two randomization objectives.** In the same file, lines 430–483 distinguish a parameter-family asymptotic from a general delta tradeoff, then distinguish maximum expected risk from expected maximum risk. `SRC-F01-expected-maximum-randomization` is retained even though its source is ordinary prose. The dependency is the finite deterministic hierarchy family; this cannot silently inherit the different mixture theorem's statement.
3. **A mathematical assertion embedded in computational prose.** Main lines 668–677 identify the convex-polygon vertex/diagonal-intersection rule as a standalone pending assertion (`SRC-F01-mixture-polygon-rule`), separately from the program's empirical agreement with a formula. Lines 719–727 preserve the vanishing absolute risks and do not turn the rare-state sampling remark into an unproved sample-complexity theorem.
4. **Entropy at boundaries.** `sharp_source_mass.tex`, lines 29–75, retains the positive-coordinate/positive-entropy derivative domain, entropy zero set, line-segment argument, nonnegative boundary extension and continuity at the origin. The claimed full nonnegative-domain result is not reduced to derivative algebra. Lines 193–197 separately retain the rare-source necessity consequence.
5. **Memory-model quantifiers and inline bounds.** `phase7/manuscript/memory.tex`, lines 194–221 and 264–294, retains the finite-sample rank qualification, continuous decoder condition for almost-sure-to-pointwise extension, and the discontinuous one-real encoding loophole. Lines 376–416 keep the randomized simultaneous-success hypothesis and fixed-local-radius quantization regime. The inventory does not misstate these as a dimension-uniform practical storage lower bound.
6. **Numerical versus real-arithmetic contracts.** All 106 lines of `experiment_line_20261011/round2/stage_a/code/cached_rank.py` were read. The inventory distinguishes exact real deletion-logit algebra from the floating-point tolerance heuristic and preserves wasted cached work on fallback. Its memory estimate is described as a model of array allocations, not a measured RSS theorem. The imported implementation is separately inventoried, avoiding an unexamined import boundary.

No material classification mismatch was found in these samples. This is affirmative evidence for the method of inventory construction, not a substitute for reviewing the rest of the corpus.

## Concrete remaining work

### 1. Disposition of standalone assertions, without inflating counts

The **32 staged candidate IDs are absent from the registry**, and 13 already have parent-claim links. They require a recorded decision: exact/semantic duplicate, consequence mapped to a parent with its hypotheses, independent source assertion, or an explicit unresolved item. They are not automatically 32 new distinct theorems. In contrast, the 133 derived proof obligations may remain components of parent proofs if their dependency and closure mappings are retained.

Three useful next dispositions are:

| Staged item | Source | Current mapping and needed disposition |
|---|---|---|
| `SRC-F01-expected-maximum-randomization` | canonical `main.tex:479–483` | Parent `F01-main-prop-randomized`; dependency `F01-main-prop-pareto`. Preserve the different objective explicitly. It can be a mapped corollary or a standalone claim; do not mark it proved merely because the maximum-of-expectations result closes. |
| `SRC-F06-memory-randomized-bits` | `phase7/manuscript/memory.tex:376–391` | No parent link; dependency `SRC-F06-memory-packing-proof`. This adds randomized encoding, independent coins and simultaneous success to the deterministic packing argument. Give it a canonical disposition and retain those quantifiers. |
| `SRC-F06-memory-quantized-upper` | `phase7/manuscript/memory.tex:392–416` | No parent link; dependencies `F06-memory-thm-memory-bits` and `SRC-F06-memory-tensor-reconstruction`. A constructive upper bound and matching fixed-radius asymptotic are not the same assertion as the registered lower bound. Map the grid construction and error propagation explicitly. |

### 2. Original manuscript is not covered by the canonical file's pass

The original **`manuscript/main.tex` has 853 lines** and SHA-256 `b4da7ccc71e6685074bd87dbdb5756c3a0c04442180f04f0f0c589455ec3bb51`. It is neither one of the 17 reviewed source entries nor an exact-copy alias. The reviewed canonical main has 802 lines and SHA-256 `44f9cd48f56b6b81a713789749b852f0046ffaf45c112444d6a017534d29b58e`.

A complete text diff shows a material mathematical difference, not just editorial changes: original lines 556–566 state the older `10(2+log(1/gamma))` source-mass bound, while lines 568–644 derive the KL–Hellinger comparison, distortion/Euclidean comparison and a five-approximate Euclidean hierarchy. The canonical main replaces this section with `sharp_source_mass.tex` and its stronger different argument.

The original theorem **is already registered** as `F01-main-thm-mass-bound` with status `unformalized_source_statement`. Thus this is not evidence that the theorem was lost. It is a concrete remaining **whole-file and proof-passage disposition**: retain the original argument and link each nonduplicate obligation; do not treat the new canonical proof or the canonical full-file flag as covering this historical derivation. No need to re-register byte-identical passages.

### 3. Complete the dependency and integration layer

Resolving all 675 edge targets is a useful structural check, but does not make the mathematical dependency graph complete. In the bound registry, 118 records still say `incomplete_syntactic_references_only` and 55 say `manual_scope_links_incomplete`; the other 15 have scoped manually reviewed routes. External nodes are named requirements, not automatically discharged lemmas. Source proof components and external hypotheses should join to actual verified declarations or explicit pending obligations, and paper mappings should follow the same disposition. This can improve assurance without increasing the nominal claim count.

The accepted scope document already warns that 1,065 discovered text sources and 5,175 candidate locations are not semantic denominators. The new 17-source pass is concrete progress against that warning. It supplies no valid global completion percentage: remaining canonical/auxiliary files, code contracts, historical variants and inline prose still need adjudication under a recorded cutoff.

## Handoff boundary

Keep the full-formal-coverage gate unmet. Preserve this exact snapshot as audited evidence, then let the formal owner continue their current proof work and attach the above source dispositions at a stable checkpoint. No new worker task, source rewrite or branch restart is requested by this audit. Later live edits or proof closures are outside the bound input hashes and need their own checkpoint evidence.

**Live-update boundary checked at 05:12:21 UTC:** the owner had already advanced the inventory to 18 sources / 540 staged items (generation time 05:08:41 UTC), adding `phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex`. This addition was not audited here. Live inventory SHA-256 was `197ae0167f672b503f14583863d943ee6a6876a58a5c2e10477825ef16f9cbf0`; manual-review SHA-256 was `9067c2148db9f2651183bebc6fb813acf9d30338676c33b5aab77ca2b762b31d`. The registry, accepted registry and scope input hashes remained unchanged. The original `manuscript/main.tex` still had no full-file entry. Report 17 as the independently checked snapshot, not as the latest owner's cumulative total.
