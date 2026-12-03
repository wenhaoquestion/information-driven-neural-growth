# Historical diagnostics reproduction

Read `PROTOCOL.md`, `REPORT.md`, `ACCOUNTING_ADDENDUM.md` and `summary.json`. Prior rounds are read-only. The copied `code/kernel.py` is byte-identical to Round 2's original NumPy numerical kernel. The new runner rejects `.tes` and `test_metrics.json` and only loads the training file plus existing split and saved model/run sources.

From the project root, in a new independent output copy preserving the directory depth:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python experiment_line_20261011/round4/historical_diagnostics/code/diagnostics.py freeze
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python experiment_line_20261011/round4/historical_diagnostics/code/diagnostics.py forward
# Coordinate a training slot before recovery; one experiment training batch at a time.
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python experiment_line_20261011/round4/historical_diagnostics/code/diagnostics.py recovery
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python experiment_line_20261011/round4/historical_diagnostics/code/summarize.py
```

The completed directory refuses to overwrite frozen/completed diagnostic batches. The summarizer may be rerun; it preserves frozen numerical records and applies the explicit additive accounting correction. To independently recompute saved quantities without training, use the reviewer's `../review/audit_historical.py`.

`raw/freeze.json` maps all 64 labels to 48 unique source files and fixes the four recovery sources/rates. `forward_records.json` contains all quality, binning, physical ablation, identity-history and cost records. Each `*_development_arrays.npz` stores exact per-example values. `recovery_records.json`, `*_recovery_losses.npz`, `*_recovery_stream.npz` and `*_recovered.npz` preserve all 68 branches, exact minibatch indices, before/after CE and full trained states. Every planned source/unit is retained, including negative contribution estimates. All outputs are historical development diagnostics, never independent test evidence.
