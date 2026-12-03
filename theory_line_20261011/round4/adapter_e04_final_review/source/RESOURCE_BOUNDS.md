# R04-E04 storage and I/O bounds

Prepared before the isolated execution lease. These are source-derived bounds,
not completed-cohort measurements. The E03 costs and numerical routines remain
byte-identical; this task changes storage and integrity work only. No future
resource grant or real-data rollout follows from a bound in this file.

## Current admission and aggregate accounting

`run_checks.py` admits at most120 new seconds cumulatively and128MiB for this
entire new directory. E03's577.320322292071 diagnostic seconds remain a separate
historical subtotal. One nonblocking batch lock is held by the parent. A missing
receipt, an unreaped child or a recorded deadline breach blocks a subsequent
batch: full reservation remains charged, and elapsed time never proves death.
No retry or process-reconciliation experiment is automatic.

`io_bounds.AggregateBudget` reserves all additional bytes before append/atomic
write, then records actual retained delta. Atomic replacement charges the old
target plus the complete temporary; a failed write without settlement retains
its full reservation. Shared counters use a separate8192-byte ceiling covering
old and temporary counter JSON. Their lock file is empty. Source snapshots,
console, test receipts and Journal/pool writes share this manager. Nested
resource-manager tests reserve their entire256KiB fixture ceiling beforehand,
then settle actual retained bytes, so their intentional unknown allocations
cannot bypass the outer cap. Same-size fault corruption does not allocate new
bytes. Deletion may leave a conservative overcount; no evidence is garbage
collected to obtain room.

The parent prunes check_runs before source-directory descent. It reserves2s
SIGTERM grace,1s reap headroom and2s final reconciliation/receipt headroom inside
the allowance. The final2s is conservatively charged even if closure is faster.
Hard kill/reaping and an observed graceful failure dump are different evidence.
OS scheduling or filesystem failure cannot be promised a hard real-time bound;
an observed overrun is retained, blocks a new batch, and is not hidden by the
nominal cap. Source preparation, review and orchestration outside this interval
remain unknown overhead, not zero.

## Predeclared traces and exact count scope

Lengths32/128 each run unchanged, one-array-changed and all-arrays-new paths.
Each synthetic state has d5,h4,c6,18 arrays and two integer scalars. No learner,
optimizer or forward routine is imported by the trace. The before snapshot has
one state; output contains one returned state and one state-provider state.
Logical loads remain detached. Values in different arrays start distinct, so
the trace's unique-object counts are exactly18,18+N and18(N+1), respectively.
Let B be the raw18-array bytes and b=5*4*8 the changed-array bytes. Pool pack
retention is exactly B, B+Nb or B(N+1). Metadata and admission bytes are measured
separately; no compression or filesystem-block savings is assumed.

The first call enters an empty pool. Across the N call-entry guards, unique
object visits are18(N-1)+q*N(N-1)/2, with q=0,1,18. Explicit final guards are
additional. Each later guard must visit every unique object freshly; encode and
new-tail hashes are different counters. The all-new case therefore still has
quadratic historical byte work. CAS removes repeated appearances of identical
bytes; it cannot remove this lower bound under next-entry corruption detection.

The old-format baseline is a source model, not an executed comparison. It retains
3NB raw array bytes, plus NPZ and metadata overhead. Two full historical passes
visit3B*N^2 array bytes. Four JSON/NPZ snapshot opens per historical call give
**4N^2** named snapshot opens because sum((k-1)+k)=N^2. Registry/intent/receipt,
source/config reads, directory operations and any additional engine guards are
extra. The small-shape NPZ allowance is3*18*1024*N member bytes plus2*4096*N
archive bytes; this upper allowance is not measured old retention.

Each trace includes one admitted/closed stage and final completion in addition
to its N calls and two explicit guards. Reported call-entry formulas isolate
the N calls; stage/completion guards are additional. Retained bytes are broken
down into call records, stage records, each root registry/completion record and
the three pool files. An _atomic wrapper records attempts, successful writes,
payload bytes by artifact name, and old-target-plus-temporary cohort peak.
Registry rewrites are therefore counted independently of final registry size.
Successful traces have zero failure records; focused fault fixtures separately
test retained partial/failed writes rather than pretending failure allocation
is zero in the future envelope.

