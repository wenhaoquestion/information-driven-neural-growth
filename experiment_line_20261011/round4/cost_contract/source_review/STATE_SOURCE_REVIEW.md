# R04-E02: retained state, stream and failure contract — source review

This review supports the parent's **one budget-limited single-challenger candidate**. It does not introduce another proposal family, choose its detector, approve training, or transfer historical quality/cost to a changed path. Findings use source text only. No numerical module was imported; no learner, optimizer, forward function, array checkpoint, dataset, prediction or test analysis was invoked.

Source notation below: **K** = `round4/code/kernel.py`; **C** = `round2/code/controller.py`; **R** = `round2/stage_a/code/cached_rank.py`; **O** = `round2/stage_a/code/adaptive_original.py`; **S** = `round4/code/study.py`. All are under `experiment_line_20261011/`. Line numbers refer to the exact hashes recorded below.

## 1. State is more than the predictor

| Obligation | Source and consequence for the single challenger |
|---|---|
| Preserve the complete state | C:22–28 initializes `p`, first moments `m`, second moments `v`, coordinate `age`, `ids`, `born`, `next_id`, and global `step`. K:91–109 copies/restores all of them. A branch must begin from this full common pre-branch state, not fresh Adam or parameters alone. |
| Birth initialization | C:56–64 deep-copies the parent, appends zero incoming weights and biases, supplied nonzero outgoing directions, and zero new moments/ages. Existing parameters, moments and ages—including output bias—are retained. New IDs start at the parent's `next_id`; `born=event`; `next_id` advances only in the candidate state. |
| Deletion is physical | C:66–71 slices incoming columns, hidden biases and outgoing rows identically in **all four** parameter/optimizer/age groups, then slices IDs/births. Output bias, its moments/age, global step and `next_id` remain. Do not reinitialize surviving units or renumber their IDs. |
| Commit/rollback | K:329–355 creates independent candidates from one parent; K:401–419 assigns the selected complete state and releases rejected branches. Rejection never merges a challenger's moments into continuation. Proposed IDs can coincide across rejected alternative branches; accepted-path identity, not global uniqueness across hypothetical proposals, is the appropriate lineage. |
| Global clip and coordinate Adam | C:47–54 uses one norm across all gradient arrays, clip5, beta1=.9, beta2=.999, epsilon1e-8, and each coordinate's own incremented age for bias correction. `step` increments once only after all parameter groups finish. Do not substitute a global-step bias correction or separate old/new-unit clipping. |

Birth preserves the mathematical pre-update function (`tanh(0)=0`), not the ensuing optimizer path. At the first update, new incoming gradients can alter the global clipping multiplier and hence old-coordinate updates; their moments/ages also differ from mature coordinates. Finite-precision equality and exception behavior are not guaranteed by the algebraic zero contribution alone. Deletion changes the function immediately. Once a different challenger is offered or selected, all subsequent proposals, width-dependent work, gate decisions and scratch-width dependencies can change. Historic fixed-trace oracle costs are therefore not a forward prediction.

## 2. Absolute time, data streams and full-horizon selection

- **Initialization and minibatches:** preserve C:22–27 `SeedSequence([seed,1,h])` initialization and C:101–103 `SeedSequence([seed,2,epoch])` permutation with batch128. A growth proposal's auxiliary QR has its own `[seed,3,event]` stream (C:105–115); it must not consume or shift the training RNG.
- **Absolute learning-rate clock:** K:70–76 supplies constant LR or the fixed120 cosine formula at each zero-based absolute epoch. K:285–307 prepares one batch stream and LR record per epoch and passes them unchanged to each candidate. Candidate refitting must use the same final two block epochs as continuation; never reset the cosine schedule or allocate fresh minibatch permutations per branch.
- **Block/event clock:** K:315–327 uses a five-epoch block, three ordinary epochs, then two refit epochs. `event=begin//5+1` advances even if the new budget rule skips a structural contest. Eligibility remains `event-born>=2` (R:64). Incrementing `event` only when a challenger is proposed would change probation. A skipped contest still performs the full remaining two ordinary epochs and the block checkpoint.
- **Branch step counts:** both continuation and its admitted challenger start with the same global `step`; each completes all batches of both common refit epochs before comparison. A smaller/wider model does not receive extra optimizer steps merely because it is cheaper/more expensive. Coordinate ages retain their own birth history.
- **Output selection:** K:270–283 checkpoints epoch0 and each multiple of5; strict `ce < best_ce` preserves the earliest checkpoint on an exact tie. K:422–427 restores the entire chosen checkpoint and checks its full-state digest. All120epochs, rejected candidates, later unused checkpoints and the selected-state restore copy remain charged. Output selection is not early stopping.
- **Data boundary:** K:3–6 and K:158/208 accept only fit/gate arrays. Proposal and deletion ranking consume fit data (K:336–348); candidate/checkpoint selection uses the common gate set. HPO/outer-development scoring belongs outside this kernel. No future candidate loss, retrospective winning action or test result may decide which single challenger is admitted.

