# Deletion-translation source interface and open obligations

Task R04-T-DELETE-GAUGE-01. This is a proposed interface for independent intake, outside the canonical manuscript and formal registry. All entries below have manual real-arithmetic arguments in `PROOF_NOTE.md`; none has kernel-checked proof credit. Both global gates remain `not_met`.

## Frozen source identity and mapping

Line numbers refer to the task-local, unchanged `source/` copies. `INTAKE.json` records the complete original path, byte size and SHA-256 of every reference.

| Reference | SHA-256 |
|---|---|
| numerics.py | `1842400e32cb01fd341d08b8682bd57125fb148bd34c6df101b672f032c12512` |
| engine.py | `660c1338de620185c0b56c47dffe844aee3c0be44492261e4b5125bccf000b61` |
| DEVELOPMENT_PROTOCOL_v1.md | `869bcd6cb4f8f22217dbfefd9a322d3c8424cccbadf12fab5b85a340903f536e` |
| DEVELOPMENT_PROTOCOL_ADDENDUM_R1.md | `a20f8c51560aee3e6c308c33f4344df7044d286bdd5ef1007ceb14fb23053964` |
| CONTRACT_v1.md | `cfcf794ec6532241622e1be418bcfd96b1d4bb96aa4481496953ea0e9dac13b6` |

| Obligation or premise | Source location | Scope of connection |
|---|---|---|
| Shapes, dtypes, finite parameters/moments, Q>=0, ages<=step, ID/clock constraints | numerics.py:76–110 | Real state mirrors these fields; ordinary unaliased storage is an explicit extra bridge premise. The witness is checked by inspection, not by calling validation. |
| Initialization and cloning | numerics.py:132–143,188–208 | Initializer uses `SeedSequence([seed,1,h])` and b=0. Cloning is deepcopy, which preserves independent arrays in an unaliased state; it does not repair arbitrary aliasing. |
| Physical removal | numerics.py:242–266 | Remove matching W/b/V coordinates from p,m,v,age; slice IDs/born; retain output-bias state and step/next_id. |
| Prescribed batch stream | numerics.py:275–279 | Batch generation depends on seed, epoch and data length, not outgoing parameters. |
| tanh, logits, softmax and stable CE | numerics.py:282–320 | Exact-real interpretation of source equations, not a floating-point refinement proof. |
| Deterministic class ties | numerics.py:323–332 | Common logits up to a common class scalar preserve all argmax ties in reals. |
| Full gradients | numerics.py:335–348 | The proof explicitly uses R1=0 to preserve the hidden gradient; loss equality alone is insufficient. |
| Global clipping, ordinary Adam, ages, bias correction and step | numerics.py:351–393 | beta1=.9, beta2=.999, epsilon=1e-8; all four blocks in the global norm. LR=.003 and clip=5 are supplied at training entry. |
| Training defaults and int64 validity | numerics.py:396–422 | Fixed-width updates; source refuses a step after the int64 limit. For K source-domain steps, initial_step+K<=2^63-1. |
| Growth is outside equivariance result | numerics.py:425–453, especially446–450 | Proposal scale depends on mean raw outgoing norm clipped to[.05,2]. |
| Raw squared norm | numerics.py:456–463 | Equal mean shifts can change row norm; comparisons are of squared norms. |
| Cached-ranking tolerance boundary | numerics.py:585–592 | Tolerance uses raw-logit and absolute-outgoing bounds; no invariance is claimed for it. |
| Controller width/probation/constants | engine.py:16–19 | initial width8, minimum4, maximum48, probation2, batch128, epochs120. |
| Deletion opportunity, eligibility, admission and strict selector | engine.py:189–224 | Eligible positions satisfy event-born>=2; min uses `(norm_squared,stable_ID)`. Budget checks precede selection. The witness only addresses an admitted opportunity. |
| Candidate and unchanged continuation refits | engine.py:225–235 | Fixed same-stream refits are covered once a fixed branch is specified; different selected IDs need not couple. |
| All-unit utility cohort eligibility | engine.py:406–433; R1 addendum | Complete failure-free cohorts include feasibility failures; earlier feasible-only wording must not narrow R1. |
| Selected checkpoint and paired endpoint | engine.py:436–488 | Common streams120/121, full continuation once, each unit removed afresh from selected, immediate vs selected and recovered vs continuation. |

The development protocol specifies3102 fit rows and batch128, hence25 minibatches per epoch and K=50 for its two-epoch endpoint. The two-row engineering fixture has K=2. This bridge uses the specified row counts and stream rules, without inspecting any dataset or executing a fit. It compares fixed update budgets, not equal FLOP costs across different widths.

## Proposed source-level statements

### DG1 — Training commutation with outgoing class-common translation

