# E16 trusted command lease delta

Only v3/command_lease.py changed. The existing shared v2 phase gate, two slots and old wrapper remain intact. Stage1 commands continue to use v2. No new wrapper execution, test, project import, data or target occurred.

The wrapper adds an inline stdlib bounded reader and strict JSON parser: CONTROL2MiB, phase/record64KiB, grant16KiB, spec128KiB, receipt32KiB, entry sources2MiB. A pre-stat cap and cap+1 read prevent unbounded allocation; post-stat/length checks detect growth. Original primary read exceptions survive secondary close errors.

Exact E16 task/slot/paths/command/source consistency is checked only after the durable target phase is entered. Failure therefore leaves the original slot entered with no retry, even if outer CLAIM was never created. This wrapper does not grant formal or entry approval. Its starting interpreter/CLI/script remain the cooperative trusted-entry assumption.

All original times remain:895outer,840scientific work,40outer cleanup,15receipt. Wrapper stops work at893 and retains its original absolute895cleanup deadline. The existing cleanup_child function is AST-identical. A pre-work counter admits at most262144loop bodies. Overflow retains the rejected attempt/unknown residual and still invokes independent cleanup; it cannot yield successful session clearance.

The retained lease generation is reread and compared exactly; its hash and the fixed outer receipt bind grant, original slot, lease ID/start, actual outer PID, direct child reap and session-clearance evidence. No full hash was deduplicated.

The JSON records exact finite counts: P+13bounded reads, P+9JSON parses; at most6publications/12fsyncs, each<=64KiB. Read/growth sentinel bytes, signal/wait counts, failure-prefix and native boundaries are separately stated. Publication errors retain temporary/phase evidence and may prevent a complete failure dump; no automatic retry. A caught post-spawn publication failure can leave one temporary, and a later terminal failure can leave a second;2destinations+2temps yield262144B peak at64KiB each. This corrects the initial one-temp documentation estimate without executing code.

Seven canonical v2 lease commands, conservative14additional seconds. Combined E16 agent charge32seconds including prior guard18. The initial unexecuted editing draft used a mistaken timing interpretation; it was corrected before AST checking or execution to895/840/40/15. This is source-only work and creates no target admission.
