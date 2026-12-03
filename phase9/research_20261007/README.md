# Phase 9 research release — 2026-10-07

Wenyu Huang, University of California San Diego. Internal working paper; not external peer review, priority certification, or a submitted paper.

The arbitrary-positive-weight FOUR-STATE hierarchy-price gap is closed. For curvature degree at most r≥2, capacities 2/3 have deterministic price at most 1936r²/(log r)²; stochastic price is no larger. Together with the matching Phase8 endpoint construction reproduced in full, both worst-case envelopes are Θ(r²/(log r)²). Weights, gaps and generators may vary with degree. Arbitrary source-count orders remain unresolved.

The release also proves a same-source Ω(r² log r) obstruction for the global h=∫√g partition-comparison method, on a three-state source whose actual hierarchy price is one; and an exact restricted indicator-ReLU oracle-growth equivalence with explicit nontransfer counterexamples. The Jacobi endpoint-moment appendix is a classical consequence, not a new hierarchy theorem.

Entry points:

- `output/pdf/phase9_weighted_quartet.pdf`: complete 23-page English paper.
- `output/pdf/phase9_result_zh.pdf` and `PHASE9_RESULT_ZH.md`: complete five-page Chinese report.
- `reviews/`: independent mathematics, coordinate, Chinese/numerical and assembly reviews.
- `research/experiments/README.md`: actual computation scope and reproduction.
- `research/prior_art/FOCUSED_SOURCE_LEDGER.md`: primary-source evidence and access limits.
- `qa/pdf_review.json`: final PDF checks.
- `qa/preexisting_manifest.json`: 3,285 preexisting project file hashes, including Phase8 v2.
- `FILE_INDEX.md`, `qa/review_bundle_manifest.json`: frozen scientific archive inventory.

Build with `manuscript/build.sh` using the existing TeX installation; the Chinese builder `qa/build_result_pdf.py` uses existing Pandoc/XeLaTeX and Mac fonts. No installation is required as part of delivery. Four topical agents were explicitly requested as gpt-6-astra, ultra; child reviews inherited configuration. Backend identity and the coordinator model cannot independently be attested by this interface.

The stage is independent of old project files. Later Library and non-replacing project-install receipts are outside the frozen ZIP to avoid circular hashes: `qa/library_delivery.json`, `PHASE9_HANDOFF.json`, `qa/source_install_receipt.json`. Original files are verified before and after installation. No commit, push, external submission, third-party contact, or neural training was performed.
