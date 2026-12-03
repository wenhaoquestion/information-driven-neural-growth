# The Price of Irreversible Representation Growth

The November 20 continuation implements an online model that can add local experts and evaluates it on two real hourly demand streams. [中文研究入口](SELF_GROWING_MODEL_ZH.md) · [Forecast with a fitted model](research/continuation_20261120/application/shared_offset/README.md)

This repository contains a completed theoretical research manuscript, full proofs, reproducible finite computations, primary-source novelty review, and a Chinese explanation. It follows the revised open-ended briefs in `RESEARCH_TASK_EN.md` and `RESEARCH_INPUTS_EN.md`.

## Main result

Four source states and a binary prediction target suffice for an unbounded price of compatible structural growth under **total Bayes logarithmic loss**. For an explicit full-support family with smallest source mass `w = exp(-L)`, the best deterministic hierarchy has ratio

`rho_det ~ sqrt(L) / (2 sqrt(log 2))`.

The optimum over all stochastic `X -> Z3 -> Z2` refinements with three and two output states satisfies

`rho_stoch ~ sqrt(L) / (4 sqrt(log 2))`.

The paper also proves a source-mass upper bound `10 (2 + log(1/gamma))` for arbitrary four-state sources, an exact vanishing-mass reassignment result, and an excess-loss extension for convex generators with divergent endpoint slope. These are finite-representation results, not a claim about trained neural-network benchmarks. Absolute losses tend to zero in the counterexample.

The four-point merge conflict itself is known from Kartowsky–Tal (2019). The contribution claimed here is its sharp unbounded quantification over **all** hierarchies, the total-risk and full-support construction, the matching stochastic coefficient, and the accompanying boundaries. See the novelty audit for the actual search scope; originality is not an exhaustive historical guarantee.

## Deliverables

- `output/research_bundle.zip`: portable package of the deliverables below, with a SHA-256 artifact manifest; excludes the environment, temporary builds, and downloaded primary-source PDFs.
- `output/pdf/irreversible_representation_growth.pdf`: compiled English paper.
- `manuscript/main.tex`, `general_losses.tex`, `references.bib`: complete LaTeX sources and proofs.
- `中文说明.md`: contribution, proof mechanism, prior-art boundary, and limitations in Chinese.
- `code/quartet_experiment.py`: exhaustive high-precision evaluation of 15 partitions and 18 compatible chains.
- `code/plot_results.py`: all three manuscript figures, including one explicitly labeled schematic, and the numerical table.
- `results/`: saved decimal results, CSVs, precision checks, reproduction record, and PDF QA record.
- `figures/`: vector PDF/SVG and PNG figures.
- `research/novelty_audit.md`: closest primary results, exact locations, searches, verified metadata.
- `research/final_math_audit_a.md`, `manuscript_review_b.md`, `stochastic_audit.md`: independent proof criticism and resolutions.
- `research/main_review_checks.py` and JSON: 2,002 adversarial checks of the positive-bound inequalities, including degenerate posterior support.
- `sources/manifest.json`: primary-source URLs, local archive files, and hashes. Downloaded papers remain in the local workspace; the portable project archive includes their manifest rather than redistributing the papers.

The independent exploration also produced a separate, substantial **proposed** small-rate cardinality theorem in `research/onset_theorem.md`, with `onset_experiment.py`, results, and a figure. It was not folded into the main paper: its novelty search and independent audit are less complete. The main manuscript's claims do not depend on it.

## Reproduce

Tested on macOS arm64 with Python 3.12.14, NumPy 2.3.5, mpmath 1.3.0, SciPy 1.18.1, Matplotlib 3.11.2, and TeX Live 2025 / latexmk 4.86a. No GPU or remote compute is used. The local `.venv` is already prepared. A fresh environment needs a Python 3.12 interpreter and a LaTeX installation providing `latexmk`, `pdflatex`, and `bibtex`.

From the repository root:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python code/reproduce.py
```

If using the existing prepared environment, run only the last command. The reproduction driver performs the main computation, regenerates figures/table, reruns the independent inequality checks, compiles the manuscript, rejects undefined references or overfull boxes, and writes the final PDF. Logs go to `tmp/reproduce_*.log`. The computations are deterministic; no sampling is used in the main figures.

Individual commands:

```sh
.venv/bin/python code/quartet_experiment.py
MPLCONFIGDIR=tmp/matplotlib XDG_CACHE_HOME=tmp/cache .venv/bin/python code/plot_results.py
.venv/bin/python research/main_review_checks.py
latexmk -cd -pdf -interaction=nonstopmode -halt-on-error manuscript/main.tex
```

After any changes, rebuild the portable archive with `.venv/bin/python code/package_release.py`.

Additional preserved investigations, not required for the main paper:

```sh
.venv/bin/python code/exploratory_search_b.py > results/exploratory_search_b.json
MPLCONFIGDIR=tmp/matplotlib XDG_CACHE_HOME=tmp/cache .venv/bin/python research/onset_experiment.py
```

The discovery search uses seed 841 and 150,000 random tables. It is exploratory floating-point evidence, not a proof or a certificate. The positive-bound adversarial check uses seed 191733. Every final figure is generated from saved outputs; none is an invented empirical illustration.

## Verification and interpretation

The main grid has 15 values of `L` through 2048 and 10 posterior-scale sensitivity cases. High precision scales as `ceil(2L/log(10)) + 90` decimal digits. Four cases are rerun with 70 extra digits; excess and total hierarchy prices, mixture lower bounds, and stochastic construction risks agree at all 60 saved digits. This is reproducibility evidence, not formal proof certification.

The stochastic plot brackets the optimum with a proved lower bound and an explicit feasible encoder. It does **not** claim the feasible encoder is a finite-`L` numerical global optimum. The squared-loss control has hierarchy factor one on the tested family. Very rare states are evaluated from their known population probabilities, not learned from a practical finite sample.

The manuscript is self-contained mathematically. The closest papers were inspected beyond abstracts, and reviewers were directed to refute claims and seek equivalent results. A support-condition omission in an auxiliary KL bound was found and fixed. This is an internally audited research manuscript; external peer review has not taken place, and no venue-level acceptance claim is made.

## Remaining scientific questions

The worst four-state dependence on a minimum source mass `gamma` lies between the proved `sqrt(log(1/gamma))` lower construction and the `O(log(1/gamma))` upper bound. Its sharp order is unresolved here. The general-loss theorem is sufficient, not a classification of all proper losses. The theory does not establish a concrete neural implementation or finite-sample learning guarantee.
