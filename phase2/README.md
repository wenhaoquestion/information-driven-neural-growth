# Phase II: From Represented Information to Realizable Neural Growth

This companion study continues the preserved Phase I project with explicit neural parameters, complete restricted theorems, actual finite-sample learning, and negative findings. It does **not** introduce splitting steepest descent as a new algorithm or claim a general autonomous growth system.

## Read first

- `output/realizable_neural_growth.pdf`: compiled English companion paper.
- `manuscript/main.tex`, `activation_observation.tex`, `high_order.tex`, `experiments.tex`, `references.bib`: complete sources and proofs.
- `中文贡献说明.md`: substantive Chinese account answering what is new, established, achieved, and unsupported.
- `EVIDENCE_LEDGER.md`: claims, inherited/new status, evidence, reviewer objections and resolutions.
- `STATUS.md`: concise resumable checkpoint and remaining scientific gaps.
- `research/prior_art.md`: verified primary references, inspected theorem/proof locations and narrow novelty boundaries.

## Actual findings

1. A full-support tanh task pair has identical passive activation/label/residual observations but different useful immediate split directions. A context-informed decision has matching upper/lower sample order in that two-task problem.
2. At fixed two-child width and positive normalized output weights, a high-order parity example separates fixed-proportion centered splits from a singular weight/radius path. The tiny oracle gain is not a learned neural algorithm. General boundary-weight escape is prior work; the constraint combination and explicit rates are the claimed refinement.
3. Actual neural training shows a short-budget direction-selection benefit at a designed stationary start. Longer training, ordinary pretraining and random initialization weaken or erase it. The validation gate costs another fit and more labels.
4. A fresh operation-aligned binned CMI test has no resolved advantage over random on three synthetic tasks. One entropy-contrast proxy does help on the localized task. Neither result licenses a universal information claim.

## Environment and preservation

Use the existing project `.venv` one directory above, or install `../requirements.txt` in an isolated Python 3.12 environment. LaTeX (`latexmk`, `pdflatex`, `bibtex`) and Poppler (`pdftoppm`, `pdfinfo`) are available in the tested local environment. Training uses NumPy CPU; no PyTorch, remote GPU or paid service is needed. `results/environment.json` records versions.

The original Phase I top-level files are unchanged. `baseline/phase1_snapshot.zip` preserves 63 original files and `baseline/sha256.json` records hashes. This archive does not include secrets, an environment cache, or redistributed third-party papers.

## Reproduce from the project root

Validate saved evidence, independently rerun selected calculations/checks, regenerate figures/tables and compile:

```sh
.venv/bin/python phase2/code/reproduce.py
```

Also repeat the three principal neural ensembles into separate `results/replayed/` outputs and compare all saved run fields numerically:

```sh
.venv/bin/python phase2/code/reproduce.py --full
```

The full neural repetitions take roughly two to three minutes on the tested machine; this is an observed local scale, not a time guarantee. The replay never overwrites the original neural run files. Historical pilots are optional; their original configurations remain embedded in the preserved JSON. The current probe code adds aligned-score fields; comparisons against the original proxy run check all original fields, rather than pretending the older code had those additional fields.

Individual principal experiment commands (to intentionally regenerate named outputs):

```sh
OPENBLAS_NUM_THREADS=1 .venv/bin/python phase2/code/learning_neural_probe.py --seeds 32 --seed-base 17000 --output learning_neural_probe32.json
OPENBLAS_NUM_THREADS=1 .venv/bin/python phase2/code/learning_neural_probe.py --seeds 32 --seed-base 41000 --output learning_neural_aligned32.json
OPENBLAS_NUM_THREADS=1 .venv/bin/python phase2/code/learning_curvature_bridge.py --seeds 64 --output learning_curvature_bridge64.json
.venv/bin/python phase2/code/high_order.py
.venv/bin/python phase2/code/score_sampling.py
.venv/bin/python phase2/code/learning_summarize.py
MPLCONFIGDIR=tmp/matplotlib .venv/bin/python phase2/code/plot_learning.py
MPLCONFIGDIR=tmp/matplotlib .venv/bin/python phase2/code/plot_theory.py
latexmk -cd -pdf -interaction=nonstopmode -halt-on-error phase2/manuscript/main.tex
```

Independent checks:

```sh
.venv/bin/python phase2/code/audit_quartet.py
.venv/bin/python phase2/code/audit_controller_witness.py
.venv/bin/python phase2/code/learning_check.py
.venv/bin/python phase2/code/audit_learning.py
.venv/bin/python phase2/research/theory_checks.py
.venv/bin/python phase2/research/high_order_independent.py
```

## Output interpretation

- `learning_neural_exploratory4.json`, `learning_curvature_pilot4.json`: preserved pilots; not independent confirmatory evidence.
- `learning_neural_probe32.json`: expanded original feature-proxy exploration; 96 configurations, 32 seeds per task. The first four seeds overlap its pilot, whose 250 pretraining updates differ from the main run's 300; this is not a pure seed-only expansion.
- `learning_neural_aligned32.json`: actual-operation feature and fresh seeds; 96 configurations. It reports both old and aligned scores.
- `learning_curvature_bridge64.json`: 1,280 configurations, including all final fitted branch parameters, directions, immediate/postfit risks, gate events and resource proxies. Pilot overlap is not counted as additional independent repetitions.
- `high_order_population.json/.csv`: exact known-population calculations at 100 digits and selected 170-digit checks; no learning.
- `score_sampling.json`: 20,000 finite-iid statistic tests. Multinomial sufficient-count simulation equals ordinary iid sampling, not importance weighting. The supplied parity-feature comparator has privileged task structure.
- `*_summary.csv`: seed-level paired summaries; intervals are descriptive pointwise Student-t intervals, not multiplicity-adjusted discoveries.

The continuous-input probe evaluates a Monte Carlo input sample using exact conditional label risks. The finite-axis bridge integrates the full population for evaluation **after** training on sampled labels. Neither evaluation law is exposed to learned controllers. Oracle fields are explicitly privileged diagnostics. Information/random selectors can choose before fitting a branch, but the research job fits all eight candidates to inspect effects and support an expensive validation selector. Matrix formation, candidate fits, validation data and optimizer memory are not free.

The completed study investigates a single structural event. Continuous autonomous adaptation, real-data generalization, a learned singular split path and external novelty validation remain open. No background job is implied after delivery.

## Portable package

The ZIP stores files under `phase2/`. For a standalone reconstruction, extract the ZIP into an empty project directory, then extract `phase2/baseline/phase1_snapshot.zip` into that same project directory. This restores the Phase I files needed by independent audit commands. Create the isolated environment from the restored `requirements.txt`; do not copy the original machine environment.
