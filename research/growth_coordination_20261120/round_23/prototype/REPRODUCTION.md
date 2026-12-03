# Reproduce the intervened decision paths

The original execution used the project Python environment. The numerical dependency is NumPy. Matplotlib generates the figure. Use a working copy of the original project layout and run the commands below from `research/growth_coordination_20261120/round_23/prototype`. The reporting commands write results in that copy. [Public interface](API.md) · [Study design](PROTOCOL.md) · [Archive fields](STUDY_API.md)

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
python -B release.py verify
python -B release.py package
python -B replay_case.py
```

The first command validates the compact release and its original dependencies. The second extracts the portable package into a temporary directory, repeats both suites and compares the two deterministic receipts byte for byte. The third stages frozen code in a fresh directory, links the previously committed data and reproduces both orders for the delayed primary stream with seed 92217. This negative Round 22 case supplements the prespecified literal verification of seed 92200. It compares the original dates, gains, checksums, work counters, terminal records and both complete series of hybrid path commitments. [Portable release](shared_model.zip) · [Model receipt](model_lock.json) · [Independent literal fixture](verification.json) · [Cold replay](reproduction.json)

The source data are the earlier primary, persistent and stationary case archives. Each source retains the learner-visible first release in a separate array from the generating probability and withheld evaluation label. The controlled driver reads those inputs directly, changes the disposition at the effective issue, and verifies its two native paths against the original issue hashes. A single-case run supplies an explicit output directory. The full command emits just the registered 96 seed/law/clock combinations with both switch orders.

```sh
python -B study.py 1 --law common_subgroup --delay 2 --seed 92200 --output-dir /tmp/r23-one-stream
python -B study.py 6
python -B summarize.py
python -B tables.py
python -B phase_flow.py
python -B plot.py
python -B resources.py
python -B literal_case.py --freeze 89f5fa97bed3fbea30ff0a1251bf5dc9c6317b6c93cb942e3587b9f37cd5200a
python -B check_ledgers.py --freeze 89f5fa97bed3fbea30ff0a1251bf5dc9c6317b6c93cb942e3587b9f37cd5200a
python -B check_summary.py
```

The fixture constructs a fresh head for every cutoff and carries the original pending review across each switch. The full representative audit likewise replays every cutoff on seed 92200. The cohort auditor separately reconstructs the counterfactual prices from archived trees on the original inputs, checks the issued probability hashes, reconstructs adjacent hybrid differences and reconciles all target-wise and endpoint contributions. The endpoint check in `summarize.py` reads the original Round 22 price arrays directly. [Independent original paths](ledger_verification.json) · [Original endpoint comparison](results/endpoint_verification.json) · [Per-seed gains and absolute losses](results/controlled_seeds.csv)

## Tracing one decision

Select a seed, law, clock and order in `controlled_switches.csv.gz`. Its row for absolute issue t gives the original preceding release, any closed review, both candidate dispositions, the verified post-release learning states in the companion path record, the resulting hybrid digest and every gain subtotal. Retain t even when the state comparison agrees. In `controlled_horizons.csv.gz`, changed states have a row for each target from t to 215. Sum rows with horizon 1, 2 or 3 for the near estimate. Sum rows from horizon 4 onwards for the later estimate. Within each order and seed their sum must equal that seed's native U loss minus G loss after summing across switches.

The example prints the delayed primary mean and paired interval for *later minus first three*. It uses the native holdout labels. Substitute `expected_gain` for `held_gain` to use the original generating probabilities on the same held hours.

```python
import csv
import numpy as np

with open("results/controlled_seeds.csv") as f:
    selected = [r for r in csv.DictReader(f)
                if r["law"] == "common_subgroup" and r["delay"] == "2"]
for order in ("G_prefix", "U_prefix"):
    records = [r for r in selected if r["order"] == order]
    assert len(records) == 24
    delta = np.array([float(r["later_held_gain"]) - float(r["first3_held_gain"])
                      for r in records])
    radius = 1.96 * delta.std(ddof=1) / np.sqrt(len(delta))
    print(order, delta.mean(), delta.mean() - radius, delta.mean() + radius)
```

The horizon between two real calendar issues is counted even when a panel has zero held readings. A terminal release can authorize a disposition without any following issue. The terminal export retains its release and zero exposure. Costs for the original benchmark deployment, this intervention, and its independent validation have separate receipts. [Original Round 22 results](../../round_22/prototype/README.md) · [Per-stream measured costs](results/runtime.json) · [Work by issue phase](results/controlled_work.csv)
