# R04-E02-THEORY-01: independent source-cost review

**Disposition:** the declared-proxy cost formulas and full-tail/selected-state reservations pass this bounded review. I found no additional cost blocker. This is readiness of the accounting design for a separately assigned, instrumented adapter, conditional on the implementation obligations below. It is not adapter validation or fitting permission. The overall v1 package still requires revision before assignment: the separate state review found that `accept_challenger` substitutes a difference of mean losses for the inherited mean of paired differences. That finite-arithmetic mismatch can change strict eligibility. This cost review does not waive it or claim its correction has already been made.

The active CONTROL was checked, with no STOP override present. Scope was source text, byte hashes and standard-library integer/scalar evaluation. No learner module, numerical array, saved model, dataset or test prediction was loaded; no training or evaluator ran. No peer file was changed. This is an accounting review, with no novelty claim or kernel-formalization claim.

## 1. Frozen identity and independent evidence

The reviewed package is `experiment_line_20261011/round4/cost_contract/MANIFEST_v1.json`, SHA256 `02639ca4852720b4172b2f9b16d1e8becdb8466d568cf6d2153f2b7b149e1cc7`. All 30 members and all 15 `SOURCE_BINDINGS_v1.json` input bindings matched. This does not reverify the historical 1,216-file experiment payload. In particular, hashes of historical manifests are identity checks, not new analysis of their model/data payloads.

Principal reviewed identities:

| File | SHA256 |
|---|---|
| `CONTRACT_v1.md` | `cfcf794ec6532241622e1be418bcfd96b1d4bb96aa4481496953ea0e9dac13b6` |
| `contract.py` | `d178f0c6130414cc4de4f6b9688db17d0b9130e26f13b4780d0d072e62079144` |
| `SOURCE_BINDINGS_v1.json` | `fdfe8ab7b515fa7a54d3994eb83b572dcafdcd309f07245c5e8a4b3a581f3a9c` |
| `source_review/COST_SOURCE_REVIEW.md` | `93c92b16071848225c66106f6a33b9d77f682e5101a28bcfb135e8fe64fa2980` |
| `DEVELOPMENT_PROTOCOL_v1.md` | `869bcd6cb4f8f22217dbfefd9a322d3c8424cccbadf12fab5b85a340903f536e` |
| `round2/code/controller.py` | `d84189630bfe0f88a9a330262f14d4ecb9bc04f3a54c91d06fb53dad14fe29fe` |
| `round2/stage_a/code/cached_rank.py` | `e6a4b2694f0ed040e2169e0a2e75fdc4f91bedf6e81fe3feba5e02a4c08d68a9` |
| `round4/code/kernel.py` | `221ae546ba0f37c8de8aaf722ddf56479712d348d7cbd4c86f7a7c983969806b` |
| `round4/code/study.py` | `2d89331def7175b5e6eece4173951bb9f6d558397511caa9095525c67bf6e344` |

The first five paths are relative to the package; the remaining paths are relative to `experiment_line_20261011/`. The independent check read these actual source files, rather than treating the package's internal review as sufficient evidence. Its own formulas and direct 120-epoch timeline are separate from the contract simulator. It executes only the reviewed scalar `contract.py` definitions after checking their imports, with bytecode writing disabled.

## 2. Source-derived complete fitting account

For d=36, c=6, n=3102, g=662, development size v=671 and batch size128, there are25 batches/epoch. Controller lines19–20,73–81 give P(h)=43h+6, array-state bytes32P+16h, forward proxy F(h,m)=m(89h+30), and minibatch training proxy3F+30P+4m. The two scalar state entries are included in the contract's copy allowance K(h,h′)=696(h+h′)+208. The CE correction is 27m (`cached_rank.py:19–21`). These are inherited macro-operation proxies, not exact machine-instruction counts.

Expanding the contract's explicit additional scans and reductions yields:

| Charge | Independent expansion |
|---|---:|
| Full-state validity A(h) | 352h+128 |
| Training epoch E(h) | 877638h+374336 |
| Shared epoch stream/control U | 15575 |
| Candidate-final gate L(h) | 60242h+55621 |
| Full checkpoint Q(h) | 61634h+60467 |
| Selected-state restore/check/development O(h) | 62805h+61412 |
| Initialization/input check I(h) | 696h+346170 |
| Opportunity detector T(h) | 512+6h |
| Growth proposal Pg(h,k) | 282650h+1521196+24k²+72k |
| Deletion proposal Pd(h) | 370h+136 |
| Two-candidate final selection | 7975 |

