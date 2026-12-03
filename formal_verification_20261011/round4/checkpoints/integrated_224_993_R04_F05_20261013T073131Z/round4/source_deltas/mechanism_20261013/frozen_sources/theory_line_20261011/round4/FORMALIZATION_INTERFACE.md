# Round 4 formalization interface: optimizer controls and first-birth geometry

Snapshot: 2026-10-13 UTC / 2026-10-12 local. Stable source IDs: **R04-C1, R04-C2, R04-C3, R04-B1, R04-B2, R04-B3**. These six scoped claims are **paper-proved and independently reviewed; kernel formalization and source-inventory mapping remain pending**. This interface introduces no new mathematical claim and asserts no Lean closure. No file under `formal_verification_20261011/` was modified to produce it.

The canonical mathematical sources are `research/OPTIMIZER_CONJUGACY_PROOF.md` and `research/BIRTH_STEP_GEOMETRY.md` in this directory. `MECHANISM_RESULTS.md` supplies the separately labeled implementation evidence and disposition. The proof/source/review hashes below fix this interface's snapshot. A later manuscript integration or source edit needs its own hash-linked mapping delta.

## 1. Shared model and complete optimizer-state definitions

All theorem arithmetic is over the reals. Inputs, hidden units, classes, coordinates, and minibatches have finite index sets; minibatches are nonempty and every label is a valid class. There is at least one class. The network has trainable W, hidden b, outgoing V, and output bias c:

\[
 Z_\theta(X)=\tanh(XW+\mathbf1b^\top)V+\mathbf1c^\top,
 \qquad W\in\mathbb R^{d\times H},\quad V\in\mathbb R^{H\times C}.
\]

For one hidden unit write \(u_j=(W_{:j},b_j)\), \(\bar x=(x,1)\), and \(h_j(x)=\tanh(\bar x^\top u_j)\). CE is

\[
 \ell(z,y)=\log\sum_{k=1}^C e^{z_k}-z_y,
 \qquad L_B(\theta)=|B|^{-1}\sum_{(x,y)\in B}\ell(z_\theta(x),y).
\]

For batch residual rows \(R_i=\operatorname{softmax}(Z_i)-e_{y_i}\), the actual mean-CE gradients are

\[
 g_V=H^\top R/N,\quad g_c=\mathbf1^\top R/N,\quad
 T=(RV^\top)\odot(1-H^2)/N,\quad
 g_W=X^\top T,\quad g_b=\mathbf1^\top T. \tag{G}
\]

Here H in (G) denotes the hidden activation matrix, not an entropy or Hessian quantity. In a formal implementation use distinct names. Equation (G) must be derived from the specified tanh/softmax mean CE; it must not be replaced by an arbitrary gradient oracle if claiming the complete network bridge.

The optimization state is \(S=(\theta,m,\nu,A)\), with a first moment m, nonnegative second moment nu, and nonnegative integer **coordinate-local age** A for every entry of W,b,V,c. Capital V is a network weight; nu is the optimizer second moment, stored under code key `s['v']`. All inherited moments may be nonzero in C1–C2. Given a raw full gradient g, threshold G_clip>0, and base rate eta_t≥0, define

\[
 \alpha(g)=\min\{1,G_{\rm clip}/\|g\|_2\},\quad\alpha(0)=1,
 \qquad q=\alpha(g)g,
\]
\[
 m^+=\beta_1m+(1-\beta_1)q,\quad
 \nu^+=\beta_2\nu+(1-\beta_2)q^2,\quad A^+=A+1,
\]
\[
 \widehat m=m^+/(1-\beta_1^{A^+}),\quad
 \widehat\nu=\nu^+/(1-\beta_2^{A^+}),\quad
 \theta^+=\theta-\eta_t\widehat m/(\sqrt{\widehat\nu}+\epsilon).
 \tag{Adam}
\]

All moment arithmetic is coordinatewise; clipping is a **single multiplier over all four parameter blocks**. The code has beta1=.9, beta2=.999, epsilon=1e-8, and multiplier `min(1, clip/max(norm,1e-300))`. The stated identities also hold for this common norm-floor implementation: equal clipping norms yield equal multipliers, and B1 can use the actual positive multiplier directly. Do not silently replace local ages by the global `step` counter. The global counter is copied/incremented but does not enter this source's Adam arithmetic.

