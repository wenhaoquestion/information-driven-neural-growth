# R04-E05-R2 finite fault-matrix byte schedule

This is a source-only allocation for the unchanged **19 test methods, 12 Journal fixtures and 15 mock-supervisor cases**. The conservative total is **10,205,381 bytes**, leaving **6,571,835 bytes** below the inclusive **16,777,216-byte** ceiling. The total includes the complete 2 MiB protected allowance, not just its presently assigned slots. It is a conditional admission bound, not an execution admission, a measured storage result or a promise of completion.

`BYTE_SCHEDULE.json` is the machine-readable schedule. Its `row_allocations` give exact multiplicities and integer payload allocations. `source_refs` records the immutable R1 source SHA-256 values and definition line spans. Final R2 hashes and exact package/snapshot byte counts remain the runtime owner's freeze obligations. No learner, target module, NumPy, test, compiler or process experiment was invoked to derive these allocations.

## Required finite input conditions

- Initial R2 regular-file payload inventory **P <= 2,097,152 bytes and at most 64 files**. It includes this resource package, preserved interrupted evidence, all other source/report files, and any pre-existing new-version artifacts. A new prelaunch inventory must use actual bytes and file counts; this is not permission to omit files by suffix.
- Selected source snapshot, including `FAULT_PLAN.json`, **S <= 1,048,576 bytes**. At most 40 `.py`/`.md` source members, at most 41 snapshot members including the plan, and no source-copy payload above 262,144 bytes. There are no old runs to copy or erase.
- Each full absolute path, including prospective nested fixture paths, snapshot paths and temporary names, occupies at most **2,048 bytes including quotes when JSON-encoded**. Check the larger of ASCII-escaped and UTF-8 JSON forms. Checking only a source path's unescaped length does not establish this condition.
- The real certificate's `evidence_files` has at most **440** entries. The certificate excluding that map is at most **32,768 bytes**. The full certificate is at most **1,048,576 bytes** before any write reservation. No unconstrained source/config/inventory object may be added to its non-map portion.
- Runtime numeric JSON tokens used in the sizing envelopes have at most 32 bytes. The persisted aggregate counter is at most 4,096 bytes; old and new counter payloads together use the separate 8,192-byte allowance. Protected slot IDs are short; do not persist a full path for every counter event.
- The copied admission is at most 262,144 bytes. Console bytes and final failure messages are capped before writing. The unexpected-error path must reject a payload outside the finite allowance, retain quarantine, and use the preallocated outside failure slot where ordinary quota operations are uncertain. It may not convert an unbounded exception representation into a successful admission claim.
- There is one actual worker, no retry, no extra test pattern and no new source/state trace. A quota refusal remains a failed or incomplete attempt.

## Allocation by component

| Component | Allocated bytes |
|---|---:|
| 11 scalar-only Journal interiors | 236,544 |
| Trial claims, bindings, poison records and fixture sources/controls | 374,724 |
| 15 mock-supervisor lifecycles and retained certificate partials | 820,481 |
| Unresolved reservation allowances, including the real certificate | 1,282,048 |
| Ordinary actual-parent records and capped child console | 1,454,080 |
| Initial package P plus source snapshot S | 3,145,728 |
| Concurrent ordinary temporary payloads and bounded unexpected failure growth | 786,432 |
| Full persistent protected allowance | 2,097,152 |
| Counter old/new/temp allowance | 8,192 |
| **Total** | **10,205,381** |

The projected incremental allowance excluding original P is **8,108,229 bytes**. A preflight can compare the exact initial inventory plus that allowance with 16 MiB. Comparing current inventory plus the entire incremental allowance at the parent/worker gates is even more conservative and may refuse after counting already-created files twice; it is a refusal check, not an additional ledger charge. Every gate must also verify the current physical inventory is covered by the persistent retained/reserved account. No stage obtains credit for assumed cleanup or a missing receipt.

## Fixture multiplicities

The twelve Journal cases include one constructor rejection before a Journal is bound. The other eleven each retain a cohort identity, call registry, stage registry, pool format and three empty files (lock, object pack, admissions log). All payload values are literal built-in dict/list/int/bool values. Consequently the pool contains **zero array objects**; no array-size or full-model topology assumption is used.

The matrix has five call directories: four closed calls with before/output/intent/receipt files and one reentrant failure with before/intent/failure/partial files. It has five stage intents, three stage receipts, two completion records and one enrollment plan. This gives **108 inner-Journal file paths**, including the empty files. Twelve trial records, eleven Journal bindings, eleven poison records, twelve tiny control files, twelve 26-byte source files and one retained synthetic STOP give **59 additional paths**.

