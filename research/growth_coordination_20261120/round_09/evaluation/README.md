# How long should a predictor screen a candidate interaction?

Two decisions define the four growing predictors. One decides whether to abandon a weak candidate before its 64th observation. The other decides whether to screen pair products already expressible by a route's original main effects. Each decision can be evaluated with the other held fixed. All arms receive the same ordered stream and label feedback. [Four-archive results](RESULTS.md) · [Separate Seattle results](new_source/RESULTS.md) · [Registered comparison](PROTOCOL.md)

| Evidence | What it contains |
|---|---|
| [Four reused archives](results.json) | Full-stream, monthly and per-route loss, signed contrasts, forecasts of earlier controls, decision counts, all completed tests and terminal windows |
| [Seattle source registration](new_source/PROTOCOL.md) and [first-edition receipt](new_source/source_receipt.json) | First-party catalog fields, outcome, chronology and fallback fixed before fetching observations |
| [Seattle results](new_source/results.json) | The same factorial experiment on a separately registered source, with its own historical control replays |
| [Admission histories](admissions.csv) and [Seattle histories](new_source/admissions.csv) | Exact rank before and after each pair, first trained forecast influence and cumulative same-state ablation loss |
| [Cost comparison](costs.csv), [timing passes](timing.json) and [Seattle timings](new_source/timing.json) | Warm fitting, dense selection, actual filter construction, traced allocation and measured deployment operations |
| [Four-archive ledgers](ledgers/) and [Seattle ledgers](new_source/ledgers/) | The original warm-main forecasts/residuals and every deployment forecast, reached route, tested pair, pre/post weights and observed decision |
| [Filter cross-check](filter_crosscheck.json) | Agreement between numerical projection, exact identities and Cartesian checks on the historical warm leaves |
| [Historical forecast verification](verification.json) and [Seattle forecast verification](new_source/verification.json) | Independently reconstructed source chronology, issued forecasts, stopping decisions, admissions, numerical state and work |
| [Numerical API](../prototype/API.md) and [empirical handoff](INTERFACE.md) | Predictor, dictionary, update order and evidence conventions |
| [Experiment lock](protocol_lock.json), [code lock](implementation_lock.json) and [Seattle source lock](new_source/source_lock.json) | Timestamped input, comparator and code fingerprints |
 
## Replay from the project root

The preserved inputs and project environment suffice for both groups. Each command writes independent outputs to a new temporary directory. The deterministic reports and chronological compressed ledgers can be compared byte for byte. Host-dependent time and allocation measurements are recorded separately.
 
```sh
evaluation=research/growth_coordination_20261120/round_09/evaluation
replay_dir=$(mktemp -d)
.venv/bin/python -B "$evaluation/run.py" --output-dir "$replay_dir/reused"
.venv/bin/python -B "$evaluation/run.py" --group new --output-dir "$replay_dir/seattle"
cmp "$evaluation/results.json" "$replay_dir/reused/results.json"
cmp "$evaluation/new_source/results.json" "$replay_dir/seattle/results.json"
.venv/bin/python -B "$evaluation/export_events.py" "$replay_dir/reused"
.venv/bin/python -B "$evaluation/export_events.py" "$replay_dir/seattle"
.venv/bin/python -B "$evaluation/verify.py" --group reused --output "$replay_dir/verified-reused.json"
.venv/bin/python -B "$evaluation/verify.py" --group new --output "$replay_dir/verified-seattle.json"
.venv/bin/python -B -m unittest discover -s "$evaluation" -p 'test_*.py' -q
```
 
`raw64` is the original fixed-duration search over all 990 pairs. `raw_early` allows early rejection on that same dictionary. `filtered64` and `filtered_early` restrict this search to pairs outside the original main-effect span on the reached route. Filtered commissioning is performed once per stream for the experiment. A standalone filtered policy pays for its construction in full. Fixed-four separately pays for supervising all 990 warm candidates, discards the temporary selection model, and jointly refits its four selected pairs on the warm period. The field studies use pre-label probabilities and post-label updates throughout. The new collection's 2019–2020 event counts include both years regardless of demand changes during the period.
