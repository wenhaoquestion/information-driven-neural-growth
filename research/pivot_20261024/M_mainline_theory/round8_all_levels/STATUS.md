# P09-M8-ALL-LEVELS — completed

Date: 2026-10-25. Dispatch scope: CONTINUE19_FULL_HIERARCHY_JOINT_RESOURCE_ZH.md,
RESUME10. The final control check found current plan
CONTINUE20_FIVE_LABEL_SCALE_ZH.md, which explicitly preserves the original
M8 batch. All three live STOP paths were absent. Only this
round8_all_levels directory was written.

## Delivered result

The fixed-six-state deterministic same-chain 2/3/4/5 TOTAL-risk worst order
is proved to be Theta(sqrt(log(1/gamma))). Four independent flat total-risk
denominators U2,U3,U4,U5, original masses, distinct interior posteriors,
arbitrary noncontiguous cells, and at-most capacities are retained.

Finite upper bound for every feasible 0<gamma<=1/6:

    tau2345 <= (1 + sqrt(log(1/gamma) + 1)) / log 2.

Lawful six-state lower family, minimum mass exactly gamma:

    tau2345 >= (1/(4 sqrt(log 2)) + o(1)) sqrt(log(1/gamma)).

The new common-layer upper proof is complete. The earlier compatible-bottom
gap and D^(2/3) universal bound are superseded. Optimal constants are not
claimed and were not pursued.

## Artifacts

- THEORY.md: full model, finite upper proof, lawful lower interface,
  scope, verification, and one next question.
- RESULT_ZH.md: Chinese result and construction explanation.
- full_upper.md: independently written complete upper proof.
- full_upper_check.md: independent finite-parameter upper check; no
  blocking issue found.
- final_check.md: final narrow review of the main theorem's quantifiers,
  both upper branches, and the lower-interface transfer; no blocker found.
- lower_interface.md: anchor duplication, induced random hierarchy,
  exact flat-denominator transport, and distinct-posterior perturbation.
- coarse_refine.md: additional full-chain subclasses and internal
  refinement compatibility results.
- three_bridge.md: common-refinement and repair lemmas, plus precise
  failed restrictions.
- restriction_check.md: independent check of the fixed-first-merge
  obstruction and its unrestricted escape chain.
- FAILED_ROUTES.md: consolidated limitations and superseded approaches.
- protocol.md: frozen scope and numerical-resource rules.

## Verification and accounting

The two independent upper checks cover the same-half three-cell lemma,
original-scale mass floor, equal aggregate means, the 1/2 boundary,
single-half exactification, insertion of the SAME three-cell level,
four actual total-risk ratios, and all finite feasible gamma. The lower
uses accepted Phase4 stochastic results at their stated interfaces;
old proofs or numerical certificates are not rerun.
The final narrow review of THEORY.md also checked the supremum over sources
with mass at least gamma against the lower family's mass exactly gamma.

Numerical/training runs: 0. Numerical runtime: 0 seconds.
No numerical process was launched and no TRAINING.lock acquisition was
needed. No installation, paid action, upload, or new/contacted user chat.
No M1--M7 or control-file changes. The N9 line was not accessed or changed.
Previous historical costs remain recorded in their original rounds.
Final artifact inventory and local Markdown-link check passed; this
directory contained about 114 KiB of files, well below the 128 MiB cap.

This completed task does not certify external originality, optimal
constants, neural-network training advantages, or project-wide completion
of older final mathematical checks and actual quality/scale/cost evidence.

## One future question; no new batch started

In this same six-state total-risk model, is
tau2345 / max(tau23,tau34,tau45) uniformly bounded, or can it diverge as
gamma tends to zero? Each adjacent price may choose its own chain. The
question isolates the additional cost of sharing middle layers, beyond
all individual adjacent conflicts. The present matching lower already
inherits a two/three conflict and does not settle that comparison.
