# Reproduce the partial-pair model and controlled experiment

From the prototype directory, run `python -B check_package.py` with NumPy to extract the released model, verify every pin and repeat the native and independent tests. The portable project tree contains the unchanged Round 19 model and fixture modules. The tests compare 24 unregistered complete mode/clock paths directly with the previous implementation, explicitly expand the observed-reading stump bank, exercise a single retained zero and a fully missing release, and verify both candidate eligibility and a crossing without subsequent service. Both regenerated receipts must be byte-identical to their original release. [Model package](shared_model.zip) · [Checks and source hashes](model_lock.json) · [Package verification](package_verification.json)

For a clean full rerun, retain the original case files and run `python -B replay_study.py`. It stages only the sources in the freeze, executes all 288 seed/law/telemetry streams and both release clocks in a temporary directory, checks that all 12 NPZ archives are byte-identical and compares every original event field except eight explicitly named native elapsed timers. The original measured event files and timings stay in the published tree. [Source registration](freeze.json) · [Original environment](results/runtime.json) · [Isolated replay](reproduction.json)

Run the following in a separate working copy of the prototype directory to regenerate original and derived data. The original environment used Python 3.12.14 and NumPy 2.3.5. Only the figure requires Matplotlib.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
python -B study.py 6
python -B scores.py
python -B mechanisms.py
python -B stratum_truth.py
python -B audit_mechanisms.py
python -B tables.py
python -B structure.py
python -B timing.py
python -B resources.py
python -B decision_costs.py
python -B plot_hits.py
```

Run the independent readers on the published originals from the prototype directory. They use the relative project layout, including the Round 19 release and the Round 20 evaluator's implementation lock. The model-only ZIP is sufficient for the portable fixture. Supply the frozen project tree and original results for full study verification.

```sh
R20_FREEZE=be66a88b1743924f3073975653ecebe1f9bdad77d520aba627718d958b51950f
python -B check_handoff.py
python -B complete_parity.py
python -B audit_work.py
python -B check_ledgers.py --freeze "$R20_FREEZE" --workers 4
python -B check_ledgers.py --freeze "$R20_FREEZE" --workers 2 --tables-only
python -B check_schedules.py
python -B check_mechanism_display.py
python -B verify_exports.py
```

Use `python -B check_delivery.py` on the original release to verify its inventory and hashes, the frozen model and study design, the Round 19 delivery, the matching public implementation pins and the audit receipts. A newly generated run has its own elapsed times. [Verification program](check_delivery.py) · [Per-phase cost verification](work_verification.json)

The original-ledger reader checks generated cases, masked history, ranking, actual forecasts, both full banks, original releases, support, terminal authority and work. The export reader independently rebuilds the scored windows. The schedule reader checks both directional tie levels, prices, physical-hour outcome attribution and printed numeric table cells. The structural reader independently reconciles installed candidates, matched parents, shadow evidence and exact recovery. [Original-ledger receipt](ledger_verification.json) · [Export receipt](ledger_table_verification.json) · [Schedule receipt](schedule_verification.json) · [Complete-record equality](complete_parity.json) · [Structural receipt](results/structure_verification.json) · [Assessment and bounds audit](results/mechanism_audit.json)

Recover one seed's primary hit difference directly from the original latent physical hours and saved schedule. Policy indices 6 and 3 name the observed/observed and complete/complete trees. A north-only latent pair has ID 1 and a south-only pair has ID 2. The first clock is the two-block simulation and schedule index zero is the primary own exclusive schedule.

```python
import numpy as np

with np.load("results/hetero_random.npz") as orig, np.load("results/issued_schedules.npz") as schedules:
    latent = orig["seed_92000_label_states"][24:]
    chosen = schedules["hetero_random_92000_assignments"][0, [6, 3], 0]
    selected_state = np.take_along_axis(latent[None], chosen // 2, axis=-1)
    hits = (selected_state == 1 + chosen % 2).sum(axis=(1, 2))
    observed_minus_complete = int(hits[0] - hits[1])
```

The original seed 92000 gives 577 observed-reading hits and 557 complete-only hits, a difference of +20.

For each (law, telemetry) stem, the NPZ contains issued distributions, assessments, source and intervention masks, actual masked releases, true law probabilities, history hashes and intermediate predictions. JSONL.gz holds one seed per record with tree catalog, chronology, every first release and structural decisions. The feedback-only bound file treats withholding as unknown and prices fixed decisions on the same physical hour. Its additional known-rule column also uses the mask-generating threshold and hash, purely for evaluation. [Archive field and hashing guide](STUDY_API.md) · [Analysis files](ANALYSIS_API.md) · [Delivery hashes](delivery.json)