No weight decay, auxiliary parameter regularizer, uncoupled stochastic layer operation, future structural change, or finite-precision equality guarantee is included. The copy IDs, birth-event metadata, width score, eligibility gate, and later pruning/probation decisions are not covered by the optimizer-state conjugacy. They require separate compatible maps if the theorem is ever extended to the complete structural controller.

## 2. Duplication claims

### R04-C1 — Logit, gradient, and weighted-clipping identities

**Source anchor:** `OPTIMIZER_CONJUGACY_PROOF.md`, section R04-C1, line 82.

**Hypotheses:** the model/loss above; fixed positive integer multiplicities r_j, possibly heterogeneous; at least one copy of every old hidden unit. Define duplicate coordinates a=1,...,r_j by

\[
 u'_{ja}=u_j,\qquad V'_{ja}=V_j/r_j,\qquad c'=c.
\]

**Conclusions:** every input has the same logits; on every shared minibatch the raw gradients satisfy

\[
 g'_{u_{ja}}=g_{u_j}/r_j,\quad
 g'_{V_{ja}}=g_{V_j},\quad g'_c=g_c.
\]

For the weighted duplicate norm

\[
 N_r(g')^2=
 \sum_{j,a}\left[r_j\|g'_{u_{ja}}\|_2^2+
 r_j^{-1}\|g'_{V_{ja}}\|_2^2\right]+\|g'_c\|_2^2,
\]

one has \(N_r(g')=\|g\|_2\). Thus applying the same scalar clipping function to these norms preserves the displayed gradient scaling, including when clipping is active. Ordinary duplicate Euclidean clipping instead sees

\[
 \|g'\|_2^2=\sum_j\left[r_j^{-1}\|g_{u_j}\|^2+
 r_j\|g_{V_j}\|^2\right]+\|g_c\|^2.
\]

**Dependencies:** finite sum identity; mean-CE derivative (G); tanh chain rule; positive r_j. No Adam epsilon hypothesis is needed for this claim. A logit-sum identity alone does not close the gradient or clipping portions.

### R04-C2 — Finite-step conjugacy of the complete optimization state

**Source anchor:** `OPTIMIZER_CONJUGACY_PROOF.md`, section R04-C2, line 126.

**Hypotheses:** C1's model and fixed replication map; 0<beta1,beta2<1; arbitrary finite inherited m, nu≥0, and integer local ages A≥0; epsilon>0; positive clipping threshold; any fixed finite common minibatch sequence and nonnegative finite common base-rate sequence. Initialize the duplicate state and its modified optimizer according to this complete map:

| Coordinate block | Parameter | First moment | Second moment | Local age | Epsilon | Base-rate multiplier |
|---|---|---|---|---|---|---|
| Incoming copy W-column and hidden bias of j | unchanged | m/r_j | nu/r_j² | copied coordinatewise | epsilon/r_j | 1 |
| Outgoing row copy of j | V_j/r_j | unchanged | unchanged | copied coordinatewise | epsilon | 1/r_j |
| Shared output bias | unchanged | unchanged | unchanged | copied coordinatewise | epsilon | 1 |

The duplicate branch clips by N_r; the original branch clips by the ordinary full norm. Denote the state embedding by D_r and the step maps by U_t and U'_t.

**Conclusion:** \(U'_tD_r=D_rU_t\), and induction yields \(S'_t=D_rS_t\) for every finite t, including time zero. All corresponding parameter, first-moment, second-moment and age arrays satisfy the embedding. Logits/probabilities agree for every input; CE agrees on every evaluation set; predictions also agree with a common tie rule. This is conjugacy onto the invariant duplicate subspace, not onto the whole wider state space.

**Epsilon domain:** epsilon>0 makes every Adam denominator positive even with zero gradient and zero second moment. The source also permits epsilon=0 **only along trajectories whose updated denominators are all positive**. No theorem should totalize 0/0 and then claim that extension covers ordinary Adam. The positive-epsilon theorem is the primary source-code bridge.

**Dependencies:** C1; first-moment linearity and second-moment quadratic homogeneity; copied bias-correction ages; sqrt(nu/r²)=sqrt(nu)/r for r>0; induction. The incoming normalized update is identical after epsilon/r; the outgoing normalized update is identical before applying rate/r. This requires a custom optimizer. Copying states into the unmodified scalar-rate/scalar-epsilon optimizer does not implement the theorem.

The state hypothesis is an explicit construction valid for every original reachable state as a special case. The theorem does not need an arbitrary gradient history to be realizable by a particular training dataset. It proves the network-generated shared-batch trajectory after the state intervention itself.

### R04-C3 — Ordinary Adam does not generally preserve that trajectory

**Source anchor:** `OPTIMIZER_CONJUGACY_PROOF.md`, section R04-C3, line 175.

**Explicit witness:** one input x=1, label 0, two classes, one hidden neuron with w=1, b=0, V=(a,−a), c=(0,0), a=.1, and all moments/ages zero. Duplicate twice with incoming copies unchanged and outgoing rows V/2. Use ordinary Adam in both models, epsilon=0, clip threshold 5, and eta>0.

Writing h=tanh(1) and s=(1+exp(2ah))⁻¹, the original gradients are

\[
 g_w=g_b=-2as(1-h^2),\quad g_V=(-hs,hs),\quad g_c=(-s,s).
\]

All original and duplicate gradient coordinates are nonzero, and both norms are below 5; hence the zero-epsilon first updates are well-defined. Both models have hidden activation \(h^+=\tanh(1+2\eta)\). The ordinary duplicate aggregate outgoing update is twice the original update, giving

\[
 z'_0(1)-z_0(1)=\eta\tanh(1+2\eta)>0,
 \quad z'_1(1)-z_1(1)=-\eta\tanh(1+2\eta).
\]

**Conclusion:** an explicit counterexample to universal ordinary-Adam trajectory preservation following exact function-preserving duplication, even without active clipping or finite epsilon. It is not a universal claim that every ablation changes every state.

**Already stated finite-epsilon supporting calculation:** at zero moments and inactive clipping, an incoming scalar gradient g≠0 gives update −eta g/(|g|+epsilon) in the original and −eta g/(|g|+r epsilon) in an uncorrected copy. For r>1 and epsilon>0 these differ even if the outgoing rate was separately corrected. Preserve this supporting observation without turning it into an unrelated necessity theorem about all optimizers.

**Dependencies:** C1's gradient formulas and the fresh first-step Adam ratio; tanh positivity/monotonic sign. This is an existential initialized-model statement, not a measured frequency or performance theorem.

## 3. Actual zero-input birth claims

### R04-B1 — Exact newborn first update and CE derivative

**Source anchor:** `BIRTH_STEP_GEOMETRY.md`, section R04-B1, line 13.

**Definitions/hypotheses:** fixed old logits Z_0 on N>0 examples; augmented input \(\bar X=[X,\mathbf1]\); residual R=softmax(Z_0)−Y; \(M=\bar X^\top R/N\). Add one tanh unit with u=0, fixed outgoing v, and zero newborn m,nu,A. Thus

\[
 Z_i(u)=Z_{0,i}+\tanh(\bar x_i^\top u)v,
 \quad g=Mv,
 \quad g_{V,\mathrm{new}}=0.
\]

Use epsilon>0 and a positive initial clipping multiplier alpha(v). The generic loss path **freezes old parameters and v**. Alpha is fixed when varying eta because it is computed from the initial state. It can be the incoming-only multiplier, or the actual complete-gradient multiplier

\[
 \alpha(v)=\min\{1,G_{\rm clip}/\sqrt{\|g_{\rm old}\|^2+\|Mv\|^2}\},
\]

with zero-norm convention, or its source norm-floor equivalent. State which convention is used. The diagnostic uses the full initial gradient for both interventions. Initial old raw gradients are independent of v; clipped old gradients and inherited old updates need not be.

**Exact conclusions:** after the newborn first Adam step,

\[
 u(\eta)=-\eta\psi_v,\quad
 (\psi_v)_a=\frac{(Mv)_a}{|(Mv)_a|+\epsilon/\alpha(v)},
\]
\[
 \left.\frac{d}{d\eta}L_v(-\eta\psi_v)\right|_{\eta=0}
 =-F_\epsilon(v),\quad
 F_\epsilon(v)=\sum_a\frac{(Mv)_a^2}{|(Mv)_a|+\epsilon/\alpha(v)}.
\]

The outgoing first update is zero. For s(v) nonzero entries of Mv,

\[
 \|Mv\|_1-s(v)\epsilon/\alpha(v)
 \le F_\epsilon(v)\le\|Mv\|_1.
\]

Hence the coefficient converges to ||Mv||_1 as epsilon decreases to zero, for fixed v and alpha(v)>0. At zero entries the positive-epsilon update is zero. The limiting sign(0)=0 convention is **not** a claim that an actual epsilon=0 Adam update with a zero denominator is defined. At finite epsilon the coefficient is F_epsilon, not exactly the L1 norm. Candidate-dependent clipping remains inside it.

The already written block corollary uses \(Q=MV_{\rm new}^\top\) and sums \(Q_{aj}^2/(|Q_{aj}|+\epsilon/\alpha)\) over all incoming coordinates and new units. This coordinatewise identity does not solve a joint constrained direction-selection problem. The source's unclipped SGD comparison yields ||Mv||²_2, whose fixed-outgoing-norm maximizer is a top right singular direction; that is a different criterion.

**Dependencies:** (G), tanh(0)=0 and tanh'(0)=1; actual append initialization; fresh local age 0→1; first-step bias corrections; chain rule and a scalar fraction identity. Inherited beta values cancel in the fresh-coordinate formula. Do not substitute an inherited global age, a zero-outgoing birth, or a different batch's residual.

### R04-B2 — Explicit tanh/CE finite-step remainder

**Source anchor:** `BIRTH_STEP_GEOMETRY.md`, section R04-B2, line 77.

**Hypotheses:** exactly B1's frozen-old-logit, fixed-v path and same nonempty batch; finite real inputs; epsilon>0; eta≥0. Define

\[
 D(v)=\max_kv_k-\min_kv_k,\quad
 A_X=N^{-1}\sum_i\|\bar x_i\|_2^2,
 \quad H(v)=A_X\left[D(v)^2/4+4D(v)/(3\sqrt3)\right].
\]

**Conclusion, for every eta≥0:**

\[
 |L_v(-\eta\psi_v)-L_v(0)+\eta F_\epsilon(v)|
 \le\tfrac12H(v)\eta^2\|\psi_v\|_2^2.
\]

**Dependencies:** B1's path/derivative; the logit-direction softmax Hessian is Var_p(v)≤D(v)²/4; |(p−e_y)^T v|≤D(v); |tanh'|≤1 and sup|tanh''|=4/(3sqrt(3)); rank-one matrix operator norm; finite average and integral Taylor remainder. These concrete bounds are proved in the source, not assumed as a desired network smoothness constant. H=0 for class-constant v is allowed.

This is not a remainder for arbitrary simultaneous old-parameter motion, later Adam steps, a new gate batch, or a whole-refit loss. No generic hard-screen or small-remainder premise is asserted.

### R04-B3 — Finite positive-epsilon CE counterexample to SVD Adam optimality

**Source anchor:** `BIRTH_STEP_GEOMETRY.md`, section R04-B3, line 106.

**Explicit instance:** N=C=3, labels (0,1,2), d=2,

\[
 q_1=(1,-1,0)^\top/\sqrt2,\quad
 q_2=(1,1,-2)^\top/\sqrt6,\quad
 X_{:1}=-6q_1,\quad X_{:2}=-3q_2.
\]

The old model is one zero-input/zero-hidden-bias tanh neuron with outgoing row \(\mathbf1/\sqrt3\), output bias zero, and all Adam moments/ages zero. Its logits and all old raw gradients are zero. Every old Adam update is therefore zero. Its outgoing norm and the source proposal scale equal 1.

Append one fresh unit. Compare equal-norm outgoing directions \(v_0=q_1\) and \(v_*=(2q_1+q_2)/\sqrt5\). Directly derive

\[
 M=\begin{pmatrix}2q_1^\top\\q_2^\top\\0\;0\;0\end{pmatrix},\quad
 Mv_0=(2,0,0)^\top,\quad Mv_*=(4,1,0)^\top/\sqrt5.
\]

The unique leading singular direction is q1 up to sign; the omitted bias row is zero in this instance. SVD's squared L2 value is 4 versus 17/5; the L1 values are 2 versus sqrt(5). Use the source beta values, clip5, epsilon=1e-8 and eta=.003. Both gradient norms are below 5, so clipping is inactive. B1 gives coefficient gap greater than .236. Since A_X=16, D(v0)=sqrt(2), and D(v*)=2sqrt(2/5), B2 gives H(v0)<26, H(v*)<23 and update-direction squared norms at most 1 and 2. The combined remainder is less than 36 eta².

**Exact finite-step conclusion:**

\[
 L_{v_0}^{\rm after\;one\;step}-L_{v_*}^{\rm after\;one\;step}
 >.236\eta-36\eta^2=.000384.
\]

It applies to a full ordinary Adam step **in this explicit instance**, because all old updates and the new outgoing update are zero. Thus the generic frozen-old restriction was not silently removed. Epsilon remains positive: the zero incoming/bias gradient coordinates have well-defined zero updates.

**Dependencies:** B1–B2, the explicitly derived actual softmax residual matrix, finite orthonormality/SVD calculations, and the old-gradient-zero proof. No artificial inherited moment history or reachability lemma is needed. This is an admissible specified initialization with signed synthetic features, not a claim of occurrence in stored runs, the random initializer, normalized UCI data, or the actual default 4/8-unit proposal menu. It refutes a universal first-step Adam-optimality interpretation of SVD, not GradMax's own L2 optimization theorem or its empirical usefulness.

## 4. Dependency graph and acceptance boundaries

```text
actual tanh + mean-CE definitions and derivative (G)
 ├─ duplication finite-sum map ─> R04-C1
 │                              ├─ full Adam state/hyperparameter map + induction ─> R04-C2
 │                              └─ explicit eps=0 nonzero-gradient witness ─> R04-C3
 └─ actual zero-input / nonzero-output append + fresh state ─> R04-B1
                                                             └─ Hessian/Taylor argument ─> R04-B2
                                         explicit CE instance + B1 + B2 ─> R04-B3
```

Any kernel closure must retain the complete definitions, source hypotheses and domains above. In particular, assuming the gradient identities, a desired Hessian bound, or the trajectory conjugacy as an external premise closes only a conditional component, not the corresponding complete source claim. The existing scalar `duplicated_activation_split` identity cannot stand for C1–C2. Likewise, arbitrary initialized-gradient streams cannot stand for (G) or B3's actual CE realization.

No independence, population-risk, generalization, finite-menu selection, neuron usefulness, delete/recovery, future-refit, or efficiency theorem follows from these six claims. Exact-real predictions are distinct from float64 diagnostics. The entropy closure review is a separate older source claim and must not be counted as a Lean closure for any R04-C/B result.

## 5. Model-to-code bridge

The diagnostic source imports the frozen `round3/reference/code/controller.py`, whose `forward`/`losses`/`gradients`/`adam`/`grow` are at lines 30/35/42/47/56, and `proposal` at 105. The reference hash manifest also binds the imported cached-rank and original-adaptive dependencies. The original `experiment_line_20261011/code/adaptive.py` has identical relevant tanh/Adam/append semantics and the same bytes as the frozen `adaptive_original.py` hash below.

| Interface object | Actual source bridge | Required distinction |
|---|---|---|
| W,b,V,c and moments/ages | Dictionary groups `p,m,v,age`, tensor keys `w,b,v,c` | `p['v']` is outgoing V; `v[key]` is its second moment |
| Mean CE and raw gradient | `forward`, `losses`, `gradients` | Stable logit shifting is an exact-real CE identity; no floating-point certificate is supplied |
| Complete Adam | `adam` | One global Euclidean multiplier, local age increment before bias correction, epsilon outside sqrt, no weight decay |
| Actual birth | `grow` | W=b=0, prescribed nonzero outgoing rows, new m/nu/age=0; old arrays/output-bias state copied |
| C1–C2 control | `code/duplicate_control_diagnostic.py`: `expand`, `custom_adam` | New replication intervention and custom weighted clip/epsilon/rate rules; not production `grow` or unchanged `adam` |
| B1 birth-only path | `code/birth_geometry_diagnostic.py`: `restore_old` after the step | Restores all old parameters, moments, ages and output-bias arrays; global counter increment remains metadata |
| B1 full-update diagnostic | Same script without `restore_old` | Records full gradient–realized-displacement inner product separately; newborn score is not asserted to be the full score |
| GradMax source direction | `proposal` uses residual^T X/N, excluding bias | B1 uses augmented X because hidden bias trains; B3 has zero bias gradient so both singular-direction calculations coincide |

The original mechanism brief's zero-outgoing description was corrected and its earlier version preserved. The six canonical claims and both executed diagnostics use the actual zero-incoming/nonzero-outgoing birth convention.

## 6. Numerical evidence is separate from mathematical status

The already completed checks are implementation/development evidence. No new computation is requested by this interface.

- Synthetic conjugacy: 18 cases/1,440 steps; maximum parameter error about 3.67e-14 and logit error 3.70e-12. The original blanket absolute-gradient tolerance failure is preserved; the final checker records scale-aware and absolute errors. Arbitrary synthetic inherited states are not asserted training-reachable.
- Stored-state conjugacy: four exposed saved states, two clip thresholds, seven branches per case, and 20 updates per branch. Full conjugacy logit discrepancy is at most 1.7764e-14, with p/m/nu discrepancy at most 1.1103e-15 and exact copied ages. Ordinary Adam departs. Actual clip5 is inactive on these states; active-clipping evidence uses the disclosed .02 stress threshold. Repeated checkpoints are not independent trials.
- Birth diagnostic: 96 prescribed cells on four exposed states. Gradient and first-update identity discrepancies are at most 5.56e-17 and 1.12e-15. Larger local L1/Adam slopes do not guarantee finite-step or structure-set ranking; the reviewed Pendigits reversal is retained. The diagnostic's eight-iteration PCA-L1 heuristic is neither a new method nor a proved optimizer of the finite-epsilon objective.
- The explicit B3 conclusion is analytically proved, not inferred from those 96 cells. No held-out result, superiority claim, or operational direction choice is attached to it.

`MECHANISM_RESULTS.md` and the two implementation reviews preserve the recorded timing, original work subtotals and transparent cost addenda. The adjusted duplicate/birth subtotals are 4,637,464,472 and 161,085,280 declared proxy units; loading, serialization, Python orchestration and auditing are not completely metered. These counts are not mathematical guarantees or measured speedup evidence.

## 7. Prior overlap and attribution

The existing source audit finds direct overlap for unclipped Adam dynamic equivalence and optimizer-state transfer in [Ma et al., *μpscaling*, Proposition 2.4 and Appendices C/D](https://arxiv.org/html/2602.10545v2). Static copy-and-divide function preservation is established in [Net2Net](https://arxiv.org/html/1511.05641v4). C1–C2 are a project-specific explicit specialization to heterogeneous copies, all biases, local ages and weighted global clipping; no novelty is claimed for the specialization.

The fresh-state normalization follows from [Adam Algorithm 1](https://arxiv.org/pdf/1412.6980v9), and sign/L1 geometry is established in [Balles et al., *The Geometry of Sign Gradient Descent*](https://arxiv.org/html/2002.08056). [GradMax](https://openreview.net/pdf?id=qjN4h_wwUO) optimizes a squared-gradient objective; B3 does not contradict that objective. The source audit and birth review also attribute the diagnostic iteration to classical PCA-L1. No generic new optimizer, iteration-convergence, or architecture-growth theorem should be registered from this checkpoint.

## 8. Hash-bound evidence snapshot

Paths below are relative to the workspace unless prefixed `round4/` or `reference/`: `round4/` means `theory_line_20261011/round4/`; `reference/` means `theory_line_20261011/round3/reference/`.

| Role / artifact | SHA-256 |
|---|---|
| Canonical C1–C3 proof: `round4/research/OPTIMIZER_CONJUGACY_PROOF.md` | `db2e21f0b136cee7b253df8bccf3e594f2660229504110de16fa8320ac3d5827` |
| Canonical B1–B3 proof: `round4/research/BIRTH_STEP_GEOMETRY.md` | `f9a6f39c586259681092b7ec18ac80eda61c149e29a01cc2b5b16b9e65ac90d3` |
| Mechanism synthesis: `round4/MECHANISM_RESULTS.md` | `f4a3b8fbda4dd505a8e28669a2eac2912434e9f79f8f47443fa854fefcc7d943` |
| Prior-art audit: `round4/research/PRIOR_ART_OPTIMIZER_CONJUGACY.md` | `0fce3b1b996e46ec117163386401f7a39f7667474b9cb7df241ce0f4fd50317e` |
| Independent algebra/code bridge review: `round4/review/MECHANISM_AND_FORMAL_AUDIT.md` | `370828ff62bf83a1577be43f97fb166698a123da1efb94b61e1b92857b8efb1a` |
| Duplicate implementation review: `round4/review/DUPLICATION_REVIEW.md` | `dfc978a81dcd8a2969675004d42a20555379d756fcd329c6d8eb85b261be863a` |
| B1–B3 written-proof and implementation review: `round4/review/BIRTH_GEOMETRY_REVIEW.md` | `65f8a37c1758eb27e784ef412155db7ffd73380f518678e2f1dfd578afa71ee1` |
| Frozen learner manifest: `reference/SHA256.json` | `60cf155f547c25e79d2d44fca6aeb9092f64b82dafe12a85b6f6a05b55f3847f` |
| Executed learner: `reference/code/controller.py` | `d84189630bfe0f88a9a330262f14d4ecb9bc04f3a54c91d06fb53dad14fe29fe` |
| Transitive source: `reference/stage_a/code/cached_rank.py` | `e6a4b2694f0ed040e2169e0a2e75fdc4f91bedf6e81fe3feba5e02a4c08d68a9` |
| Transitive original: `reference/stage_a/code/adaptive_original.py` | `f39cc01147953a3ebe924dc01df6a07464ff8f6b410cd469c788c7a210e49849` |
| Executed duplicate diagnostic: `round4/code/duplicate_control_diagnostic.py` | `1a3d995981bde322fab462b96176bf22ca883ffc68bfca3b30d07e7a4ca4e31d` |
| Executed birth diagnostic: `round4/code/birth_geometry_diagnostic.py` | `fd353ca4a95f21f8635621f00785130ac36b7305a50f012c996eff25df9f6954` |
| Synthetic checker: `round4/research/conjugacy_check.py` | `a6d70912095c711c3d48370b952797a96dd156791c61a98dc3e8cdc0cc7b72fa` |
| Synthetic record: `round4/research/conjugacy_results.json` | `74895f947026ab3987d63ba45c7d04cc9d2fb290d2620462caf8bf0decd0d7e5` |
| Preserved first synthetic-check failure: `round4/research/conjugacy_initial_check_failure.json` | `40b8283758d487671327cdda63b8b36283cf7e797ca2bce5d78e7f5f5feae8f5` |
| Stored-state duplicate summary: `round4/results/duplication/summary.json` | `a2437cc9cfe5be0dcfcccb00540b5590f6507dcf745f8710d48406cacacf455f` |
| Birth summary: `round4/results/birth_geometry/summary.json` | `d4e9635693407bf0462607d61478766648b863adace083dbbdd31d16e0155d80` |

The two summary files bind their input-state/data/split and executed-protocol hashes; those numerical records are not dependencies of the proofs. Earlier reviews contain historical observations about incomplete entropy formalization. The later dedicated entropy-closure review supersedes that historical status and does not change the six claims here.

## 9. Registry delta request

Request a versioned source-inventory delta for **exactly these six source claims**, retaining their stable local IDs and the canonical proof hashes above. Suggested global aliases, subject to the formal owner's registry schema and collision check, are `F09-round4-C1`, `F09-round4-C2`, `F09-round4-C3`, `F09-round4-B1`, `F09-round4-B2`, and `F09-round4-B3`. This is a mapping request; no registry entry has been created by this interface.

For each record retain: source filename and section/line anchor; exact hypotheses/conclusion and epsilon domain; dependencies in section 4; reviewed-paper status; `kernel_status = pending`; model/source-code links; and explicit exclusion of numerical evidence from the proof status. C3 and B3 are paper-proved counterexamples to the respective universal interpretations, not kernel-checked refutations yet.

Cross-reference existing source families `F10-code-gradients`, `F10-code-adam`, `F10-code-grow`, and their state/gradient interface records. These six results are directly tied to those already in-scope learner mechanisms, not an unrelated mathematical expansion. Do not mark those broader code records complete merely because these particular real-arithmetic claims later close: metadata, full structure selection, float semantics, and other unproved portions remain separate obligations.

Acceptance for this delta requires a semantic inventory mapping first; later full closure requires actual definitions, all needed derivative/state bridges, exported types, strict build, foundational-axiom audit, and independent fidelity review for each source claim. A count of auxiliary lemmas, a passed diagnostic, or a manuscript compilation cannot replace those requirements. Neither this interface nor the six paper proofs changes the project's global research or complete-assurance acceptance status.
