# Phase 7: mathematical boundaries for growth, information and memory

Author: Wenyu Huang, University of California San Diego. Working research increment, 2026-10-07. No institutional endorsement, additional affiliation, email or publication status is implied.

## Start here

- `output/pdf/phase7_working_paper.pdf`: English, complete definitions and proofs, two principal mathematical tracks and a classical information-theory appendix.
- `output/pdf/phase7_decision_zh.pdf`: Chinese decision note with assumptions, relationship to actual Phases 1–6, prior art, two-week gates and stopping criteria.
- `PHASE7_DECISION_ZH.md`: editable source of the Chinese note.
- `manuscript/main.tex` and included TeX files, `references.bib`, `author.tex`: self-contained English manuscript sources.
- `SOURCE_INDEX.md` and `qa/source_evidence.json`: earlier project evidence with precise paths and SHA-256 identities.

## What was established

For centered quadratic empirical residual queries over every symmetric matrix and intercept, the query information is exactly the label quadratic moment plus raw input moments of orders two and four. Write p=d(d+1)/2, q=binomial(d+3,4), D0=p+q and D=2p+q. For fixed unweighted n>=D0, the minimum continuous summary dimension for universal exact decoding is D, or D0 extra coordinates if the label moment is separately supplied. At d=12 these are 1521 and 1443. The local compact-family finite-bit precision bounds match in their leading D log2(1/epsilon) term for fixed d,n and local radius. These are not fixed-tolerance d^4 memory, Gaussian average-case, or learning-benefit lower bounds.

A second self-contained result constructs one fixed symmetric smooth strictly convex generator, finite endpoint slopes and bounded smooth strictly proper losses, for which four equally likely source states have unbounded optimal excess-risk hierarchy price. At integer j>=16 the deterministic price is exactly (j*j-j+8)/(2*j+4), while the stochastic price is asymptotic to j/4. The very same instances have total-risk prices tending to one. The result is a loss-assumption boundary, not a large absolute-loss or training-hardness theorem.

A classical covariance-sketch bound is transferred to uniformly approximate empirical queries. The information appendix proves standard Bayes identities and elementary examples, notably the forgetting term for nonnested representations and a zero-output ReLU birth with increased hidden label information but unchanged current prediction risk. No novelty is claimed for those classical principles. Prior-art limitations are explicit.

## Branches and independent checking

- `research/memory/`: full branch proof, qualified model table, exact rational checks and results. `reviews/memory_cross_review.md` records independent review and its resolved local-domain correction.
- `research/finite/equal_mass_counterexample.tex`: final finite result. `equal_mass_route_report.md` and `equal_mass_check_results.json` provide the decision and exact rational enumeration. `reviews/equal_mass_independent_review.md` verifies all principal steps, including stochastic upper and lower bounds.
- `research/finite/smooth_generator_counterexample.tex`: earlier Shannon-copy proof retained as research history. Its separate review remains in `reviews/finite_independent_review.md`. It is not the final paper's main finite theorem.
- `research/finite/literature_audit.md`: primary-source comparisons and remaining access gaps. The original `route_report.md` is the earlier candidate report and explicitly points to its strengthened successor.
- `research/sketch/query_approximation.tex` and `reviews/sketch_review.md`: direct approximate-query corollary and factor/norm review.
- `research/information/`: classical toolbox, proof source, standalone rendering and precise literature scope. Independent review is summarized in `reviews/information_review.md`.

The checks use only existing Python standard-library arithmetic and local TeX tools. They verify finite algebra and implementation of enumeration, not infinite smoothness or asymptotic theorems. Full proofs are supplied; internal review is not external peer review. No new neural training, installed package, experiment sweep, third-party contact, submission, commit or push occurred in this increment.

## Reproduce the artifacts

Use the existing local TeX/Pandoc installation. `python3 qa/build_working_paper.py --output-dir <new-empty-directory>` compiles the English sources without editing earlier phases. `python3 qa/build_decision_pdf.py` renders the Chinese note with existing Songti SC and Heiti SC fonts. The finite and memory `check_*.py` scripts use the Python standard library. Saved results and final logs are included, so no rerun is necessary merely to read the findings.

## Provenance, authorization and preservation

The current authorized task is a pure-mathematics/information-theory continuation after Phase 6, including creating a separately staged Phase 7 and installing it as a new increment after completion. All prior project material was read-only. Proposed future learning experiments in the Chinese note were not executed.

New delegations explicitly requested GPT-6 Astra with Ultra reasoning; the tool accepted those configuration requests. This environment provides no independent runtime model-identity attestation. No lower-tier model was requested. The final response must preserve this distinction instead of certifying an unobservable runtime identity.

The original project is `/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应`. Staging is `/Users/question/Documents/Codex/2026-10-06/task/phase7_work`. The protection baseline contains 2,960 preexisting files and 3,918,364,505 bytes, excluding the existing virtual environment, Python cache files, `.DS_Store` and the new phase7. It includes Phase 6. No Codex session directory was read. No UI conversation metadata was edited.

`qa/release_manifest.json` freezes the new increment after all writers finish. `qa/source_install_receipt.json` is generated only after the copy and byte checks succeed; it records the actual installed path, identical copied hashes and unchanged protected files. Staging is retained. Existing nonempty destinations are never replaced. Library deliverables and exact identities are recorded in `qa/library_delivery.json` after successful saving.

The review ZIP is a portable subset containing manuscripts, decision sources, PDFs, source index, branch proofs, references, arithmetic checks and internal reviews. Large visual QA page renders and prior-phase datasets are kept locally and excluded from that ZIP. Full release/install and Library receipts are generated later and therefore are not claimed to be inside the earlier ZIP.

Remaining research limitations: no novelty priority certification; no full generator classification; no sharp all-source Shannon coefficient; no small-n exact memory classification; no useful uniform finite-precision lower bound at fixed tolerance; no new population-learning guarantee. Lin 2010, Plaxton 2006 and Großwendt primary full texts retain access gaps listed in the literature audit.
