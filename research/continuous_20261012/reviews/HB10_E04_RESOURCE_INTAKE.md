# HB10 E04 resource and I/O intake

RESUME01 review, 2026-10-14 UTC. CONTROL was active and live STOP absent. This review reads the frozen package and receipts only; it ran no tests, compiler, learner or numerical diagnostics. All 3,392 primary manifest members verify, totaling 8,369,979 bytes, including two symlink target strings without following them. Manifest SHA256 is `231cd5b45deacd89d4638d28817a5dc566dd2a9106c282c869598731d4b4bd36`; closure is `e89a381f3d24b77162e6946f79010aef4911cb37ab941dab39c0e4d763027da9`. The three-member closure addendum also verifies. All 13 source bindings reported for the final executed attempt match both its snapshot and current frozen sources.

## Disposition

Accept this as a **bounded partial engineering checkpoint**. The resource receipts reconcile, 50 source-bound functional checks passed, and five traces completed. The entire suite did not pass and the sixth trace remains incomplete. This grants no full synthetic cohort, real-data fitting, larger resource envelope, 16GiB allocation or extra1,200 seconds. Theory's separate state/fault/cost review remains necessary; this intake does not replace it.

## Time, termination and storage

| Event | Measured child/monitor/reap seconds | Charged seconds | Outcome |
|---|---:|---:|---|
| First executed batch | 0.317252500 | 2.317252500 | Fixture assertion failure; reaped |
| Second executed batch | 0.475721000 | 2.475721000 | Fixture bytearray/type failure; reaped |
| Blocked prelaunch | Separately observed0.005326709 | 1.000000000 | No child started; conservative debit |
| Third executed batch | 2.793052042 | 4.793052042 | AST fixture failure; inventory repair required; reaped |
| Final executed batch | 70.072382292 | 72.072382292 | SIGTERM at reserved headroom; exit1; reaped; no SIGKILL |

Four measured batch intervals sum to **73.65840783398016 seconds**. Their eight seconds of final receipt/reconciliation allowance plus the one-second prelaunch debit give exactly **82.65840783398016 /120 seconds**, leaving **37.341592166019836** nominal unused seconds. Prior E03 **577.320322292071** seconds is separately retained. Source/review/packaging and total research overhead remain unknown, not zero. All four launches have75-second reservations, serial prior-charge progression, and reaped receipts. There are no retained deadline-breach markers. Frozen runner source now blocks both missing prior receipts and explicitly unreaped children, closing HB09's unknown-child finding; it also records final closure overruns rather than silently resetting its timer.

The final parent's SIGTERM happened in strict-entry validation before the next callback. The worker caught it, wrote a failed test result and exited; this is different from the separate same-worker SIGTERM fixture that verified a durable partial state. Do not infer a fresh trace partial dump from signal delivery.

A fresh no-follow physical inventory is **9,357,218 bytes across3,399 file entries**, leaving124,860,510 bytes under128MiB. Current aggregate counter: retained9,357,033; reserved0; peak9,365,225. Excluding the257-byte counter file, accounted retained size is72 bytes above the physical subtotal, a conservative difference. Manifest/addendum packaging is included in the current inventory, so earlier8.35MB report snapshots are not mistaken for the final size.

Two historical admission exceptions remain explicit:21,529 bytecode bytes from a source helper, and256 logical link-fixture bytes were debited after detection. They were not preadmitted; the package says so and preserves the evidence. The second repair changed aggregate inventory to no-follow link-length accounting and added link-fixture reservations, while journal link rejection stayed intact. These repairs and remaining72-byte overcount support bounded final accounting; they do not justify the stronger claim that every past write was admitted before it occurred. The late packaging status-save failure is in the verified addendum, with runtime correctly left unknown.

## Actual trace completion and counter correction

Final console has exactly50 `... ok` results (resource8, pool18, journal21, source boundary3); final `test_result.json` has51 tests, one error, zero skips and `success:false`. The aggregate trace test is the51st. The incomplete128-all-new root has exactly38 retained call directories, all38 intents closed, one open stage without a receipt, and no completion. It must remain failed/unfinished and cannot be resumed as if its enclosing stage completed.

| Completed trace | Seconds | Raw pool bytes | New unique objects |
|---|---:|---:|---:|
| 32 unchanged | 2.269 | 1,792 | 18 |
| 32 one-array | 2.575 | 6,912 | 50 |
| 32 all-new | 4.334 | 59,136 | 594 |
| 128 unchanged | 25.982 | 1,792 | 18 |
| 128 one-array | 27.186 | 22,272 | 146 |

