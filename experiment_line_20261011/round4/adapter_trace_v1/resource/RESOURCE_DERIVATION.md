# TRACE01 finite source resource proposal

This is source-only preparation for exactly two synthetic 32-call traces, `32_unchanged` and `32_all_new`, in one test method and one future invocation. It does not grant execution, report a trace pass, or release scientific results. The consumed CACHE01 and all older roots remain immutable. A coordinator source/resource review and a new exact one-use lease are still required.

The proposed outside cutoff is **90 seconds**, containing the **75-second inner reservation**, with one worker and one numerical thread. Existing supervision leaves 15 seconds outside and 13 seconds inside for bootstrap, cleanup, reaping and final evidence. The ordinary inner cutoff is 62 seconds; the two existing 25-second cooperative Journal deadlines fit within that arithmetic with 12 seconds for other ordinary work. This is a conservative admission cutoff, not a proof of completion or a measured duration. OS scheduling, native imports, writes and independent validation remain prospective. No new dependency probe is proposed.

## Fixed formulas and retained bytes

For d=5, h=4, c=6, one parameter group has `(d+c+1)*h+c=54` elements. Four float64/int64 groups plus two four-element integer vectors give `4*54*8+2*4*8 = 1792` raw array bytes in 18 typed arrays. The existing full-state scalar proxy is 1808 bytes including two eight-byte scalar slots; those slots are JSON atoms, not extra packed arrays.

For N=32 and k newly changed arrays per call, unique objects are `18+N*k`. The unchanged trace has 18 objects / 1792 pack bytes. The all_new trace has 594 objects / `33*1792=59136` pack bytes. Across both traces there are 612 objects, 60,928 raw pack bytes, and 1,224 canonical open/close admission lines. Every initial scalar offset is distinct by at least 100,000, larger than the fixed 32 additions, so same-shaped equal-type object histories do not collide. The headers bind dtype and shape independently. This is a serializer fixture; artificial ages/IDs do not assert reachable optimizer states.

The first call enters an empty object pool. Entry-guard object visits are `18*(N-1)+k*N*(N-1)/2`, giving 558 and 9486. Two tail checks freshly hash each newly introduced object, adding `2*(18+N*k)`. The exact after-calls comparison is therefore 594 and 10,674. Each of two explicit later guards adds the whole current unique-object count: 36 or 1188 visits in total. The all_new quadratic prefix term remains explicit; metadata-summary caching does not remove fresh object bytes or their hashes.

The existing old-source guard schema-walk model is `2*N*(N+1)=2112`. The frozen target is at least a twofold reduction, hence observed walks must be at most 1056. Each new before/output envelope is first summarized once, so the unchanged current source has 64 unique summary entries and an expected 64 schema walks per trace; its retained reference slots are `32*(18+36)=1728`. This is a named schema-walk category only. Encode, decode, log admission parsing, source/authority checks, directory scans and all fresh integrity hashing remain separate work. Old saved timings 2.269 and 4.334 seconds are context, not a current controlled speed comparison.

Each successful cohort retains exactly 138 files: one lock, four root JSON records (cohort, call registry, stage registry, completion), three object-pool files, 32*4 call files and two stage files. Journal atomic attempts are `3+2+32*7+2+1=232` per trace: constructor, begin-stage, calls without progress callback, finish-stage and completion. Ordinary rewriting does not retain one separate final path per publication. The fixture has two capped records per trace (ASSERTIONS and RESULT, each 64 KiB), a pair DESIGN capped at 8 KiB and TRACE_RESULTS capped at 128 KiB. The latter is rewritten after each trace and explicitly records whether the pair is complete. A successful first trace never establishes pair success.

## Finite allocation

The allocation table in `BYTE_SCHEDULE.json` totals **13,100,862 bytes**. Subtracting the 2 MiB initial package leaves a full incremental forecast of **11,003,710 bytes**. The aggregate cap remains **16 MiB**, with **3,676,354 bytes** between the table and that cap. No generic 8 MiB per-Journal quota is multiplied and presented as a source derivation.

