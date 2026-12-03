# HB05 — semantic delta, scope preservation and cost intake

Bound snapshot: **2026-10-13 06:09:11 UTC**. Read-only follow-up to HB04; control active, no STOP file. No proof builds, training, owner-file edits or worker-thread messages. This report and its JSON companion are the only outputs.

**Decision:** the 27-assertion registry integration is mechanically faithful and grants no proof credit; the four stale joins are fixed. B1/B2 remain partial with their original obligations intact. The main actionable gap is that the five delivered R04-T02 cost derivations have not entered the formal source inventory. Whole-corpus completeness remains unmet.

## Evidence binding and integration

Paths are relative to `formal_verification_20261011/` unless stated otherwise.

| Input | SHA-256 |
|---|---|
| `audit/claim_registry.json` | `6b93ac120c859477d0c399ced6267a30b95d3c4f29f011a9f1a7142bf412c4ef` |
| `round4/source_semantic_inventory.json` | `297bb590f20aff8f348a54dd4b88eca74088960203148b14d26becf3dcc01980` |
| `round4/manual_semantic_reviews.json` | `9f3379cbc142188ee58156e5194ed8117a01e2fa1204c872d33d77d559d6e0ed` |
| `round4/source_deltas/semantic_20261013_v1/MANIFEST.json` | `a1ed353b8351f6d3484c4f273720c72da9d913975dfd68664a3c4fec167e2b5a` |
| `round4/source_deltas/semantic_20261013_v1/claims.json` | `15b3b340629356a656090903cec5a0d68fdf7fd0d9765ef707a77fff04616258` |

All 14 delta-manifest file hashes match. Every new registry record matches its frozen delta record, and **all prior 188 records exactly match the corrected `integrated_188_734_20261013T0552Z` registry**. Character-offset extraction, full original statements, retained surrounding context and hashes match for all 27 additions. All additions are `unformalized_source_statement` with zero completion credit.

The resulting working registry has **215 records: 23 faithful statuses, one checked refutation and 191 unfinished**. This is reconciliation of the corrected accepted baseline plus pending source obligations, not 27 new proofs. This audit does not rerun or newly certify the 23 proofs.

`latest_semantic_delta_proposal.json` still describes the earlier proposal as `canonical_changed: false`, and the preserved `accepted_proposal.json` appropriately retains its original proposal-only state. The actual applied state is established by `APPLICATION_RECEIPT.json`, the delta manifest and registry equality above. Refresh the *live pointer* or clearly label it historical; do not alter the preserved proposal bytes.

## Domain and grouping review

The earlier per-candidate adjudications and exclusions survive. The integration additionally repairs three incomplete proposal fragments before first registration: the general-delta statement starts at its complete sentence, the Markov extension carries its full referenced proposition/proof context, and the Euclidean hierarchy carries the construction through its final simultaneous conclusion.

I manually examined five high-value domains:

- **`SRC-F09-recourse-population-realization`:** isotropy is required on the actual dictionary span of dimension `m+n-1`; the bounded signed-basis witness must use that span. A Hilbert residual identity alone would not establish a population expectation theorem. The new record preserves this distinction.
- **`SRC-F01-general-delta-tradeoff`:** the complete registered sentence includes `delta→0`, `log(1/delta)=o(L)` and `delta L→∞`; the original family and baseline context are retained. This is a family/sequence asymptotic and needs estimates valid along that sequence, not a universal sharp-coefficient theorem.
- **`SRC-F06-info-markov-chain-extension`:** the full context retains the explicitly specified joint chain, finite-information qualification, bounded-target endpoint bound and distinction from arbitrary fitted representations. The short normalized hypothesis field only names the joint chain, so future formalization must import the retained context's finiteness and target-domain conditions rather than treating that short field as exhaustive.
- **`SRC-F06-memory-as-to-pointwise`:** both encoder and finite fixed-query decoders must be continuous, with almost-sure equality under a full-support law. Full support alone with a discontinuous decoder is expressly insufficient. A fixed random seed must already be universally correct; this is not a generic randomized reduction.
- **`SRC-HIST-main-five-hierarchy`:** the registered passage now includes the actual minimum-pair construction, `V₂*≥2s*`, lighter-point move, zero-optimum-compatible inequalities, empty-cell repair and simultaneous factors five and one. The older KL transfer remains context, not an automatic proof of this geometric construction.

