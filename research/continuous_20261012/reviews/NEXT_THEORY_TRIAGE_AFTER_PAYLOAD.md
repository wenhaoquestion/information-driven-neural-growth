# Next theory triage after the conditional payload result

**Recommendation: one bounded scientific task is justified. Investigate whether the single-challenger deletion ranking depends on a softmax parameter redundancy even when every unit's immediate and paired finite-budget recovery contribution is unchanged.** This is a question about interpreting the planned learner and unit-utility experiment, not another resource/accounting task. Do not change the frozen three-arm protocol.

Review time: 2026-10-15T06:39:36.610673+00:00. CONTROL active and both STOP forms absent at opening and closure. Read-only triage; no theorem proof, numerical experiment, literature search, peer message or formal/experiment owner edit was performed. The candidate question below remains unproved by this triage.

## Exact question and why it matters now

The proposed candidate deletes the eligible unit with the least current squared outgoing-row norm, then pays for its two-epoch contest. This replaces the screened reference's data-dependent ablation ranking. See [CONTRACT_v1.md:25](</Users/question/Desktop/信息论驱动的神经元分裂和结构自适应/experiment_line_20261011/round4/cost_contract/CONTRACT_v1.md:25>) and source `contract.py:146–164`; the source review explicitly calls this a heuristic, not a contribution certificate (`STATE_CAUSAL_REVIEW.md:24`). The planned all-unit diagnostic measures immediate removal and paired two-epoch recovery, not norm size: `DEVELOPMENT_PROTOCOL_v1.md:28–34`, with the all-complete-cohort trigger clarified in `revisions/r1/DEVELOPMENT_PROTOCOL_ADDENDUM_R1.md:5–13`.

For the actual finite tanh/softmax-CE network, consider changing each outgoing row from `V_j` to `V_j + a_j * 1_C`, with finite real constants `a_j`. Keep all incoming parameters, all optimizer moments and ages, IDs, birth events and future minibatch order fixed. The proposed question is:

> Can two such states select different eligible deletion IDs under the raw outgoing-norm rule, while preserving their predictive distributions and the complete vector of immediate and K-step paired recovered deletion effects on every specified finite evaluation set? If the stronger finite-K statement fails for the actual Adam/clipping/deletion semantics, identify the exact failure and give the narrowest correct result.

Here `K` is the fixed number of updates in the protocol's two absolute recovery epochs, with a general finite-K statement allowed as a means of covering that endpoint. This tests whether a cheap local selection statistic is determined by the functional behavior that the utility experiment measures. It does **not** ask for a new safe screen, a better growth direction, a guaranteed deletion benefit, or a new experiment arm.

This is more specific than the existing disclaimer that norm is not a contribution certificate. A positive result would give an exact representation-dependence limitation with full optimizer and recovery semantics. A negative result would identify where the expected symmetry breaks and prevent a mistaken interpretation. Neither outcome would show the actual frozen seeds suffer a bad deletion, that the candidate cannot succeed, or that centering the weights would improve it.

## Finite model and source anchors

Use the source-bound E05v1 numerical files copied into `theory_line_20261011/round4/adapter_payload_bounds/source/`, whose hashes were independently checked in the completed payload intake. These are semantic references; do not import or execute them.

- `numerics.py:282–310` gives tanh logits, softmax and CE. `335–348` gives the full hidden and output gradients; a loss-level observation alone is insufficient to infer equality of the subsequent update.
- `numerics.py:351–390` gives the global gradient norm, clipping, ordinary Adam moments, coordinate ages, epsilon and parameter update. Fix beta1=.9, beta2=.999, epsilon=1e-8, LR=.003 and clip5, matching the development protocol. No weight decay or parameter-dependent penalty is present in this update.
- `numerics.py:242–266` physically slices every matching parameter/moment/age coordinate and stable metadata. The symmetry must be checked after each fixed unit deletion, not only in the full model.
- `numerics.py:456–463` computes uncentered squared outgoing norms. `CONTRACT_v1.md:22,25` fixes eligibility and stable-ID tie breaking.
- `engine.py:451–488` supplies one paired continued source, common absolute streams120/121, every single-unit deleted branch, and the exact immediate/recovered endpoint subtraction. The planned experiment uses 25 minibatches per Landsat epoch, hence K=50; the tiny engineering fixture uses a different finite K and is not a substitute for this scientific endpoint.