| Allocation group | Bytes |
|---|---:|
| Pool headers, admission lines and raw packs | 695,808 |
| Journal metadata and snapshots | 2,287,616 |
| Trial bindings, control, source and scalar admission | 49,470 |
| Fixture assertions and reports | 401,408 |
| Real parent and child console | 1,454,080 |
| Initial package and source snapshot | 3,145,728 |
| Concurrent temporary and fail-fast growth | 786,432 |
| Unsettled ordinary and protected publications | 2,174,976 |
| Persistent closure protection | 2,097,152 |
| Counter old/new allowance | 8,192 |
| **Total** | **13,100,862** |

The source-only JSON template sizes are: before envelope 2724 bytes under its 8192-byte allocation; output envelope 5467 under 16384; open/close lines 282/292 under 512 each; call receipt with two 38-counter maps 4718 under 8192; 32-call registry 3727 under 8192; stage receipt 687 under 2048; completion 5123 under 8192. SHA placeholders have exactly 64 characters and numeric-token placeholders conservatively use 32 bytes. These are scalar JSON descriptions, not constructed arrays or target serializer execution. Journal cohort, trial and nested binding reuse the accepted CACHE01 proof, now with a strictly smaller path cap: their 8192/4096/16384 allocations are unchanged.

The initial package remains at most 2 MiB and 64 files; selected source snapshot at most 1 MiB and 40 .py/.md members plus the plan; each source at most 256 KiB. The maximum JSON-encoded path is tightened from 2048 to **1024 bytes**, checking both ASCII-escaped and UTF-8 serializers before launching. The finite evidence-map cap remains the unchanged publisher limit of **440 entries**. A compact map key/value pair costs at most `1024+70` bytes, so 440 entries plus the publisher-enforced 32 KiB non-map evidence/certificate allowance is **514,128 bytes**, below the unchanged 1 MiB certificate slot. The adapter enforces its map bound and the final capped publication remains authoritative. The physical-file count is a different census: `450-64-5-2+40+6=425` conservatively bounds the immutable evidence map after excluding the initial package, outside files and counter, then restoring original sources and six individually bound plan/freeze/runtime/matrix/schedule/outside-claim files. Snapshot files and the global attempt ID were already counted. Mutable counter inspection does not enroll that counter in the immutable certificate. The adapter uses a separate 450-file aggregate census cap.

The 13 protected slot caps sum to 1,650,688 bytes within the persistent 2 MiB protection, leaving 446,464 unassigned. Only the exact attempt namespace changes to `check_runs/R04_E05_TRACE01`; the counter/reservation algorithm and protected capacities stay unchanged. The inherited top-level outcome-assertions slot is reserved but unused. In addition to physical payload allocations, the table duplicates all 1,650,688 assigned protected bytes as unsettled reservations. It also includes two 256 KiB ordinary unsettled allowances, two 256 KiB simultaneous ordinary temporary payloads, and a 256 KiB unexpected failure/partial/poison allowance. No write settlement, successful cleanup or reservation refund is assumed.

Failure inside the fixed callback can only expose one of the fixed 18-array states already counted; its partial dump is bounded metadata referencing the same object versions. A single call failure terminates the one test method. Independent parent/wrapper closure can still fail, and every failed payload/reservation remains retained. The counter allows at most one visible failed counter temporary before later publication blocks. No failure triggers another trace invocation, new scientific grant or automatic retry. A partial, corrupt, missing, overrun or unknown-closure result consumes the future attempt.

All three preflights require the fresh current physical logical-byte total plus the entire incremental forecast to fit 16 MiB. Already-created files are deliberately counted again. The persistent constraint `retained + reserved + remaining_protection + 8192 <= 16 MiB` also remains enforced. These are logical retained payload/reservation bounds, not allocated filesystem blocks, RSS or a universal filesystem availability guarantee.

## File envelope and external observation

