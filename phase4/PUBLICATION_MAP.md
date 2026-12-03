# Publication organization and theorem-level decisions

Prepared for **Wenyu Huang**, **University of California San Diego**, 15 September 2026 UTC. This is a scientific recommendation for author review, not approval to release.

## Recommendation

Keep **two scientific lines**. The finite-representation line now has the strongest mathematical increment and should receive the first author proof review. The evidence/realizable-learning line is coherent, but its broader novelty and empirical case remain weaker. Its existing-results candidate and its new-research report are separate review artifacts within the same line. Do not release three papers corresponding to the three old phases, or treat the new report as an additional proposed preprint.

| Line | Review artifact | Scientific center | Recommendation |
|---|---|---|---|
| Finite representations | `publication/finite/manuscript/main.tex`; `output/pdf/finite_representation_growth.pdf` | Sharp deterministic/stochastic constants for an explicit four-state log-loss family; new matching worst-case source-mass order | Standalone candidate. Review complete proofs and targeted priority questions first. |
| Evidence and realizable neural learning | `publication/evidence/manuscript/main.tex`; `output/pdf/evidence_interfaces.pdf` | Specified evidence interfaces, restricted serial/shared comparison, and actual repeated-growth attribution | Self-contained existing-results candidate, primarily P3. Broad novelty is explicitly limited. |
| New evidence work within the second line | `new_research/evidence/manuscript/main.tex`; `output/pdf/retained_evidence_research.pdf` | Retained moments, adaptive use of historical confidence regions, and new audit-release neural diagnostics | Research report for review and selective later integration; not a third recommended preprint. |
| P2 material retained as notes | Original `../phase2/manuscript/` | Observation restrictions and constrained high-order split geometry | Preserve. Do not force these distinct calculations into either paper or recommend another paper without a stronger contribution case. |

The original drafts were read with their included source files, actual code, results, and prior audit records. Entry points are `../manuscript/main.tex`, `../phase2/manuscript/main.tex`, and `../phase3/manuscript/main.tex`. All original files remain intact.

## Finite line: what belongs together

The paper is about **irreversible refinement under hard representation cardinality** with population Bayes logarithmic loss. Its theoretical dependency chain is:

1. Partition/Bayes-loss reduction and the four-state lower construction.
2. Exhaustive deterministic chain characterization and sharp family constant.
3. Random-function reduction and stochastic Markov-refinement converse/attainment.
4. Regularity and reassignment boundaries, including the new universal four-state source-mass bound.
5. The general convex-loss extension as a carefully restricted excess-loss result.

The new Theorem 6.3 establishes, for masses at least `gamma`, a single deterministic hierarchy with factor at most `2 + 2 sqrt(3 + log(1/gamma))` at capacities two and three, including zero-optimum cases and arbitrary finite target alphabet. The inherited rare-state construction supplies the lower order. Corollary 6.4 therefore closes the **worst-case order** at `Theta(sqrt(log(1/gamma)))` for deterministic and stochastic refinements. The universal leading coefficient remains open.

The sharp constants in the title concern the explicit lower family; they are not the optimal universal coefficient. The family's absolute losses vanish. Nothing in the theorem asserts a neural optimization, statistical learning, or entropy-controller guarantee.

This new proof was not part of publication editing. The finished 17-page editorial-only version and its source archive are preserved in `publication/finite/research/editorial_snapshot/`; the current candidate is 19 pages. See `publication/finite/CHANGELOG.md` and `reviews/finite_sharp_rate_discovery.md`.

Closest-source distinctions are documented in `reviews/finite_citation_audit.md` and `reviews/finite_theorem_audit.md`: four-point merge incompatibility is known; logarithmic-loss successive refinement uses a different coding/reconstruction setting; known Bregman and hierarchical-clustering results must be compared under their actual weighting, loss, and admissible-hierarchy assumptions. No worldwide-priority certification follows from the bounded search.

## Evidence line: what survives the audit

| Result or experiment | Assessment | Destination and limitation |
|---|---|---|
| Brier gain, prediction movement, variance identity | Standard algebra and concentration specialization | Background/propositions in the evidence candidate; no novelty claim for the identity. |
| Movement-sensitive fresh-test lower witness | Standard stopped change of measure applied to a specified pair | Complete proof retained; initial distinguishing information must enter the KL account. |
| Supplied ReLU module sequence, serial versus shared evidence | Explicit restricted-interface separation illustrating discarded information | Retained with exact observation restrictions. It is not a general neural-learning lower bound and does not govern the trained controller's full historical data. |
| Empirical-Bernstein and betting checkpoint protection | Established conditional inference | Complete implementation-specific proofs retained and attributed. Per-trajectory guarantee, not a guarantee over every reported seed/method together. |
| Existing repeated-growth runs, gate change, fixed controls | Useful trained-learning attribution with negative outcomes | Main empirical content of the prepared evidence candidate. Current representative replay is distinguished from inherited full-audit records. |
| P2 activation-only indistinguishability | Narrow access-restriction witness | Conceptual context only; no repeated theorem needed as a dependency. |
| P2 constrained singular split expansion | A mathematically separate local geometric calculation | Preserve as a note. Closest dormant-unit/splitting sources prevent a broad new escape-principle claim. |
| New completed-audit release | Standard conditional-validity corollary plus actual diagnostic | New research report. It improves later fitting in these tasks without establishing an information-guided growth advantage. |
| New retained-moment ambiguity and residual testing | Complete finite-interface synthesis of optimal recovery, control variates and testing | New research report. Exact moments are an ideal information resource; historical estimation error and adaptive selection are priced explicitly. Major external novelty remains unestablished. |

The evidence candidate deliberately preserves adverse controls and makes no claim that residual proposals generally outperform random proposals. The new experiment strengthens the data-use diagnosis, but larger fixed learners retain a risk advantage on the interaction and radial tasks. The result supports a more careful resource question, not unconditional superiority of structural adaptation.

## Primary-source verification and scientific review

- `reviews/evidence_primary_source_audit.md`: eleven version-specific primary comparisons, including Cascade-Correlation, AdaNet, Splitting Steepest Descent, Growing Tiny Networks, sequential testing, betting, and current 2026 structural/evidence work.
- `research/independent_source_audit.md`: retained-moment/control-variate comparisons, exact overlaps, and limits of the independent review.
- `research/independent_sharp_rate_review.md`: independent adversarial check of the new source-mass theorem.
- `research/independent_evidence_review.md`: original evidence theorem assumptions and corrections.
- `research/independent_new_report_review.md` and `reviews/integrated_experiment_review.md`: integrated theory and experiment review.

Source identities and theorem locations were checked at the documented versions. The 2026 Zijie Huang reference remains attributed to **Zijie Huang**; it is a cited external work, not the project author. Its actual version 2 was retrieved and selected theorem/proof locations inspected; no complete verification of that long manuscript is asserted.

## Release preparation boundary

English source, PDF, minimal source bundles, draft metadata, raw evidence and scientific checklists are local. Category suggestions are provisional. No license, identifier, contact details, submission date or acceptance is chosen. The author must review the scientific materials and separately authorize any public release. Live submission-policy and portal-specific requirements should be checked only when preparing an authorized release; this work makes no claim that they have been completed.
