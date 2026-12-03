# Reproduce the first-meter forecasts and held-out scores

Use Python 3.12 and NumPy in the project layout. The original run used Python 3.12.14 and NumPy 2.3.5. Matplotlib is required only for the figure. In the prototype directory `python -B check_package.py` verifies the portable model archive in a temporary project tree and repeats both fixture suites. The two regenerated fixture receipts must match the frozen originals byte for byte. [Pre-outcome freeze](freeze.json) · [Portable model](shared_model.zip) · [Public model pin](evaluator_handoff.json)

To reproduce the original experiment with bounded space, run `python -B replay_study.py`. It stages only the frozen files in a separate directory, runs 24 fresh-seed trajectories per law and B scenario under both clocks, compares their NPZ bytes and their parsed original events, and releases the temporary case files after each stem. Only the eight explicitly named native elapsed timers can differ. [Original manifest](results/controlled.json) · [Clean rerun receipt](reproduction.json) · [Per-issue fields and digests](STUDY_API.md)

The following ordinary entry points reproduce original or derived results in a **separate working copy** of the project. Preserve the original project-relative layout for the pinned Round 19 tree dependency. Use the full registration to regenerate all fifteen stems, or run one stem with `study.py 6 --stem subgroup_permanent --output-dir /tmp/r21-example` to regenerate all its seeds.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
python -B study.py 6
python -B scores.py
python -B tables.py
python -B timing.py
python -B resources.py
python -B matched_costs.py
python -B decision_costs.py
python -B plot_loss.py
python -B structure.py
```

One primary seed can be reconstructed directly from the originally issued A arrays. The first clock index is the two-block release. Array indices 5 and 6 are A-support and legacy. Each class contribution is computed on the same physically held-out A readings for both forecasts. A positive sum favors the A-support tree.

```python
import numpy as np

with np.load("results/subgroup_permanent.npz") as source:
    actual = source["seed_92100_labels"][24:, :, 0].astype(bool)
    hold = source["seed_92100_assessment_mask"][24:]
    a, legacy = source["seed_92100_a_probabilities"][0, [5, 6], 24:]
    positive_gain = np.log(a[hold & actual] / legacy[hold & actual]).sum()
    negative_gain = np.log((1 - a[hold & ~actual]) / (1 - legacy[hold & ~actual])).sum()
    held_out_gain = positive_gain + negative_gain
```

On seed 92100 this yields +156.09718 nats on busy A, +95.93452 on quiet A and +252.03170 overall. [All primary seed contributions](results/primary_seeds.csv)

The independent original-ledger reader regenerates events, mask support, both A and joint forecasts, historical candidate rankings, cumulative gains and the bank's original weights. The schedule reader independently reprices every held-out assessment, class gain, issued decision, completion bound and reported comparison. The structure reader checks the candidate support, installed models, exact cube and split-parent service against the original issue records. Run these in the original project tree.

```sh
python -B check_ledgers.py --freeze e91fb7b00e19baded467aa849c3d93722c7bb8b01f5d20db94c11194793280f4 --workers 5
python -B check_schedules.py
python -B verify_structure.py
python -B check_handoff.py
python -B check_delivery.py
```

The delivery verifier checks the original Round 20 handoff, the Round 21 numerical and study freezes, every output in the original delivery, the public numerical pins and the independent receipts. [Original-ledger verification](ledger_verification.json) · [Independent decision and cost verification](schedule_verification.json) · [Independent structural comparison](results/structure_verification.json)

Bank weights are saved densely on the permanent-outage stem of every law. The recovery and available-B stems retain a digest for every original weight vector. The frozen A objective and common A releases produce the same A-only bank history in all three B scenarios. The file manifest identifies the dense counterpart. [Original field guide](STUDY_API.md) · [Score and decision fields](ANALYSIS_API.md) · [Delivery hashes](delivery.json)
