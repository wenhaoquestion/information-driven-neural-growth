# E15 single-screened resource contract — ready for F21 review

This is a pre-outcome source/scalar delivery for R04-T-E15-RESOURCE-CONTRACT01. It grants no execution admission. The original scientific design and F19 acceptance remain unchanged. The frozen operational addendum makes <=900 outer seconds common to all20 logical fits prospectively; this batch can admit only the original screened slot. Candidate, scratch, fixed and utility slots remain unissued. E14's653 charged seconds and unused1147 seconds remain historical; no unused budget is recycled.

The current source cut contains32 Python files,523588 bytes. Every copied file was reread against its hash at collection end with no mismatch. This is a precise observed implementation, not E15's final executable freeze. The final runtime specification, complete source manifest and real_audit.py were absent. Later source changes require a recorded bound delta. SOURCE_BINDINGS_v1.json gives every exact hash, line count and snapshot; SOURCE_TABLE.md is the readable table.

## Numerical witnesses and actual schema sizes

No data, arrays, model, NumPy, project modules, Lean or numerical timing probes were executed here. derive_limits.py uses integer geometry and relaxed legal-width dynamic programming; derive_metadata.py mirrors the current tagged JSON structure with maximal-length placeholder scalars, never outcomes. All values below are upper envelopes or literal limits, not measurements or lower bounds.

| Component | Derived bound | Actual relevant limit |
|---|---:|---:|
| Full18-array state at width48 | 67008 B | each array1 MiB |
| One25-minibatch epoch witness at width48 | 1700824 B | sharded typed arrays |
| Largest packed observation array | 345600 B | 1048576 B |
| Reconstructed rank matrix48x3102 | 1191168 B | reconstruction in RAM, not one admitted object |
| Rank witness, all48 eligible and full fallback | 7072024 B | included in path envelope |
| Packed epoch/endpoints/edit/ranking path component | 466071368 B | included in object pack |
|120 unique stream arrays | 2977920 B | included in object pack |
|24 proposal/factor envelopes | 3737280 B | included in object pack |
| Conservative additional metric arrays | 1033463 B | included in object pack |
| Successful object pack, combined | 473820031 B | 503316480 B (480 MiB) |
| Successful object admissions | <=15958 objects |18000 objects |
| Open+close canonical log pair | <=596 B |16384 B per record |
|18000 such admission pairs |10728000 B |16777216 B (16 MiB) |
| Terminal tagged output snapshot |252123 B |262144 B (256 KiB) |
| Exported endpoint arrays, including retained native data |28009943 B |32 MiB export pool |
| Above arrays plus full4 MiB manifest allowance |32204247 B |33554432 B |
| Endpoint export files |<=6421 |12000 export;16000 whole worker |
| Native retained data arrays |1348240 B in9 files |2 MiB including manifest10th file |

The terminal bound uses765 operations, each with the longest actual category and name and19-digit positive charges,25 checkpoint summaries,24 screened-event/rank summaries, a complete selected state and data specification. It also includes a conservative extra prediction reference. It leaves10021 B under the current metadata limit; the source schema must not grow unnoticed. A context containing current,best and5 full alternative states is19234 B. These checked cases do not prove every possible ordinary snapshot fits the cumulative journal partition; that remains explicit rather than claiming a whole-schema proof.

The object pack leaves29496449 B and2042 objects beyond the successful upper envelopes. Consequently the old draft's additional32 MiB failure allowance cannot be guaranteed at this local pool limit. Global failure reserve cannot override a full local pack, object count or metadata limit. RESOURCE_INTERFACE_DRAFT01.json and its20000-object/512 MiB assumptions are preserved as historical coordination only; the executable cut uses18000/480 MiB.

Endpoint export retains event before/initial/midpoint/final states, selected checkpoints, streams, metrics and native data, with340 deliberately overcounted full-width state positions. It does not copy all minibatch or ranking witnesses into a second directory. Those witnesses remain mandatory in the original journal and final audit. Content deduplication can only reduce this projection bound. The1350185 B margin includes no unlisted duplicate generations; a future exporter/schema change must be rebound.

