# E05 proposed single diagnostic admission

This document is an ON-HOLD proposal, not an execution grant. The independent
E04 Journal review found two inherited failure blockers. This source candidate
is not ready for a diagnostic lease; the coordinator must first scope a durable
publication repair and obtain affected-source acceptance. The current assignment
permits source preparation within 64 MiB. No target module import, diagnostic,
test, learner, training, or diagnostic subprocess has been executed for E05. Only source
reads/writes, standard-library scalar/hash analysis and AST inspection are in
scope until a concrete coordinator lease exists.

The command shape below is frozen for adjudication, but the current runner has
an unconditional SOURCE_EXECUTION_HOLD before both parent and worker paths.
Even a supplied lease cannot run this source candidate. Removing the hold is a
source change requiring a new freeze, the prerequisite repair and review; do
not erase it merely to test the cache. The command, from the project root, is:

```sh
python3 -B experiment_line_20261011/round4/adapter_io_v3/run_checks.py --admission research/continuous_20261012/admissions/R04_E05_DIAG01.json --seconds 30
```

The coordinator owns the admission file. Its required fields are:

```json
{
  "task": "R04-E05-DIAG01",
  "decision": "approved",
  "source_only": false,
  "max_attempts": 1,
  "seconds": 30.0,
  "aggregate_bytes": 16777216,
  "threads": 1,
  "patterns": ["test_metadata_cache_v3.py", "test_tracebench_v3.py"],
  "preserved_E03_seconds": 577.320322292071,
  "preserved_E04_seconds": 82.65840783398016,
  "full_cohort": false,
  "real_data": false,
  "durable_failure_review": "accepted_after_repair",
  "source_freeze_sha256": "REPLACE_WITH_EXACT_SOURCE_FREEZE_HASH",
  "expires_at_utc": "REPLACE_WITH_COORDINATOR_UTC_EXPIRY",
  "reviews": {
    "e04_theory": {"path": "PROJECT_RELATIVE_E04_REVIEW", "sha256": "EXACT_HASH"},
    "e05_delta": {"path": "PROJECT_RELATIVE_E05_REVIEW", "sha256": "EXACT_HASH"},
    "resource": {"path": "PROJECT_RELATIVE_RESOURCE_DECISION", "sha256": "EXACT_HASH"},
    "failure_repair": {"path": "PROJECT_RELATIVE_FAILURE_REPAIR_REVIEW", "sha256": "EXACT_HASH"}
  }
}
```

Review hashes bind evidence; the coordinator must judge the disposition. Mere
existence of a file is not acceptance. The runner checks active round04 CONTROL,
absence of STOP, admission location/expiry/scope, all frozen Python/Markdown
sources, and all four review hashes before launching. This is a cooperating
local research protocol, not protection against a hostile process able to edit
coordinator files. Source-file modification invalidates the lease. The worker
rechecks the same lease hash before importing tests.

Exactly one attempt is claimable in the fresh root. Any claim, including a
prelaunch failure, blocks automatic retries. Any missing/non-reaped receipt or
deadline breach also blocks continuation. A prelaunch failure requires durable
resource reconciliation by the coordinator; it cannot silently reset cost.

The 30-second reservation contains two seconds of SIGTERM grace, one second of
reaping headroom, and two seconds for final receipt/reconciliation. Thus normal
work can receive at most 25 seconds. Scheduling guarantees are not assumed;
observed overruns are retained and block continuation. Prior E03/E04 diagnostic
charges are separately preserved. Source preparation, review and packaging are
unknown overhead, not zero and not a measured diagnostic speedup.

The inclusive 16 MiB aggregate is stricter than the current 64 MiB source-only
authorization. It includes this source package, its future retained source
snapshot, all fault roots, both 32-call trace roots, console, counter and final
receipt. Writes cooperate with AggregateBudget; failed allocations retain their
reservations. No old E04 artifact or unresolved lease is reused. The numeric
counter file schema remains compatible with the copied E04 implementation, but
the new root and limit identity are different.

This admission covers only snapshot-cache faults and the two traces. A full
120-epoch three-arm/all-selected-unit learner fixture needs a separate reviewed
source-specific storage/time decision. There is no automatic continuation after
a successful diagnostic and no allocation of 16 GiB or 1,200 seconds.

Before removing the execution hold, the same review must also close two launcher
preparation gaps found by source inspection: bind the internal --worker entry
to the current retained attempt, live parent and one consumed child-start claim
(a copied environment plus lease hash currently does not establish that); and
fsync the parent directories for aggregate-counter/claim/admission replacement
and newly created attempt/source directories before child launch. The copied
AggregateBudget currently fsyncs file contents before replace, but not those
directories. This preparation does not claim power-loss-durable lease identity.
The source hold makes both launcher paths unavailable while these remain open.
The third finding, possible pre-admission bytecode generation when a caller
omits -B, was addressed by setting sys.dont_write_bytecode before the local
io_bounds import. Runtime behavior has not been tested.
