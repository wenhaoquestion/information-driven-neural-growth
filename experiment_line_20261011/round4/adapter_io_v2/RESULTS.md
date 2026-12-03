# R04-E04 bounded implementation checkpoint

**Partial checkpoint; paused at the human’s request.** Version2 isolated code is implemented. The final source-bound batch passed50 functional tests and completed5 of6 predeclared traces. Its aggregate trace test did not pass: the128-call all-new trace was interrupted after38 closed calls when the parent reached its reserved termination headroom. No complete training pipeline or real data was run.

## Finite evidence

| Trace | Seconds | Unique objects | Raw pack bytes | Entire fixture bytes |
|---|---:|---:|---:|---:|
| 32_unchanged | 2.269 | 18 | 1,792 | 377,056 |
| 32_one_array | 2.575 | 50 | 6,912 | 400,758 |
| 32_all_new | 4.334 | 594 | 59,136 | 764,860 |
| 128_unchanged | 25.982 | 18 | 1,792 | 1,458,845 |
| 128_one_array | 27.186 | 146 | 22,272 | 1,554,194 |

The whole-fixture column includes control/source and admission metadata in addition to the cohort; report serialization follows the inventory. Each completed trace includes one closed stage, final certification and two fresh guards. All trace byte/API counters, registry rewrite volumes and temporary peaks are retained in RESULTS.json. Named Python API calls are counted exactly in that scope; they are not kernel syscall counts. Instrumented byte counters have their stated module scope.

For128 unchanged calls the raw arrays occupy1792 bytes instead of the old source model’s688128 raw bytes (384 repeated appearances). The three pool files together occupy12698 bytes; the entire fixture still occupies1458845 bytes because logical state/reference, call and stage metadata are retained. This is a raw-array duplication reduction, not a measured total-storage or runtime comparison with the old implementation. The old model uses4N² historical snapshot opens; no old slow pipeline was rerun.

The all-new trace changes all18 arrays on each callback, while its output/state aliases and adjacent before-state still repeat. Its complete32-call pack is59136 bytes. A worst case where every logical array appearance differs receives no assumed deduplication benefit. The larger all-new trace is incomplete and contributes no completed timing estimate.

## Remaining bottleneck and integrity

At128 unchanged calls, validation accounted for19.908 seconds before final stage/guard work, while serialization was0.309 seconds; total measured trace time was25.982 seconds. Instrumented reads through the calls were96617265 bytes, of which only1638734 were pool reads. Repeated JSON/reference traversal, registry/history metadata and per-call fresh size scans remain dominant. The strict policy still requires fresh unique-object reads at every public boundary; all-new histories retain quadratic byte work. This version does not establish a linear active path or a viable full-cohort runtime.

The50 functional tests cover exact dtype/shape/bit preservation and isolated logical loads; fresh same-stat corruption at public entries/restart; orphan/open/missing/dangling objects; call/stage publication failure; failed secondary dumps; actual same-worker SIGTERM; STOP/deadline preservation; source/config identity; whole-cohort/member/record quotas and exact atomic peak boundaries. This is finite source-bound evidence, not universal crash/power-loss proof.

The parent’s final SIGTERM was delivered during strict-entry validation before the next numerical callback. The worker caught it, wrote its failed test result, exited with1 and was reaped; no SIGKILL occurred. Its38 earlier closed calls and open enclosing stage remain. No latest-memory partial dump is inferred for that trace. The separate same-worker SIGTERM fixture explicitly verified its journaled partial-state dump.

## Failures and corrections retained

1. First batch: the source-pruning fixture mistakenly searched the absolute ancestor check_runs name; corrected to relative path components.
2. Second batch: a pool corruption helper passed bytearray to a bytes-only aggregate writer; normalized the fixture input.
3. Next launch was blocked before child creation because the source-edit helper produced21529 unadmitted bytecode bytes. The bytecode remains and an explicit late-allocation debit/receipt records the breach; no prior admission is claimed.
4. Third executed batch: source AST selection chose a same-named nested utility helper instead of Fitter.call; corrected class scope. Retained intentional link-corruption fixtures also blocked aggregate inventory. Inventory now counts link payload via lstat without following targets; journal rejection remains unchanged. Future fixture link lengths are reserved before creation. Earlier link lengths were explicitly debited and retained.
5. Final batch: all50 functional checks passed; the sixth trace hit the bounded termination threshold. No retry/resume of its incomplete root occurred.

All attempts, exact source snapshots, console logs, resource receipts, corrupt/failure fixtures and both explicit accounting repairs remain in the manifest. The manifest represents a partial result, not an all-tests-pass result.

## Resources and next gate

New conservative diagnostic charge: 82.658407834 /120 seconds. Of this, measured executed-batch child/monitor/reap intervals sum to73.658407834 seconds;8 seconds of final closure allowance and1 second for the blocked prelaunch are conservatively added. Prior E03 remains577.320322292071 seconds separately. Unused37.341592166 seconds are not permission to launch more work after the human pause. Source/review/orchestration overhead is unknown, not zero.

The same6312-call twelve-fit/eight-model topology is retained. Enforced default pool and metadata ceilings provide fail-closed bounds, but do not certify full-cohort completion or1GiB sufficiency. The16-state/eight-extra-array calculation is explicitly an unproved conditional sensitivity, not a source-derived complete-tree guarantee. No16GiB grant or300-second-fit/30-minute-cohort claim follows.

Independent final E04 state/fault/IO review remains pending. The pretest review is source-only and predates the small aggregate-inventory/test corrections. Per the explicit pause, no new peer review was dispatched. A human resume, independent affected-source review and separately assigned full synthetic pipeline remain prerequisites for any later real-data fitting.
