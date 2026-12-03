# HB07 semantic intake audit

**Verdict:** four new source records are exactly frozen and actually registered; the two R1 envelope refinements are exactly frozen but remain outside the reviewed canonical registry. Prior records are preserved. This source-intake review grants **zero proof credit** and leaves unified proof integration pending separate checkpoint acceptance.

Snapshot: 2026-10-13T07:21:13.922963+00:00. CONTROL was active and STOP absent. Every bound input remained byte-identical at closing check 2026-10-13T07:21:14.025841+00:00. The companion JSON records paths, hashes, all six per-record comparisons, frozen/original source comparisons, and the limited corpus samples. No formal-owner edits, compilations, numeric tests, training, or worker messages were performed.

## Canonical versus staged state

The reviewed registry hash is `c3528042415294af6b40c19e42aaa915663ba3b954b2522068c9f095ea02678a`. It contains **224 = 23 faithful completed + 1 checked refutation + 200 unfinished**. These are reconciled existing statuses, not proofs rerun by this audit.

The intake's `prior_registry_at_application.json` has exactly the HB06 registry hash `d2c26636c6790b94fe49c6752186823145d381245df398fdd3d6759fb31c6e42`. All 220 prior record objects and all prior auxiliary declarations equal their current counterparts. The four additional current objects equal the frozen source-delta records. Original B1/B2 and all HB06 obligations therefore survive unchanged.

| Package | Actually observed state | SHA-256 of manifest |
|---|---|---|
| `round4/source_deltas/cost_contract_20261013_v1` | Four records applied at 07:13:04 UTC; receipt binds the reviewed 224-record registry. All 28 manifest entries and all 26 frozen source/original pairs match. | `e7c6e848e4aa3407e1fa8ab5023ade819b79158d3cbcd0d7b31e489c01fabb0e` |
| `round4/source_deltas/cost_contract_r1_20261013_v1` | Two pending records prepared at 07:15:56 UTC; neither ID occurs in the reviewed registry and no application receipt exists. All 24 manifest entries and all 22 frozen source/original pairs match. | `677173b1a41e05825dbb0acbc8e2b0f30248b777ab94f9e69a71e71ef379a69c` |

Both preparation manifests retain `canonical_mutation: false`. For the first package this describes preparation, while the later receipt plus actual canonical record comparison establish application. For the second package preparation is still the only demonstrated state. Do not report a canonical denominator of 226 from the staged package.

The integration status file observed at 07:17:56 UTC reports unified exports passed and a fresh replay starting. Its registry freeze binds the same 224-record hash. This audit did not validate those build claims or accept a new immutable proof checkpoint. Declaration totals and staged modules provide no additional completion credit here.

## Exact source statements and scope

All six original statements equal their complete declared line slices, and their statement hashes and source hashes match. Both source files also match the exact CONTROL intake hashes.

C1–C3 and the floating-interface correction use `theory_line_20261011/round4/cost_contract_review/FORMAL_SOURCE_DELTA_v1.md`, SHA-256 `d4c8dfdf791b786eeb34b7d6fcb2ca43f040641d22259f5c2184c59c4c6f625b`:

| Canonical ID suffix | Lines | Independent source-scope judgment |
|---|---|---|
| `contract-C1` | 5–8 | Conditional algebra and finite path partition under frozen dimensions and operation map. Preserves two mandatory continuation epochs at pre-contest width and two additional challenger epochs; later accepted widths only affect later work. Primitive expansions and disjointness remain required obligations. It does not prove actual hardware work or the absent adapter. |
| `contract-C2` | 9–14 | Reservation invariant retains nonnegative complete charges, monotonicity, correct existing ledger, initialization, fresh reservations for future edits, and H as the maximum of both present branches and earlier selectable checkpoints. Final O(H), including at q=120, and once-only detector accounting remain explicit. It does not prove crashes, numeric failure equivalence, future admissibility, wall time or the selected-width ratio. |
| `contract-C3` | 15–26 | Exact per-trace integer-ceiling equivalence retains positive S(h), positive rearranged coefficient, negative-numerator and integer-boundary cases. It neither replaces a cohort ratio nor permits choosing a larger checkpoint just to satisfy cost. |
| `contract-R1` | 27–31 | The observed two-scalar floating reduction-order witness is preserved as a pending source-interface correction. Exact-real equality is retained; there is no 662-row reproduction, statistical or whole-algorithm refutation, or checked-counterexample credit. Paired gain/SE and individual CE score means remain distinct. |

