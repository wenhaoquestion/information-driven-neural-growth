# Journal v2 failure and publication schema

The journal schema is2; snapshots use the pool envelope version2. This is a
separate format and directory from E03. Calls are admitted by registry entry
(sequence,name,core_sha256), then a directory with intent.json, before.json,
output.json and receipt.json on success. No NPZ file is used. Core binds cohort,
source, config and optional plan hashes, prior closed-intent hash, stage/name,
sequence, request/hash, reservation, committed-before total and before JSON hash.
The receipt binds core/name/sequence, exact successful charge, committed totals
and output JSON hash. The closed intent binds the receipt hash and completed
lower bound. Full tagged state trees reference typed pool objects.

Pool objects have their own durable open/data/close admissions before references
can be published. Crash before a call directory can therefore still leave a
pool orphan/open admission. Missing whole directories remain detectable from
registries. Closed stages bind the exact contiguous call names, total charge and
terminal receipt. Open stages are owned by one current Journal instance; restart
cannot acquire their live privilege. Failure revokes stage ownership.

Failure.json reports exception class/message, pre-call committed total,
completed lower bound, reserved whole-call bound, unknown residual upper bound,
conservative call/cohort charge and returned charge if known. This is not an
exact failed-work measurement. Partial.json best-effort preserves current state
plus reachable numerical_partial_states or provider-error metadata. New arrays
are admitted through the same pool/quota protocol. STOP/deadline preservation
mode bypasses only the refusal to save emergency evidence, never the storage
ceiling or a corrupt/failed pool view. No numerical callback runs in that mode.

If failure markers, partial encoding or their writes fail, original intents,
registries, object admissions and earlier snapshots are never deleted. An
orphan/open pool, failure/partial call artifact, missing record, invalid byte
hash, dangling reference, failed stage or incomplete restarted stage blocks
cohort operations. Metadata/array preflight rejection before object/call
admission starts no numerical callback and may leave an empty reusable root;
that is distinct from an admitted failure. No failed root is automatically
resumed, repaired, cleaned or pooled with another root.

A signal between calls or inside entry validation is not evidence that a latest
partial-state snapshot was saved. The retained final trace had38 earlier closed
calls and an open stage; its worker exited and was reaped, and no resumed work
is allowed. Separate injected in-call SIGTERM/STOP/deadline fixtures verified
actual partial snapshots. Neither establishes safety under an uncatchable kill,
filesystem failure, hostile concurrent writer or every power-loss behavior.
