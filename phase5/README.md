# Phase V research and evidence package

**Scientific status: substantive research executed; the requested substantial external originality is not established.** This package contains complete scoped proofs, actual learned directions and adaptive widths, primary-source reductions, raw evidence and adverse results. It is a research report for scrutiny, not a submission-ready claim of a new general learning principle.

Start with `output/pdf/retained_moments_and_discovered_directions.pdf`, `CHINESE_EXPLANATION.md`, `NOVELTY_MATRIX.md`, and `reviews/research_verdict.md`. The full English source is `manuscript/main.tex`. A convenient compact archive is `output/manuscript_code_and_reviews.zip`; large raw datasets remain in the documented workspace directories and are deliberately not duplicated into this archive. Earlier project artifacts were preserved; `baseline_manifest.json` records 1,087 preexisting files.

## Actual results

- Proved the difference between subtracting a current model from a stored population-inverse moment and computing empirical residual correlations. Derived an exact Gaussian variance, fresh-batch contraction, strict-threshold width/risk inequality, and a harmful-birth counterexample at an exact noiseless fit. Each theorem has complete proofs and explicit dependencies; the algorithmic principles reduce to known matrix optimization/statistics.
- Executed 128 estimator datasets and independently reconstructed all 1,024 stages. Ordinary lifted least squares is the strongest small-problem control; the fresh-residual advantage over raw moments is not a new statistical principle.
- Executed 336 trained neural trajectories, with 1,440 same-checkpoint refits. Better proposed-direction alignment did not establish better risk after training. The attractive historical-moment attribution fails a competent random-growth control.
- Executed 240 further fresh-seed trajectories with genuine grow/continue/hold decisions. Mean learned widths track useful rank, but the gate is heuristic, rejected branches are expensive, and fixed-capacity online training remains competitive or better.
- Responded to the independent review's minibatch-boundary confound with 192 further trajectories on fresh seeds. The random replay arms now have identical minibatch sizes, example accesses and optimizer-update counts. None of the 16 targeted final-risk contrasts excludes zero; no historical-moment advantage is established. This is a separate frozen study, not an overwrite. Total: 768 trained trajectories and 5,376 events, plus the 1,440 diagnostic branches.
- Proved the nonlinear stress task's exact quadratic-family approximation floor. More quadratic neurons cannot remove it. Post-hoc exact evaluations are separate from the frozen Monte Carlo outcomes.
- Identified a precise missing-assumption counterexample to a literal current external spectral theorem. This is a source caveat, not the central learner contribution.

## Minimal verification

From the original workspace root:

```sh
.venv/bin/python phase5/code/verify.py
```

This read-only check validates all prior-file hashes, protocol freezes, run/data/access hashes, inventories and the saved independent audits' error fields. It does not substitute for proof checking or numerical replay. The executed output is `qa/integrity_check.json`.

For an independent reconstruction of the estimator results:

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 .venv/bin/python phase5/reviews/audit_moment_math.py
```

The heavier neural audit scripts are `reviews/audit_empirical.py --replay`, `reviews/audit_adaptive_empirical.py` and `reviews/audit_fullbatch.py` (run each with the same Python interpreter); see `reviews/empirical_review.md`. They preserve evidence and write independent audit outputs. The main audit includes an exact full seed replay and future-input intervention; the adaptive audit reconstructs every validation decision and perturbs validation labels to test isolation.

## Re-execute and regenerate

See `experiments/README.md` for frozen neural study commands, protocols, inputs, outputs and resource definitions. Reruns use **new destinations**; never overwrite recorded evidence.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 .venv/bin/python phase5/code/moment_diagnostics.py --output phase5/results/moments_replay --reps 64
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/private/tmp/phase5_mpl .venv/bin/python phase5/code/plot_moments.py
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/private/tmp/phase5_mpl .venv/bin/python phase5/code/summarize_quadratic.py
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/private/tmp/phase5_mpl .venv/bin/python phase5/code/summarize_adaptive.py
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/private/tmp/phase5_mpl .venv/bin/python phase5/code/summarize_fullbatch.py
.venv/bin/python phase5/code/nonlinear_projection.py
latexmk -cd -pdf -interaction=nonstopmode -halt-on-error phase5/manuscript/main.tex
```

The moment runner's current numerical algorithm is identical to its saved original execution; a metadata label was corrected afterward. `results/moments/runner_snapshot.py` preserves the exact executed source and `ACCOUNTING_CORRECTION.md` explains why named-array words are not total memory. The original execution JSON is not silently repaired.

The bundled run used Python 3.12.14, NumPy 2.3.5, SciPy 1.18.1 and matplotlib 3.11.2 on local CPU, plus `latexmk`/`pdflatex`. A portable dependency list is `requirements.txt`. BLAS/platform changes may change floating-point trajectories; compare arrays and outcomes with appropriate tolerance, excluding paths and timings. No GPU, paid resource, external data, publication or private-data upload was used.

## Evidence navigation

| File/directory | Contents |
|---|---|
| `NOVELTY_CASE.md` | Initial falsifiable candidate checkpoint and rejected central claims |
| `NOVELTY_MATRIX.md` | Theorem-level assumption, observation, resource, conclusion and proof comparisons |
| `CLAIM_EVIDENCE_LEDGER.md` | Final claim status and exact supporting files |
| `STATUS.md` | Resumption boundary and exact next research obligations |
| `research/independent_question/` | Independent alternative formation, primary-source checks and falsification |
| `research/prior_art_attack/` | Adversarial reductions, inspected source copies and access limitations |
| `experiments/` | Frozen protocols/configurations, actual raw neural data, parameter histories and access ledgers |
| `results/moments/raw/` | All estimator observations, teacher matrices and intermediate estimates |
| `results/{quadratic,adaptive,fullbatch}/` | Derived CSV/JSON tables from all three frozen experiments |
| `results/nonlinear_projection/` | Post-hoc exact architectural floor and saved-endpoint evaluation |
| `code/`, `figures/` | Reproducible simulations, summaries, plots and generated figures |
| `reviews/` | Independent proof, implementation, empirical and originality reviews; executable audits |
| `qa/` | Build logs, integrity output and rendered-page checks |
| `manuscript/` | Detailed English LaTeX, complete proofs, verified bibliography and generated tables |

## Interpretation guardrails

The main study's widths are scheduled; only the separate adaptive study selects width. The known-rank estimator receives privileged rank. Population spectral existence does not prove hidden-weight Adam convergence. A valid conservative rejection rule does not demonstrate useful discovery. Small descriptive paired intervals are not multiplicity-adjusted, and an interval containing zero is not an equivalence test.

Arithmetic proxies, example-access counts, optimizer-update counts, retained arrays, working arrays and deployed width are different resources. The original R128/R138 contrast changes tiny-tail minibatches as well as retained examples. It is not evidence that more memory intrinsically hurts. The separate follow-up addresses that particular confound. The synthetic family, shared task rotation, small seed count and incomplete source access limit broader claims. Source hashes establish version identity, not that an inaccessible full theorem was verified.
