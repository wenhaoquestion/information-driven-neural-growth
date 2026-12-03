# E05 source-only I/O feasibility analysis

The evidence supports **one bounded repair of repeated metadata interpretation**.
It does not establish that the complete pipeline is practical under the existing
strict integrity boundary. Retain fresh historical bytes and hashes at every
public entry; cache only immutable interpretations after those fresh checks.
If the targeted diagnostic does not materially reduce repeated interpretation,
close this parser-cache branch before proposing a different representation.

**Runtime acceptance and execution are blocked at the current source.** The
independent E04 failure review identifies two inherited durable-publication
defects. The metadata cache does not repair them, and this analysis does not
claim that the global crash/failure contract is preserved. The parent and worker
launcher paths now have an unconditional `SOURCE_EXECUTION_HOLD`; even a lease
cannot execute these bytes. A separately scoped semantics repair, affected-source
review and new source freeze must precede removal of that hold.

No diagnostic, test, learner, target-module import, saved model-array decode or
raw-data read was performed for this analysis. `counter_intake.json` contains
the five saved complete traces, the unfinished prefix, source hashes and scalar
formula checks. The initial standard-library intake took0.49312070800806396s;
compaction overhead is recorded separately there. Other reading/reasoning and
writing overhead is unknown, not zero. E04's82.65840783398016 charged seconds and
E03's577.320322292071 seconds remain historical costs, not a new allowance.

## Evidence and what it identifies

The v2 manifest is `231cd5b45deacd89d4638d28817a5dc566dd2a9106c282c869598731d4b4bd36`.
This intake verified1,447 relevant call-metadata members against that frozen
manifest and31 initial directly retained source/evidence bindings; it did not claim a
new audit of every manifest member. The coordinator's HB10 intake independently
verified the entire manifest. Its source-bound resource findings are included.
The final-review and execution-hold bindings were added separately to the JSON.

| Completed trace | Seconds | Through-call read bytes | Pool share | Validation seconds | Serialization seconds |
|---|---:|---:|---:|---:|---:|
| 32 unchanged | 2.269 | 6,658,495 | 6.30% | 1.295 | 0.111 |
| 32 one array | 2.575 | 7,076,847 | 11.71% | 1.481 | 0.216 |
| 32 all new | 4.334 | 13,514,410 | 53.16% | 1.489 | 1.912 |
| 128 unchanged | 25.982 | 96,617,265 | 1.70% | 19.908 | 0.309 |
| 128 one array | 27.186 | 102,860,674 | 7.56% | 20.267 | 0.780 |

The timing columns have different endpoints: total includes construction, stage
lifecycle, two explicit guards and completion; validation/serialization above
stop after the numerical-free calls. They must not be subtracted to produce an
exact exhaustive time partition. `read_bytes` already includes pool bytes;
adding `pool_read_bytes` again would double count. Named Python API invocation
counts and module counters are overlapping scopes, not additive kernel syscall
counts.

The128 unchanged trace has only18 distinct objects and1,792 raw array bytes.
Nevertheless its complete trace makes45,816 named `os.open` calls and19,525
`os.scandir` calls. Registry payload writes total960,112 bytes, while the final
registry is14,892 bytes. These observations support a metadata/history problem.
They do not measure JSON parsing in isolation. Conversely, the32 all-new trace's
extra elapsed time is accompanied mostly by increased serialization/admission
time (1.912s versus0.111s), not a comparable validation increase. A metadata
cache need not halve all-new total wall time to remove its intended redundancy.

The128 all-new attempt has38 closed calls,702 admitted objects and69,888 raw
pack bytes, one open stage and no completion. Its last saved counter stops
before the38th receipt/intent close and final tail verification; interrupted
work in the next strict entry is not contained in that counter. It is not a
completed38-call timing result and must not be resumed or treated as a completed
128-call result. No raw pack was opened in this analysis; its length was statted.

## Exact byte/count identities for the saved traces

Let N be completed calls, B=1792 initial raw array bytes, q=0,1,18 newly distinct
arrays per call, and b=0,160,1792 newly distinct raw bytes per call. Let P_i and
L_i be retained pack and admission-log bytes after call i; P_0=L_0=0 and, for
i>=1, P_i=B+ib. Let F be FORMAT.json bytes. This specific trace stores one
before-state and two logical appearances in its output. Its exact unique-object
count is U_N=18+Nq. These identities describe this trace, not arbitrary engine
payloads.

The saved complete trace has N call-entry guards, an initial constructor guard,
a stage-admission guard, two explicit later guards, a stage-close guard and a
completion guard. Every call verifies newly added tails twice. Consequently:

- Call-entry object visits: `18(N-1) + q*N(N-1)/2`.
- Combined through-call object-verification visits:
  `18(N+1) + q*N(N+3)/2`, adding `2U_N` for the new tails.
- Complete-trace visits add `4U_N` to the preceding expression.
- Through-call raw-object verification bytes:
  `(N+1)B + b*N(N+3)/2`; complete-trace bytes add `4P_N`.