The unique/pack formulas match each saved result. Old snapshot-open baseline is now correctly4N², closing the other HB09 finding. Its raw-array/NPZ terms remain a source model, not a measured old-versus-new wallclock comparison.

**One reporting correction is required:** the entry formula `18(N−1)+qN(N−1)/2` is right, but `ObjectPool._object_hash(verify=True)` increments `unique_objects_hashed` during both strict guards and `validate_tail`. Each call checks its new tail twice. Thus all five saved through-call counters equal the entry formula **plus `2(18+qN)`**, not the entry formula alone:594 versus558;1,154 versus1,054;10,674 versus9,486;2,322 versus2,286;10,706 versus10,414. `RESOURCE_BOUNDS.md`'s wording that entry and new-tail hashes are different counters is too strong for these sources. Relabel the existing metric as combined object verification or add explicit entry/tail counters in a new version. This is accounting-scope correction, not evidence of skipped hashing or excess unrecorded execution. The two explicit later guards each hashing all unique objects are separately tested.

## Lower bound and justified next step

Under the promised next-public-entry detection of an arbitrary changed historical byte, every guard must read all retained bytes whose integrity is claimed. For all-new objects with fixed average size this necessarily gives quadratic cumulative byte work; immutable-file names or cached hashes alone do not remove that lower bound. Metadata also grows with calls, so strict fresh verification retains quadratic metadata-byte work even when model arrays are unchanged. We should not promise linear performance while preserving this contract.

There is substantial avoidable work above that lower bound. In128 unchanged calls, through-call reads total96,617,265 bytes but only1,638,734 are pool reads (about1.7%). Validation is19.908 seconds versus0.309 seconds of serialization, within25.982 seconds total trace time. Journal counters include39,845 opens and18,451 directory scans; named Python-API observations separately include45,816 `os.open` and19,525 `os.scandir` calls. These overlapping instrumentation scopes must not be summed into syscall counts. Registry rewrites alone wrote960,112 payload bytes although the final registry is14,892 bytes. Fourfold trace length increased unchanged-case runtime about11.45-fold; this is finite evidence of the metadata bottleneck, not a universal scaling fit.

The smallest useful new engineering task is **source-only reuse of validated immutable metadata after fresh exact-byte hashing**, plus removal of duplicate traversal within one guard. `_verify_bundle` currently parses each old snapshot, collects references, then `validate_tree` walks it again; global reference validation repeats header checks. Store only immutable parsed certificates/ref tuples keyed by the exact metadata digest, schema and limits, after reading and hashing fresh bytes on every entry; still compare every required reference against that entry's fresh pool view and preserve complete chain/orphan/receipt checks. Let structural validation return its refs once. Reuse a single fresh directory inventory within the same cooperative lock, updating it for own writes; do not reuse stale filesystem metadata between public entries. Preserve fresh source checks, restart validation and every failure latch. These changes reduce parsing/traversal/stat/open constants without changing the byte-read lower bound or numerical code.

After independently reviewing that narrow delta, a reasonable **proposed**, not granted, diagnostic is one separately admitted batch capped at30 seconds and16MiB, with the same32-call unchanged/all-new traces and targeted same-stat old-metadata mutation, new-tail corruption, restart/open-stage and mutable-load-isolation checks. Compare against the already saved32-call counters; do not rerun the old baseline or all six traces. Require source-bound instrumentation to demonstrate fewer repeated parse/tree validations (predeclare at least2× on the repeated-prefix fixture), identical complete states, unchanged fresh-byte integrity coverage, and no quota/failure regression. Wallclock is secondary finite evidence. Stop after this one bounded attempt and retain any incomplete result. This is smaller than merely completing the slow128-all-new trajectory and tests an identifiable cause. It requires a coordinator lease; unused historical seconds alone are not that lease. If the metadata optimization does not help materially, the next design decision is a packed append-only metadata representation with the same strict boundary, or an explicit integrity-policy revision—not an automatic timeout increase.

Future6,312-call topology is unchanged and arithmetic is consistent. Generic record quotas imply a loose13,616,807,936-byte default-format ceiling; the expressly unproved16-state/eight-array all-new sensitivity is23,571,431,424 bytes. Neither is measured need, a certified payload-topology bound, a proof1GiB is impossible, or permission for larger storage. Default object/reference/pack quotas can refuse well before a desired full cohort; a complete source-specific bound or separately enforced payload envelope is still missing.
