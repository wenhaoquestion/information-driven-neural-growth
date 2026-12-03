# Structural recourse theory milestone

A self-contained fixed-dictionary result on sharp bounded replacement and temporary-width/risk barriers. Complete proofs, an adversarial review, targeted primary-source comparisons, and executed exact computations are included. No trained-network benefit or externally certified novelty is claimed.

## Read

- `manuscript/structural_recourse.tex`: editable standalone English note; opened and compiled successfully in the Codex built-in LaTeX editor.
- `output/pdf/structural_recourse.pdf`: exported English PDF, produced with the already-installed TeX toolchain; no installation required.
- `DECISION_ZH.md`: Chinese explanation and research decision.
- `CLAIMS.md`: inherited claims, candidate failures, proved statements and remaining limits.
- `INTERFACE.md`: exact assumptions, operations, resources, experimental consequences and classical fresh-audit interface.
- `review/ADVERSARIAL.md`: independent mathematical and integration review.
- `research/PRIOR_ART.md`: primary-source scope and nearest-work comparisons.

## Reproduce computations

Run from the project root with its existing environment; dependencies are not installed or changed:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python theory_line_20261011/code/verify_barriers.py
.venv/bin/python theory_line_20261011/research/check_exchange_obstruction.py
.venv/bin/python theory_line_20261011/code/plot_frontier.py
```

The first script uses standard-library exact rational arithmetic and NumPy only for auxiliary independent floating least-squares checks. It overwrites only its own `results/verification.json` and `results/path_barriers.csv`. The independent implementation writes only `research/exchange_obstruction_checks.json`. Plotting reads saved output and writes `results/width_risk_frontier.svg` and `.png`; it does not run a new experiment. Seed 20261011 controls auxiliary subset sampling only. Python 3.12.14, NumPy 2.3.5 and the existing Matplotlib were used.

Expected root counts: 672 exact named subsets, 93,639 exact block comparisons, 24,297 exact global comparisons, 1,275 exact bottleneck graph comparisons, 800 floating least-squares comparisons and 569 nonempty conditioning comparisons. All assertions passed; largest floating risk discrepancy 7.11e-15. Independent counts and precision are saved separately. None of these are statistical confirmations or a substitute for complete proofs.

## Reproduce document

The standalone `.tex` requires no project-specific external files and embeds the plot coordinates from the saved data. Open it with the Codex built-in editor for source and PDF preview; its compiler is the default authoring check. For a downloadable/exported PDF with an existing shell TeX installation:

```sh
THEORY_PDFLATEX=/Library/TeX/texbin/pdflatex sh theory_line_20261011/code/build_pdf.sh
```

The export script runs twice to resolve references. It creates only files under this line's `output/pdf/`. No external assets or BibTeX step are required. PDF pages were rendered with `pdftoppm` and visually reviewed; `results/QA.json` records the final check and source/PDF hashes. The built-in compiler and export compiler are separate successful checks, not assumed to produce byte-identical PDFs.

## Resource and interpretation boundaries

This line used small CPU computations on an M1 Pro with 8 CPU cores and 16 GB memory. Its 14-core Metal GPU was detected but unused; PyTorch was absent. Historical directories and the existing environment were not mutated. All scientific files created or edited by this line stay in `theory_line_20261011/`.

The result conditions on a fixed finite candidate dictionary, exact output refitting, and resident-unit accounting. It does not establish a controller's advantage under a training budget, a theorem for freely moving hidden features, or inevitable failure from an empty model with all candidates initially available. General greedy sparse-selection failures are known; priority for the specific sharp frontier remains unresolved.
