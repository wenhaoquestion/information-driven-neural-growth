# Reproducing the learner investigations

Both studies use the existing workspace `.venv` (Python 3.12, NumPy, SciPy, matplotlib). No external datasets, GPU, service or new package installation is needed. Run commands from the workspace root. Keep thread counts fixed for fast, predictable local CPU execution.

## Preserved actual output

- `confirmation/results`: 48 complete primary task/seed files, seven methods each, source/config hashes, 2,352 primary events and 1,440 same-checkpoint diagnostic branches.
- `confirmation/data`: all inputs, labels, separately named teacher/evaluator arrays, and per-source-ID access ledgers.
- `adaptive_confirmation/results`: 48 new-seed adaptive files, five methods each, 1,680 events, every candidate branch and validation statistic.
- `adaptive_confirmation/data`: matching raw data and access arrays.
- `development`: first metadata-failed development attempt (raw inputs retained).
- `development_retry`: complete eight-configuration development output plus exact source snapshot.
- `frozen.json` and `adaptive_frozen.json`: UTC freeze timestamps and source/config/protocol hashes. Never silently update them after running their study.

The primary study has scheduled width. The adaptive extension learns width using an explicitly heuristic validation gate. Read `PROTOCOL.md` and `ADAPTIVE_PROTOCOL.md` for exact data timing, finite-precision array storage, proxy accounting, target laws, comparisons and limitations.

## Fast artifact regeneration

These only read frozen raw outputs and recreate derived tables/plots/CSVs:

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MPLCONFIGDIR=/private/tmp/phase5_mpl .venv/bin/python phase5/code/summarize_quadratic.py
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MPLCONFIGDIR=/private/tmp/phase5_mpl .venv/bin/python phase5/code/summarize_adaptive.py
```

Outputs: `phase5/results/quadratic/`, `phase5/results/adaptive/`, `phase5/figures/quadratic_*.pdf`, `phase5/figures/adaptive_trajectories.pdf`, and the generated manuscript tables. Interval calculations use independent run seeds. Pointwise bands are one standard error; paired tables use descriptive 95% Student-t intervals with no multiplicity correction.

## Full replay without overwriting evidence

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 .venv/bin/python phase5/code/quadratic_experiment.py --config phase5/experiments/confirmation.json --output-dir phase5/experiments/primary_replay/results --workers 2
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 .venv/bin/python phase5/code/adaptive_quadratic.py --config phase5/experiments/adaptive_confirmation.json --output-dir phase5/experiments/adaptive_replay/results --workers 2
```

The recorded main and adaptive runs took 21.47 and 13.38 seconds respectively with two local CPU workers. Wall time is environment dependent. Results should be compared numerically after excluding wall-clock values, file-location metadata and ZIP-container file hashes; actual NPZ arrays and learner parameters are the replay target.

## Interpretation

The main historical-moment advantage against one random replay size does not establish an information-retention benefit: a smaller ordinary reservoir removes nearly all that difference on the indefinite task. Same-checkpoint historical directions have much larger population one-dimensional opportunities than random directions, while their fully retrained risk advantage is unresolved. The adaptive controller learns useful widths and has a favorable indefinite-task comparison with random growth, but no general advantage over competent fixed capacity; its validation rule has no finite-sample safety theorem. Negative and favorable outcomes are both preserved.

## Discovered minibatch confound

Independent review found that original R128 and R138 random arms use the same 124,285 fitting-example accesses but 975 versus 1,034 Adam updates. The 1,152-row pool is divisible by batch size 128, whereas a 1,162-row pool adds repeated ten-row tail updates. Original reservoir comparisons therefore change update count and batch-size distribution as well as memory/sample contents. They do not show that more memory intrinsically harms learning. The original frozen outputs and runner remain unchanged; a separately frozen `quadratic_fullbatch.py` follow-up carries each epoch tail into the next permutation to make complete minibatches until the final budget remainder.

## Targeted full-minibatch follow-up

`fullbatch_confirmation/results` and `fullbatch_confirmation/data` contain 48 new task/seed files, 192 trajectories, and all underlying data. The derived runner/source/config/protocol were frozen in `fullbatch_frozen.json` before seeds 850000–850011. It carries epoch tails into full minibatches and omits the already completed paired-branch diagnostic. Original source and outputs stay unchanged.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 .venv/bin/python phase5/code/quadratic_fullbatch.py --config phase5/experiments/fullbatch_confirmation.json --output-dir phase5/experiments/fullbatch_replay/results --workers 2
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MPLCONFIGDIR=/private/tmp/phase5_mpl .venv/bin/python phase5/code/summarize_fullbatch.py
```

The actual run took 9.76 seconds. Both random arms now use exactly 975 Adam updates and 124,285 fit-example accesses. The original apparent indefinite-task moment advantage over R138 becomes unresolved; all targeted paired intervals include zero. This is not an equivalence result, and old/new point-estimate differences are not paired causal effects because fresh seeds were used. See `phase5/results/fullbatch/` and the generated `fullbatch_followup.pdf` for complete outcomes.
