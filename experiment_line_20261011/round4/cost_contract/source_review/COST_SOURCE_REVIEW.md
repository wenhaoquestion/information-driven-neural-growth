# R04-E02 independent source-cost review

Disposition: **the inherited cost primitives support a conditional single-challenger budget. The owner has now fixed one candidate; its new detector, guard and input-validation allowances still require an explicit executable accounting contract before any design can pass.** This review supplies accounting to the parent's one candidate and simulator. It does not propose, compare or scan trigger algorithms, authorize execution, or change any R04-E01 artifact.

Only source text, reviewed scalar accounting and standard-library arithmetic were used. The model, optimizer, forward, initialization, evaluator and analyzer were never imported or called. No model arrays, training table, raw test, test predictions or per-example loss vectors were read. The eight scratch denominator checks use only widths/schedules encoded in the coordinator's scalar input-path names and its scalar row amounts.

## Exact source bindings and line references

Symbols below identify immutable source bytes, not imports.

| ID | Project-relative path | SHA256 |
|---|---|---|
| C | `experiment_line_20261011/round2/code/controller.py` | `d84189630bfe0f88a9a330262f14d4ecb9bc04f3a54c91d06fb53dad14fe29fe` |
| O | `experiment_line_20261011/round2/stage_a/code/adaptive_original.py` | `f39cc01147953a3ebe924dc01df6a07464ff8f6b410cd469c788c7a210e49849` |
| R | `experiment_line_20261011/round2/stage_a/code/cached_rank.py` | `e6a4b2694f0ed040e2169e0a2e75fdc4f91bedf6e81fe3feba5e02a4c08d68a9` |
| K | `experiment_line_20261011/round4/code/kernel.py` | `221ae546ba0f37c8de8aaf722ddf56479712d348d7cbd4c86f7a7c983969806b` |
| S | `experiment_line_20261011/round4/code/study.py` | `2d89331def7175b5e6eece4173951bb9f6d558397511caa9095525c67bf6e344` |
| A | `experiment_line_20261011/round4/code/analyze.py` | `14c58b9f660f59446e82dc4b713ea91e151f2b0a7cd9e8d4be90c301b18f6a05` |
| T | `theory_line_20261011/round4/pilot_review/INTERFACE_v1.md` | `1c9c1ab432cf2bceea91ada9269e07dac2af0fab719181c2f94d48639c421ed1` |
| TM | `theory_line_20261011/round4/pilot_review/MANIFEST_v1.json` | `f4f88b474b5ae7c302794ea42005070bb2fcb6e37b7ef6b7ee0a74f06b6b0789` |
| D | `research/continuous_20261012/EXPERIMENT_COST_CONTRACT_R04_E02_EN.md` | `6b9245a23fd4378267fa19dd150ba84808dc7a33f9af644cc72c42f0c42735e0` |
| H | `research/continuous_20261012/reviews/HB04_THEORY_NEXT_QUESTION_AUDIT.md` | `20a196a455294d51281425913c319491cfbba2e4a9fbc3b54075690c234ddc2a` |
| J | `research/continuous_20261012/reviews/HB04_REDUNDANT_GATE_COST.json` | `1c981a9bd1fb72eed11714217a56160b3f438ea0ea9a298b4d874df3b9473431` |

Relevant locations:

- **C:12–14** inherited thresholds; **C:20–27** shapes/state; **C:30–40** repeated forward/CE metrics; **C:47–54** coordinate-age Adam and global clipping; **C:56–71** birth/deletion transitions; **C:73–81** forward/copy/train proxies; **C:93–103** minibatch work and streams; **C:105–115** SVD proposal including the still-executed unused random QR; **C:125–140** final selector and loss charge.
- **O:16,69–77** legacy byte, forward and copy definitions used in rank fallback. **R:19–26** CE/sort proxy; **R:29–43** legacy correction/fallback work; **R:63–91** cached work and full fallback; **R:93–105** rank workspace bound.
- **K:112–120** full-copy and candidate-selection allowances; **K:158–205** partial-failure lower-bound evidence; **K:225–226** initialization; **K:242–260** gate/accuracy calls and reductions; **K:270–283** all-state checkpoints/earlier exact ties; **K:285–308** per-epoch schedule/stream setup; **K:314–355** normal versus candidate path and copies; **K:359–400** diagnostic initial/midpoint calls and two actual refit epochs; **K:401–424** final choice/checkpoint/restoration; **K:446–447** full-horizon policy and proxy scope.
- **S:217–236** outer-development metric work and old conservative trial bound; **S:263–280** selected-state development score and retained failure evidence; **S:352–398** tuning/selection charges; **S:400–407** fixed alias deduplication. The existing `trial_upper_bound` calls a model initializer; the new scalar simulator must reproduce its algebra, never call it in this task.
- **A:265–307** separate HPO/discovery scenarios. **T:12–25** fixed-trace obstruction and boundary. **H:19–23,43–59** symmetric control savings, retained-event-only subtraction and removed failure-check qualification. **J** is the reviewed scalar supplement, independently checked below.

