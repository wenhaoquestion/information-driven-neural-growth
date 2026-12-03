# R2 FAULT01 failure intake

**Accept the record as a failed initialization, with zero test methods executed.** The failed attempt is fully retained; all three actual process roles have matching closure evidence. No engineering or scientific acceptance follows.

The immutable source manifest remains `ae34074e371d03edff1dca6d476db56941aa2c54cf9ba5a00baa0e17a2e4e0ba`: all **56 members / 785,717 bytes** match. Source freeze `f422cf8b474190c4347b5bf00b08be79f639b4bf5d3c458ec55d7a4edd27b72d` and all 31 copied source files plus FAULT_PLAN match their original hashes. Sources and inspected receipts were unchanged on the closing reread. CONTROL is active and STOP absent.

## What ran and failed

The admitted interpreter was `/opt/homebrew/opt/python@3.14/bin/python3.14`. `console.log` records `setUpClass` failing at `tests/test_outcome_policy.py:99`: `durability.py` imports `object_pool.py`, whose NumPy import raises `ModuleNotFoundError: No module named 'numpy'`. The log says `Ran 0 tests`; `test_result.json` independently records **tests_run=0, errors=1, failures=0, success=false**. Its 19 test IDs describe discovery, not execution (`run_checks.py:136–145`).

The trials directory is empty and no fixture roots/assertion report exist. Thus **none of the 19 methods, 12 Journal fixtures or 15 mock cases receives test credit**. The additional traceback is `WorkerSession.finish(success=False)` rejecting a positive child report (`attempts.py:464–474`), consistent with the initial failure. It does not turn the failed setup into a completed diagnostic.

## Actual closure and acceptance

| Role | PID | Actual owner/evidence | Exit |
|---|---:|---|---:|
| Worker | 27896 | Parent 27895; non-mock `exit.json` says owned Popen.poll/waitpid and reaped; matching direct worker identity and parent reap frame | 1 |
| Parent | 27895 | Wrapper 27894; `outside_launch/outcome.json` records actual parent reap | 2 |
| Wrapper | 27894 | Coordinator observer's owned Popen; observer receipt and tool result | 2 |

The launch, start, claim and exit hashes, actual PID/PPID/PGID relationships, lease hash and frozen observer hash agree. The observer source at `admissions/R2_FAULT01_observe.py:66–140` measures its actual wrapper invocation and queries that owned Popen; descendant cleanup is supported by the separate inner records rather than inferred from wrapper exit. No forced interrupt/KILL is recorded.

There is **no certificate.json, reconciliation_certificate.json, child_report.json or outcome_fixture_assertions.json**. Parent acknowledgment, final parent frame, outside completion candidate, wrapper live acknowledgment and observer invocation verdict all report failure. The failure slot remains its original reserved placeholder; it is not a success receipt. Both one-use claims, the global attempt-ID claim, logs, failed test result, source snapshot and closure records are retained. Existing claims must not be cleared or reused.

## Accounting

- Coordinator observation of the complete wrapper invocation: **0.452881334 seconds**. Wrapper module-to-live-output interval: **0.418187084 seconds**.
- The execution tool reports **0.390872541 seconds**, which is a different measurement interval. It must not replace the wrapper observation or be subtracted to infer negative/zero overhead. Observer bootstrap and receipt/output tail are not established by taking a difference between these numbers.
- Charge **one conservative 45-second reservation**. The inner 30-second reservation is contained within it, so this attempt is not charged as 45+30 seconds. Preserve the prior E03/E04 charges separately.
- Final counter: **1,394,196 logical file bytes retained**, zero unsettled reservation, **2,070,754 bytes remaining protection**. An independent size inventory excluding the dedicated counter files matches retained bytes; retained + 8,192-byte counter allowance + remaining protection is **3,473,142 bytes**, below 16 MiB. This is only the failed-initialization footprint; it does not validate the full fixture storage schedule.

## Exact next action

Recover the **runtime dependency**, first identifying a compatible NumPy-equipped interpreter/environment and admitting a minimal dependency preflight. Only after that evidence should a distinct, explicitly authorized recovery attempt/root/lease be considered. Preserve FAULT01 unchanged and do not automatically rerun its consumed paths. This failure supplies no evidence for changing the algorithm or redesigning the supervisor.

This intake read sources and retained artifacts only. It imported no target modules, executed no tests/compiler/diagnostic, changed no environment, and edited no experiment-owned files. All scientific acceptance gates remain unchanged.
