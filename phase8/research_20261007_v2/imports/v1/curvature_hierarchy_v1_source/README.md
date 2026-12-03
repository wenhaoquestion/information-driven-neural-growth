# Curvature Regularity and Sharp Degree Dependence in Optimal Cardinality Hierarchies

Wenyu Huang · University of California San Diego · Working paper v1 · 7 October 2026

## Main result and scope

For nonnegative nonzero polynomial curvature of degree at most r and four equal source masses, the optimal deterministic and stochastic two/three-output excess-risk degree envelopes both have order Θ(r/log r). The upper bound is uniform over arbitrary distinct posterior locations; the lower construction uses one fixed interior quartet. The asymptotic order is sharp, with no claim of optimal leading constants or historical novelty. The accompanying PDF is 25 pages.

The generator varies in the degree-indexed lower construction. The source-size- and weight-independent regularity theorems concern one fixed generator. For arbitrary source counts and positive weights, the proved polynomial bounds remain O(r²) for two capacities and O(r⁴) for all capacities.

## Current contents

- curvature_hierarchy.tex: complete editable main manuscript and bibliography
- fixed_quartet.tex: explicit linear upper bound and compatible-optimizer geometry
- uniform_log_upper.tex: complete sharp-order upper proof, included by the main source
- CHANGELOG_V1.md: result, attribution, scope, and verification changes from v0
- TECHNICAL_REVIEW_V1.md and SECOND_REVIEW_V1.md: complete independent mathematical audits of the new global proof
- FINAL_ASSEMBLY_REVIEW_V1.md: audit of the assembled v1 source, claims, quantifiers, and references
- UNIFORM_LOG_BOUND_PROOF.md: standalone complete proof record
- LOCALIZATION_PRIOR_ART_AUDIT.md: source audit, direct construction attribution, and verification boundaries
- QA_RECORD_V1.md: fresh compilation, structural, font, and all-page visual checks
- previous_reviews/: historical v0 reviews of unchanged results and earlier source audit, expressly superseded where v1 improves the degree bound
- build.sh: portable standard pdfLaTeX build script
- SHA256SUMS.txt: checksums for the source-package files

## Build

A standard TeX Live or MiKTeX installation with pdfLaTeX is sufficient. Keep all three .tex files together, then run sh build.sh. Three passes resolve citations and cross-references. The PDF is written to build/curvature_hierarchy.pdf. Set PDFLATEX to an alternate pdfLaTeX executable if needed. No bibliography processor, image dependency, shell escape, installation, or network access is required by the script.

Required LaTeX packages: fontenc, inputenc, lmodern, geometry, amsmath, amssymb, amsthm, mathtools, microtype, booktabs, array, longtable, enumitem, hyperref, xurl, fancyhdr.

## Status

This is a working paper. Originality has not been established. The included mathematical and assembly reviews are internal checks, not external peer review. The full original Lin et al. article was not retrieved; the augmentation theorem was checked through the cited primary restatements. The squared-Chebyshev localization construction and the outer factorization are credited to their antecedents. A bounded negative literature search does not establish priority.

The conclusions concern optimal excess-risk hierarchy prices. They do not establish large absolute excess loss, total-risk hierarchy price, arbitrary greedy-clustering guarantees, or neural-training guarantees. The original v0 artifacts were preserved, and these explicitly versioned deliverables are a separate revision.
