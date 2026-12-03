# Finite representation growth: proposed preprint candidate

Author: Wenyu Huang  
Affiliation: University of California San Diego

This isolated candidate combines two explicitly tracked activities. Publication preparation audits and revises existing P1, corrects the author block, and expands precise prior-work comparisons. New Phase IV research proves a universal four-state bound `2+2 sqrt(3+log(1/gamma))`, closing the previously stated source-mass exponent gap. The editorial-only candidate, its PDF, and its minimal archive are preserved in `research/editorial_snapshot/`. All original project PDFs, source files, and results remain untouched. See `CHANGELOG.md` for the contribution boundary.

## What the theorem says

For a specific full-support four-source/binary-target family with rare mass `exp(-L)`, the best simultaneous deterministic two/three-state hierarchy has total-log-loss ratio asymptotic to `sqrt(L)/(2 sqrt(log 2))`. Arbitrary Markov stochastic refinements improve the leading constant by two, but the ratio still diverges. The new upper bound proves that the worst four-state order is `Theta(sqrt(log(1/gamma)))` for deterministic and stochastic refinements. The sharp worst-case coefficient remains unknown. The absolute losses in the lower construction tend to zero. This is an oracle finite-representation theorem, not a neural training or finite-sample learning guarantee.

## Artifacts

- `manuscript/main.tex`, `sharp_source_mass.tex`, `general_losses.tex`, `references.bib`, `author.tex`: self-contained sources.
- `output/pdf/finite_representation_growth.pdf`: rebuilt candidate.
- `output/source/finite_source.zip`: minimal proposed source archive; no license is selected.
- `results/`: new reproduction of the historical deterministic population calculations.
- `code/`: executable experiment, plotting, reproduction, and archive programs.
- `research/main_review_checks.py`: preserved computational challenges to the older auxiliary inequalities.
- `research/sharp_rate_check.py`, `sharp_rate_raw.jsonl`, `entropy_lipschitz_raw.jsonl`, `sharp_rate_summary.json`: new proof challenges and raw cases.
- `research/plot_sharp_rate.py`: universal-envelope and proof-challenge figure from saved outputs.
- `AUTHOR_REVIEW_REQUIRED.md`: unresolved scientific and release checks.
- `qa/`: local build logs and rendering checks, excluded from minimal archive.

## Reproduce

From this candidate directory, using a Python environment with `requirements.txt` and TeX Live (`latexmk`, `pdflatex`, `bibtex`):

```sh
python code/reproduce.py
python code/package_sources.py
```

The existing project environment can be used from the repository root:

```sh
.venv/bin/python phase4/publication/finite/code/reproduce.py
.venv/bin/python phase4/publication/finite/code/package_sources.py
```

The reproduction uses no sampling in the principal calculation, evaluates all 15 partitions / 18 compatible chains, and saves high-precision values. The optional inequality challenge uses seed 191733, with 2,000 random instances and two explicit degeneracies. The new proof check uses seed 20260914: 4,000 entropy-vector cases, 1,204 four-state distributions and 14 high-precision recalculations. These checks are numerical evidence, not formal proof verification. `qa/reproduce_*.log` and `results/reproduction.json` record actual execution.

No public release, author approval, external peer review, identifier, or acceptance is asserted. Contact fields and license remain for the author's later choice.
