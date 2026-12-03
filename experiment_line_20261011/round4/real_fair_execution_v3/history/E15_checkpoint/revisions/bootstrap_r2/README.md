# E15 bootstrap r2 source repair

This implements F21 LC01, LC02 and LC04 without issuing execution approval. The six original owned source files are retained under `before/`; exact diffs and final hashes are retained beside this note. `verified_imports.py` is unchanged.

Copy the exact function in `ENTRY_STUB.py.txt` into numeric and audit CLI scripts. Call `bootstrap_runtime(admission_path, admission_sha256)` before any project imports, then perform `rc.load_admission(...)`. N receives the admission path and hash as two explicit CLI arguments. The returned runtime loads the reviewed dependency manifest through the already installed guard; numeric dependency activation remains the numeric entry owner’s responsibility.

The direct CLI script, interpreter/stdlib and canonical lease have an explicit cooperative immutable-startup assumption. A later reread is only a consistency check, never proof of what Python initially executed. Subsequent project modules, including the guard itself, execute their exact authenticated readback bytes. The bootstrap checks cached module provenance and prevents replacing its guard through a second filesystem loader.

All process waits consume the original absolute deadline. Exceptional child cleanup is attempted with bounded TERM/KILL/reap; unavailable handles, unreaped children and missing descendant-clearance evidence remain unknown/failure. This does not guarantee kernel scheduling, fsync latency, hostile-process isolation or global thread counts. No scientific, slot, phase or authorization logic is relaxed.

One AST diagnostic check failed on an overlooked `str(exc)` control branch. The failure is charged and retained in the implementation record; the corrected sources pass the repeated AST-only scan. No project/NumPy imports, fixtures, data, tests, process probes or targets were executed.
