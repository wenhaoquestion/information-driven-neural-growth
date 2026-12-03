# Experimental research line — 2026-10-11

Start with [REPORT.md](REPORT.md), [RESULT_ZH.md](RESULT_ZH.md), and [STATUS.md](STATUS.md). The completed first milestone is a bounded synthetic mechanism pilot plus a working autonomous grow/delete neural classifier and a public-benchmark exploratory pilot. The implementation works; present results do not establish an efficiency advantage. All prior project evidence is unchanged.

## Evidence map

- `PROTOCOL.md`: decisions, split protocol, heuristic gates, costs, development-grid extension and timing clarification.
- `INTERFACE.md`: exact implementation/evidence boundary for the independent theory line.
- `environment.json`, `data/split.json`: measured runtime, original source/data checksums, every split ID.
- `code/adaptive.py`: NumPy model, physical growth/deletion, local-age Adam, candidate controller and cost ledgers.
- `code/run_benchmark.py`: smoke, development, supplemental development, pilot and separate locked evaluator.
- `configs/selected_learning_rates_initial.json` and `selected_learning_rates.json`: initial/preserved and expanded-grid selections.
- `results/{smoke,development,development_low,pilot}/`: configuration/source snapshots, every planned run, model+optimizer arrays, checkpoint arrays, candidate/event logs, failures/completions, tables and evaluation locks.
- `checks/REVIEW.md`: independent correctness and saved-record audit; check scripts/JSONs are adjacent.
- `literature/PRIMARY_METHODS.md`: inspected primary papers and GradMax official-source pin.
- `mechanism/`: self-contained copied-reference controlled quadratic study,640 pilot/40 smoke trajectories, protocol, report, exact costs, raw states and figures.
- `figures/`: generated benchmark PNG/PDF plots; captions in `figures/README.md`.

## Commands from the project root

Use the existing read-only `.venv`; no packages were installed. New run destinations must not exist. The scripts intentionally refuse to overwrite experiments or test metrics.

```sh
.venv/bin/python experiment_line_20261011/checks/audit_adaptive.py
.venv/bin/python experiment_line_20261011/checks/audit_saved_runs.py smoke development development_low pilot
.venv/bin/python experiment_line_20261011/code/select_learning_rates.py
.venv/bin/python experiment_line_20261011/code/analyze_benchmark.py
```

The checks are diagnostic computations; they do not add independent scientific samples. See the check script help/source for its archived source and data checks. For controlled-study reproduction use [mechanism/README.md](mechanism/README.md).

Reproduce the benchmark's locked pilot with the saved five-rate development selections:

```sh
.venv/bin/python experiment_line_20261011/code/run_benchmark.py pilot --output pilot_reproduction
.venv/bin/python experiment_line_20261011/code/run_benchmark.py evaluate --output pilot_reproduction
.venv/bin/python experiment_line_20261011/code/evaluate_contributions.py --stage pilot_reproduction
```

This repeats the same six seeds and fixed data split; it is a reproduction, not new independent evidence. CPU BLAS thread settings are set before NumPy import by the runner. Each recorded pilot model is locked before predictive test evaluation. The model API accepts only fit and structure data, never test arrays. The standalone analysis script regenerates the original pilot plots from saved data, without fitting.

The executed stage commands were:

```sh
.venv/bin/python experiment_line_20261011/code/run_benchmark.py smoke --output smoke
.venv/bin/python experiment_line_20261011/code/run_benchmark.py development --output development
.venv/bin/python experiment_line_20261011/code/run_benchmark.py development_low --output development_low
.venv/bin/python experiment_line_20261011/code/run_benchmark.py pilot --output pilot
.venv/bin/python experiment_line_20261011/code/run_benchmark.py evaluate --output pilot
.venv/bin/python experiment_line_20261011/code/evaluate_contributions.py --stage pilot
.venv/bin/python experiment_line_20261011/code/analyze_benchmark.py
```

Between development and pilot the initial selection file was preserved as `selected_learning_rates_initial.json`, and the two development summaries were pooled to make `selected_learning_rates.json`. `select_learning_rates.py` reproduces that exact calculation. Do not rerun the above executed destinations; output refusal protects their evidence. Full fresh development reproduction should copy `code/` and `data/` to a new isolated directory with empty `results/` and `configs/`, execute the stages there, preserve the first selection, and pool the two saved stages. Its Python module resolves paths relative to its containing workspace.

## Cost interpretation and limits

Dense parameters=`75*hidden_width+10`. Training work is a declared matrix/optimizer/copy proxy, not measured FLOPs. Candidate proposals, rejected refits, ablation ranking, validation and monitoring are included; tuning and post-training diagnostics are separate. Cost-matched scratch has a final allocated-work remainder and reserves monitor work. Architecture-discovery cost must be added to scratch cost when evaluating the combined procedure. Named-array state bytes are not peak process memory. The runner's600-second guard is checked between main trajectories, not a preemptive timeout. All executed stages completed in31 seconds or less.

Scientific stage counts: benchmark3 smoke+70 development+54 pilot=127 trajectories; synthetic40 smoke+640 pilot=680 trajectories. Candidate refits and audit runs are not counted as extra independent samples. All planned research seeds completed; failures/completion records are retained. The sole learning-rate grid extension occurred before pilot/test outcomes and is disclosed in the protocol.

No confirmation, paper submission, public upload or external collaboration occurred. A stronger future claim needs independent development, a frozen meaningful quality/size/cost margin, sample-size planning and a fair total-cost baseline. The current controller's negative efficiency result is retained rather than tuned away using test feedback.
