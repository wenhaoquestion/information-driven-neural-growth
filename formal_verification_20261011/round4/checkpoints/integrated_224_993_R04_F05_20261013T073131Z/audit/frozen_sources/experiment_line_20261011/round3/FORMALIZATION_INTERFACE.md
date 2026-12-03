# Round 3 formalization interface

This file specifies implemented objects and proof targets. It does not certify the Python execution, floating-point arithmetic, empirical accuracy, or runtime. Round 3 is an exploratory comparison on already exposed digit benchmarks. Formal verification is maintained separately under `formal_verification_20261011/`; this experiment line does not edit it.

## Exact source boundary

The inherited controller is fixed by these SHA-256 hashes. Source links are relative to this file. The corresponding frozen transfer-pilot snapshots live under `../round2/results/transfer_pilot/sources/`.

| Source | SHA-256 |
|---|---|
| [Round 2 controller](../round2/code/controller.py) | `d84189630bfe0f88a9a330262f14d4ecb9bc04f3a54c91d06fb53dad14fe29fe` |
| [Round 2 runner](../round2/code/run_study.py) | `3d6589100618daa1d855fce275fb26f429f8f8cf2188df2bedb86c4a64777a5d` |
| [Cached ranking and fallback](../round2/stage_a/code/cached_rank.py) | `e6a4b2694f0ed040e2169e0a2e75fdc4f91bedf6e81fe3feba5e02a4c08d68a9` |
| [Legacy ranking dependency](../round2/stage_a/code/adaptive_original.py) | `f39cc01147953a3ebe924dc01df6a07464ff8f6b410cd469c788c7a210e49849` |
| [Round 3 fixed trainer, search, selection, and evaluator](code/study.py) | `e6ca7c830e3c857a35b6ba33c2b972b11e1a99427563e6401a867bc71ebd00fd` |

The Round 3 [protocol](PROTOCOL.md) specifies prospective choices. [formal_source_inventory.json](formal_source_inventory.json) records source and protocol hashes and confirms equality of all four inherited live-source hashes with their frozen transfer-pilot counterparts. Round 3 imports the inherited numerical kernels, sets one numerical thread, and checks source hashes at pilot/evaluation boundaries. A hash specifies the source version; it is not a proof of correspondence between source and mathematical definitions.

## Model and empirical objective

For input dimension d, hidden width h, and C classes, the trainable parameter tuple is W ∈ R^(d×h), b ∈ R^h, V ∈ R^(h×C), c ∈ R^C. For a row vector x,

    H(x) = tanh(xW + b),    z(x) = H(x)V + c.

For a label y ∈ {0,…,C−1},

    ell(z,y) = log(sum_k exp(z_k)) − z_y.
    L_D(theta) = (1/|D|) sum_(x,y in D) ell(z_theta(x),y).

The code computes this stably as m = max_k z_k and `log(sum(exp(z−m))) − (z_y−m)`. The shifted and unshifted forms are identical over the reals. The code additionally computes softmax inside `forward`, even when its result is discarded by `losses`; the extra work is charged by the declared accounting policy. Accuracy is separately `mean(argmax(z)==y)` and never substitutes for CE selection. NumPy's lowest-index `argmax` tie behavior is relevant to exact execution.

Pendigits uses d = 16, Optical uses d = 64, and both use C = 10. Input scaling is by the fixed constants 100 and 16 respectively. There is no learned normalization, clipping of CE, weight decay, or parameter-norm constraint. Consequently, CE is nonnegative but not uniformly bounded across admissible parameters. Empirical SEs below cannot supply distribution-free confidence guarantees without additional assumptions.

## State, counts, birth, and deletion

The optimizer state is `(p,m,v,age,ids,born,next_id,step)`. Here p contains W,b,V,c; the Adam second moment `v` is distinct from the output matrix `p['v']`. `m` and `v` have exactly the parameter shapes. `age` is an int64 array with one age for every parameter coordinate. Unit identities and birth events have length h.

The exact allocated parameter count is

    P(d,h,C) = dh + h + hC + C = (d+C+1)h + C.

Removing q hidden units reduces allocated parameters by q(d+C+1). With float64 p/m/v, int64 age/ids/born, the implementation's `state_bytes` is

    B(d,h,C) = 32P(d,h,C) + 16h.