- Complete pool-file read bytes:
  `F(N+6) + sum(i=1..N-1, P_i+L_i) + 6(P_N+L_N)`.

All five saved traces match these identities exactly. For128 unchanged calls,
the last formula gives1,689,526 bytes, including FORMAT and admission log. The
combined object counter is2,322 through calls and2,394 after completion, not the
entry-only2,286. HB10 correctly identifies the v2 wording defect:
`unique_objects_hashed` includes strict and tail verification. The frozen result
is not rewritten; this version calls it **combined object verification**. New
instrumentation should expose entry and tail subtotals if needed.

For call j let C_j be the sum of its four closed file lengths (intent, before,
output, receipt). The append path reads those files exactly
`sum(j=1..N, (N-j+1)C_j)` bytes: older files at each later entry, plus the new
call at its closing tail validation. Four extra final full guards in the saved
trace add `4*sum(C_j)`. Thus these four files alone require
`4*[N(N+1)/2 + 4N]` opens for the complete trace. Other registry/stage/control,
source, explicit-load and pool operations are additional. No record-size
stationarity is assumed. Registry write volume is exactly
`sum(i=0..N, |canonical_registry_i|)`; reconstructing those metadata prefixes
matches the saved61,789-byte and960,112-byte totals for32 and128 calls.

The older pre-CAS baseline's two complete historical passes yield4N² snapshot
file opens. That is a different source model, not v2's count and not an executed
wall-time comparison. The new cache must not take credit for an old repair.

## Unavoidable work versus the proposed repair

Under next-public-entry detection of any changed retained byte, every strict
guard must freshly read and hash the retained integrity domain. With cumulative
distinct pool bytes P_i and metadata M_i, cumulative mandatory visits include
`sum_i(P_i+M_i)`. If either grows linearly, this term is quadratic. A cached hash
or a hash chain does not observe subsequent byte mutation. CAS can remove equal
array appearances, but cannot remove this lower bound.

The source adds avoidable interpretation work above it. V2 `_read` reparses
metadata on every visit. `_verify_bundle` parses snapshots, calls
`collect_references`, then `validate_tree`; both latter calls recursively walk,
deep-copy refs and canonicalize the same envelope. Whole-cohort reference checks
then run again. Historical request/core hashing also reserializes identical
parsed structures. A digest/schema/kind/effective-limits keyed immutable summary
can avoid repeated successful interpretation after fresh byte verification.
Cold and changed bytes must still be parsed; failed parses must never populate
the cache. Returned summaries and explicit loads must be detached.

This cache does not by itself remove historical per-file opens, fresh directory
census/stat work, registry rewrites, current pool-ID/header binding, exact orphan
coverage, hash-chain/receipt/work checks or stage ownership. Those costs remain
in the feasibility account. No trusted session, pooled cross-root evidence,
silently delayed corruption detection or wall-time bound is proposed.

## Complete fixture and6312-call subtotal

The source supports exact formulas conditional on branch admissions/widths:

- A fixed fit costs268 Journal calls: initialization1, streams120, training120,
  checkpoints25, restoration/development1, terminal1.
- Candidate: `274+8a`, where a is the number of admitted contests,0<=a<=6.
  The six opportunity decisions are always counted; each admitted contest adds
  proposal/norm1, copies2, extra training2, final gates2 and selector1.
- Screened: `268 + sum_events(3b+2s+p+r)`. Here b is initial branch count,
  s is survivor count, p indicates a proposal, and r indicates ranking. The
  source bounds b<=5,s<=2,p<=1,r<=1 over24 events, hence at most772 calls.
- One selected-width-h utility costs exactly `8+5h` calls: shared streams2,
  continuation copy1, continuation training2/evaluation1, bookkeeping1,
  terminal1; each unit adds removal1, immediate evaluation1, recovery training2,
  and recovered evaluation1.

Candidate starts at8; only three slots can grow, each by at most4. Deletion
never increases width. Therefore every candidate checkpoint and selected state
has width at most20, regardless of acceptance outcomes. Matched scratch uses
that same allocated width. This source argument does not assume favorable CE,
an early checkpoint, or a maximum-width outcome. Screened remains capped at48.

The natural one-seed tiny fixture n2/g2/v2/d5/c6 therefore has at most
`322+772+268+2*(8+5*20)+1 = 1579` calls. The final one is
`cohort/fitting_complete`; it has zero numerical proxy charge but nonzero I/O.
The old forced-refusal fixture used `test_extra_cap=0`, hence274 candidate calls,
width8 and at most1411 total calls. It cannot stand in for the proposed natural
candidate path. A legitimately selected epoch0 is acceptable only after all120
epochs and the complete tail were executed and retained.

The prospective twelve-fit/eight-utility primitive/terminal subtotal remains
`4*(322+772+268)+8*108 = 6312`. Complete certification adds one per cohort root:
the stated single enrolled root has at most6313 calls, leaving87 under6400.
All arms/seeds and utilities share that root in this proposal. Dividing them
into roots to reduce a sum of squares is outside this repair. Public guards,
loads, stage entries/closes and completion are further I/O operations, not
numerical calls.

