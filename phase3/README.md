# Phase III: The Cost of Evidence in Repeated Neural Growth

This is a completed, inspectable research continuation, with an open scientific question rather than a claimed universal growth algorithm. Earlier Phase I/II evidence is preserved. Read the English manuscript for precise theorem scopes, controls, and negative results; read `中文研究说明.md` for the Chinese explanation.

## Main artifacts

- `output/repeated_neural_growth.pdf`: compiled English manuscript with complete proofs and empirical figures.
- `manuscript/`: LaTeX, generated tables, bibliography.
- `code/`: runnable NumPy research, independent audits, figure/table builders, release scripts.
- `results/`: raw trajectories and candidate/branch parameters, all gate statistics, diagnostics, summaries, audits, environment and preservation hashes.
- `research/`: independent explorations, primary-source inspection notes, frozen protocols, adversarial reviews and preserved superseded constructions.
- `EVIDENCE_LEDGER.md`: inherited/prior/new/empirical/unsupported claims and evidence mapping.
- `STATUS.md`: completed work, exact resumption state and next concrete research step.
- `output/phase3_research_bundle.zip`: portable source/evidence package, including earlier project dependencies; `output/artifact_manifest.json` hashes its files.

## Scientific result

The process repeatedly proposes, trains, accepts or declines real neural additions/splits from ordinary initialization. A fresh-data gate has a conditional guarantee for all deployed checkpoints. The proposed residual score does not consistently outperform random; some observed benefit comes from capacity and alternative uses of training/data resources. No-growth can reflect evidence or action limitations rather than architectural adequacy.

The complete theory relates Brier prediction movement S and risk gain Delta to pairwise variance and worst-case testing cost S/Delta². A signed, nonconstant stationary ReLU-module construction proves a quadratic lifetime label cost for a restricted fresh paired-loss-only audit interface and a constructive factor-K escape via precommitted shared evidence. Modules/signs are supplied in this theorem; its lower bound is NOT a universal bound for supervised neural learning with retained training data. The original constant-target version is preserved with the reviewer correction.

The primary 192 task/seed/protocol configurations contain 832 controller trajectories and 6,656 complete opportunities. The completed fresh-seed betting/EB comparison adds128 task/seed/gate configurations,256 trajectories and2048 opportunities; the two main studies total1088 trajectories and8704 opportunities. A completed64-run post-hoc matched-capacity full-label-pool diagnostic tests allocation effects. These counts exclude pilots and auxiliary examples. The auxiliary module audit has 16,000 sampling repetitions, and the complementary-feature investigation has 256 trainable-readout configurations; neither is ordinary hidden-parameter training.

## Environment

Use the existing project-root `.venv` or create an isolated Python 3.12 environment from the root `requirements.txt`. Recorded versions: NumPy2.3.5, SciPy1.18.1, Matplotlib3.11.2, mpmath1.3.0. Training uses NumPy CPU. Existing LaTeX (`latexmk`, `pdflatex`, `bibtex`) and Poppler compile/render the PDF. No paid APIs or remote compute are needed. See `results/environment.json`.

From the project root:

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MPLCONFIGDIR=phase3/tmp/mpl .venv/bin/python phase3/code/reproduce.py
```

This audits the saved main and betting results, reruns one complete five-method main history and one two-method betting history including controls, regenerates plots/tables, compiles the manuscript, and verifies preservation hashes. It does not overwrite the original main experimental outputs. Timings are excluded from deterministic numerical replay comparisons.

For full reruns of the main and additional betting batches into separate `results/replayed/` files:

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 .venv/bin/python phase3/code/reproduce.py --full
```

To also regenerate the seeded auxiliary sampling/feature diagnostics:

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 .venv/bin/python phase3/code/reproduce.py --diagnostics
```

The auxiliary command regenerates their named deterministic raw outputs; preserve your own modifications first. Exact main commands are embedded in each JSON `command` field. The original confirmation protocol is `research/CONFIRMATORY_PROTOCOL.md`; the subsequent gate comparison was fixed independently in `research/FOLLOWUP_PROTOCOL.md` before its new seeds were run.

## Data, resource and inference boundaries

Main training uses sampled Bernoulli labels; conditional teacher probabilities are evaluator-only. Evaluation integrates conditional label noise on independently sampled Gaussian inputs, so it is Monte Carlo in X rather than exact population risk. Fresh audit blocks are disjoint within each trajectory, but shared between paired methods at the same opportunity. Main audit budgets across conditions are not nested subsets.

Both continuation and selected growth branches are fitted and charged, including rejected branches. Four candidate probes are optimized where specified. Geometry arithmetic, audit prediction work, final model size, extra diagnostic forwards and evaluator work remain separate. Parameter-example updates are a proxy, not FLOPs or hardware time. Full-pool baselines receive labels offline from the outset and use a different persistent-minibatch optimizer; matched final width is retrospective. No global Pareto dominance or biological specialization is claimed.

Seed-level intervals are descriptive paired Student-t intervals, not multiplicity-adjusted discoveries. Certificates are per controller trajectory; ungated warmup and 600-step tails are outside their guarantee. The ordinary mean gate and unbounded-loss complementary-feature gate are explicitly heuristic. The betting gate uses an established fixed-mixture e-value, not a newly invented statistical result.