The proposal includes the full fit-side residual forward, matrix product, SVD, the source's otherwise-unused QR/random work, outgoing-norm scale, and declared checks. For k=4 its constant is1,521,868, matching the contract. This is source-faithful to `controller.py:105–115`; zero incoming weights/biases and nonzero outgoing rows are then created by lines56–64. Deletion is the explicitly changed outgoing-norm heuristic, so its cost is not the old ablation cost.

The disjoint contest surcharge is

`X=2E(h′)+K(h,h)+K(h,h′)+A(h)+A(h′)+Pkind+L(h)+L(h′)+7975`.

Two continuation epochs are charged in the main trajectory, and both challenger epochs are charged in X whether accepted or rejected. Streams are generated once for the shared epochs; copying both states and evaluating both final gates is additional work. A final candidate gate does not replace the separately charged checkpoint. These distinctions match the actual source control flow in `kernel.py:285–308,326–413` while implementing the explicitly reduced candidate/cadence design.

Thus the complete path has

`W=I(8)+Σ120 epochs(E(he)+U)+Σ6 opportunities T(hslot)+Σadmitted X+Σ25 checkpoints Q(bt)+O(h*)`.

The two contested epochs retain the pre-contest continuation width. An accepted structural width is used only for later main epochs and the post-contest checkpoint. The direct independent timeline reproduced this ordering, rather than charging accepted widths retroactively. Full checkpoint selection and restoration are source-backed at `kernel.py:270–283,422–447`; outer-development scoring is also included, consistent with `study.py:217` under the declared common single-forward change.

The matched scratch account is exactly

`S(h)=I(h)+120(E(h)+U)+25Q(h)+O(h)=106920911h+48708577`.

Consequently R=S(16)=1,759,443,153, total cap C=2,023,359,625, and extra-contest/detector cap B=263,916,472. Discovery, HPO, prior research, diagnostics, hashing and durable I/O are outside this fitting proxy and must remain separately recorded. They cannot be called free or removed from end-to-end comparisons.

## 3. Reservation proof and the selected-state width

At an event ending at q, put w=max(h,h′), and H=max(w, every earlier checkpoint width). All relevant width functions have positive coefficients. Before the proposal/copy/refit, reserve

`2(E(h)+U)+X+Q(w)+(120−q)(E(w)+U)+((120−q)/5)Q(w)+O(H)+Nfuture T(48)`.

Either accepted branch has width≤w. The immediate checkpoint and the continuation-only tail are therefore bounded termwise. Any already saved checkpoint has width≤H, and any new checkpoint in that tail has width≤w≤H; its final restoration/development cost is at most O(H). In particular, after a deletion at q=120, the tail is **not zero** and cannot be reduced to O(current width). The check directly verifies `tail_bound(4,120,20)=O(20)>O(4)`.

For induction across opportunities: ordinary steps consume their reserved terms; a skipped opportunity consumes at most its detector allowance and retains the previously reserved continuation tail; an admitted future edit must replace that tail only after a fresh complete reservation passes. This is a continuation-tail invariant, not an unconditional promise to fund arbitrary future edits. The independent extra cap reserves X and all later detectors. The current detector is already charged, so it is not omitted or charged a second time in the proposed reservation. Equality with either integer cap is allowed; a one-unit overrun is rejected.

This proves the scalar proxy bound under the stated operation map and valid width/state assumptions. It does not prove wall time, actual low-level operation counts, successful numerical execution, or the scientific ratio against S(h*).

## 4. Symmetry, finite checks and implementation obligations

The common changes are appropriately required for candidate, screened reference and scratch: shared checkpoint/development logits for CE and accuracy, the same input/gradient/state/intermediate checks, and removal of unused initial-candidate diagnostics where applicable. Only the screened controller's unused continuation midpoint is removed; its structural midpoints remain decision-bearing. This follows the dependencies visible in `kernel.py:359–400`. The retained screened arm must still pay cached ranking and any actual full fallback: `cached_rank.py:82–91` charges both cached work and fallback on ambiguity, and `study.py:229–232` includes that combined bound. It cannot borrow the new candidate's cheap deletion score.

The added checks have a concrete declared interpretation: p/m/v element checks plus reductions contribute6P, age checking contributes2P, with metadata/shape allowances; epoch intermediates contribute2n(h+2c), gradients2P per batch, and gate intermediates/losses2m(h+2c+1). They improve the source account, but there is no numerical adapter whose exact check implementation has yet been audited. The coefficient30P for Adam and10c²d for SVD are inherited coarse conventions. Nor does this review certify that a bounded metadata implementation has been supplied. An adapter must expose each scan/reduction/call and either fit the frozen allowance or revise it before fitting. Extra allocations, sorting, checking or recomputation cannot silently acquire zero charge.

