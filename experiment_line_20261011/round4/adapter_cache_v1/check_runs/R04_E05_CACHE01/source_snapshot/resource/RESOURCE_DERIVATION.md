# CACHE01 finite resource derivation

This is a source-only proposal for the seven methods and 27 cases of `E05-CR-01-v1`. It does not admit execution or report a test pass. The proposed single invocation has a 60-second outside cutoff containing 45 seconds of inner work, one worker and one numerical thread. No source argument proves completion within that time. The existing interpreter binding is reused without another dependency probe.

The internal finite allocation is **10,360,940 bytes**, within the existing **16 MiB** aggregate cap. Its full incremental component is **8,263,788 bytes**, after the initial package allowance of 2 MiB. External observer and reporting allocations total **933,888 bytes**; 16 MiB plus this external allowance is **17,711,104 bytes**, below the proposed overall **17 MiB** cap by **114,688 bytes**. All values refer to logical retained payloads and conservative reservations, not APFS allocation, process RSS, or a universal filesystem completion guarantee.

## Exact fixture inventory

Six direct pools each retain precisely `FORMAT.json`, `objects.pack`, and `admissions.jsonl`. Across those pools, the fixed test source encodes eight objects of two float64 elements: **128 raw bytes**. Seven object admissions close; one deliberately fails after its complete 16-byte blob and before the close record. Thus the logs contain eight open lines and seven close lines. The partial pool remains quarantined. No decoder, numerical kernel, learner, or target module was executed to obtain these counts.

The per-method object counts are 1 for LRU, 1 for typed-reference validation, 1 for dangling references, 1 for the reference quota, 2 for outstanding admission (one closed and one open), and 2 for the orphan case. Same-type rejected references, bool/subclass fields, and three duplicate references do not create more objects.

The three stage fixtures each retain a 13-file Journal: one cohort, one call registry, one stage registry, one lock, three empty-object-pool files, four call files, and two stage files. Each makes exactly one successful scalar call `warm/terminal` with charge 1, and closes stage `warm`. Its later integrity rejection occurs before any new call intent or callback. Each also has three outer trial files (`trial.json`, `journal.json`, `poison.json`), its control and source files, and one retained original of the deliberately corrupted stage member. This is **57 files** for all stage trials. The copied source is exactly 36 bytes per trial.

Every stage mutation changes the first literal `"warm"` to `"warn"` while preserving file size and restoring the original nanosecond mtime. Original bytes are separately retained. The first post-mutation operation is the same live Journal's `guard`; the exact stage hash/receipt error is required. Later call and load rejection cannot substitute for that integrity assertion. No fixture is reopened for execution or released as a scientific result.

Seven `ASSERTIONS.json` paths preserve all 27 case rows. They are rewritten after each case, for **27 publications** in total. Each publication is explicitly capped at **65,536 bytes** in the test source before writing. Retained allocation is seven caps, **458,752 bytes**; old-plus-new replacement peaks are separately budgeted. The 27 publication lengths have an additional cumulative-write ceiling of **1,769,472 bytes**, which is I/O work, not simultaneous retained storage. Deduplicated metadata envelopes and compact warm-cache counter observations live in those same files. There are no additional array or envelope artifacts.

These counts give **82 planned fixture files**: 18 direct pool files, seven assertions, and 57 stage-trial files. There are no mock supervisors, reconciliation fixtures, new traces, complete training cohorts, or model artifacts.

## Payload sizes and retained reservations

`BYTE_SCHEDULE.json` contains 32 explicit count-times-payload rows. It does not multiply a generic per-cohort quota by nine. The local fixture allocations are:

| Group | Bytes |
|---|---:|
| Six direct pools | 32,384 |
| Seven assertion files | 458,752 |
| Three Journal interiors | 86,016 |
| Trial bindings, poison, control, source, and originals | 117,228 |
| **Fixed fixture subtotal** | **694,380** |

