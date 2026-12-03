# R2 final resource intake

**Conditional pass for the exact finite engineering test. No remaining internal resource-source blocker was identified.** The two resource gaps from RESUME02 have concrete R2 source implementations: a finite fault-fixture byte schedule with persistent closure protection, and an outside envelope for the actual parent/worker. Execution still requires the coordinator's one-use lease, the separate outcome review, and complete wrapper-invocation observation. This review does not issue a lease.

## Exact snapshot and independent checks

- `MANIFEST_R2.json`: `ae34074e371d03edff1dca6d476db56941aa2c54cf9ba5a00baa0e17a2e4e0ba`. All56members /785,717bytes match exact hashes and sizes.
- `resource/BYTE_SCHEDULE.json`: `b98e095cf3a1edce430904357969f18679a0c6409235f4cc42654e2f15d37f30`.
- `launch_envelope.py`: `4691a4dc05bd08340276d55b489ad1e55a4693ed13aa6970b1540e50a62c8ebb`.
- `SOURCE_FREEZE.json`: `f422cf8b474190c4347b5bf00b08be79f639b4bf5d3c458ec55d7a4edd27b72d`; all31sources match. Source bytes527,407; snapshot including plan546,313.
- Current entire R2 inventory: **60files /805,450bytes**. This includes the manifest and three later delivery-message/addendum files beyond its56members. It fits the64-file /2MiB initial-package premise, with only four file slots remaining. Re-inventory immediately before execution.

Own standard-library arithmetic independently checked all43allocation products and group sums. AST/literal inspection verifies19test methods,12Journal cases and15mock cases; expected names match the plan. One Journal constructor refusal leaves11constructed Journals. The test, Journal, pool, numerical, engine, cost and synthetic sources are byte-identical to R1. No target module was imported or executed.

| Component | Bytes |
|---|---:|
| Scalar Journal interiors |236,544|
| Trial/control/binding/poison sources |374,724|
| Mock lifecycles and retained partials |820,481|
| Outstanding reservations |1,282,048|
| Ordinary actual-parent records/console |1,454,080|
| Initial package plus source snapshot allocations |3,145,728|
| Ordinary temporary and one-off failfast growth |786,432|
| Full protected allowance |2,097,152|
| Counter old/new allowance |8,192|
| **Total** |**10,205,381**|
| Margin below16MiB |**6,571,835**|

The conservative incremental allocation beyond the2MiB initial package is8,108,229bytes. Current actual package plus that full increment is8,913,679bytes. These are pre-execution bounds, not measured final usage or a promise of completion.

## Coverage and enforcement

The finite suite's fixtures retain built-in scalar trees rather than model arrays. Source inspection covers the constructor refusal, reentrant call failure, failed closed-intent replacement, mock publication failures, full/one-byte temporary certificates, and the one fresh mock reconciliation. The schedule accounts299fixture paths; the full physical envelope is `64+299+41+16+5+2=427`, distinct from the381-entry conservative evidence-map envelope. Both remain below440. The initial file-count bound is necessary: a byte limit alone would not constrain zero-length files.

`finite_bytes.py:100–139,143–216` validates schedule arithmetic/identity and the declared finite domain before outside, parent and worker launch gates: original package<=2MiB and<=64files; <=40source members; <=1MiB snapshot; individual source<=256KiB; both UTF8 and ASCII-escaped quoted paths<=2048bytes; fixed fixture counts; exact source hashes; live physical/accounted inventory; and live bytes plus the entire incremental envelope. Current source JSON paths max226bytes and root plus512-character generated suffix max690bytes, below2048. The fixed fixture path grammar fits that suffix allowance. Later checks may conservatively refuse because they recount already-created output; this is safe refusal, not a new charge or retry entitlement.

`io_bounds.py:192–218,249–306,326–378` persists the2MiB hold across budget instances. Thirteen exact protected paths total1,650,688bytes;446,464bytes remain protected without an extra writing entitlement. A protected reservation transfers its full debit to reserved bytes in the same locked persisted transaction. Debits never refund; ordinary writes cannot spend remaining protection. Non-stream protected paths are one-use; event/console streams have cumulative caps. Nested mock paths cannot acquire real-attempt protection.

Ordinary additional allocation is limited to256KiB. The fixed schedule includes two simultaneous ordinary new payloads and one bounded unexpected failfast/quarantine prefix. Closed-intent ambiguity retains2×2048extra reservation bytes; mock certificate ambiguity retains7×32768; real certificate ambiguity retains1MiB. Physical temporary/committed evidence is counted separately. Successful-write settlement requires the observed retained delta; unknown writes are not erased.