This excludes Python objects, scalar counters, array headers, fit data, gradients, working arrays, and allocator overhead. It is not RSS or a bound on the whole process. Nonzero parameter count is computed from arrays separately and need not equal allocated count. Dense inference resources depend on shape, including allocated zeros.

A birth concatenates zero W columns and zero b coordinates, with nonzero outgoing V rows supplied by the proposal. Since tanh(0)=0, birth preserves logits in real arithmetic before any update. It retains all pre-existing parameter and optimizer entries; new m, second moments, and coordinate ages start at zero. The output bias and its state are unchanged. New unit IDs are consecutive values from `next_id`; `born` is set to the current event.

Deletion creates a deep copy and slices exactly the same keep-mask from W columns, b, V rows, all corresponding m/v/age arrays, ids and born. Output bias and its state remain. `next_id` and global `step` remain unchanged. It is dense shape deletion, not a mask over an unchanged width.

## Gradient and local-age Adam update

For a minibatch of n examples, the code uses the gradient of mean CE. With P = softmax(Z), Y the one-hot label matrix, and R = (P−Y)/n,

    g_V = H^T R,              g_c = sum_rows R,
    D = (R V^T) .* (1−H.*H),
    g_W = X^T D,              g_b = sum_rows D.

All hidden and readout coordinates are trainable. A global norm over all gradient arrays gives

    a = min(1, 5 / max(||g||_2, 1e−300)),    g_tilde = a g.

For each coordinate i, retained state (m_i,v_i,t_i), and learning rate eta:

    m_i' = 0.9 m_i + 0.1 g_tilde_i,
    v_i' = 0.999 v_i + 0.001 g_tilde_i^2,
    t_i' = t_i + 1,
    p_i' = p_i − eta [m_i'/(1−0.9^(t_i'))]
                     / [sqrt(v_i'/(1−0.999^(t_i'))) + 1e−8].

The global `step` increments once per minibatch but does not supply Adam bias correction. A new coordinate can therefore have age 1 while an inherited coordinate has a much larger age. Bounds that ignore retained first moments, second moments, or ages do not specify this optimizer. Each candidate computes its own gradient and global clipping multiplier; common examples do not imply common gradients or common displacement.

## Streams and candidate menu

Initialization uses an independent local RNG seeded by `SeedSequence([seed,1,h])`. At epoch e, minibatches are consecutive chunks of the permutation from `SeedSequence([seed,2,e])`, with batch size 128. The permutation depends on seed, epoch, and the number of fit examples, not on the model width. The final incomplete batch is retained.

The inherited dynamic run has 60 selected-path epochs. Every five-epoch block has three ordinary epochs followed by a two-epoch candidate refit. At event t, all candidates start from copies or structural modifications of the same pre-decision state. The menu is continuation, available growth amounts from {4,8} capped by width 48, and (for the full controller) available deletion amounts from {1,4} capped by eligible-unit count and minimum width 4. Growth amounts and deletion amounts are separately deduplicated and sorted. Grow-only omits deletion. Scheduled GradMax does not use the adaptive eligibility selection.

A unit is deletion-eligible for ablation ranking if `event − born >= 2`. The deletion candidates take prefixes of one common unit ranking, so multiunit deletion is not an exhaustive search over subsets. Growth directions derive from the left singular vectors of `R^T X/n`, where here R is the unnormalized probability residual. The outgoing scale is the mean current outgoing-row norm clipped to [0.05,2]. This is the implemented GradMax recipe, not a mutual-information estimator.

Continuation is a fitted candidate: it receives exactly the common refit stream and is charged. The same stream means identical ordered minibatch example IDs, not independent data or equal computations. Candidate-specific widths change cost; distinct parameters and moments change gradients. Replaying a seed is an implementation check, not an independent experimental task.

## Ablation identity and numerical fallback

For fit-data hidden matrix H and logits Z, deleting one unit j gives, in real arithmetic,

    Z_without_j = Z − H[:,j] V[j,:].

The immediate deletion ranking key is

    (mean_i [ell(Z_without_j[i], y_i) − ell(Z[i], y_i)], index_j, unit_id_j).

The sign is CE increase upon deletion, despite inherited field names sometimes saying `gain`. Tuple ordering determines ties. Ranking uses fit data; final candidate eligibility uses the separate, adaptively reused structure split.