The fifteen mock cases create 45 tiny plan/resource/freeze files, 15 irreversible ID records, 15 claims, 14 starts, ten mock child-start records, ten mock reports and eleven exits. The certificate faults retain six original committed certificates, two full temporary certificates, one one-byte partial and one fresh reconciliation certificate. One reconciliation approval and one reconciliation claim complete **132 mock paths**. The six original certificate files include the failed-before-acknowledgment cases; their existence never confers acceptance.

The total is **299 fixture paths**. These are path counts derived from the fixed branches, not a proposed number of test calls. Denied retry/load/mutation assertions do not add new successful lifecycle writes. The retained same-size source corruption and synthetic STOP rename add no duplicate payload.

Source anchors are the immutable R1 `tests/test_outcome_policy.py` inventories at lines 22–53, fixture construction at 124–145, mock construction at 153–185, closed-publication faults at 262–296, certificate fault branches at 449–584, and fresh reconciliation at 586–609. The exact definition spans and source hashes are also retained in the JSON; future R2 line shifts do not silently change these baseline semantics.

## Record envelopes

The source-only derivation serializes transcribed record templates with maximum path strings, fixed 64-character hashes and 32-byte numeric tokens. It does not call the adapter serializer. Checked template upper sizes are:

| Record | Serialized envelope | Allocated maximum |
|---|---:|---:|
| Journal cohort identity | 7,048 | 8,192 |
| Trial-to-Journal nested binding | 11,505 | 16,384 |
| Empty-pool format | 2,538 | 4,096 |
| Mock supervisor claim | 15,358 | 24,576 |
| Mock certificate, including reconciliation approval path | 24,024 | 32,768 |
| One complete Journal/pool IO map | 2,123 | 4,096 |
| Real certificate map plus non-map allowance | 963,810 | 1,048,576 |

The real map bound is `2 + 440 * (2048 + 68) + 32768`. Each entry includes the bounded quoted key, colon, quoted 64-byte digest and separator. An inventory bound for the current fixed layout is `299 - 15 + 41 + 11 + 40 + 3 + 2 = 381`: the fifteen mock global-ID files are outside the actual attempt tree; the other terms are snapshots, real pre-certification files, live source files, external plan/freeze/real-ID bindings and the added outside claim/schedule bindings. The 440 limit leaves 59 entries of margin; additions still require the explicit count guard.

The evidence-map count is distinct from the whole-aggregate physical-file count. The latter is bounded by `64 + 299 + 41 + 16 + 5 + 2 = 427 <= 440`: initial package, fixture paths, snapshots, real-parent/global bookkeeping, the five outside files, and two spare bounded paths. The initial 64-file cap is enforced independently of P; a byte cap alone cannot bound arbitrary zero-length files. Failed counter temporaries cause a preflight/accounting rejection and cannot be used to continue toward a successful certificate.

Small-record allocations follow the same source structure: a call receipt contains two 38-counter maps and fixed hash/scalar fields and fits 8 KiB; a completion contains one map and fixed hashes and fits 4 KiB. Intent and single-entry registry records fit 2 KiB and 1 KiB respectively. Scalar snapshot envelopes fit 512 bytes: the largest successful value is `{'value': {'nested': [1, {'v': 2}]}, 'state': {'step': 1}}`, tagged using the fixed `atom`/`dict`/`list` grammar; the partial state is smaller. A poison message is truncated to 2,048 Unicode characters by `TrialCapability.poison`; its UTF-8 JSON form is at most 8,192 message bytes, with the remaining fixed fields fitting the 16 KiB allocation. These are fixed-fixture arguments, not a universal serializer theorem.

Relevant baseline implementations: R1 `attempts.py:146` and `:177` write/exclusive-write; `:314` nested identity; `:343` first poison; `:519` reservation; `:635` mock reports; `:649` exits; `:746` certificate publication; `:789` one fresh reconciliation. R1 `durability.py:476` atomic replacement, `:826`/`:866` stages, `:970` failure records, `:997` calls and `:1129` completion. R1 `object_pool.py:740`–`:760` gives the built-in scalar grammar. `evidence.py:332`–`:462` defines the actual evidence inventory and returned summary.

## Protected closure slots

The following exact paths are under the single admitted real attempt or the single `outside_launch` namespace. Mock paths never receive these protected classifications. `BYTE_SCHEDULE.json.protected_slots` is the implementation-facing table.

