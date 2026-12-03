# Executed direction/opportunity diagnostic

Start with `REPORT.md` for results and `PROTOCOL.md` for the pre-execution design. The archived `smoke/` and `pilot/` outputs are exclusive and should not be overwritten. The study is exploratory.

From the project root, using the existing unmodified virtual environment:

```bash
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
export MPLCONFIGDIR="$PWD/experiment_line_20261011/mechanism/mplcache"
.venv/bin/python experiment_line_20261011/mechanism/code/check_mechanism.py
.venv/bin/python experiment_line_20261011/mechanism/code/analyze_mechanism.py
```

To reproduce training into a new directory (same seeds reproduce old evidence, not new independent evidence):

```bash
.venv/bin/python experiment_line_20261011/mechanism/code/run_mechanism.py \
  --config experiment_line_20261011/mechanism/configs/pilot.json \
  --output experiment_line_20261011/mechanism/pilot_replication
```

The output directory must not already exist. Expected time from measured pilot: about 80 seconds with one serial CPU worker, subject to contention. The 900-second deadline is checked during fitting. Code/config/protocol hashes are recorded before execution. Failure records preserve planned seeds; analysis refuses incomplete pilots.

- `code/frontier_reference.py`, `code/phase5_reference.py`: exact copies of Phase6 source; imports do not touch old directories.
- `code/run_mechanism.py`: four interventions, actual batch-content trace, exclusive raw output, teacher-free learner interface.
- `code/check_mechanism.py`: function preservation, optimizer state, original-fit equality, future-data and pairing checks.
- `code/analyze_mechanism.py`: rereads every pilot seed, verifies pairing, writes CSV summaries and PNG/PDF figures. No training/selection.
- `configs/`: fixed seed lists and hyperparameters.
- `smoke/`, `pilot/`: environment/freeze/index, compressed raw data and complete trajectory JSON.
- `analysis/`: per-seed AUC, per-trajectory metrics, per-event metrics, cost categories, summary JSON.
- `logs/`: stdout plus initial environment failures.
- `review/INDEPENDENT_CODE_REVIEW.md`: independent review and disclosed measurement limits.

Dependencies used: Python 3.12, NumPy 2.3.5, SciPy 1.18.1 and matplotlib 3.11.2. NumPy alone trains the model. No Torch, accelerator, additional downloads or new dataset is used in this synthetic diagnostic.