## Nested storage, temporary and failure accounting

The actual limits are nested, not additive:1 GiB batch contains an800 MiB worker, supervision/outer files, all source/preparation copies and protected closure. Worker reserves768 MiB for the aggregate and retains32 MiB outside it, including1 MiB worker closure. The aggregate reserves64 MiB protection, leaving704 MiB less8192 B counter allowance for ordinary evidence. Journal640 MiB includes its480 MiB pack,16 MiB admission log, metadata,2 MiB call index, retained atomic temporary generations and failed partials. Export32 MiB and retained input2 MiB are additional ordinary aggregate consumers.

A concrete compatible external allocation is16 MiB preparation/source/tests +800 MiB worker +8 MiB outer +8 MiB other supervision +64 MiB additional external closure +128 MiB unallocated=1024 MiB. This is a prospective compatible allocation, not a claim that an absent runtime spec implements it. The actual final spec may choose a different verified partition within the common ceiling; it must count pre-existing E15 bytes and exact runtime roots. At the source cut, the complete E15 tree census was762444 B, including existing copied sources and coordination records. It is a point-in-time baseline, not its future peak or a zero-cost copy. Historical files outside E15 are not copied into the allowance again; their old costs remain recorded.

At a full640 MiB journal,32 MiB export and2 MiB retained input leave30 MiB of ordinary aggregate capacity (minus counter allowance) for session/return/seal metadata and all simultaneous extra writes. Using the checked32204247 B export envelope instead leaves32807465 B before counter allowance. Hard rejection protects the global limit; it does not prove successful fit/export on every trajectory. The final spec, manifest/seal schemas, directory count and closure writers must reconcile these remainders before admission.

Each Journal atomic replace reserves the full new payload while the old destination still exists. Successful replace subtracts old bytes; a failed temporary is retained and triggers recount before any emergency write. The aggregate counter separately retains its old+one-temporary8192 B allowance. Single ordinary writes are4 MiB at this cut; ordinary snapshot metadata is256 KiB and index2 MiB. The4 MiB write cap alone is not an accumulated-temporary bound: the aggregate/journal retained+reserved accounting is also required. No complete pack backup is assumed or permitted by these envelopes.

Partial pool admission still uses open/raw/close reservations within the same480 MiB/18000-object/16 MiB limits. Emergency Journal writes may preserve state after STOP, but do not bypass journal/aggregate quota. A torn append, open intent or failed secondary dump remains poison. Fixed protected publications are exit16 KiB, child report256 KiB, failure1 MiB, audit failure1 MiB and resource closure1 MiB; only these named paths may consume their assigned protected caps. Thus64 MiB is reserved, while not all of it is writable through the present named slots. A diagnostic cannot borrow arbitrary protection. Error-string construction before byte checking is an unresolved RAM bound, explicitly listed in the machine contract.

Success retains4*766=3064 call files and766 call directories, plus journal roots/stage/index/pool files. Adding the conservative6421 exported files and10 input files gives9495 before setup/session/return/closure files, leaving6505 under16000. The object count is not the file count: objects share objects.pack and admissions.jsonl. The2 MiB index is the call registry, not a18000-entry object index. Whole-tree quotas must still include copied files, failed temporaries and closure. Cooperative pinned writers and final complete census are essential; this is not a filesystem sandbox against arbitrary native/hostile writes.

## Read/hash/fsync work and retained lifetimes

The live pool starts fresh and retains validated raw object bytes. Two fresh tail checks per successful call read/hash each newly admitted object twice before watermark advancement; committed old pack bytes are not reread at later calls. Thus the success-path tail payload read envelope is2*(480+16)=992 MiB, and object hashing in those tail checks is<=960 MiB, excluding object encoding hashes, source/control reads, metadata and final independent verification. Copying/encoding a reused state still hashes its bytes; caching does not make that free.

