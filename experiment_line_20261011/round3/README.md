# Round 3 artifact index

- [DECISION_ZH.md](DECISION_ZH.md): Chinese research decision.
- [REPORT.md](REPORT.md): English two-question analysis and cost regimes.
- [PROTOCOL.md](PROTOCOL.md): frozen pre-outcome exploratory design.
- [RESULTS.json](RESULTS.json) and [all_seed_results.csv](all_seed_results.csv): machine-readable outcomes, contrasts and accounting.
- [review/REVIEW.md](review/REVIEW.md): independent fairness, source/state, cost and metric reconstruction.
- [archive_audit/ARCHIVE_AUDIT.md](archive_audit/ARCHIVE_AUDIT.md): historical width/cost inventory and preservation.
- [FORMALIZATION_INTERFACE.md](FORMALIZATION_INTERFACE.md): stable implemented formulas, source hashes and proof boundaries.
- [code/study.py](code/study.py): executed study, importing round2 kernels read-only with bytecode disabled.
- [selections.json](selections.json): training-side choices, frozen before pilot.
- [results/pilot/evaluation_lock.json](results/pilot/evaluation_lock.json): locked sources, configurations, states and records before repeated test evaluation.
- [figures/compact_controls.png](figures/compact_controls.png) and [PDF](figures/compact_controls.pdf): standalone figure.
- [SHA256SUMS.json](SHA256SUMS.json): final delivered-artifact manifest, excluding caches and itself.

From the project root, regenerate only derived summaries and figures using:

```sh
.venv/bin/python -B experiment_line_20261011/round3/reporting/analyze.py
```

This reads saved test results and does not train or choose configurations. Descriptive summaries do not add independent evidence. Independent verification programs are under `review/`; preserve their initial outputs before rerunning.

The executed model commands, in order, were:

```sh
.venv/bin/python -B experiment_line_20261011/round3/code/study.py smoke
.venv/bin/python -B experiment_line_20261011/round3/code/study.py budget_search
.venv/bin/python -B experiment_line_20261011/round3/code/study.py scratch_tuning
.venv/bin/python -B experiment_line_20261011/round3/code/study.py select
.venv/bin/python -B experiment_line_20261011/round3/code/study.py pilot
.venv/bin/python -B experiment_line_20261011/round3/code/study.py evaluate
```

Commands refuse to overwrite completed stage directories, selections or test metrics. This list documents execution rather than requesting another run in the same folders. An intentional future reproduction should use a separate copied output tree with the same frozen protocol/source/data; never delete current results to make room. Both digit tests are exposed, including in any reproduction.

The premature selector attempt and successful later retry have separate logs. Model outputs preserve every schedule, epoch stream hash, checkpoint and full optimizer state; resumed budget segments retain earlier files. `completion.json` records executed segment cost, while each segment's cumulative ledger retains its parent work. Sum segment costs for actual resource use to avoid double counting resumed prefixes.

Historical dynamic fitting totals in the analysis include their separately recorded development metric cost for comparability with new fixed checkpoints. Never compare a scratch-only number with a discovery-inclusive number without naming the dependency and amortization assumption.
