# R04-E01 prospective independent experimental review

2026-10-12 local date. Read continuous research AUTHORIZATION.md, CONTROL.json, COLLABORATION_PROTOCOL_EN.md and EXPERIMENT_ROUND4_PROMPT_EN.md before work. CONTROL is active; STOP.json is absent. This reviewer writes only round4/review. It complements, and cannot replace, the required external theory/coordinator review bound to the eventual frozen protocol and implementation hashes. No new held-out predictive results have been accessed.

## Primary threats to resolve

The previous dynamic models could use a structure split unavailable to the fixed fitting/selection procedure, and schedules/stopping differed. A new task alone does not remove these confounds. Specify exact row IDs and roles for every arm, and make the information available to fitting, intermediate selection and outer configuration selection the same. A fixed model can use the same selection gate for identical checkpoint/stopping opportunities while a separate development split selects global hyperparameters for all arms. Dynamic topology selection still creates different adaptive query counts; quantify and disclose that distinction rather than claiming identical statistical information use.

Alternatively, compute structural decisions solely on the fit sample available to all arms. This changes the transferred learner's data protocol and must be labeled an equal-information variant rather than an exact frozen reproduction. Do not switch between these policies after seeing predictive test outcomes.

Use the same declared learning-rate families, absolute schedule horizons, checkpoint grid and stopping policy in dynamic, grow-only and fixed arms. Local candidate refits must consume the same ordered minibatches and rate indices as continuation. All rejected branches and continuation are paid; a selected branch's effective epoch counter must not quietly reset a schedule. Restoring a checkpoint does not refund subsequent computation. Freeze whether the final model is last-state or gate-selected state, and save the relevant full optimizer state.

## Two comparisons and accounting

A supplied-width scratch comparison remains conditional on each dynamic run's final width. Retain its width/seed/config dependencies, full discovery and retraining cost, and any tuning at those widths. Reuse identical requests honestly; a reused artifact is not another independent model. Equal minibatch seeds do not imply equal initial states across widths.

An independent fixed architecture search needs a prospectively finite width/rate/schedule/stopping menu and a declared allocation rule. Charge all selected and rejected trials, initialization, checkpoint scoring and search decisions. Equal trial count and equal work are distinct; if a shared work ceiling forces asymmetric trial sets, record the allocation and its limitations. Compare one-off development-plus-training and explicit repeated-use scenarios separately; do not hide accumulated method development or reinterpret it as a required per-fit expense.

Keep one clearly designated CE contrast primary, a fixed practical margin, separately reported accuracy, a size/inference condition, and a total-cost condition. A useful tradeoff requires the declared conjunction, not whichever endpoint happens to be favorable. Use descriptive uncertainty appropriate to few optimization seeds on one split. State the status of secondary ablations and multiple contrasts before evaluation, and retain all results without outcome-dependent extra seeds, width points or stop rules.

## Operational unit diagnostics

For a saved trained model and a declared training-side diagnostic sample D, define instantaneous unit removal as an actual intervention holding all retained parameters fixed:

    Delta_j(0) = mean_D CE(delete_j(theta)) - mean_D CE(theta).

This identifies the immediate effect of the specified removal in that state. It does not prove population necessity, long-term usefulness or a causal effect of having grown the unit during training. Save per-example changes and all units, not only favorable removals. Distinguish removal-harmful, neutral and removal-helpful units using a prespecified numerical/practical threshold; positive average contribution is not a statement that every neuron matters.

For recovery, start continuation and the deleted state from matching saved parameters/optimizer states, then apply K identical ordered updates under a frozen rate schedule. Define

    Delta_j(K) = mean_D CE(refit_K(delete_j(theta)))
                 - mean_D CE(refit_K(theta)).

Charge both continuation and deleted refits, and all evaluation calls. If one continuation is deterministically reused for all removals, charge the actual unique work and disclose reuse. Preserve optimizer-coordinate slicing and avoid fitting on D. Recovery is conditional on the chosen budget K; it does not show that arbitrarily long recovery is impossible. Failed/nonfinite branches are results, not omissions.

Birth/death/survival summaries should follow only the selected trajectory. Distinguish proposed candidate births from committed births, and offered deletions from actual removals. Reconstruct identities across events and enforce initial units + committed births - committed deaths = final units. Survival is descriptive, not itself evidence of predictive contribution.

## Probability diagnostics

On existing saved development predictions, retain CE as primary and add a precisely normalized multiclass Brier score, fixed-bin confidence/calibration summaries, and confidence on correct/incorrect predictions. State ECE bin boundaries and weighting; ECE is bin-dependent and is not a substitute for a proper loss. All fitting or calibration variants require their own prospective training-side plan; no temperature or checkpoint may be chosen using new held-out labels. Disagreement between accuracy and CE is an observation; overconfidence and distribution shift remain hypotheses unless directly examined.

## Execution and review boundary

Small synthetic implementation checks are permitted only when the root confirms no conflicting training batch. No full model rerun is needed for saved-array reconstruction. Respect one experiment training batch, at most two compute threads, the 30-minute batch/1-GiB storage checkpoint policy and human STOP checks. Independently verify old manifests, protocol/code/data hashes, row separation, actual update streams, selection reconstruction, model and optimizer shapes, all ledgers, all saved metrics after parent evaluation, and all failures. Formal identities and source claims must remain separate from empirical accuracy or timing observations.

## Prospective main-protocol v1 assessment

Reviewed `PROTOCOL.md` before any new-task training, at SHA-256 `d3f352d21290ba3c5d8ba78551602493d1f0231c0d58cd593bfe2eb54b0928e7`; an exact copy is retained as `PROTOCOL_v1_reviewed.md`. The shared fit/gate/outer-development roles, common 120-epoch schedules and checkpoint selection, identical rate/schedule HPO menu, explicit finite fixed grid, conditional-width dependency, primary interval/utility conjunction, multiplicity limits and no-outcome-dependent expansion adequately address the requested design concerns. Same rows and selection opportunities do not imply equal adaptive gate-query counts; the protocol correctly discloses this.

One material dimensional concern was raised before freeze. With C classes and normalized softmax residual R=P−Y, every row sums to zero, so `1^T(R^T X)=0` and rank(R^T X) ≤ C−1. For six classes a requested sixth SVD birth direction is therefore null in exact arithmetic; at full residual rank five it is the common-logit-shift direction. A zero-incoming neuron with that uniform outgoing direction has zero CE gradient in exact arithmetic, apart from finite-precision symmetry breaking. Merely capping the menu at C avoids a shape mismatch but retains this direction. Recommend a prospective cap at C−1 (menu 4/5) or an explicit scientific justification for retaining the null direction; do not alter it after outcomes.

`six_class_gradmax_rank_check.json` provides a small non-training synthetic check: the sixth singular value is 8.48e−17, common-shift alignment is 1.0 and maximum residual projection is 6.67e−16. This illustrates the real-arithmetic argument; it is not a proof of universal floating-point behavior. The final adaptation and source/protocol hashes still require the external theory/coordinator review mandated by the collaboration protocol.
