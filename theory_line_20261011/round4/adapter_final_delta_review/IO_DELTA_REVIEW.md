# R04-E03-M001: affected durability IO delta review

Decision: **conditional source PASS for this affected delta; no concrete regression found in the requested scope.** This is not numerical, storage-envelope, runtime, whole-adapter, fitting or resource clearance. The additional 1200 seconds / 16 GiB request remains unapproved. Both project acceptance gates remain unmet.

The review used only source text, documentation, test source and selected-file hashes. It executed no owner tests, scalar/numerical checks, inspected-module imports or learner code, and opened no model/data/prediction archive. It did not verify the full 10580-member payload. Active round04 CONTROL and absent STOP were checked before each review/write batch.

## Exact source binding

Paths below are relative to `theory_line_20261011/round4/adapter_final_delta_review/` except the explicitly identified baseline.

| File | SHA-256 |
|---|---|
| `INTAKE.json` | `4cb1d73c523bb75a00fe5c9772a0c2c0f8bf48ea08999b3f13529e5053c0e13b` |
| `source/durability.py` | `1d786ab8a6f39459ab0cac60d91e09c09fc8d163b299f9481ea40950b7752eee` |
| `source/HB08_DURABILITY_DELTA.patch` | `e2917cc24026f98286294c8df09e18a8facc0e3bab3dc05a37cef9c2d16e45ff` |
| `source/tests/test_durability.py` | `cc65a9e5d316d1de3f603202d4d437bea2d2a0dcded9f713f2063e0f49a520f3` |
| `source/FAILURE_SCHEMA.md` | `318771f08074bc1ba8cfe5a436306c09a13208c04945f8987c9763b46b2bf532` |
| Baseline `../adapter_cost_review/delta_01/durability.py` | `3d76c40edf33e916092897745c76a0832750a5bffe6c1a57d4be654eebf59601` |

Observed CONTROL hash: `7d6271fe34e3035df2f71d1b8f3e9565ecbbaab5b16e038ddc688f4cff8c8cc2`. A fresh standard-library text diff between the bound baseline and final source exactly matched the supplied patch body, excluding its two filename headers. This comparison introduced no code execution from the inspected module.

## Source findings

1. **The size cache lasts only for one exclusive operation.** Final `durability.py:298–319` rejects reentrancy, acquires the nonblocking exclusive lock, performs a fresh scan before yielding, and clears both cached fields in `finally`, including exceptional exit. `339–360` recursively scans regular files using fresh DirEntry metadata, rejects symlinks and nonregular artifacts, and only publishes the completed map. `362–369` refreshes when outside an active operation or when invalidated. Root normalization at `204–210` and internally constructed destination paths make scan and replacement keys consistent. Between-operation file growth therefore receives a fresh size check before admission; a prior operation's sizes cannot authorize new work.

2. **Atomic replacement accounts for the temporary-plus-old-target peak.** At `379–409`, let the current regular-file total be S, the existing destination size O (zero for a new file), and the complete replacement payload size N. The preflight checks S+N before creating the temporary. After writing, flushing and file-fsyncing, the temporary is added while the old destination still counts. After successful `os.replace`, its entry is removed, the destination entry becomes N, and O is subtracted, giving S+N−O. Parent-directory fsync and the final check follow. An exact ceiling is admitted because `_space` uses `>`; a replacement whose final state fits but whose temporary peak does not is rejected before creating its temporary. Directory creation itself does not add regular-file payload bytes.

3. **Write exceptions invalidate size accounting before preservation writes.** The `BaseException` handler at `410–415` covers temporary creation/write/short-write, flush, file fsync, replacement and directory-fsync failures. It clears both cached fields and propagates the error. A later emergency `_atomic` therefore scans actual surviving old/new/partial/temporary files before its own preflight. The short-write check at `393–395` prevents treating a partially written payload as complete. No failure path deletes a leftover temporary. A preflight rejection before the `try` has not written a file, so retaining its still-valid map is consistent.

4. **The schema cache does not become a filesystem-stat cache.** `_checked_bundle_bytes` (`424–429`) still reads both complete blobs and checks their expected byte hashes before `_verify_bundle` consults the content-hash-keyed cache (`431–440`). The cached values are immutable schema summaries, not decoded arrays. `_bundle` (`442–445`) always decodes fresh bytes; public `load` first invokes the global validator (`893–901`). Source files remain freshly read and hashed by `_check_sources` (`291–295`), including at call/progress/return boundaries (`843`, `853`, `863`). These functions were not changed by this patch. Same-size/restored-mtime mutation cannot use the new size map to skip content verification.

5. **The durable blockers and receipt order are unchanged.** The exact diff leaves `_validate`, `_validate_stages`, `_failure`, `call`, `load`, stage completion and cohort completion unchanged. Final source retains root-orphan checks (`454–457`), registry/directory correspondence (`470–475`), failure/partial and open-intent rejection (`480–487`), exact call-file sets (`499–501`), receipt/reservation/hash checks (`502–514`), and stage identity/ownership/completion checks (`538–615`). Failure serialization remains best effort with the original admission retained (`756–781`); admitted calls still close their intent only after the durable output and matching receipt (`830–882`). Failed stage closure revokes live ownership and preserves blocking evidence (`683–721`). A fresh size map does not resolve, retry or bypass any of these records.

## Conditions and evidence limits

The PASS relies on the documented sole-writer contract in `FAILURE_SCHEMA.md:50,64–66`: during a locked operation, callbacks and unrelated processes must not modify cohort artifacts outside Journal. `flock` coordinates cooperating callers; it is not protection against an unrelated process ignoring the lock. Concurrent external growth during a callback is outside this cache's guarantee. Between-operation external growth is inside its guarantee. No additional blocker is asserted for this explicitly stated condition.

“Exact bytes” here means the sum of regular-file logical lengths (`st_size`), including coexisting temporary files. It is not allocated filesystem blocks, directory metadata, journal/copy-on-write overhead, process memory, global workspace storage or a power-loss proof for every filesystem. Complete payload serialization occurs before disk preflight, as stated in the schema. This review makes no stronger storage or memory claim.

Source inspection found appropriately targeted tests: fresh hashing and detached load/cache behavior (`test_durability.py:518–540`); external growth between operations (`542–554`); final-fit/peak-overflow rejection (`556–569`); exact-boundary replacement and map/disk agreement (`571–588`); and one fresh scan per successful operation (`590–598`). Existing source covers orphan temporary records (`266–277`) and replacement failure preserving the temporary and admission (`388–399`). These are descriptions of test definitions, not newly executed results. The bound test source does not separately assert map invalidation for each possible short-write and fsync failure; those cases were assessed from their common exception branch. No test rerun is required or claimed by this source-only disposition.

The affected IO change can be accepted at the hashes above without relaxing existing whole-adapter, retained-failure, resource, exact-source or pre-fit gates. No peer/frozen/owner file was modified; this review is the only newly written artifact.