Domain: finite real d-by-h-by-6 tanh/softmax-CE state with matched valid optimizer moments and coordinate ages; nonempty finite common minibatches with valid labels; no structure edits or other training terms. State fields are independent mathematical arrays. T_a changes V only to V+a1^T and preserves all metadata and optimizer state.

Conclusion: every full gradient coordinate agrees; therefore global clipping and ordinary Adam updates agree. For every finite prescribed sequence, F_K(T_a s)=T_a(F_K(s)), with identical M,Q,A and metadata at corresponding steps. Natural counters give all finite K; the source integer contract restricts K as above. Finite-real existence follows from Q>=0, positive bias corrections and positive epsilon.

Dependencies: common-logit-shift softmax/CE identity; exact residual class sum zero; explicit hidden-gradient formula; coordinatewise Adam recurrence. No zero-sum Adam update assumption and no optimizer transformation beyond keeping its fields equal.

### DG2 — Fixed-ID physical deletion and complete CE endpoint invariance

Domain: DG1 plus a fixed original stable ID j and a deletion leaving positive width. D_j slices all unit-associated optimizer/parameter/metadata fields; every branch starts from a fresh original selected state. E is any fixed nonempty finite evaluation set. Full and deleted branches use the same prescribed stream.

Conclusion: D_j T_a=T_(a without j) D_j. Each per-row CE of the selected state, each deletion, common continued full reference and each recovered deletion is invariant. Consequently all fixed-ID immediate and paired recovered CE-difference vectors and their means are invariant simultaneously. This includes K=50 for the specified two-epoch protocol.

Dependencies: DG1, source slicing, stable-ID alignment, same E. Equality is between translated and original states for the same ID and same endpoint; it does not identify different IDs or immediate vs recovered effects.

### DG3 — Strict selector change on a legal supplied-state domain

Domain: d=5,h=8,C=6, W=0,b=1,c=0; V rows (1,2,3,3,3,3,3,3) times q=(1,-1,0,0,0,0); independent zero M,Q,A, step0, IDs0–7,born0,next_id8. At event8 all units satisfy probation and width permits deletion. Condition on admission of the opportunity.

Conclusion: a=(2,0,...,0) changes the unique raw-squared-norm minimizer from ID0 to ID1: (2,8,18,...,18) becomes (26,8,18,...,18). All eight units have nonzero active centered contributions. For two x=0,label0 evaluation rows, ID1 has strictly larger positive immediate CE effect than ID0; both fixed-ID immediate and recovered vectors remain invariant by DG2. No recovered ordering or sign is asserted.

Dependencies: direct integer norm arithmetic and strict monotonicity of f(u)=log(1+exp(-2u)+4exp(-u)). All initial entries are representable in the source dtypes. No reachable-checkpoint claim or executed source-validation claim follows.

### DG4 — Centered row norm identity

For m=mean(v), ||v+a1||^2=||v-m1||^2+6(m+a)^2. Thus centering removes this translation component. This is an algebraic invariant only, with no estimator-quality, controller-adoption or experiment-arm implication.

## Exact unresolved obligations and exclusions

1. **Formal verification:** translate the analytic softmax/tanh, finite-array, clipping, coordinate-age Adam, deletion and induction arguments into a checked system. Source correspondence, theorem dependencies and any denominator integration remain the formal owner's decision after intake. No canonical entry is added here.
2. **Source refinement:** the proof interprets source arithmetic over exact reals. It does not verify Python/NumPy execution, nonaliasing for every validator-accepted input, floating-point error, finite-precision overflow/underflow or runtime failure behavior. No numerical tolerance equality or gate-boundary decision is certified.
3. **Reachability:** prove a corresponding selector-changing pair under the fixed specified seed initialization/training convention before asserting an actual run exhibits it. The supplied event8/step0 witness is not a controller history; merely shifting an initialization changes that convention.
4. **Recovered usefulness:** no sign, ordering, magnitude, threshold crossing, ranking accuracy or empirical utility of recovered contributions is determined. The only recovered conclusion is fixed-ID translation invariance.
5. **Adaptive behavior:** neither whole-controller trajectories nor proposal scale, cached-ranking tolerance, chosen deletion, acceptance, stopping, journals or resource outcomes are invariant by this proof. Fixed finite batches and fixed deletion branches are essential.
6. **Research claims:** no novelty search, new mechanism, screen, threshold, arm, generalization/efficiency claim or better controller is part of this pass. The unchanged experiment retains its original arms and separate all-unit immediate/recovered endpoints. Both global gates remain unmet.

The earlier moment-state obstruction varies optimizer memory and recovery effects at fixed parameters; DG1–DG3 keep memory equal and preserve recovery effects while varying selection. Duplication changes width and needs its special optimizer/clipping bridge; this translation uses ordinary Adam at unchanged width. Newborn rotation is a local geometry question, whereas this class-common output translation is a global fixed-width symmetry over reals. These are distinctions from existing project results, not literature priority assertions.
