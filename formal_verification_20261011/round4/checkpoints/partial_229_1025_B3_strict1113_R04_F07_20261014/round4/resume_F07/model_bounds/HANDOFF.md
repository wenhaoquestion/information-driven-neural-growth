# B3 model and bounds: worker handoff

Both owned modules pass pinned Lean4.34.1 strict checking (`-j1 -DwarningAsError=true`). `Project.BirthWitnessBounds.source_adam_strict_CE_gap` proves the actual all-parameter source-floor Adam CE difference is strictly greater than `384/1000000` at the literal source constants. Parent source-fidelity acceptance and canonical integration remain separate.

## Source bindings

- `lean/Project/BirthWitnessModel.lean`: `ac87e47ccc64143fd406c955663d89bd8c509e3834b0669421e6d2b90da5756a`
- `lean/Project/BirthWitnessBounds.lean`: `329827f3093e364350e4a2d2f9341e2a461026fd388c53792df73dc5b917c4e3`

Stable Geometry dependency: `cb3766064bfc517f8e820544fa8fc0f363790eb18c3846bb5b98c17aafea3535`. No accepted module, paper, registry, shared audit or parent script was edited.

## Source clauses

| Clause | Exports | Fidelity |
|---|---|---|
| Valid old initialization and actual append | `Model.oldState`; `Model.initial`; `Model.initial_extends_old`; `Model.initial_coordinates`; `Model.initial_variance` | Fresh moments/ages; zero incoming and bias; old q₀ row, prescribed newborn v; existing output-bias state and clock preserved by append. |
| Zero old logits/raw gradients and newborn outgoing gradient | `Model.old_state_logits`; `Model.old_raw_gradient_zero`; `Model.initial_logits`; `Model.initial_rawGradient`; `Model.zero_old_and_outgoing_gradients` | Actual batch tanh/softmax CE gradients via FrozenBirthLoss.mean_inputGradient, not an oracle premise. |
| Exact source outgoing scale | `Model.sourceProposalScale`; `Model.source_proposal_scale_one` | For the one old row, min 2 (max (1/20) (sqrt(normSq q₀)))=1, matching the mean-row-norm source clamp. |
| Full gradient norm and source positive norm floor | `Model.actual_gradient_norm`; `Model.norms_below_five`; `Model.source_norm_floor_bounds`; `Model.source_floor_factor_one`; `Model.source_clipping_inactive` | Norms 2 and sqrt(17/5) follow using Geometry.gradient_norms. The actual multiplier min 1 (5/max(norm,1/10^300)) equals 1. |
| Actual complete state update | `Model.after_full_state`; `Model.floor_after_eq_after`; `Model.after_incoming`; `Model.after_outgoing`; `Model.after_bias`; `Model.complete_step_loss`; `Bounds.source_complete_step_loss` | Complete State equality between floor/radial conventions; exact bias-corrected fresh update; old parameters stay fixed and newborn outgoing parameters stay fixed. |
| Ages and clock increment | `Model.after_ages_and_clock` | Every local age and global clock equals 1 after the step, including zero-gradient coordinates. The final optimizer State is not claimed equal to its initial State. |
| Literal source constants and positive denominators | `Bounds.sourceAfter`; `Bounds.source_hyperparameters`; `Bounds.source_denominators_positive` | Betas 9/10,999/1000; epsilon 1/100000000; rate 3/1000; clip5 with norm floor. Positive epsilon makes every denominator positive, including zero coordinates. |
| Exact class ranges and curvature constants | `Bounds.candidate_intervals`; `Bounds.class_range_eq_width`; `Bounds.class_range_values`; `Bounds.curvature_exact`; `Bounds.curvature_bounds` | Min coordinate1/max coordinate0. D(q₁)=sqrt2; D(vStar)=2sqrt(2/5). Exact H expressions, and H<26,H<23. |
| Finite positive-epsilon score gap | `Bounds.l1_gradients`; `Bounds.epsilon_score_gap_lower`; `Bounds.positive_epsilon_score_gap` | L1 values 2 and sqrt5; score difference at least sqrt5-2-2epsilon and strictly greater than236/1000. |
| Update norms and initial actual losses | `Bounds.phi_square_le_one`; `Bounds.update_norms`; `Bounds.initial_loss`; `Model.initial_evaluationCE` | Squared update-direction norms at most1 and2; initial actual CE and frozen CE equal log3. |
| Actual remainders and strict sum | `Bounds.actual_remainder`; `Bounds.combined_remainder_strict` | Uses Geometry.input_moment=16 and accepted batch_remainder. The sum of two actual absolute Taylor remainders is strictly below36*rate². |
| Strict finite actual CE gap | `Bounds.frozen_loss_gap`; `Bounds.complete_ordinary_adam_loss_gap`; `Bounds.source_adam_strict_CE_gap` | No gradient, Hessian or reachability premise: actual sourceAfter CE(q₁)-CE(vStar)>384/1000000. |

## Verification receipts

| Attempt | Target | Result | Command seconds |
|---|---|---|
| 1 | `BirthWitnessModel.lean` | retained failed attempt | 34.888809 |
| 2 | `BirthWitnessModel.lean` | retained failed attempt | 57.417562 |
| 3 | `BirthWitnessModel.lean` | strict pass | 29.256671 |
| 4 | `BirthWitnessBounds.lean` | retained failed attempt | 39.613798 |
| 5 | `BirthWitnessBounds.lean` | strict pass | 32.790792 |
| 6 | `Audit.lean` | strict pass | 19.415603 |
| 7 | `AuditDefinitions.lean` | strict pass | 10.056458 |

Cumulative compiler-command wall time: **223.439692125/350seconds**. Each attempt retains the raw output, snapshots, exact command, UTC start, source hashes, timing receipt and source-unchanged check. Failed attempts1–2 repair added Model elaboration/arithmetic proofs; attempt4 repairs the pre-existing phi-square proof. All attempts are retained.

**49 public theorems** have actual compiler types and axiom closures in `verified_theorems.json` (raw successful attempt6). Only `propext`, `Classical.choice`, `Quot.sound` occur. Separately, **14 definitions** have actual compiler types, bodies and axiom bindings in `verified_definitions.json` (raw successful attempt7); they are excluded from the theorem count.

No dependency rebuild or fresh replay was performed. SLOT2 is explicitly released. No further compiler command is planned. The parent owns the aggregate strict build and reserved fresh replay.

## Remaining work and scope

No worker-local gap remains in the assigned initialization, clipping, complete-state, positive-epsilon or finite-CE obligations. The stable sibling Geometry/Spectral package supplies the spectral and L1 optimization clauses. Parent independent full-B3 review, aggregate verification and any canonical promotion remain outstanding from this worker’s perspective.

The result is an admissible specified initialization, not a training-reachability assertion or a result for the default multi-unit menu, population performance, finite-precision arithmetic, later refits or later Adam steps. Old parameter displacements vanish; ages and global clock advance.
