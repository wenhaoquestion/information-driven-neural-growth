# R04-E03 synthetic numerical adapter

**Current disposition:**71 focused tests pass; the full three-arm + utility pipeline remains unverified under the cumulative runtime bound. See `RESULTS.md` before executing anything further.

This directory implements the six fixed single-challenger opportunities, the inherited screened q=1 control, matched-width scratch, complete checkpoint restoration, and all-unit immediate/recovery diagnostics. It is a software verification milestone. The previous empirical result remains inconclusive; no real-data fitting or official-test access is authorized here.

## Running the authorized checks

From the project directory, use the existing pinned environment:

```sh
.venv/bin/python -B experiment_line_20261011/round4/adapter/run_checks.py --suite unit --seconds 100
.venv/bin/python -B experiment_line_20261011/round4/adapter/run_checks.py --suite focused --seconds 15
```

The launcher binds a source snapshot and exact command configuration, enforces one active batch, uses one compute thread, checks coordinator CONTROL/STOP, retains every attempted fixture, and limits cumulative measured check time to600seconds and aggregate adapter artifacts to256MiB. These commands consume the remaining shared allowance, not a fresh600seconds each. A previously interrupted cohort cannot be resumed automatically. Evidence in `check_runs/` must remain intact. NumPy2.3.5 and the three historical source identities are pinned before journal enrollment.

The numerical API is `make_synthetic` → `make_journal` → `run_fit(candidate)` and `run_fit(screened)` → `run_fit(scratch, initial_width=selected_candidate_width)` → `certify_complete_cohort` → `run_utilities`. All three fitting arms for every pre-enrolled synthetic seed must be complete. Scratch verifies its candidate dependency and width before initialization. Cohort certification checks the exact enrolled stage set, source/config/data identity and full120epoch completion. The utility trigger deliberately ignores whether the feasibility criterion passed. The public `run_real_data` entrypoint always raises; there is no dataset loader or furnished rollout clearance.

The synthetic factory admits only generated2–16 fitting rows,2–8 gate/development rows and5–8 features, with six classes. It rejects the four reserved development seeds and binds the generated arrays by identity/hash. This is an execution boundary for the provided interfaces, not a security sandbox against a person editing Python.

## Source and operation interfaces

- `numerics.py` retains float64 expression/reduction order and full p/m/v/coordinate-age/ID/birth/step state. Its source-level comparison and limits are in `STATE_SEMANTICS.md`.
- `engine.py` owns the fixed schedule, causal reservations, symmetric shared streams/forwards, all checkpoints, retained state selection, three procedures and utility dependencies.
- `costs.py` is a standard-library-only amended operation proxy. `OPERATION_MAP.md` maps every numerical call, including checked scans and the full screened selector/fallback. No proxy unit is claimed to be a hardware FLOP or wall-time bound.
- `durability.py` binds and synchronizes stages and numerical calls. Missing/corrupt/open evidence or failed partial state blocks the entire cohort. See `FAILURE_SCHEMA.md` for completed lower bounds, unresolved residuals, failure-dump failure, and measured IO.
- `RESOURCE_BOUNDS.md` gives source-based future12fit/all-unit proxy bounds and the unresolved storage/runtime clearance. Future execution remains disabled.

## Evidence interpretation

The first unit batch passed60 tests:12 scalar/cost,31 durability and17 numerical tests. The first integration attempt was deliberately stopped through its private synthetic STOP fixture after177.508seconds when repeated journal directory scans threatened the task's remaining time allowance. Its partial model, open stage, source snapshot and full log are retained. Four other small engine checks passed in that attempt. That incomplete fitting cohort has no utility output and is not resumed or counted as a completed fit. Final acceptance must use the later exact-source results and frozen manifest, not this initial development note.

Software tests use generated fixtures and compare meaningful transitions against the hash-bound original implementation or independent algebra. They do not establish scientific noninferiority, a returned-width cost ratio, universal floating-point equivalence, runtime guarantees on the real dataset, or Lean proof coverage.

Final update: `RESULTS.md` supersedes the initial evidence note above. No further full integration batch fits the remaining current allowance; the additional1200-second request is not approved. The final focused suite and retained-candidate byte audit pass, but the full cohort remains incomplete.
