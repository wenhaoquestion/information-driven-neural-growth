# R04-E01-M006/M007: exact v4 lineage and scientific-scope review

**Disposition: PASS within this review's scope.** The exact proposed v4 runner restricts v3 reuse to the four specified, already completed tuning stages; it preserves their original signatures and binds their receipts, original clearance, original source snapshot, and coordinator storage decision. I found no broad permission to relabel historical trials or use an arbitrary old signature. The scientific protocol, numerical sources, training horizons, seeds, selection rules, and margins are unchanged.

This is a component review for the theory owner's combined decision, not an issued `REVIEW_CLEARANCE.json` or permission to decode test data. Storage implementation/forecast and receipt-cache review are separate assigned reviews. At inspection the live clearance was still the archived v3 clearance; the evaluation lock and evaluation directory did not exist. Adoption still requires the exact new source/protocol and a theory clearance naming their signature and this reviewed lineage. The final-lock analysis below verifies code requirements, not an already-created lock.

## Reviewed identity

Read CONTROL first and again at the bounded checkpoint: `mode=active`, `round=round04`, STOP absent. The following hashes were independently recomputed from actual bytes.

| Artifact | SHA-256 |
|---|---|
| `experiment_line_20261011/round4/pretest_snapshot_v4/MANIFEST.json` | `0bf609791b9ac402319f84a34507d0218a96a1725396f7b12f4d0280f1540fc6` |
| Proposed `resource_amendment_v4/study.py` | `2d89331def7175b5e6eece4173951bb9f6d558397511caa9095525c67bf6e344` |
| Proposed `resource_amendment_v4/PROTOCOL.md` | `c8bd6b57cd241fe6acb2edbcd43bb23474452b0230dd2335e855bcd3bafb003f` |
| Actual `PRETEST_LINEAGE_v4.json` | `7adbca7ff51cedb9ec9ee52d88cf2b1cb3c84f446af3a995eaca9c9f42aea786` |
| `pretest_supplement_v4/MANIFEST.json` | `469009288f87d79369c153a9467504aeaef35b517e0177e824cc5bbdf646e27d` |
| Archived original v3 `study.py` | `f51805a2430be89b4b6af21cb622392af9828e03392f579a8bad141d2cff4a51` |
| Archived original v3 `PROTOCOL.md` | `c2b4b34ce80652084bbbb84af7a9e6da04a1b661e939638a5f6aa5b4686f3162` |
| Archived original v3 clearance | `bad80ae10d79ec3291230250d65618c6bb453b7dda6efb10cca779f79a1b2210` |
| Original v3 snapshot manifest | `78e114df381a5fc1961a94b765b5ea7a5073613ccec9e4aeba9f6830a933d355` |
| Original theory v3 review | `63eaf6779edcc23b9520635c9940c1a7e3376d91b7c989588bffd0dd7ee7c8df` |
| Coordinator `HB02_STORAGE_DECISION.json` | `bed7fc9882d1c2e1731d53b8ebd4a10a206405ad050281ba2de5f72eba51ac14` |

All 32 frozen v4 snapshot members, all 16 original v3 snapshot members, and all seven supplemental snapshot members matched their manifests. The proposed canonical `code/study.py` entry in the v4 snapshot is explicitly mapped to the draft runner; it is not represented as already adopted live code. The old/new source signatures agree on the other five numerical/analyzer/dependency source hashes and on the split hash `181c14c40cb0da915fbc5328a9b8a7b080530261aeb943b77703e3a4de295160`. The declared test digest also agrees, but test bytes were not accessed in this audit.

## Actual four-stage evidence

The actual filesystem contained exactly these four result stage directories. Each freeze retained its correct stage name and full original v3 signature. Each completion had the declared request count, an empty failures list, and an exact file inventory equal to the registered members plus the completion itself.

