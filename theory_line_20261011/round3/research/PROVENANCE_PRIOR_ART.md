# Round 3: shadow provenance and closest prior art

Date: 2026-10-11. Read the third theory dispatch, experiment round-2 protocol/interface, live and frozen controller/runner sources, shadow records, production counterparts, source manifests and training-side split manifests. No official test payload, `test_metrics.json`, test arrays, or final-test metric file was opened. Previously reported test conclusions are not inputs to this audit. Prior artifacts and `formal_verification_20261011/` are untouched.

## Available mixed-menu evidence

The existing shadow records are sufficient to reconstruct midpoint ranking, endpoint eligibility, the full-rule winner, excluded eligible alternatives and local score regret. They are **not sufficient to directly load pre-event or midpoint Adam states**.

| Source under `experiment_line_20261011/round2/results/` | Runs / stored events | Distinct observed opportunities | Candidate trajectories | Fit / structure rows | Midpoint / final updates |
|---|---:|---:|---:|---:|---:|
| `shadows/q{1,2}_2011100{0,1}_lr0.003.json` | 4 / 48 | 24 | 116 distinct, 232 stored | 2672 / 571 | 21 / 42 |
| `transfer_shadows/screened_2011220{0,...,7}_lr0.01.json` | 8 / 96 | 96 | 464 | 5242 / 1120 | 41 / 82 |

Optical q1 and q2 follow the same selected trajectory at both seeds and duplicate the same candidate evaluations. Their 48 records must not be counted as 48 independent or distinct opportunities. Using q1 alone gives 24 development opportunities. Each trajectory has 12 events. The first event contains continuation and two growth candidates; the remaining 11 have continuation, two growth and two deletion candidates. Transfer therefore has 96 continuation, 192 growth and 176 deletion rows. Within-run events and within-menu candidates are dependent observations, not additional statistical replicates.

### Exact fields and their use

Each run has `seed`, `lr`, `config`, `events`, production `cost`, separate `shadow_cost`, timing fields, `final_model_sha256`, and training-side `development` metrics. The latter were not used to choose or calibrate a new theory rule in this audit.

Each event records:

- `event`, `epoch`, `start_step`, `end_step`, `start_model_sha256`, `width_before`, `width_after`, `selected_order`, `action`;
- `proposal` and `ablation_ranking`, useful for identifying generated growth/deletion choices;
- `screen.first_minibatch_sha256` and `screen.second_minibatch_sha256`;
- `screen.midpoint`: **every** candidate's `order`, `kind`, `width`, mean `ce`, width-penalized `score`, per-example `losses`, first-epoch `fit_work`, `updates`, and `model_sha256`;
- `screen.shadow_all_final`: **every** candidate's full-refit per-example `losses`, `ce`, `kind`, `order`, `width`, `changed_ids`, `params`, cumulative `fit_work`, `updates`, `clipped`, full-stream hash, parameter hash, `initial_ce` scalar, `midpoint_ce`, `mean_gain`, `empirical_se`, `eligible`, and final `score`;
- `survivor_orders`, `ranking_orders`, `screened_out_orders`, `shadow_full_winner_order`, `missed_full_winner`, and `excluded_beneficial_orders`;
- top-level `candidates` contains only actual surviving candidates after final selection filtering. **Use `shadow_all_final`, not this shorter list, for full-menu counterfactual evaluation.**

The row label order agrees between midpoint and endpoint arrays. Thus paired gain means and sample standard errors can be recomputed without fitting or reading raw inputs. `initial_ce` is only a scalar; no initial per-example loss array is stored in these events.

The final `<stem>.npz` contains all p/m/v/age tensors plus `ids`, `born`, `step`, `next_id`. `<stem>_checkpoints.npz` has only the selected path's p tensors at epochs 0,5,...,60 (52 arrays). These are post-opportunity parameters, not the pre-refit states at epochs 3,8,...,58, and not the midpoint states. Event `model_sha256` and `start_model_sha256` hash **parameters only**. They do not independently certify inherited moments/ages. Reconstructing a trajectory derivative or coupled Adam state requires deterministic replay from initialization with the frozen source and training data, plus new state captures under round3; a parameter hash alone is insufficient.

