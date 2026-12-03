# Finite candidate: precise handoff

## Outcome

The standalone preprint candidate is complete for the author's scientific review: **Irreversible Representation Growth under Logarithmic Loss: Sharp Four-State Constants and Source-Mass Order**, by **Wenyu Huang**, **University of California San Diego**. It uses the supplied author block and includes complete proofs, English LaTeX, a 19-page PDF, executable calculations, raw outputs, plotting code, and a Chinese explanation. Public release has not occurred and is not approved.

## Publication preparation versus new science

Publication preparation audited the existing finite-representation manuscript and its included proofs, corrected attribution, reproduced the existing results, and expanded the primary-source comparison. Its completed 17-page PDF, sources, and 9-file minimal source archive are preserved in `research/editorial_snapshot/`. Original project sources, PDFs, results, and research records were not modified.

New work closes the source-mass exponent gap left open in that manuscript. For every four-state source with masses at least `gamma > 0` and any finite target alphabet, Theorem 6.3 constructs a deterministic two/three-state hierarchy with simultaneous excess-loss and total-log-loss factor at most

`K_gamma = 2 + 2 sqrt(3 + log(1/gamma))`.

The theorem includes zero-optimum cases. Its proof combines a square-root entropy perturbation inequality with a one-sided regrouping operation. Corollary 6.4 and the existing lower family establish the worst-case order `Theta(sqrt(log(1/gamma)))` for both deterministic and stochastic refinement. This is a sharp **order** result; the universal optimal leading coefficient and extremal family remain unknown. Independent priority is not claimed for the scalar inequality or the gradient method.

## Principal deliverables

| Artifact | Location relative to this directory |
|---|---|
| Current 19-page PDF | `output/pdf/finite_representation_growth.pdf` |
| Current minimal source ZIP, 11 files | `output/source/finite_source.zip` |
| Main manuscript | `manuscript/main.tex` |
| Complete new proof | `manuscript/sharp_source_mass.tex` |
| Contribution provenance | `CHANGELOG.md` |
| Author review checklist | `AUTHOR_REVIEW_REQUIRED.md` |
| Chinese explanation | `中文说明.md` |
| Reproduction entry point | `code/reproduce.py` |
| New mathematical diagnostics | `research/sharp_rate_check.py` |
| New plotting script | `research/plot_sharp_rate.py` |
| Preserved prior editorial candidate | `research/editorial_snapshot/` |

The full initial derivation and audit records are in `../../reviews/finite_sharp_rate_discovery.md`, `finite_theorem_audit.md`, `finite_citation_audit.md`, and `finite_publication_map.md`.

## Executed verification

- The original 15 scaling cases and 10 sensitivity cases were rerun, evaluating all 15 partitions and all 18 compatible deterministic chains. The three principal numerical outputs reproduce historical files byte for byte; see `results/historical_comparison.json`. Four selected original cases were also recomputed with 70 additional decimal digits and agreed at the 60 stored digits.
- The original auxiliary checks were rerun on 2,000 random cases and two explicit degenerate cases, seed 191733.
- New checks executed 4,000 entropy-vector cases, 1,204 four-state laws with target sizes 2–8, and 14 high-precision recalculations at 90 decimal digits, seed 20260914. All assertions passed. Full raw inputs and outputs are saved in `research/entropy_lipschitz_raw.jsonl`, `research/sharp_rate_raw.jsonl`, and `research/sharp_rate_high_precision.json`. These are proof diagnostics, not neural-training replicates and not a replacement for proofs.
- The root agent separately reconstructed the new argument. An independent adversarial theory agent read the full discovery note and final LaTeX proof, checking the scalar inequality, continuity at zero entropy, regrouping source term, empty-cell repair, zero-optimum cases, total-risk transfer, and stochastic corollary. No defect remained identified. This is internal review, not author verification or external peer review.
- Full reproduction passed; `results/reproduction.json` records its commands. A subsequent wording-only clarification was rebuilt separately; `qa/final_build.json` records the current PDF hash. The 11-file archive was clean-built successfully with no undefined references, overfull boxes, missing characters, or LaTeX errors; see `output/source/clean_build.json`.
- All 19 PDF pages were visually inspected; the title, theorem, and new diagnostic figure were inspected individually. The wording-changed pages were rerendered and reinspected. See `qa/pdf_qa.json`.

Current PDF SHA-256: `16857d6aecadf1f01287f950e8127e203824af95b673a066e31d1d520f902a5e`.

Current ZIP SHA-256: `f985b734369764679a5322d414ff9609d1b04edfa83a34ff132f03d856b01abb`.

## Scientific limits and next review

The theorem concerns oracle finite-state representation refinement. It does not itself establish neural training performance, a finite-sample adaptation guarantee, or success of an entropy-based splitting algorithm. The lower construction has vanishing absolute losses despite divergent ratios. The new experiment figure distinguishes a proved universal envelope from evaluated values on one family; no numerical universal optimizer is claimed.

Closest-primary-source inspection includes logarithmic-loss successive refinement, hard/soft information bottleneck clustering, information-theoretic co-clustering, Bregman clustering, hierarchical-clustering price, and bounded-likelihood-ratio divergence comparisons. The newly emphasized No (2019) theorem concerns a different coding/reconstruction setting. No equivalent matching four-state hierarchy-rate theorem was found within the documented search. The author should still inspect broader weighted-entropy and hierarchical-quantization literature before claiming priority. The scientific checklist records uncompleted author verification explicitly.

No license, email, ORCID, advisor, coauthor, funding source, or other affiliation was invented. No disclosure or related acknowledgment was drafted. No external release or communication was performed.
