# R04-E04 typed-array pool, byte format v2

This is a new strict-validation representation. E03 files are unchanged. No trust in previous-guard hashes or size/mtime is introduced. This specification is prepared before the root-owned bounded synthetic lease; it is not a test result or complete-pipeline acceptance.

## API and ownership

`ObjectPool(directory, *, check=None, before_write=None, after_write=None, limits=None, fault_hook=None)` belongs to exactly one Journal cohort. The Journal constructs it at `Journal.root / 'objects'`. Every method that reads or writes pool content runs inside the Journal's exclusive operation. The caller supplies `check()` for environment/source/lock checks before writes (read-only pool validation remains available for a stopped failure context), `before_write(path, additional_bytes)` for cohort and aggregate admission, and `after_write(path, actual_delta_bytes)` for actual appended-byte accounting. A rejected/failed reservation may remain conservatively charged in the aggregate manager; the pool never refunds it implicitly.

- `initialize()` creates a new pool only in a missing/empty directory; it does not repair a partial pool.
- `strict_guard(references=None)` freshly reads all three files and hashes every unique object once, returning a short-lived `PoolView`. Passing references also enforces reference validity and exact no-orphan coverage. With None the Journal must subsequently supply all retained references to `validate_references` before completing its strict guard.
- `encode(value, view, reference_budget=None)` returns a JSON-serializable envelope, storing any new arrays after full metadata/member/record/array-pool quota preflight. It returns only after every newly referenced admission is durably closed. The Journal supplies its remaining whole-cohort logical-reference budget; the complete envelope reference count must fit this nonnegative integer before any pool write. Standalone callers may omit that additional budget.
- `validate_tree(envelope, view)` validates the full tagged structure and all typed references without creating detached arrays. It returns detached reference metadata; orphan equality is deferred.
- `collect_references(envelope)` is the corresponding structure-validating metadata helper.
- `validate_references(view, references)` validates every logical typed reference and requires its unique ID set to equal all admitted IDs. Unknown refs are dangling; admitted but unreferenced IDs are orphaned. Duplicated valid logical refs are allowed.
- `validate_tail(view, references)` rereads new admission/blob bytes only, verifies their exact content and expected sizes, then checks all references. The original prefix was validated at the same exclusive-operation entry; the caller/other processes must not mutate artifacts while that lock is held. This is not protection against a hostile concurrent writer. The original entry offsets are immutable: repeated tail validation rereads every object and record added since that original entry, even when a prior tail validation succeeded. A new public operation must obtain a new strict guard.
- `decode(envelope, view)` returns a fresh detached NumPy array for every logical array occurrence. Storage deduplication therefore does not alias current/best/branch states.
- `reset_io()` resets operation counters while preserving the current retained-byte gauge.

`PoolError` is the common error base; `PoolCorrupt`, `PoolQuota` and `PoolReference` distinguish invalid durable bytes, enforced limits and invalid logical references. The Journal translates pool errors to its global blocking semantics and retains its call/stage intents. A failed view cannot continue encoding. Every new strict guard invalidates older views; no validation hash is reused across guards.

## Three fixed files

The directory contains exactly `FORMAT.json`, `objects.pack` and `admissions.jsonl`. No per-array file, external path reference, pickle or shared cross-cohort pool exists. Symlinks, nonregular files, extra files, hard-linked pool files and incomplete initialization are rejected.

`FORMAT.json` is canonical compact UTF-8 JSON binding version2, the canonical absolute pool directory, all concrete limits, and the domain separator. It is the initial admission-chain hash root. Pool initialization creates and fsyncs the empty pack and log first, then creates/fsyncs FORMAT and fsyncs the directory. An interrupted initialization is not automatically completed.

`objects.pack` concatenates each new object's raw C-order bytes with no compression, padding or object header. An object with zero data bytes has a valid zero-length span at the current offset. Its distinct typed header still enters its content address. There are no temporary pool files and no rewriting of old pack bytes.

Typed header canonical JSON is exactly:

```json
{"dtype":"<f8","nbytes":48,"order":"C","shape":[2,3]}
```

The canonical dtype spelling is `numpy.dtype(...).str`; unsupported object/structured/void/datetime dtypes are rejected. Shape dimensions are nonnegative integers, dtype/shape product must equal nbytes, and every bound below applies. Endianness, shape and dtype are part of identity. Logical values are preserved; original ndarray strides/storage order and mutable aliases are deliberately not preserved.

Object ID is SHA256 of `b'R04-E04-TYPED-ARRAY-v2\0'` (the final separator is one NUL byte), followed by the canonical header length as eight unsigned big-endian bytes, the header bytes, then the raw C-order data. A NumPy scalar and 0-D ndarray may share the same typed object; their logical outer tags remain different. Nonfinite floating bytes are preserved for accurate failure snapshots; numerical finite checks remain the separately charged caller's responsibility.

`admissions.jsonl` alternates an open record and a matching close record for each object. Every line is canonical JSON plus exactly one LF. Record hashes cover the complete line including LF. Example fields:

```text
open = {version:2, event:"open", seq:1, id:hex64, offset:0,
        header:{dtype:"<f8",shape:[2,3],order:"C",nbytes:48},
        previous_record_sha256:format_file_sha256}
close = {version:2, event:"close", seq:1, id:hex64,
         open_record_sha256:open_line_sha256,
         previous_record_sha256:open_line_sha256}
```

