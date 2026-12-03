# Finite-Adam deletion decisions — reproduction and artifact map

Completed second theory milestone, 2026-10-11. Outcome: valid real-arithmetic envelope with no useful rejection, failed cheap train-then-delete hard screen, and an explicit initialized-Adam-state obstruction. Start with `DECISION_ZH.md`, `CLAIMS.md` or the seven-page English note.

- `manuscript/finite_adam_deletion.tex`: standalone source, opened and compiled in the native editor.
- `output/pdf/finite_adam_deletion.pdf`: exported note including proofs, results, figure and primary citations.
- `PROTOCOL.md`: frozen before primary outcomes; SHA recorded in results.
- `code/finite_refit_diagnostic.py`: actual checkpoint comparison and interval implementation.
- `code/reference_adaptive.py`: immutable copy of inspected learner.
- `results/finite_refit_rows.csv`, `finite_refit_summary.json`: 555 checkpoint rows /111 endpoint candidates and input/source hashes.
- `code/summarize_diagnostic.py`: descriptive one-epoch supplement, concrete failure witnesses and complete declared scientific-work audit.
- `results/supplemental_diagnostics.json`, `cost_audit.json`: post-hoc supplement and cost model, explicitly separate from frozen primary findings.
- `research/ADAM_STATE_OBSTRUCTION.md`, `check_adam_state_obstruction.py`, `adam_state_obstruction_results.json`: initialized-state proof, executable reference-code checks and all42-step traces.
- `research/PRIOR_ART.md`: targeted primary-source comparisons and inspection boundaries.
- `review/INDEPENDENT_REVIEW.md`, `review/RESOLUTION.md`: independent attacks and dispositions.
- `review/check_independent_review.py`, `review/independent_check_results.json`: reproducible randomized bound/loss checks, summary reconciliation and floating tie witness.
- `results/QA.json`: final build, preservation and hash record.

## Run

Use the existing project environment, without installations. From the project root:

```sh
.venv/bin/python theory_line_20261011/round2/code/finite_refit_diagnostic.py
.venv/bin/python theory_line_20261011/round2/code/summarize_diagnostic.py
.venv/bin/python theory_line_20261011/round2/research/check_adam_state_obstruction.py
.venv/bin/python theory_line_20261011/round2/review/check_independent_review.py
```

The first two write only `round2/results/`. The third writes only `round2/research/adam_state_obstruction_results.json`; the independent-review command writes only its own review JSON. Re-running replaces those derived outputs; preserve copies first if comparing timing-containing JSON or CSV byte hashes. Scientific quantities should agree; wall-clock time, RSS and time-bearing file hashes can vary. Existing first-milestone artifacts and experiment data/code are not rewritten.

The main script fixes common epochs60/61, lr.003 and42 Adam steps; it reads only `optdigits.tra`, split IDs and the four original development state files listed by hash in the summary. It does not import the benchmark runner or open the official test file. The obstruction script uses synthetic data only and asserts its reference learner still matches the inspected experimental source. NumPy/SciPy versions and hardware follow the existing environment (Python3.12.14, NumPy2.3.5, SciPy1.18.1; M1 Pro CPU). Environment thread variables in the main diagnostic are set to1 before numerical imports.

The supplemental21-update forecast and deletion-only top-rank counts were added after reading the experiment line's round2 request; they are descriptive, not a preregistered benchmark or tuning basis. All main42-update outcomes and thresholds remain unchanged. No one-epoch theorem is claimed.

## Math and cost conventions

Candidate difference is deletion CE minus continuation CE on the reused structure split. Competitiveness with continuation in real arithmetic is Δ≤min(.002,.001q); lower-bound safe rejection is strictly `>`. Wider candidate competitions are not solved. Floating score ties differ in contrived boundary cases, but current margins are many orders above roundoff.

All interval correctness claims are real-arithmetic. Float containment assertions are tests, not directed-rounding guarantees. The synthetic state pair is a valid initialized optimizer-state experiment, not proven reachable through CE-network training. Its observation-only obstruction allows abstention and conservative intervals.

`cost_audit.json` supplements the initial kernel ledger, charging ranking, candidate/continuation fitting, all checkpoint forwards and bounds, state copies and validation arithmetic under declared operation proxies. It does not count literal CPU/GPU FLOPs. Python/I/O overhead is represented by whole-run elapsed time. Original branch timers include some intermediate diagnostics and are not comparable to isolated screen timers as end-to-end speedups. The exhaustive research run does not save candidate work.

## PDF

Open the `.tex` in Codex for the built-in editor/preview; compilation has been checked there. For standalone export, a local TeX installation was already available and was run twice; no packages or runtime were installed. The source embeds its figure coordinates and bibliography, so no external figure/data files are needed by the native compiler.
