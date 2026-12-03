# Reproducing the mutable-edit study

Extract the portable numerical release into an empty directory. From the extraction root, run the following using Python and NumPy. The two tests use independently computed historical losses and prospective decisions.

```sh
python -B research/growth_coordination_20261120/round_14/prototype/test_edit_head.py
python -B research/growth_coordination_20261120/round_14/prototype/check_boundary.py
```

The exhaustive example records both clock-specific anchors, every first-cut neighbor and its loss, original warm bases, the empty history block, pending warm releases, actual forecasts and terminal outcomes. The longer fixture covers mutable and protected edits, equal-history losses, aliases, coefficient replacements and the mixture. [Model bundle](shared_model.zip) · [Field reference](API.md) · [Independent clock boundary](boundary.json) · [Full fixture](edit_fixture.json) · [Frozen numerical source](model_lock.json)

From a separate copy of this project, change into the Round 14 prototype directory. Use the study environment with NumPy installed. Matplotlib is used for the service figure.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 python -B study.py 6
python -B check_ledgers.py
python -B read_ledgers.py
python -B plot_service.py
python -B timing.py
python -B resources.py
```

Each of the five compressed archives contains all 24 seeds. Read case probability arrays in delay order 2, 1 and policy order base, warm anchor, warm two, immediate, mixture, mutable one, protected two, mutable two. Global issues 0–23 are warm. Issues 24–55, 56–119 and 120–215 are the three scored phases. The full record includes state transitions, original-incumbent and prospective challenger forecasts, as well as the two independently executed mixture components.

```python
import numpy as np

with np.load("results/add_retire_old.npz") as f:
    issued = f["seed_91400_probabilities"][0, 7, 120]
    state = f["seed_91400_active_ids"][0, 7, 120]
    exact = f["seed_91400_function_match"][0, 7, 120]
```

Zero pads a deterministic state's canonical tuple. A scored mixture has no discrete tuple. For a nominated state, two zeros encode deletion to empty and two negative ones encode no nomination. Originally issued q and signed predicates are retained in each case archive. The independent replay uses them to check the warm EW scores, four-release histories, prospective gates, phase-specific recovery times and losses. [Registered protocol](PROTOCOL.md) · [Study freeze](freeze.json) · [Per-seed numerical and event records](results/controlled.json) · [Independent numerical receipt](ledger_verification.json) · [Cost receipt](results/resources.json)

The clean staging driver verifies the freeze and the runtime receipt before running all 120 streams from staged inputs. It compares each compressed archive byte for byte and the complete aggregate JSON after masking the eight timing fields and their aggregate means. Run `python -B replay_study.py` from the prototype directory. After regenerating the readable exports, run `python -B verify_exports.py`, `python -B retirements.py` and `python -B check_retirements.py` to repeat the export reconciliation, hindsight nomination calculation and independent diagnostic check. [Clean replay receipt](reproduction.json) · [Export reconciliation](results/exports_verification.json) · [Hindsight diagnostic](results/retirements.json) · [Delivery manifest](delivery.json)
