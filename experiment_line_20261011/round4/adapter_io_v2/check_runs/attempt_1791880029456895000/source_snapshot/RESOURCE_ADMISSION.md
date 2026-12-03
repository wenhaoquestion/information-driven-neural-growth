# R04-E04 initial resource admission

This admission is written before any E04 diagnostic execution. The task is the
versioned storage and strict-validation repair in `HB08-C-E02`. It authorizes
synthetic journal/state/fault checks only. No real-data fitting, official-test
decoding, learner benchmark, full 120-epoch pipeline, or neuron-utility cohort is
included.

The new measured diagnostic allowance is **120 seconds cumulatively**, one
active batch, at most two compute threads (the launcher sets numerical-library
thread counts to one). All attempts, including failed or hard-terminated
attempts, remain retained. The earlier E03 diagnostic subtotal
**577.320322292071 seconds** is separately preserved and is neither reset nor
charged against this new allowance. Source review, implementation, packaging,
and orchestration overhead outside the measured launch interval is unknown,
not zero.

The aggregate new-directory ceiling is **134,217,728 bytes (128 MiB)**. This
includes source snapshots, all attempt roots, immutable pool bytes, metadata,
console output, receipts, and simultaneous old-target/temporary bytes. A shared
exclusive counter reserves each cooperating write before it begins; incomplete
writes retain their full reservation until explicit reconciliation. A bounded
allowance covers the counter's own atomic metadata replacement. Final physical
inventory is reported separately from conservative outstanding reservations.
All test-generated files must be beneath `ADAPTER_TEST_OUTPUT`; direct fault
writes must use the aggregate writer or preserve length. This cooperative
contract does not claim protection from an unrelated hostile filesystem writer.

Before source traversal, `check_runs` and bytecode directories are pruned at
directory descent. The launcher reserves SIGTERM grace, SIGKILL/reap, and receipt
headroom inside the admitted interval. A termination request is distinguished
from an observed graceful exit or durable partial-state dump. No automatic
retry occurs; unresolved attempts consume their full reserved duration.

The predeclared I/O traces are the Cartesian product of lengths **32 and 128**
and state changes **unchanged**, **one array changed**, and **all arrays new**.
The geometry is `d=5, h=4, c=6`, with all parameter, optimizer, age, ID, birth,
step, and next-ID values represented. Callbacks modify synthetic values only;
they do not invoke learner, optimizer, forward, or model-quality functions.
Trace costs are counters and retained byte sizes. The old journal comparison
is a bounded source model, never a rerun of its known slow pipeline. These six
traces are engineering diagnostics, not a search over scientific parameters.

Before the single leased batch, the final source must also provide the new byte
format, crash order, changed strict-boundary note, enforced quotas, and focused
fault/equality checks. The root grants the execution lease after these are
reviewable. This file alone does not grant that lease. Future 12-fit/8-utility
envelopes are conditional source bounds and do not grant real-data execution,
16 GiB storage, a 300-second fit, or a complete pipeline claim.