The journal still scans call-directory membership and rereads registries on each validation. Under the fixed766-call path and bounded setup/closure,1600 validations is a conservative conditional allowance. It permits<=1228800 ordered call-prefix identity comparisons. At most2400 tail/reference checks times the1,048,576 reference-slot quota permits<=2516582400 reference comparisons. These intentionally loose finite maxima explain why incremental pack validation is not an O(1) end-to-end guard. A coarse metadata-only read envelope is1600*(3*2 MiB+5*256 KiB)+768*2 MiB+4*768*256 KiB. It excludes source/runtime/control reads and final audit. All source pass sites are listed in SOURCE_READ_CALLSITES.json; Journal's live sources are fully checked at startup and forced completion. Final effective source bytes and runtime/audit pass multiplicity remain unclosed, so no complete end-to-end read/hash total is falsely reported.

Each newly admitted object has3 durable appends. With the current aggregate counter, each append adds8 counter lock/save fsyncs to its own fsync:27 per object. Each Journal atomic write adds8 counter fsyncs plus its file and directory fsync:10. The call path has7*766+5950=11312 atomic writes, including every minibatch progress update, plus2 directory fsyncs per call. At15958 objects, these three components alone give430866+113120+1532=545518 fsync calls. Setup, stage, source sealing, export and final closure add further work. This is a conditional count of these components, not a measurement, full-operation bound, or900-second throughput proof.

The learner's validated raw cache can retain480 MiB. New raw encodings, joined read chunks, packed observation copies, decoded working states and rank collectors coexist with it; they are not automatically covered by a disk quota. The independent reader retains up to640 MiB of raw journal bytes plus parsed metadata, references, an admission split copy up to16 MiB and the current reconstructed numerical working set. Typed refs share raw pack ownership, but JSON parsing/object overhead and reconstruction are additional. Parser logical limits are32768 nodes/snapshot,4096 members/snapshot,32 depth and1048576 retained reference slots. These limit object counts, not a tight RSS number; the worst coarse2*768*32768 parsed-node allowance is too loose to certify1536 MiB memory feasibility.

Learner and independent audit must run sequentially, so their largest caches are not intentionally summed as concurrent processes. Runtime's1536 MiB sampled RSS threshold remains an observation/rejection threshold; no continuous peak bound, Python/native allocator bound, BLAS workspace bound or successful completion proof was measured. Every final whole-history/source pass and numerical equation check remains mandatory. Pending real_audit code means its full readback/export lifetime and read/hash budget are unresolved.

## Concrete unresolved items and handoff

1. Bind final runtime specification/effective sources, actual outer/work/cleanup/receipt partition and every source/dependency/import bootstrap. The source cut and compatible proposed partition are not a final freeze.
2. Bind real_audit.py and its fresh complete history/source/actual-numerical-equation reader, returned equality and endpoint export. The file was absent at this cut.
3. Resolve or explicitly reject unbounded diagnostic-string construction and any claimed continuous RSS/peak guarantee. Keep failures and unknowns honest; no memory or speed claim is inferred from source counts.
4. Current observer.py checks worker_result.numeric_exit==0, but real_driver.py assigns the observed exit dictionary to numeric_exit. This exact source-cut success-schema inconsistency must be corrected and rebound.
5. The entire ordinary snapshot/cumulative metadata success envelope is not proved; actual caps must reject overflow, and F21 must not read the checked terminal case as universal feasibility.

INTEGRITY_CONTRACT_v1.md explicitly freezes the weaker live-disk inspection guarantee, exclusive ownership assumptions, validated watermark transitions, poison/partial-write handling and required independent post-exit full readback. All original scientific equations, selected checkpoint,120 epochs,25 checkpoints, costs and mandatory utility obligations remain unchanged. F21 is the independent reviewer; this package ends ready for its review and does not wait for its decision or target outcome. A later concrete finding may receive only a recorded version delta within the remaining same-task budget.
