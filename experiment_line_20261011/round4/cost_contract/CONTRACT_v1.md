# R04-E02: one single-challenger structural-search cost contract

**Disposition: ready for independent design review, not for training.** The candidate has explicit cost-feasible and cost-infeasible shape regimes. No evidence in this task establishes its development quality, a useful growth path, or neuron necessity. The accepted R04-E01 pilot remains inconclusive and unchanged.

The deliverable is the standard-library executable cost/decision contract `contract.py`, its exhaustive scalar driver `simulate.py`, and this specification. It is not a numerical learner. No optimizer, forward pass, model array, raw training/test table, test prediction record or new training seed was executed/read by this task. Future implementation and development require a separate coordinator decision and independent review.

## 1. Why this one change

The reviewed R04-T02 ledger identifies discarded candidate fitting as the dominant removable cost. Its free perfect continuation detector, preserving the old edit contests/trace, still costs 1.16845095 times supplied-width scratch. HB04's three further disjoint source removals, applied fairly to scratch, lower that optimistic ratio only to **1.1583916132**, with **15,506,342.675** units of residual mean shortfall before a real detector or unnecessary contests. These numbers do not describe an executable detector.

This contract reduces the number of trained challengers directly. It does not predict whether continuation would have won a historical contest, adopt an L1/SVD winner oracle, or reopen failed hard-screening bounds. The cadence and deletion criterion change the learning path. Therefore neither the old oracle's cost/quality nor its 15.506M shortfall is transferred to this design. New shape accounting supplies its own denominator and full trajectory cost.

One design intent was recorded before scalar simulation in `DESIGN_INTENT_v1.json`. There is no search over trigger families. The 64 histories below are possible acceptance outcomes of this same rule, not 64 algorithms, fitted seeds, or evidence of an acceptance probability.

## 2. Causally available decision rule

Start at width8; retain width bounds4–48 and a 120-epoch horizon. The only structural opportunities end at epochs **20,40,60,80,100,120**. The corresponding refit epochs are zero-based **18/19,38/39,58/59,78/79,98/99,118/119**. All other epochs train the current accepted state normally. Checkpoints remain at0,5,…,120.

The six slots alternate **grow4, delete1, grow4, delete1, grow4, delete1**, regardless of earlier acceptance or budget skips. There is no fallback to the other edit type, second challenger, midpoint shortlist, retry or later make-up opportunity.

1. Read only the current width, stable IDs/birth events, slot/absolute epoch, completed/reserved work and fixed configuration. Charge the decision/eligibility/budget allowance even if skipping. Check STOP and the common validity policy.
2. At a growth slot, set k=min(4,5,48−h); skip if k=0. At a deletion slot, require h>4 and at least one unit with `event−born>=2`, where **event=end_epoch/5** retains the original five-epoch clock. Skip if none is eligible.
3. Use only shapes and metadata to reserve both branches, all decision costs, the checkpoint, the complete no-further-edit tail and the largest possible selected-state output. Also reserve future opportunity checks. Skip the contest if either budget fails. A budget skip still runs both ordinary epochs and all later training/checkpoints.
4. Only after admission, form the single challenger from the shared **pre-refit** parent. Growth uses the existing fit-side residual SVD's first k outgoing directions, inherited scale clipped to[.05,2], zero incoming columns/biases, and fresh new-coordinate moments/ages. Retain the inherited auxiliary QR/random draw and its charge. There is no SVD optimality claim for the ensuing Adam trajectory.
5. At an admitted deletion slot, compute squared outgoing-row norms on the current V, choose the eligible unit minimizing `(norm²,stable_ID)`, and physically remove it. This is a new cheap heuristic, not the old cached ablation score; it uses no label, gate query or post-refit candidate loss. It performs no cached ranking/fallback. Nonfinite/negative norm statistics fail the whole trial. Computing norms/SVD before budget approval and then calling them free would violate this contract.
6. Train a continuation copy and the one challenger for both shared absolute epochs. Evaluate each final state on gate data. Preserve inherited paired selection: growth eligibility is mean gain >.002+.5 empirical SE; deletion eligibility is mean loss increase ≤.002; continuation always qualifies. Choose minimum `(mean_CE+.001*width,width,order)`, with continuation order0 and challenger order1. Exact score ties prefer lower width, then lower order. Finite per-example losses, mean, SE and scores are required.

