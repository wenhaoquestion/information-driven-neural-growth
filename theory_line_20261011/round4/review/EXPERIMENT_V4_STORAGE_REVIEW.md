# Independent v4 resource and orchestration review

Decision: PASS for the scoped storage and orchestration delta. This review supports, but does not itself replace, the final exact-signature clearance. Numerical learning and official test evaluation were not run by the reviewer.

## Exact reviewed version

The proposed bundle is `experiment_line_20261011/round4/pretest_snapshot_v4/MANIFEST.json`, SHA-256 `0bf609791b9ac402319f84a34507d0218a96a1725396f7b12f4d0280f1540fc6`. Its 32 snapshot files and the 32 proposed/live source locations match. The canonical runner remains v3 during review. The proposed replacement runner is `2d89331def7175b5e6eece4173951bb9f6d558397511caa9095525c67bf6e344`; proposed protocol is `c8bd6b57cd241fe6acb2edbcd43bb23474452b0230dd2335e855bcd3bafb003f`.

The immutable seven-file supplement is `pretest_supplement_v4/MANIFEST.json`, SHA-256 `469009288f87d79369c153a9467504aeaef35b517e0177e824cc5bbdf646e27d`. All seven snapshot and live files match. Its refreshed 13 resource/lineage and 15 cache assertions name the exact proposed runner and protocol. The earlier storage-only audit remains historical evidence; it is not silently relabeled as a review of the cache extension.

## Scope and code inspection

Independent AST comparison with the archived cleared v3 runner finds all preexisting top-level assignments unchanged and 23 original functions identical. Those include input preparation, numerical state representation, configurations, work-bound formulas, all tuning/cohort construction and selection functions. The 13 changed functions and eight added functions are enumerated in `EXPERIMENT_V4_AST_CHECK.json`; their complete textual diff was inspected. Numerical kernel, analyzer, inherited dependencies and split are byte-identical to v3. The protocol diff changes resource, receipt-I/O and lineage exposition only. The primary endpoint, margin, ratios, seeds, full horizons, cohorts and single-test policy remain frozen.

Every artifact write now serializes the complete payload before preflight. Existing destination bytes remain included while a replacement temporary file is written, so the check accounts conservatively for both copies. The count includes all retained files under Round 4, including earlier stages, source snapshots, historical diagnostics and temporary files. Per-stage counts cover the complete retained stage directory, including resumed invocations. Atomic JSON and NPZ output retains file and directory synchronization. The array payload/compression options are unchanged; archive timestamps and wall times need not be identical.

The final stage summary preflight jointly includes the full duplicated summary and completion payload before either write. Evaluation output is also preflighted jointly. Resource checks occur before trials and writes and after writes, with checks at finalization and evaluation. Normal operations retain 32 MiB within both caps; emergency failure writes may consume that reserve but cannot bypass the hard limits. A serialization or emergency-write failure still leaves the durable affordable intent unresolved, which blocks further scientific work rather than authorizing a retry. No raw result deletion or hidden truncation was introduced.

The coordinator's exact decision authorizes 2 GiB cumulative and 1 GiB per stage; 1.5 trillion declared work units and the existing 1800-second stage limit remain unchanged. The source pins that decision hash and enforces its fields. Work reservations and post-run accounting are retained. The metadata cache affects two guard/accounting readers only; the separate independent cache review checks fresh full-byte reads, changed-byte invalidation, fresh model/checkpoint hashes and mutable-return isolation.

## Operational evidence and limitations

The forecast sums to 1,965,659,053 bytes (about 1.831 GiB) for the unchanged maximum 248 training trials, with maximum projected stage size 485,315,976 bytes. These are conditional serialization estimates, not mathematical upper bounds; the actual hard checks remain decisive. The estimate allows no saving from favorable width overlap and explicitly includes duplicated summaries, raw state/stream artifacts and additional retained evidence.

The saved timing study projects about 2024 seconds for worst-case uncached conditional-stage guards plus fitting/serialization, versus the unchanged 1800-second limit. This is sufficient motivation for a scoped I/O change, not proof of a particular speedup or completion time. The cache timing projection is descriptive, affected by shared-host contention and OS cache state. Across-version wall times must retain their v3/v4 provenance and must not be presented as an algorithmic efficiency gain. The primary work formulas and scientific numerical decisions do not use these observed wall times.

No model fit, forward pass or official test bytes were opened in this root inspection. Hash and AST inspection time was not separately metered. A first supplemental-hash lookup used the wrong directory prefix and stopped before any write; the corrected manifest-relative check verified all seven files. This review-harness path error changed no scientific evidence and is recorded in `EXPERIMENT_V4_HASH_CHECK.json`.
