# Independent adversarial review of the evidence preprint candidate

Review date: 2026-09-15 UTC. Reviewed `phase4/publication/evidence/manuscript/main.tex`, `theory.tex`, `findings.tex`, `betting_theory.tex`, `betting_findings.tex`, and bibliography. Source locations below refer to the inspected candidate before any subsequent root corrections. This is an independent review, not author approval or a claim that all old experiments were rerun.

## Overall assessment

The central statistical claims are now correctly scoped. Paired Brier identities, Bernstein power bounds, sequential change of measure, conditional fresh-audit validity, and the betting construction are credited as established tools. The disjoint-module result is explicitly an information-discarding example with supplied ReLU modules. The ordinary trained controller is explicitly outside that lower-bound interface. Negative random-proposal and strong fixed-model results are retained. No claim of a superior entropy or information score remains.

I did not find a new substantive mathematical counterexample to the candidate's core proofs. This is a bounded statement about the inspected arguments, not worldwide originality or release readiness.

## Corrections communicated to root

1. **Verification provenance, `findings.tex:1–4`.** “All completed histories pass independent reconstruction” reads as a claim about this preparation's execution, while `main.tex` says that this preparation replays a representative trajectory. Attribute the full reconstruction to the original recorded audit, and separately state the current replay scope. The original records may be valid; the issue is an ambiguous verification claim.
2. **Definition at zero counts, `theory.tex`, shared-evidence proof.** Define the test to reject when a coordinate count is zero. The high-probability proof already excludes this event, but a finite-sample procedure must have an output on every sample path. This has no effect on the displayed rate or constants.
3. **Stopping assumption, `theory.tex`, sequential-testing lemma.** State explicitly that the common stopping rule terminates almost surely under both compared laws (or supply a cemetery-transcript convention). The main module protocol already makes this assumption. Adding it to the reusable lemma removes ambiguity in the stopped decision event.
4. **Residual internal chronology, `main.tex:344–347` and final preparation section.** The first-pilot preservation narrative and “existing-results candidate/new research report” discussion belong in the reproducibility README. A self-contained external manuscript can instead explain the scientific limitation: old audit exclusion is a protocol choice and historical-label release is permitted by the conditional proof. The research record should preserve chronology, but it need not interrupt the scientific argument.

## Nonblocking wording

- `findings.tex` describes a nominal paired interval excluding zero as “significantly better” while correctly labeling all intervals descriptive and not multiplicity-adjusted. “The descriptive paired interval excludes zero in random's favor” is more precise.
- “Realizes useful new capacity” can be stated more concretely as “reaches wider predictors with lower risk than the implemented width-two baseline.” The fixed-width comparison alone does not separate capacity from all optimization and compute differences; the later controls correctly limit that interpretation.
- The exact source-mass or retained-evidence theorem from new research should not be inserted as an allegedly inherited result. The current separation of preparation and new work is appropriate in the records.

## Specific mathematics checked

- Brier variance identity and the noise-dependent lower bound; the nested conditional-expectation projection case.
- The Bernstein MGF and strict sample-size inequality for power. The proof now handles zero variance.
- Pairwise Bernoulli KL bound and the power requirement that prevents a reject-everything controller from violating the lower bound.
- Current-module loss-only observations genuinely hide the changed future coordinate; historical stopping times have identical laws under the pair of environments.
- Shared-batch count threshold and Hoeffding constants: `n=16K epsilon^{-2} log(2K/delta)` gives each conditional decision error at most `delta/(2K)`, and the input-count event is smaller.
- The empirical-Bernstein scaling from a [0,1] variable to paired losses in [-1,1] gives the stated `14/(3(n−1))` range term.
- Betting factors are nonnegative at both implemented thresholds, the fixed mixture is a supermartingale, and shared current audit samples are compatible with a union bound over pairs.
- P3's old e-products are restarted; no claim transfers a product to a changed prediction pair.

## Primary-source spot checks

Huang v2: independently read Theorems 8, 9 and 12 and the complete displayed proof of Theorem 12 in `phase4/sources/huang_2026_v2_candidate.txt`. The updated manuscript citation to v2 and Theorem 12 is appropriate. The theorem concerns compatibility of cost-optimal designs within observationally indistinguishable environment classes; it is stronger than v1's simple pairwise-distinguishability condition. Sections concerning policy-dependent transcript kernels are explanatory boundaries, not upper-bound dependencies here.

Nakatani–Hashimoto v1: read Proposition 1 and its proof plus §2.10. They identify paired Brier component contrasts through observable moments and give the total-risk influence function as the centered paired loss. The candidate's statement that these are related paired decompositions and inference is supported. It should not claim that their exact component decomposition is identical to our movement/noise decomposition; the current wording does not do so.

Amoukou–Mishra–Veloso v1: Lemma A.13 on PDF p.19 is a sound deterministic implication from simultaneous probability-region coverage to current-risk certification, and is a direct overlap with generic retained-region arguments. I do not endorse its broader Theorem 4.3 proof wholesale. Appendix A.6's claim that post-creation leaf labels remain iid given a surviving adaptive current partition needs a selection argument; its assertion that the count is measurable with respect to a creation-history sigma field is not immediate. Appendix A.14 also moves from a coverage-event inequality to an unconditional expectation without an explicit bad-event term. These are identified proof gaps requiring clarification, not a proved disproof of that paper's particular algorithm. The present candidate cites Theorem 4.1 and A.13 without relying on 4.3, which is the appropriate limited use.

## Execution scope

This review read source and mathematical arguments. It did not rerun all inherited neural experiments. The independent numerical work for the new retained-moment note consists of 100 seeded LP/Brier/KL checks, saved separately. The root investigator's new R1/R2 script was also inspected, and a full-old-plus-fresh raw baseline was recommended because R1 pairs are precommitted.

## Correction update

After explicit root authorization, corrections 1–3 above were applied directly to the candidate's `findings.tex` and `theory.tex`. No original research manuscript was edited. The internal chronology recommendation remains a root editorial decision. The current integrated new report and exact later arithmetic-review scope are recorded in `independent_new_report_review.md`.
