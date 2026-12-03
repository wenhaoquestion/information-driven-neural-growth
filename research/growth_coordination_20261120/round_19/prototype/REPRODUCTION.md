# Reproduce the directional tree study

Run `python -B check_package.py` from the prototype directory with Python and NumPy. This extracts the portable release into an empty directory, verifies its manifest and executes both numerical suites there. Both regenerated receipts must agree byte for byte. The fixtures cover aliases and ties, lower and upper gates, an installed split, refit, merge, an upper crossing at terminal with no later service, partial observations and schedule bounds over compatible completions of the same hour. [Portable package](shared_model.zip) · [Model lock](model_lock.json) · [Package verification](package_verification.json)

The original controlled run used Python 3.12.14 and NumPy 2.3.5. From this directory, `python -B replay_study.py` copies only the frozen source tree to temporary storage and runs all original paths there. The replay must reproduce five full numerical archives byte for byte as well as the whole event record for each seed after removing eight named elapsed timers per native model and clock. Original wall times and event files stay in place. [Source freeze](freeze.json) · [Original runtime](results/runtime.json) · [Clean replay](reproduction.json)

To regenerate data and postprocessing in a separate working copy, run these commands from its Round 19 prototype directory. Matplotlib is required only for the figure.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
python -B study.py 6
python -B scores.py
python -B tables.py
python -B structure.py
python -B timing.py
python -B resources.py
python -B plot_hits.py
python -B decision_costs.py
python -B check_ledgers.py --workers 3 --tables --freeze 602f3031ad426c962773b15c53c8cc4457223c5be79df00261721a675c654ce5
python -B audit_work.py
python -B check_schedules.py
python -B verify_exports.py
```

To recover the registered seed contrast, read its original selected assignments and index the corresponding original joint labels. The case file's clock axes are delays two and one. Policy indices five and six are conditional growth and one-leaf conditional refitting. Direction index zero denotes north, one south. A north-only outcome has state index one and a south-only outcome index two. This example bypasses the exported hit tables.

```python
import numpy as np

with np.load("results/hetero.npz") as case, np.load("results/issued_schedules.npz") as schedule:
    y = case["seed_91900_label_states"][24:]
    chosen = schedule["hetero_91900_assignments"][0, [5, 6], 0]
    realized = np.take_along_axis(y[None], chosen // 2, axis=-1)
    hits = (realized == 1 + chosen % 2).sum(axis=(1, 2))
    grow_minus_root_hits = int(hits[0] - hits[1])
```

Each law has an original case NPZ and an event JSONL.gz in seed order. Within an original stream, use each event's seed-local tree catalog, original issue and first release time, inputs, conditional and marginal scores and prelabel tree predictions to reconstruct the path. [Original archive fields](STUDY_API.md) · [Decision exports](ANALYSIS_API.md) · [Hash manifest](delivery.json)