## 3. Decision semantics that survive reducing the candidate set

Final selection remains a paired comparison to the fully refitted continuation, which must occupy row0 (C:125–135). Growth qualifies only for mean paired gain `>.002+.5*SE`, with `SE=std(gain,ddof=1)/sqrt(n_gate)`. Deletion qualifies when mean loss increase `<=.002`. Among eligible rows, select the minimum `(mean_CE+.001*width, width, order)`; continuation is always eligible. Preserve the strict versus non-strict inequalities and continuation-first order. A nonfinite mean/SE/score must not be allowed to enter an ordering as if comparable.

Screened midpoint ranking in the old kernel sorts **structural rows only**, then unconditionally retains continuation (K:380–400). Thus continuation's midpoint CE cannot change which structural row survives. With one challenger already admitted before training, midpoint structural ranking is also vacuous; any removal of that query is a removal of a diagnostic/failure checkpoint, not a new accuracy-preserving detector theorem. Final paired gate losses and final eligibility/score selection are still necessary. The parent must specify the single challenger rule and its fixed tie policy; this review does not select a second rule.

If the parent retains the inherited proposal/ranker:

- Growth count is prospectively limited by class rank and headroom: `min(nominal, C-1, 48-h)` and positive deduplication (K:332–339). Six classes give4/5 away from the cap. C:105–115 excludes the input-bias column, computes SVD, clips outgoing scale to[.05,2], **and computes an auxiliary QR even when randomized=False**. Do not subtract that QR cost unless an explicit reviewed implementation change removes it.
- Deletion counts are capped by eligible units and `h-4` (K:347–355). R:64,74–81 sorts `(mean loss increase,current index,unit ID)` and falls back for ambiguous adjacent scores or nonfinite scores (R:88–91). Keep the engineering ambiguity envelope and actual fallback charges if calling this implementation; it is not a universal exact-arithmetic ranking theorem.
- The legacy fallback returns a sorted result without an explicit final finite check (O:113–119; R:46–53). A new contract must explicitly reject nonfinite returned baseline losses/ranking scores before using them. Silently treating fallback completion as a finite-value certificate is unsafe.

## 4. Removing unused gate diagnostics changes failure detection

The exact source behavior is K:242–268: compute gate losses, reject any nonfinite per-example CE at lines246–247, then charge the successful call and update query counters. Candidate-initial losses (K:360/373) are retained only as diagnostics; final eligibility never reads them. Continuation midpoint losses (K:369 and381–385) are likewise not used to choose a structural survivor. Nevertheless, both calls currently perform a real nonfinite-loss check.

**Finite parameters and finite input values do not guarantee a finite gate computation.** A finite matrix product can overflow, and subsequent logits/log-sum-exp arithmetic can produce nonfinite losses. Scanning parameters/moments without a gate forward cannot certify the exact removed gate predicate. Even function-preserving birth does not justify claiming identical floating-point exception timing after matrix shapes change.

Therefore the contract must state one honest boundary: deleting those diagnostics retains decision-bearing finite checks and adds/retains state sanity checks, **but does not preserve the precise early gate-failure trace of the old program**. If exact early gate-failure equivalence is required, the original diagnostic computation (or a proved equivalent computation) and its full cost must remain. There is no justified zero-cost equivalence here.

The retained/checkable boundary should include:

