# R04-T01 independent mechanism and source-fidelity audit

Local date: 2026-10-12. Reviewer: adversarial-review subagent. This review reads existing artifacts and proves the proposed intervention identities; it runs no training, opens no final-test data, and modifies no peer files. Shared control was active and `STOP.json` absent at each read/write batch.

**Decision.** The duplication protocol has a valid exact-arithmetic null-trajectory arm if all stated moment, age, epsilon, rate and clipping transformations are implemented. An ordinary-Adam duplicate arm is a useful comparator for optimizer effects within a symmetric function family. It is not the production birth intervention, and neither arm establishes a quality, size or cost advantage. The formal worker's next specifically requested full-source closure is the entropy perturbation lemma; its all-domain paper proof is approved in the separate `ENTROPY_LIPSCHITZ_REVIEW.md`. The current Lean artifact contains faithful preliminary definitions/components, not yet the completed source theorem.

## Evidence boundary inherited from Round 3

The report and interface agree: screened dynamic CE 0.204825 versus conditional-width scratch 0.211957, with scratch-minus-dynamic descriptive interval [-0.028352, 0.042616], same mean width 14.875, and scratch fitting/checkpoint cost ratio 0.681136. These data neither identify a beneficial growth trajectory nor establish the prespecified 0.005 equivalence margin. Different information access, schedule and tuning remain part of the comparison. The actual learner starts at width 8 and trains every hidden/readout coordinate. It is not the fixed-dictionary exact-refit construction.

The audited dashboard snapshot has 179 registered claims, 4 full source proofs, 1 checked refutation, and 174 unresolved records; the semantic inventory is incomplete. The 134 checked component declarations do not change those closure counts. Round 3's ineffective finite-step bounds are not a new source of operational screening benefit.

## Correct production birth and its first-update consequence

`controller.grow` appends zero W columns and zero hidden biases, nonzero outgoing V rows, and zero new first moments, second moments and coordinate ages. Existing entries are copied. This differs from random incoming/zero outgoing birth and from duplication of an existing neuron. `proposal` selects outgoing directions from a GradMax SVD or a random orthogonal matrix; it does not estimate mutual information.

There is a short exact consequence directly linked to this code. On a nonempty shared minibatch, let `R=(softmax(Z)-Y)/N` and let `A` be the appended outgoing matrix (one row per new unit). Before the first update, new hidden activations vanish, so logits and `R` equal continuation. The old raw gradients equal continuation, while the new raw gradients are

\[
g_{W,\mathrm{new}}=X^T R A^T,\qquad
g_{b,\mathrm{new}}=\boldsymbol1^T R A^T,\qquad
g_{V,\mathrm{new}}=0.
\]

Thus the grown raw gradient norm squared is exactly the continuation raw norm squared plus the two new incoming-gradient squared norms. With the same positive clipping threshold and numerical norm floor, its clipping multiplier is no larger than continuation's. In particular, the first-step clipped *old* gradients can change even though the initial function and old raw gradients are identical. This statement concerns gradients, not a monotonic comparison of the subsequent Adam displacement with retained moments.

Every new coordinate has zero moments and age zero. After one Adam step its update is exactly

\[
-\eta\,\frac{\widetilde g}{|\widetilde g|+\epsilon}
\]

in real arithmetic. Therefore the new outgoing rows stay fixed on that first step, while new incoming coordinates can move immediately. There is no guaranteed improvement: incoming gradients may vanish, and a finite step need not decrease CE. These identities supply a concrete future modeling/test target tied to the actual growth mechanism, unlike a general claim that adding width itself helps.

## Independent proof of the duplicate conjugacy

For each old hidden unit j choose an integer multiplicity `r_j>=1`. Replace it by `r_j` identical incoming vectors and hidden biases, each with outgoing row `V_j/r_j`. Leave the output bias unchanged. Write `U_j` for the combined W-column/hidden-bias block. The sum of replica outputs equals the old output for every input.

Use a deterministic differentiable minibatch loss depending only on logits, identical ordered examples in both arms, and no additional regularizer, per-replica noise or intervention. At a symmetric duplicate state the raw gradient identities are

\[
g'_{U_{j,k}}=g_{U_j}/r_j,\qquad
g'_{V_{j,k}}=g_{V_j},\qquad g'_c=g_c.
\]

These follow by the chain rule: each incoming gradient sees its own outgoing row `V_j/r_j`, whereas each outgoing gradient sees the unchanged hidden activation. The identities apply coordinatewise even when ages vary across old coordinates.

For the duplicate gradient use the weighted norm