C1a/C2a use `theory_line_20261011/round4/cost_contract_r1_review/FORMAL_SOURCE_DELTA_R1.md`, SHA-256 `0faa3f6716ac0ac39d1cdae2d914a17ddc8fa36da6df8aa2b7d0e63d8b218acc`:

- `F10-round4-contract-R1-C1a`, lines 5–10, preserves G>=2, one continuation and one challenger, aligned rows, inherited independent paired-mean/std reduction semantics, separately paid final-gate CE means, and the exact documented caller/check mapping. The 8G+35 envelope and domination by retained 12G+31 are conditional operation-map statements. It forbids an inference that the whole legacy selector, a reassociated std, extra reductions, binary equivalence or hardware work has been verified. The full retained charge remains payable.
- `F10-round4-contract-R1-C2a`, lines 11–21, preserves positive h,C, 1<=e<=h, nonnegative A(h), all-h norm computation and validation before filtering, separately priced metadata, and the stated stable-ID comparison bound. No sort, sqrt, unpriced repeat or norm work on skipped events may be silently admitted. Finite model entries do not imply finite squared norms. The parent C1/C2 obligations remain pending rather than being replaced by the envelope.

The R1 contextual derivation `COST_RECHECK.md` was read, especially lines 28–72; its hash is `993303ac376d452f7b0b160aa14735dc076ca1fe68267aff290d5bf1de76e302`. The claims retain its material restrictions on inherited reductions, paid means, full legacy selector, all computed rows, failure checks, metadata-before-admission and separately charged diagnostics. Existing recorded numerical results were not rerun. All six records are unformalized, with no Lean declaration and no paper mapping.

## Substantive corpus progress and remaining denominator gap

The latest corpus snapshot reports 56 full-file source passes, 14,109 lines and 1,157 staged items, versus the HB06 observation of 38 files, 11,576 lines and 940 staged items. Its first 38-source prefix has exactly 11,576 lines; the remaining 18 sources cover Phase 10 manuscripts/checks and Round 3 coupled-proof sources. HB06 retained totals rather than a full source-path list, so this is not claimed to be a byte-for-byte audit of every old inventory entry.

The added work is more than a larger counter. Two bounded source samples had correct source hashes, complete nonoverlapping line partitions, and exact passages:

- `phase10/research_20261007/manuscript/stochastic_comparison.tex:24–38` retains the **same** sampled table pair controlling both levels, expectation of the sum followed by max <= sum, conditional Jensen, finite positive-probability table choice, and an infimum step without assuming attainment. It preserves generic convex-generator scope and prohibits treating the table as a public random seed. The registered parent is `F07-stochastic-comparison-lem-ext-rounding`; the proof route remains a pending component, not automatically completed by that parent.
- `theory_line_20261011/round3/research/COUPLED_PROOF.md:198–203` is explicitly staged as `SRC-F09-r3-replay-work-storage`, retaining actual anchor-gradient work, O(KP_j) optimizer arithmetic, saved/streamed continuation storage, endpoint gates, and the difference between usable prediction and expensive shadow verification. Lines 192–197 separately retain score regret versus exact tie-selected branch identity.

Seven standalone candidate assertions are newly visible among these 18 sources: normalized flat-cost vanishing, tiny-padding failure, exact hierarchy counts, strict restricted domination, radial-clip nonexpansiveness, replay/storage bounds, and strict tie-selected winner preservation. They still require global dedup/disposition; they are **not seven new canonical records or seven proofs**. The JSON records their exact IDs and locations. Ordinary historical proof steps should retain dependency/disposition rather than inflate the canonical theorem count.

The corpus coverage file still marks 78 frozen hash-groups pending individual passes and 815 initial text-file entries unfrozen; those are inventory categories, not 893 distinct mathematical obligations. No full-file inventory pass is yet present for the pilot-review or either cost-contract review source family. Thus successful exact C/A claim intake does not close the surrounding prose/source-domain inventory. Both completeness flags remain false.

## Next bounded actions

1. Once the current integration freeze permits it, apply the two exact R1 records through the owner's normal versioned intake; preserve the original 224 objects and issue a receipt. No need to restage C1–C3.
2. Complete the arithmetic, finite-trace reservation and operation-to-ledger/model bridges under their complete hypotheses. Separately validate the actual numerical adapter and failure/state semantics; conditional envelope proofs cannot stand in for those obligations.
3. Continue full-source semantic passes, including new cost source prose and the seven candidate dispositions. Maintain explicit parent, historical-proof and source-to-paper connections without granting completion from metadata or staged counts.
