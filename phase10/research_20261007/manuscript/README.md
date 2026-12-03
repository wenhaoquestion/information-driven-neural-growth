# Phase 10 manuscript

`phase10_last_two_capacities.pdf` is the self-contained internal working paper by Wenyu Huang, University of California San Diego, dated 7 October 2026. It proves the last-two-capacities quartet reduction and the uniform-in-source-count polynomial degree order. It does not settle arbitrary prescribed capacities or all-capacity hierarchies.

Build from this directory with the existing local TeX tools:

```sh
sh build.sh ../qa/paper_build
```

The build uses three `pdflatex` passes with `-no-shell-escape`, then copies the PDF here. No package installation or network access is needed. Build logs, text extraction, PDF metadata, input hashes, visual checks, and the final receipt are retained in `../qa/paper_build/`.

The exact reduction and exterior-anchor source proofs are in `../research/upper/top_two_quartet_reduction.tex` and `../research/adversarial/lower_embedding_subtask/uniform_N_far_anchor_embedding.tex`. The latter is the reviewed uniform-in-N construction; the alternate fixed-location proof is not used. The upper analytic estimate and endpoint lower appendix reproduce the inherited Phase 9 arguments with attribution. The manuscript adapts their notation and packaging without changing the frozen scientific sources. The source mapping and SHA-256 hashes are recorded in the build receipt.

The computation section reports the recorded experiments and independent read-only computation review. The assembly process did not rerun or alter those experiments or any Phase 9 file.
