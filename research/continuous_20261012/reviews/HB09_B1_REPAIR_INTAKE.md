# HB09 B1 arbitrary-logit repair intake

Snapshot: 2026-10-13T08:18:28.833733+00:00. STOP absent; CONTROL active. Read/hash/source/receipt review only; no compiler or replay execution. The earlier HB09 report is preserved as the pre-repair snapshot.

**Accept the v2 repair as an exact closure of the previously reported arbitrary-fixed-logit gap, for staged integration.** It is no longer correct to describe that domain gap as present in this bound v2 source. No canonical parent count or unified checkpoint credit is granted here.

- Original B1 statement hash: `3f8f1ac0716f10e8c766d335ee8acd22b585e6d82578253e892405e325d20f64`.
- v1 source hash: `287276ca6c9a2ede0be3d8bf219f00e206fbd3aaffd3f2be9a8ad50d56d68461`.
- v2 source hash: `7d183ff0c1fcc797a6bdb7105ab095d6ef2e940781dc334799ed76b73a3a9488`.
- v2 manifest hash: `32e9a25c66fc7eed36154b7800705362be3c2a6b51fe9a8dc64d15d647321876`.

The exact source diff adds only the `FrozenBirthLoss` import and the two-theorem `ArbitraryFixedLogits` section. The prior spectral proof and network-specific wrapper are byte-preserved otherwise. `fixed_logits_single_sgd_derivative` now explicitly quantifies arbitrary `Z0`, `v` and scalar alpha, and derives the derivative of the actual `FrozenBirthLoss.loss` along `-eta*alpha*M*v` as `-alpha*coefficient M v`, where M is the actual fixed-logit residual moment. Its proof specializes the accepted general path derivative and proves the finite-sum squared-norm algebra. It assumes no network realization of `Z0`. Alpha may be instantiated separately for each candidate and is held fixed along eta, matching the source.

`fixed_logits_sgd_spectral_maximum` now quantifies arbitrary `Z0` and every real radius r, derives an actual top Gram eigenvector, gives its true unclipped CE derivative, and dominates every competitor of norm |r|. Existing all-matrix optimality for any unit top Gram eigenvector remains available. No optimizer change, clipping-optimality claim, orthogonality requirement, nonzero-matrix assumption or norm-scaling change is introduced. Arbitrary incoming indices retain the augmented bias coordinate by the same instantiation as before.

Strict source compilation at 08:13:58Z exited 0 in 14.7975 seconds, binding the exact v2 source and recording unchanged input. Full copied-source type/axiom export at 08:14:29Z exited 0 in 9.8166 seconds. All 17 exported types match the raw log and use only `propext`, `Classical.choice`, `Quot.sound`; the two new types directly expose arbitrary `Z0`. The audit contains the exact frozen source prefix. All 19 v2 manifest files and all 12 external project source bindings match. The initial draft-path command failed, then the same mathematical source compiled successfully from its correct project path; no proof weakening occurred.

This discharges the specific source-fidelity concern in the pre-repair report. The combined B1 package is now suitable for the formal owner's unified integration and full-parent assessment with previously accepted Adam, block, clipping, support-count and limit components. Parent unified type/axiom validation, completed fresh replay, registry fidelity and immutable checkpoint remain pending. A replay of v1 cannot validate the new wrappers. This review does not imply complete project mathematics or scientific autonomous-growth success.