The pre-contest rule never sees future losses, a saved winner label, a held-out test value or a predicted future width. Gate outcomes decide acceptance only after all admitted work is charged. `challenger_shape`, `choose_challenger`, `affordable`, and `accept_challenger` encode these interfaces without training. In the simulation, supplied accept/reject flags replace unknown future gate decisions solely to enumerate costs.

## 3. State and common implementation contract

Preserve the source initialization `SeedSequence([seed,1,h])`, one permutation per absolute epoch from `[seed,2,epoch]`, batch128 including the short last batch, and separate proposal stream `[seed,3,event]`. The future development setting is LR .003 constant. If another schedule is later proposed, it requires a new disclosed contract; refit epochs must never reset the rate clock.

Each branch receives the entire parent: parameters p, Adam m/v, coordinate ages, IDs, born events, next_id and step. Existing coordinates and output-bias optimizer state survive growth/deletion unchanged. New incoming weights/biases are zero, outgoing weights use the proposal, and all new moments/ages are zero. Accepted growth advances next_id; rejected branch IDs do not enter accepted history. Deletion slices every corresponding parameter/optimizer/age coordinate, retains output bias and next_id, and never renumbers survivor IDs. Commit the chosen full state; never mix its moments with the rejected branch.

Adam keeps beta1=.9, beta2=.999, epsilon1e−8, coordinate-age bias correction and **one global gradient norm clipped at5**. New gradients can change clipping of old coordinates. Preserving the birth-time real-arithmetic logits does not preserve the future ordinary-Adam path. No random-incoming/zero-outgoing or exact-duplicate birth is substituted.

Common changes apply to the candidate, existing screened reference and same-width scratch wherever applicable:

- Reuse logits within each checkpoint and outer-development CE/accuracy query, charging one forward plus stable CE and reductions. Do not reuse a candidate-final gate result as a checkpoint; both calls remain charged.
- Omit unused candidate-initial gates. For the screened reference, omit only the continuation midpoint gate: structural midpoint gates still determine its q=1 shortlist. The new candidate has no midpoint selection, so neither branch has a midpoint gate.
- Add explicitly charged common input, intermediate, gradient, state and true-gate checks below. Retain all decision-bearing final-candidate, structural-midpoint (reference), checkpoint and outer-development loss checks.

The deleted diagnostic gates previously performed nonfinite-loss checks. Finite parameters do not prove that a gate matrix product cannot overflow. Consequently these changes **do not preserve the original precise early-failure timing**. They retain true-decision checks and add stronger state/gradient checks, without claiming equivalence of all exception traces. If exact early-gate-failure equivalence is required, this revision must be rejected or those calls and costs restored.

Before each update, require finite hidden/logit/probability intermediates, all gradient coordinates and global norm/clip scalars. After each update and at transitions/restoration, validate p/m/v finiteness, nonnegative coordinate ages, shapes and ID/birth/scalar invariants. Preserve the old post-parameter-update finite check as well; the added allowance may conservatively overlap its coarse optimizer proxy. A future implementation must document the concrete scan/reduction mapping to the declared allowances. Malformed or nonfinite input/proposal/challenger/selection causes **whole-trial failure**, not a normal candidate rejection or a replacement seed.

Checkpoint selection returns the earliest minimum gate-CE full state. All120epochs, later checkpoints and rejected branches are paid. Selected width may be lower than terminal width; the budget cannot force selection of a later/larger checkpoint to improve the reported cost ratio.

## 4. Complete declared-proxy accounting

Shapes are d=36, c=6, n=3102 fit, g=662 gate, v=671 development, b=128,25 minibatches/epoch. Costs below are integer operation proxies. A finite/validity scan is charged for both elementwise checks and Boolean reduction. These are declared macro-operation charges, including the inherited SVD/optimizer approximations, **not hardware FLOPs, guaranteed BLAS iteration counts, or wall-time bounds**. Hashing, durable logging/serialization, source review and prior research remain separately recorded overhead, not zero.

Let P(h)=43h+6, F(h,m)=m(89h+30), CE(m)=27m, and copy K(h,h′)=696(h+h′)+208. Source identities and exact lines are in the two `source_review/` documents. The following explicit common additions are encoded in `contract.py`:

