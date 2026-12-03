# Proposed publication-map entries: finite line

Central question: what is the best simultaneous approximation achievable by compatible finite representations under hard output-alphabet budgets?

Recommended unit: standalone finite-representation paper based on P1. No Phase II/III theorem is a prerequisite; no neural experiment is needed to support the finite population claims. All below are publication preparation of existing results, not newly obtained Phase IV theorems.

| ID | Source | Prerequisites | Closest primary source | Destination / treatment |
|---|---|---|---|---|
| F0 | P1 loss/Bregman identity, flat stochastic optimum | Conditional entropy; mixture of deterministic channels | AIB; Banerjee et al.; Gneiting–Raftery | Finite Section 3, background |
| F1 | P1 Theorem 4.1 deterministic part; Lemmas 4.2–4.3; Proposition 4.4 | Exhaustive partitions, rare-mass asymptotics | Kartowsky–Tal III-A Example 1; Arutyunova–Röglin hierarchy criterion | Finite Section 4, main contribution |
| F2 | P1 Section 5 stochastic sharp constant | Two-point Pareto frontier; random function table converse; explicit routing | Standard mixture relaxation; stochastic refinement literature | Finite Section 5, main contribution with F1 |
| F3 | P1 Theorem 6.1 source-mass upper bound | KL/Hellinger comparison; weighted Euclidean reassignment | Chaudhuri–McGregor Lemmas 12/18 | Finite Section 6, sufficient regularity boundary; not sharp |
| F4 | P1 Propositions 6.2/6.3 minimality, robustness, recourse | Finite-coordinate continuity; deterministic label recovery | Known refinement and decision-theoretic viewpoints | Finite Section 6, consequences; no separate paper |
| F5 | P1 Theorem 7.1 convex endpoint-slope extension | Uniform differentiability remainder after choosing rare mass; F1 enumeration | Proper-score/Bregman representation | Finite Section 7, extension; excess-loss only |
| F6 | P1 Proposition 7.2 curvature comparison | Integral Taylor remainder | Standard Bregman geometry | Finite Section 7, boundary/background |
| FE1 | `code/quartet_experiment.py`, original results tables | Known exact population law; arbitrary precision | Analytic F1/F2 | Finite Section 8; rerun in isolated candidate, all 15 L cases |
| FE2 | Scale sensitivity + squared-loss control | Same enumerated source family | No loss-independent claim supported | Finite Section 8; all 10 sensitivity cases and all squared-loss results retained |
| FE3 | `research/main_review_checks.py` | Random distributions + two degeneracies | F3 inequalities | Reproducibility supplement; checks are not proof |
| FX | `research/onset_theorem.md` and exploratory searches | Separate unreviewed contribution line | Cardinality/onset IB literature | Preserve in original repository; excluded from this candidate and source archive |

Proposed title and complete abstract are in `phase4/publication/finite/METADATA_DRAFT.json`. Contact information, license, public identifiers, and release approval are unresolved. Scientific author review is required via the candidate's checklist.

## New Phase IV addition after the editorial-only snapshot

| ID | New artifact | Prerequisites / closest tools | Destination / status |
|---|---|---|---|
| FNEW1 | `manuscript/sharp_source_mass.tex`: scalar log moment and square-root entropy perturbation | Pointwise functional domination (Sason–Verdú III-A/IV-B); elementary differentiation | Analytic lemmas; no independent priority claim |
| FNEW2 | Same file: universal `2+2 sqrt(3+log(1/gamma))` hierarchy theorem and Theta square-root-log corollary | One-sided lighter-point regrouping; FNEW1; existing F1/F2 lower family | New main result integrated in finite Section 6; internally checked, author review pending |
| FNEW3 | `research/sharp_rate_check.py`, raw JSONL and plot script | Complete new proof statements | Actual new mathematical diagnostics: 4,000 vector cases; 1,204 laws; 14 high-precision checks |

This supersedes the old F3 bound in the main narrative while preserving the old proof in the editorial snapshot. It does not create an additional phase-count paper. The finite paper now contains both audited older findings and a separately tracked new source-mass-order contribution.
