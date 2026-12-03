# TRACE01 resource intake — resumed source-only closure

**Verdict: source-only resource review passes for the frozen, one-use engineering pair. No substantive resource blocker found. This report grants no execution, claims no runtime success, and adds no acceptance criterion.** STOP04 interrupted the earlier review before report publication; RESUME04 explicitly resumed this narrow review. CONTROL is active and STOP is absent at closure. Both global scientific/full-verification gates remain unmet.

The reviewed package is `experiment_line_20261011/round4/adapter_trace_v1`, manifest SHA256 `399b88014dc1dd684510d91725bb6aea7573454c5a4a5ed712229dc37bda25c9`. All 36 manifest members still match their frozen sizes/hashes. All 21 source-freeze members match (406,288 bytes; 411,236 with plan); the delivered package remains 39 files / 516,575 bytes. Resume work only rechecked identity and narrow resource arithmetic, retaining the prior source reading.

## Finite byte accounting

| Item | Independently checked result |
|---|---:|
| 34 immutable allocation row products and sum | 13,100,862 bytes |
| Increment over full 2 MiB initial-package allowance | 11,003,710 bytes |
| Internal 16 MiB headroom | 3,676,354 bytes |
| 13 protected slots / full protection | 1,650,688 / 2,097,152 bytes |
| External allocations / 1 MiB cap | 868,352 / 1,048,576 bytes |
| Internal cap + allocated external / 17 MiB cap | 17,645,568 / 17,825,792 bytes |
| Certificate map: 440 × (1024 + 70) + 32768 | 514,128 bytes < 1 MiB |
| Compact inventory: 450 × (1024 + 70) + 16384 | 508,684 bytes < 589,824-byte slot |

The original, more generous inventory-row formula also fits: 450 × 1280 + 4096 = 580,096 bytes. The source forecast includes the initial package (at most 64 files / 2 MiB), source snapshot (at most 40 selected sources plus plan / 1 MiB), exact two fixtures, 450 physical-file envelope, 440-entry evidence map, protected certificate/outcome records, console caps, two ordinary temporary payloads, failed reservations, failure-path surplus, and counter old/new storage. It does not silently count the initial package or certificate as zero. The 34 rows are fixed through the schedule SHA bound by source freeze and exact lease; preflight arithmetic alone is not the source of immutability.

`finite_bytes.py:143–228` bounds sources/paths and the exact two 32-call fixture identities, and rejects initial inventory overflow. Outside, parent, and worker preflight each require current physical bytes plus the **entire** increment to fit 16 MiB; already-created outputs are deliberately counted again. Persistent retained + reserved + remaining protection + counter allowance must fit independently. `io_bounds.py:294–378` retains failed/unsettled reservations and transfers protected allocations without refund; the counter allowance covers old/new bounded counter bytes, and an unresolved counter temporary prevents repeated publication. `attempts.py:769–778` enforces the 440-entry map, metadata envelope and 1 MiB certificate before publication; `evidence.py:70–113` applies the tighter encoded-path bound. This is finite logical retained-byte accounting, not an APFS-block, RSS or universal OS-availability guarantee.

The external 1 MiB explicitly includes observer source/lease/claim/receipt (64 KiB together), tool result (16 KiB), inventory (576 KiB), shared intake reports (128 KiB), and closure (64 KiB). These two reports fit that shared reporting slot but do not consume it exclusively. Final actual retention is still the already-specified coordinator closure obligation. The delivery addendum's selected cumulative E05 census sums to 6,029,268 bytes at its stated cutoff; the current TRACE package census was independently rechecked. Historical costs and failed reservations remain carried forward; this review does not reset that accounting or reinterpret the historical census as a fresh whole-project census.

## Exact traces and fresh-byte work

`tests/test_tracebench_v3.py:24–42,103–138,159–270` fixes 18 arrays and 1,792 raw array bytes per state, two 32-call traces, and one fail-fast test. The unchanged trace retains 18 objects / 1,792 raw bytes; all_new retains 594 objects / 59,136 raw bytes. Together these are 612 objects / 60,928 raw pack bytes and 1,224 open/close log lines, as allocated. State/value metadata aliases do not duplicate pooled payload bytes.

Retained bytes are **not** cumulative fresh read/hash work. The guard formula in `io_bounds.py:451–466` gives 558 unchanged and 9,486 all_new entry-guard object hash visits. Adding the two new-object tail checks yields the frozen after-call expectations 594 and 10,674; the two explicit full guards add 36 and 1,188 visits respectively. Stage/completion, restored-state checks, and independent parent audit add further charged work. Consequently the schema-walk improvement target does not establish constant total I/O, a wall-time speedup, or a scalable all_new cost bound. The proposal keeps those costs within the actual timed invocation and retains counters; it does not delete the quadratic retained-history term. Final byte equality and both complete trace outcomes are required; a first-trace-only report cannot pass the pair.

## Time, lifecycle and one use

The prospective 90-second outside invocation contains the 75-second inner allowance: 62 ordinary-work seconds + 2 TERM + 1 reap + 10 finalization. Two original 25-second Journal deadlines leave 12 ordinary-work seconds for setup/reporting. `run_checks.py:175–317` and `launch_envelope.py:245–261,562–711` bound parent/worker cleanup and preserve actual exit/reap evidence. The outer schedule leaves parent reap by relative 86 seconds, followed by observer interrupt/kill/final observation at 88/89/90. These are stop/charging deadlines, not a theorem that OS scheduling or filesystem calls must finish successfully.

The new `admissions/TRACE01_observe.py` (SHA256 `77a0da5ab6dbff266d2d3a4eeca70eb2cc9027c714618ecf2307dbc0eea3a24f`) is the minimal predecessor reuse: task/root/lease/claim/receipt identifiers and 60→90 / 58→88 / 59→89 deadlines changed; bounded output, write-once claim/receipt, exact command, self-hash, expiry and one-attempt checks remain. Source comparison found no added framework. It requires actual wrapper exit/reap and positive final acknowledgment, records overrun/unknown failures, charges at least 90 seconds, and explicitly does not infer descendant cleanup from wrapper exit. Worker and parent closure must come from their own retained ownership/exit evidence. Observer bootstrap and final receipt retention lie outside its internal wrapper timer; the enclosing command observation and final accounting must retain those costs as already stated in the observation scope. Do not label that overhead zero or claim its internal timer alone proves an all-inclusive wall-clock bound.

A consumed claim, partial pair, timeout, unknown cleanup, failed publication or failed mechanism target cannot become a retry or success. The exact lease and independent lifecycle/trace-matrix intake remain the existing admission process; this resource report does not issue a lease. `launch_envelope.py:704,708` still says “60 seconds” in two diagnostic strings, but the executed comparison uses the 90-second constant: nonblocking stale wording, not a different cutoff.

## Boundaries

No target module, NumPy, model, dataset, test, trace or compiler was imported/run. Only standard-library source/hash/scalar checks were used. No owned package, protocol, threshold, seed, arm or external observer was changed. Full lifecycle and trace semantic reviews are separate; this review does not replace them. No additional condition, general framework, or new hold is proposed. The accompanying JSON binds exact reviewed sources and coordinator arithmetic evidence.
