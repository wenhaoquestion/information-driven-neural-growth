# Independent reader and retained-output source audit

Task: R04-T-COHORT-READINESS02. Reviewer: reader_audit. Scope: source reads, manual arithmetic and SHA-256 only; no target imports, NumPy, model, data, test or scalar helper execution. CONTROL recorded RESUME06 active and the theory owner; live STOP absent at read checkpoint. Own output is limited to this report and its JSON companion.

## Disposition

The 32 MiB default is an unavoidable obstruction for a complete prescribed cohort. Other successful upper bounds exceeding old caps do not establish that the realized trajectory inevitably exceeds them. A storage-only census can use bounded compact census outputs plus immutable raw roots. Complete normalized bridge output remains a distinct retained-output contract; arbitrary caller-supplied `prior_attempts` and `external_observation` prevent an unconditional bound in the current function. Neither file caps nor this source audit establish runtime or peak RSS.

## Actual source inspected

- `adapter_witness_bridge_v1/journal_reader.py`: FrozenFiles, Pool, parse_journal and complete call/stage/completion readback.
- `adapter_witness_bridge_v2/journal_bridge.py`: Raw, Cursor, Bridge.fit/utility/reconstruct, normalized_engineering_draft.
- `adapter_trace_v1/object_pool.py`: Limits, tagged-tree walk, strict_guard, decode.
- `adapter_trace_v1/durability.py`: metadata quotas, atomic writes, _validate, stage open/close, call close, load/complete/audit.
- `adapter_witness_bridge_v1/engine.py`: four scratch loads, twelve cohort certification loads, one cohort-summary load, eight utility-fit loads.
- Frozen evidence-lineage RESULT, COUNTS, CALL_LINEAGE, CENSUS_SPEC, SOURCE_PINS and scalar source were read; none was rerun or edited.

All adapter paths are beneath `experiment_line_20261011/round4/`. Hashes of the four principal sources and frozen COUNTS are in the JSON companion.

## Reader, files and structural bounds

`parse_journal(..., max_bytes=32*1024**2)` forwards the cap to FrozenFiles. It reads and hashes every inventory member before parsing Journal content. The mandatory 264,384 state-reference nodes consume at least 131 bytes each, hence 34,634,304 bytes, exceeding 33,554,432 by 1,079,872 bytes before every other file/metadata field. This proves default-reader insufficiency for either codec. It does not prove failure for every arbitrary partial/engineering fragment.

A successful sealed Journal has four files per call, two per stage, and nine fixed files when the optional empty lock is present: cohort, plan, registry, stage_registry, completion, lock, and three pool files. Thus `files <= 4N+2S+9 = 25,207` at N=6,289 and S=21; without lock it is one fewer. With declared maximum calls/stages (6,400,32), the same formula is 25,673. FrozenFiles' fixed default 50,000 files suffices for this exact success-root grammar. It is not an outer-directory cap covering reports/normalized outputs/failed attempts. FrozenFiles rejects orphan files and empty directories, and parse_journal rejects open/failed records, so failed roots need a separately bounded forensic inventory, never a fabricated successful prefix.

For tagged-tree nodes, a grammar proof is available independently of the emitter: each tagged node contributes at least 18 JSON bytes excluding recursively counted child bytes (`{"t":"atom","v":0}` attains 18; list/dict wrappers contribute at least 19). Therefore any canonical snapshot at the 524,288-byte cap contains at most 29,127 tagged nodes, below max_nodes=32,768. This is a proved implication using this grammar, not an informal inference from bytes. Actual census must still record nodes, depth and members, and depth requires a separate structural argument: small byte size alone does not bound depth at 32. Parent is independently checking the closed schema's node/depth/member bounds. Reader and pool both count root depth zero and count tagged nodes, not every JSON key/ref field.

Pool decode reconstructs each referenced array independently with `.copy(order='C')`, charging `detached_array_bytes` even for repeated physical object IDs. By contrast the independent Journal reader returns copied reference dictionaries (and decoded rank-tolerance scalars); it does not materialize every ndarray. Bridge Raw.array materializes a bytes slice and then a NumPy view over it, plus temporaries for numerical checks. These are different costs.

