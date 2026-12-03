# Resource-only v4 draft and adoption interface

Status: draft for exact theory review. Coordinator HB02-RESOURCE-01 authorizes the storage ceiling change, conditional on that review. These files do not grant training or test access. The live `round4/code/study.py`, live protocol, numerical kernel and analyzer were not edited by this draft task.

The original scientific protocol was prospective. This resource-only revision follows development-side tuning and precedes official test decoding. Scientific cohorts, seeds,120epochs, selection rules, probability metrics, primary0.005margin and work-ratio criteria remain frozen. The original300second trial guard in the unchanged kernel,1800second batch guard, per-stage work reservations,1.5T cumulative work ceiling, durable intents, retained partial failures and global unresolved-work blockers remain effective.

## Files and exact interface

- `study.py`: proposed replacement for `round4/code/study.py`; never run this draft against the live study before exact theory clearance.
- `PROTOCOL.md`: proposed replacement for `round4/PROTOCOL.md`.
- `original_v3/{study.py,PROTOCOL.md,REVIEW_CLEARANCE.json}`: byte-preserved originals. The clearance is pinned by SHA256 `bad80ae10d79ec3291230250d65618c6bb453b7dda6efb10cca779f79a1b2210`; the existing `pretest_snapshot_v3/` remains authoritative for all original source/protocol/split files.
- `PRETEST_LINEAGE_v4.template.json`: exact JSON shape. After all four original tuning stages have successfully completed, fill only their original `freeze_sha256` and `completion_sha256` values and save the actual file as `round4/PRETEST_LINEAGE_v4.json`. Do not place the template under that active name.
- `selfcheck.py` and `SELFCHECK.json`: isolated synthetic metadata/resource checks. No numerical module, training data, held-out bytes, forward pass or fitting is used.
- `DRAFT_MANIFEST.json`: hashes of this implementation/protocol, template, original archive and synthetic evidence. Root-owned request/storage forecast documents are outside this implementation manifest.

The new signature is the original signature plus `pretest_lineage_sha256`. For pre-adoption review, compute the future signature with the existing canonical source path keys, the draft study/protocol file hashes, unchanged numerical source hashes and actual completed lineage hash. The theory clearance must name that exact signature and an existing hash-bound theory review. Once cleared, the parent can install the exact drafts and corresponding clearance. No existing stage freeze, completion, trial or summary is rewritten. The draft intentionally rejects any attempt to rerun one of the four legacy stages.

## Lineage schema and rejection behavior

`PRETEST_LINEAGE_v4.json` has exactly seven top-level keys: `schema_version=1`, `amendment="resource-only-v4"`, `legacy_signature`, `legacy_clearance`, `legacy_snapshot`, `resource_decision`, and `completed_stages`.

The three artifact references use exactly `{ "path": "project-relative path", "sha256": "hex digest" }`. The old clearance and coordinator decision hashes are also pinned in the runner. The old clearance binds its source signature, original review and `pretest_snapshot_v3/MANIFEST.json`; every file in that snapshot is hash-checked. The new kernel, analyzer and inherited dependencies must equal the original source hashes, and the split/test declaration must remain unchanged.

`completed_stages` contains exactly `tune_cached`, `tune_screened`, `tune_grow_only`, and `tune_fixed`. Each value has exactly `freeze_sha256` and `completion_sha256`. Every named freeze must retain its original v3 signature and correct stage name. `validate_stage(stage)` accepts only a planned stage, checks the appropriate original/current signature, validates the exact completed-file inventory and hashes, then retains the original cohort/count/work checks. `validate_lineage()` also rejects any unlisted legacy freeze globally. Altering lineage without new matching theory clearance fails even in a direct `validate_stage()` call.

`freeze()` records the current v4 signature, original v3 signature, lineage hash, coordinator decision and all original clearance/review/snapshot bindings in `EVALUATION_LOCK.json`, in addition to the original complete stage evidence. `evaluate()` rechecks these bindings before the existing single test decode. There is no new test reader or additional evaluation cohort.

## Storage changes

The hard limits are2GiB cumulative retained files under `round4/` and1GiB per `results/<stage>/` directory. Prior stages, historical diagnostics, snapshots, duplicated full summaries, temporary files and the amendment archive all count in the cumulative total. A stage directory's complete retained size counts toward its per-stage ceiling, including across a resumed invocation. No output is dropped or deduplicated to satisfy the estimate.

`resource_check(dest=None, extra_bytes=0, emergency=False)` measures current bytes and checks the entire projected payload. Existing targets remain counted during replacement, so the calculation covers atomic temporary-file peak usage. Normal operations reserve32MiB **within**, not above, both hard limits for retained failure evidence. Emergency partial/failure writes can use that reserve but still obey both caps; existing durable unresolved intents continue to prevent unaccounted retries if any failure evidence write itself fails.

JSON is completely serialized to UTF-8 before writing. NPZ is completely compressed in memory before writing. Both use a durable atomic writer with a preflight and actual post-write check. `finish()` serializes the full duplicated summary and completion before either disk write and preflights their combined payload. Checks occur at begin, trial/reservation, final summary, freeze and evaluation; evaluation also checks between model evaluations and before output. NPZ array contents and compression settings are unchanged; serialization buffers add bounded RAM overhead, not training work. Wall-clock measurements remain descriptive and can reflect serialization changes.

The review must use the parent's measured storage forecast for the fixed maximum cohort. A failed storage check is operational, never an outcome-driven stopping rule. Preserve outputs and obtain review before any further resource/design change.