The source-only JSON serialization uses a 2,048-byte encoded full-path bound and 32-byte numeric-token bound. With placeholder hashes and scalar headers, it obtains these upper template lengths: open admission 274 bytes; close admission 290; direct pool format 2,508; Journal cohort 7,007; nested Journal binding 11,434; trial record 2,270; call receipt with two 38-counter maps 4,721. Their row allocations are respectively 512, 512, 4,096, 8,192, 16,384, 4,096, and 8,192 bytes. In particular, a trial record includes a full root path and receives 4 KiB. No array bytes were constructed to calculate these scalar JSON lengths.

The accepted common mechanism is retained: initial package at most 2 MiB / 64 files; source snapshot at most 1 MiB with at most 40 selected `.py`/`.md` members plus the plan; each source at most 256 KiB; at most 2,048 encoded bytes per generated path; ordinary writes at most 256 KiB; counter payload at most 4,096 bytes and old-plus-new counter allowance 8,192. Runtime binding remains once in the initial package and is hash-bound by the plan/spec/freeze; it is not separately copied into the source snapshot.

The immutable plan checks are now the CACHE01 task/schema/matrix, seven test IDs, 27 case identities, six pools, three Journal trials, seven assertion paths, zero mock cases, and a valid case-matrix digest. The parent also binds the exact plan and matrix hashes. The numerical, cost, engine, object-pool and Journal algorithms are outside this change.

The persistent protected allowance remains **2,097,152 bytes**, with the same 13 slot caps totaling **1,650,688 bytes** and **446,464 bytes** unassigned. Only the real attempt namespace changes to `check_runs/R04_E05_CACHE01`; source-bound slot identities cannot be chosen by arbitrary callers. Per-method assertions are ordinary writes; the inherited top-level assertions slot remains available protection but is not an extra planned fixture output. The result filename is the inherited lowercase `test_result.json`.

The schedule additionally reserves **1,650,688 bytes** for unsettled protected publication payloads, even if their physical payloads already exist. This conservatively duplicates every assigned protected cap; it does not assume a successfully settled publication. Two further 256 KiB uncertainty allowances cover one failed ordinary worker/preparation payload with its bounded scalar failure dump/poison writes and a concurrent parent append. Two ordinary temporary-payload allowances cover concurrent worker and parent writes, and another 256 KiB covers unexpected fail-fast marker/partial/quarantine growth. One failed method ends the suite; there is no retry or second attempt. The fixed callbacks contain only bounded scalar state, so a failed Journal dump does not introduce an unbounded model array.

The intentional open-object error is different from a failed write: the opening line and split blob appends occur before the injected exception and remain retained. The budget callbacks settle their observed byte growth. No close publication is attempted. It is still semantic failure/quarantine, not reclaimed storage. Unexpected I/O failures retain whole outstanding reservations; the forecast does not require them to be zero.

The counter preserves `retained + reserved + remaining_protection + 8192 <= 16 MiB`; protected debits persist across fresh budget instances and are never refunded. An existing failed counter temporary blocks a new instance rather than creating an unbounded chain of replacements. Each launch preflight also requires **current physical bytes plus the entire incremental forecast** to fit; already-created outputs are deliberately counted again. A refusal consumes the one-use path according to the supervisor protocol and does not create an automatic retry entitlement.

## File count and external closure

The finite physical-file envelope is **219**:

| Component | Maximum files |
|---|---:|
| Initial source/package/report files | 64 |
| Snapshot members, including plan | 41 |
| Planned fixtures | 82 |
| Real parent records, console, and global attempt ID | 13 |
| Outside wrapper files | 5 |
| Counter and lock | 2 |
| Concurrent temporary files | 2 |
| Additional fail-fast/quarantine/retained temporary surplus | 10 |
| **Total** | **219** |

The 13 real records bound admission, claim, start, child-start, exit, child report, pre-certification resource receipt, certificate, parent outcome, test result, console, deadline breach, and global ID. The ten surplus files cover the single fail-fast prefix's failure/partial/admission markers and retained temporary paths, including closure publication failure; it is a simultaneous-file bound, not permission for ten more tests. Rewrites of the same assertions, registry, or intent do not accumulate new final paths. The counter retains at most one failed temporary and cannot silently restart publication.

