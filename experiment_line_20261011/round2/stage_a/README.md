# Cached unit ablation

Read `PROTOCOL.md`, `REPORT.md`, `summary.json` and the saved independent review in `../checks/`. `code/adaptive_original.py` is an unchanged copy of the first-milestone learner. `code/cached_adaptive.py` replaces only ranking. `code/cached_rank.py` supplies the drop-in APIs:

```python
rank_units_cached(s, x, y, event, cfg, ledger, diagnostics=None)
rank_units_original_common(s, x, y, event, cfg, ledger, diagnostics=None)
```

Both return the original `(ranked_triplets, baseline_per_example_CE)` pair. Add `stage_a/code` to `sys.path` before import. Optional diagnostics must be an appendable list. The common-original helper preserves original numerical operations and adds the previously omitted ranking cost categories.

From the project root:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python experiment_line_20261011/round2/stage_a/code/evaluate.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python experiment_line_20261011/round2/stage_a/code/summarize.py
```

The evaluator intentionally refuses to overwrite `raw/freeze.json`. To reproduce, copy this entire `stage_a` directory under a sibling such as `stage_a_reproduction`, omit its generated `raw` contents, and retain the same relative level so the original training data remain read-only. The summarizer can be rerun over existing raw records. Threads are set to one inside the evaluator; there are no new dependencies.

`raw/endpoint_numerics.json` has all 78 endpoint checks, `predecision_numerics.json` has 72 actual pre-event checks, `predecision_*.npz` saves full captured states, `adversarial_*` saves edge states/data/results, `regression_summary.json` records six final-state/hash comparisons, and `controller_timing.json` / `micro_timing.json` retain every timing repetition. `freeze.json` holds prospective source/input/configuration hashes. No test-file loader is present.