The next open record chains to the previous close hash. Sequence numbers are contiguous. An object ID is admitted only once. Open/close IDs and sequences match; spans are contiguous and nonoverlapping, with no gap or unindexed trailing byte. A torn/noncanonical line, unknown field, unmatched close, outstanding open admission or unknown tail blocks the pool. Exact closed admissions still require logical-reference coverage: a newly stored object without any retained snapshot reference is not silently accepted as harmless garbage.

Crash order for a new object: check quotas and environment; append/fsync open admission; append/fsync its data; append/fsync matching closed admission; only then return its reference to the Journal. The Journal must persist referencing intent/snapshot/receipt in its own reviewed order. A failure between these phases retains every written byte. Failure after closed admission but before reference publication leaves an orphan object unless a retained unresolved call/failure snapshot references it; the enclosing Journal failure remains a blocker in either case. There is no garbage collection or repair API.

## Snapshot envelope and quotas

The envelope is `{"version":2,"tree":node}`. Node tags are `atom`, `special_float`, `dict`, `list`, `tuple`, `array`, `scalar`. Dictionary entries are sorted string-key pairs; keys cannot repeat. Array/scalar nodes contain `ref:{id,dtype,shape,nbytes}`. Every logical reference is checked, even when many refs share one object. Python special floats use explicit nan/inf/-inf tags so JSON metadata itself is finite. Object arrays and arbitrary Python objects are never serialized.

`Limits` is a frozen concrete configuration, and `pool.limits` returns its detached JSON dictionary. Defaults:

| Limit | Default |
|---|---:|
| max_objects | 8192 |
| max_array_bytes | 8 MiB |
| max_blob_bytes | 96 MiB |
| max_admission_bytes | 16 MiB |
| max_record_bytes | 16 KiB |
| max_tree_bytes | 1 MiB |
| max_metadata_bytes | 512 KiB |
| max_members / snapshot | 4096 |
| max_nodes / snapshot | 32768 |
| max_depth | 32 |
| max_key_utf8_bytes | 256 |
| max_string_utf8_bytes | 16384 |
| max_path_bytes | 4096 |
| max_dtype_bytes | 16 |
| max_ndim | 8 |
| max_dim | 2147483647 |
| max_guard_references | 1048576 |
| max_int_bits | 256 |

The effective serialized-envelope ceiling is `min(max_tree_bytes,max_metadata_bytes)`. The Journal clamps max_metadata_bytes to its own metadata limit. Encoding first builds a complete bounded plan, checks the final envelope bytes, every member/header, new-object count, pack/log totals and every planned admission record. It performs no pool write until these checks pass. Existing objects may be reused only after a fresh strict guard in that same operation. Aggregate/cohort byte admission is additionally enforced before each append. The actual header/log bytes, not an assumed average overhead, determine admissibility.

The 8192-object default is not claimed sufficient for future all-new-array traces or the full future fit envelope. Any required larger concrete limit must be declared, bounded and source-bound separately. Equal values give no universal storage benefit: if all arrays differ, data retention is the sum of all typed objects plus two log records per object and all logical Journal metadata.

## IO, failure hooks and evidence limits

Counters `read_bytes`, `hashed_bytes`, `written_bytes`, `opens`, `stats`, `directory_scans`, `entry_type_checks` and `fsync_calls` count actual explicit Python file IO/check calls and bytes, not inferred device operations. `strict_guards`, `unique_objects_hashed` and `object_bytes_hashed` count fresh object verification; encode hashing has separate `encoded_objects_hashed` and `encoded_array_bytes` counters. Other counters include `new_objects`, `reused_objects`, `detached_array_bytes`, `retained_bytes`, `max_retained_bytes`, `append_peak_bytes` and `temporary_peak_bytes` (zero for append-only pool files). Root-level Journal metadata rewrites and its temporary peaks are separate and must be added by the root IO model. A view reports its strict-guard delta; two strict guards reread and rehash every unique object twice.

A normal non-fault-injected object admission performs three append operations (open line, full blob, close line), each fsynced. Every append opens the existing file without following symlinks, checks its current expected size, and accounts the observed size delta even if a subsequent fsync fails. Failure paths can retain partial appends and conservative aggregate reservations. Initialization and guards have their own counters. An active fault hook splits a nontrivial blob into two fsynced pieces so `mid_blob_append` is a genuine partial-write boundary; those extra IO operations are counted, never modeled as the ordinary no-hook path.

Hooks are `before_open_admission`, `after_open_admission`, `mid_blob_append`, `after_blob_before_close`, `after_close_before_reference`; they receive detached metadata. Every thrown exception leaves earlier bytes intact and invalidates that view. Publication faults and secondary failure-dump faults are exercised at the Journal layer as well.

Implementation/isolated test source is prepared without creating arrays or running numerical diagnostics. The root must freeze this format, the changed-boundary note and aggregate admission before its <=120-second serialized synthetic lease. No full120epoch three-arm/all-unit run, real-data fit, previous model/test cache read, or new empirical claim is authorized by this object-pool work.

Source preparation validation used only stdlib AST parsing and SHA256 over the two new Python source files (0.012455 seconds for that recorded check); it imported neither source and created no arrays. Eighteen isolated pool test methods are authored and remain unexecuted pending the root lease. These are preparation facts, not a passed-test claim.