The counter payload is capped4096bytes, with8192bytes for old/new coexistence. A retained `..aggregate_counter.json.` temporary is rejected under the common lock at construction and each load, preventing a fresh budget from silently creating another unbounded counter temporary. A counter failure after replacement may leave a valid conservative debit; it never justifies success or automatic retry.

`attempts.py:756–785` rejects real certificates above440entries,2048encoded path bytes per entry,32768non-map bytes or1MiB total before reservation. The explicit map/template upper bound is963,810bytes. Oversized unforeseen errors become refusal/quarantine; the schedule does not claim arbitrary exception strings fit small records.

The five outside files are inside the R2 aggregate and use protected caps. The16KiB failure slot is allocated before parent launch. On counter uncertainty, `launch_envelope.py:147–159` can only overwrite that existing slot at unchanged length, never repair the counter, manufacture acceptance or retry. Publication itself can fail and then remains unknown.

## Time and complete invocation observation

The inner30seconds contains17ordinary,2TERM,1reap and10validation/publication seconds (`run_checks.py:220–225,260–308`). Its deadline is `min(parent_module_start+30,outside_start+35)`, so delayed preparation reduces work time rather than resetting it.

The outside has fixed milestones: parent ready by5; parent TERM by35; worker default-action alarm at37; parent's exception cleanup waits no later than39; parent default alarm/outside KILL at40; exact parent reap observation by41; outside receipt closure by45. Source checks at `launch_envelope.py:194–210,277–326,329–366,369–654` bind the actual source/lease and owned process channel. All five numerical-library thread variables are set to1 before target interpreters start. The parent owns/reaps its worker; the outside owns/reaps its parent. No guessed worker PID is signaled, and absence/EOF/parent-group termination does not prove worker cleanup.

The one-use claim is consumed before parent creation. Readiness and worker ownership handshakes, parent-reported actual worker reap, parent exit0/reap, final acknowledgment, evidence hashes, receipt publication and deadline checks all remain required. Earlier errors start cleanup without extending deadlines.30inner and45outer overlap; they are not75seconds. Actual overrun is charged and quarantined.

**Remaining normal admission dependency:** the wrapper's first clock is after its own interpreter bootstrap, and its final stdout flush/actual exit follows its last elapsed sample. An external coordinator observation must include both ends. This is not a reason to build a general watchdog framework or demand universal OS termination. A bounded observer of the actual wrapper process, capped output and one final receipt is sufficient; missing exit/acknowledgment or overrun fails closed. Blocking operating-system calls may exceed the target deadline and must be reported rather than recast as success.

During review the coordinator reported a separately reviewed observer at `admissions/R2_FAULT01_observe.py`, with43-second interrupt,44-second kill and45-second terminal observation. Its source is assigned to another reviewer; this intake does not approve it or invent its runtime outcome.

## Explicit external accounting supplement

The coordinator now proposes **17MiB overall**, preserving the frozen **16MiB internal counter** and separately capping observer script/lease/claim/receipt files at **64KiB**. This is a new prospective execution-resource allowance, not a scientific criterion change or retroactive relabeling of R1.

`16MiB +64KiB =16,842,752bytes <=17,825,792bytes`, leaving983,040bytes unused aggregate headroom. The finite internal schedule plus the external cap is10,270,917bytes. Both actual totals must be measured at closure, and an unbounded external transcript must not be copied outside these limits. This clean separation removes ambiguity about coordinator files outside R2 ROOT; no internal schedule modification is required.

## Admission disposition and limits

The coordinator can conditionally admit this exact successor once the independent lifecycle/outcome and complete-invocation observer reviews pass, a source-bound one-use lease exists with sufficient expiry, and fresh CONTROL/noSTOP/inventory checks pass. Expected scope is only19engineering methods,12Journal cases and15mock cases, one actual worker, one numerical-library thread per relevant process, one attempt. Cache-negative tests, performance traces, complete training/utility cohorts and real data remain excluded.

No new source repair is requested by this resource review. A runtime refusal, timeout, counter/publication ambiguity or incomplete cleanup is retained failed/incomplete evidence; it does not authorize larger caps, reset or retry. This is logical file-payload/reservation accounting, not APFS allocation, RAM, CPU or universal OS-availability assurance. Source-only arithmetic is not evidence that the test will finish within45seconds. No training/scientific result or proof credit follows from passing these engineering checks.

Only the two R2_FINAL_RESOURCE_INTAKE reports were written. No target imports, tests, compilers, numerical models, lease creation, owner edits or peer messages occurred. CONTROL was active and STOP absent at opening and closure. Detailed hashes and machine-readable arithmetic are in the companion JSON.