## Primitive ledger functions

Use d=36, c=6, fit n=3102, gate g=662, outer-development v=671, batch b=128, horizon 120 and 25 gate checkpoints. There are ceil(n/b)=25 minibatches, including the smaller final batch. Width is allocated integer h in [4,48]. These are declared operation proxies, not literal FLOPs or a bound on wall time.

| Quantity | General expression | Six-class specialization |
|---|---|---|
| Parameters P(h) | (d+c+1)h+c | 43h+6 |
| Legacy state bytes B0(h), excluding two scalars | 32P(h)+16h | 1392h+192 bytes |
| Full state bytes | B0(h)+16 | 1392h+208 bytes |
| Charged full copy K(h,h') | [B0(h)+B0(h')]/2+16 | 696(h+h')+208 proxy units |
| Forward F(h,m) | 2m(dh+hc)+m(5h+5c) | m(89h+30) |
| Stable-CE supplement C(m) | m(4c+3) | 27m |
| Loss plus mean G(h,m) | F+C+m+1 | m(89h+58)+1 |
| Original CE+accuracy M0(h,m) | 2F+C+m(c+2)+3 | m(178h+95)+3 |
| Shared-logit CE+accuracy M1(h,m) | F+C+m(c+2)+3 | m(89h+65)+3 |
| Minibatch training T(h,m) | 3F(h,m)+30P(h)+4m | direct substitution |
| One complete epoch E(h) | sum over actual minibatches T(h,m_i) | 860484h+296088 |
| Original checkpoint Q0(h) | M0(h,g)+K(h,h)+2 | 119228h+63103 |
| Fused checkpoint Q1(h) | M1(h,g)+K(h,h)+2 | 60310h+43243 |
| Final two-candidate selector A2(g) | 2(6g+14)+3 | 7975 |

One-time initialization is 8P(h0). The global epoch-stream allowance is 5n+1 per constant-LR epoch, or 5n+12 per cosine epoch. Charge it once per actual epoch, not once per branch: branches share the permutation. The final selected full-state restoration costs K(h*,h*). A selected checkpoint before epoch 120 never cancels the fitting tail or later discarded branches.

**Shared optimization boundary.** M1 is a source-grounded prospective reuse of already computed logits; it is not an implemented optimization in the frozen K. To reproduce HB04 exactly, use Q1 for every arm but retain M0(h*,v) for the one outer-development score. Then full supplied-width scratch costs

`S'(h,constant) = 104887004*h + 38536959`,

and cosine adds exactly `1320`. This includes full fitting, all 25 checkpoints/copies, restoration, epoch setup and outer development. The scalar expression agrees with all eight coordinator scratch rows exactly. If the new implementation also fuses outer-development metrics, subtract F(h,v) from both applicable arms and recompute the reference; do not retain HB04's old denominator. More generally every generic removal applies symmetrically wherever the source call exists.

The original proxy does not individually price every finite-value check, hashing or serialization instruction. A new detector, replacement failure check or extra diagnostic needs an explicit new allowance; it cannot be called free because the older proxy omitted instrumentation.

## Inherited proposal and deletion-ranking costs (reference, not the new deletion rule)

A growth proposal of physical size k costs

`Pg(h,k) = F(h,n) + 2ndc + 10c²d + 4ck²`

`= 276078h + 1446084 + 24k²`.

This charges the immutable helper's SVD and unused random QR. Removing QR would be a separate explicit implementation delta, not an unrecorded subtraction. The six-class candidate cap is min(nominal amount,5,48−h); both physical size and headroom deduplication must be explicit. Residual rank at most five does not mean rank exactly five.

For e eligible units (0≤e≤h), define `L(e)=ceil(log2(max(2,e)))` and `Sort(n,e)=e(2n+1)+6eL(e)`. The cached deletion ranking charge is exactly

`Rc(h,e) = n(102h+51) + 6h + e(41n+1) + 6eL(e) + 10 + 2max(0,e−1)`.

The legacy common fallback is

`Ro(h,e) = F(h,n) + e*[F(h−1,n)+(B0(h)+B0(h−1))/2] + (e+1)*33n + Sort(n,e)`.

The legacy rank copy term has **no new +16 supplement**: this formula intentionally matches R:35–43. A cached call may pay **Rc+Ro**, not max(Rc,Ro), because the full fallback runs after the cache has already been evaluated. An engineering near-tie envelope is not a theorem that fallback never occurs. `Rc(h,e)+Ro(h,e)` is a conservative bound for float64 ranking; setting e=h and h=H bounds any smaller allowed width/eligibility count. It is nonzero even for e=0 if the implementation invokes the routine; avoid counting it only when source control flow actually skips the call.

For orientation, the pure shape calculation gives `Rc(48,48)+Ro(48,48) = 670594628` units. A one-deletion challenger does not make selecting that deletion free: full eligible-unit ranking remains charged if the rule uses it. Conversely, if detector computation is reused for ranking, charge the operation once under a documented shared category, not twice.

## Disjoint formula for a single-challenger contract

This accounting template permits, at an opportunity, either no challenger or exactly one growth/deletion challenger. The owner-selected specialization is recorded below; this review does not select that rule. Let block j begin at width h_j; let h'_j be the constructed challenger's width, and let I be the contests actually executed. There are at most 24 five-epoch blocks. Let tau_j include **all** detector work, including opportunities that decline or cannot produce a legal challenger. Let q_j be the executed growth proposal or deletion-rank cost; let u_j include any extra guard/diagnostic work not already priced.

A no-contest block costs `5E(h_j)+tau_j`. A contest costs three ordinary epochs plus the continuation's two refit epochs, plus the challenger's two refit epochs. Thus its incremental cost above `5E(h_j)` is

`2E(h'_j) + K(h_j,h_j) + K(h_j,h'_j) + q_j`

`+ G(h_j,g) + G(h'_j,g) + A2(g) + u_j`.

Both final gate comparisons are retained, and continuation remains a real two-epoch baseline. The candidate's first epoch is included in `2E(h'_j)` and must not be counted twice. Its rejected second-epoch work also remains charged. The simplified formula omits initial/midpoint diagnostics only if the new contract explicitly removes them, replaces required failure handling, and retains compatible evidence. If calls remain, add their G terms. It does not assume free reuse of a candidate's final gate result at a checkpoint: all checkpoints below remain paid. Any new such reuse needs its own source equivalence/counter audit.

For checkpoint widths b_t at t=0,5,...,120 and returned width h*, complete fitting work is

`W = 8P(h0) + sum_epoch Stream(epoch) + sum_j 5E(h_j) + sum_j tau_j`

`    + sum_{j in I} [increment above] + sum_t Q1(b_t) + K(h*,h*) + M0(h*,v)`.

Use Q0 instead if checkpoint fusion is not part of the actual candidate/control implementation. Add failed/partial charged work and unresolved residual reservations; the expression describes a completed failure-free call, not permission to discard failed work. Gate-query counters must separately record all detector/contest and checkpoint calls/rows, even if common rows are used.

**What can be bounded using the inherited ranking template.** If all widths are at most H, all contest count at most B, all detector/extra-guard total at most Tbar, and a contest performs one proposal or one ranking (not both), a valid declared-proxy upper envelope is

`U(H,B) = 8P(h0)+120E(H)+sum_epoch Stream(epoch)+25Q1(H)+K(H,H)+M0(H,v)`

`+ B*[2E(H)+2K(H,H)+2G(H,g)+7975+max(Pg(H,5),Rc(H,H)+Ro(H,H))] + Tbar`.

If the detector computes both proposal and ranking, replace max by their sum or price one in Tbar. No finite Tbar can be asserted from the phrase “one challenger”; it needs a bounded source rule, including sorting, passes and guard checks. The shape substitution at H=48, h0=8 and constant LR gives

`U(48,B) = 5073099391 + B*759668213 + Tbar`.

This is an inherited-ranking reference bound, **not the cost of the owner's new norm-deletion candidate**. It is deliberately loose: the width-48 baseline alone exceeds the observed HB04 comparison ceiling. It proves that a coarse width/contest-count envelope does **not** establish the desired relative-cost guarantee. A useful contract may provide a tighter, causally enforced width-epoch envelope and separate bounded growth/deletion reservations. Such an envelope is the parent's simulator task, not a new trigger proposed here.

Reserve the entire remaining fitting/checkpoint/restoration/development tail before committing an edit that raises width; do not obtain a budget pass by stopping the required 120 epochs. For an unfinished operation, the existing kernel marks recorded cost a lower bound and in-flight work unknown. A pre-call conservative reservation plus fail-closed handling can protect a cap; a partially charged receipt alone cannot certify it. A bound on this arithmetic proxy is not a bound on complete CPU/RSS/wall-time cost or a quality guarantee.

## HB04 obstruction and required control symmetry

Independent Fraction arithmetic over the eight scalar rows gives:

| Quantity | Exact / displayed value |
|---|---:|
| Revised optimistic dynamic mean D0 | 17124161335/8 = 2140520166.875 |
| Shared-optimization scratch mean S0 | 1847838108 |
| D0/S0 | 1.1583916132088992 |
| D0−(23/20)S0 | 620253707/40 = 15506342.675 |

This is the coordinator's approximately **1.1583916** ratio and still fails 1.15. The initial/midpoint savings were taken only at 35 retained edit contests, not again at the 157 contests already waived by the free oracle. Checkpoint savings remain disjoint and reduce scratch too. Those are retrospective accounting premises, not available inputs to a real rule.

Relative to this already optimized restricted baseline, additional dynamic savings E_D, real detector cost T, extra unnecessarily retained contests F and any further shared scratch saving E_S require

`E_D >= 15506342.675 + T + F + 1.15*E_S`.

All terms must refer to disjoint operations under the same retained trace. Before these three removals the corresponding gap was 34572339.3; do not add both gaps or subtract the same operation twice. If the new single-challenger rule changes edit choices, widths, optimizer states or subsequent trajectories, **neither oracle baseline nor its historical quality transfers**. Compute W on the new path and recompute the actual-returned-width scratch denominator with exactly the same common optimizations when assessing the original scientific criterion. The owner's fixed-width-16 operational cap below is a different denominator and does not by itself certify the original .005 quality margin or same-returned-width 1.15 work criterion.

## Owner-fixed candidate and prospective common-cost additions

The review incorporated `experiment_line_20261011/round4/cost_contract/DESIGN_INTENT_v1.json`, SHA256 `b78becadd4bf89651fa65035b67bdf2a9a4afd063fa1886b35f9705267d2f77d`. This is a new design input, not an inherited numerical source. **Lines 9–27** fix six opportunities ending at epochs 20,40,60,80,100,120, alternating grow4/delete1, two challenger epochs, outgoing squared-norm deletion with a stable-unit-ID tie, and the inherited residual-SVD growth. **Lines 28–40** fix the width-16 reference and 15% extra-contest/115% total caps, plus shared checkpoint metrics and charged finite checks. The owner additionally specified shared outer-development CE/accuracy logits and common input validation in the scoped task clarification; these are prospective common changes and must appear in the final executable contract. No additional candidate was proposed here.

The eligible-unit age uses the original five-epoch event clock, with age at least two. This new deletion rule performs **no cached ablation and no legacy fallback**. Consequently Rc, Ro, and the coarse inherited U above must not be charged as this candidate's deletion work or presented as its forecast. For e evaluated outgoing rows and c=6, merely forming the unscaled squared norms already entails 6e scalar products and 5e additions, or 11e primitive arithmetic operations. Eligibility, finite checks, deterministic score/ID comparisons, index construction and bookkeeping need the owner's explicit source convention; 11e alone is not a complete deletion allowance. No learner quality follows from this criterion.

For the chosen pattern, there can be at most three grow4 acceptances. Starting at eight, the maximum main or challenger width is therefore 20, before budget refusals, rather than the generic allowed maximum 48. Deletions only lower that bound. This observation is purely about the declared shape transitions, not a prediction of which edits win. The parent simulator remains responsible for all 64 hypothetical acceptance histories, legal checkpoint-selected widths, and every reserve decision. It must reserve the full remaining horizon at the worst permitted future shape, all remaining checkpoint copies/queries, and the largest possible selected-state restore/development work before accepting or launching additional work. Rejection costs still count; a budget refusal must have a predeclared full-horizon continuation behavior.

When **both checkpoints and outer-development** share CE/accuracy logits, the inherited-primitives-only scratch expression becomes

`S''(h,constant) = S'(h,constant) − F(h,671) = 104827285*h + 38516829`; cosine adds `1320`.

