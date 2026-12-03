# E07 next bounded integration batch — proposal only

No execution is admitted. This package is source-only; there are no test passes,
numerical measurements, new leases, grants, certificates or scientific roots.
E06's failed batch and 63+55=118/120-second charge, its 376-second overall ledger,
and the consumed TRACE01 reservation remain unchanged.

## First: fake durable-byte integration, R04-E07-FAKE01

The exact command, runtime identity and source freeze are in NEXT_BATCH_PLAN.json
and SOURCE_FREEZE.json. Coordinator must independently review both, issue a new
one-use admission, and enforce an **outside 120-second deadline on the whole
supervisor command from invocation through final exit/reap**, with cleanup.
`supervise_batch.py` continuously polls its owned child every 50ms, checks STOP
and CONTROL, limits child work to90seconds, and reserves10seconds for cleanup.
The coordinator's outside deadline also covers supervisor startup, source reads,
NumPy import, report writing/fsync and final exit. A delayed result poll does not
satisfy this condition. No automatic retry or deadline relabeling is allowed.

Topology: one coordinator-owned supervisor process, one child, one compute
thread per process; BLAS/OpenMP/VECLIB/NUMEXPR thread variables all1. Runtime is
bundled Python3.12 (SHA in plan); the bridge requires NumPy2.3.5 when imported.
The child executes fixture_batch.py only. It does not import engine/numerics,
perform a forward/gradient/Adam step, generate real data, or access held-out data.
The fake stream fixture calls NumPy's SeedSequence/permutation only.

Proposed output root: `check_runs/R04_E07_FAKE01`, exclusive creation. It contains
stdout.log, SUPERVISOR.json and fixtures/REPORT.json plus retained positive and
negative v2 Journal trees. Existing directories are rejection conditions. Budget:
32MiB aggregate retained output, including failed roots/log/report, plus the
separately frozen source package (<1MiB at E07 handoff). Estimate:10–45seconds,
8–24MiB; **unmeasured**, not a guarantee or empirical benchmark. Up to6 complete
fake roots (positive, interrupted, orphan, tampered, reordered, delta) and8 small
fragment roots plus one mock lifecycle root. Actual maximum bytes and elapsed
time must be reported by the outside observer. File-count estimate<2,000.
Stop immediately on deadline, source/runtime/control mismatch, exhausted byte
ceiling, malformed container, unexpected acceptance, traceback, missing output,
nonzero exit, unresolved descendant, or absent reap. Retain failures.

The software batch exercises:
- Actual v2 intent/reservation/receipt/hash chains, stage and completion files,
  exact root census, Pool FORMAT/open-close log/pack/ref binding and fresh hashes.
- A fake8→12→11 physical edit trajectory; selected checkpoint20(width12) wins
  an equal-loss tie against checkpoint40(width11), preserving born IDs8–11.
  All p/m/v/age slices and next_id=12 across deletion are checked.
- Positive paired growth/deletion arithmetic, screened survivor order2,
  extra-cap refusal and born-event4 eligibility at event5 versus6.
- Actual `Bridge.utility` with the common continuation and every one of12
  selected units, each with absolute recovery epochs120/121; feasibility=False
  still runs every unit. Raw CE/delta/work summaries must match.
- Contradictory CE, accuracy, delta; altered optimizer slice/next_id; missing
  legacy correctness; null checkpoint; wrong probation/survivor; interrupted
  utility; orphan/tampered/reordered records. Durable corruption cases use a
  fresh matching root identity so rejection reaches the intended fault.
- Valid schema-only baseline then targeted null/scalar fit, extra CE/work,
  null inventory and null member negatives through `Rejected`.
- Mock engineering outer records/certificate remain excluded from scientific
  use; their fake metadata is never an issued admission/capability.

Coverage limits: structural edit/tie/survivor/refusal fixtures are explicit
miniature fragments. They do **not** run the entire120-epoch `Bridge.fit` grammar,
all screened branch paths, or actual callbacks. The mock outer lifecycle has no
trial; real trial→Journal/irreversible-ID/exit bindings are source-reviewed only.
These remain required follow-up integration cases before numerical acceptance.
The next batch is meaningful but cannot authorize a full experiment by itself.

## Independent miniature source/cost map

These integers were expanded by hand from pinned source and independently
rederived by the reviewer; the fixture asserts literals, not a second call to
the same helper. d2,c6,n4,g2,v2,batch128; P(h)=9h+6;
B(h)=32P+16h+16; A(h)=12P+12h+282; K(a,b)=(B(a)+B(b))/2.