The cached implementation processes one deletion at a time. Float64 scores are sorted, and adjacent gaps are compared with 2 tau, where

    scale = max(1, max(abs(Z)), max(abs(H) @ abs(V))),
    tau = max(1e−12, 128 eps_float64 (d+h+C+1) scale).

Any gap ≤ 2 tau, or a nonfinite score, invokes the complete legacy ranking. Non-float64 input or parameters invoke the legacy path directly. The cache attempt and fallback work are both charged. The cancellation-aware tolerance is an engineering policy, not a proved rounding-error bound. The exact real-arithmetic identity does not imply universal bitwise equivalence, preservation of every score ordering, or certification of overflow/nonfinite execution. The legacy fallback supplies its exact tie policy only on calls that actually fall back.

## Final structural selection and screening

Let ell_0 be the structure-set per-example loss vector of the refitted continuation and ell_r that of candidate r. With N structure examples,

    gain_r = mean(ell_0 − ell_r),
    se_r = sample_std(ell_0 − ell_r; ddof=1) / sqrt(N),
    score_r = mean(ell_r) + 0.001 h_r.

Continuation is always eligible. Growth is eligible iff `gain_r > 0.002 + 0.5 se_r` (strict). Deletion is eligible iff `−gain_r <= 0.002` (nonstrict). The winner is the eligible candidate minimizing `(score_r, h_r, original_order_r)` lexicographically. This is deterministic for a valid finite set of loss vectors and N > 1. The SE term is a selection heuristic using the same structure split across events; it is not a hypothesis test with a proved type-I error.

For deletion of q units, write Delta = L_structure(delete after K common updates) − L_structure(continue after K common updates). Eligibility requires Delta ≤ 0.002. Its penalized score beats or ties continuation when Delta ≤ 0.001q; equality favors the smaller deletion width in exact real arithmetic. Thus `Delta <= min(0.002,0.001q)` is sufficient to be eligible and no worse than continuation, but another candidate may still win. Floating-point evaluation of the complete score is a separate issue.

The q1 screen gives every candidate one refit epoch, orders structural candidates by the midpoint `(CE+0.001h,h,order)` key, and retains continuation plus one structural candidate. Only survivors receive the second epoch in production. The same final eligibility rule then applies. There is no theorem that this shortlist contains the complete-refit winner.

Observer shadows complete discarded second epochs in separately copied states and a separate ledger, after the shortlist is fixed. They record the unrestricted winner, eligible objective-improving omissions, and all final loss vectors. They do not alter production shortlist or chosen state. These shadows answer a conditional question at the screened run's visited state; they do not reconstruct the complete counterfactual future trajectory after choosing a discarded branch. The existing saved shadow data are under `../round2/results/transfer_shadows/` and `../round2/results/shadows/`.

## Declared resource functionals

The retained operation proxies are integer-valued accounting definitions, not hardware FLOPs:

    F(d,h,C,n) = 2n(dh+hC) + n(5h+5C),
    CE_work(n,C) = n(4C+3),
    loss_work = F + CE_work,
    train_work = 3F + 30P + 4n,
    copy_work(source,target) = 4(B_source+B_target)//8,
    initialization_work = 8P.

A full `metrics` call evaluates CE and accuracy and is charged `2F + CE_work`. `F` is also the reported dense forward proxy per example for n = 1. These inherited functionals deliberately summarize execution; they do not literally count every output-bias addition or transcendental instruction. Ranking uses its explicitly corrected common basis, including scoring/sorting, envelope computation and fallback. Absolute totals from different historical accounting bases must not be subtracted as an optimization gain.

Structural work is the sum of ledger categories except `fit`, `initialization`, and `monitor`; it includes all continuation/accepted/rejected branch fits. Production work, development evaluation, test evaluation, duplicate scientific diagnostics, and tuning trials must remain separately identifiable before any sum. Wall time and RSS are measurements, not values proved by these resource formulas. Branch-state sums and cached-array estimates do not equal whole-process peaks.

## Round 3 fixed-training, stopping, and search definitions

`code/study.py` changes the training/selection procedure, not the tanh model, gradients, Adam constants, clipping, initialization, or minibatch generator. It uses only the inherited fit rows for gradient updates and development rows for checkpoint selection. Structure rows are not extra fixed-model training data. The dynamic references use that separate structure split for decisions; this is an information-use difference. All eight pilot seeds, 20112200–20112207, are reused for pairing, not fresh-test inference.

