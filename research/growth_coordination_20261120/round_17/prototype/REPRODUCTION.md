# Reproduce the amplitude and confirmation study

The portable bundle contains both numerical modules and their boundary tests. Extract it to an empty directory and run the fixture commands from the extraction root with Python and NumPy. They exercise warm commissioning, endpoint and interior fits, historical ranking, original-issue probabilities, the fixed structural bank, overlap after a crossing, missing stages, refits, censoring and qualification at the terminal boundary. The coarse H=1 path is compared directly with the original Round 16 flat gate. [Portable bundle](shared_model.zip) · [API](API.md) · [Model lock](model_lock.json)

```sh
python -B research/growth_coordination_20261120/round_17/prototype/test_amplitude_native.py
python -B research/growth_coordination_20261120/round_17/prototype/test_amplitude.py
```

To rerun the registered study without overwriting the original outputs, use the project tree containing its frozen inputs, per-law archives and runtime receipt. From the prototype directory run `python -B replay_study.py`. The driver copies the pinned sources into a temporary directory, runs all 120 streams again under both clocks, and compares all numerical and event records. The full original event files retain machine timings. The deterministic comparison omits eight named elapsed times per model, clock and seed. [Study freeze](freeze.json) · [Original runtime and environment](results/runtime.json) · [Clean replay receipt](reproduction.json)

For a complete regeneration in a separate project copy, use the following commands from the Round 17 prototype directory. The original run used Python 3.12.14 and NumPy 2.3.5. The score script uses Matplotlib for its figure.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 python -B study.py 6
python -B scores.py
python -B reviews.py
python -B tables.py
python -B service_intervals.py
python -B timing.py
python -B resources.py
python -B check_ledgers.py --tables
python -B verify_exports.py
```

Each law has one numerical archive and one chronological JSONL event ledger. Both are ordered by seed. Archive keys begin with `seed_91700_` through `seed_91723_`. The two release clocks are ordered 2 then 1. The policy axis includes 11 operational policies and two named-triple gates. The structural bank stores its original 1,761 weights per scored issue. Shadows have their own gate axis. All probabilities come from the original issue and all fitted coefficients are preserved at binary64 precision. [Case and event manifest](results/controlled.json) · [Field reference](STUDY_API.md)

```python
import numpy as np

with np.load("results/weak.npz") as archive:
    p = archive["seed_91700_probabilities"][0, [8, 6], 24:]
    y = archive["seed_91700_labels"][24:]
    loss = -np.where(y, np.log(p), np.log1p(-p)).sum(axis=(1, 2))
    fitted_minus_coarse_h8_nats = loss[0] - loss[1]
```

For a stopped review, `stages.csv` reports the gains computed from every original shadow, including any discarded in-flight panel. `stage_gain_used` counts only evidence the decision could use. In `reviews.csv`, subsequent installed cases extend from an actual nonterminal installation to the next edit or the end of the stream. Reviews without an installation have zero subsequent installed cases. [Original stage evidence](results/stages.csv) · [Review outcomes and later service](results/reviews.csv) · [Delivery hashes](delivery.json)