Thus `S''(16,constant)=1715753389` and `S''(16,cosine)=1715754709`. These are **not the final reference costs**: add common input validation, explicit training-intermediate/gradient/full-optimizer-state/genuine-gate finite checks and any other newly declared common charge. Let their fixed-width total be `V16+J16` under the executable rule; the operational reference is `R16 = S''(16,schedule)+V16+J16`. The owner's two distinct caps are `contest_extra <= 0.15*R16` and `W_complete <= 1.15*R16`. Integer comparisons should use `100*contest_extra <= 15*R16` and `100*W_complete <= 115*R16` to avoid float-boundary ambiguity. The contest ledger must include actual extra proposal/ranking, branches, copies, retained gate queries, candidate selection and extra branch checks, while ordinary common work appears once in the full ledger.

Common checks are not free and are not implemented by these inherited formulas. The new formula must define exactly which arrays/intermediates are checked and how often, apply equivalent checks to dynamic and scratch paths, and reserve/check charges for discarded branches too. Actual data-dependent values cannot be examined by this scalar-only task. A prospective finite-check allowance can be bounded from declared shapes and loop counts without calling any numerical helper. Deleting an old diagnostic forward does not justify dropping the failure detection that used to occur there.

Finally, `W_complete <= 1.15*R16` does **not** imply a 1.15 ratio against scratch trained at the actual returned width h*, and does not supersede the HB04 obstruction. A smaller h* can make that scientific comparison stricter than the width-16 operational cap. No absolute cap proves the future quality criterion; no historical winning labels enter the owner's simulation.