Assume finite nonempty fit/evaluation sets, finite valid network/optimizer states, nonnegative second moments and legal integer ages, deterministic shared batches, finite update horizon, and exact real arithmetic. Make any stronger reachability assumption explicit. A pair of freely specified valid states or shifted initializations must not be described as two outputs of the fixed seed convention. Float64 equality, overflow behavior and strict gate-boundary equality require separate analysis and are not part of this initial mathematical task.

Restrict the coupling to ordinary training and the fixed single-unit deletion/recovery intervention. **Do not assert full-controller equivariance:** growth uses the mean raw outgoing norm to set its clipped proposal scale (`numerics.py:446–450`), and the norm-based deletion choice itself is the object under examination. Either can change subsequent structural history. There is no need to add a second growth-scale project to this task.

## Why this does not duplicate a completed branch

The reviewed current sources supply nearby results, but not this exact question:

1. R04-B1/B2/B3 concern the actual newborn first step, its remainder and a finite-step SVD counterexample (`FORMALIZATION_INTERFACE.md:139–255`). They do not establish deletion-selector invariance or paired recovery equivalence.
2. R04-O1/O2/O3 concern rotating a newborn block in a fixed output subspace (`FORMALIZATION_DELTA_ORIENTATION.md:9–43`). The existing analysis explicitly says that rotation is not a global tanh-network symmetry (`research/BLOCK_ORIENTATION_ASSESSMENT.md:228`). A class-common outgoing translation is a different transformation and needs its own source connection.
3. R04-C1/C2/C3 deal with neuron duplication and a specially transformed optimizer/clipping rule. The proposed question keeps width and the ordinary optimizer unchanged and studies a different redundancy.
4. The Round2 state-pair obstruction already proves that identical parameters/immediate observations can conceal different recovery effects when optimizer first moments differ (`round2/manuscript/finite_adam_deletion.tex:101–120`). Do **not** redo it. The proposed question instead keeps optimizer state the same and asks whether changed norms can coexist with unchanged recovery effects.
5. The fixed-dictionary recourse paper already explains why locally necessary units need not imply global compactness (`manuscript/structural_recourse.tex:286–302`). Do not recast that result as a new all-unit-necessity theorem.
6. Hard screening, local-score replacement and historical cost-crossover failures remain closed. No new rejection bound, candidate schedule, threshold or cost-cap proof is requested.

A targeted search of the theory manuscript, Round2/3 results and Round4 research notes found discussion of class-centered residuals and newborn rotation, but no completed statement connecting this outgoing-row translation to raw-norm deletion choice and the paired finite-budget utility vector. This is a bounded repository finding, not an exhaustive mathematical-literature or novelty claim.

## English candidate task for the existing theory conversation

**Proposed task ID: R04-T-DELETE-GAUGE-01. Dispatch only after the coordinator verifies the existing theory conversation is idle.**

Investigate one exact theoretical question motivated by the frozen single-challenger experiment: can the outgoing-row translations V_j -> V_j + a_j * 1_C change the norm-selected eligible deletion ID while leaving every unit's immediate and fixed-budget paired-recovery CE contribution unchanged?

Use the frozen E05v1 source copies in theory_line_20261011/round4/adapter_payload_bounds/source/ and the existing DEVELOPMENT_PROTOCOL_v1.md/R1 addendum as semantic references. Do not change the protocol, numerical learner, source registry, formal project or canonical paper. Read current CONTROL/AUTHORIZATION/STOP before work. Work only in a new theory-owned task directory.

Deliver a concise mathematical note that proves or refutes the precise statement in real arithmetic for finite datasets and the actual tanh/softmax-CE model, ordinary Adam(.9,.999,1e-8), coordinate ages, global clip5, LR .003, common finite batch sequence and physical deletion. If an all-finite-K coupling is valid, connect it explicitly to the two-epoch recovery definition. Include a finite valid-state example in the six-class, legal-width domain with at least two eligible units and a strict change of the selected ID; prefer nonzero active class-centered contributions rather than relying solely on dead padding. State exactly which immediate/recovered endpoint distinctions the example establishes. Do not claim two source-seed-reachable endpoints without proving that stronger fact.