### Verification completed

`research/audit_shadow_provenance.py` is a read-only reproducible audit. It opens fixed allowlisted filenames and prints JSON; it writes no result files and imports no runner. Execute from the project root:

    .venv/bin/python -B theory_line_20261011/round3/research/audit_shadow_provenance.py

It verified all frozen source copies against their manifests; training-file and split hashes; 12 events per run; per-example lengths and means; first/full update counts; reconstructed first/second epoch stream hashes; all endpoint eligibility predicates, score values and full winners; and production/shadow identity of decisions, parameter hashes and production ledgers. Optical production counterparts are in `results/development`; transfer counterparts are in `results/transfer_pilot`. No test-metric file is required for those checks.

The audit reproduces zero missed full winners on Optical and one on transfer, with maximum and total transfer local score regret `0.0015062367099780843`. This is a same-state, same-stream structural decision comparison. It says nothing about the sign of subsequent training/test changes after the selected path diverges.

Relevant immutable identifiers:

| Item | SHA256 |
|---|---|
| Both shadow stages' `code/controller.py` | `d84189630bfe0f88a9a330262f14d4ecb9bc04f3a54c91d06fb53dad14fe29fe` |
| Optical frozen `code/run_study.py` | `bd256c48e7132456de22d80f1ed416493140ec051153af6c8fd90621886b0f0b` |
| Transfer frozen `code/run_study.py` | `3d6589100618daa1d855fce275fb26f429f8f8cf2188df2bedb86c4a64777a5d` |
| Both `stage_a/code/cached_rank.py` | `e6a4b2694f0ed040e2169e0a2e75fdc4f91bedf6e81fe3feba5e02a4c08d68a9` |
| `configs/optical_split.json` | `4fccea197609a6ef0e0d805b7e8f752c51bc938ae68dc41250ad6651f4b33e8d` |
| `configs/pendigits_split.json` | `5e867a6d8dc335ccb054010d565721924e96927861c98d881fa866e0a14434f3` |
| `optdigits.tra` | `e1b683cc211604fe8fd8c4417e6a69f31380e0c61d4af22e93cc21e9257ffedd` |
| `pendigits.tra` | `e2b9eb9f0d0467e2b64a4816a3420edf2b8043447576f4b84337aba44a9f97d3` |

The audit prints every shadow-record hash as well. Its source uses two explicit stage specifications rather than recursively loading result directories. For raw training-side replay, apply saved split IDs and divide Optical inputs by 16 or Pendigits inputs by 100. Do not call the runner's evaluation entry point; its source contains a separate test loader. Reusing a copied runner can also write split/config/output artifacts, so a dedicated read-only loader is preferable.

## The actual endpoint objective must include eligibility

For candidate i let `g_i = loss_continue,final − loss_i,final` as a vector over the structure examples. The controller uses:

- continuation: always eligible;
- growth: `mean(g_i) > .002 + .5 * std(g_i, ddof=1)/sqrt(N)` (strict);
- deletion: `−mean(g_i) <= .002` (inclusive).

Among eligible candidates it minimizes `(mean(loss_i,final)+.001*width_i, width_i, order_i)` lexicographically. Regret is the selected candidate's endpoint score minus the smallest **eligible endpoint** score. Matching the omitted winner identity is a different event from zero scalar regret if exact scores tie. Discontinuous eligibility makes a scalar-score-only early-ranking guarantee incomplete: an early low score may belong to a finally ineligible growth candidate. Continuation supplies a permanently eligible fallback.

The full-refit observer is paid historical computation used to measure errors. An implementable screen may access its prescribed early losses, complete current state, known future stream, and executed continuation; it must not read other candidates' endpoint shadows before deciding. A maximum residual computed from all shadows is an oracle diagnostic/empirical assumption, not an observable certificate for those same decisions.

## Closest primary theorems, rather than a broad survey

