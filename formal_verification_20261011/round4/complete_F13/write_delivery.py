"""Write the scientific/formal handoff only after successful verification and integration."""
import json
from pathlib import Path
W=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text())
fresh=read(W/'runs/fresh01/RECEIPT.json');assert fresh['success'] and fresh['identity_after_passed']
assert read(W/'INTEGRATION_CHECKS.json')['counts']==[233,37,1,195]
runtime=read(W/'RUNTIME_BINDINGS.json')
seconds=fresh.get('elapsed_seconds_including_cleanup',fresh.get('elapsed_seconds'))
(W/'DELIVERY_EN.md').write_text(f'''# F13 delivery: complete original DG3

The unchanged original F09-round4-DG3 is complete under its exact supplied-state domain. Its statement SHA256 remains `8ab5ba6031e6dafb8cf3c52ae016ff934c43734270b437c9ed6d531c55561ee1`. No other original source record changed. The canonical registry now contains **233 originals / 37 complete / 1 checked refutation / 195 unfinished**. DG4 remains pending; both project-wide acceptance gates remain `not_met`.

The proof constructs the full specified state and metadata, proves validity and initial dtype-format representability, derives event8 eligibility at the actual epoch40 deletion slot, and calculates the actual lexicographic raw-norm selector. Its unique selected stable ID changes from0 to1 after the specified row translation. All eight centered contributions remain nonzero. Actual six-class CE reduces to the stated strictly decreasing f, giving I1>I0>0 on the two-row evaluation. The accepted DG2 theorem supplies complete fixed-ID immediate and recovered vector invariance for every admissible common finite fit stream and horizon, using the common full continuation.

This is an exact-real supplied-state result conditional on opportunity admission. Independent source storage remains an explicit bridge premise. No float64 trajectory refinement, executed source validation, reached checkpoint, recovered ordering/sign/magnitude, threshold crossing, gate acceptance or empirical advantage is asserted.

The independent fidelity review covers all eight clauses and a group of76 theorems:68 new authored theorems plus8 genuinely used accepted dependencies. The23 audited definitions receive no theorem credit. The accepted composition is now79 mathematical modules /1373 authored theorem exports; helper counts do not add original completions.

Strict compilation, actual type and definition exports, axiom/dependency inspection and independent complete-source fidelity passed. The sole scoped fresh `VerifySelectorGauge` succeeded in {seconds:.6f} seconds, with both identity guards and terminal process cleanup. The runtime closure contains {runtime['serialized_imported_modules']} imported modules, including {runtime['serialized_project_modules']} project/wrapper modules; {len(runtime['identities'])} file identities and {len(runtime['absent_paths'])} expected absences are bound. This uses the same pinned Lean kernel, not an independent kernel implementation. No full79-module `VerifyAll` replay occurred. Four failed development compiles and all recorded metadata-review failures remain retained.

The semantic tranche adds3 frozen groups /3 paths /59 manuscript lines. Supporting generator code contributes248 lines and the four orientation core documents309 lines. With211 root source-context lines, the conservative total is827/1000. All101 previous source objects remain unchanged; corpus totals are104 groups /150 paths /24355 lines. This adds zero registered originals and zero proof credit. OP1–OP4 require full dependency review and global deduplication; `CAND-F10-uniform-objective-transfer` also remains pending. The next frozen unread boundary is `phase4/publication/finite/manuscript/numerical_table.tex:1–16`, SHA256 `42eeec894969a92dd6b5d1f6dc5fd6304557e31303dc7d492256151cab04fbe8`.

The167-page manuscript and PDF, all75 earlier mathematical sources, all1305 earlier theorem exports and all prior immutable packages remain unchanged. No training, dataset/outcome execution, dependency installation or paper compilation occurred. `FINAL_CLOSURE.json` provides the final cumulative command and retained-storage accounting; old F12 and earlier budgets are preserved separately.

Coordinator action: independently inspect the immutable `DELTA/MANIFEST.json`, `FINAL_CLOSURE.json`, full fidelity, successful fresh receipt, final canonical review and final packaging review. Further work needs its own bounded assignment; do not rerun this package's historical verification scripts.
''')
print('F13 English delivery written from successful receipts')
