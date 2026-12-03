# Phase 8 v2 paper assembly

Date: 7 October 2026. Assembler: internal manuscript agent. Author credit: Wenyu Huang, University of California San Diego.

## Deliverable and source boundary

The complete English paper is `manuscript/curvature_hierarchy.tex` and its compiled `manuscript/curvature_hierarchy.pdf`. All work stayed within the assigned manuscript, review, and QA paths. Imported v0/v1 sources were read and never edited. `fixed_quartet.tex` and `uniform_log_upper.tex` remain byte-for-byte identical to v1. The main v1 source was copied before revision. The complete new proof inserts were copied from `research/extensions/unequal_weights_endpoint.tex` and `research/all_capacity/all_capacity_candidate.tex`, with only editorial title/scope wording changes, plus an explicit all-capacity embedding corollary in the weighted insert. No external publishing, dependency installation, or messages to external parties occurred.

## Mathematical and attribution integration

The title, abstract, scope table, summary theorem, and conclusion present three regimes:

- Equal-weight four-state two-/three-output envelopes: Θ(r/log r), retaining fixed-quartet leading asymptotics and arbitrary-spacing upper proof.
- Arbitrary positive four-state weights: Ω(r²/log²r) versus the existing O(r²) two-capacity upper bound. Fixed positive weights retain Θ_p(r/log r) by a routine comparison; the lower witnesses vary both weights and gaps.
- Arbitrary finite source counts and positive weights: new all-capacity O(r² log(r+2)) upper bound, with explicit constant 256r²(2log(64r²)+1/4). The weighted four-state lower bound embeds by adding the unique one-output level and identity four-output level. This is not described as a new many-budget obstruction.

The old O(r⁴) proof is preserved and explicitly labeled coarse and superseded in all-capacity degree order. No sharp unrestricted-weight order, optimal leading constants, necessary upper logarithm, or priority claim is made. Fixed-generator regularity results remain separately scoped. The curvature coordinate, Markov inequality, Chebyshev localization, outer factorization, and hierarchy-transfer machinery are credited as established. The Gzyl arXiv:2007.15473 title is corrected. The Lin original remains inaccessible; reliance on Großwendt's inspected restatement is explicit. Added related-work entries cover Telgarsky–Dasgupta, Totik, and Nielsen.

Independent internal proof status was confirmed by the parent and audit agents: weighted endpoint proof passed with no required mathematical corrections; all-capacity proof passed a second independent audit. These are internal mathematical checks, not external peer review or novelty certification. Underlying research reviews remain separate deliverables.

## Numerical evidence

`experiments.tex` and both vector PDF figures use the completed, frozen `research/experiments/` artifacts. All 18 deterministic hierarchies are enumerated; stochastic figures are convex lower / feasible upper brackets, not global stochastic optima. The paper reports the endpoint r=16384 bracket [12586.6,12984.7] and normalized OPT₂≈3.84307e−21, OPT₃≈4.68112e−27, with a warning that these absolute costs refer to the original endpoint hull rather than the theorem's separately normalized interior transformation. Numerical agreements are not represented as interval certificates.

The initial endpoint quadrature mismatch 3.65e−6 and its corrected maximum 2.03e−11 are disclosed. The original interior sequence's first admissible n≥2 is 1938 (r=7752); the huge upper-proof constant log K≈1963.986364 is also reported. Sampled endpoint n≤8192 values do not verify all conservative asymptotic sufficient inequalities. Width controls, including failed over-localization, are retained. No training or all-capacity numerical optimization was performed or claimed.

## Build validation

Three passes use `pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error`. Logs are `qa/paper_build/pass1.txt`, `pass2.txt`, and `pass3.txt`; final extracted text is `qa/paper_build/curvature_hierarchy.txt`. Final source hashes are in `qa/paper_build/source_manifest.json`, and build checks are in `qa/paper_build/build_checks.json`.

The complete PDF has 37 pages. The final log has no undefined citations/references, unresolved labels, overfull/underfull boxes, missing glyphs, or LaTeX errors. One expected epstopdf notice reports that shell escape is disabled; all figures are already PDF and no conversion is needed. The parent visually inspected all 37 rendered pages and reported no clipped mathematics, overlapping labels, missing glyphs, or bad page breaks. Front matter, scope, new proofs, experiments, and provenance were coherent. The final frozen numerical reproduction took approximately 31.55 seconds; the manuscript rounds this to about 31.5 seconds. No assembly blocker remains.