### Hyperband already has a deterministic finite-endpoint simple-regret theorem

**Li, Jamieson, DeSalvo, Rostamizadeh and Talwalkar, “Hyperband,” JMLR 18(185), 2018.** Inspected §5.2 Eq. (2), §5.4 Theorem 8/Fig. 10 and Appendix B.7, with an independent second reader. Theorem 8 fixes n arms with terminal values `nu_i = loss_i,R`, not asymptotic optima. A common nonincreasing envelope satisfies `|loss_i,t − nu_i| <= gamma(t)` and `gamma(R)=0`. With inverse envelope defined by first crossing, the finite Successive Halving budget condition is

\[
B\ge\eta(\log_\eta R+1)\left[n+\sum_{i=1}^n
\min\{R,\gamma^{-1}(\max\{\epsilon/4,(\nu_i-\nu_1)/2\})\}\right].
\]

It yields terminal simple regret at most epsilon/2. This fixed-menu statement needs no independent-arm assumption; random configuration sampling enters other theorems. It supplies no Adam-specific convergence envelope and no growth/deletion eligibility analysis. Consequently finite-horizon loss-envelope allocation is established prior art; the new work would need a justified, useful envelope and faithful objective mapping. [Full paper, Theorem 8](https://jmlr.org/papers/volume18/16-558/16-558.pdf#page=30).

### Non-stochastic best-arm identification distinguishes success from certified stopping

**Jamieson and Talwalkar, “Non-stochastic Best Arm Identification and Hyperparameter Optimization,” AISTATS 2016.** Inspected §2, Remark 1 and §3.1/Theorem 1. Arms are convergent sequences fixed independently of allocation decisions (an oblivious adversary). Successive Halving identifies the best limit under a budget depending on gaps and the inverse maximum convergence envelope. Allocation may be adaptive while the arm sequences remain fixed. Remark 1 explicitly explains that unknown convergence rates prevent a certificate that a returned arm is best or epsilon-best: arbitrarily late reversals remain possible. The algorithm need not receive an envelope as an input, but its guarantee depends on one. This is the closest warning against turning an observed early learning curve into a sound stopping rule. [Full paper](https://proceedings.mlr.press/v51/jamieson16.pdf#page=3).

### Paired update recursions are classical; their optimizer hypotheses matter

**Hardt, Recht and Singer, “Train faster, generalize better,” ICML 2016.** Inspected §2.1/Lemma 2.4, §§3.1–3.3, Lemmas 3.3/3.6 and the convex theorem proof. The growth-recursion lemma controls the separation of two update sequences using expansiveness and bounded perturbations. Gradient updates are `(1+eta*L)`-expansive for L-smooth losses, with stronger bounds under convexity and step-size conditions. This precedes multiplying local stability factors and summing perturbations along paired training trajectories. Its SGD bounds do not automatically cover inherited-state Adam or dimension-changing edits; the state map and regularity constants must be justified separately. This report borrows the deterministic recursion idea, not the paper's population-generalization conclusion. [Primary PDF](https://proceedings.mlr.press/v48/hardt16.pdf#page=3).

### Common random numbers do not themselves bound a realized ranking error

**Glasserman and Yao, “Some Guidelines and Guarantees for Common Random Numbers,” Management Science 38(6), 1992.** Inspected §§1–2 and §6/Lemma 6.1. The variance identity includes a negative twice-covariance term; common inputs help when they induce suitable positive dependence. Their guarantees impose monotonicity/continuity conditions, and the sensitivity result needs pathwise continuity or Lipschitz assumptions with moment control. Merely sharing random inputs is not a deterministic proximity or ranking certificate. Here, fixing the minibatches makes both trajectories deterministic for the local question; calling their difference a control variate does not provide an unseen-remainder bound or unbiasedness. [Author-hosted primary PDF](https://business.columbia.edu/sites/default/files-efs/pubfiles/4261/glasserman_yao_guidelines.pdf).

## Exact mapping and limits for this learner

Freeze the opportunity state, each edit, inherited moments/ages, future minibatches, learning rate, clipping rule, gate rows and full horizon. Each candidate then generates one predetermined finite loss curve, regardless of how the screen allocates evaluation effort. Pausing/resuming that same curve fits the fixed-menu multi-fidelity setting. Resetting moments, changing batches or step sizes because of rival scores changes the underlying arms and requires a separate argument. Adaptive construction of the *next* menu does not make the present fixed-menu lemma invalid, but local regret does not accumulate into a final-training guarantee without additional control.

The elementary interval rule is inherited reasoning: if endpoint score i is in `[L_i,U_i]`, an arm with `L_i` above an upper bound supplied by a **certainly eligible** alternative cannot win. If an evaluated eligible candidate has score s and all unrefit possibly eligible arms have `L_i >= s-epsilon`, local score regret is at most epsilon. These are immediate interval consequences, not a new optimizer theorem. Growth eligibility additionally needs control of its paired gain mean and standard error; endpoint CE means alone cannot establish it.

There is a useful exact identity for a paid continuation. Let r be the midpoint, K the endpoint, and 0 denote continuation. The paired-drift predictor is

\[
\widehat\ell_{i,K}=\ell_{i,r}+(\ell_{0,K}-\ell_{0,r}),\qquad
e_i=(\ell_{i,K}-\ell_{i,r})-(\ell_{0,K}-\ell_{0,r}).
\]

Every quantity is a vector of per-example losses. This adjustment adds the **same** mean to all midpoint scores, so it cannot change their ranking. Its predicted candidate/continuation gain vector is exactly the midpoint gain vector; hence its predicted growth eligibility standard error also remains the midpoint value. Its potential value is a smaller *candidate-specific residual envelope* for e_i, not the common shift alone. Stored shadows permit measuring e_i, but do not reveal a prospective bound for an unseen remainder.

For a coupled Adam proof, parameters alone are not the state: propagate first moments, second moments and coordinate ages, with a consistent embedding/mask for different widths. A shared minibatch does not imply shared gradients or clipping factors. Finite epsilon prevents division by zero, but does not by itself establish a globally Lipschitz map in the raw second-moment coordinate near zero because the square root is not Lipschitz there. A positive second-moment floor, a suitable transformed metric, or a separately proved weaker modulus is needed for that route. Bounds on gradient variation and remainder terms must hold over the paired trajectories, not merely at observed endpoints. These are applicability conditions, not claims that any useful constants have been verified.

## Corrected scope of the old state-pair example

The round-2 witness distinguishes neither all available observations nor all safe screening procedures. It obstructs an instantaneous interface that omits a first moment. Its two states have different executed continuation losses; their deleted branches stay at log 2. Therefore a screen given the paid continuation can distinguish that pair, and the witness supplies no indistinguishability theorem for the fuller round-3 interface. Full-state reachability from actual training is also unproved. This correction is recorded here without rewriting the historical proof.

## Decision standard and inspection limits

The priority is a useful conditional local-regret/abstain-and-refit rule, not repackaging a standard interval lemma. An assumed residual envelope can support a conditional theorem. A fitted maximum or empirical quantile can support a descriptive diagnostic or a separately justified statistical claim; adaptive reuse and cross-task transfer are not automatically covered. Neither high correlation nor zero failures on duplicated Optical opportunities establishes a deterministic bound.

If the useful envelope requires completing every candidate, or a sound cheap envelope leaves all candidates unresolved, save that failure. A second distinct attempt may test paired residuals with explicitly declared assumptions and costs. If it also fails to justify an actionable rule, the evidence supports stopping this theory branch rather than offering another unverified refinement. No useful positive bound, general screening impossibility, novelty, or population guarantee is established by this prior-art audit.

Inspection was targeted. Primary full sections/theorems above were read; the two allocation papers received a separate reader. No broad survey of every multifidelity or Adam-stability variant, complete repository audit of cited papers, or priority certification is claimed. The local provenance script performs no fitting and no test access. The experiment round-3 interface was not present when the initial inventory was read; this audit does not depend on it.