Trace instrumentation counts invocations of os.open/stat/lstat/fstat/scandir,
fsync/replace/read/write, io.open and builtins.open during Journal construction,
calls and two explicit guards, including aggregate instrumentation within those
methods and stage/completion lifecycle. These are exact counts of those named Python API calls, **not kernel
syscall totals**. Nested API categories must not be summed as unique syscalls.
DirEntry metadata caching is platform-dependent; Journal/pool explicit counts
remain separately reported. Read/hash/write byte counters are instrumented
subtotals with their source-defined scope. Registry rewriting is retained and
measured; no linear-metadata claim is made. Trace report serialization and its
byte sizes are outside the trace timer but inside the parent batch timer/cap.

## Same twelve fits and eight utility models

The unchanged call topology bounds four screened fits at772 calls each, four
candidates at322, four scratch fits at268, and eight utilities at108:6312 calls.
Reserve6400 call/control records, leaving88 records beyond that topology.
The source Journal allows at most6400 calls and32 stages,512KiB per ordinary
record,8MiB per registry/completion,512 UTF-8 bytes per name,128KiB per
request/config,128 source paths of at most4096 bytes, and concrete pool limits
bound into the cohort identity. Source maxima do not prove that a desired
trajectory fits them; quota rejection is fail-closed.

For h48,d36,c6, full state storage is32P+16h+16=67024 bytes, P=43h+6.
There are18 arrays and two scalar integers; h20 is28048 bytes. The following is
an **unproved conditional sensitivity assumption**, not a certified engine-tree
bound:16 states per call (seven before, seven after, up to two returned) plus
eight arrays of at most3102 eight-byte entries. No complete proof that this
covers every ctx/history/event/returned payload has been supplied. These two
appearance counts are not enforced by the pool or Journal. Distinct arrays
can require every corresponding object. Under that assumed topology, the all-new sensitivity
has6400*(16*18+8)=1,894,400 objects and6400*(16*67008+8*3102*8) raw pool bytes.
Two canonical main-shape admission records are bounded by1024 bytes/object;
the scalar test records their field-width calculation. This uses at most two
shape dimensions, seven-digit sequence numbers and ten-digit offsets, not the
unrelated general16KiB record ceiling. It is conditional arithmetic, not a
certified source bound or observed number of required new objects. No universal
deduplication saving is subtracted. `all_new_conditional_*` fields in the scalar
artifact deliberately retain that status. A future admission needs either a
complete payload-topology proof or explicitly enforced per-call payload limits.

The pool defaults8192 objects,96MiB pack,16MiB admissions and1,048,576 guard
references cannot certify this all-new envelope. Their defaults provide bounded
refusal, not a promise that the whole future cohort completes. Larger limits,
or a tighter source/lineage bound, require a separate resource decision. No
cross-cohort pooling or cleanup of failed objects is assumed.

Metadata is also material. Four success records per call at the enforced512KiB
maximum give **12.5GiB** before pool bytes. Add32 pairs of stage records, three
8MiB registry/completion records, one8MiB atomic temporary, a failure/partial
pair, cohort/plan records, and an8MiB packaging/control reserve. The function
`future_storage_envelope()` records this generic default-format upper ceiling
and the separate conditional all-new pool sensitivity. Such generous generic
record maxima are not measured actual metadata, and do not prove even the
previous unapproved16GiB request sufficient under expanded all-new limits.
Conversely, a loose upper bound exceeding1GiB does not prove1GiB is impossible:
it means the existing bound does not certify it. Successful snapshot trees may
admit a much tighter source-specific bound in a later reviewed task.

Failure storage retains earlier bytes, any newly admitted objects, partial and
failure records and unresolved reservation; temporary peak is counted before
publication. Pack/log append-only writes have no temporary payload duplicate.
If a failure dump itself cannot fit, its prior intent/admission remains a
blocker. This is bounded evidence retention, not a guarantee every diagnostic
dump succeeds at a full disk ceiling. Runtime at300s/fit or30min/cohort remains
unproven; the six small traces do not close the full-pipeline gap.

Execution results will be appended only from the root-leased batch. At this
source-preparation checkpoint, no E04 trace or test has been executed.


## Final execution qualification

See RESULTS.md / RESULTS.json:50 functional checks passed,5of6 traces completed;
the128-call all-new trace stopped after38 closed calls at the reserved timer.
Aggregate inventory now counts preserved symlink payload lengths via lstat and
never follows their targets. Journal/pool symlink rejection and aggregate write
path rejection are unchanged. Earlier unreserved bytecode/link fixture growth
is explicitly recorded and debited; it is not claimed to have been preadmitted.
All failed evidence remains. No new run follows this human-requested pause.