| Short ID | Scope / file | Cap bytes | Rule |
|---|---|---:|---|
| cert | real attempt / certificate.json | 1,048,576 | One publication |
| pre_resource | real attempt / resource_receipt_before_certification.json | 65,536 | One publication |
| parent_outcome | real attempt / parent_outcome.json | 65,536 | One publication |
| deadline_breach | real attempt / deadline_breach.json | 8,192 | One publication |
| actual_exit | real attempt / exit.json | 4,096 | One publication |
| child_report | real attempt / child_report.json | 131,072 | One publication |
| test_result | real attempt / test_result.json | 65,536 | One publication |
| assertions | real attempt / outcome_fixture_assertions.json | 131,072 | One publication |
| out_claim | outside_launch / claim.json | 16,384 | One exclusive publication |
| out_events | outside_launch / events.jsonl | 16,384 | All appends combined |
| out_console | outside_launch / parent_console.log | 65,536 | Entire stream |
| out_outcome | outside_launch / outcome.json | 16,384 | One atomic publication |
| out_failure | outside_launch / failure.slot | 16,384 | Preallocate exactly; later failure-only overwrite has unchanged length |
| **Assigned** | | **1,650,688** | |
| **Unassigned but still protected** | | **446,464** | No additional writing entitlement |

The outside outcomes contain bounded scalar summaries and hashes, not full inventories or source maps. The wrapper's 16 KiB outcome temporary fits the ordinary peak envelope; a possibly ambiguous outside write also fits the one-off failure allowance. The already allocated fixed failure slot remains available without new file growth if counter publication is uncertain. It cannot be used to repair accounting, acknowledge a certificate or issue a new run.

Protection must persist across new `AggregateBudget.from_environment()` instances. For every ordinary reservation the shared invariant is:

`retained + pending + protected_remaining + counter_allowance <= 16 MiB`.

A protected reservation atomically transfers its bounded byte debit from `protected_remaining` to a specific slot's pending allocation. Never release protection and then reserve in a second step. The slot's cumulative debit is not refunded, including ambiguous failure. Settling actual growth must preserve outstanding reservations when it cannot prove the write's outcome. Short slot identities and bounded aggregate metadata keep the 4 KiB counter cap meaningful. A normal `_uncertain` flag cannot authorize an unaccounted new failure file.

## Temporary and uncertain writes

The schedule separately counts retained physical payloads and conservative unresolved reservations. This deliberate overestimate is not an instruction to double-charge actual successful writes.

- The closed call-intent and stage-intent replacement faults each leave a new target and a reservation that was not settled: **2 × 2 KiB** extra.
- Six original mock-certificate faults and the fresh reconciliation after-replace fault can retain their reservations: **7 × 32 KiB** extra. The full/partial physical files are already in the mock row.
- A real certificate publication can leave a full ambiguous reservation: **1 MiB** extra, in addition to the physical protected payload.
- The ordinary peak has **2 × 256 KiB** for concurrent new temporary/append payloads while old targets remain counted, plus **256 KiB** for one unexpected failfast failure/quarantine prefix. Later denied operations cannot silently start additional writes or retries.
- Counter old/new replacement has its own **8 KiB**; empty lock files have zero logical payload. No compression, deduplication or deletion credit is assumed.

This is logical file-payload accounting. Filesystem metadata, allocation blocks, directory entries and RAM are outside this byte unit, not asserted zero. OS/fsync/cleanup completion and wall-clock limits are separate admission obligations.

## History and execution scope

`history/derive_schedule_STOP03.py` preserves the interrupted draft byte for byte (SHA-256 `9cf29f620a68f55ab890ea743fb5b6fc96060b4421e3f08f3643d5d0a07889c4`). `history/STOP03_GUARD_BLOCKED.json` records the attempt that exited at the active-control guard before any sizing output. It must not be relabeled a successful diagnostic.

After explicit RESUME03 and an active-control/STOP-absent check, one standard-library AST/literal serialization pass completed. Its shell tool reported 0.00620025 seconds for the source-analysis process. `history/BYTE_SCHEDULE_FIRST_SIZING.json` preserves that initial allocation. The final JSON only applies the agreed protected-slot classification delta to those saved sizing results; unchanged template analysis was not rerun. Tool/API, editing, review, interpreter startup and other source-preparation overhead are unknown, not zero.

Historical E03 **577.320322292071 seconds** and E04 **82.65840783398016 seconds** remain unchanged. No prior unused time is reused. This source package does not supply a full-scientific payload proof, fresh test evidence, runtime completion or a lease. The final R2 source freeze, outside-launch review, counter-protection review, exact prelaunch inventory and coordinator admission are still required.