\[
\|g'\|_*^2=\sum_j\sum_{k=1}^{r_j}
 \left(r_j\|g'_{U_{j,k}}\|_2^2+
       r_j^{-1}\|g'_{V_{j,k}}\|_2^2\right)+\|g'_c\|_2^2.
\]

Substitution gives `||g'||_*^2=||g||_2^2`. Consequently applying the same scalar clipping rule, including the source's `max(norm,1e-300)` floor, yields exactly the same multiplier and preserves the gradient scaling identities. Weighting only some of W or hidden bias is insufficient; output-bias coordinates have weight one.

Use this state and hyperparameter map at the intervention:

| Replica block | Parameter | First moment | Second moment | Local age | Epsilon | Learning rate |
|---|---|---|---|---|---|---|
| Incoming W and hidden b | `U_j` | `m_U/r_j` | `v_U/r_j^2` | Copy corresponding old age | `epsilon/r_j` | `eta` |
| Outgoing V | `V_j/r_j` | `m_V` | `v_V` | Copy corresponding old age | `epsilon` | `eta/r_j` |
| Shared output bias | Unchanged | Unchanged | Unchanged | Unchanged | `epsilon` | `eta` |

For positive scale `a`, Adam moment recurrences preserve `m'=a*m` and `v'=a^2*v` whenever the clipped gradient has that scale and the starting moments have it. Equal local ages give equal bias-correction powers. With `epsilon'=a*epsilon`, the normalized Adam ratio obeys

\[
\frac{a\widehat m}{\sqrt{a^2\widehat v}+a\epsilon}
=\frac{\widehat m}{\sqrt{\widehat v}+\epsilon}.
\]

For incoming blocks take `a=1/r_j` and equal rate, obtaining the identical incoming update. For outgoing blocks take `a=1` and rate `eta/r_j`, obtaining exactly one `r_j`-th of the old outgoing update. The output bias updates identically. Thus the full parameter/moment/age map is preserved after one step; induction preserves it after every common future minibatch. The proof also covers zero gradients, zero second moments and heterogeneous positive multiplicities. It allows a common time-varying base learning rate; the diagnostic uses fixed inherited rates.

The conditions exclude weight decay, parameter-space penalties, dropout/noise independent across copies, different batches, changed loss reductions, standard instead of weighted clipping, and untransformed inherited moments/ages. Their inclusion requires a new conjugacy calculation. No assumption that the transformed state was reached by training the duplicate model from its usual zero initialization is made or needed: it is an explicit intervention on a saved state. Exact equality is a real-arithmetic statement; the declared 1e-9 implementation threshold is a numerical diagnostic, not an error bound for all future training.

## What the ordinary-Adam comparator does and does not establish

With the protocol's symmetric transformed starting moments and copied ages, ordinary Adam still applies identical updates to replicas within a group in exact arithmetic. Those replicas remain identical. Each such model can be collapsed to one unit per group by summing its outgoing rows. Thus its trajectory stays in the function family of the original width, even if ordinary epsilon, outgoing rate and Euclidean clipping change the effective optimization trajectory. The architecture itself has more representational capacity off this symmetric manifold; “null capacity” must refer to this restricted trajectory, not to the unrestricted wider architecture.

The protocol's term “ordinary Adam duplicate” is precise only with its stated initialization: transformed moments and copied ages followed by ordinary updates. It is not a fresh-state birth or an Adam-reset comparator. The reset-age ablation deliberately combines inherited moments with age zero and therefore changes the optimizer intervention; it must not be described as a normal newly initialized training history.

If this comparator changes loss, that shows optimizer/reparameterization effects can change loss while remaining in the same representable function family. It does not show those effects caused the archived dynamic-versus-scratch difference. In particular, production growth uses newly zero-activated incoming blocks, nonzero outgoing directions and genuinely new optimizer ages; it can leave the old function family. The duplication check does not isolate its exact mechanism, its architecture-selection value, its unit usefulness, or a generalization effect.

No defect was found in the frozen diagnostic arms: four prespecified saved states, heterogeneous `r_j`, actual clipping5 and explicitly labeled stress clipping0.02, and separately omitted transformations make useful implementation checks. An ablation is not guaranteed to produce a visible difference: clipping may be inactive, epsilon may be negligible and some states may have special symmetry. The protocol correctly permits these outcomes. Total work must charge the expanded network and measurement forwards; this is not a proposed efficiency improvement.

## Source-ID-specific formal review queue

The exact active entropy closure and its all-domain proof obligations are in `ENTROPY_LIPSCHITZ_REVIEW.md`. A later read found the new `EntropyPerturbation.lean`: actual finite-sum energy/entropy definitions, normalized identity, continuity and positive-energy nonnegativity match the source; the read version ends before the derivative/Lipschitz theorem. No completed declaration/build was available for full closure review. The other two active PLAN targets remain finite-Adam rejection and the actual dictionary construction/exchange theorem.

For trainable small-start fidelity, the following are concrete unresolved bridges in the registry and available Lean sources, in useful dependency order:

| Source IDs | Existing checked component | Exact missing bridge / next review object |
|---|---|---|
| `F10-code-grow`, `F10-interface-state` | `Project.Network.zero_activation_birth` assumes new activations are zero; count/byte formulas are arithmetic | A typed append map for all W,b,V,c,m,v,age,ids,born fields; derive tanh(0)=0 from zero W,b for every input/class; prove retained entries and output-bias state unchanged, fresh ages/moments zero. The scalar sum identity does not prove the state transformation. |
| `F10-code-gradients`, `F10-interface-gradient` | None of the inspected declarations derives the mean-CE parameter gradients | Derive all four tensor gradients from the actual tanh/softmax mean-CE objective for nonempty minibatches and valid labels; use this to prove the production first-birth-step identities above. An arbitrary externally supplied gradient sequence is not this bridge. |
| `F10-code-adam`, `F10-interface-gradient` | `OptimizerMoments` has scalar moment recurrences/clipping bounds; `OptimizerReachability` has local-age coordinate dynamics | Connect a flattened finite W/b/V/c state and its single global multiplier to those recurrences; preserve per-coordinate ages after append/delete and specify the norm floor. Then review the real-arithmetic one-step state map against `controller.adam`. Do not claim a floating-point certificate. |
| `F09-finite-adam-deletion-thm-bound` | Canonical coordinate radius and nonlinear loss-box components exist | Compose the generated parameter boxes with every actual network block, each valid labeled example, a nonempty sample average, the paid continuation loss, and strict rejection against the source `min(.002,.001*q)` threshold. Preserve K=0 and source tie semantics; parameter-box or rejection assumptions cannot replace the composition. This is an active formal-owner target, not duplicate work requested here. |
| `F10-code-select_candidate`, `F10-interface-selection`, `F09-round3-C4/C5` | Scalar threshold/algebra components exist | Full finite menu with paid continuation, growth paired SE using ddof1 and N>=2, strict growth versus weak deletion gates, score/width/original-order ties, and abstain/refit choices. Empirical SE is not a distribution-free confidence interval. |
| `F09-finite-adam-deletion-prop-state`, `F09-round3-scope-correction` | Initialized optimizer-state witness and moment identities | Preserve the corrected interface: the executed continuations distinguish the state pair. A full neural minibatch-training history reaching those hidden moment states is not proved by abstract gradient-sequence compatibility; retain that limitation if this source is closed by a scoped witness/disposition. |
| `F09-structural-recourse-lem-risk`, `F09-structural-recourse-thm-exchange`, `F09-structural-reachability` | Rational-risk, coefficient and exchange components; geometry bridge underway | Review actual finite Euclidean dictionary, signed least-squares attainment, support/resident counts and endpoints when ready. Even full closure must retain fixed features and the small-start avoidance/late-library distinction. It is not a guarantee for trainable-hidden production growth. |

The new duplication result would need its own versioned source record: current `duplicated_activation_split` proves only `h*v1+h*v2=h*v` under `v1+v2=v`, not gradient scaling, weighted clipping or Adam trajectory conjugacy. Do not map the entire new result to that existing scalar identity. Conversely, do not delay the bounded implementation diagnostic for full Lean completion.

## Hash-bound sources read

| Artifact | SHA-256 |
|---|---|
| `experiment_line_20261011/round3/REPORT.md` | `332c750ae74aced69ea633b767a80eea5ecf83aeaecdbc3003cc5430659e7a4f` |
| `experiment_line_20261011/round3/INTERFACE.md` | `061b07e85fbc0fd39723939ac976320cfd7ce1e75c619750464721fe830b145c` |
| `experiment_line_20261011/round3/FORMALIZATION_INTERFACE.md` | `56989f8e964dac7617d6b0e4471c041aac5ade07036a1c23a4950f12cb74f32f` |
| `experiment_line_20261011/round2/code/controller.py` | `d84189630bfe0f88a9a330262f14d4ecb9bc04f3a54c91d06fb53dad14fe29fe` |
| `formal_verification_20261011/lean/Project/StructuralNetwork.lean` | `b464a76f3d44d18d9ef3eb9000a56ed56f3b12ee6c22760e0426965db49ae54a` |
| `formal_verification_20261011/lean/Project/OptimizerReachability.lean` | `db493158ec63e9066e0696310678d0b52c79622dcb43bbefe63ddeaf3ba9eee9` |
| `formal_verification_20261011/lean/Project/OptimizerMoments.lean` | `2b1d626f8695cabb578a91e6da0d24eed16f178b618494df05091da730debdc7` |
| `formal_verification_20261011/lean/Project/OptimizerLossBoxes.lean` | `c22d516164bef96877428ccfe258fa48548dbb8b356a6444292c85c9623a4650` |
| `theory_line_20261011/round4/DUPLICATION_PROTOCOL.md` | `cb27d3778e53a8d9aa78be0222016e826d165cd2b30125879596726ed2a661e9` |
| `theory_line_20261011/round4/MECHANISM_BRIEF.md` | `f479f50ee612cefa8eb331211d8471e068017db2f89315c83961bae604f3091f` |

Registry, formal PLAN and original entropy source hashes appear in the separate entropy review. Peer files are working artifacts; this review binds to the listed reads rather than certifying later revisions. No new formal build, empirical outcome or novelty claim is asserted here.
