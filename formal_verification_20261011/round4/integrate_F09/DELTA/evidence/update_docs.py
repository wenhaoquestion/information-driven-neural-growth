from pathlib import Path
B=Path.cwd()/'formal_verification_20261011'
p=B/'technical/ASSURANCE.md';s=p.read_text()
anchor='## Evidence and reproducibility'
section='''## Current accepted composition (15 October 2026)

The live registry has **233 source records:33 complete originals,1 checked refutation,199 unfinished**. The original229-record set now has33 complete,1 refuted and195 unfinished; four DG source records were added with zero proof credit. DG4 is an elementary component identity, not another completed original. The accepted scoped union is **65 modules/1113 theorem declarations**. The29 audited B3 definitions are not counted as theorem declarations. The semantic denominator remains incomplete and both global gates remain unmet.

`kernel_replay.json` now records a composition, not one new full-union execution: accepted F06 covers61 modules/1025 declarations with its successful full-scope fresh replay; F07 supplies the unchanged strict65-module/1113-declaration type, axiom and dependency union; accepted F08 ENV03 supplies successful fresh `VerifyBirthWitness` replay over its23 project/wrapper sources and imports. B3 closes through exactly97 declarations (88 new and9 inherited). Its original statement digest remains `5d48bff68e4a1370937a8e144c80a2e791317bfcd8aa116dfc2caf4166db5276`.

There is no successful fresh65-module `VerifyAll` claim. The active F06 wrappers and all mathematical Lean sources remain unchanged. The two F07 timeouts and both F08 environment failures remain in immutable referenced packages. F08's865.3671103311353seconds are preserved separately from the new F09 integration budget. F09 performed metadata and paper work only, with no theorem build or replay.

The DG records retain independent exact-real arrays, matched arbitrary Adam moments and coordinate ages, common prescribed finite batches, the literal int64 horizon, fixed stable-ID physical deletion and the common full continuation. Their manual mathematical acceptance and paper inclusion confer no completed formal-proof credit. No float64, reachable epoch40, recovered ordering/sign/magnitude, threshold, complete-controller or superiority result is inferred.

'''
s=s.replace(anchor,section+anchor)
s=s.replace('`../scripts/replay_kernel.py` invokes `lake env leanchecker --fresh VerifyAll`. Its receipt is `kernel_replay.json`, with an exact source hash map and exit code.', '`../scripts/replay_kernel.py` historically invokes `lake env leanchecker --fresh VerifyAll`. Exact historical receipts remain in the referenced checkpoints; the current `kernel_replay.json` is the accepted composition described above, not a single execution receipt.')
s=s.replace("- Orthogonal newborn-block O2 covers actual Hessian norm and Taylor remainder with fixed old logits and fixed output directions, including the sharp tanh constant. It does not close O3's complete initialized finite-step witness or B2's arbitrary-output rank-one Hessian statement. B1's SGD spectral maximizer and B3's full original witness remain separate unfinished records in this scope.","- Orthogonal newborn-block O2 covers the actual Hessian norm and Taylor remainder with fixed old logits and fixed output directions. B1 and B2 were accepted in F06; B3 is now accepted through the exact composition above. O3's complete initialized finite-step witness remains unfinished, as do the separately registered DG source claims.")
p.write_text(s)
p=B/'README_ZH.md';p.write_text('''# Research paper and partial formal proof archive

The project is not fully formally verified. Current accounting is **233 registered source records:33 complete originals,1 checked refutation and199 unfinished**. The four newly registered deletion-translation results remain source-only. The project-wide semantic denominator is incomplete; both global acceptance gates remain unmet.

- [Unified research paper](output/unified_research_paper.pdf) and [editable standalone LaTeX](manuscript/unified_research_paper.tex).
- [Coverage dashboard](audit/DASHBOARD.md), [full registry](audit/CLAIM_REGISTRY.md) and [unfinished IDs](audit/UNFINISHED_IDS.txt).
- [Current assurance and limits](technical/ASSURANCE.md), [composed replay evidence](technical/kernel_replay.json), and [actual declaration exports](technical/verified_declarations.json).
- [F09 integration checkpoint](round4/integrate_F09/DELTA/MANIFEST.json), [paper checks](paper_support/final_checks.json), and [reproduction notes](REPRODUCE.md).

The accepted scope is65 mathematical modules and1113 scoped theorem declarations. Exactly one original,B3, was promoted in this integration using prior accepted strict evidence and successful fresh scoped replay. Its complete group contains97 declarations, including9 inherited bridges. Declaration counts and source-record counts are different quantities.

The evidence is compositional: F06's accepted61-module/1025-declaration scope, F07's strict65/1113 union, and F08 ENV03's successful fresh `VerifyBirthWitness` replay. This is same-kernel replay, not an independently implemented checker or a successful fresh65-module `VerifyAll` run. Active import wrappers and mathematical Lean source files were not changed. Earlier timeouts, environment failures, costs and frozen packages remain preserved.

The conventional English manuscript contains research arguments and empirical evidence. Its new deletion-selector limitation concerns supplied exact-real states with matched optimizer memory and fixed deletion/recovery branches. It establishes no reachable epoch40 checkpoint, floating-point equality, recovered contribution sign/ranking/magnitude, practical threshold, whole-controller invariance, centered-norm recommendation or performance advantage. Existing experiments, inconclusive comparisons and negative branches remain unchanged.

Paper compilation and rendered-page inspection are document checks, not mathematical proof. See the current hash-bound paper checks for page count and inspected pages. No model/data/holdout reads, training, dependency installation, theorem build or new replay were performed in F09.

Next proposed work is the full original O3 witness and a separately bounded review of the next unprocessed semantic source segment. The exact path, span and hash are in the F09 continuation proposal. Neither is reported as completed here.
''')
p=B/'REPRODUCE.md';p.write_text('''# Reproduce and inspect the current delivery

The current proof assurance is a composition recorded in `technical/kernel_replay.json`. Its hash-bound references identify accepted F06 replay, F07 strict union and type/axiom/dependency exports, the complete B3 fidelity review, and successful F08 ENV03 fresh `VerifyBirthWitness` replay. Preserve the historical failed full-union attempts and environment failures. The65-module/1113-declaration accepted scope must not be described as a new full65-module fresh `VerifyAll` success. The active import wrappers remain the F06 versions.

The immutable compact checkpoint is `round4/integrate_F09/DELTA/MANIFEST.json`. It binds compressed canonical snapshots and exact external evidence references. Canonical files can be compared with their uncompressed hashes; archived snapshot bytes can be recovered with standard gzip. No recursive copy of older packages is required. The registry has233 source records,33 completed originals,1 checked refutation and199 unfinished records. The semantic denominator is not complete.

The task-local Lean4.34.1 ARM64 toolchain, pinned mathlib and dependency provenance remain described in `technical/ASSURANCE.md`. Reading retained logs does not require rebuilding dependencies or launching another theorem check. A deliberate future rerun needs an explicit frozen scope and resource allowance; general build scripts can regenerate wrappers and are not part of this integration procedure.

The paper is the standalone `manuscript/unified_research_paper.tex`, with an inline bibliography. Open it in the Codex LaTeX editor for editable preview. For a local export using the already installed compiler:

```sh
pdflatex -interaction=nonstopmode -halt-on-error -output-directory=output manuscript/unified_research_paper.tex
pdflatex -interaction=nonstopmode -halt-on-error -output-directory=output manuscript/unified_research_paper.tex
```

The output is `output/unified_research_paper.pdf`; `paper_support/final_checks.json` binds source and PDF hashes and the sampled visual review. PDF bytes may vary with metadata on recompilation. Compilation is not proof. Do not rerun `paper_support/assemble.py` for normal manuscript edits: it rebuilds from older recorded inputs and can discard later standalone-source changes. Do not rerun historical experiments to reproduce this document.
''')
p=B/'audit/SCOPE_AND_DENOMINATOR.md';s=p.read_text();s=s.replace('## Frozen referenced textual sources','## Historical initial frozen referenced textual sources');s=s.replace('`frozen_source_fidelity_check.json` separately verifies that every one of the four completed source records','At the initial checkpoint, `frozen_source_fidelity_check.json` separately verified that each of its four completed source records');s += '''
## Current F09 delta

The live registry contains233 source records,33 complete original statements,1 checked refutation and199 unfinished records. Among the prior229 records, the sole new completion is B3, reducing unfinished196 to195. DG1-DG4 add four pending source records and no proof completions; DG4 is explicitly an algebraic component. The accepted scoped declaration union is1113 across65 modules. The composed assurance is bound in `../technical/kernel_replay.json` and the F09 compact checkpoint.

The historical whole-file review remains87 distinct byte groups,131 path copies and22682 lines. F09 separately read the complete DG proof note and source interface and registered their four statements; this does not imply that the rest of the package, program semantics or corpus is fully adjudicated. The next concrete unprocessed source segment is bound in `../round4/integrate_F09/NEXT_TASKS.json`. Historical discovery and frozen-copy counts above retain their original cutoff and are not replaced by a claim of whole-project completeness.
''';p.write_text(s)
print('Updated current delivery, assurance, scope and reproduction entry points.')
