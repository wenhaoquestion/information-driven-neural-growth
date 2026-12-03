# Finite indicator bridge: internal review

Date: 2026-10-07. Deliverable: `finite_indicator_bridge.tex`.

The exact population identity is

\[
R(P,q)-R^*=D_\varphi(P)+\sum_Cp_CB_\varphi(m_C,q_C).
\]

It yields equality of deterministic hierarchy price and oracle indicator-leaf growth price, under arbitrary subset splits and exact population refits. A backwards refinement argument covers the manuscript's “at most k cells” convention. Function preservation holds on every admissible finite input; the explicit ReLU implementation also preserves the function on the nonnegative orthant.

The restriction on hidden weights is essential. On one-hot inputs, an unrestricted single ReLU unit with weights equal to the posterior vector realizes the Bayes predictor. The note also gives a two-atom birth-only counterexample and the Phase 6 scalar quadratic overshoot calculation. Scaling explains why a relative-price lower bound cannot guarantee an absolute loss gap under an upper bounded-loss normalization.

Independent checking: the delegated `bridge_check` agent independently derived the risk decomposition, backwards refinement, birth-only counterexample, Phase 6 overshoot, and scaling limitation. The root of this subtask supplied the explicit ReLU implementation and single-neuron reoptimization counterexample; the agent then audited the completed TeX file, including these additions and their input-domain qualifications, and found no mathematical error.

Local sources read: Phase 6 `manuscript/theory.tex`; Phase 7 `manuscript/memory.tex`; Phase 8 `manuscript/curvature_hierarchy.tex`, `unequal_weights_endpoint.tex`, `all_capacity_bound.tex`, and `experiments.tex`. Existing files were not changed. No training, packages, or external writes were used.

No stochastic neural equivalence, finite-sample learning theorem, optimization-cost guarantee, continuous-domain ReLU lower bound, or novelty assertion follows. No mathematical blocker remains for this restricted bridge. It is internal review, not external peer review.
