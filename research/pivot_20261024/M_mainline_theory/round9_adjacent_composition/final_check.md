# M9 final narrow analytic check

2026-10-25. Reviewed the current `THEORY.md` against `threshold_sets.md`, `interval_witness.md`, `interval_witness_review.md`, `composition.md`, `counterexample_route.md`, and `interval_composition.md`. No blocking mathematical issue remains in the reviewed statements. The main uniform constant-versus-divergence question remains open, as the manuscript states.

## Corrections made during this check

Three missing explicit qualifications were identified and are now present in the main manuscript:

1. The adjacent-price minimization explicitly imposes |P|<=k and |Q|<=k+1. The full-chain capacity convention is also stated.
2. The pair-insertion full-chain corollary assumes P3 belongs to A3(t), so both its own three-cell risk and its coarse extension are controlled.
3. That factor-two corollary explicitly excludes the exceptional two-pair configuration. In the exception, the more limited ancestor-dependent repairs in `composition.md` apply; an unconditional full factor-two conclusion is not claimed.

The corrected passages were read back from `THEORY.md` before completing this review.

## Findings by argument

- **Exactification and threshold criterion.** The downward construction maintains that each new level refines its corresponding old level. It therefore preserves the complete nesting and decreases each risk separately. The extension-set edge criterion is an equivalence for the unrestricted exact model, and exactification connects it to the requested at-most model. Mere nonemptiness of A3(T), B4(T), and a separate affordable middle edge is not used as a compatibility theorem.

- **Adjacent interval theorem.** The main text accurately reproduces the independently checked positive-weight argument: a single adjacent merge orders the parent reports; the frozen affine losses have ordered slopes; deterministic minimum-loss assignments and refitting produce interval leaves and parents; ordered ties, empty cells, and interval exactification are handled. The factor-two conclusion comes from minimizing the normalized sum. It does not assume that the minimax optimum is supported by that sum, and it does not intervalize a complete four-level hierarchy. The accepted cheapest-aggregate-pair interface was not re-audited.

- **Containment and residuals.** Both exchanges require whole-cell containment, rather than intersection. Their risks are bounded by t(U3+U4) and t(U2+U3+U4), respectively. Applying them to interval adjacent witnesses of threshold 2T yields 4T or 6T only when the stated certificates exist. The shared-parent interval failures are exactly the three listed local patterns, up to reflection. The shared 3+3-parent case is covered. None of this proves that a shared parent or a valid certificate can always be selected.

- **Pair insertion.** An exact-four partition has one triple or two pairs. Outside the stated exception, a pair disjoint from the inserted pair can be retained inside an old P3-cell, and its Jensen gap is at most the old excess. This proves the additive risk bound while preserving P3. If the new pair meets both old pairs, all four atoms lie in one P3-cell, so the exception is necessarily 4+1+1. The main factor-two full-chain corollary now includes all required hypotheses. The stronger auxiliary repair in `composition.md` correctly handles the fine 3/4/5 chain by using two whole B4-cells inside the four-atom cell; it does not silently preserve an old two-cell ancestor. The 5+1-parent factor-three repair and the remaining crossed 4+2 interval configuration are distinguished correctly.

- **Minority-mass exchange.** Evaluating the two-cell KL objective at the smaller report makes the omitted KL term nonpositive, giving J(D,F)<=(x/y)H_F. In the displayed six-state application, the new three-cell risk differs by exactly d_DF-d_FB, the four-cell risk is H0+d_AE+d_DF, and the five-cell risk is H0+d_DF. The same coarse ancestor is preserved. Comparing H_F to H0 and the actual U_k proves max(t,c,1)+kappa. The heavy-anchor asymptotic interpretation remains limited to the explicit hypotheses of its auxiliary corollary.

- **Three-cell guard inequality.** The main proof matches `interval_composition.md`. With u=H/R, S=R/Z, and c0=2 log 2, one has 0<u<=1 and uS>=c0. Both pair choices give the claimed constant times sqrt(HR); the low-pair argument uses a monotone entropy upper bound only within its valid range z<=M. The result excludes the specific simultaneous guard requirements H=O(w), R=O(rw), and every pair Omega(rw). It is not asserted to exclude all counterexample mechanisms.

- **Unresolved status and next question.** Sections 7–8 preserve the original six-state, binary Shannon, total-risk, unrestricted-deterministic objective. They claim neither a universal C nor a divergent-ratio family. The next question is a stated remaining subproblem about shared coarse ancestors and the three interval crossing patterns; it allows replacement of the ancestor and does not impose exact flat-layer retention. It is not presented as equivalent to the entire unresolved problem.

## Scope and cost

This is a narrow internal analytic check of new M9 arguments and their presentation. It does not re-open M1–M8, certify external originality, establish neural-network benefits, or discharge the project's separate final-verification obligations. Numerical/training runs and numerical runtime: zero. Only this review note was written in this subtask.
