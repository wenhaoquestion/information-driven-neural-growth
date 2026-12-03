# Seattle 2021–2022 continuation

The registered comparison asks whether nominating a pair from recent forecast residuals improves on testing the next eligible pair in lexicographic order. Fourteen policies were scored on the same 17,516 Fremont Bridge hours. All were fitted on 35,056 earlier hours from the pinned 2017–20 edition. Each forecast uses calendar and exact prior-hour information available under **immediate post-hour telemetry and label feedback**. The historical run assumes that access throughout. The city's public file has a monthly release cadence. [Results](RESULTS.md) · [Threshold decisions](DECISIONS.md) · [Source and eligibility](source/README.md)

| Evidence | Coverage |
|---|---|
| [Registration](PROTOCOL.md), [source lock](source/source_lock.json), [evaluation lock](protocol_lock.json) | Target, warm/scored cut, query, eligibility, policies, contrasts and costs fixed before the new hourly request |
| [Acquisition](source/source_receipt.json) and [independent source verification](source/source_verification.json) | First-edition bytes, exact prior-hour lag across the cut, omissions, target counts and complete sample fingerprints |
| [Pre-score implementation lock](implementation_lock.json) and [sealed API guide](registration/prototype_api.md) | Recorded numerical contract, explicit round-nine dependencies, source and policy code |
| [Results](results.json), [admissions](admissions.csv) and [chronological ledgers](ledgers/) | Every issued forecast, route, filter, nomination, confirmation, incremental rank and later influence. Results include by-month, by-route and whole-path comparisons |
| [Cost comparison](costs.csv), [timings](timing.json), [allocation traces](allocations.json) | Numerical parameters, retained arrays, mathematical work and warm fitting, dictionary construction, forecast and update time, measured allocation peaks |
| [Decision operating points](decisions.csv) | Actual alerts, false alarms, misses, direction of changes and illustrative cost at three fixed thresholds |
| [Independent model verification](verification.json) and [isolated repeat](reproduction.json) | Independent reconstruction and numerical comparison across two runs of the frozen original code |
 
## Reproduce from the project root
 
```sh
evaluation=research/growth_coordination_20261120/round_10/evaluation
replay_dir=$(mktemp -d)
.venv/bin/python -B "$evaluation/reproduce.py" --output-dir "$replay_dir"
.venv/bin/python -B "$evaluation/export_events.py" --directory "$replay_dir"
cmp "$evaluation/admissions.csv" "$replay_dir/admissions.csv"
.venv/bin/python -B -m unittest discover -s "$evaluation" -p 'test_*.py' -q
```
 
The repeat runner verifies the digest of each required input, including the pre-score copy of the shared API guide, before executing the original code. The shared guide gained an appendix during the first run. Source and model behavior are pinned to the original receipt. [Integrity-check record](registration/REPLAY_NOTE.md)
