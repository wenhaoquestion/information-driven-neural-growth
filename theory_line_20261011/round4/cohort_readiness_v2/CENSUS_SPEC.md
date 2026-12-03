# Complete-cohort storage census implementation contract, v2

R04-T-COHORT-READINESS02. This is an implementation specification, not an execution admission. Source pins are in SOURCE_PINS.json. No learner, official data, held-out outcomes, fake Journal or full census was run to produce this package. The E09 tiny smoke remains independent.

## Deliverable and exact scope

Implement one versioned storage-only emitter and independent census reader against the pinned Journal/Pool. Its two distinct one-use roots are `distinct_versions` and `duplicate_contents`. Each root has the complete four-seed, three-arm, 120-epoch grammar, 25 checkpoints per fit, cohort closure and all units of all eight candidate/scratch models with two recovery epochs. The ledger follows evidence_lineage_v1/CALL_LINEAGE.md; preserve refusals, nonwinning checkpoints, selected-width scratch and old deleted state in the next before context. Do not substitute a smaller dataset, one batch, fewer epochs/units or reduced precision.

Use d=36, C=6, n=3102, gate=662, development=671, batch=128. Legal widths remain 4..48; candidate/scratch selected width is 5..20. Freeze four exact seeds and deterministic branch/ID/birth histories in the input ledger. Test inputs are engineering bytes, not claims about optimizer reachability or attainable joint maxima. A trace violating candidate proxy reservations must be explicitly labelled grammar stress and cannot establish engine feasibility. Do not certify scientific roots.

The emitter must be storage-only: no import of engine, numerics, NumPy learner or scientific data. A separately reviewed typed-array construction dependency may be used only in the later census task; this source-only task has imported none. Keep the original codec as an algebraic comparator. Implement the prospective stream codec as one int64[3102] permutation plus fixed slicing rule 24 x 128 +30, with seed/epoch keys and exact order. Both producer and independent consumer must handle it. Do not claim the current E08 bridge already does.

## Closed metadata and tree contract

Reject unknown fields before a live call. No arbitrary custom `request`, injected provider, fault hook, exception attribute or output file may be added to the admitted successful trace. Exact JSON length, rather than Unicode character count, is the accounting unit.

| Item | Required bound |
|---|---:|
| Call request, canonical ensure_ascii JSON | 1,024 bytes |
| Call/stage ASCII name | 80 /32 bytes |
| Receipt counter dictionaries | at most two, at most 64 keys each |
| Counter key | 64 ASCII bytes |
| Counter integer / finite float text | 256 bits /24 bytes |
| Cost/accounting counters read by the sealed reader | nonnegative signed-63-bit range |
| Closed intent /receipt | 4 KiB /32 KiB |
| Snapshot metadata | 512 KiB |
| Successful tagged tree | at most 8,192 nodes, depth 12, 256 typed members |
| Pool configured limits retained | 32,768 nodes, depth 32, 4,096 members |
| Source entries /canonical path | at most 32 /512 UTF-8 bytes |
| Frozen config /plan | 16 KiB /64 KiB serialized |
| Source identity and other ordinary root record | 512 KiB |
| Registry, stage registry, completion | 8 MiB each |

The narrowed source/path/config contract is a census preflight condition, not a statement that all values accepted by the generic Journal meet the successful bound. Source code uses ensure_ascii=True for Journal JSON and UTF-8 for Pool canonical data; measure both actual encodings. Do not enlarge scientific metadata for logging. Put census accounting outside the Journal.

`check_bounds.py` transcribes conservative semantic-tree supersets. A full state has 25 semantic nodes/18 array leaves; the seven-state fitting context has 177 nodes/126 members. The deliberately enlarged terminal tree has 5,112 nodes and depth 5; maximum observed superset member count is 164. The 8,192/12/256 contract leaves explicit room for the fixed codec wrapper. These are source/descriptor bounds, not an observed encoder run. Before admission, the actual emitter must independently enumerate every emitted case and match this contract. Depth counts start at zero at `envelope.tree`; reference-header JSON internals and dict-key pairs are not extra semantic nodes. Byte and node quotas must both pass.

## Partitioned retained-output vector

Use the exact values in RESOURCE_VECTOR.json. Per root: at most 1 GiB retained Journal bytes including temporary peaks; 65,536 objects; 192 MiB raw pack; 32 MiB admission log; 1,048,576 references. The successful source bound is 636,683,810 bytes; a separate 64 MiB failure/closure reserve inside the 1 GiB root limit gives 703,792,674 bytes. Neither unused headroom nor a successful prefix permits retry.

