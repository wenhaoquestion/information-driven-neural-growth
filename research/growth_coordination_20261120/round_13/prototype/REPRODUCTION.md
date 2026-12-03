# Reproducing the warm cut and controlled study

The shared release contains the original signed-pair arithmetic, the protected-anchor engine, its field reference, both numerical fixtures and their independent tests. Extract the ZIP into an empty directory. Run the following from the extraction root with Python and NumPy. The test works from the extracted sources alone.

```sh
python -B research/growth_coordination_20261120/round_13/prototype/test_anchor_head.py
python -B research/growth_coordination_20261120/round_13/prototype/check_cut.py
```

The cut fixture gives the original scores and the clock-specific A, the legal full IDs, the residual EW table, bank weights, first scored forecasts and the next release state. The full-stream fixture covers empty and nonempty A, distinct pairs that give identical features, missing labels, recoveries, failed tests and a qualification at terminal settlement. [Portable numerical release](shared_model.zip) · [Source lock](model_lock.json) · [Boundary check](cut_verification.json) · [Full fixture checks](verification.json)

For the full study, use a separate checkout or copy with the original round directories present. Run the following from the Round 13 prototype directory.

```sh
python -B study.py 6
python -B check_ledgers.py
python -B read_ledgers.py
python -B plot_service.py
python -B verify_exports.py
python -B timing.py
python -B resources.py
```

The study freeze checks the numerical model, the protocol, the study driver and its inherited reporting/generator sources. The five compressed archives record warm and scored issues in chronological order. The JSON contains the ordered arm list, delay order, field layout, full catalog, original-ID commissioning tables, release provenance, gate decisions and work. The example below reads the first delayed, protected, scored issue for seed 91300. Global blocks 0–23 are warm, and 56 is the first changed issue. Each completed scored trajectory has 192 blocks × 64 cases. [Registered protocol](PROTOCOL.md) · [Study freeze](freeze.json) · [Controlled ledgers](results/controlled.json)

```python
import numpy as np

with np.load("results/add_cd.npz") as archive:
    issued = archive["seed_91300_probabilities"][0, 6, 24]
    terms = archive["seed_91300_active_ids"][0, 6, 24]
    pending = archive["seed_91300_pending_review_blocks"][0, 1, 24]
```

A discrete issue has up to two original full-catalog IDs, padded with zero. Scored bank issues use −1 for both slots. The scored bank's full-catalog weights have zero at excluded entries. Its warm weight vectors are NaN. Missing shadow curves denote a block that opened no review. Original forecasts, forecasts of pending challengers and terminal decisions can be compared without reestimating a model. Independent replays check the issued quantities, the known-law expected losses and the original warm inputs. Wall-clock timings are machine-dependent. The delivery manifest authenticates the recorded measurements. [Independent replay](ledger_verification.json) · [Case and service tables](results/tables.md) · [Costs](costs.md) · [Delivery manifest](delivery.json)

The complete clean rerun staged only the frozen inputs in a temporary directory and used six workers. Every compressed case archive reproduced byte for byte. The complete JSON record matched after masking the 14,000 measured timing values. Run `python -B replay_study.py` to repeat that comparison while keeping the delivered forecasts in place. The separate numerical audit recalculates all paths using independently implemented probability arithmetic. The export audit reconciles all 12,960 human-readable seed rows with the native results. [Clean replay](reproduction.json) · [Export audit](results/exports_verification.json)