For fixed width h, initial rate eta0, and zero-indexed global epoch e, the two rate schedules are

    constant:  eta(e) = eta0,
    cosine120: eta(e) = eta0 [0.1 + 0.9(1+cos(pi e/119))/2].

The cosine formula has the fixed horizon 120; eta(0)=eta0 and eta(119)=0.1 eta0 in real arithmetic. Selecting an earlier stop does not rescale the cosine curve. Promotion resumes the exact saved model, m/v/age, identities, global step, and epoch count, so it does not restart either optimizer or schedule. Full training/optimizer state is saved at declared checkpoints. Width does not change in these fixed runs.

For Q1, conditional widths are {13,14,15,16,17,20}; rates are {0.003,0.01,0.03}; both schedules run to epoch 120 on tuning seeds 20112100 and 20112101. CE/accuracy are evaluated at epochs {30,60,90,120}. For each width there are 24 candidate configurations after including stopping epoch, each evaluated on two seeds. Selection minimizes

    (mean development CE across two seeds, stop epoch,
     initial rate, schedule name).

Lexicographic schedule-name ordering puts `constant` before `cosine`. All 72 full tuning trajectories are charged even when an earlier checkpoint is selected. A pilot execution follows the frozen per-width choice and does not select its own stopping epoch. Pilot development checkpoints remain paid observations but do not feed back. A scratch run receives the archived dynamic final width; it does not inherit that run's parameters, moments, or ages. Initialization includes h in its seed, so sharing a seed with the dynamic run matches examples through common epochs but generally changes the initialization.

Q2 uses widths {8,12,16,24,32}, the same three rates and two tuning seeds, and only cosine120. Its task-specific search cap is B = 22,309,159,085 declared units, the archived screened rate-tuning work including development scoring. This is a work-matched search cap, not an assertion of equal statistical opportunity or equally competent schedules. A 100,000-unit reserve protects selection accounting. All 30 width/rate/seed combinations first run to epoch 30. Rank configuration pairs by `(mean development CE, width, rate)` and retain two pairs. In that fixed order, attempt paired extensions to epochs 60, 90, and 120. Extend only if the pair is at the immediately preceding checkpoint and the entire two-seed next block plus evaluation fits below B minus the reserve; otherwise skip it. No partial pair or partial epoch is fitted.

For a fixed shape, let E_h be the sum of inherited `train_work` over the 41 batches partitioning 5242 fit examples. A fresh L-epoch block with one development metric call has cost

    L E_h + [2F(d,h,C,1132) + CE_work(1132,C)] + 8P(d,h,C).

A resumed block omits initialization. Additional intermediate checkpoint evaluations are separately charged. This makes block affordability decidable from shapes before fitting. The search stores cumulative ledgers, but `segment_work` subtracts the prior cumulative total, so extension records do not re-charge earlier training. Every rejected trial is retained in the search sum.

Among all observed two-seed checkpoint pairs, the secondary choice minimizes `(mean development CE, width, epoch, rate)`. Let Lbest be its mean CE. The primary choice minimizes `(width, mean development CE, epoch, rate)` among pairs whose mean development CE is at most Lbest+0.005. Thus a compact candidate is selected by development data, not by its exposed test result. The 0.005 margin here is a deterministic tolerance for this search procedure; it is not a theorem on population CE.

The implementation declares search-selection work as `6R ceil(log2 R) + 12K ceil(log2(max(2,K)))`, with R initial configuration pairs and K observed checkpoint choices, and asserts total charged search work ≤ B. Conditional-width selection has a separate 8,640-unit charge. Fixed pilot requests with identical `(width, rate, schedule, seed, stop)` are executed once and shared through explicit aliases, including same-width, fixed16, and grid labels. Width-dependent aliases record the exact archived run hash and discovery work. Deduplication does not remove a scientific dependency or entitle each label to an independent replicate.

Before exposed-test evaluation, the pilot locks its files, numerical sources, selections, and protocol hashes. The evaluator checks those hashes, computes CE/accuracy from final saved arrays, and separately charges 30 repeated forwards per model for timing. This protects reproducibility and selection order; it does not make the already exposed test pristine. Primary empirical tolerances, paired descriptive intervals, and amortization scenarios are protocol/report objects rather than deterministic algorithm guarantees.

