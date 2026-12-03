# Round 3 bounded paired-trajectory diagnostic

2026-10-11. Frozen before new numerical diagnostics. Parent's report of one missed transfer winner and its local regret is already known; aggregate final-test outcomes in the required round2 report are exposed but are not used to choose the following formulas, thresholds or assumptions. No test file or test-metric artifact will be loaded. This is retrospective training-side mechanism analysis, not an independent confirmation.

## One question

After every structural candidate has received its first refit epoch and the common continuation has completed both epochs, can candidate-specific paired information support an abstain-and-refit rule with controlled local endpoint selection regret while skipping some remaining second-epoch candidate work?

The actual menu includes continuation, growth4/8 and deletion1/4 under the original constraints. Define eligibility by the exact controller: continuation always; deletion mean CE difference<=.002; growth mean paired gain>.002+.5*empirical_SE. Score is endpoint structure CE+.001*width, ties by width then order. Full-menu winner and selected feasible candidate define (i) omitted full-winner identity, (ii) local score regret, separately from (iii) later selected-path training/test outcomes. No implication about (iii) is asserted.

## Cases and provenance

Use q1 Optical shadow seeds20111000/20111001, all12events each (24 unique development opportunities; q2 duplicates them and is excluded). Also use all eight Pendigits transfer shadow seeds20112200--20112207, all12events each (96 unique opportunities); only fit/structure rows and per-example structure losses are analyzed. Their frozen source/manifests and states/stream hashes must agree before inclusion. Optical has21updates per epoch; Pendigits has41. Complete states are not saved per event, so deterministically replay the frozen controller with observational hooks, verify start/midpoint/final model hashes and shared batch hashes against each saved record, and capture states locally. The replay must not change the selected path or original artifacts. Results remain retrospective original-path local interventions, not new adaptive-policy trajectories.

Copy the frozen controller and its cached-ranker dependencies verbatim under round3/reference. Own data loaders read only official training files and split manifests, no old evaluation runner. Record all input/source hashes. Stop if provenance mismatch occurs instead of silently using approximately matched trajectories.

## First attempt: coupled gradient replay

The executed continuation supplies its actual globally clipped gradient stream in the remaining epoch. Map retained coordinates by resident IDs; zeros initialize the mapped gradient for growth-only coordinates. At the candidate's exact midpoint, pay one gradient on the first remaining minibatch, form its clipped-gradient defect from the mapped continuation, and replay continuation gradients plus that fixed defect, clipped at5, through the candidate's complete inherited Adam state. All candidate parameters, moments and local ages evolve in this surrogate. No candidate future labels beyond the paid anchor gradient are needed by the surrogate, though the continuation already used the known future batches.

Derive candidate-versus-surrogate Adam error conditional on coordinatewise clipped-gradient residual envelopes. Evaluate the universal valid envelope G+abs(surrogate_gradient), with zero residual at the exact first anchored step, and the realized residual envelope from full shadows as an explicitly unavailable-at-screen-time diagnostic. Do not promote shadow residuals to a cheap certificate. Convert coupled parameter errors to nonlinear CE error bars. Also report unbounded point-forecast errors; no tuning of the defect, step count or clipping.

If this first bound is uninformative or requires full-refit-level work to tighten, retain its failure and perform the substantive alternative below.

## Alternative: paired loss curvature and ranking intervals

In addition to existing initial/midpoint losses, pay a structure forward at h1=floor(M/2) of the first epoch for each branch; h2=M−h1. Let d_t be the candidate minus continuation loss vector at common update t. Compute v1=(d_h1−d_0)/h1, v2=(d_M−d_h1)/h2, and Mhat=2*abs(v2−v1)/M. Forecast d_end=d_M+K*v2. Under a genuine bound |discrete second difference of d|<=Mhat over the required latest-prefix-plus-future segment, the rigorous remainder is r=K*(K+h2)*Mhat/2. This measured prefix curvature is a hypothesis, NOT automatically such a bound. Use full shadows only to check endpoint containment and resulting exclusions, not to fit a multiplier or threshold. A violated endpoint enclosure falsifies the proposed operational assumption for that candidate. No claim of completeness from observed containment.

## Selection policy, metrics and cost

Initialize the paid eligible incumbent to continuation. Rank uncompleted candidates by their lower score bound, then width/order. Discard only when certified ineligible or lower score > current incumbent score−epsilon; otherwise complete its remaining epoch and apply the actual endpoint eligibility/tie rule. Main epsilon=0; epsilon=.001 is a fixed local-regret sensitivity, inherited in scale from the original width penalty, not selected by results. Forecast-only zero-radius variants are explicitly heuristic comparators. Always retain continuation.

For each method/epsilon report rejected and refitted candidates, excluded eligible/beneficial candidates, missed full winners, final local score regret, mean/max forecast errors and loss-enclosure violations. A conditional theorem is not an unconditional certificate if its residual/curvature assumption is unverified. State the already-paid first-stage/continuation cost separately; remaining candidate work saved is reduced by gradient anchors, replay, extra forwards, interval calculations and state copies. Original-path shadows/reconstruction are research costs and cannot be counted as deployed savings. Declared work proxies and measured timings have separate meanings.

## Scope, review and stopping

No new independent coordinate-box theory or artificial optimizer-state example is planned. Record the corrected round2 observation scope: the paired initialized states have DIFFERENT final continuation losses, already available to the actual complete screening interface, so they are not indistinguishable under it. Historical round2 records stay unchanged.

A separate critic will review proofs, applicability, provenance and numerical decisions. If no useful positive bound with justified operational assumptions emerges, close this branch with that precise negative result and a stop decision; do not turn it into a further roadmap or universal impossibility. Stable mathematical IDs, exact hypotheses/dependencies and completed source hashes will be supplied in FORMALIZATION_INTERFACE.md for the independent formalizer; no Lean-verification claim.

Resource cap: existing NumPy/SciPy CPU runtime, one numerical thread, no installations; one replay per10saved shadow trajectories plus bounded surrogate/scoring diagnostics, 600s hard wall guard per script and descriptive peak memory. All writes under round3 plus optional parent pointer. No external contact/publication, paid compute, test tuning or writes in formal_verification_20261011/.
