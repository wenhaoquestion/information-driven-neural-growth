# Reproduce the parent-tested split study

The frozen implementation ran on Python 3.12.14 with NumPy 2.3.5. Matplotlib is needed for the figure. From the project root, check the delivered file hashes with the following command. It also checks the previous round's delivery and the model pins used in the public replay. [Study freeze](freeze.json) · [Delivery inventory](delivery.json) · [Public model handoff](evaluator_handoff.json)

```sh
.venv/bin/python -B research/growth_coordination_20261120/round_22/prototype/check_delivery.py
```

For the commands below, use a working copy of the project, activate the Python environment and enter `research/growth_coordination_20261120/round_22/prototype`. Preserve the project-relative paths to the original Round 19 and 21 dependencies. The analysis commands write results and receipts in that copy. The portable model check extracts the package into a new temporary directory, verifies the pins, runs both fixture suites and compares their regenerated receipts byte for byte. [Gate contract](API.md) · [Boundary fixture](FIXTURE.md) · [Package verification](package_verification.json)

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
python -B check_package.py
python -B replay_study.py
```

The clean replay stages the frozen files, regenerates all 24 seeds on both clocks for each of the five laws, compares every case archive byte for byte and compares every event field except the eight named elapsed times. It holds one law's replay archive on disk at a time. The original manifest records per-seed, per-field commitments and archive digests. The separate original-ledger verifier reconstructs the label tape, masking, rankings, probabilities, gains, decisions, next-issue service and bank from source inputs. [Original manifest](results/controlled.json) · [Clean reproduction](reproduction.json) · [Independent ledger check](ledger_verification.json)

To generate a fresh copy of the five original streams in another directory, use `python -B study.py 6 --output-dir /tmp/r22-copy`. The optional filter `--stem common_subgroup_permanent` runs the 24 paired seeds of the primary law alone. For tables, timings and independent checks against the original records in a working copy, use the following sequence.

```sh
python -B scores.py
python -B tables.py
python -B structure.py
python -B timing.py
python -B resources.py
python -B gate_costs.py
python -B decision_costs.py
python -B plot_loss.py
python -B check_ledgers.py --workers 3 --freeze 213b568c836fd8ebadbc12893585dbba56c194ec4ea111802fcafe2dcee3923b
python -B check_schedules.py
python -B verify_structure.py
```

## Reconstruct the controlled primary directly

The first clock index uses a two-block release delay. In the frozen mode order, indices 6 and 7 correspond to the unguarded and guarded policies with fallback. The following calculation uses the original direct A forecasts. The gain in either class is the sum of the log probability ratio for the observed class. A positive gain favors the parent test.

```python
import numpy as np

gains = []
with np.load("results/common_subgroup_permanent.npz") as source:
    for seed in range(92200, 92224):
        prefix = f"seed_{seed}_"
        y = source[prefix + "labels"][24:, :, 0].astype(bool)
        hold = source[prefix + "assessment_mask"][24:].astype(bool)
        whole, guarded = source[prefix + "a_probabilities"][0, [6, 7], 24:]
        busy, quiet = hold & y, hold & ~y
        busy_gain = (np.log(guarded[busy]) - np.log(whole[busy])).sum()
        quiet_gain = (np.log1p(-guarded[quiet]) - np.log1p(-whole[quiet])).sum()
        gains.append(busy_gain + quiet_gain)
gains = np.array(gains)
radius = 1.96 * gains.std(ddof=1) / np.sqrt(len(gains))
print(gains, gains.mean(), (gains.mean() - radius, gains.mean() + radius))
```

To trace a decision, choose its law, clock, seed, policy and nomination block in the review file. In the matching compressed event record, read the historical ranking, each consumed or discarded shadow and the closing review. Its `next_comparisons` entry links to the exact I, P and T forecasts on the next issue, when one exists. The original served panel gives the policy's actual forecast. The assessment mask and latent labels are separate arrays. The score, structural and work archives retain observations at their native levels. [Original field guide](STUDY_API.md) · [Reporting definitions](ANALYSIS_API.md) · [Every split and ordinary closure](results/structure_reviews.csv.gz) · [All primary seeds and comparators](results/primary_seeds.csv)


## Verification costs

The independent numerical audit used three workers for 146.25 wall seconds, 261.38 user CPU seconds and 13.88 system CPU seconds. An initial verifier run stopped before its first completed seed summary because its reporting accumulator used an invalid operation. The verifier was corrected and rerun against the original archives. The receipt times cover the successful full pass. The independent score and schedule audit used 96.29 wall seconds and 74.09 combined CPU seconds. Both timings are separate from native execution and the clean reproduction. [Numerical audit and rounding cases](ledger_verification.json) · [Independent assessment audit](schedule_verification.json) · [Clean replay timing](reproduction.json)
