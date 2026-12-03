# Reproduce the three-path confirmation study

Extract the portable model to an empty directory. From that directory, run the two tests using Python and NumPy. They verify the first-release chronology, full-ID intersection, original probability vectors, ordinary installations, terminal decisions and missing outcomes. The worked example compares each branch with direct probability-domain losses. The longer fixture includes strict and inclusive threshold tests, independent mixture member paths, same-pair revisions, and later service after a fallback.

```sh
python -B research/growth_coordination_20261120/round_15/prototype/test_gate_head.py
python -B research/growth_coordination_20261120/round_15/prototype/check_branch.py
```

The bundle includes its numerical dependencies from Rounds 12–14. [Field reference](API.md) · [Portable engine and fixtures](shared_model.zip) · [Boundary receipt](branch_verification.json) · [Full fixture receipt](verification.json)

Use a separate project copy to regenerate the registered study, retaining the earlier round directories. Run these commands from the Round 15 prototype directory.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 python -B study.py 6
python -B check_ledgers.py
python -B read_ledgers.py
python -B mechanism.py
python -B plot_service.py
python -B timing.py
python -B resources.py
python -B verify_exports.py
```

The 24 seed prefixes in each law archive are `seed_91500_` through `seed_91523_`. Axis ordering is documented in the full controlled record. Blocks 0–23 are warm, 24–55 are stable, 56–119 are the middle phase, and 120–215 are final. Each scored path has 12,288 valid cases, including 6,144 in the final phase. The two clocks are ordered delay 2 then delay 1. With the individual gates in the registered order, index 5 identifies separate with fallback on the shadow and nomination axes.

```python
import numpy as np

with np.load("results/add_retire_old.npz") as rows:
    original_q = rows["seed_91500_bases"]
    S = rows["seed_91500_probabilities"][0, 10]
    K = rows["seed_91500_cut_probabilities"][0, 5]
    T = rows["seed_91500_shadow_probabilities"][0, 5]
    test_origins = np.flatnonzero(rows["seed_91500_nominee_ids"][0, 5, :, 0] >= 0)
```

For every opened review, score S, K and T only on that origin's common validity mask. A proposed empty state is zero-padded. Both slots negative denote the absence of a proposal. The issue-to-release receipts identify which branch qualified, which state actually entered service, and whether terminal settlement prevented installation. Insertion and deletion reuse original arrays for the common state. The per-seed and per-event data include censored cases, rejected proposed entries, false extra terms, exact service exposure and threshold actions. [Registered protocol](PROTOCOL.md) · [Case and event records](results/controlled.json) · [Resource receipts](results/resources.json) · [Human-readable scores](results/tables.md)

The staged replay driver reads the original runtime receipt and freeze, runs a fresh isolated study, and compares all archives and every field of the controlled JSON except the machine-dependent timing readings. Run `python -B replay_study.py` to repeat that check. [Numerical lock](model_lock.json) · [Study freeze](freeze.json) · [Clean replay](reproduction.json) · [Independent mathematical replay](ledger_verification.json) · [Delivery manifest](delivery.json)
