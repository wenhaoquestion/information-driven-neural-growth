# Theory line — third research milestone

The user has explicitly authorized continuing the parent review's recommendations. Continue in this conversation. Keep the goal of small-start, useful, compact adaptive neural training. Technical work is in English; user-facing progress and decisions are in Chinese.

## Decision from the independent round-2 review

Your actual-Adam derivation and diagnostics are valid within their stated scope. The universal coordinate envelope rejected 0/111 candidates, and train-then-delete falsely rejected 27/48 competitive deletions. Preserve both as completed negative results. More independent coordinate-box refinements or artificial optimizer-state examples are not the current priority.

There is an additional scope observation: the actual screening interface already allows an executed continuation and its final loss. The two states in your Adam example have different final continuation losses, while their deletion branches remain at log(2). Consequently, the example only obstructs the specified instantaneous-observation interface; it does not establish indistinguishability under the complete interface actually available to a screen. The whole state is also not proved reachable through actual network training. State this clearly in the new note without rewriting the historical proof.

The experiment line will now test compact fixed-width and discovered-width-from-scratch controls before more controller optimization. This theory line should make a substantive attempt at the information actually useful to finite-step allocation, while remaining independent of that empirical outcome.

## Work scope

Write new work under theory_line_20261011/round3/, with an optional theory_line_20261011/ROUND3.md entry. Preserve prior manuscripts, raw records, hashes and locks. Read your round2 manuscript/INTERFACE/CLAIMS and experiment_line_20261011/round2/PROTOCOL.md, REPORT.md, code/controller.py and INTERFACE.md. The other active research interface is experiment_line_20261011/round3/INTERFACE.md; read it if available without waiting.

Select ONE precise question about paired candidate/continuation trajectories or early candidate ranking. The available observations may include the complete Adam state, the common future batch schedule, an executed continuation, and one epoch of candidate training. Specify which of these are paid for, and predict only the remaining computation. Target local candidate-selection regret or an actionable abstain-and-refit rule rather than requiring every candidate to be classified perfectly.

Define regret with the actual endpoint eligibility constraints and CE plus width penalty. Distinguish: (a) missed eligible winner on the same checkpoint and stream, (b) local score gap, and (c) eventual training/test outcome. A bound on (a) or (b) is not a theorem about (c). The experiment found one missed winner among 96 transfer opportunities; the observed final test improvement after that miss is not a guarantee of harmless errors.

## Required work

1. Formulate and pursue a coupled-trajectory or ranking-gap statement. Exploit shared updates/state where justified rather than enclosing each entire trajectory independently. Explicitly state stability, smoothness, clipping, denominator, state, and finite-step remainder conditions. Select a narrower tractable optimizer/model only with an honest mapping to the real learner. Classical perturbation or smoothness results are tools, not automatic novelty.
2. Perform actual proofs/counterexamples. If the first idea is vacuous or computationally as expensive as full refit, save that result and make one substantive alternative attempt. Keep the claim conditional if assumptions are only measured or unverified. Do not turn the reused structure set into a population certificate.
3. Implement the observable diagnostic and evaluate it at actual saved structural decision states with mixed growth/deletion menus where feasible, using training-side data and full-refit shadow outcomes. Check event/source provenance before using files. Existing final-test results must not tune the theorem, thresholds, or assumptions. If only development states are available, reconstruct bounded new development opportunities and label them accordingly. Report the cost of computing the diagnostic and false exclusions, retained winners, local regret, and how much further fitting it would require.
4. Have an independent critic check both proof and applicability. If no useful positive bound results, finish with a precise negative conclusion and evidence-based stop decision for this branch, rather than a further roadmap or an unconditional impossibility claim.

## Formalization interface

The user has additionally commissioned a separate project-wide Lean verification and consolidated LaTeX/PDF conversation. It owns formal_verification_20261011/. Do not write there. In round3/FORMALIZATION_INTERFACE.md provide stable IDs for every new mathematical claim, exact hypotheses/conclusion, definitions, proof dependencies, original source links, and which claims are conjectural, conditional, refuted, or proved on paper. Include the corrected scope of the round2 Adam example. These declarations aid formal verification; do not call them Lean-verified yourself. Publish hashes of completed sources so the formalizer can take a stable snapshot without waiting for all ongoing edits.

## Completion

Deliver a focused technical note, completed mathematical argument or counterexample, actual diagnostic code and saved results, primary-source comparison where needed, independent criticism/resolution, concise STATUS/CLAIMS/INTERFACE and Chinese decision. A standalone .tex should use the native editor/compiler. Explicitly answer whether any rule can now be adopted, or whether the theory branch should stop. The real contribution should be a useful decision condition or well-scoped failed attempt; packaging alone is insufficient. All work stays local and bounded within the existing resource policy. Begin now.