| Component | Contract formula |
|---|---|
| Full state validity allowance A(h) | 8P(h)+8h+80 |
| One fit epoch E(h) | 3F(h,n)+25·30P(h)+4n + 2n(h+2c)+25[2P(h)+A(h)+12] = **877638h+374336** |
| One epoch stream/control U | 5n+1+64 =15575 |
| True gate finite allowance J(h,m) | 2m(h+2c+1)+12 |
| One candidate-final gate L(h) | F(h,g)+CE(g)+g+1+J(h,g) =60242h+55621 |
| Checkpoint Q(h) | F(h,g)+CE(g)+g(c+2)+5+J(h,g)+K(h,h) =61634h+60467 |
| Final restoration/development O(h) | K(h,h)+A(h)+F(h,v)+CE(v)+v(c+2)+3+J(h,v) =62805h+61412 |
| Initialization/input validation I(h) | 8P(h)+A(h)+2(n+g+v)(d+3)+64 =696h+346170 |
| Opportunity decision T(h) | 512+6h, including metadata legality/eligibility and constant-size budget arithmetic |
| Final two-candidate selection | 2(6g+14)+3 =7975 |

State checks cover p/m/v element checks and reductions, age validity, bounded metadata/shape/ID checks. The constants are explicit conservative proxy allowances, not an assertion that the old 30P optimizer charge omitted every check. This same convention applies to all controls and all rejected branches.

For admitted growth of size k, proposal charge is

`Pg(h,k)=F(h,n)+2ndc+10c²d+4ck² +8ck+2hc+2h+12`

`         +2[n(h+2c)+cd+c²+c+2kc+h]+8+A(h)`.

It retains the source QR charge and adds random draws, scale/norm and finite-scan allowances. For k=4, this is282650h+1521868. A deletion proposal costs `Pd(h)=2hc+6h+8+A(h)=370h+136`, with eligibility charged in T. No cached ranking/fallback is performed by this candidate. The existing screened control retains and charges its cached ranking plus any actual full fallback; it is not allowed to borrow the new norm heuristic.

At width h with challenger width h′, the disjoint extra over two ordinary continuation epochs is

`X(h,h′,kind)=2E(h′)+K(h,h)+K(h,h′)+A(h)+A(h′)`

`             +P_kind(h,h′)+L(h)+L(h′)+7975`.

Its first term includes both challenger epochs exactly once, accepted or rejected. Continuation's two epochs remain in ordinary training. Checkpoints are separate. No saved winning-action flags remove a paid contest.

For a complete path, with main width h_e before each actual epoch, checkpoint width b_t and selected width h*,

`W=I(8)+Σ_e[E(h_e)+U]+Σ_slots T(h_slot)+Σ_admitted X`

`  +Σ_{t=0,5,…,120}Q(b_t)+O(h*)`.

Both continuation epochs use their pre-contest width h; only subsequent epochs use an accepted edit's width. The shared permutation is prepared once per epoch, not once per branch. This is the full fitting/selection proxy, including one outer-development score; HPO, architecture discovery, unit diagnostics, auditing and previous design are separate.

The symmetrically optimized and checked fixed-width reference is

`S(h)=I(h)+120[E(h)+U]+25Q(h)+O(h)=106920911h+48708577`.

Thus **R=S(16)=1,759,443,153**. Operational caps are **C=floor(1.15R)=2,023,359,625** total fitting units and **B=floor(.15R)=263,916,472** extra contest/detector units. These caps were specified as fractions of shape-based fixed16 before simulation. R is an operational reference, not the unknown returned-width scientific comparator S(h*).

## 5. Full-tail reservation and failures

At each admitted event ending at q, let w=max(h,h′), and H be the maximum of w and all previously reachable checkpoint widths. Reserve, before norms/SVD/copies/training:

`2[E(h)+U]+X(h,h′)+Q(w)`

`+(120−q)[E(w)+U]+((120−q)/5)Q(w)+O(H)+N_future·T(48)`.

Add this to completed work, including the current detector. Require it ≤C, and require already spent extra +X+future detector reserve ≤B. Monotonicity of these shape functions covers either accepted branch and any prior/later checkpoint selection. Subsequent structural events may replace the continuation-only tail only after a new reservation passes. Skipping never truncates the mandatory tail. At a normal five-epoch boundary, the reservation invariant is preserved by paying the already-reserved continuation operations. Each real numerical operation additionally needs its own pre-call sub-reservation.

All64 default acceptance histories admit all six contests; the safety budgets are nonbinding for that specific shape family. They remain enforceable guards, not an empirically useful detector. Budget refusal requires separate boundary/fault checks; passing the enumeration alone does not exercise it.