| Stage | Trials | Original freeze SHA-256 | Original completion SHA-256 |
|---|---:|---|---|
| `tune_cached` | 12 | `9e49489201b28280206c9cd205d8a8419012ad9a45accb344a92e13ed1f87a2a` | `2f9f0f30ba5285dcb4af4273015942c494bf16dca044566a676e0cee551e7b93` |
| `tune_screened` | 12 | `789db307c222477d80c58c2befada5e7290b441b27edd838b2332780e18d5a02` | `fe8d2741f19e1d0cc33afe084a9c94c09871ce9eca992fa3d2cf4207bc576126` |
| `tune_grow_only` | 12 | `9ef3c6c160d5909ffaec3e3bb4fcfaf70880e62beb5cba5f58c54136facacdcb` | `0457356dac17ce0aafde6e3f845123883db6abc7ca879b0d13177a1cedbbf63e` |
| `tune_fixed` | 60 | `561ac0766b5d24f6bd93257cd9f0ad204cdb8947d03bcfd021d0d8a6b0e145ad` | `98a70f253d44f7a8ce21f5c9edc0c0e947106ba060129ad06df6f870d79174e1` |

Independently streamed and hashed all 300 registered stage members, totaling 714,492,006 bytes, with zero mismatches. Model/checkpoint files were hashed as opaque bytes, not loaded. Full trial/loss histories and summaries were not reparsed for numerical reconstruction. The receipt work totals are respectively 57,486,779,526; 45,441,759,141; 56,008,209,892; and 119,763,436,356 proxy units. These totals are reported as bound receipt metadata, not newly recomputed learning work.

The freeze requests exactly equal the prescribed Cartesian products: both tuning seeds `20114100,20114101`, rates `.003,.01,.03`, both schedules, dynamic initial width 8, and fixed widths `8,12,16,24,32`. This check compared complete tuples, not just marginal sets. Existing hash-bound per-stage numerical audit receipts cover 12/12/12/60 trials and record 25 checkpoints for every trial. Their numerical forward/reconstruction work was not repeated here.

## Why this is a narrow reuse mapping

The proposed runner's `validate_lineage()` (lines 107–164) requires exactly seven lineage keys and exactly the four `LEGACY_STAGES` names. Each entry has exactly `freeze_sha256` and `completion_sha256`. The original clearance digest and the coordinator decision digest are pinned in the runner, and their paths must retain the archived identities. The original clearance must be a theory clearance for precisely the legacy signature; its review hash, original snapshot manifest, every snapshot member, and source/protocol/split inventory are rechecked.

Only the orchestration runner may differ in the source inventory. Kernel, analyzer, and inherited dependencies must retain their original hashes. The actual split and declared test identity must remain unchanged. The storage decision must match the pinned digest, authorize no numerical/scientific change, and retain 2 GiB cumulative, 1 GiB per stage, 1.5T work, and 1800-second stage ceilings. Therefore the resource decision cannot become a generic scientific amendment through the lineage mapping.

Each allowlisted freeze/completion is checked against its exact hash, and each freeze must still bear the original signature. A global scan rejects unplanned stage names and any old-signature freeze outside the four-stage allowlist. `begin()` (242–253) refuses to start any legacy stage. `validate_stage()` (327–342) also invokes lineage validation, enforces old versus current signature according to the allowlist, checks exact completed-file inventory/hashes, and retains cohort/count/work checks. Thus direct downstream stage validation does not bypass the new clearance requirement.

The new signature includes the actual lineage digest. `validate_lineage()` requires a theory clearance for that exact current signature plus the actual referenced review hash. Editing the lineage while leaving the clearance unchanged is rejected. A subsequent review could authorize a different version explicitly, but this version supplies no implicit relabeling permission.

## Final evaluation-lock binding

`freeze()` (409–418) first invokes the global unresolved-work/review guards, validates lineage, and validates all nine planned pretest stages. It records the current v4 signature; current clearance file hash; original v3 signature; lineage hash; and a `lineage_artifacts` map containing the original clearance, original theory review, original snapshot manifest and its 16 frozen members, and coordinator decision. It also hashes every actual file of every pretest stage into the lock. The four legacy freeze/completion hashes are therefore bound both through the lineage and as locked stage artifacts.

`evaluate()` (420–430) checks the current signature, reconstructs and compares the original-signature/lineage/artifact bindings, checks the current clearance hash, and checks every locked stage file before the existing test-loading statement. New sources and protocol are bound through `signature()`; the new review is bound through the locked clearance and its checked review hash. Old sources are bound through the original snapshot member hashes. The coordinator's storage decision is bound by both the pinned runner constant and the locked lineage-artifact map.