The fixed successful engine calls `load` 25 times: four candidate terminals for scratch construction, twelve terminals for cohort certification, one scalar-only cohort summary and eight candidate/scratch terminals for utilities. Array payload copies therefore come from 24 terminal loads. Using 20 width-20 states and four width-48 states gives `20*28,032 + 4*67,008 = 828,672` state-array bytes; 24 development loss/bool pairs add `24*6,039 = 144,936`; four screened terminal event lists add at most `4*24*8 = 768` repeated tolerance-scalar bytes. Total detached payload upper is 974,376 bytes. This excludes container memory, pool reads, extra audit loads and any driver-added loads; those must be charged separately.

## Complete repeated-read cost correction

Carry forward the source-bound normal strict-pool-guard count G=N+122, at most 6,411, without treating it as all validation work. Every successful call also ends in `_validate(prefix=records)`. In addition begin_stage (durability line 863), finish_stage (891), and complete (1154) each invoke prefix validation. Hence for S=21 and one completion:

`V = G + N + 2S + 1 = 2N + 165 <= 12,743`.

The tempting `2N+122` omits 43 validations. Prefix validation skips old call snapshots and pool.strict_guard, but still checks sources, global metadata, call registry/directories, all stages and completion when present. A conservative full-metadata bound may charge V times a sealed-root metadata upper, though it is loose; pool pack/log repeated full reads belong to G, not V. Preserve the finer decomposition `sum_g B_g + encode_bytes + 2*sum_i delta_B_i` for typed raw hashing from the frozen report, plus typed headers, admission records, all source hashing, JSON hashing, snapshot checks, readback and external closure. The bound is workload, not elapsed time. Additional audits/census/bridge passes add explicit terms.

A sealed read pass reads/hash-checks the whole successful file set once. Pool then validates each typed payload through memoryview, avoiding a second physical file read but doing another payload hash. Admission `splitlines(keepends=True)`, JSON parses, canonical reserialization, reference copies, complete calls/stages and intermediate lists all allocate memory. FrozenFiles.raw drops after parse returns, but the Pool retains the pack and the returned Journal retains parsed calls/stages; peak construction can contain both. No source-only raw-byte limit proves RSS.

## Retained bridge outputs

Raw.virtual retains one concatenated permutation per distinct stream digest. The exact source uses 1,456 logical stream calls and at most 488 semantic seed/epoch keys: logical concatenation/transport <=36,132,096 bytes; retained unique stream raw <=12,110,208 bytes. Dedup is within this Raw instance and says nothing about cross-root retention. Current Raw.stream explicitly demands old minibatch chunks; new whole-epoch emitter requires a matching reviewed bridge change.

A conservative normalized retained-state count from the actual Bridge schema is:

| Component | State appearances upper |
|---|---:|
| 12 fits: initial, terminal, selected, 25 checkpoints | 336 |
| 24 candidate events: before + two branches' initial/final | 120 |
| 96 screened events: before + five branches' initial/midpoint/final | 1,536 |
| Eight utilities: selected + three continuation states + three per unit, H<=160 | 512 |
| Total | 2,504 |

The 2,733-byte tagged-state surrogate dominates the corresponding plain normalized state JSON at these widths; contribution <=6,843,432 bytes. Auxiliary normalized references are bounded by 3,032: 600 checkpoint, 1,456 stream, 24 final development, 48 candidate branch loss, 576 screened branch loss, eight common utility loss and 320 unit endpoint references. At 137 bytes/reference their surrogate contribution is <=415,384 bytes. These are contributions, not a complete output bound: ordinary keys/containers/scalars/calls remain, and the draft additionally contains metric provenance, derivation records including old chunks, transport metadata and the file inventory.

