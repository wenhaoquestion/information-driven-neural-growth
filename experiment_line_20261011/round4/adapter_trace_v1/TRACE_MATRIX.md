# E05-TR-01-v1: exact engineering trace pair

Source preparation only. One future test method contains, in order, `32_unchanged` and `32_all_new`; both must complete all 32 calls, close their one stage and cohort, pass the exact final state/value comparison and meet the frozen mechanism target. A first-trace-only result never constitutes pair success. Failure, incomplete publication, an overrun or unknown closure consumes the proposed one-use attempt. There is no automatic retry or scientific result release.

The original source identities remain `adapter_io_v3/tests/test_tracebench_v3.py`, `TEST_PLAN.md`, and `ADMISSION_SPEC.md`. The old v2 `RESULTS.json` reference is SHA256 `59c8e816e783641425be0203ff6a4fac6e7a01e1af5c5d09f792443890af090c`; its rounded 2.269/4.334 second observations are historical context, not a contemporaneous comparison. Old code and saved arrays are not loaded.

## Exact synthetic geometry and deterministic formulas

The geometry remains d=5, h=4, c=6, with 18 arrays: four parameter/moment/variance/age blocks of shapes (5,4), (4), (4,6), (6), then two length-4 integer arrays. Float arrays use float64 and integer arrays int64. There are 1,792 raw array bytes, plus two scalar integers represented separately in JSON (the older source accounting model allows 16 scalar bytes). Initial serial offsets are 100000 through 1800000. `next_id=1800004` remains fixed; `step` increases to 32. These ages/IDs deliberately exercise serialization and are not claimed to describe reachable training states. The callback only adds one to each array for `all_new`; neither mode executes a learner, optimizer or forward pass.

For N=32, A=18 and C=0 or 18 newly changed arrays per call:

| Named quantity | Formula | unchanged | all_new |
| --- | --- | ---: | ---: |
| Unique typed objects U | A+NC | 18 | 594 |
| Retained pack bytes | 1792*(1+N*C/A) | 1792 | 59136 |
| Entry-guard fresh object visits E | A*(N-1)+C*N*(N-1)/2 | 558 | 9486 |
| After-call visits | E+2U | 594 | 10674 |
| Timed final visits | E+6U | 666 | 13050 |
| After same-live load visits | E+7U | 684 | 13644 |
| Timed strict guards | constructor1+begin1+calls32+explicit2+finish1+complete1 | 38 | 38 |
| Post-load strict guards | timed+1 | 39 | 39 |
| Guard snapshot schema walks | 2N, each distinct before/output envelope once | 64 | 64 |
| Cache reference slots | N*(18+36) | 1728 | 1728 |
| Journal atomic publication attempts/completions | 3+2+7N+2+1 | 232 | 232 |

The frozen old-source guard schema-walk model is `2N(N+1)=2112`. The required reduction remains at least twofold (`2*observed<=2112`); the finite source predicts 64 walks, a 33-fold ratio in that named category. This is not a timing target or general throughput claim. Encode, decode and admission parsing are outside this schema-walk category. The all-new path retains quadratic fresh-byte prefix verification, shown explicitly by the C*N*(N-1)/2 term. Summaries do not authorize skipping current object bytes.

## Actual fixture/API correction and rejected hypothesis

The old source constructed `Journal` without the required current `TrialCapability`. Each new fixture now obtains a genuine `WorkerSession.current().trial(name, fixture=True)` and constructs its Journal at that capability's fresh `cohort` root. Trial names are `tracebench_v3.32_unchanged` and `tracebench_v3.32_all_new`; exact SHA-derived paths and constructor identities are frozen in `TRACE_MATRIX.json` and `FAULT_PLAN.json`.

Independent source review rejected the initial hypothesis that `j.load` after `j.complete` necessarily required a detached certified grant. The cohort is closed at that point, but the same live worker/trial is still active; `WorkerSession.finish` has not run. The current `TrialCapability.check_access`, Journal stage validation and load path permit the original same-live load. Therefore the original dtype, shape, raw-byte and scalar comparisons and `post_timer_load_io` are retained. Only decoded arrays are detached here; no detached result Journal or fabricated grant is created. The parent certificate returns an empty validated root set, so no scientific capability is released.

## Timer, I/O and retained assertions

The original timer still starts after initial state and fixture admission preparation, immediately before construction, and ends after construction, stage lifecycle, all calls, two explicit fresh guards and cohort completion. Trial/control/source/admission allocations are outside that interval, as are same-live exact load, inventories and report serialization. Overall supervisor accounting includes these excluded operations and parent evidence audit. New initial/entry/explicit-guard counter snapshots are instrumentation inside the same interval; no claim of identical timing overhead is made.

The original named Python API wrappers remain unchanged and include aggregate-counter I/O that occurs inside Journal operations. Their counts are Python API invocations, not OS syscalls. Directory-entry caching, physical allocation, RSS and general throughput are not inferred from these counts. Initial, entry, after-call, explicit-guard, timed-final and post-load boundaries are retained. Per-trace `ASSERTIONS.json` and `RESULT.json` are each capped at 64 KiB; pair design is capped at 8 KiB, each admission at 4 KiB and the updated pair report at 128 KiB.

The independent stdlib adapter requires exact two-trial ownership, source/config/resource identities, all 64 complete call chains, both stage/completion chains, every before/output envelope, typed pool admission chains, exact known synthetic payload bytes, source-derived counters and the two per-trace assertions. It regenerates only finite known reference bytes with scalar `struct.pack`; it never imports NumPy or the Journal, deserializes a saved model, launches work or creates a grant. Both final state and value are checked independently against freshly read retained bytes. Pool validation maps typed IDs to expected payloads and does not assume that initial construction order equals sorted snapshot traversal order. Journal JSON hashing uses `ensure_ascii=True`; pool/attempt canonical hashing uses `ensure_ascii=False`.

These are proposed runtime evidence requirements. Source/AST review is not a runtime pass. A new independent coordinator intake, exact source freeze, finite resource proposal and one-use execution lease remain prerequisites.