Acceptance requires (a) model-to-gradient, clipping, optimizer and deletion connections, not only softmax loss invariance; (b) explicit metadata/tie assumptions; (c) one exact witness or a precise obstruction with its correct restricted domain; (d) distinction from the existing moment-state obstruction, duplication and newborn-rotation results; and (e) an interpretation paragraph for the unchanged three-arm/all-unit experiment. A centered norm may be mentioned only as a mathematical invariant if warranted, not adopted as a better controller or justified by outcomes.

Stop after one bounded proof/counterexample pass, at most60 minutes of analysis and10 MiB of new text. No model execution, training, saved-state/holdout inspection, literature novelty claims, compiler invocation or peer messages in this first pass. If the strong finite-K claim cannot be closed within the bound, preserve the exact unresolved step and return it; do not start another mechanism search. No result from this task authorizes another experimental arm or a respecification of the frozen protocol.

## Decision boundary

This task can proceed independently of the R2 launcher and B3 replay. It examines the currently chosen low-cost deletion mechanism and supplies a falsifiable interpretive result, so bounded idle is not necessary at this point. After this one task, do not open further speculative theory branches merely to keep the conversation active; upcoming experiment evidence should determine whether any additional mechanism work is warranted.

## Snapshot hashes

All paths below are project-relative. Source files were read as text; no referenced script was run.

| File | SHA256 |
|---|---|
| `experiment_line_20261011/round4/cost_contract/DEVELOPMENT_PROTOCOL_v1.md` | `869bcd6cb4f8f22217dbfefd9a322d3c8424cccbadf12fab5b85a340903f536e` |
| `experiment_line_20261011/round4/cost_contract/CONTRACT_v1.md` | `cfcf794ec6532241622e1be418bcfd96b1d4bb96aa4481496953ea0e9dac13b6` |
| `experiment_line_20261011/round4/cost_contract/revisions/r1/DEVELOPMENT_PROTOCOL_ADDENDUM_R1.md` | `a20f8c51560aee3e6c308c33f4344df7044d286bdd5ef1007ceb14fb23053964` |
| `theory_line_20261011/round4/adapter_payload_bounds/source/numerics.py` | `1842400e32cb01fd341d08b8682bd57125fb148bd34c6df101b672f032c12512` |
| `theory_line_20261011/round4/adapter_payload_bounds/source/engine.py` | `660c1338de620185c0b56c47dffe844aee3c0be44492261e4b5125bccf000b61` |
| `theory_line_20261011/round2/manuscript/finite_adam_deletion.tex` | `58ef142afad32868aa82c2ac0c5b710d88350af4a31078c27554f42f2b90b8dc` |
| `theory_line_20261011/round4/research/BLOCK_ORIENTATION_ASSESSMENT.md` | `bca8598d4277c1a8db5bb063111a7509de8cd1707376f475716e300def1f9d73` |
| `theory_line_20261011/round4/FORMALIZATION_INTERFACE.md` | `c522029ddf669f9d84c56838db912bd231ef0bafa111688f465ead8ae55ac773` |
| `theory_line_20261011/round4/FORMALIZATION_DELTA_ORIENTATION.md` | `af8d212e5a5c65629411ef7bae6f673460e3dad43a739dfcc3d8c291dfe641ba` |
| `theory_line_20261011/round4/adapter_payload_bounds/v2/SOURCE_INTERFACE.md` | `f6fd5acd1dcdef1642e12945cde4dc42cbf7c60d2067a9bd28cb02b5ae2dd536` |
| `research/continuous_20261012/reviews/RESUME03_PAYLOAD_V2_INTAKE.md` | `eaeb36c3bcb98efddfda83c0dc7d444ee168f7882d98c0c92192566c50f48a45` |

Only this report was written by the triage. Its recommendation does not confer scientific, experiment-execution or formal-proof credit.