1. Preserve input/type/shape/class/LR validation (K:131–155), STOP/control checks (K:61–67,315–317), and the elapsed trial guard (K:238–240,299–300,450).
2. Preserve the existing post-update finite-parameter check on every parameter group (C:52). The old source does **not** separately assert finite gradients, global norm, first/second moments, proposal directions, final ranking output or selection SE/score. If the new contract promises these stronger checks, specify and charge them; do not describe them as already enforced by the frozen kernel.
3. For the new single-challenger implementation, reject invalid shapes/IDs/ages and nonfinite parameter/moment/proposal/ranking metadata at transition boundaries; reject nonfinite gradients/norm before an Adam mutation if that is the declared stronger policy. Keep zero-age new coordinates and nonnegative mature ages distinct. Preserve all genuine final-candidate and checkpoint **per-example CE** finite checks and additionally validate derived decision scalars. Apply generic checks identically to all applicable controls.
4. Do not silently discard an invalid challenger and continue as though no work occurred. Preserve its identity, partial full state, completed ledger and failed operation; abort or apply the explicitly preregistered failure policy. Changing a numerical failure into a normal rejected candidate is a scientific change.

These are validation requirements for the same candidate, not a proposal to train another mechanism. The contract must record which checks are inherited and which are newly explicit.

## 5. Source-grounded proxy interfaces and failure charges

Let `P(h)=(d+c+1)h+c`, `F(h,n)=2n(dh+hc)+n(5h+5c)`, `E(n,c)=n(4c+3)`, and `T(h,b)=3F(h,b)+30P(h)+4b` (C:73–81; R:19–21). These are declared proxies, not measured FLOPs.

- A successful non-accuracy gate query is `G(h,g)=F(h,g)+E(g,c)+g+1` (C:137–140; K:245–260). Removing an unused query saves this recorded amount **only if it is not executed**, before any newly explicit validation allowance. The old proxy does not separately expose the finite scan. A finite check/reduction cannot be advertised as costless.
- The old checkpoint query is `2F(h,g)+E(g,c)+g(c+2)+3`. Reusing one forward's logits for both stable CE and accuracy makes it `F(h,g)+E(g,c)+g(c+2)+3`, plus the declared finite-check allowance. This generic change applies to scratch/fixed controls too. Do not also claim reuse from the winning candidate's final gate evaluation unless that additional cache and its lifetimes/storage are explicitly implemented and charged.
- For a transparent conservative validation allowance, define `V(m)=2m+1` for `m` elementwise finite tests plus a boolean reduction/branch. A gate-loss scan costs `V(g)`. A parameter-only transition scan costs `V(P)`; a combined parameter/first-moment/second-moment scan costs `V(3P)`. Any extra gradient scan/global-norm scalar check or age/shape/ID checks require their own stated counts. This is an **explicit proposed accounting convention**, not a claim that the old `30P` coefficient was derived to exclude every guard. Keeping inherited `T` and adding the same documented conservative guard allowance to all arms avoids silently treating new checks as free; disclose possible conservative overlap with the coarse optimizer proxy.
- A full state excluding its two scalars has `B0(h)=32P(h)+16h` bytes for float64 parameters/moments, int64 ages/IDs/births. The inherited transition charge is `C(h,h')=4[B0(h)+B0(h')]/8+16` (C:20,76–78; K:331/346/355). Copies, checkpoint copies and selected restore are separate real operations. Do not set them to zero just because continuation is functionally unchanged.
- Epoch-stream setup is `5*n_fit+1` for constant LR or `5*n_fit+12` for cosine (K:285–296); prepared once per global epoch, not once per branch. Full-epoch fitting is the sum of `T(h,b)` over actual batch lengths, including the final short batch.
- Inherited final selection with continuation plus one challenger is `2*(6g+14)+3=12g+31` (K:117–120,401–402). A changed selection implementation must still charge its actual reductions/comparisons and all required finite tests. Checkpoint selection costs2 each (K:276).
- SVD proposal work is `F(h,n)+2ndc+10c²d+4ck²` as implemented (C:105–115). Cached ranking retains R:82–86's cache/update/sort/envelope total **plus** `old_common_work` when fallback occurs (R:88–91). Computing a detector/proposal/ranking and later deciding not to fit is still incurred work. Shape feasibility and remaining-budget checks should precede avoidable expensive proposal/ranking calls.

