# Reproduce the warm-start protection study

Run the fixture with Python and NumPy. From the prototype directory, `python -B check_package.py` extracts the frozen model into an empty temporary tree, checks every file against the release digest and runs both fixture suites there. Both regenerated receipts must match the archived bytes. The suites include full, partial, zero and near-zero exposure, profitable and adverse releases, partial and total missingness, overlapping outstanding panels, terminal settlement, and direct checks of the original warm-start structural state and H8 review. [Portable release](shared_model.zip) · [Release hashes](model_lock.json) · [Package receipt](package_verification.json)

The registered clean replay uses the five original numerical archives, event logs and runtime receipt. From this directory run `python -B replay_study.py`. The driver stages only the frozen sources and executes all 24 seeds across five laws, both clocks and all models. It compares the five numerical files byte for byte, all per-seed event fields except the eight named per-model timers, and the manifest entries. Originals are preserved. [Study freeze](freeze.json) · [Original runtime](results/runtime.json) · [Clean replay](reproduction.json)

For end-to-end regeneration, use a separate project copy containing this round and its pinned prior-round helper modules. Run these commands in the prototype directory with the original Python 3.12.14 and NumPy 2.3.5 environment. The figure uses Matplotlib. Set a writable Matplotlib cache if the home directory is read-only.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
python -B study.py 6
python -B scores.py
python -B reviews.py
python -B frontier.py
python -B shifts.py
python -B tables.py
python -B plot_frontier.py
python -B timing.py
python -B resources.py
python -B check_ledgers.py --tables --workers 3 --freeze 9fe0ec9e704443759bd7afde012d86863f97d72debb66abcddf353bd03e527eb
python -B verify_exports.py
```

Each law's NPZ stores original issue probabilities, true risks, labels, active and shadow states, row prices, reserves, exposures and bank weights. The JSONL file preserves actual release timing, structural decisions, model work and the full capital ledger. Arrays use clock order 2, 1 and global issue order 0–215. The scored window begins at 24. To recover one primary result directly from the original panel archive, select the seed and law in the archive key and filename, then select the model and clock axes.

```python
import numpy as np

with np.load("results/replace.npz") as original:
    issued = original["seed_91800_probabilities"][0, [8, 4], 24:]
    y = original["seed_91800_labels"][24:]
    loss = -np.where(y, np.log(issued), np.log1p(-issued)).sum(axis=(1, 2))
    protected_minus_reference = loss[0] - loss[1]
```

`capital_prefixes.csv.gz` records every issue, ordinary release and terminal settlement. In the case archive the worst binary label for an issued row is zero when the proposal exceeds the reference and one when it falls below the reference. Either label has zero adverse charge on equal rows. Its emitted open liability is the worst loss computed from the actual sent probabilities against the reference on every unresolved row. `shift_schedules.npz` uses keys such as `replace_91800_rows`, with axes clock, policy (the twelve operational arms, then generating probabilities), scored issue and three selected rows. The same keys ending in `probabilities`, `labels` and `generating_probabilities` hold each selected row's outcome and two probabilities. [Ledger field reference](STUDY_API.md) · [Score and shift tables](results/tables.md) · [Independent ledger receipt](ledger_table_verification.json) · [Delivery hashes](delivery.json)
