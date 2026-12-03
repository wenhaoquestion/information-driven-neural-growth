# Source interface, dependencies and unresolved obligations

Task R04-T-ORIENTATION-OPT01. Proposed local claim labels below are not canonical registry additions and confer no formal proof credit. `SOURCE_BINDINGS.json` records byte identities and task-local copies of the scientific sources. No frozen source is edited.

## Model-to-code map

| Mathematical premise | Frozen source | Required interpretation |
|---|---|---|
| Actual tanh/softmax CE gradient | `controller.py:35–45`; `numerics.py:282–348` | R=P-Y is divided by N exactly once; G includes the augmented incoming-bias row. |
| Ordinary global clipping and Adam | `controller.py:47–54`; `numerics.py:351–393` | Complete four-block norm, floor1e-300, clip5; beta1=.9,beta2=.999,epsilon1e-8; coordinate ages increment before bias correction. Common scale and orthogonal Q preserve the initial norm, so tau=epsilon/alpha is common. The proof concerns exact-real operations, not float64 execution. |
| Fresh birth and inherited state | `controller.py:56–64`; `numerics.py:211–233` | Incoming weights/biases and every newborn optimizer field start at zero. New outgoing rows are supplied unchanged; inherited fields are preserved. Row storage means outgoing rotation is Q^T times the two-row block. Counter/ID headroom and ordinary independent storage are assumed. |
| Source proposal and scale | `controller.py:105–115`; `numerics.py:425–453` | SVD uses R^T X/N without bias row; common scale is mean old outgoing norm clipped to[.05,2]. The counterexample proves actual feature-matrix singular directions and scale1. Random QR still exists in source and any implementation retains/charges source work unless separately revised. |
| Full derivative cancellation | `BLOCK_ORIENTATION_ASSESSMENT.md:19–118`; `FORMALIZATION_DELTA_ORIENTATION.md:9–20` | O1 is inherited. Maximizing F compares the complete first derivative because the inherited contribution is common, not because old parameters are frozen. |
| Fixed-old remainder | `BLOCK_ORIENTATION_ASSESSMENT.md:168–217`; `FORMALIZATION_DELTA_ORIENTATION.md:22–30` | O2 is inherited; it is insufficient for arbitrary moving old logits. New grid-to-CE bound is a manual corollary only under its domain. |
| Exact O3 witness and accepted finite CE comparison | `BLOCK_ORIENTATION_ASSESSMENT.md:120–217`; `FORMALIZATION_DELTA_ORIENTATION.md:32–44` | Previously established G=diag(2,1) with a zero bias row, alpha1, H<26 and gap>.003018. New work adds global coefficient optimality, not another proof credit for that gap. |
| Accepted formal support, read only | `OrientationWitnessGeometry.lean:56–110,152–207`; `OrientationWitnessModel.lean:203–220`; `OrientationWitnessBounds.lean:21–60` | Frozen F10 copies give the gradient/score identities, complete-step-to-block-loss bridge and remainder. Their existing checked status comes from coordinator F10 acceptance; this pass does not compile or independently replay them. |
| Current acceptance authority | `F10_COORDINATOR_ACCEPTANCE.json` |34 complete originals,1 checked refutation,198 unfinished; both global gates not_met. Some original intake records have historical pending labels; accepted coordinator disposition, not those historical labels, governs current O3 credit. |

The referenced short filenames are distinguished by their original paths in `SOURCE_BINDINGS.json`. `controller.py` is the prior mathematical source; `numerics.py` is the frozen E05v1 copy retained in the deletion-gauge source packet. Their update formulas agree at the level used here. Three-class/two-birth primitive validity does not imply frozen six-class experiment/menu or execution admission.

## Proposed local statements and dependencies

**OP1 — Global diagonal-row optimum.** Under NOTE§2, for every finite tau>=0, O3's coefficient is globally maximized exactly at theta=pi/4 modulo pi/2. The rowwise upper bound is attainable for general nonzero G exactly when all nonzero row vectors lie on two perpendicular lines. Dependencies: the displayed strict-concavity calculation and preservation of each row's Euclidean norm. Tau0 is the score limit only. No finite-rate CE optimum follows.

**OP2 — Universal45-degree rule refuted.** NOTE§3 supplies the minimal2-by-2 active full-rank matrix G with a zero bias row. Its original squared-coordinate pairs(4,1) strictly dominate the more spread(9/2,1/2) after rotation, for all finite tau>=0. The actual residual construction proves scale1, complete normsqrt10, zero old updates and two distinct source SVD singular values. Dependencies: OP1's concavity, balanced3-class residual, direct gradient/SVD Gram algebra. No global sample-minimality, specified-seed occurrence or CE reversal at.003 is asserted.

**OP3 — Finite angular grid coefficient bound.** For any finite real p-by-2 G, NOTE§4 proves a periodic Lipschitz constant sqrt2 times the sum of row norms. Exact evaluation of a fixed m-point grid with a declared tie rule gives additive error at most pi*L/(4m), and cannot lose coefficient against the included original basis. Dependencies: scalar1-Lipschitz property and elementary nearest-grid covering. This is not a float64 error certificate or new general optimizer. No scalar run was needed.

**OP4 — Conditional finite-CE transfer.** Under the same fitting-batch, fixed-old-logit hypotheses of O2 (or zero actual old update), NOTE§5 gives the pairwise coefficient-gap threshold and a grid-selected finite-CE regret bound eta*delta_m+2*q*H*eta^2, where q counts nonzero rows. Dependencies: OP3 and O2 applied separately to each orientation. For general inherited old motion this quantitative transfer remains unavailable. An exact coefficient maximum still has a quadratic remainder allowance.

## Accessible information and cost boundary

D may come from the whole fitting population while G must come from the actual first-update minibatch; treating them as identical is invalid without that population identity. Scoring uses fitting information only. Scores on a gate/evaluation population instead need that population's gradient and disclose additional information access. Any orientation search changes the discovery protocol.

Grid work is O(mp) after G/alpha are available, plus outgoing rotation O(C); NOTE§4 gives a declared scalar-operation illustration. Forward/backward, SVD, norms, extra passes, angle generation, allocation/copies and all failed attempts require accounting. No measured runtime, formal cost-contract enrollment, scratch-cost neutrality or free reuse is asserted. An implementable future numerical selector must specify precision, stable ties and score error bounds; those are unresolved, not silently idealized as zero.

## Exact open obligations

1. Independent formalization of OP1–OP4 and source fidelity if the formal owner chooses integration; no Lean/registry/manuscript edit here. F11/DG1 is separate and untouched.
2. A full moving-old-network remainder for quantitative general-state finite-step CE transfer; O2 alone cannot supply it.
3. Float64 score/update correctness, robust comparison/tie treatment, clipping-boundary behavior and a charged source implementation before numerical use.
4. No finite-rate global CE optimum for O3 is established; no actual-rate CE reversal is established for the new counterexample; no later-step utility is inferred.
5. Any empirical question needs a distinct predeclared fair-control protocol and resource admission. This package authorizes no experiment, new controller, four/five-unit extrapolation, threshold tuning or benchmark claim.

The new result is an elementary extension plus a scoped obstruction. Standard concavity, Adam coordinate dependence and the L1-limit basis objective are explicitly not called novel. Both global gates remain unmet.