A contest reservation must cover the admitted challenger, continuation's remaining mandatory epochs, copies, final gate queries, selection, checkpoint/output work and declared guards. C:93–99 can silently break a training loop on its optional cap; using that as a new budget stop would truncate epochs without an exception. The contract should instead reserve a complete contest and full mandatory horizon, or skip the structural contest before it starts. A cap is a cost bound, not a CE guarantee or a guarantee of a ratio to an unknown future same-width scratch trajectory.

Failure accounting is not exact zero. `legacy.train` mutates then adds its batch charge (C:98); proposal charges follow SVD/QR (C:107–112); gate charges follow finite validation (K:245–260); candidate selection is charged after choosing (K:401–402). Failure can therefore occur after computation/mutation and before its recorded charge. K:158–205 attaches completed history/ledger, live candidate states and an explicit unknown in-flight residual, without issuing a fresh prediction. The new wrapper must retain this behavior and may strengthen reservation bookkeeping, but must never classify the partial ledger as an exact failed-call cost. S:166–187 blocks unresolved affordable intents and partial/failure records globally; S:275–283 preserves partial evidence. Keep these blockers and do not retry or substitute a seed silently.

Separate all fit/selection/proposal/ranking/detector/guard work from task HPO, architecture discovery, independent audits, serialization/hashing and prior design costs. The source already labels hashing/logging/serialization as unmetered proxy instrumentation (K:447), despite timing it where executed. A new scalar simulator may define conservative allowances, but must not turn unknown overhead into zero.

## 6. Review disposition

**State-source requirements identified; not permission to execute the candidate.** The parent contract must resolve the explicit finite/failure-policy delta, preserve absolute event/epoch clocks and coordinate Adam, account for ranking fallback and retained failed calls, and reserve full mandatory continuation/output work. No source evidence supports transferring the old retrospective oracle quality or work ratio to the new challenger policy. Numerical behavior, development quality and unit contribution remain untested here.

## Source identities

| File | SHA256 |
|---|---|
| `experiment_line_20261011/round4/code/kernel.py` | `221ae546ba0f37c8de8aaf722ddf56479712d348d7cbd4c86f7a7c983969806b` |
| `experiment_line_20261011/round4/code/study.py` | `2d89331def7175b5e6eece4173951bb9f6d558397511caa9095525c67bf6e344` |
| `experiment_line_20261011/round2/code/controller.py` | `d84189630bfe0f88a9a330262f14d4ecb9bc04f3a54c91d06fb53dad14fe29fe` |
| `experiment_line_20261011/round2/stage_a/code/cached_rank.py` | `e6a4b2694f0ed040e2169e0a2e75fdc4f91bedf6e81fe3feba5e02a4c08d68a9` |
| `experiment_line_20261011/round2/stage_a/code/adaptive_original.py` | `f39cc01147953a3ebe924dc01df6a07464ff8f6b410cd469c788c7a210e49849` |
| `research/continuous_20261012/EXPERIMENT_COST_CONTRACT_R04_E02_EN.md` | `6b9245a23fd4378267fa19dd150ba84808dc7a33f9af644cc72c42f0c42735e0` |

## Resource record

- Prepared UTC: 2026-10-13T05:51:31.423501+00:00. STOP absent and CONTROL active round04 were checked before the source batches and final write.
- Attempts: four source/text-read batches (including contract/control and source symbol searches), followed by this stdlib hashing/writing batch; no failed computational attempt or numerical diagnostic. Each read batch completed in the tool’s reported subsecond envelope; conservatively allocate at most4seconds combined to those reads. No training/array/model module was imported.
- This hashing/report preparation batch measured 0.002522 seconds before the final small write; add a conservative1second write allowance. Combined diagnostic runtime bound under5seconds, below the shared10minute task ceiling. Assistant reasoning/communication time is separate from these diagnostic timers and is not asserted zero.
- One Python stdlib process for the write; no BLAS or worker pool. Numerical proxy work: not applicable (no learner/forward/update); text/hash/format operations were performed and are not declared zero work. Process peak RSS is not a precise incremental-memory measure; no new arrays or model state were loaded.
- New artifact: this Markdown only, UTF-8 payload below50KiB (shared artifact ceiling50MiB). No existing frozen file was edited.
