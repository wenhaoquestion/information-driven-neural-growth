# Reproducing the generated-residual study

The 29 KB shared bundle contains the standalone NumPy model and both boundary test suites. Extract it in an empty directory and run the following commands from its root. The tests cover all eleven operational arms, the named-term gate, full and aliased input support, empty warm selection, missing validation outcomes, pending releases and terminal qualification. [Portable bundle](shared_model.zip) · [Numerical API](API.md) · [Model lock](model_lock.json)

```sh
python -B research/growth_coordination_20261120/round_16/prototype/test_generator_native.py
python -B research/growth_coordination_20261120/round_16/prototype/test_generator.py
```

For a full clean rerun, use the original project tree with its case and event archives and the accompanying runtime receipt. From the prototype directory run `python -B replay_study.py`. The driver stages the 22 frozen source and registration files in a temporary tree, verifies their SHA-256 hashes, regenerates the 120 paired seed–law streams, and compares every case archive and the parsed event ledgers. It omits eight named per-path runtime measurements from the deterministic event comparison. The original archives retain those timers. Python 3.12.14 and NumPy 2.3.5 were used for the original release. [Original runtime](results/runtime.json) · [Study freeze](freeze.json) · [Clean replay receipt](reproduction.json)

The complete controlled regeneration and analysis sequence below runs from the Round 16 prototype directory in a separate project copy. The plotting step uses Matplotlib. The numerical verifier also uses helper modules in the original project tree, whose hashes are recorded in its receipt.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 python -B study.py 6
python -B scores.py
python -B events.py
python -B population.py
python -B tables.py
python -B anchor_sensitivity.py
python -B timing.py
python -B resources.py
python -B check_ledgers.py
python -B check_ledgers.py --tables
python -B verify_exports.py
```

[Original case and event manifest](results/controlled.json) records array shapes, ordered IDs, per-seed digests and each law's two files. A compressed NumPy archive holds each original q, signed feature mask, exogenous sign, uniform and outcome, the served and shadow probabilities, and the exact issue state and pending review. Its companion gzip JSONL supplies one seed per line with both clocks, the declared libraries, the original warm score snapshots, actual history and review gains, time of any edit and work. The delay axis is ordered 2 then 1. On the main policy axis 6 is served-parent and 7 is flat. The named gate has its own arrays. The Bayes benchmark is the saved true probability. [Field reference](STUDY_API.md)

```python
import numpy as np

with np.load("results/shared.npz") as case:
    prefix = "seed_91600_"
    p = case[prefix + "probabilities"][0, [6, 7], 24:]
    y = case[prefix + "labels"][24:]
    losses = -np.where(y, np.log(p), np.log1p(-p)).sum(axis=(1, 2))
    served_minus_flat_nats = losses[0] - losses[1]
```

The original 9 CSV score, service, trial, reachability and population exports and 220 numeric table cells were independently recomputed. The separate imposed-anchor table is a full-support calculation on the unrelated geometry seed 6781 and is generated and checked by `anchor_sensitivity.py`. [Export audit](results/exports_verification.json) · [Full-cube fixture](population_fixture.json) · [Resource audit](results/resources.json) · [Delivery hashes](delivery.json)