## HPO, architecture discovery and fair accounting

Keep the following boundaries explicit, as in A:265–307:

- Candidate HPO `H_D`: all actually tried completed/failed development trials and selection arithmetic; supplied-width scratch HPO `H_S`: all requested-width optimization trials plus selection. Reusing a previously paid width does not turn that evidence into zero end-to-end cost.
- Direct candidate procedure for M deliveries: `H_D + M*D`. Supplied-architecture scratch: `H_S + M*S`. These compare different available information unless the supplied architecture is acknowledged.
- Independent discover-then-scratch: `H_D + H_S + M*(D+S)`. Relative to direct candidate, additional cost is `H_S + M*S`, positive under the saved nonnegative costs. A reusable one-off architecture pool would be a different explicit premise, not a free saving.
- Incremental reuse after an already paid common search: `H_new + M*S`, accompanied by all already paid components. Do not add overlapping scenarios to actual execution totals. Deduplicate only physically shared executions; identical returned states from two actual fits still carry both costs.

One predeclared optimization setting for the prospective development check avoids an additional per-arm search menu but does not erase inherited design/HPO costs. Generic kernel savings and their denominator changes apply to every eligible control, including fixed scratch. All paths keep identical epoch LR/batch streams and checkpoint opportunities where claimed; adaptive query count and detector access remain different and must be disclosed. The owner's new causal rule, proposal basis, eligible-unit choice, tie policy and budget must be fixed before any future development rollout; saved winning edits and exposed outcomes cannot choose them.

