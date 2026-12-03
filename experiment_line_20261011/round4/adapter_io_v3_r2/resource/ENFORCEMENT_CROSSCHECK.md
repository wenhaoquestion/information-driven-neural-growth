# R2 byte-schedule enforcement crosscheck

The reviewed source implements the finite schedule's byte caps and protected-path table. No outstanding byte-schedule mismatch was found after the package-file-count correction below. This is a narrow source review; final source freeze, independent outcome-policy review and a coordinator lease remain required. It neither executes nor certifies the fault suite.

`ENFORCEMENT_SOURCES.json` binds the exact R2 source hashes and definition spans reviewed. A standard-library AST literal reader compared the 13 protected slots, input-condition dictionary, 256 KiB ordinary-write cap, 4 KiB counter cap, 8 KiB counter allowance and 16/2 MiB aggregate/protected limits with the saved JSON. Every comparison passed. All saved allocation rows satisfy `count * max_payload_bytes == allocated_bytes`. This comparison did not rerun the unchanged template-sizing pass or import any target module.

The `BYTE_SCHEDULE.json.source_refs` hashes describe the immutable **R1 sizing baseline**, not the current R2 runtime. The R2 hashes below and in `ENFORCEMENT_SOURCES.json` describe the reviewed implementation delta. The final root manifest must bind both kinds explicitly.

## Enforced conditions

| Schedule condition | Reviewed enforcement |
|---|---|
| P <= 2 MiB and initial files <= 64 | `finite_bytes.py:143` reads `counter.initial_inventory` and rejects either excess. The final inventory must include later manifests, freeze/proposal/review files. |
| N <= 40, S <= 1 MiB, individual source copy <= 256 KiB | `finite_bytes.py:143` freshly reads and hashes all declared `.py`/`.md` members and adds the plan bytes. `run_checks.py:58` independently requires the exact source freeze. |
| Encoded paths <= 2048 | `finite_bytes.py:63` checks both ASCII-escaped and UTF-8 forms. Preflight checks root plus a 512-character generated-path allowance, every source/snapshot path and each protected path. The fixed ASCII fixture/temp suffix grammar is below that allowance. |
| Real certificate <= 440 map entries, 32 KiB non-map and 1 MiB total | `attempts.py:756` checks all three before `_write` reserves bytes. `evidence.py:68` also checks incoming evidence path length and map membership count. |
| Ordinary single reservation <= 256 KiB | `io_bounds.py:326` rejects larger nonprotected writes before persisting a reservation. A larger unknown payload is a refusal, not an assumed zero-byte success. |
| Exact 13 protected paths and caps | Literal `PROTECTED_SLOTS` in `io_bounds.py` matches the canonical schedule exactly; `finite_bytes.py:100` compares the whole map and modes. Nested mock paths cannot match the real attempt namespace. |
| Protected remainder persists across new instances | `io_bounds.py:192`, `:259` and `:326` persist and validate all slot debits and `sum(debits)+remaining_protection == 2097152`. Transfer to pending reservation occurs under the same lock/write; debits never refund. |
| Old/new counter <= 8192 | `_save` caps the serialized counter at 4096. `io_bounds.py:249` rejects any retained actual `..aggregate_counter.json.` temporary before fresh construction or load under the lock, preventing a new instance from accumulating another unbudgeted counter temporary. |
| Ambiguous writes remain counted | `io_bounds.py:362` settles only after observed delta; unsuccessful writes retain their pending reservation. Expected mock and closed-intent failures have separate conservative allocations. The reviewed code does not assume failed cleanup. |
| One-use protected publications | Non-stream slots reject any second debit; only outside event and console slots admit cumulative appends. The fixed failure slot must be allocated at exactly 16 KiB. |

The current schedule is **10,205,381 bytes**, with **8,108,229 bytes** of conservative increments beyond P. The 13 protected slots sum to **1,650,688 bytes** inside the fully counted **2,097,152-byte** hold. The other **446,464 bytes** remain protected; they authorize no additional output paths.

## Concrete issue found and resolved

The root initially reused `evidence.MAX_FILES = 440` for both certificate-map size and the whole physical aggregate. A 2 MiB package limit alone cannot bound zero-byte files. This review and the independent reviewer identified that distinction before execution.