These samples support the revised source units. The application package does not cite a separate hash-bound, full 27-record independent grouping-review report: it cites the proposal and adjudications. No such report was located in the inspected review artifacts. Thus this audit accepts preservation and these sampled domains, **not** a comprehensive mathematical approval of every grouping. Attach that review, or keep the full-grouping review outstanding; the records are safely retained as unformalized in the meantime.

## Four joins and original obligations

The four HB04 stale joins now agree: `F01-main-lem-asymptotics`, `F01-main-prop-pareto`, `F01-main-prop-randomized`, and `F01-main-thm-mass-bound` have `full_original_statement_verified` inventory dispositions matching their faithful registry statuses. This is synchronization, not additional closure credit.

**B1 and B2 still have their exact corrected-checkpoint statement hashes and partial parent status.** Their blockers explicitly preserve:

- B1's fixed-outgoing-norm SGD/top-right-singular-direction maximizer, beyond the verified Adam/CE/block components.
- B2's sharp tanh second-derivative supremum attainment and full Hessian/rank-one operator-norm assertions, beyond the verified scalar remainder proof.

`additional_source_obligations.json` retains all five separate nodes: B1 spectral comparison, C3 inherited clipping ratio, B2 full Hessian, tanh supremum attainment and rank-one norm. The 27 new records do not absorb or erase them. No unchanged original parent receives full credit by splitting an unproved clause into a separate staging node.

## New source passes and whole-corpus cutoff

The live inventory has **29 files / 9,134 lines / 888 segments / 775 staged items**, generated at 06:01:15 UTC. Only the five additions since HB04 were mechanically rechecked: weighted four-state upper bound, endpoint lower bound, finite-indicator bridge, Phase 8 experiments and Phase 2 high-order source. Their source/passage hashes and line partitions all match, with no gaps or overlaps. Their mathematical domains were not all independently re-reviewed in this bounded audit.

The original `manuscript/main.tex` remains separately inventoried. Its historical proof route is retained, regardless of the newer proof of its conclusion.

The registry's whole-source `coverage_cutoff_utc` remains 2026-10-11 19:51:17 UTC; its latest registered-source cutoff advances to **2026-10-13 05:53:07 UTC**, the semantic delta. These are source identity/registration timestamps, not an exhaustive prose census. The original three source-snapshot delta references remain, and `scope_complete` and `semantic_denominator_complete` are both false. The expanding 29-file subset provides no defensible global completion percentage.

## R04-T02 cost derivations: concrete pending intake

The delivered `theory_line_20261011/round4/pilot_review/FORMALIZATION_DELTA_COST_v1.md` has SHA-256 **`86c9d339d1acded0f095d17797a5d1d246d1f656eada53ec7907c835dae85fb4`**. I read all five claims and their proof reasoning. No `R04-T02` claim IDs, pilot-review source entry, or matching cost-intake artifact was found in the formal registry/inventory and searched formal JSON/Markdown at this snapshot.

The intake should preserve these exact domains:

| ID | Essential obligation |
|---|---|
| A1 | Strict affine-cost crossover; divide only by positive slope difference and take the first admissible integer **strictly** above the ratio. Equal/reversed slopes have separate cases. |
| A2 | Conservative and incremental accounting identities; positivity of search overhead; `M>0` for per-fit division and `S>0` for a strictly positive limiting cost. |
| A3 | Nonempty finite cohort, positive references, nonnegative weights with positive total; establishes an observed weighted-ratio inequality, no unseen-seed statement. |
| A4 | Disjoint nonnegative ledger components, bounded removals and nonnegative new charges; negative required-saving fractions are vacuous, not negative work. |
| A5 | Fixed recorded trace and retained edit-contest implementations; removing at most the specified waived entries cannot reduce cost below retained cost. Changed paths or cheaper edits are outside the claim. |

The algebraic proof plans are elementary and consistent with these assumptions. They do not establish label quality, statistical coverage, causal trajectory preservation, unit utility or a universal growth lower bound. Source-to-ledger values remain empirical premises. The formal owner should add a versioned source/dependency intake, reuse existing algebra where appropriate, and retain all five as pending until a faithful closure exists. Do not interpret the current absence as a mathematical refutation.

## Next dependencies

1. Complete the five-claim cost intake after the formal owner's resumed turn, without repeating numerical experiments.
2. Bind or complete the independent 27-record grouping review; retain the exact current pending statuses and original B1/B2 obligations.
3. Refresh the live semantic-proposal pointer and continue the whole-source/prose census under an explicit cutoff.

Both global acceptance gates remain unmet. This review requires no new training or proof rebuild.
