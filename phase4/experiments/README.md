# Completed-audit-label recycling diagnostic

This directory contains a separately frozen new-seed experiment. It preserves P3's original artifacts and distinguishes delayed training release from statistical reuse of old evidence. Read `PROTOCOL.md` before interpreting the results; read `FINDINGS.md` for measured outcomes and limitations.

## Files

- `config.json`, `PROTOCOL.md`, `protocol_frozen.json`: prespecified design and source hashes.
- `code/recycling.py`: seven-arm NumPy learner and runner; simulation learner and evaluator are separate functions.
- `results/confirmation/*.json`: raw per-seed models, proposals, tests, commitment hashes, events and cost ledgers.
- `results/data/*.npz`: exact inputs/labels/evaluator data and per-label fitting-access counts.
- `results/run_summary.csv`, `events.csv`, `method_summary.csv`, `paired_contrasts.csv`, `summary.json`: derived data.
- `figures/`: actual-data plots in PDF and PNG; plot source is `code/summarize.py`.
- `results/phase3_recovery.json`, `phase3_recovered_run.json`: one original P3 full-history numerical recovery.
- `results/audit.json`, `integrity.json`: new-run verification reports; `replay/results/replay_report.json`: separate full-history replay.
- `logs/`: actual command output, including the preserved development path-handling failure.
- `development/`: excluded timing data/configuration and its successful independent audit.
- `FRESH_AUDIT_RELEASE.md`: standard corollary and its precise limits.
- `experiments_section.tex`: manuscript-compatible scientific section; `output/supplement.pdf`: six-page compiled and visually inspected English experimental supplement.
- `中文实验说明.md`, `STATUS.md`: Chinese interpretation and exact handoff.

## Environment and commands

Commands are run from the project root using the pre-existing `.venv` (NumPy 2.3.5, SciPy 1.18.1, Matplotlib 3.11.2, Python 3.12.14 on macOS ARM). Local CPU only. The run's machine and command records are in `results/confirmation/environment.json`.

Original representative recovery, writing only here:

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 .venv/bin/python phase4/experiments/code/recover_phase3.py
```

Full new experiment, **use a new output directory to preserve the delivered evidence**:

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 .venv/bin/python phase4/experiments/code/recycling.py --config phase4/experiments/config.json --output-dir phase4/experiments/fresh_reproduction/results --workers 2
```

Audit and regenerate delivered results:

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 .venv/bin/python phase4/experiments/code/check_recycling.py --results phase4/experiments/results/confirmation --output phase4/experiments/results/audit_recheck.json
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 .venv/bin/python phase4/experiments/code/integrity.py
MPLCONFIGDIR=phase4/experiments/tmp/matplotlib .venv/bin/python phase4/experiments/code/summarize.py
```

Representative full replay, in another new directory:

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 .venv/bin/python phase4/experiments/code/replay_confirmation.py --task interaction --seed 750000 --output-dir phase4/experiments/second_replay/results
```

The plotting and integrity commands regenerate derived artifacts, not raw confirmation runs. The main simulator does not currently refuse an already-existing output directory; choose a new one as shown. The replay wrapper explicitly refuses overwriting the same run.

## Interpretation boundaries

This is a synthetic diagnostic, not a new algorithm or a practical benchmark claim. Per-trajectory fresh-audit validity is inherited from standard conditional testing. All intervals are descriptive paired seed-level Student-t intervals, without multiplicity adjustment. Ungated fixed learners and post-training tails have different objectives from certified checkpoints; their measured risks are comparisons of resource use, not shared risk guarantees. Additional candidate/prediction/audit work is visible separately from parameter–example matching. No output here has been uploaded or submitted.
