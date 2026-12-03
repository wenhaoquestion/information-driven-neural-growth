# R04-E05 R1 — finite source-only outcome repair

Disposition: **prepared for exact-source independent review; execution is not admitted**.
This disjoint revision implements the coordinator's HB10-C-E05-POLICY01 decision.
It is not a successful diagnostic, performance result, complete synthetic cohort,
or scientific acceptance. Both global gates remain `not_met`.

The old v3 package, its held runner, E03/E04 evidence and adverse findings remain
immutable. The adopted policy is copied in `policy/` with its independent
conceptual review and actual human-authorization recheck. Its SHA256 is
`79200101ac9f35aa826e1978ed2245d3b9266ed5dcc739f4627904471e79cf45`.

## What this revision changes

`attempts.py` gives a supervisor one permanently consumed attempt ID and one
bound child start. An inherited pipe, retained start claim, actual parent, source,
configuration, plan and resource bindings jointly define the cooperative execution
authority. A new Journal cannot reconstruct that authority from files or an
environment variable. Logical fault fixtures have separate identities; successful
assertions never release the data of failed fixtures.

`durability.py` wraps the whole public operation, including prechecks, validation
and lock-context exit. Failure immediately poisons the live Journal and revokes
its stage ownership before best-effort failure persistence. A callback that
catches a nested failure cannot turn its outer call into success. The original
owner retains guarded internal loads, which remain necessary for the numerical
pipeline. Read-only audit and acknowledged-result authorities are distinct.
The constructor and new directory paths synchronize containing directories.

`evidence.py` independently checks the exact frozen engineering plan, fixture
outcomes, calls/stages/work, fresh source and retained bytes, actual owned-child
exit-zero/reap, and conservative resource records. The supervisor then performs
an external file-and-directory certificate commit. A surviving certificate file
never proves that the original commit or return succeeded. No code path turns a
started attempt back into an executable attempt.

`run_checks.py` proposes one finite fault-first child. It requires a **new**
coordinator-owned lease naming the exact source freeze and plan plus affected
source and resource reviews. It accounts for preparation, termination/reap,
independent validation, certificate publication and final closure within the same
30-second reservation. The final actual-parent checks exercise detached read-only
results, forbidden mutation/restart, and audit-only loads. None has been run.

## Explicit contract versioning

The former claim that every raised local exception can always persist a durable
failure marker is withdrawn at the publication boundary. Under write failure,
valid-looking closed inner files can survive. The R1 guarantee is immediate live
revocation plus permanent single-use execution and external acceptance control.
A known failed scientific child remains quarantined. An unknown parent
publication/acknowledgment remains unavailable until explicit external audit or a
fresh, independently validated certificate. No historical fsync or successful
return is inferred from file existence.

The finite reconciliation API does not resume the child or mutate scientific
state. Its real validator still requires a live admitted resource window. In this
fault-only source plan, an expired original receipt cannot be silently replaced
or used as new authority. A delayed real recertification therefore requires a
separately reviewed resource/validator plan; absent one it fails closed. Mocked
reconciliation tests release zero roots and make no real process-observation
claim. There is no automatic reconciliation loop.

## Cache, numerical identity and work accounting

The v3 metadata-cache implementation in `object_pool.py` is byte-identical here.
Its fresh-byte checks, immutable typed summaries and bounded LRU remain separately
identifiable from this outcome repair. `costs.py`, `numerics.py` and `synthetic.py`
are also byte-identical. Engine changes only bind the new source set and execution
capability; the learner/cost algorithms are unchanged. `SOURCE_AUDIT.json` and
`diffs/` record the exact comparisons without importing targets.

The complete prospective root has **6,313** Journal calls: 6,312 fitting/utility
calls plus the zero-numerical-charge `cohort/fitting_complete` call. Its slack is
87 under 6,400. That inner terminal has I/O cost and is separate from the external
certificate. The combined object-hash counter continues to include entry visits
plus twice each new-tail object's visit; it is not an entry-only counter. Fresh
historical-byte checking still entails quadratic cumulative reads. No measured
cache speedup is claimed.

Historical charges remain **577.320322292071 seconds (E03)** and
**82.65840783398016 seconds (E04)**, separately. E05 target imports, diagnostic
subprocesses, test executions, learner executions and real-data reads remain
zero. Source reading/writing, AST parsing, hashing and orchestration overhead are
unknown, not zero. The cumulative source ceiling is 64 MiB across v3 and R1.

## Frozen review and precise remaining obligations

- `ATTEMPT_PROTOCOL.md` gives the state transitions and enforcement points.
- `FAULT_PLAN.json`, `FAULT_MATRIX.md` and the fault-suite source define the one
  proposed batch. `RESOURCE_PROPOSAL.md` requests 30 seconds/16 MiB; this is not
  an entitlement or completion estimate. Existing unused budgets do not transfer.
- `CACHE_NEGATIVE_PLAN.md` and its separate test source address the independent
  E05-CR-01 request. They remain outside first-batch patterns and require their
  own reviewed source-bound admission. No old test result covers the new source.
- `validate_scientific_evidence` deliberately rejects every invocation. Complete
  scientific acceptance still needs the source-specific payload topology and
  feasible resource bound, an exact seed/arm/call/stage/unit plan, all 120 epochs,
  all 25 checkpoints and discarded tails, exact selected/restored states and work,
  all selected-unit deletion/recovery diagnostics, and full external validation.

The immediate next dependency is independent review of the stable repair and
resource plan, followed by a coordinator decision on the smallest diagnostic.
There is no held-DIAG01 execution, training or real-data permission in this package.
