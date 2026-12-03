# R3 resource delta: environment-binding recovery

R3 reuses the frozen R2 finite byte derivation for the same **19 test methods, 12 Journal fixtures and 15 mock cases**. All **43 allocation rows**, numerical caps, protected slots and reservation rules remain unchanged. The internal conservative allocation remains **10,205,381 bytes**, with **6,571,835 bytes** below the 16 MiB internal ceiling. No full AST/template sizing pass was repeated.

The only resource-code changes are R2-to-R3 counter/schedule/preflight schema names, the exact protected attempt path `check_runs/R04_E05_R3_FAULT01`, and matching explanatory/error text. The protected allowance remains 2 MiB, with the same 13 slot caps; 1,650,688 bytes are assigned and 446,464 remain protected but unassigned. The ordinary single-write cap remains 256 KiB and the counter old/new allowance remains 8 KiB. `RESOURCE_DELTA.json` binds the exact R2 baseline and R3 source hashes.

## Runtime-binding accounting

`RUNTIME_BINDING.json` is retained **once**, inside the existing initial-package allowance P <= 2 MiB / 64 files. Its recorded interpreter and NumPy metadata derive from the already completed coordinator probe. This work did not repeat that probe, import NumPy, execute a target module, install anything or inspect numerical arrays.

The runtime binding is not copied into `source_snapshot`. That snapshot remains at most 40 `.py`/`.md` files plus `FAULT_PLAN.json`, within the existing 1 MiB S allowance. The original immutable runtime-binding file adds one certificate evidence entry, raising the inherited bound from **381 to 382**, below 440. The physical-file envelope remains **427**, because the binding is already included in the initial 64-file package bound. No runtime output filename or allocation row is added.

The code owner binds the runtime metadata hash through the source freeze, lease, supervisor spec and evidence validation. The byte preflight continues to check the complete package inventory, source-map members and snapshot bytes. A final source/metadata snapshot is saved in `RESOURCE_DELTA.json` after runtime edits are held; this is not a call to the target preflight function and not an execution admission. Final packaging must recheck the same caps after manifests and reviews are added.

One prose correction changes the fixture-source description from “26-byte” to “27-byte.” The inherited row already allocates 27 bytes per source and 324 bytes for twelve sources; no arithmetic changes.

## Internal and external ceilings

The internal aggregate ceiling remains **16,777,216 bytes**. The separately bounded coordinator observer files have a **65,536-byte** ceiling inside the accepted **17,825,792-byte** overall allowance. Even both ceilings together are only **16,842,752 bytes**, leaving **983,040 bytes** of unassigned overall headroom. That headroom is not authorization for extra outputs or attempts.

The prospective reservation remains **45 seconds total containing the 30-second inner window**. These are nested windows, not 75 seconds. The exact environment binding repairs initialization; it does not establish that the fault suite will finish, that every fault case passes, or that a scientific pipeline is admitted.

## Preserved failure and cost evidence

R2 failed during dependency import before any test method: 19 methods were discovered, **zero executed**, and no Journal fixture or mock case started. The independent source is `research/continuous_20261012/reviews/R2_FAULT01_FAILURE_INTAKE.json`; the closure ledger is `R2_FAULT01_RESOURCE_CLOSURE.json`. All R2 sources, claims, retained failures, runtime outputs and consumed attempt identity remain untouched.

| Existing activity | Reserved/charged seconds | Separately recorded observations |
|---|---:|---|
| Failed R2 fault attempt | **45** | Full-invocation observation 0.4528813340002671; tool report 0.390872541. The inner 30 is contained and is not added again. |
| Coordinator dependency probe | **10** | Import/metadata timer 0.13815958402119577; tool report 0.129463708. These are distinct observations and are neither subtracted nor added as separate reservations. |

Thus these two existing reservations remain **55 seconds** in separate entries; neither is reclaimed for R3. Historical E03 **577.320322292071 seconds** and E04 **82.65840783398016 seconds** remain unchanged. R3 source preparation, hashing, review and tool overhead are unknown, not zero. This source-only subtask runs no diagnostic and claims no new measured runtime success.

The reused sizing baseline is `experiment_line_20261011/round4/adapter_io_v3_r2/resource/BYTE_SCHEDULE.json` (SHA-256 `b98e095cf3a1edce430904357969f18679a0c6409235f4cc42654e2f15d37f30`), with its unchanged proof and enforcement review in that directory. R3's JSON references these artifacts in place; it does not duplicate old histories, reviews, outside outputs or failed runs.

Final R3 runtime/source review, exact packaging inventory, source freeze and a distinct coordinator lease remain required before another execution. No algorithm, outcome criterion, fixture semantics, diagnostics pattern or scientific acceptance boundary changes in this resource delta.
