# Evidence Interfaces in Repeated Neural Growth

Proposed existing-results manuscript; author review and contribution review pending.
Author: Wenyu Huang. Affiliation: University of California San Diego.

This candidate reorganizes P3 around specified evidence interfaces and trained-learning attribution. It uses P2's observation/realizability distinction as conceptual background and deliberately does not reproduce its independent high-order splitting theorem. The original three manuscripts and all their records remain intact.

## Build

From the project root:

```
latexmk -cd -pdf -interaction=nonstopmode -halt-on-error phase4/publication/evidence/manuscript/main.tex
```

The minimal source archive contains only required author/TeX/bibliography/figure assets and is independently clean-built. Full code and raw data remain in the project, not hidden inside a minimal TeX bundle.

## Evidence scope

All reported experiments in this candidate are inherited P3 results. In this execution, `phase4/experiments/code/recover_phase3.py` reconstructed one full interaction seed63000 betting run (both methods, branches, tails and fixed controls) and matched at rtol1e-9/atol1e-11, excluding timing. Prior comprehensive reconstruction claims are attributed to the archived audit reports rather than represented as newly repeated checks. The new 336-trajectory label-release diagnostic is reported separately.

## Contribution and release decision

Movement identities, variance concentration and conditional fresh-audit validity are standard. The supplied-module separation is an explicit restricted-interface illustration plus empirical study, not a general neural lower bound. Strong new structural-learning primary sources further limit broad novelty. Keep this candidate available for author inspection; do not treat a compiled PDF as evidence that it is independently publication-ready. Integrate genuinely relevant future evidence only after review, rather than create one paper per phase.

Read `phase4/reviews/evidence_primary_source_audit.md`, the adversarial review, `phase4/PUBLICATION_MAP.md`, and `phase4/AUTHOR_REVIEW_REQUIRED.md`. No license or submission decision has been made.
