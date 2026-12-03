# Operating the public-only Jersey City model

Each forecast gives the probability of at least 40 qualifying starts in one eligible New York hour. The fixed one-step bank is the incumbent. The other outputs are the FTRL baseline, the updating single tree with frozen routing, the hard growing bank, the global hard/fixed mixture and the recursive local bank. All six use Monday–Friday calendar information and an always-missing previous count, including during training. [Python API and example](API.md)

## Train and issue

1. Feed validated aggregate counts in order from November 1, 2024. Include zero-count hours. The original FTRL and tree learn on 8,758 eligible hours through October 31, 2025. The final October label commissions the banks and frozen tree from the same warm tree. From November 2025 onward, replay settled hours in order, predicting each hour before learning its label.
2. For each target month, select the latest validated contiguous source month available by issue time, subject to the cutoff below. If it falls short, record the actual cutoff and the reason in the trial manifest. Reconstruct the selected prefix if the running model already includes later labels.
3. Call `forecast_month(year, month)` once on that version. All target hours share one snapshot, including when a new receipt finishes training during the call. To capture matching manifest metadata, use a model reconstructed for this issue or serialize receipt updates around the pair of calls to `training_info()` and `forecast_month()`. Record source receipt versions and hashes, the canonical history digest, source cutoff, model code hashes, numerical runtime and issue time when sealing the panel. The trial driver owns issuance and settlement. [Trial protocol](../trial/PROTOCOL.md)

| Target month | Latest permitted source month | Eligible forecast hours |
| --- | --- | ---: |
| December 2026 | October 2026 | 744 |
| January 2027 | November 2026 | 744 |
| February 2027 | December 2026 | 672 |

## When the next archive arrives

The trial driver validates the receipt and constructs dated hourly counts. If that month has a sealed panel, join its counts to the issued probabilities by timestamp for scoring. Preserve the first settlement and record any revised receipt as a separate version. During historical replay each settled label can change the next prediction. The monthly panel keeps the issue-time weights for every hour, so its marginal hourly losses have no immediate-feedback mixture guarantee. [Trial brief](../BRIEF.md)

Append the new contiguous hours once with `update_settled(rows)` when training for a subsequent issue. A successful append publishes the whole receipt. A malformed batch or training error leaves the previous state available. Overlapping writers can stage against the same state, but only the first commit succeeds. Read the new cutoff before retrying. To restart or incorporate a correction to an earlier receipt, call `fit_history(rows)` on the selected receipt versions from November 2024 and retain the resulting digest with that version. An earlier issue remains reproducible from its own recorded inputs and runtime. [Reconstruction contract](API.md)

## Reproduce the checks

From the project root, with the project's Python environment:

```sh
d=research/growth_coordination_20261120/round_05/model
.venv/bin/python -B "$d/test_public_model.py" --receipt
.venv/bin/python -B "$d/verify_public.py"
```

The nine unit tests cover commissioning, threshold and lag behavior, repeated calls, all 2,160 target hours, receipt rollback, reconstruction and concurrent publication. The independent synthetic replay covers 17,516 settled hours and compares all six forecasts with the underlying predictors at 759 timestamps. Every comparison matched exactly, including after the growing tree expanded from six leaves to ten. Both checks run on synthetic counts. [Unit check receipt](unit_checks.json) · [Independent replay receipt](verification.json)