| Quantity | Independent value |
|---|---:|
| P8,P12,P11 |78,114,105|
| B8,B12,B11 |2640,3856,3552|
| A8,A12,A11 |1314,1794,1674|
| Copy8→12 |3248+1314+1794+49+16+48=6469|
| Copy12→11 |3704+1794+1674+12+24+32=7240|
| Two physical edits |13709|
| Stream / bookkeeping12 |85 /256|
| Epoch12 / epoch11 |17020 /15778|
| Evaluate12 / evaluate11 |2747 /2577|
| Common continuation |5650+2×17020+2747=42437|
| One deleted-unit family |7240+2×15778+2×2577=43950|
| All12-unit utility |170+42437+12×43950+256=570263|
| Positive fragment+utility |583972|
| Utility calls / total calls / snapshots |68 /69 /138|

## Second: true synthetic numerical smoke — not ready/admitted

After fake-byte failures are resolved without overwriting this freeze, prepare a
separate driver using the same versioned emitter and existing live attempts
protocol. Model seed17, generator seed91, d6,c6,n4,g2,v2, width8, one thread;
retain one checkpoint and development endpoint plus common continuation and
all8 deletion/recovery families (18 actual training epochs total, one minibatch
per epoch). Invoke source-bound Journal callbacks under a newly issued external
attempt; every numerical call must reserve/commit its actual frozen cost.
This is a **fragment smoke**, not a shortened scientific120-epoch fit. It must
be labelled engineering and the full cohort reducer must reject its incompleteness.

The driver, its exact calls and hashes must be written and reviewed after the
first batch; **there is no executable Stage2 command or admission in this
freeze**. Proposed starting envelope120seconds outside/32MiB/one thread is only
an estimate. Measure syscall/hash/copy bytes, peak retained memory, per-call
metadata growth and elapsed time. Do not infer full-run time from TRACE01's
8.362734415999967-second unrelated trace workload. A separate accepted-edit
numerical smoke can then add real proposal/growth/delete callbacks and checks;
forcing a fabricated winning loss is prohibited.

## Third: complete four-seed development cohort — blocked

Frozen scope remains4seeds20114300…20114303 ×3arms ×120epochs, all8 selected
candidate/scratch utility models and all units, fixed quality/cost/utility
thresholds. No new dataset access or real-data loader is provided. The inherited
synthetic factory rejects those reserved seeds and full d36/n3102/g662/v671
shapes; source edits here do not bypass it.

Current Journal resource design cannot responsibly receive a full-cohort time
budget. Main-shape minibatches number25 per epoch. Four seeds ×122 absolute
streams ×25 chunks give12,200 logical chunk objects before state, gate or
utility arrays (120fit epochs plus120/121 recovery; arms share equal seed/epoch
streams). Actual byte-identical chunks may deduplicate, but their upper count
already exceeds the persisted8192-object limit. Unique full permutations alone
are12,110,208 raw bytes before object headers and training states. The same
4×122 stream concatenations created by this bridge occupy12,110,208 derived
bytes at most when deduplicated; copied bytes across call occurrences are larger.

At the96MiB pool ceiling,6400 fresh guards alone would reread/hash up to600GiB
of pack data, excluding repeated guards, snapshots, metadata, fsync and all
numerics. The new witnesses alone can add up to2,340,556 retained bytes and
11,490,892,800 raw fresh-guard bytes under the SOURCE_DELTA assumptions. This is
an I/O/hash and object-count bottleneck, not a claimed seconds estimate. Even a
hypothetical sustained100MiB/s–1GiB/s scan would need roughly600–6144seconds for
600GiB alone; actual rates/guard counts are unmeasured and numerical work adds
more. It would be misleading to allocate the old90/120-second test envelope.

Before a full-cohort request: measure the Stage2 audit workload, enumerate the
exact dynamic upper call/object/snapshot counts, prepare a versioned storage
strategy that preserves every witness and failure, then request independently
reviewed resource and scientific admission. Do not reduce epochs, drop rejected
branches, omit utility units, alter thresholds, or recycle E06/TRACE01 leases.

## Authority boundary

`journal_reader`, `attempt_reader`, `prior_work`, `journal_bridge` are read-only.
They crosscheck caller-sealed bytes and return no capability. Numerical forward,
gradient, Adam, proposal and ranking truth still requires an independent
source-bound operation audit. A historical certificate file does not prove
acknowledgement, live pipe ownership or continuous start-to-reap supervision.
`normalized_engineering_draft` fills every v2 field but retains kind=engineering;
the scientific validator rejects it. No self-contained fixture can upgrade it.
