# Round 2 artifact index and reproduction

Read [DECISION_ZH.md](DECISION_ZH.md) for the decision, [REPORT.md](REPORT.md) for the full study, and [review/REVIEW.md](review/REVIEW.md) for independent verification. These artifacts supplement the first milestone without replacing it.

| Artifact | Purpose |
|---|---|
| `PROTOCOL.md` | Prospective endpoints, selection rules, seed lists, resource guards and pre-pilot amendments |
| `ERRATUM.md` | Corrected allocated/nonzero prose, original data preserved |
| `stage_a/` | Cached ranking, edge cases, exact replay, controlled timing and its own manifest |
| `code/` | Frozen Stage B controller, runner, configuration selection and timing program |
| `configs/` | Exact row IDs and frozen selected q/rates |
| `data_provenance/` | Official archive, raw files, licenses, checksums, prior-use search and data audit |
| `results/` | Every staged execution, copied source files, arrays, checkpoints, logs and evaluation lock |
| `RESULTS.json`, `paired_seeds.csv` | Descriptive aggregates and all pilot seed outcomes |
| `figures/` | Standalone PNG/PDF figure |
| `reporting/analyze.py` | Analysis and figure generation from already saved results |
| `review/` | Independent programs, reconstructed results and review |
| `SHA256SUMS.json` | Final artifact integrity manifest, excluding caches and itself |

From the project root, the saved-data analysis can be reproduced with the existing runtime:

```sh
.venv/bin/python experiment_line_20261011/round2/reporting/analyze.py
```

This regenerates only derived results and figures. It does not train, select configurations or evaluate previously unseen models. Execution metadata and compressed output hashes can differ across runtimes; compare numerical arrays and declared records.

The runner's stages are `smoke`, `development`, `shadows`, `transfer_smoke`, `transfer_development`, `transfer_pilot`, `transfer_shadows`, and `evaluate`. Each training invocation requires a fresh `--output` directory name and refuses to overwrite an existing stage. For a future explicitly requested reproduction using the current frozen selections:

```sh
.venv/bin/python experiment_line_20261011/round2/code/run_study.py transfer_pilot --output reproduction_pilot
.venv/bin/python experiment_line_20261011/round2/code/run_study.py evaluate --output reproduction_pilot
```

These would repeat exposed-data experiments; they would not create new confirmation. Do not edit frozen controller sources between training and evaluation. The evaluator refuses an existing `test_metrics.json` and verifies saved run/model/source hashes before accessing official test predictions.

All primary stage work uses one CPU BLAS thread and a 600-second stage signal guard. No packages need installation. The old Optical official test is not used in Round 2. The paper/report does not depend on uncompleted theory-line work.
