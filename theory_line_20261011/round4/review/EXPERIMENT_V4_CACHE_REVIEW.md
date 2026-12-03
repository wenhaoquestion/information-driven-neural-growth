# R04 v4 receipt-cache and guard review

Decision: **PASS for the proposed metadata-cache delta and its interaction with work/residue guards.** No introduced budget-accounting, unresolved-intent, stale-receipt, or mutable-return weakness was found. This scoped result is input to the root's combined resource/lineage clearance; it does not itself authorize adopting or running the amendment.

Active CONTROL and absent STOP were checked before each work batch. This reviewer read frozen source and synthetic evidence, verified snapshot hashes, and ran a narrow independent synthetic cache check in the theory review directory. No numerical module was imported, no fit/forward/optimizer ran, no peer pilot outcome was read, and no official test bytes were opened or hashed.

## Exact reviewed versions

| Artifact | SHA-256 |
| --- | --- |
| `experiment_line_20261011/round4/pretest_snapshot_v4/MANIFEST.json` | `0bf609791b9ac402319f84a34507d0218a96a1725396f7b12f4d0280f1540fc6` |
| Proposed `resource_amendment_v4/study.py`, inspected in that snapshot | `2d89331def7175b5e6eece4173951bb9f6d558397511caa9095525c67bf6e344` |
| Preserved `resource_amendment_v4/original_v3/study.py` | `f51805a2430be89b4b6af21cb622392af9828e03392f579a8bad141d2cff4a51` |
| Proposed protocol | `c8bd6b57cd241fe6acb2edbcd43bb23474452b0230dd2335e855bcd3bafb003f` |
| `pretest_supplement_v4/MANIFEST.json` | `469009288f87d79369c153a9467504aeaef35b517e0177e824cc5bbdf646e27d` |
| Supplemental `RECEIPT_CACHE_AUDIT.json` | `7ad0ab0d671fbf9b065c238702918047e863f87ff7fd9b5150effcc9c8689ead` |
| Supplemental `RESOURCE_AMENDMENT_AUDIT_v2.json` | `e4235c1c19fc5c91ab5626163d035533dfff7e899ba79cc803af4b3176379c51` |
| Independent `review/r04_v4_cache_check.py` | `d2e1dc9205a3ba8c08c425a1b2e21faafdefed8135fc01e684155f92f37032c2` |
| Independent `review/EXPERIMENT_V4_CACHE_CHECK.json` | `cde4a653bd88b002689d02772491cbe3ba198c6aee44dde45ab84aebc9399a86` |

All 32 main-snapshot entries and all seven supplement entries were independently hash-checked. The supplement is supporting evidence for the same proposed runner and protocol; it does not substitute a later source version.

## Source assessment

`receipt_metadata()` at proposed lines 31–45 always reads the complete current receipt bytes, hashes those bytes, and keys its process-local cache by the resolved path. File size and mtime are not used for reuse. A changed digest causes a fresh full UTF-8 JSON parse. Only `stem`, `request`, `seed`, `state_file_sha256`, `checkpoint_file_sha256`, and `segment_work` are retained. Large result/loss histories remain outside the cache. Missing fields are not populated from an older cached record. Every returned value is a deep copy, including nested request dictionaries/lists; mutation of the caller's result cannot alter the cached metadata.

The two consuming changes are precisely the trial-receipt read in `require_resolved_work()` at line 176 and the per-trial/partial receipt read in `all_work()` at line 239. Independent AST comparison establishes that both functions are identical to V3 after replacing the new reader name by `read`. Thus no guard condition, traversal, sum, or selector path was removed by the cache change.

In particular, the guard still scans fresh root failures and global partial files, reads current reservations, requires a terminal receipt for every affordable intent, checks matching stem/request/seed, hashes the current complete model and checkpoint files, and requires positive work no larger than the reservation. Cache hits do not skip either model/checkpoint hash. Selection intents, completion charges and selected-artifact hashes retain the uncached reader. New failures or residues appearing after cache warmup still block.

The full scientific receipt is still read by `trial()` when reusing a saved result; stage summaries, selections and their source checks are not replaced by compact metadata. Partial records can retain only their original work field for `all_work()` while the separate partial-file guard blocks continuation. This preserves accounting of caught failed work rather than making the compact reader demand a successful-receipt schema for a partial ledger.

The loop still reconciles unresolved work before writing each new affordable intent, durably writes that intent before trial work, reserves the same numerical upper bound, and checks the same cumulative/work ceilings. The new writer/resource path does not mark an intent resolved: the model/checkpoint artifacts must be durably written before the terminal JSON. If writing failure evidence itself cannot finish, the prior affordable intent remains a blocking condition. Resource and exact legacy-stage acceptance are separately assessed by the root/lineage reviewer; this review does not broaden the old four-stage allowlist.

## Independent synthetic attack check

The independent script extracts only `read`, `sha`, `receipt_metadata`, `all_work` and `require_resolved_work` from the exact source ASTs. It executes them in an isolated namespace whose ROOT is `review/r04_v4_cache_fixtures/`. The supposed model/checkpoint files contain short synthetic byte strings, not arrays or model data. This is a guard test, not a replay of fitting.

**All 30 checks passed.** They include:

- Instrumented warm-cache calls reread receipt bytes on every call while avoiding a redundant JSON parse for an identical digest. A warm guard also rereads both model/checkpoint payloads for hashing.
- Exactly six fields are retained; mutating nested returned request lists, request width or returned work cannot poison subsequent reads or guards.
- A same-length work mutation with the original nanosecond mtime restored changes the next cost sum and is evaluated from fresh metadata.
- Changed model/checkpoint bytes, changed identity, every missing required field, malformed JSON, non-UTF8 JSON, deletion of a cached receipt, and nonpositive/over-reserved work reject in both V3 and V4.
- Partial costs remain included in work sums, while orphan partials, fresh root failures and another stage's unfinished affordable intent globally block.
- Selector intent resolution, selection cost and artifact hash checks remain fresh and equivalent to V3.

The previously saved 20-check selfcheck and supplemental 15-check cache audit were also read. The supplement adds explicit path-key isolation, same-size/mtime NPZ corruption and NaN-work rejection and reports the same conclusion. Its result is supporting evidence, not counted among the independent 30 checks.

The independent run took approximately **0.034998 seconds**, tracked **173,386 fixture payload bytes read**, wrote **99,718 fixture payload bytes**, and retained **5,614 fixture bytes**. It used zero model, training, data-decoding and official-test operations. These byte counts cover the instrumented fixture operations, not every source read or OS/Python operation; no complete hardware cost or speedup is claimed. The result JSON records fixture hashes and the exact script hash.

The cache remains an I/O/parser optimization under the serial, hash-bound workflow. It neither guarantees that a future stage meets its time cap nor authorizes relaxing that cap. Within this scope, the proposed cache preserves the previous rejection behavior and work values while discarding unnecessary retained parsing output. No cache-related blocker remains.