Shared forward reuse must preserve the specified finite-case decision outputs under the actual dtype and evaluation order. Removing unused gates changes when some overflow is discovered; the contract explicitly disclaims equality of all early exception traces. Whole-trial failure must remain distinct from candidate rejection. No current cost conclusion depends on claiming stronger equivalence.

`Ledger.fail` conserves the completed prefix plus the entire unresolved operation reservation in the tested scalar cases, but is only an in-memory sketch. Durable pre-call intents, synchronized receipts, partial full states, recovery reconciliation, no automatic retry, and separate time/storage bounds are still required before numerical execution. Cost integers and source proofs cannot establish crash safety. The separate paired-selection blocker at `contract.py:168–176` must also be repaired with exact source semantics and its own boundary regression; the selection allowance already includes paired-vector work, so this finding does not by itself require a new cost formula.

## 5. Scalar result and its limits

The independent check passed3,646 assertions: frozen/source hashes, expanded formulas across widths4–48, legal partial growth sizes, complete paths and every selected-checkpoint choice, full-tail output cases, exact budget edges, and bounded partial-call accounting. It did not rerun the owner's26,894-check suite or numerical learner.

All64 Boolean histories admit all six default contests, with minimum total-reservation slack282,835,796. Thus the chosen budgets are nonbinding on this family; enumeration alone does not exercise budget refusal. Terminal-selected cost scenarios pass in52/64 cases, and arbitrary checkpoint-selected scenarios in892/1,600 cases. These are dependent hypothetical scenarios, not observed seeds, probabilities, quality claims, or realizability proofs.

| Hypothetical accepted edits; terminal selected | W | Selected h* | W/S(h*) |
|---|---:|---:|---:|
| None | 1,027,202,081 | 8 | 1.136190 |
| Every edit | 1,621,230,152 | 17 | 0.868657 |
| Growth only | 1,740,523,829 | 20 | 0.795804 |
| Deletion only | 907,908,404 | 5 | 1.556468 |

Selected width can reverse the cost conclusion: growth-only with epoch0 selected has ratio1.924363. For a fixed path's paid work T before output, the exact1.15 criterion is

`h* ≥ ceil([100(T+61412)−115·48708577]/[115·106920911−100·62805])`.

The denominator is positive. This is just an integer rearrangement, verified for all1,600 scenario choices; it shows why a cap against fixed16 does not guarantee a favorable returned-width denominator. The algorithm must still return the earliest minimum-CE checkpoint, not a larger width selected to satisfy this inequality. The cohort protocol uses a ratio of mean costs; per-scenario failures do not automatically imply that the future cohort must fail, nor do these scenarios supply CE information.

## 6. Review artifacts and resources

`independent_attempt_001.json` preserves a failed independent check: my generic-k expansion initially used the wrong linear coefficient/constant while matching k=4. The failure was at h=4,k=1. `independent_cost_check_attempt_001.py` preserves that exact script. Correcting my expansion to24k²+72k+1521196 made the check pass; no package source was changed and this was not a contract defect.

| Owned artifact | SHA256 |
|---|---|
| `independent_cost_check.py` | `06614482a1de9895fd54ff92af3653780c2dcba44b263ee56b4b2387d0799667` |
| `independent_cost_check_attempt_001.py` | `98694bc529b0ab1e09da01871aa983cbd07b97e4f49113c8358a1d38e095a6b4` |
| `independent_attempt_001.json` | `c16e552a6a3ddf7178b6ffeb3ab346155d8258145c8e1b5f6e5c2d1d1241a30c` |
| `independent_attempt_002.json` | `1045366aa05bfa583a4709072fcec9465b895fd6e517636440ad348fc070b49a` |

The two scalar attempts used0.070347 seconds combined measured wall time and0.052251 seconds CPU, one standard-library thread. Their scripts/results total302,227 bytes; this report keeps the owned output far below3MiB. Read-only shell/source inspection and small hash summaries add negligible unmetered orchestration overhead, not learner work. No full numeric replay, peer bytecode, training artifacts or test access occurred.

**Required next boundary:** repair/review the paired-selection defect; then, only by separate assignment, implement the durable, source-mapped adapter and synthetic equivalence/failure tests. Freeze its actual operation map and whole-stage reservations before any fitting request. The current package and this review do not authorize that fitting request.
