# E15 metadata accounting delta — no execution admission

Implementation accounting for F21-RESOURCE-OPEN05. **The whole resource envelope remains incomplete.** No production/spec change, project/NumPy import, data read, model, probe, test or target slot occurred.

Source-schema mirrors bound before at19,234 bytes; ordinary non-rank output at25,808; full cached/fallback rank output at63,309; terminal output at252,123. These finite tagged-metadata envelopes fit the262,144-byte ordinary cap. They are scalar JSON-length calculations, not generated outcomes. Source pins, schema dimensions, refs, strings and each output-family mirror are in the companion JSON.

| Family | Retained | Writes | Per-record bound bytes |
|---|---:|---:|---:|
| call_before | 766 | 766 | 20,000 |
| ordinary_nonrank_nonterminal_output | 741 | 741 | 32,768 |
| rank_output | 24 | 24 | 65,536 |
| terminal_output | 1 | 1 | 262,144 |
| call_intent | 766 | 8,248 | 4,096 |
| call_receipt | 766 | 766 | 262,144; conditional 16,384 |
| call_registry | 1 | 767 | 262,144 |
| stage_registry | 1 | 2 | 1,024 |
| stage_intent | 1 | 2 | 8,192 |
| stage_receipt | 1 | 1 | 65,536 |
| cohort | 1 | 1 | 194,490 |
| enrollment_plan | 1 | 1 | 4,096 |
| pool_FORMAT | 1 | 1 | 16,384 |
| completion | 1 | 1 | 2,097,152; conditional 131,072 |
| journal_lock | 1 | 0 | 0 |

Call atomic writes are `7×766+5950=11312`; setup/stage/completion add9. FORMAT adds one append. There are3,073 retained metadata files, including3,064 call files. Every progress and registry rewrite is charged; only the latest successful version is retained.

Plain-schema arithmetic: intent union1,384 bytes; registry131,776; stage receipt51,750; enrollment629. Names use64 characters; request keys conservatively union the actual screened argument fields. The cohort bound is `22178+4×(6×4096+70)+65536+8192=194,490`: exact81-source map, up to4 future pin paths at existing Journal UTF8 path quota with worst JSON escaping, config quota, and padded fixed identity/limits.

The open term is **plain IO counter width**:38 fields twice per receipt and once in completion. The typed-snapshot256-bit integer constraint does not cover these dictionaries. This task has not closed all source/control/read multiplicities and does not invent a smaller digit bound. CONTROL currently has84,698 bytes; that is an observation, not an immutable future cap.

Using only existing receipt/completion caps, retained metadata≤248,024,954 bytes and serialized writes≤479,482,746. Journal peak upper is `473820031+10728000+248024954+2097152=734,670,137` bytes, 63,581,497 above671,088,640. This loose upper fails to establish fit; it does not prove actual overflow.

Conditionally, if every IO scalar token is≤129 characters (128 magnitude digits plus sign), the source mirrors are receipt12,200 and completion109,060; rounded bounds16,384 and131,072 give retained metadata≤57,806,714, writes≤289,264,506, and Journal peak `473820031+10728000+57806714+262144=542,616,889`, leaving128,471,751 bytes. **That digit-width antecedent is neither imposed nor proved here. This conditional arithmetic is not a resource certificate.**

The retained sum already includes old destinations. A successful single-writer atomic operation adds one largest new temporary; it does not double the entire tree. Conditional same-target old+new≤524,288, while extra peak is262,144. Aggregate counter old+new8,192 lies outside Journal; pool append bytes remain in pack/log. Failed temporaries stay retained. Failure marker/partial serialization is best-effort under the same caps and may leave incomplete evidence; protected64MiB is not ordinary capacity. No complete failure-dump guarantee is inferred.

Full pipeline read/hash/fsync, future approval/grant sizes, repeated capability/CONTROL reads and numerical import alias multiplicity remain outside this delta. Parent retains separate corrected fsync accounting. F21-RESOURCE-OPEN05 and no-admission status remain unchanged.

Ledger:11 prior commands (including2 failures),1 successful publication,1 reserved readback; **26/60 conservative command seconds**. Failures were a missing SOURCE_FREEZE read and a publication-script bracket SyntaxError before writing. All81 production hashes matched. This is source accounting, not a test or retry.
