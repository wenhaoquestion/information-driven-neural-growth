# Phase 9 research plan and decision gates

Started 2026-10-07 UTC, continuing the user's explicit instruction to execute deeper mathematical and bounded experimental research. Phase8 v2 and all previous project files remain immutable. All new work is staged here.

## Main question

For arbitrary positive four-state source weights and polynomial curvature of degree at most r, close or narrow the two-/three-capacity hierarchy envelope between Omega(r²/log²r) and O(r²). Do not presume which endpoint is sharp. Investigate both a stronger construction and a stronger uniform upper bound.

Success: a complete proof changing degree/log order, independently reviewed; or a precise counterexample/obstruction that rules out a specific plausible improvement. Numerical trends alone do not settle an asymptotic envelope. Failure: no sound theorem after reasonable explicit attempts; record the attempts and residual obstacle without expanding the claim.

## Actual division of work

- `phase9_degree_gap`: primary construction and upper-bound theory, explicit gpt-6-astra / ultra request.
- `phase9_adversarial`: independent counterexamples and proof attacks; secondary sharpness of each curvature-coordinate comparison coefficient, explicit gpt-6-astra / ultra.
- `phase9_prior_bridge`: targeted primary literature and one exact bridge between nested finite representations and a precisely defined neuron-splitting model, explicit gpt-6-astra / ultra.
- Coordinator: protected-file inventory, integration, exact kernel checks and targeted numerical experiments. No neural training unless a meaningful theorem-to-training interface and purpose emerge within authorization.

Any additional internal subtask is part of the same workstream, not a reason to expand to unrelated research. Requested model parameters are recorded; backend versions cannot be independently attested by the current interface.

## Secondary decision gates

1. All-capacity upper logarithm: distinguish sharpness of the h-coordinate comparison from sharpness of the hierarchy price. A counterexample to a comparison is not a hierarchy lower bound.
2. Neuron connection: produce an exact finite-model equivalence or counterexample, with oracle/optimization and population/empirical assumptions explicit. Function preservation alone guarantees no immediate risk decrease.
3. Normalization: keep both relative prices and absolute normalized excess risks. A vanishing denominator must be reported. Every degree envelope must specify whether weights, gaps, and generators vary.
4. Numerical work: small deterministic/enumerable constructions first, independent arithmetic or quadrature check, all failures retained. Runtime/thread caps and exact configuration logged. No dependencies installed, no external submission/contact, no commit/push.

## Initial hypotheses to test, not results

- The endpoint Chebyshev log² width may be the price of suppressing leakage sufficiently; replacing its tail-mass estimate by the actual weighted middle-cell moment could improve the construction or prove the existing scale intrinsic.
- Choosing the triple on the side where the smaller middle mass is an endpoint may restore a mass-uniform upper-bound argument. Kernel comparisons must hold for all positive masses, including extreme ratios.
- Both factors in the v2 curvature-coordinate comparison may be individually sharp; if so, removing the all-capacity logarithm requires a different transfer argument, not a pointwise uniform improvement of either factor.
