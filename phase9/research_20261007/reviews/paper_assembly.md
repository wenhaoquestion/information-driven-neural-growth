# Phase 9 standalone paper assembly review

Date: 2026-10-07. Scope: English manuscript assembly, dependency completeness,
claim boundaries, local TeX build, and selected-page visual review. This is
internal review, not external peer review, formal verification, or a priority
assessment.

**Decision: PASS for assembly and local build.** Full-page visual QA remains
the parent/root's final delivery check, as assigned.

## Deliverables

- `manuscript/phase9_weighted_quartet.tex` and `.pdf`: complete 23-page English
  working paper, Wenyu Huang, University of California San Diego, Phase 9
  follow-up, 7 October 2026.
- `manuscript/build.sh`: three-pass build with shell escape disabled.
- `manuscript/README.md`: standalone build and scope notes.
- All supporting TeX inputs and the included PDF figure are in `manuscript/`.
- `qa/paper_build/`: pass logs, source-input hashes, build checker/receipt,
  extracted PDF text, font/PDF metadata, and rendered spot-check pages.

## Mathematical assembly

The paper leads with the arbitrary-positive-weight four-state result:
`rho_stoch <= rho_det <= 1936 r²/(log r)²`, with matching lower order.
The implicit inequality has threshold R >= 128; the `R(log R)²` estimate
has threshold R >= 256. The constants and all mathematical steps match the
reviewed source. Only exposition, citation placement, and cross-references
were adapted. Exact reviewed upper-source SHA-256:

`6da98f955a6cbea3c61f9771a6df3005687826bbe56465522a78b8d6aebaf6f8`.

The complete Phase 8 endpoint lower proof is reproduced with attribution,
including original-weight pair/cell kernels, coverage of noncontiguous
hierarchies, the two-level random-table comparison, strictly positive
whole-real curvature, interior affine lift, and bounded proper-loss
normalization. Its stale unresolved-four-state-gap paragraphs and routine
fixed-weight comparison dependency were omitted. The current upper proof
states the normalized vanishing flat-cost bounds explicitly.

Standalone definitions include oriented Bregman divergence, original-weight
cell distortion, deterministic and stochastic hierarchy prices, channel
direction, no-public-seed convention, equality of stochastic and
deterministic flat optima, and cost inequalities at zero optima. All-capacity
equivalence on exactly four states is stated separately from general N.

The coordinate section includes the full needed upper-comparison lemma from
Phase 8 and defines `V_h(P)` locally, then presents all three obstruction
proofs. The same-generator/same-source comparison product is explicitly
separated from the actual three-state hierarchy price of one. Exact reviewed
coordinate-source SHA-256:

`2b7556bea8f30f567c14450f4600664c47421b052a43ca3abaf8eeaeeb6f016e`.

The restricted indicator-ReLU oracle bridge retains the complete proof and
the unrestricted one-ReLU and birth-only counterexamples. Historical
Phase 6/7 empirical-model paragraphs were omitted to avoid hidden
dependencies. The paper makes no SGD/Adam, sample, learning, continuous-input,
or computational-efficiency claim.

The exact Jacobi endpoint-moment/asymmetry result is an appendix, explicitly
attributed as a classical positive-quadrature consequence. Its stale
weighted-gap heading was replaced. Slot--Laurent 1905.08142 and 2001.11289
and de Klerk--Laurent 1804.05524 appear in the related-work text and
bibliography. The focused audit's access limits and unverified priority are
retained.

## Independent editorial check

A separate `paper_audit` agent performed a read-only assembly audit of the
inputs and main source. It confirmed standalone definitions/dependencies,
stochastic denominators, zero-optimum conventions, matching lower proof,
and removal of stale gap claims. It found no missing citations, inputs,
references, or duplicate labels. Its requested explicit polynomial/degree
assumption in the coordinate lemma and clarification that the general
two-capacity lower witness uses (2,3) were both applied.

An initial generated `\bigl`/`\bigr` escaping issue was repaired in both
the helper and output before the final build. The helper is a provenance
aid for initial source assembly; `build.sh` is the definitive manuscript
build and does not rerun assembly transformations.

## Actual finite evidence incorporated

- 378 exact-rational weighted four-state instances; 12,993 exact kernel
  checks; all 7/6/18 exact two-cell/three-cell/hierarchy configurations.
- Eight same-generator coordinate instances, m = 4 through 512. A selected
  table and the supplied two-panel PDF figure report comparison distortion
  and normalized absolute flat cost, with hierarchy price identically one.
- Orders 96/192 per panel agree within the recorded 2.89e-15; independently
  expanded 100-digit checks at m = 4,16 agree within 2.25e-15 for the four
  basic interval quantities: two coordinate lengths and two directed
  divergences. The independent check does not separately recompute the tiny
  weighted partition costs. Both checks are explicitly described as
  non-interval numerical checks.
- 27 finite indicator populations, 108 oracle states, 81 split/refit
  transitions, 27 unrestricted one-unit Bayes fits, all exact rational.
- The 34 degree-zero-through-33 Jacobi-extremizer floating-point checks
  are reported separately from mathematical proof.

No experiments were run by the assembly agent. These values were read from
the root-owned receipts and code. The manuscript never infers a theorem or
asymptotic rate from finite samples. It does not claim stochastic optimum
certification or neural training.

## Build and layout

Final command: `sh build.sh ../qa/paper_build` from `manuscript/`.
All three pdflatex passes succeeded with `-no-shell-escape`. The final pass
has no undefined reference/citation, overfull/underfull box, duplicate-label,
or missing-character diagnostic. The one expected epstopdf notice records
that shell escape is disabled; the included figure is PDF and needs no
external conversion.

The final PDF has 23 US-letter pages; all reported fonts are embedded and
have Unicode maps. The title and experiment/figure page were rendered and
visually checked at page size: no clipping, broken glyphs, or overlaps were
seen. The parent/root will review all pages. The machine-readable receipt
records source/PDF hashes and diagnostics.

Only the authorized manuscript, paper-build QA, and this review file were
written. All previous phases and research-source proofs were read only.
No remaining assembly blocker is known.

## Final numerical-scope clarification rebuild

The parent/root clarified the independent mpmath check's scope in
`manuscript/coordinate_experiment.tex`: four basic interval quantities only,
not the tiny weighted partition costs. The paper was rebuilt with three
shell-escape-disabled passes after that wording change. The updated
`qa/paper_build/build_receipt.json` and PDF metadata/hashes describe this
final 23-page PDF. No mathematical claim or experiment result was changed.
