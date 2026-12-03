# HB01 independent theory audit

Reviewer: coordinator subagent `/root/hb01_theory_audit`. Read snapshot and arithmetic checks at 2026-10-13T04:06:55Z; active control and absent STOP checked before writing. Scope: read-only worker artifacts, paper/algebra and implementation inspection, and arithmetic on existing CSV/JSON values. No training, optimizer replay, dataset/test access, external thread messages, Lean build, or new literature audit.

## Decision

**Pass as a bounded mechanism checkpoint; no blocking mathematical or implementation error found.** This is neither a successful autonomous learner nor a new general Adam/GradMax principle. The complete-state duplication construction is a useful implementation control. The birth example establishes a genuine finite-step counterexample to a blanket Adam-optimality interpretation of the SVD direction. The existing-state diagnostic then correctly prevents upgrading that observation into a better selector.

## Independent checks

1. Re-derived duplicate gradient scaling and the weighted clipping norm. Copying incoming parameters with moments divided by r and r², incoming epsilon/r, copied ages, and outgoing learning rate/r preserves the full Adam state map by induction. Hidden bias and output bias are correctly included. The code implements these rules and computes expectations from the updated original state. Ordinary Adam preserves replica symmetry but changes the trajectory within the original-width function family; the larger unrestricted architecture is not claimed to have unchanged capacity.
2. Re-derived the zero-state newborn update `-eta*g/(abs(g)+epsilon/alpha)` and same-batch coefficient `sum(g²/(abs(g)+epsilon/alpha))`. The actual code uses full-candidate clipping, fresh local ages, and the augmented hidden-bias gradient. The birth-only mode restores all old p/m/v/age arrays; full Adam is recorded separately. At insertion old raw gradients are unchanged, while clipping can change their actual updates. The full slope uses the actual entire displacement and is not confused with the newborn-only score.
3. Independently checked the finite-step witness. The constructed M has rows `2*q1`, `q2`, zero; both candidates have inactive clip5 and all old gradients vanish. The global Hessian range bound and update-norm bounds yield a combined remainder at most `36*eta²`. At eta=.003 and epsilon=1e-8 the lower gap is `0.0003842038724993694`, supporting the strict `>0.000384` claim. It is an admissible initialized mathematical example, not proof of occurrence on the training trajectory or of the default 4/8-unit block's superiority.
4. Parsed all 96 birth CSV rows and verified 96 distinct prescribed keys; maxima agree: gradient identity error `5.551115123125783e-17`, update identity error `1.1102230246251565e-15`, old raw-gradient error zero, and small-eta slope discrepancy `2.344782789531763e-05`. At Pendigits/event1/clip5/eta.01, the L1 direction's better derivative still gives worse finite-step fit loss in both modes. Structure wins are exactly 4/8 cells in each mode, not eight independent states.
5. Recomputed all 1,008 duplicate CSV aggregates across eight cases. Full-conjugacy max logit error is `1.7763568394002505e-14`; p/m/v error is at most `1.1102230246251565e-15`; ages agree. Clipping is inactive in all clip5 cases and active in all 80 recorded updates per arm at clip.02. The Euclidean-clipping ablation therefore tests a disclosed stress condition, not an explanation of the actual-threshold four-state outcomes.
6. Adjusted two-diagnostic operation subtotal is exactly `4,798,549,752`; the post-review addenda preserve original outputs. It remains a declared work proxy with explicit unmetered overhead, not complete hardware FLOPs or an efficiency result. Existing independent endpoint-array audits were inspected; this audit does not pretend to rerun those checks.

## Operational findings and next actions

- `status/theory.json` is stale relative to the delivered evidence: it still lists completed conjugacy derivation/implementation as remaining, says the experiment protocol is unavailable although its review exists, and retains an old birth-protocol hash and incomplete compute subtotal. The current birth protocol actually matches the executed summary and independent review (`df9ab979...`); this is a status freshness problem, not a detected protocol mutation after execution. Refreshing status, `INTERFACE.md`, `FORMALIZATION_INTERFACE.md`, and a Chinese decision is a completion obligation already in R04-T01. Those last three deliverables were absent from the inspected round4 tree.
- The next experiment-facing action is the already queued revised Landsat protocol/code review. Do not duplicate or bypass that review and do not add a new direction after its design is frozen.
- If a further mathematical task is needed after those obligations, the most concrete unworked extension is **rotation within the existing multi-unit outgoing subspace**, before searching a new subspace or changing the growth menu. For orthonormal outgoing columns U and any orthogonal k-by-k Q, replacing U by UQ preserves the Frobenius incoming-gradient norm, old raw gradients, outgoing span, column norms, and hence the complete initial clipping multiplier. It can nevertheless change `sum(abs(M UQ))` and the exact fresh-Adam score. The elementary example `M U=diag(2,1)` has score 3 at the identity and `3*sqrt(2)` after a 45-degree rotation in the epsilon-zero limit, with identical squared norm 5. This supplies a block-specific parameterization question and a precise null for the SVD Frobenius objective. It is a proposed algebraic follow-up, not a verified learning advantage, novel general theorem, new authorized test arm, or reason to reopen failed hard-screen bounds. Any proposed finite-step rule must cover finite epsilon, inherited motion, costs, and the observed first-order/finite-step reversal.

## Snapshot hashes

Paths below are relative to `theory_line_20261011/round4/`.

| Artifact | SHA-256 |
|---|---|
| `MECHANISM_RESULTS.md` | `76fe53618527383850f0802ca05c6d79bb97a102530a4a7e6c27a8798392305f` |
| `research/OPTIMIZER_CONJUGACY_PROOF.md` | `db2e21f0b136cee7b253df8bccf3e594f2660229504110de16fa8320ac3d5827` |
| `research/BIRTH_STEP_GEOMETRY.md` | `f9a6f39c586259681092b7ec18ac80eda61c149e29a01cc2b5b16b9e65ac90d3` |
| `BIRTH_GEOMETRY_PROTOCOL.md` | `df9ab979aa3606676a91d9c75d20ac4bd811dd4add51d9e462f5417e424f8d7e` |
| `code/birth_geometry_diagnostic.py` | `fd353ca4a95f21f8635621f00785130ac36b7305a50f012c996eff25df9f6954` |
| `code/duplicate_control_diagnostic.py` | `1a3d995981bde322fab462b96176bf22ca883ffc68bfca3b30d07e7a4ca4e31d` |
| `results/birth_geometry/rows.csv` | `b47567c364d756165d13e3077e634f8e0b4235d33778b79a47775a25c491254f` |
| `results/duplication/trajectories.csv` | `ee1bb4f3a4f866c28265a58b0fdc20072ee3120481f1ce66f8eecb1de5e84208` |

The work is active; this audit certifies the inspected snapshot only. No external source novelty claim or all-project proof-coverage claim is certified here.