The finite physical-file envelope is **450**: 64 initial package + 41 snapshot + 292 successful fixture/trial files + 13 real parent/global-ID files + 5 outside wrapper files + 2 counter files + 2 concurrent ordinary temporaries + 31 additional failed/quarantine/retained-temporary paths. The 292 are 276 Journal interior files, ten control/source/admission/assertion/result files, four trial/binding files and two pair reports. The surplus covers both prospective poison paths, call/stage/admission/partial failure markers, counter temporary and failed closure-slot publications; it is capacity for one failed prefix, not permission for additional tests.

The compact external inventory has at most 450 rows of at most 1280 bytes plus a 4096-byte envelope: **580,096 bytes**, below the 576 KiB allocation. Each row may contain only the bounded encoded path, SHA256, bounded size and fixed keys. The coordinator must preserve that compact schema or derive a new bound.

| External allocation | Bytes |
|---|---:|
| Observer source | 8,192 |
| New one-use lease | 8,192 |
| Observer claim | 512 |
| Observer receipt | 48,640 |
| Tool-result record | 16,384 |
| Compact evidence inventory | 589,824 |
| Intake/report | 131,072 |
| Resource closure | 65,536 |
| **Total** | **868,352** |

The observer source/lease/claim/receipt subtotal is 64 KiB. The proposed external cap is 1 MiB with 180,224 bytes of remaining headroom. Internal 16 MiB plus external allowance is 17,645,568 bytes, below the overall **17 MiB** cap of 17,825,792. The observer is coordinator-owned and must be separately adapted/reviewed; it is not executed in source preparation. The existing lifecycle framework is reused, with no new supervisor implementation.

## Timer and authority scope

The timed trace scope preserves construction, stage lifecycle, 32 callbacks, two explicit fresh guards and completion inside the named Python I/O wrappers. Fixture setup, aggregate admission, post-timer exact same-live load, inventory and report serialization remain outside the old comparable timer, with their scope and counters retained separately. The new outer observer includes startup, both traces, adapter audit, certificate/closure and cleanup. Named Python API invocation counts are not OS syscalls; DirEntry caching, physical allocation and throughput are not inferred. No counters are reset to hide startup or validation.

The unchanged closed-attempt policy allows the same live enrolled Journal to inspect its completed cohort while its worker session remains live. The fixture retains that post-timer exact state/value byte comparison. Independent evidence separately checks retained bytes without reconstructing arrays or minting a result authority; the certified scientific root set remains empty. Full scientific validation, complete synthetic cohort, real-data fitting and holdout reads remain held.

## Retained costs and preparation

CACHE01's single 60-second reservation remains charged, with its 45-second inner interval contained. Its accepted observed wrapper interval is 1.18245449999813 seconds, its retained logical package is 1,120,336 bytes, and its residual counter reservation is zero; none of these is a refund. R3 remains charged 45 seconds (30 inner contained), including its 28,213-byte unresolved planned-publication reservation. R2 remains charged 45 seconds; the dependency probe 10 seconds; E03 577.320322292071 seconds; E04 82.65840783398016 seconds. No previous budget permits this pair.

One stdlib AST/scalar JSON sizing helper measured **0.0073466249741613865 seconds before its write**. This is a partial helper interval; full source preparation, reading, writing, review and tool overhead remains unknown, not zero. Independent review also found that a draft resource proposal raised the map cap to 600 despite the unchanged publisher enforcing 440. This was corrected in the adapter/preflight/schedule to 440 with the 425-entry proof above; the publisher and its 32 KiB non-map limit are unchanged. This was a static review finding, not a failed runtime attempt. One source-read helper exited 2 because it asked for the nonexistent old `ADMISSION_SPEC.json`; the actual preserved document is `ADMISSION_SPEC.md`, subsequently read. A later stdlib-only plan coherence helper raised KeyError because the draft plan lacked the explicit empty `mock_supervisor_cases` field required by the finite preflight; the fixture owner added the explicit empty field, and the same restricted coherence check then passed. No target or NumPy import, array construction, tests, process fixtures, trace execution, compilation, model/data/holdout read or numerical callback occurred. No owned runtime processes were created. Both global research/formal gates remain unmet.