The agreed source-only correction adds `initial_package_files_max = 64` to the schedule and `finite_bytes` input identity, and rejects a larger initial package. The full fixed physical-file envelope is now `64 + 299 + 41 + 16 + 5 + 2 = 427 <= 440`. The map envelope, including the new immutable outside claim and schedule bindings, is separately at most **381** entries. No byte allocation, test identity or scientific rule changed. The final runtime inventory still must satisfy these caps; the source review does not substitute an earlier count.

## New dynamic records and outside files

The new outside claim hash and byte-schedule hash add bounded hash/scalar fields to the real supervisor spec and resource receipt. The spec remains within the 128 KiB ordinary claim allocation; the finite-preflight summary is explicitly limited to 4096 bytes and fits the 64 KiB protected resource receipt. The two additional evidence-map entries fit the unchanged 440-entry bound. The parent now uses bounded `_reason` text (`run_checks.py:191`) rather than unconstrained exception representations in final records.

The wrapper retains exactly the declared five names: `outside_launch/claim.json`, `events.jsonl`, `parent_console.log`, `outcome.json` and `failure.slot`. Their caps are respectively 16, 16, 64, 16 and 16 KiB. `launch_envelope.py:369` preallocates the fixed failure slot before the parent launch; event and console appends have both wrapper-side aggregate checks and persistent counter slot caps. The final outside outcome is checked against 16 KiB before writing. `launch_envelope.py:147` is a size-neutral fallback into that existing slot and cannot issue acceptance or repair accounting.

The wrapper's new records contain bounded scalar process observations and hashes. They do not retain another copy of the source map or full package inventory. Its socket/control frames are bounded memory messages, not extra retained files. Actual-parent start/child/exit records, source snapshot, lease copy, child console, test/assertion reports, resource receipt, certificate, parent outcome and optional deadline receipt all have schedule rows or protected slots. Read-only detached-load checks create no new model or result artifacts.

The mock certificate partials and their unclosed reservations remain ordinary retained evidence. Protection is not a way to write further mock failures after the fixed suite. The one preallocated outside fallback is the bounded closure path if an ordinary budget instance is uncertain.

## Reviewed R2 bindings

| Source | SHA-256 |
|---|---|
| io_bounds.py | `98ac7edcad10bddf5d4d1b11effd0ce92401dc8463d11c5958c52bf2a3a57abd` |
| finite_bytes.py | `18751a3e07a71c6a75de40264ca3c9a253cde068480be52cc27424ccfab69978` |
| run_checks.py | `96f0d70e013ecb11cffa13e36f34da095fac1276ef8203cac40ae21867527adb` |
| attempts.py | `b58285ab532ebe36c5abeb567d6f34c387ab1774f9abc5a81b375837d6ad6f65` |
| evidence.py | `3a1a1a80e18ab2d49df77bb85dc7f5b4faab02a4652dc1ca92a94cbae0815484` |
| launch_envelope.py | `4691a4dc05bd08340276d55b489ad1e55a4693ed13aa6970b1540e50a62c8ebb` |

The reviewed test source, Journal and object-pool hashes remain exactly the R1 sizing-input hashes (`4b7cbb1b…`, `d5e5d141…`, `c4eb2e07…`). Their full hashes are in the JSON. Any later runtime edit requires checking its affected bound and updating this binding; old sizing evidence must not be relabeled current runtime identity.

## Remaining admission boundaries

No byte-schedule implementation issue remains open at these source hashes. Final freeze must recheck P/file count/N/S/path bounds and preserve every retained failed artifact. Unknown publication or process status still cannot return success. The 16 MiB unit is logical retained file payload plus explicitly reserved peaks; it does not assert APFS allocation, memory, syscall count, time or cleanup success. The outside execution clock/bootstrap and process-ownership obligations are reviewed by their owners and are not proved by this byte crosscheck. Any new external retained output beyond the five frozen wrapper files needs explicit inclusive accounting before launch.

Historical E03/E04 time ledgers are unchanged. Source-review/IO overhead is unknown, not zero. No numerical arrays, raw data, predictions or test outcomes were read; no target code or diagnostic was executed.
