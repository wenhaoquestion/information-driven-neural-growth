# Strict boundary and unchanged numerical semantics

Version 2 is a new, independent directory. Prior adapters and failed roots are
immutable evidence. There is no automatic migration, garbage collection, retry,
resumption, shared cross-cohort pool, or real-data adapter admission.

Every public guard, total/completed-stage query, call admission, stage begin/end,
explicit load, enrollment and final completion enters an exclusive cooperative
filesystem lock. Restart does the same. Within each entry, all existing pool
bytes are freshly read and each unique typed object is freshly hashed once.
Every logical reference is checked; typed headers bind dtype, shape and byte
length. This view and all object byte caches are discarded when the public
operation exits. Same-size/mtime restoration between operations does not avoid
reading or hashing. Explicit loads detach arrays at each logical occurrence.

A successful operation's exit reuses only its own entry-validated immutable
prefix while freshly checking new pool admission/blob tail, all typed refs,
registry prefix/head, affected call records, stage registry/records and current
source/config/environment bindings. This is equivalent to the prior second full
pass only under the declared contract: no callback or external writer modifies
existing journal artifacts while its exclusive lock is held. It does not protect
against a hostile writer ignoring that lock. New-tail fault injection and
between-operation old-byte corruption remain fail-closed. Final completion has
a full entry guard; a completed cohort's later guard/load is full again.

The redundant engine epoch guard is removed because candidate_event first calls
simple(opportunity_decision), screened_event first calls simple(screened_decision),
and ordinary training evaluates stream(epoch) first. Each reaches Journal.call
before its numeric callback. Scalar width/branch selection does not update arrays.
All initialization, optimizer, proposal, branch copies, gate/selection, restoration
and utility numerical interfaces remain journaled. numerics.py, costs.py and
synthetic.py are byte-identical to E03; I/O counters are separate from exact
numerical charges. No full engine or learner execution is authorized by E04.

The entire cohort is blocked by dangling, orphan, partial, corrupt or open object
admissions, unregistered pack bytes, missing calls/stages, failed calls/stages, or
unresolved publication. A failed state dump never deletes its original intent.
The pool admits and fsyncs new content before any referring receipt; publication
is not evidence of completion until both receipt and closed intent validate.

Enforced journal quotas: <=6400 calls, <=32 stages, <=512 UTF-8 bytes per call or
stage name, <=512 KiB per ordinary metadata record, <=8 MiB call registry or
completion record, <=128 KiB request/config, <=128 source paths and <=4096 UTF-8
bytes per source path. Constructor options can lower these maxima. Snapshot/tree,
array member/rank/shape and pool admission quotas are enforced by ObjectPool and
bound into cohort identity. Every metadata write checks its quota first. Atomic
writes reserve old target plus complete temporary; append pool writes reserve
new bytes before writing. Failed reservations remain conservatively charged.
These maxima are safety ceilings, not a promise that a full future cohort fits.
