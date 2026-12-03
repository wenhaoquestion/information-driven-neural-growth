# E08 outer observer — STOP05 checkpoint

Task: R04-E08-OUTER-OBSERVER01. Owner: `/root/resume05_orientation_intake`.

**Stopped, incomplete, no execution authority.** The human's immediate pause “可以先停了” is recorded in active `research/continuous_20261012/STOP.json` as STOP05 at 2026-10-18T00:18:56.497410+00:00. CONTROL was read as `stopped`. Queued messages and heartbeats cannot resume this task; a new explicit human resume is required.

Completed before the pause: read current authorization/control/protocol and the frozen v2 `launcher.py`, `observer.py`, `NEXT_BATCH_PLAN.json`, `CLAIM_SCHEMA.json`, and `EXECUTION_DESIGN.md`; exchanged concrete cleanup/census design comments with `/root/e06_execution_audit`. The launcher and observer retain C → G and C → A → W topology, with G's sole-C lifeline and fixed internal cleanup deadline. C's startup, claim write and terminal write need independent outer measurement. The exact C environment must come from the frozen plan because G/A inherit it.

No implementation was written: `research/continuous_20261012/admissions/E08_outer_observe_v1.py` does not exist. No envelope, admission, consumed marker, output directory, process, fake run, NumPy import, target import, test or numerical execution was created. This checkpoint is the task's only written file. All issued read-only helper commands completed; there are no owned live helper sessions or child agents to reap.

The unfinished proposal discussed before STOP was an independent macOS observer with a fixed 135-second absolute interval, a 64-KiB external claim/log/receipt partition, an exclusive external one-use slot, root-issued envelope pins, and only the frozen fake coordinator argv. A tentative timing allocation was TERM C by 122 seconds, KILL C by 124 if necessary, allow G's existing fallback within 134, and reserve the last second for reap/closure. The observer would signal only its own unreaped direct child C, use bounded session/group census, and never claim to reap grandchildren on macOS. Unknown cleanup remains failure. Full final duration minus the validated inner interval must also fit the proposed 15-second overhead; total duration alone is insufficient.

Unresolved design details at the pause include the process-exit notification registration race, preservation of an unreaped C identity anchor, bounded census handling during process exit/fork races, and truthful terminal-write/exit status accounting without claiming an operating-system hard deadline. A fork/stop-before-exec handshake was being considered but was not implemented, reviewed or executed. These are design notes, not an accepted implementation or execution plan.

On an explicitly authorized future resume, first re-read STOP/CONTROL and reconcile root ownership and current frozen hashes; then finish source implementation and obtain root review before any envelope/admission or execution. Earlier F12 and orientation reviews remain unchanged. Both global project gates remain unmet.
