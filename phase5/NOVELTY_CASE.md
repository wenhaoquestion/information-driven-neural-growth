# Falsifiable novelty checkpoint — opened 2026-09-20 UTC

This is a research checkpoint, not an originality certificate. The user-requested briefs were read in full. The actual workspace contains later Phase IV work absent from the handoff summary. All 1,087 pre-existing non-environment files are hashed in `baseline_manifest.json`; no earlier artifact is to be replaced.

## Candidate A: retained information for future structural decisions

Question: can finite retained state support discovery and justification of useful trainable operations selected after observing data?

Provisional claim: an action-dependent recovery radius characterizes whether a future addition can improve risk, with a matching new-sample cost.

Objects/observations/resources: finite input laws, retained label moments, adaptive nonlinear maximization over candidate neurons, fresh full pairs; exact real-valued moments are an observation interface, NOT a bit-memory model.

Nearest result and reduction: the actual Phase IV report already proves the linear-functional radius, residual upper/lower testing order and adaptive confidence-region transfer. Foucart's optimal recovery of nonlinear quantities covers suprema of linear functionals. Gradient-Matching Coresets for Rehearsal-Based Continual Learning already retains gradient embeddings and discusses changed-feature target maintenance. A simple extension from a fixed neuron to the best neuron is not presently a defensible new contribution.

Defeat criterion: write the proposed quantity as a supremum or difference of suprema of linear functionals and instantiate the existing optimal-recovery result. This reduction is being documented by an independent investigator.

Decision: reject the broad characterization as a central novelty claim. Keep the question open only if a genuinely new finite-precision, computational consequence survives.

## Candidate B: data-discovered width through residual spectral directions

Question: can an actual learner discover useful incoming weights and choose width from finite data, with all proposal work charged?

Provisional claim: for centered quadratic neurons on Gaussian inputs, residual spectral estimation finds useful signed rank-one units and provides a stopping/approximation guarantee, against random growth and online fixed-capacity training.

Objects/observations/resources: q_A(x)=x^T A x−tr(A), A symmetric; iid full (X,Y) arrivals; directions learned from samples, not supplied by a teacher; rank controls deployment width; dense statistics, candidate work, replay and optimizer state count as training resources.

Nearest results: GECO (Shalev-Shwartz, Gonen, Shamir, 2011), restricted-concavity greedy low-rank learning (Khanna et al., 2017), quadratic rank-one matrix sensing (Chen, Chi, Goldsmith), and implicit incremental learning in matrix factorization (Li, Ma, Zhang; Jin et al.). Centered Gaussian risk is a Frobenius objective, so rank growth, spectral selection, width-as-rank and ordinary spectral perturbation are inherited. Gaussian rank-one observations do not automatically satisfy ordinary l2 RIP; that shortcut is invalid.

Defeat criterion: derive the algorithm or guarantee directly by writing the neural predictor as a symmetric matrix and applying an established rank-learning theorem. This defeats the broad originality claim even if the experiments work.

Decision: do not call spectral growth new. Use it as a constructive, auditable learning benchmark to separate actual discovery from supplied modules, and test narrower residual-maintenance consequences. Successful training would be a project advance, not by itself external novelty.

## Candidate C: change trainability while preserving the predictor

Question: can an exactly function-preserving structural operation buy a finite-horizon optimization benefit under charged parameter, initialization and compute resources?

Provisional claim: structural reparameterization can introduce useful tangent directions unavailable to continued optimization, beyond splitting at a special checkpoint.

Nearest results: Net2Net/function-preserving network growth, Growing Tiny Networks, existing splitting and higher-order escape work, and recent tangent-geometry/function-preserving depth analyses (current-version checks pending). The workspace's Phase II already studies high-order positive splits, and Phase III already studies complementary action bundles.

Defeat criterion: tangent-space projection or an existing dormant-neuron/identity-insertion theorem gives the proposed conclusion, or competent equal-resource random growth/fixed training removes the effect.

Decision: independent exploration remains permitted; first-order tangent novelty is not assumed.

## Acceptance requirements for any surviving claim

A central claim needs an actual proof/mechanism step not supplied by the closest theorem, a clear quantitative consequence, and a counterexample or empirical result that could defeat the interpretation. Proof correctness, novelty, empirical utility and significance are separate. At this checkpoint no substantial new external theorem has been established. Research continues; this file does not end execution.
