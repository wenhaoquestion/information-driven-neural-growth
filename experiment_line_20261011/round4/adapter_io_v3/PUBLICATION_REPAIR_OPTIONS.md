# Publication repair advisory — not implemented

Basis: `theory_line_20261011/round4/adapter_e04_final_review/JOURNAL_FAILURE_REVIEW.md`. This supplements the held cache proposal; it grants no execution admission.

**Next scoped repair:** revoke newly assigned `_live_stage` on every unsuccessful `begin_stage` exit. Preserve its open durable intent. A STOP-after-assignment regression must reject both same-instance continuation and restart after removing only the fixture STOP.

**Publication needs an explicit contract.** Before commitment, an open durable intent blocks restart. After durable commitment, closed files can establish committed success. An exception between publication and return cannot reliably undo commitment or create a marker on a failing disk. A memory latch or best-effort marker cannot establish “every raised error always blocks restart.” Even a final acknowledgment write has an after-publication/before-return ambiguity.

Recommend durable operation ownership established before work, owned outside call/stage publication. Publish outcomes tentatively; the operation must not clear its own outside record. A separately specified acknowledgment/reconciliation authority may resolve ownership from retained evidence. Unresolved ownership or uncertain acknowledgment blocks restart and requires external reconciliation. Preserve states, charges and errors. This moves the acknowledgment boundary explicitly; it does not eliminate uncertainty or promise progress under disk failure.

Coordinator must adjudicate precommit failure, committed success, ambiguous outcome and reconciliation authority, including acknowledgment failure, before implementation. Without persistent outside ownership—or an explicit commit-based contract change—the universal error-blocking claim is not implementable by a local operation that publishes final success and may subsequently raise. No automatic retry, disk repair or silent contract weakening is proposed.
