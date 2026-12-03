# Optimizer-aware controls for structural growth

R04-T01; local2026-10-12. Completed mathematical and training-side mechanism checkpoint. This work supplies an implementation control and a concrete mismatch between the inherited proposal objective and newborn Adam updates. It does not demonstrate a useful end-to-end growth/deletion learner or reopen the failed Round3 hard-screen bounds.

## Main scientific result

A parameter-function-preserving width change need not preserve its optimizer trajectory. We specialize known Adam duplication equivalence to the actual tanh model, coordinate ages and global clipping, prove its complete state transformation, and verify it on four saved training states. Separately, for the controller's actual zero-incoming/nonzero-outgoing birth, we derive the exact first Adam loss coefficient and construct a valid softmax-CE example where the SVD direction loses after one actual step to an equal-norm alternative. An additional four-state diagnostic shows why even the more appropriate first-order coefficient is insufficient for finite-step or gate selection.

The contribution at this checkpoint is a precise theory-to-code diagnostic and a scoped counterexample. Unclipped Adam duplication is directly covered by Ma et al., [μpscaling](https://arxiv.org/html/2602.10545v2); the sign/L1 geometry of Adam and the truncated [PCA-L1 direction iteration of Kwak (2008)](https://doi.org/10.1109/TPAMI.2008.114) are established ideas. No originality or broad predictive advantage is claimed. The source comparisons and exact inspected sections are in `research/PRIOR_ART_OPTIMIZER_CONJUGACY.md` and `review/BIRTH_GEOMETRY_REVIEW.md`.

## 1. Exact duplicate control and what it measures

For unitj with r_j copies, copy incoming weights/bias and divide each outgoing row by r_j. Copy local ages; divide incoming first and second moments by r_j and r_j², and retain outgoing moments. Use incoming epsilon/r_j and unchanged rate, outgoing unchanged epsilon and rate/r_j. The clipping norm weights each incoming replica's squared gradient by r_j and each outgoing replica by1/r_j; outputbias is unchanged. This norm equals the original gradient norm on the duplicate subspace, including active clipping. Induction gives equality of all transformed parameters, moments, ages and logits at every shared-batch step.

This requires an explicitly modified optimizer. Merely copying states into ordinary Adam is insufficient. Exact replica symmetry means the realized functions remain representable at the original width; the larger architecture's unrestricted class is still larger. Neither control represents the actual random/GradMax zero-input birth, and no production rule is changed.

`DUPLICATION_PROTOCOL.md` fixed four original continuation midpoint states before execution: Optical20111000 events1/8; Pendigits20112200 events1/8. The corresponding widths8,23,8,15 expand to15,45,15,30 under r_j=1+(j mod3). Twenty future common fit minibatches, the original task rates and two clip thresholds5/.02 yield eight controlled cases. Six duplicate variants plus continuation make1,120 branch updates;1,008 CSV rows are repeated checkpoints, not independent replicates.

| Across four states | Actual clip5 | Stress clip.02 |
|---|---:|---:|
| Full conjugacy maximum logit error | 1.7764e-14 | 1.7764e-14 |
| Full conjugacy maximum p/m/v error | 6.6613e-16 | 1.1102e-15 |
| Ordinary Adam maximum logit departure | 0.37654 | 0.33016 |
| Euclidean-norm-only ablation departure | 1.7764e-14 | 0.22638 |
| Clipped updates per arm | 0/80 | 80/80 |

A copied-age equality check also passes exactly. Every saved arm retains exact within-group replica symmetry; collapsing its outgoing rows back to the original width reproduces final logits within1.7764e-14. At actual clip5, ordinary-Adam final structure CE changes relative to continuation range from −0.0676263 to +0.00171931. Both signs occur. This is evidence of optimizer dependence within an unchanged realized function family, not a claim that ordinary duplication improves quality. Clipping is inactive in those four actual-threshold continuations; its effect is demonstrated only in the disclosed stress setting.

The independent synthetic checker additionally covers18 heterogeneous-replication/nonzero-moment/local-age/epsilon/clip cases and1,440 steps. Its initial blanket absolute raw-gradient tolerance failed on large synthetic gradients; the failed evidence is preserved. The final scale-aware gradient check retains all absolute discrepancies and changes no optimizer formula. These synthetic states need not be training-reachable; the real-state diagnostic is separately identified.

## 2. Actual birth geometry: SVD is not an Adam-step optimum

The implemented birth has W_new=b_new=0, V_new nonzero, and new moments/ages zero. This preserves logits at insertion. For a nonempty minibatch, let R=softmax(Z)−Y and M=[X,1]^T R/N. A single outgoing directionv has incoming gradientg=Mv and zero outgoing gradient. With global clip multiplierα>0, the first newborn Adam update is exactly

    Δu = −η g/(|g|+epsilon/α).

Holding old coordinates fixed, its same-batch first-order CE decrease coefficient is

    F_epsilon(v) = sum_a g_a²/(|g_a|+epsilon/α),
    ||g||_1 − s(v)epsilon/α <= F_epsilon(v) <= ||g||_1.

Here s(v) is the number of nonzero coordinates of g=Mv, including the incoming hidden-bias coordinate.

The inherited SVD proposal instead maximizes a squared L2 gradient objective and omits the hidden-bias row. That objective is appropriate to the corresponding unclipped SGD first-order calculation; it does not generally maximize F_epsilon. When old coordinates also update, their nonzero moments and candidate-dependent clipping contribute another term; the newborn score alone is not the full first-order score.

`research/BIRTH_STEP_GEOMETRY.md` proves a global finite-step remainder for fixed old logits and fixed outgoingv. If D=max(v)−min(v) and A_X=mean||[x,1]||², a Hessian norm bound is

    H(v)=A_X [D²/4 + 4D/(3sqrt(3))].

The remainder is at most H(v)η²||g/(|g|+epsilon/α)||²/2. It is used for an explicit three-class, three-example initialized model, not as a general production hard-screen certificate.

In that construction M has rows2q1^T,q2^T,0, with orthonormal class-centered q1,q2. The top SVD directionq1 has L1 score2; v*=(2q1+q2)/sqrt5 has score sqrt5. All old gradients vanish exactly, both clip norms are below5, and the outgoing norms are equal to the source scale1. At the actual epsilon1e-8 and rate.003, the analytic remainder proves

    CE_after_one_step(SVD) − CE_after_one_step(v*) > 0.000384.

This is a valid full ordinary-Adam one-step counterexample to a blanket Adam-optimality interpretation. It neither refutes GradMax's stated L2 optimization problem nor shows superiority for the actual4/8-unit menu or arbitrary inherited trajectories.

## 3. Four-state check: the local score is still not a selector

`BIRTH_GEOMETRY_PROTOCOL.md` fixed a one-unit intervention on the same four saved states, with three equal-norm directions: original no-bias SVD, bias-inclusive SVD, and eight fixed PCA-L1 iterations. Two clip thresholds, two rates and two old-parameter policies give96 records. All clipping uses the full initial candidate gradient. The birth-only intervention restores every old parameter, moment and age after the step; full Adam is separately recorded. Only exposed fit/structure rows are used.

The incoming-gradient identity error is at most5.56e-17 and the first-update formula error at most1.12e-15. At eta1e-6 the maximum discrepancy between observed CE change/eta and the full first-order slope is2.35e-5. The eight-step L1 direction raises the L1 objective in each of the four states, but is only a fixed heuristic, not a global optimizer or finite-epsilon maximizer.

A concrete reversal occurs on Pendigits event1, clip5, eta.01. The L1 direction has a better newborn derivative (−.376691 versus −.368395 for source SVD), but its actual same-batch CE decrease is smaller:

| Intervention | Source SVD CE change | L1 direction CE change |
|---|---:|---:|
| Newborn only | −0.00306821 | −0.00300043 |
| Full Adam | −0.00707957 | −0.00699774 |

The corresponding structure changes also favor source SVD in this case. At the inherited task learning rates, across the eight state×clip conditions, the L1 direction beats source SVD on the structure rows in only4/8 cells for either intervention; these are repeated conditions on four exposed states. A finite-step training or gate benefit cannot be inferred from a larger first-order score. No direction is adopted and no new unseen-task arm is added from these observations.

## Costs, failures and independent checks

The real-state duplicate run recorded0.90674seconds and52.26MB peakRSS; the birth diagnostic0.08720seconds. Original modeled subtotals are retained, with transparent reviewer-requested cost addenda: duplicate4,637,464,472 units after base-copy and redundant-norm charges; birth161,085,280 after charging the second matrix product. Combined adjusted subtotal4,798,549,752. These are declared arithmetic/copy/forward proxies, not measured FLOPs; loading, serialization, hashing, reporting and Python overhead are not completely enumerated. No efficiency advantage is inferred. Total numerical time also includes the independent synthetic run0.47276seconds plus an initial synthetic-check failure whose elapsed cost is unmetered.

Saved records contain no hidden test evaluations. The duplicate independent auditor reconstructs1,008 CSV rows, all8 saved endpoint state files,56 final forwards, replica collapse, hashes and declared costs. Birth review independently checks all96 intended cells, formulas, the analytic finite-step counterexample and the observed reversal. No training result was discarded or rerun for a better metric. The first mechanism brief incorrectly described the production initialization; the original is preserved, a source correction is explicit in revision2, and no computation used the mistaken description.

## Disposition and next scientific boundary

Keep the duplicate control as a tested implementation reference, and retain the Adam/SVD counterexample and exact newborn score as bounded mechanism results. Do not promote them to a new learning rule or a guarantee that every neuron matters. Instantaneous removal, fixed-budget recovery and a full path intervention remain different utility measurements.

The independent Landsat pilot is being reviewed separately. The initial scientific design is suitable within its stated scope, while `review/EXPERIMENT_PRETEST_DECISION_v1.md` requests budget, failed-work and source-lineage fixes before clearance. Revised review is the next experiment-facing action. A later investigation of optimizer-matched multi-unit proposals must first specify constraints, full refit and all-in costs; this checkpoint does not authorize outcome-driven expansion or reopen the old screening bounds. The overall research mandate remains active.
