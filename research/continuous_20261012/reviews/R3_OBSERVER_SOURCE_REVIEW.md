# R3 observer source review

**Pass the narrow source delta, retaining the existing prelaunch conditions. No new observer source blocker was found.** This is not an execution lease or an engineering/scientific result. CONTROL is active, STOP is absent, and no R3 lease, claim, receipt or `outside_launch` existed at inspection.

Reviewed `R3_FAULT01_observe.py`: **7063 bytes**, SHA-256 **d17db55d5b288b366d8198fc94854623c6535a325dc4ba8b13a4aea79c8877c5**. The accepted R2 observer and both prior review hashes remain unchanged. The paired JSON binds all examined files.

The full diff contains exactly the stated R2→R3 names/root, the absolute project `.venv/bin/python` child command and explicit child `PYTHONOPTIMIZE='0'`. The command and child environment overrides match the R3 proposal, SHA **f9947b0d12a2e5b7295ab9280d77acbc83c992ab35b4ebdd0326bc6658feabab**. Wrapper, source freeze, fault plan and byte-schedule hashes also match that proposal. The wrapper's outer observation/final-acknowledgment body is unchanged after its role-variable R2→R3 rename; full R3 runtime/source/resource acceptance remains with the other independent reviews.

The earlier observer findings therefore carry forward: direct owned `Popen` signaling/reaping; timing before launch through actual wrapper exit and EOF; failure at43, kill at44, observation cutoff45 seconds under ordinary execution; at most4096 retained stdout/stderr bytes; and no invocation success without exit0, EOF, complete positive acknowledgment, elapsed≤45 and no recorded failure. Stop, overflow, unknown cleanup, failed launch/publication, nonzero exit or overrun remains failure/quarantine. `invocation_pass` still requires independent artifact intake and never establishes descendant cleanup merely from wrapper disappearance.

Before the single R3 launch, retain these concrete conditions:

1. Complete source/resource/observer acceptance, final census and idle/STOP/control checks, then create a fresh exact R3 lease. The consumed R2 attempt is not retried or reset.
2. Keep final lease≤8192 bytes and claim≤512 bytes, or prove the equivalent exact sum before launch: **7063 +8192 +512 +49152 =64919≤65536 bytes**, leaving617 bytes. The script caps each write but does not itself reserve the future final receipt at claim time.
3. Keep **16 MiB internal +64 KiB external =16,842,752≤17,825,792 bytes**. Preserve prior costs/evidence; any additional retained local output needs applicable accounting.
4. Launch the observer itself with bytecode and Python optimization disabled. Its new child `PYTHONOPTIMIZE=0` protects wrapper assertions; it cannot restore assertions removed when the observer itself started under optimization.
5. Retain external command duration/exit and charge observer bootstrap and final publication overhead separately. Missing receipts and uncertain cleanup cannot be called no-launch or success. No automatic retry or overwrite follows any attempted invocation, including failed preflight/Popen.
6. Independently inspect the bound engineering artifacts and latest STOP/control after candidate invocation success. No scientific acceptance follows.

No compiler, target import, runtime probe, test, script or owner-code edit, execution or lease creation was performed. The unchanged43/44/45-second policy does not claim a universal OS or durable-publication guarantee; no new framework requirement is introduced.