Reserve 96 MiB external per root, partitioned before writes:16 MiB frozen trace ledger,16 MiB per-call census,32 MiB per-object census,4 MiB per-snapshot census,16 MiB exact file inventory,4 MiB compact source/result metadata,4 MiB observer/log records,4 MiB atomic overlap and cleanup tail. Reserve another16 MiB shared for emitter/observer source, pins, plans and final manifests. Two roots therefore require a prospective all-task ceiling of2,365,587,456 bytes (2,256 MiB). Failed roots remain inside this count. This is a proposal for a later task, not a grant or a claim this task wrote those bytes. The independent reader review's smaller64 MiB alternative is not the selected vector: this specification separately retains the pre-frozen ledger and larger inventory/closure partitions.

Require a bounded writer for every path, including stdout/stderr and terminal summaries. Preserve the raw Journal as the authoritative evidence. Census outputs carry counts, typed identities and source/ledger bindings, not a second full copy of all normalized states. Cap each ledger and per-call census row at2 KiB;6,289 rows occupy at most12,879,872 bytes in each file. Per-object rows are at most512 bytes (65,536 rows=32MiB); per-snapshot rows at most256 bytes (12,800 rows=3,276,800 bytes<4MiB). Cap inventory relative paths at160 ASCII bytes and an encoded row at256 bytes;50,000 rows occupy at most12,800,000 bytes<16MiB. Success requires at most25,207 rows=6,452,992 bytes. A root outside the predeclared inventory/file bound is rejected with a separately bounded forensic listing, not accepted by dropping entries. All row sizes include delimiters/newlines; final per-file headers/trailers count in their partition, so an exact-full per-object allocation requires no additional bytes or fewer rows.

The current bridge's full bundle and normalized draft are outside this compact census output contract. They duplicate serialized fits/utilities, and caller-controlled prior_attempts/external_observation have no source-derived finite envelope. For a later complete scientific experiment: either freeze finite schemas and prewrite quotas for both outputs, or use one bounded canonical export plus explicit content-addressed references. Preserve all required semantics. Until its exact exporter is reviewed, no full bridge/export storage or RSS readiness claim is made.

The2KiB ledger row is a symbolic call specification: it may contain deterministic references to earlier ledger rows and the frozen closed-schema generation rules. In particular, a terminal row references the complete operation list (up to765 entries),25 checkpoints and up to24 events accumulated from those rows; it does not inline them into2KiB. The emitter must reconstruct the full terminal record and compare its digest with the independently reconstructed expectation. Shortening those arrays to fit the ledger row is forbidden. Journal terminal metadata retains its512KiB bound and all original content.

## Readback and I/O cost

Freeze an exact inventory after writer exit/close/fsync and seal it. Explicitly invoke `parse_journal(..., max_bytes=1073741824)` (or a reviewed census adapter with equivalent checks); do not rely on its 32 MiB default. Its 50,000-file default covers the <=25,207 success-root files. Verify every file and typed hash; no trusted-session bypass or cached historical byte identity. Failed/open/torn roots go to a forensic inspector and must not pass this successful parser.

Use the independent ledger to compare calls, state appearances, reference occurrences, typed union, pack/admission bytes, metadata bytes, semantic nodes/depth and actual cumulative read/hash/write traffic. Physical dedup does not waive repeated reference checks, array serialization or detached reader copies. Count raw file sealing separately from repeated live Journal guards and source hashing. Report both actual byte traffic and the conditional source envelopes in RESULT.md.

Run one root/reader phase at a time, one compute thread. The complete invocation wall deadline, phase allocation, cleanup reserve and observed RSS threshold remain mandatory fields in the later exact admission. They are `unresolved`, not zero or infinity, in this package. A provisional wall/RSS number without measured engineering evidence would not be a justified guarantee. If a full census cannot fit a later independently accepted observed deadline/RSS policy, retain its failed prefix and return the blocker. Do not infer full-cohort runtime from E09's 51-call smoke.

## Failure semantics and acceptance

Read FAILURE_BOUND.md before implementation. Preflight callback, fault_hook=None, failure grammar and per-partition reserves before invoking the emitter. Exact fault cases, if desired later, require separately enumerated one-use roots and extra all-root budget; the two-root plan contains no implicit injected faults or retries.

Abort on STOP, changed source/identity, malformed or new metadata/typed shape, any cap/reserve breach, noncanonical metadata, unexpected duplicate/state history, output/readback mismatch, unavailable observation, timeout, unknown exit/reap, or inability to preserve evidence. Retain partial writes and unknown work residuals. Disk failure/OOM cannot be converted into a guarantee that preservation succeeds.

Admission requires an independent reviewer to inspect the actual frozen emitter, codec, reader, bounded output writer, argv/environment, all paths, observer and cleanup policy. Final intake independently compares raw files with the ledger. Passing this engineering census establishes those two concrete storage cases only; scientific quality/size/total-cost and full-formal gates remain not_met.