A compact external inventory has at most 219 rows, each at most 2,304 bytes including its encoded path, 64-character digest, bounded byte count and fixed keys; a 4,096-byte envelope gives **508,672 bytes**, below 512 KiB. The coordinator must keep that bounded schema or provide a new derivation. It may not expand each row with arbitrary repeated metadata.

| External artifact allocation | Bytes |
|---|---:|
| Observer source | 8,192 |
| One-use lease | 8,192 |
| Observer claim | 512 |
| Observer receipt | 48,640 |
| Tool-result record | 16,384 |
| Compact evidence inventory | 524,288 |
| Intake/report | 262,144 |
| Resource closure | 65,536 |
| **Total** | **933,888** |

The first four allocations total 65,536 bytes. The full external allocation is proposed, coordinator-owned, and includes post-run metadata rather than treating those files as free. It does not authorize a new observation framework, duplicate history tree, or unlimited reports. External observer TERM/KILL/reap policy remains separately reviewed; the proposed observer cutoffs are 58/59/60 seconds. Parent/outside timing includes imports, cases, audit, certification and closure. Neither reservation nor prior elapsed time establishes that the OS will complete the next invocation.

## Reads, cache state, and cost scope

The fixed direct-pool source contains 34 warm calls, hence **68 fresh metadata hash/summarize calls**, 31 strict guards, and seven tail validations. Each warm call also hashes its raw envelope once in the test. There are at most two live cache summaries per direct pool in this matrix, with at most three reference slots. The LRU fixture temporarily sets entry capacity 20 and reference-slot capacity 3 before pool construction and checks slot-pressure eviction. This is not a runtime cache-policy change.

The direct pools' maximum format allocation is 4 KiB, maximum retained log is four 512-byte lines, and maximum pack is 32 bytes. Thus a coarse local bound is 31 × (4,096 + 2,048 + 32) = **191,456 direct strict-read bytes**, plus seven × (2,048 + 32) = **14,560 tail-read bytes**; fresh summary hashing is at most 68 × 8,192 = **557,056 bytes**. These are deliberately local bounds: parent/worker authority checks, input/source checks, Journal validation, external evidence rehashing, and directory enumeration are additional and are not asserted free or included in those subtotals.

Each scalar Journal has at most the fixed 13-file tree and two small snapshot summaries. Its lifecycle has ten `_validate` invocations on the successful intended path through the planned corruption: initialization; begin pre/post; call pre/post; finish pre/post; two positive guards; and the first corrupted guard. Seven use a full entry pool guard and three use the entry-validated prefix, with the additional pre-receipt tail check. The later call/load reject at poisoned access, before another callback or stage admission. Final evidence examines all seven assertion files, all six pool byte streams and all three scalar Journal trees independently; it uses opaque byte hashing, not array decoding or learner execution. Read counts and wall time remain measured diagnostic outputs, not fabricated exact syscall totals.

## Historical charges and preparation

R3's accepted outcome-policy run retained 381 physical files / 1,324,933 logical bytes and observed 2.319103542016819 seconds for its wrapper invocation. Its **45-second reservation remains charged**, containing the inner 30 seconds. Its **28,213 outstanding reserved bytes** are nine planned failed publications and remain charged in the immutable R3 root. They are neither a refund nor extra capacity for CACHE01.

Keep failed R2's 45 seconds, the separate dependency probe's 10 seconds, E03's 577.320322292071 seconds and E04's 82.65840783398016 seconds unchanged. Do not add contained inner intervals again. The new source pass did not import the target or NumPy, execute tests/traces, compile, create arrays, read models/data/holdouts, or launch a process fixture. One restricted AST/scalar-serialization derivation recorded 0.07708766701398417 seconds before its write; that is a partial measured helper interval. Full preparation, reading, writing, orchestration and tool overhead is **unknown, not zero**. Any later source failures and final metadata-only census belong in the paired JSON and parent preparation ledger.

This package leaves cache runtime correctness, observed throughput, complete synthetic scientific fixtures, and both research acceptance gates unresolved. A source freeze and independent review are prerequisites for a separate one-use coordinator execution lease.
