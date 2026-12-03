# Curvature Regularity and Polynomial Degree in Optimal Cardinality Hierarchies

Wenyu Huang · University of California San Diego · 7 October 2026

## Contents

- `curvature_hierarchy.tex`: complete editable manuscript, including the bibliography
- `fixed_quartet.tex`: included proof of the arbitrary-spacing linear degree bound and its equally spaced refinement
- `TECHNICAL_REVIEW.md`: full curvature-specific mathematical review, including the superseded preliminary beta-kernel construction
- `FINAL_ASSEMBLY_REVIEW.md`: independent check of the final theorem statements, proofs, constants, quantifiers, references, and attribution
- `PRIOR_ART_AUDIT.md`: bounded primary-literature audit with verification boundaries and source links
- `QA_RECORD.md`: final compilation, structural, font, and all-page visual checks
- `build.sh`: a standard pdfLaTeX build script
- `SHA256SUMS.txt`: checksums for the files in this source package

The accompanying PDF contains 21 pages. The main degree result is Ω(r/log r) ≤ Cᵣˢᵗᵒᶜʰ ≤ Cᵣᵈᵉᵗ ≤ 384r + 1728 for four equally weighted source states and arbitrary posterior spacing, where r is curvature degree. The lower construction uses fixed interior posteriors. The logarithmic gap remains open.

## Build

A standard TeX Live or MiKTeX installation with pdfLaTeX is sufficient. Keep both `.tex` files together. From this directory run `sh build.sh`, or run `pdflatex curvature_hierarchy.tex` three times to resolve cross-references. The PDF appears in `build/` when using the script. There is no external bibliography processor, image dependency, shell escape, or network requirement.

Required LaTeX packages: fontenc, inputenc, lmodern, geometry, amsmath, amssymb, amsthm, mathtools, microtype, booktabs, array, longtable, enumitem, hyperref, xurl, fancyhdr.

## Status and scope

This is a working paper. Originality has not been established. The included mathematical and assembly reviews are internal checks, not external peer review. The full original Lin et al. article was not retrieved; the augmentation theorem was checked through the cited primary restatements. Classical ingredients and the supplied Phase 7 predecessor are attributed in the paper. The results concern excess-risk hierarchy prices and do not establish large absolute loss, total-risk price, or training guarantees.

The source bundle is limited to this paper and its supporting review. It contains no unrelated experimental or residual-memory material.
