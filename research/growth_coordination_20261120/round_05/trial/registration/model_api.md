# Public-only model API for the trial driver

Put `round_05/model/` on the Python path and import `public_model`. This API consumes validated aggregate counts. The trial driver owns archive receipts, issue-time rules, immutable ledgers and settlement.

```python
from public_model import ARMS, code_hashes, eligible_hours, fit_history

model = fit_history(settled_rows)         # ordered (timestamp, count) pairs
metadata = model.training_info()
panel = model.forecast_month(2026, 12)    # list of {"timestamp": ISO, **six probabilities}
single = model.predict(eligible_hours(2026, 12)[0])  # six probabilities only
model.update_settled(new_settled_rows)    # append strictly subsequent eligible observations
```

`ARMS = ("ftrl", "frozen", "fixed", "hard", "global", "local")` in that deterministic order. Each arm forecasts the probability of at least 40 qualifying starts. The fixed one-step bank is the incumbent. A row returned by `forecast_month` has a New York ISO timestamp with UTC offset plus these six keys, without a `p_` prefix. `code_hashes()` returns a mapping of project-relative model/dependency paths to SHA-256 hashes for the issue manifest.

**Training.** `PublicDemandModel()` creates an empty model. `fit_history(rows)` creates one and calls `update_settled(rows)`. The first label must be the hour beginning 2024-11-01 00:00 in New York. Supply every subsequent eligible hour, including genuine zero counts. Counts are nonnegative integers. Supply aware datetimes or ISO strings as UTC instants or New York local labels with the correct offset. The calendar omits both occurrences of the ambiguous fall hour and the nonexistent spring hour. Neither batch boundaries nor receipt dates change the model. A blank batch has no effect. Duplicate, skipped, or out-of-order hours and invalid counts raise a ValueError before the batch updates a learner. A later batch resumes from the last successful hour.

**Commissioning.** Train FTRL and the original hard tree across November 2024–October 2025. Immediately after the final October label, commission BankGrowth and the updating frozen single tree from that warm tree. Subsequent settled labels use the normal forecast-then-update calls. Both historical features and future forecasts always pass `previous_count=None` to the original feature and FTRL tag functions. Working day means local Monday through Friday.

**Read-only forecasts.** `predict(timestamp)` accepts any eligible hour later than the last training label after commissioning. `forecast_month(year, month)` issues against one unchanged state. It requires training through the end of a contiguous calendar month, with the last trained source month no later than target month minus two. A validated earlier cutoff is allowed for the registered fallback. Repeated calls return identical probabilities. Issuance clock checks and ledger sealing happen in the driver.

**Reconstruction.** Rebuild exactly with `fit_history` on the same ordered aggregate receipts, model code and numerical runtime. `training_info()` returns `history_sha256`, `n_hours`, `warm_hours`, `deployed_hours`, `last_timestamp`, `commissioned`, `warm_width` and `current_width`, along with model settings. Archive hashes remain in the driver's manifest. When a receipt revises already consumed labels, reconstruct from the selected receipt versions. Keep issued forecasts and their original manifests for settlement. A packed checkpoint is unnecessary for deterministic restart.

The history fingerprint hashes every eligible row as ASCII New York ISO timestamp with offset, a comma, an integer count in base 10, and LF. It includes count changes even when the binary target stays the same. Record this digest, the source receipt hashes, `code_hashes()`, Python/NumPy versions and the issue cutoff alongside the panel. Equivalent UTC and New York inputs produce the same digest. [Model implementation](public_model.py) · [Calendar](market_hours.py)
