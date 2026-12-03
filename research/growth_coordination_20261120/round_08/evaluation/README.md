# Four public replays of online pair admission

The same four archives supplied 40,321 warm observations and 84,738 subsequent forecasts per policy. Growth improved on supervised warm-fixed four in three archives. Every archive had a stronger previously tested fixed model. The eight admissions all influenced later probabilities, and one increased the dimension of its route's feature space. These outcomes describe the four reused archives. [Results and costs](RESULTS.md) · [Practical alert decisions](DECISIONS.md)

## Reproduce from the project root

The replay requires the original local data bundles and archived forecasts listed in the protocol lock, the project Python environment, and the common pair-head implementation. The following commands check the two integrity manifests, score an independent copy of the four replays, compare the deterministic result byte for byte, and independently verify the published results.

```sh
evaluation=research/growth_coordination_20261120/round_08/evaluation
replay_dir=$(mktemp -d)
.venv/bin/python -B "$evaluation/run.py" --output-dir "$replay_dir"
cmp "$evaluation/results.json" "$replay_dir/results.json"
.venv/bin/python -B "$evaluation/verify.py" --output "$replay_dir/verification.json"
.venv/bin/python -B "$evaluation/rank_verification.py"
.venv/bin/python -B "$evaluation/decisions.py" "$replay_dir"
cmp "$evaluation/DECISIONS.md" "$replay_dir/DECISIONS.md"
.venv/bin/python -B -m unittest discover -s "$evaluation" -p 'test_*.py' -q
```

The exact-rank verifier reads the published results and regenerates its receipt beside them. Timings depend on the host. The three measured passes must agree exactly on served logits, probabilities and work despite differing head order. Independent real-data verification also checks the full-pair model under an alternative summation order and reports numerical sensitivity. [Numerical receipt](verification.json) · [Integer rank certificates](rank_verification.json)

## Read the evidence

| Artifact | Contents |
|---|---|
| [Protocol](PROTOCOL.md) and [interface](INTERFACE.md) | Data cuts, event definitions, comparison arms, causal order, selection and structural checks |
| [Study lock](protocol_lock.json) and [implementation lock](implementation_lock.json) | Pre-score data, code and protocol fingerprints |
| [Machine-readable results](results.json) | Log loss, pairwise contrasts, months, routes, prior arms, warm rankings for every candidate, admissions, first numerical effects, terminal search windows, operation counts and persistent bytes |
| [Cost comparison](costs.csv) | One row per archive and new head, with separate columns for membership, learned parameters, numerical bytes, screening work and runtime |
| [Measured costs](timing.json) | Warm commissioning, deployment forecast and update timings, memory traced during commissioning, raw passes and source of earlier timings |
| [Forecast ledgers](ledgers/) | A warm and a deployment gzip CSV for each archive, in strict chronological order |
| [Shared numerical model](../prototype/pair_head.py) and [API](../prototype/API.md) | Selection and forecast/update operators used by all four new empirical heads |

The warm ledger's main probability and logit are issued before observing the label. The residual column is computed when that label arrives. In each deployment ledger, `served` and `coefficients` describe the prediction before learning. `admit`, `after_served` and `after_coefficients` describe the state after the label update. Pair IDs are zero-based positions among the 990 lexicographically ordered pairs of the 45 predicates. Each interaction's ablation compares the issued forecast with the same predictor at that instant with that one coefficient zeroed. The main-head comparison follows a separately trained policy. [Accounting implementation](account.py)