The code requires a previously nonexistent evaluation directory and writes the existing one-time access marker before loading the test. No extra test reader or evaluation cohort was added. This static audit does not establish a historical universal claim that no process has ever inspected test bytes; it confirms the reviewed runner's guarded route and the absence of a current evaluation lock/directory at inspection. No test file was read or hashed by this review.

## Scientific delta check

The protocol diff changes its amendment label/timing description and the resource/lineage/receipt-I/O paragraphs. It preserves the scientific sections and criteria. AST comparison independently found 23 existing runner functions unchanged, including data handling, configurations/identifiers, metric work and trial upper bounds, all tuning/selection/pilot request functions, and the selection tie rules. No existing function was removed. The changed `trial()` still makes the same `k.run(..., epochs=120)` call and the same development evaluation; its substantive delta is preflight/serialization and failure-evidence handling. Kernel and analyzer hashes remain identical to v3.

The following remain fixed:

- All trials train 120 epochs; constant/cosine schedules, gate checkpoint timing and earlier-epoch tie break are unchanged. Selecting an earlier checkpoint does not truncate the charged horizon.
- The two tuning seeds and eight evaluation seeds `20114200..20114207`, six configurations, five-width grid, conditional exact-width tuning, deduplicated fixed requests and always-reported comparators are unchanged.
- Selection uses mean outer-development CE with the same rate/schedule and grid-compact tie rules. The compact threshold remains `.005`.
- The primary paired eight-seed CE interval, `.005` practical margin, scratch work ratio `.85`, dynamic work ratio `1.15`, and frozen descriptive comparisons remain unchanged. The unchanged analyzer implements the same analysis path.
- Training/gate/development roles, preprocessing split, growth/deletion thresholds, q=1 screen, `[4,5]` actual births from `[4,8]` nominal requests, clip 5, local-age Adam, all-parameter fitting, full work ceilings, and 300/1800-second guards are preserved.

There is no evidence in this delta of an outcome-dependent change to the cohort, horizon, scientific selection, margins, or test policy. Receipt caching is an orchestration change; its detailed mutation/failure behavior is assigned to the separate cache review and is not certified solely by this protocol comparison.

## Independent bounded rejection checks

Compiled only the exact source definitions `checked_project_path` and `validate_lineage` into an isolated in-memory harness. It imported no runner or numerical module, performed no model/forward/fit calls, wrote no files, and guarded all `sat.tst` access out. The baseline used actual lineage/snapshot/stage metadata and a **prospective synthetic clearance object in memory** for the proposed signature. This object was not saved or represented as an actual authorization.

That fixture accepted the intended mapping and returned 21 artifact bindings. Each of eight changes was rejected: adding a fifth legacy stage; changing a legacy completion hash; relabeling the legacy source signature; changing the new clearance's lineage digest; changing the coordinator decision digest; changing the numerical kernel hash; relabeling a legacy freeze with the new signature; and replacing the required new theory role with coordinator role. These are bounded implementation checks, not a proof against arbitrary filesystem races or execution with Python assertions disabled. The runner is reviewed for normal Python execution with assertions enabled and the existing single-writer operating protocol.

The M007 supplemental manifest binds the same source/protocol hashes. Its seven files were independently hash-verified. The refreshed `RESOURCE_AMENDMENT_AUDIT_v2.json` and `RECEIPT_CACHE_AUDIT.json` name this exact runner, unlike the historical actual-lineage receipt's older draft-manifest field. That historical receipt remains historical evidence; the actual stage hashes and mapping were rechecked independently above. No frozen audit receipt was rewritten or silently upgraded in scope.

## Actionable conclusion and trust scope

No blocking lineage or scientific-scope issue was found for the exact hashes in this report. The theory owner may combine this result with the separate storage and cache reviews when deciding whether to issue exact v4 clearance. This report does not itself install files, expand storage authorization, release test access, guarantee the storage forecast, or certify completion of the remaining study. Preserve the original stages, clearances, snapshots, and receipts; bind the final new clearance and lock as required by the reviewed code.

Only this review file was written. No training, test-data read/decoding, numerical replay, formal-file edit, or peer message was performed.