`Ledger.fail` is only an **in-memory accounting sketch**. A future adapter must first durably write and synchronize a pre-call intent containing operation, source-state identity, exact completed ledger and reservation. On success, write the receipt/outputs and close the intent. On an exception or interruption, retain partial full states and completed charges, identify the in-flight residual as unknown, keep the outstanding reservation as a conservative charge, and block the whole run/cohort. A crash before the success receipt is reconciled as unresolved, never as zero cost or permission to retry. Diagnostic dumping/I/O remains bounded by the separately approved storage/time limits. The inherited global unresolved-intent/failure blockers must survive. No partial run can support a complete-case quality or cost claim.

The cap guarantees only reserved **declared proxy** under the specified operation mapping. It cannot certify unmetered runtime or prove the eventual ratio W/S(h*)≤1.15. The no-training task does not implement the durable numerical adapter and does not verify numerical equality of the proposed shared forwards.

## 6. Scalar results and infeasible region

`runs/attempt_002/SIMULATION.json` is the reviewed-accounting candidate output. A first successful scalar run is preserved in attempt001 with its sources; it used a smaller finite-check allowance. The second separates elementwise checks/reductions and orders proposal/copy before refit. The rule, cadence, thresholds and budget fractions are unchanged. Both diagnostic runtimes are charged; no learner ran in either attempt.

| Hypothetical outcome history; terminal checkpoint selected | Terminal width | Projected W | S(h*) | W/S(h*) |
|---|---:|---:|---:|---:|
| Every challenger rejected | 8 | 1,027,202,081 | 904,075,865 | 1.136190 |
| Every challenger accepted | 17 | 1,621,230,152 | 1,866,364,064 | .868657 |
| Only growth accepted | 20 | 1,740,523,829 | 2,187,126,797 | .795804 |
| Only deletion accepted | 5 | 907,908,404 | 583,313,132 | **1.556468** |

For every-edit acceptance, selecting epoch0 instead gives W/S(8)=**1.792620**; growth-only with epoch0 selected gives **1.924363**. The training tail remains charged. These are important possible failure regimes, not choices the algorithm is permitted to suppress. No cost benefit implies a CE benefit.

Among64 Boolean acceptance histories,52 terminal-choice scenarios pass the cost-only1.15 check and12 fail. Across25 possible checkpoint choices each,892 of1,600 pass and708 fail; ratios range .763951–1.924363. These dependent combinatorial counts are **not probabilities, seed observations or evidence that the method usually passes**. Some hypothetical gate-choice patterns may be unattainable by real training; the enumeration is a conservative scenario set and makes no realization claim.

For this affine scratch formula and a given completed pre-output cost A, the cost-only feasible selected widths satisfy

`A+O(h*) <= 1.15 S(h*)`.

This exact integer inequality is checked for every option. Width reductions can make the comparator cheaper faster than they repay earlier wide training; the deletion-only regime exposes that limitation. A return to the unchanged historical .005/1.15 goal therefore still requires actual development evidence under a future reviewed protocol.

## 7. Search, discovery and next step

No LR, cadence, detector or test sweep was performed. Current costs are source/scalar diagnostics, not simulated W values. The future minimal protocol uses one fixed LR/schedule and no HPO grid, but all attempted implementations, failed trials and design/audit overhead remain charged and disclosed. “No new HPO grid” does not erase the prior527.968B pilot training/search cost or the unknown complete earlier research cost.

For one candidate fit D and matched scratch fit S supplied its returned width, conditional fitting compares D versus S. Independent discover-then-scratch costs D+S, plus any separate HPO/selection. If architecture is genuinely reusable, report the distinct scenario D+M·S versus M·D with assumptions; do not subtract already-paid discovery from a complete-cost claim. Shared diagnostic and search work is charged once in actual executed totals, with ownership/reuse explicit. Unit-ablation/recovery work is extra, never hidden in a favorable fit ratio.

`DEVELOPMENT_PROTOCOL_v1.md` freezes a possible small development-only check, its falsifiers and utility endpoints. It is **not execution clearance**. Before any rollout, require independent design review, coordinator assignment, a faithful instrumented learner adapter and synthetic transition/failure tests. If review shows a missing cost or impossible quality premise, revise or close this one candidate without trying another exposed-test seed. Both whole-project acceptance gates remain unmet.
