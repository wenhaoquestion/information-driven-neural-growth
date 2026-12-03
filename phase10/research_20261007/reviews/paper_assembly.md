# Phase 10 paper assembly review

**Verdict: PASS for scientific assembly, build validation, and the recorded visual spot checks.** The parent/root owns the independent full-page visual review and final archive.

The 16-page paper is `manuscript/phase10_last_two_capacities.pdf`, titled *Quartet Reduction and Sharp Degree Bounds at the Last Two Capacities*, by Wenyu Huang, University of California San Diego. It is explicitly an internal working paper with no originality certification, external peer-review claim, or formal-verification claim.

## Scientific integration

- The exact deterministic restriction theorem, complete exchange proof, and fixed-generator all-size envelope identity come from the frozen upper source. Flat-optimum contiguity is proved; no contiguity restriction is imposed on hierarchies. Both flat costs remain exact before common weight normalization.
- The polynomial upper estimate is reproduced in full with the inherited weighted-kernel comparisons, Markov and Chebyshev steps, implicit inequalities, and explicit constant 1936.
- The frozen far-anchor proof is included in full after independent review passed. It proves the uniform-in-N lower order and exact deterministic price preservation for its constructed sources. Its claims are distinguished from general per-instance restriction equality and stochastic equality, neither of which is asserted.
- The original Phase 9 endpoint lower appendix is reproduced with attribution, including the needle tail and maximum estimates, all core pair/triple inequalities, enumeration of noncontiguous quartet hierarchies, and bounded proper-loss normalization. The two-level random-table comparison is also proved.
- The normalized absolute flat-risk bounds are explicit: d^4/16 and d^3/2 for N≥5, and d^4/8 and d^3 for N=4. No positive absolute-risk penalty or uniform lower gap/mass is claimed.
- The tiny-mass padding counterexample includes its full interval proof. Exact finite evidence reports 300 instances, 67,860 compatible candidates covered by compressed exact minimization, 807 optimal-choice checks, 49 prices above one, five padding values, and the strict seven-state example with exact fractions. The finite samples are not represented as universal proofs or stochastic optimization.
- The result is consistently scoped to capacities (N−2,N−1). N=3 has price one; both degree envelopes have matching order for every N≥4. General prescribed capacities, simultaneous all-capacity hierarchies, and learning guarantees remain outside the result.

## Independent assembly audit

A separate read-only manuscript auditor compared the assembled TeX and extracted PDF against the reviewed upper and lower sources and computation review. The verdict was PASS, with no scientific blocker. Its two minor findings were resolved: inherited rho notation is now explicitly identified with the paper's R notation, and the promised source paths and hashes are present in the receipt. The auditor also confirmed resolved references/citations, absence of `??` in PDF text, and the candidate-count formula.

## Build and integrity evidence

The existing local TeX installation completed three `pdflatex` passes with `-no-shell-escape -interaction=nonstopmode -halt-on-error -file-line-error -recorder`. No dependency was installed. Final diagnostics contain no unresolved reference/citation, duplicate label, overfull/underfull box, rerun request, or fatal error. The sole notice is the expected epstopdf shell-escape-disabled warning; no conversion or shell command was required.

`qa/paper_build/build_receipt.json` records the PDF SHA-256, TeX version, page count, all manuscript hashes, and reviewed source hashes. `input_hashes.json` additionally records the independent review and experiment source/result hashes. The verifier confirms 33 labels, 32 references, 13 citations, and seven bibliography entries; each scientific script hash agrees with its saved result metadata. The assembly did not rerun or modify experiments, research sources, or any Phase 9 file.

All 16 pages were rendered at 75 dpi. Pages 1 and 8 were visually inspected during assembly; title matter, theorem text, the exact embedding, and normalization equations are legible without clipping or overlap. `visual_review.json` records the spot-check scope. Full-page inspection is delegated to the parent/root against the frozen PDF.

PDF SHA-256 at freeze: `d870cc80f2f9e1b77cf978a9b6a266b9fbc54b330720a726f9deaf6fe06b306b`.

No remaining assembly blocker. These checks establish internal consistency and faithful integration, not historical priority or formal proof verification.
