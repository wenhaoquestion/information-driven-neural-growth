# Phase 8 v2 manuscript

**Polynomial Curvature and Weight Dependence in Optimal Cardinality Hierarchies**  
Wenyu Huang, University of California San Diego. 7 October 2026.

Open `curvature_hierarchy.pdf` for the complete English paper. The main source includes the unchanged v1 equal-mass proof inserts, full new weighted-endpoint and all-capacity proofs, and a numerical section using the completed companion experiments. `verified_sources.bib` preserves the checked bibliographic ledger; the paper uses an inline bibliography and needs no BibTeX pass.

Rebuild in an existing TeX installation:

```sh
sh build.sh
```

This performs three `pdflatex -no-shell-escape` passes and writes logs in `build/`. It installs nothing. The original validated build logs and source manifest are in `../qa/paper_build/`; the assembly record is `../reviews/paper_assembly.md`.

The experiments, source code, numerical checks, CSVs, and retained failures are under `../research/experiments/`. The paper distinguishes computed deterministic optima from numerical stochastic brackets, reports normalized denominator scales, and makes no neural-training or publication-priority claim. The two new proofs passed independent internal checks; this is not external peer review.