`normalized_engineering_draft` shares fits/utilities between bundle and draft in memory, while separate JSON files duplicate them on disk. It deep-copies arbitrary `prior_attempts` and `external_observation`; no finite bound follows without a caller contract. Returning `bridge.raw.read` retains Raw, pool, virtual streams and derivations. Canonicalization and `deepcopy` can create additional peaks. It would be incorrect to charge only a final bundle's disk bytes or only Journal files.

For a storage-only census, retain the exact sealed raw roots and bounded independent census outputs; omit a full normalized bundle unless explicitly part of that census's acceptance target. This is a scope choice for a storage diagnostic, not permission to omit any state, call, unit or metric from a future scientific bridge. A scientific bridge needs exact field-length bounds plus bounded serialization or streaming, separate quotas for bundle/draft/raw virtual transport if persisted, and enforcement on external observations/prior attempt lists before deepcopy/serialization.

## Concrete prospective census output vector

One reasonable independently enforceable output layout per complete-root census is below. These are proposed schema/partition caps, not existing measurements or a claim that the current unmodified writer enforces them. Each limit is derived from the finite record inventory and must be checked before append; bounded logs summarize truncation explicitly. Preserve failure/raw evidence rather than deleting it to fit.

| External partition | Derivation / cap |
|---|---|
| Per-call census rows | <=6,400 records *2,048 bytes; reserve 16 MiB |
| Per-object census rows | <=65,536 records *512 bytes; reserve 32 MiB |
| Per-snapshot census rows | <=12,800 records *256 bytes; reserve 4 MiB |
| Exact raw-root file inventory | <=32,768 records *256 bytes; reserve 8 MiB; fixed Journal relative paths only, with a separate writer file-count cap |
| Compact result, external observer, bounded stdout/stderr/failure summaries | Four separately capped 512 KiB files; reserve 2 MiB; fixed combined schemas |
| Atomic coexistence/finalization | <=2 MiB extra; no arbitrary copy of full report/tree |
| Total external partition | 64 MiB |

Pair this with a prospectively fixed 1 GiB Journal raw/storage cap and explicit `parse_journal(max_bytes=1 GiB)`; max_files=50,000 remains sufficient for the exact root. The compact census writer additionally caps inventoried files at 32,768 (successful quota-level root count 25,673 leaves room, while each declared failure-case inventory must be reconciled). Total per-root task retention <=1 GiB+64 MiB, and two independent complete roots require twice that amount, with no cross-root dedup. A separate shared 16 MiB partition can hold frozen sources/bindings/plans/manifests: allocate eight 1 MiB files, four 1 MiB source-text bundles and 4 MiB atomic/closure reserve, all enforced by the new writer. Full source snapshots larger than this partition require a new prospective vector; source hash bindings alone are not source copies. Parent must integrate its separately proved failure pool/log/temp reserve and codec-specific object limits. Full normalized bundle/draft files are deliberately outside this compact-census vector and require another reviewed partition. The bounded observer partitions here are new caps of an enumerated proposed writer, not inherited E08 measured overhead or evidence that its 135-second invocation fits.

Do not launch until the driver implements the stated per-record caps, validates the source/metadata schemas, retains failure histories, counts temporary overlap, and binds actual reader/observer invocations. Current engine make_journal does not expose every pool limit, and the prospective whole-epoch codec is absent. Minimal implementation changes are cap plumbing, codec/bridge agreement if chosen, bounded census/forensic writers, exact frozen source/config/plan bindings, and externally observed separate runtime/RSS boundaries. Streaming reader normalization is optional optimization, not required for source-level storage feasibility, and must not weaken exact hash/field/lineage checks.

## Resource accounting

All commands returned synchronously; no process session, background work or target execution was started. Commands were `pwd`, `rg`, `cat`, `wc`, `sed`, `head`, `test`, `shasum`, and two-file patch publication. Tool per-command reported execution times were sub-second, but are not a credible measure of reasoning/tool transport time. Charge a conservative 30 command seconds to this review (below assigned 180 command-second ceiling); analysis/orchestration wall duration is unmeasured and not zero. New artifacts remain below the assigned 128 KiB. Parent owns all scalar execution; this review consumed zero scalar slots. No other worker/status/message/source files were modified.