## Architecture comparison and discovery-cost definitions

The two Round 3 questions require different conditioning. If a dynamic run with seed s ends at width h_s, scratch training at h_s is a conditional comparator: it receives an architecture discovered by that run. Its standalone fitting cost is C_scratch(s,h_s). A fresh one-off procedure that must discover the width first costs C_dynamic(s) + C_scratch(s,h_s), before adding any charged development search. Copying an archived width for this diagnosis can avoid a new execution, but it does not turn architecture discovery into a free end-to-end method.

For an independently specified compact-width search, let T_A contain every trial used by method A's declared selection procedure, including rejected candidates and successful or metered failed executions. Its development cost is

    D_A = sum_(t in T_A) [C_training(t) + C_selection_evaluation(t)].

With a frozen train-side selected configuration a_A and a new fitting execution of cost F_A(s), the one-off total is D_A + F_A(s). Reuse over M executions gives average accounting D_A/M + mean_s F_A(s), only under the explicit assumption that the same developed configuration is reused M times. Reusing a configuration does not permit reusing a dynamic seed's per-run width-discovery charge when each new run searches again. Shadow diagnostics and retrospective audits remain research overhead and are reported separately from the operational procedure unless they are needed to choose it.

These are accounting definitions. They cannot establish that equal numbers of trials give equal work, that a grid search is exhaustive or optimally tuned, or that a smaller deployed model compensates for extra development cost. Selection must be a specified function of training-side observations; exposed test performance remains descriptive even if the function never consumes test metrics.

## Deterministic proof targets and explicit nonclaims

Suitable narrowly scoped targets, with domain assumptions stated, are:

1. The real-arithmetic stable-CE identity, additive ablation identity, and zero-incoming birth function preservation.
2. Shape compatibility and parameter/state-byte count changes for birth/deletion; synchronized slicing of retained optimizer coordinates.
3. Coordinate-age Adam recurrence and independence of minibatch permutations from width. Equal streams alone do not prove equal updates across architectures.
4. Lexicographic selection determinism, continuation admissibility, and the deletion-versus-continuation threshold reduction above for finite real loss vectors.
5. Shadow isolation under disjoint state copies, local RNG use, fixed survivor orders, and no feedback from observer fields.
6. Equality of declared ledger totals to sums of charged categories, and a budget bound only if all charged operations and reservations are specified.

These are proof targets, not claims of completed Lean proofs. A proof over ideal reals would not by itself validate NumPy floating-point results. A universal cached-order theorem would require a sound floating-point error analysis beyond the current tolerance policy. A rank-stability or population-risk theorem would need new assumptions; the empirical early-screen misses preclude asserting unrestricted winner preservation. Generalization, hyperparameter-search quality, training superiority, measured speed, and memory usage remain observations. No number of optimization seeds converts exposed benchmark comparisons into new independent confirmation.

## Theory handoff

The completed [Round 2 theory interface](../../theory_line_20261011/round2/INTERFACE.md) was read. Its retained-Adam-state obstruction and finite-step interval bounds are relevant background, but no such bound or proxy rejection rule was adopted in these experiments. The implemented menu has separate birth and deletion operations, trainable hidden features, finite refits, retained optimizer information, paid continuation, and adaptively reused gates. Fixed-feature exact-refit results do not directly describe it.

As the Round 3 implementation was fixed, the theory line's [protocol](../../theory_line_20261011/round3/PROTOCOL.md) and [coupled proof note](../../theory_line_20261011/round3/research/COUPLED_PROOF.md) were available and read; its `INTERFACE.md` was not yet present. The new theory work distinguishes known paid continuation from an instantaneous observation interface, studies conditional paired-trajectory enclosures, and keeps future-gradient/curvature assumptions explicit. None of its proposed surrogates or rejection rules enters this compact-control study. In particular, the previous instantaneous-state obstruction should not be extended to an interface that also observes the completed continuation.

The separate formalization directory now exists. Its structural-recourse Lean source and extracted-statement inventory were inspected read-only to understand its scope; their compilation or proof completeness is not asserted here. No work in either separate line is blocked by this interface. Source-specific computational statements above can be incorporated by that owner without treating empirical quality or runtime as a theorem.