## State-transition and feasibility qualifications

C:47–71 shows the required state distinction: existing parameters/moments/coordinate ages persist through copies; growth appends zero incoming weights/biases, SVD outgoing weights, zero new moments/ages, fresh IDs/birth metadata; deletion slices matching parameter/optimizer/age/ID coordinates; global clipping uses all active coordinates. Absolute epoch schedules and paired minibatches survive only if explicitly kept. Choosing one challenger changes what can win, so a different future trajectory is expected to be possible. Preserving a birth's current logits is not preserving Adam's later path.

The source-supported answer is therefore **conditional cost-contract feasibility, not unconditional ratio feasibility**. There is no source proof that the detector cost is small, that skipped contests are harmless, or that selected units are necessary. A retained unnecessary contest, changed width path, failed call or added detector forward can invalidate an optimistic budget. Rank fallback is an inherited-controller concern only; the owner's new norm-deletion rule does not invoke that routine. These are explicit falsifiers for the parent's one contract. Operational ablation/recovery utility, development quality and same-width control costs remain required future evidence, under separate approval.

## Resource record and scope

UTC: 2026-10-13T05:53:21.174644+00:00. This single standard-library scalar/hash script took **0.004484 seconds** before writing this document, one Python process/thread; no numerical/BLAS package was imported. It checked all 45 allowed integer widths algebraically (not 45 learners or trigger designs), both schedule setup constants, all eight scalar scratch-denominator rows, the theory-interface binding and three kernel dependency bindings. No failed computational attempt occurred. Source-reading shell calls and reasoning/orchestration overhead are not precisely metered and are not zero. Only this small Markdown artifact is created by this subtask, well below the 50 MiB bound; aggregate parent E02 runtime/storage remains the parent's ledger responsibility. The <=10-minute task bound has not been consumed by model compute; model/optimizer/forward/evaluator executions are all **zero**.

Owner-intent addendum: 2026-10-13T05:57:29.247402+00:00; second stdlib-only source/hash/arithmetic pass took **0.000921000 seconds** before this write. Sum of the two precisely metered scalar passes: **0.005405458 seconds**. This pass performed no numerical imports, learner calls, array loads, raw-data reads or predictions; source-reading and orchestration overhead remain outside that precisely measured subtotal.