| Single root append-path envelope | Call-record visits | Opens of its four call files |
|---|---:|---:|
| Old forced-refusal tiny, N=1411 | 996,166 | 3,984,664 |
| Natural tiny, N=1579 | 1,247,410 | 4,989,640 |
| Prospective complete root, N=6313 | 19,930,141 | 79,720,564 |

These are exact symbolic evaluations at the call upper endpoints, excluding
additional full guards. They are not actual executed counts or wall-time
predictions. Byte totals require C_j and distinct-object trajectories; the
numerical-operation budget provides neither.

Default8192-object,96MiB pack,16MiB admission-log and1,048,576-reference quotas
are refusal limits. They do not prove that either full fixture completes.
The previous16-state/eight-extra-array calculation remains an **unproved
conditional sensitivity**, not a certified engine-tree bound. A topology proof
must cover ctx/alternatives, checkpoints, terminal history/events/operations,
returned gate/rank/proposal payloads and every retained utility state. No full
cohort storage or time allocation is nominated before that proof and DIAG01.

## Inherited failure blockers and admission limits

The independent `JOURNAL_FAILURE_REVIEW.md` gives source counterexamples, not
executed failures. This analysis read the cited source regions and corroborates
their control-flow prerequisites:

- `durability.py:714–715` grants `_live_stage` before final validation. An
  unsuccessful exit there does not revoke same-instance ownership. In
  `engine.py:303–306`, `begin_stage` is outside the engine's failure-catching
  `try`. Retiring a fixture STOP can therefore leave the existing instance able
  to admit calls in an open stage that a new instance rejects.
- `durability.py:944–945` and `740–742` publish a closed call or stage before
  final validation. Replacement precedes directory fsync/close at `373–379`.
  An error after publication followed by a failed emergency marker can leave
  valid closed success files with no durable unresolved blocker. Call failure
  handling at `947–954` and `_failure:829–840`, and stage handling at `744–753`,
  suppress secondary marker errors. A memory-only latch cannot resolve restart
  ambiguity. Existing callback/open-intent and pre-close fixtures do not prove
  this publication window safe.

These defects predate the cache. Neither reduced parser work nor byte-for-byte
unchanged numerical code establishes the stronger failure-blocking property.
The next semantics review must define the durable commit/ambiguous-publication
boundary and any external reconciliation dependency, then specify separately
authorized bounded regressions. No such repair or regression was implemented
or executed by this analysis; no failed frozen root may be resumed.

`ADMISSION_SPEC.md` also records two launcher preparation gaps: binding the
worker to the retained attempt/live parent/consumed child-start claim, and
parent-directory fsync for quota/claim/admission replacements and new attempt
directories. Its pre-admission bytecode gap has a source-only correction, with
no runtime validation. The execution hold covers both launcher routes while
these gaps and the inherited failure defects remain open. These feasibility
formulas remain conditional workload descriptions, not authorization or
acceptance of the current runtime.

## Source bindings

All paths below are relative to the project root; exact hashes are also in the
intake JSON.

- `experiment_line_20261011/round4/adapter_io_v2/durability.py`,
  SHA256`c6f20c7e5bdc585378db82f17b2f182ed319b0851c6a348073ab3e302273b03a`:
  JSON/size handling285–321; fresh snapshot parse/walk450–471; strict/prefix
  validation473–586; stage checks588–670; call842–945; completion967–993.
- `experiment_line_20261011/round4/adapter_io_v2/object_pool.py`,
  SHA256`adb670b88cd7d3fc3b1fe29256717d919a492518ad570b157f8175d88a4fe297`:
  recursive interpretation190–252; combined verification counter337–346;
  fresh pool guard489–549; current references551–577; tail verification700ff.
- `experiment_line_20261011/round4/adapter_io_v2/engine.py`,
  SHA256`9e512a805309a398e3a3e712c3cdc34c597747b85a12370954e7b367b703ae57`:
  candidate189–241; screened243–300; complete fitting302–354;
  cohort certificate369–403; all-unit utility406–502.
- `experiment_line_20261011/round4/adapter/tests/test_engine.py:32–39`
  documents the historical forced-refusal fixture; it was read, not replayed.
- `research/continuous_20261012/reviews/HB10_E04_RESOURCE_INTAKE.md`
  provides accepted partial-checkpoint scope, counter correction and the
  proposed30-second/16MiB diagnostic, not an execution grant.
- `theory_line_20261011/round4/adapter_e04_final_review/JOURNAL_FAILURE_REVIEW.md`
  supplies the inherited durable-publication blockers and the conditional scope
  of accepted entry/prefix/tail properties.
- `experiment_line_20261011/round4/adapter_io_v3/ADMISSION_SPEC.md` and
  `run_checks.py:39,55–56,168,174` bind the current unconditional source execution
  hold. Exact final-read hashes are in `counter_intake.json`.
