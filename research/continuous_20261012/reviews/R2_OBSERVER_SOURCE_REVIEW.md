# R2 observer source review

**Disposition: conditional source pass for one exact invocation.** No source blocker was found in the frozen observer. This review does not issue an execution lease and does not accept an engineering or scientific result. At inspection, CONTROL was active under RESUME03, STOP was absent, and the lease, observer claim, observer receipt and R2 `outside_launch` directory did not exist.

The reviewed observer is `research/continuous_20261012/admissions/R2_FAULT01_observe.py`, **7056 bytes**, SHA-256 **b76d6cbbee76ffecd3424c129cc2e73b8d555405b36c07b16b47a08886df8218**. The frozen R2 wrapper SHA-256 is **4691a4dc05bd08340276d55b489ad1e55a4693ed13aa6970b1540e50a62c8ebb**. Exact proposal, source-freeze, plan and byte-schedule identities are in the paired JSON. Only read/hash operations were performed; no target was imported or executed and no owner file was changed.

## Why the observer is suitable

The observer owns the exact wrapper through its newly created `Popen`. It uses only that object for SIGINT, kill, poll and wait; it does not signal a saved descendant PID. Timing begins before `Popen`. Ordinary observation marks a failure at 43 seconds, sends SIGINT to the owned wrapper, sends kill at 44 seconds if still alive, and ends observation at 45 seconds. Success requires exit 0 **and pipe EOF**, a complete positive JSON acknowledgment, elapsed time within 45 seconds and no recorded failure. Output over 4096 bytes, malformed output, stop, nonzero exit, unknown exit or overrun fails.

The wrapper's final positive acknowledgment is supported by its source checks: actual parent exit/reap 0; the actual parent's owned-worker reap report with exit 0; matching parent outcome and certificate hashes; resource reconciliation; and the wrapper's final deadline check. SIGINT reaching the wrapper's outer try is caught as failure and enters its direct-parent cleanup. Kill before complete closure cannot establish descendant cleanup. The observer correctly leaves independent artifact intake pending and does not infer descendant cleanup from wrapper exit.

A false positive engineering acceptance is therefore avoided **provided the coordinator preserves the distinction between `invocation_pass` and final artifact acceptance**. The observer itself does not re-check all parent/worker evidence. No scientific conclusion follows from these engineering checks.

## Exact conditions before launch

1. Bind the final one-use approved lease to this exact observer, wrapper, source freeze, fault plan, byte schedule and existing independent reviews; use the exact frozen command and an aware expiry covering the full 45-second observation. Recheck active control and absent prior attempt paths. No lease existed when reviewed.
2. Reserve the observer's final receipt before launch: final lease at most **8192 bytes**, claim at most **512 bytes**, script **7056 bytes**, receipt at most **49152 bytes** gives **64912 bytes**, within the **65536-byte** four-file allowance with **624 bytes** spare. The script checks the cap on writes but does not reserve its future receipt at claim time; the final-lease size check closes that specific prospective gap without source edits. An exact equivalent prelaunch sum is acceptable.
3. Grant **16 MiB internal + 64 KiB external = 16,842,752 bytes**, below the prospective **17 MiB** total. Keep the finite internal fixture schedule and protected closure reserve. Additional retained local outputs must be charged separately; a cap is not a promise that closure succeeds.
4. Invoke the observer with bytecode and Python optimization disabled. In particular, do not use `-O`/`-OO` or inherit `PYTHONOPTIMIZE` that removes its prelaunch assertions. This is a controlled launch setting, not a request to modify the frozen observer.
5. Retain the external tool-command exit and measured duration, including observer bootstrap and final receipt publication. The observer's 45-second window measures the entire wrapper invocation; it explicitly excludes its own bootstrap/receipt overhead. Charge actual overrun and do not silently report that overhead as zero.
6. Permit only this one invocation, including failed preflight or failed `Popen`. Preserve claims and partial evidence; no automatic retry, overwrite or reset. A failure before the try block or during final receipt publication can leave no observer receipt. Such an outcome must be recorded from external command evidence and quarantined, rather than inferred to have never launched. Unknown descendant cleanup or an unreaped wrapper requires concrete cleanup evidence before another attempt can be considered.
7. After a candidate success, independently inspect the bound engineering artifacts and current stop/control state. Do not promote a stored receipt or `invocation_pass` alone into engineering completion.

## Scope limits

This is a source review, not a runtime test. The 43/44/45-second stages are enforceable cooperative observation and signaling policy under ordinary execution, not a universal guarantee about scheduler delays, blocked OS operations, process reaping or durable failure receipts. Any observed uncertainty stays a failed/quarantined attempt charged at actual cost. These limits do not require redesigning the general supervisor for this finite engineering test.
