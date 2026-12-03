# R04-E03-COST-T01: independent frozen-source cost mapping review

**Current disposition at bound delta_01: conditional cost-mapping pass, with one remaining resource-document correction.** The initial snapshot had an actual-width/max-width selection-reservation mismatch and initialization/utility call-map discrepancies. The bound repair closes those execution-level findings; section7 records the exact files and closure evidence. `RESOURCE_BOUNDS.md:23` still describes an extra initial numerical clone absent from both code and the corrected operation map, and should be aligned before coherent package freeze. The checked costs explicitly exceed R1 and the full screened cache-plus-fallback envelope is conservative. No execution, fitting, timing or storage approval follows from this source review. Sections1–6 preserve the original snapshot inspection; section7 supersedes their open-findings status.

The opening CONTROL check was active in round04, updated2026-10-13T07:10:52.035947+00:00; no STOP override was present. A later active/absent-STOP check preceded the specifically assigned delta_01 read. Only frozen snapshot text, that bound delta and the immutable R1/v1 comparison were used; there was no additional live-source pickup. I ran no Python, imports, helpers, scalar simulation, tests, NumPy, learner, data/model loading or numerical script. Hashing and text reads were the only tool-assisted inspection; all expansions below were derived manually. Root owns independent scalar execution. This review writes only this report, below1MiB; review/orchestration cost is unknown rather than zero.

## 1. Exact snapshot

All line references prefixed `costs`, `num`, `engine`, `map` or `resources` refer respectively to `costs.py`, `numerics.py`, `engine.py`, `OPERATION_MAP.md` and `RESOURCE_BOUNDS.md` under `theory_line_20261011/round4/adapter_cost_review/snapshot/`.

| Snapshot file | SHA256 |
|---|---|
| `costs.py` | `5c6949a696ee4a3e938d5b85d5429d82f621ab6f7958e0797d042062bb09ece1` |
| `numerics.py` | `6d50b72ab276f4c2ab47e01f6abeab26fb9568b31dacf41f4f810693e46aef11` |
| `engine.py` | `26b8fb1e116539827f8b89aa760ff11754c10eb7a2b31c71c348f061cde686e7` |
| `OPERATION_MAP.md` | `6db9920fab3567d5da969bb142522780b86123e52d0ed2581fcf84ab4cd5e424` |
| `RESOURCE_BOUNDS.md` | `9e413fe579a025ce9fc9a84b867f50f87cd3c04604633cf9ccf8dd17fa75cc03` |
| `synthetic.py` | `074cea10cce356ed6e724b84421bd0955c214ec47bdfef005af5614ed013f962` |

Comparison identities are immutable `experiment_line_20261011/round4/cost_contract/contract.py`, SHA256 `d178f0c6130414cc4de4f6b9688db17d0b9130e26f13b4780d0d072e62079144`; its manifest `02639ca4852720b4172b2f9b16d1e8becdb8466d568cf6d2153f2b7b149e1cc7`; R1 `revisions/r1/contract.py`, SHA256 `f7c2687f3e654da590f0eece6ce66de07773280b586ca66005aae6f48954954f`; and R1 manifest `8e3e0c5986c86b34057b8ea96b118d2f48561f4193c952dcaadb0dea1c307137`. The full historical manifests were not rehashed in this narrow inspection.

## 2. Concrete findings requiring reconciliation

### C-MAP-1: candidate reservation and executed selection charge differ

`costs:249–259` uses `selection_pair(h,hp)` in `contest_extra`. `engine:180–185` uses that extra both in admission and the extra-contest budget. But `engine:214–215` calls `selection_pair()` with omitted widths, explicitly selecting the max-width fallback at `costs:184–191`. At the main shape,

`A(h)=528h+354`,

`selection_pair(h,hp)=8852+528(h+hp)`,

`selection_pair()=selection_pair(48,48)=59540`.

The executed declared charge therefore exceeds the event's reserved selection component by `528(96−h−hp)`. At the first possible grow8→12 event the difference is40,128. This is an exact source/formula mismatch, independent of outcome data or numerical learner behavior. `extra_used += extra` at `engine:219` also fails to include this excess. Subsequent use of actual `spent` does not repair the understated event reservation or extra-budget ledger. The per-call cap guard at `engine:108–112` may stop an overrun, but it cannot establish the promised complete-tail reservation invariant.

Fix by passing the actual two widths to the executed selection charge, or by using the same conservative max-width charge everywhere in `contest_extra`, admission, extra-used tracking and any replay. The former retains the current actual-width formula; either choice needs exact-source regression. No claim is made that the default main-shape path actually exhausts its cap; the defect is that the reservation proof does not match the source.

### C-MAP-2: claimed initialization checks are not executed

`costs:157–161` explicitly says the engine invokes all three `_data` checks after initialization. `engine:283–287` calls only `require_synthetic` and `num.init`. `synthetic:61–64,31–37` validates fixture provenance/digest, not numerical shape/finite/class-range conditions via `num._data`; `num.init:132–143` validates only the constructed model state. Thus the charged initialization allowance is conservative with respect to the present executed arithmetic, but the statement that the promised fit/gate/development input scans actually run is false.

This is not an underbound. Adding the three intended `_data` calls inside the reserved initialization operation fits the allocated `max(data_checks,old_common)` term. Alternatively, changing the initialization policy requires an explicit source/policy correction, including when malformed development inputs fail. Merely retaining an unused allowance does not establish the promised input checks. Do not subtract this allowance as a free saving.

### C-MAP-3: utility bookkeeping and initial-clone descriptions do not match execution

`costs:278–288` includes `utility_bookkeeping(h)=16h+64`, expressly for two endpoint differences/unit, finite checks and metadata. `engine:394–405` forms the differences and records directly, with no charged bookkeeping call and no finite checks on the differences. The record's work is sampled at line398 before any such charge, and there is no later bookkeeping charge. The numerical upper reservation includes an allowance for these operations, so this is not an arithmetic underbound of the displayed utility formula. It is an incomplete executed-work ledger and missing promised endpoint validation; unused reserved capacity must not be confused with recorded actual cost.

Place the endpoint/summary work and checks in an identified charged operation, then compute recorded work after that operation. Preserve the failed/partial-call behavior if endpoint arithmetic fails.

Separately, `map:41` and the utility paragraph in `resources` describe both an initial selected-state clone and a continuation clone. The concrete engine has only the continuation clone (`engine:360–372`), then one physical removal per unit. `costs.utility` also prices only that continuation clone. Reading/deserializing a receipt is declared instrumentation, not a `num.clone` call. Correct those descriptions to the actual single-clone structure if that is intended. If an additional numerical clone is instead required, add its call and cost. The current upper formula is consistent with the actual one-clone branch structure, not the prose's extra clone.

## 3. Checked primitive derivation

All following numeric expansions use d=36,c=6,n=3102,g=662,v=671,batch128,120epochs, constant schedule. They are manual algebra for the declared macro-operation proxy. They do not turn the inherited Adam/SVD arithmetic conventions into exact hardware instruction or time bounds.

The snapshot retains `P(h)=43h+6`, `F(h,m)=m(89h+30)`, `CE(m)=27m` and `K(h,hp)=696(h+hp)+208`. Its scan convention is `scan(a)=2a+1`, including predicate, reduction and failure decision (`costs:14–22`). Full-state validation at `num:76–110` has3P finite checks, P second-moment nonnegativity, P age nonnegativity, P age≤step, and2h identity/birth nonnegativity. This gives `A(h)=12P+12h+282=528h+354`; fixed metadata allowances remain declared bounds on the implementation, not literal interpreter instructions.

The actual per-call state/data validation is repeated and therefore paid repeatedly; it cannot be borrowed from a previously checked state. `data(m)=76m+35`. Hidden-only checks are `4mh+12m+3`; full-forward checks `4mh+52m+8`; stable-CE checks `32m+6`. These follow `num:200–228` and account for separately executed softmax and stable-CE intermediates.

In training, `num:253–266` adds two residual scans, four hidden/backpropagation scans and the four gradient blocks. `num:269–310` has the four squared-gradient blocks and seven norm/clipping scalars, then19 finite parameter-sized passes and three positive-denominator passes, followed by full-state validation. These correspond to `costs:113–124`, including22P scan elements and88 array-scan calls. There is one epoch preamble (`num:321–326`), and actual final minibatch size is retained.

The expanded batch proxy is

`train_batch(h,m)=279mh+174m+3882h+971`.

Summing the25 batches and adding `epoch_preamble(h)=528h+236169` gives `E(h)=963036h+800192`. The engine's successful epoch charges this whole amount once (`engine:126–138`); progress callbacks record only completed batch lower bounds, rather than charging the whole epoch per batch. Any incomplete preamble/call residual is still a separate durability matter, not a reason to omit the full successful-call charge.

| Primitive | Checked snapshot | R1 | Increase |
|---|---:|---:|---:|
| Full-state A(h) | 528h+354 | 352h+128 | 176h+226 |
| Epoch E(h) | 963036h+800192 | 877638h+374336 | 85398h+425856 |
| Shared stream U | 15575 | 15575 | 0 |
| Final gate L(h) | 62094h+144723 | 60242h+55621 | 1852h+89102 |
| Checkpoint Q(h) | 64014h+149926 | 61634h+60467 | 2380h+89459 |
| Selected output O(h) | 64851h+151949 | 62805h+61412 | 2046h+90537 |
| Initialization I(h), allocated | 872h+346412 | 696h+346170 | 176h+242 |
| Deletion norm Nd(h) | 562h+365 | 370h+136 | 192h+229 |

For arbitrary evaluation row count m, checked CE-only evaluation is `93mh+218m+528h+407`; CE/accuracy is `93mh+225m+528h+412`. `num.gate/shared_metrics:231–250` share one forward where appropriate. A checkpoint adds a complete clone and two selection units, and selected output adds a clone at the selected width (`engine:140–155,300–306`). A clone costs `B(h,h)=1920h+562`. An edit costs

`B(h,hp)=1224(h+hp)+16k+965` for growth k=hp−h,

`B(h,hp)=1224(h+hp)+12k+2h+948` for deletion k=h−hp.

These include source/destination checks actually executed by `num.grow/remove:153–190`, unlike the one-check clone. The unchanged coarse copy/resize K already covers the declared copying convention; journal serialization is separately excluded instrumentation.

The checked growth proposal is

`Pg(h,k)=289030h+26k²+84k+1885520`,

an increase `6380h+2k²+12k+364324` over R1. Its13 scan calls at `costs:174–175` match residual, unnormalized/normalized product, U/singular values/Vh, random draw/Q/R, row norms, mean norm, scale and outgoing directions (`num:343–371`). It also pays checked state/data/forward entry, residual subtraction and matrix normalization. The otherwise-unused QR remains charged. The norm deletion formula retains all-h linear-min metadata work while additionally pricing squared-matrix validation and both row checks (`num:374–381`); this overlap is conservative, not a refund.

The paired selector's explicit count pays both `_selection_row` state checks plus repeated loss/scalar scans, one paired statistic calculation and score checks (`num:384–428`). It does not calculate continuation self-statistics or repeat CE means. The screened selector **does** perform those operations for every retained row (`num:431–452`); its charge is

`Fs(h1,...,hm)=Σi(7748+528hi)+5(m−1)+16`.

The per-row11G coefficient covers paired arithmetic6G, repeated CE mean G and two vector scan families4G; constants/state checks have explicit additional headroom. The screened engine passes only the row count, thus conservatively charges max-width states. Its whole-stage bound uses the same max-width convention. That is safe overcharging at smaller widths; it differs from the candidate's inconsistent mixing identified above.

## 4. Fixed and candidate path costs

The correctly allocated fixed fit is

`S1(h)=I(h)+120(E(h)+U)+25Q(h)+O(h)`

`     =117230393h+102138551`.

R1 was `S0(h)=106920911h+48708577`, so the increase is `10309482h+53429974`. In particular, manually derived S1(16)=1,977,824,839, versus old1,759,443,153. Keeping the fractions1.15/.15 gives C1=2,274,498,564 and B1=296,673,725 by integer floor. These are new versioned numeric caps, not the old R1 numbers and not evidence of a better cost ratio. Root should check the expansions independently using the frozen scalar source.

For an admitted candidate contest, the intended disjoint extra is

`X1=2E(hp)+B(h,h)+B(h,hp)+Pg_or_Nd(h)+L(h)+L(hp)+Fp(h,hp)`.

Ordinary work includes the two continuation epochs at pre-contest width h, with only one stream per absolute epoch. All challenger epochs, copies, proposal/norm and both final gates are paid whether the challenger is accepted or rejected. A structural change alters only later epochs and the event-end checkpoint. The complete intended path is

`I(8)+Σ120epochs(E(he)+U)+Σ6slots T(hslot)+Σadmitted X1+Σ25checkpoints Q(bt)+O(h*)`.

The snapshot engine's recorded path instead adds `Fp(48,48)−Fp(h,hp)` at each admitted event. That discrepancy is C-MAP-1; do not present the intended expression as an exact engine ledger identity until repaired.

For a skipped event, `engine:189–194` performs the two ordinary epochs with their streams, no proposal/norm, no branch copies, no final-candidate gates and no candidate selection. Its opportunity detector was already paid. The normal loop still performs the event-end checkpoint. For rejection after refit, both branches' incurred work remains paid and continuation becomes the current state. Candidate-final gates are separate from checkpoints in every admitted outcome; rejected states are not credited back.

Subject to matching the selection charge, the full-tail proof carries over because all primitive costs increase with width: reserve either branch using max(h,hp), reserve every remaining ordinary epoch/checkpoint, all future detectors, and output at the largest possible earlier or new selected width. `candidate_tail:240–247` includes output even at the terminal epoch. Earliest minimum-CE selection at `engine:145–148` can return a smaller historical width; full horizon cost is retained. No cost cap implies `W/S1(h*)<=1.15`.

## 5. Screened cache, full fallback and whole-stage bound

The cache calculation at `num:470–504` actually pays source/data/hidden checks, base CE, every eligible contribution/deleted-logit/CE/difference/mean check, sorting, absolute-contribution envelope and gap checks. `costs:213–225` names these operations. The inherited arithmetic part and the new checked part are both retained. With `l=ceil(log2(max(2,e)))` and `z=max(0,e−1)`, manual expansion gives

`Rc(h,e)=335566h+307111e+6el+5z+605373`.

If ambiguity occurs, `num:455–467,505–507` re-evaluates the whole baseline, physically removes each eligible unit, evaluates each deleted state, computes checked differences/means, and sorts again. The fallback is not just a second sort or a cheap correction. Its allocated cost is

`Rf(h,e)=289014h+676675+e(291464h+399793)+6el`.

The engine reserves `Rc+Rf` before ranking and returns actual declared work Rc plus Rf only when the fallback ran (`engine:239–248`). No rarity assumption is used. Nested public removal/evaluation entry checks are included in Rf and must not be silently elided as already validated. At h=e=48 the hand expansions give Rc=31,455,832 and Rf=705,274,195; these are source-proxy bounds, not timings. Nonfinite intermediate failures stop the operation under the failure policy rather than receiving a free successful fallback result.

For a five-epoch screened block, the10-epoch-equivalent bound at `costs:261–273` consists of three ordinary epochs, up to five first-refit branches, and two second-refit survivors. There are up to five constructions, four structural midpoint gates and two final gates. The source preserves q=1 (`engine:267`), pays only one pair of shared streams for branch epochs, and retains the complete screened selector on survivors (`engine:273–274`). `copy_bound(48)` covers all actual source/target widths≤48, including checked edits. Cached rank plus full fallback is reserved in every block. Max-width growth and max-width existing state need not be simultaneously realizable for this conservative envelope to hold.

Accordingly, with `Bmax=copy_bound(48)`,

`screened_fit_upper=I(8)+120U+24[10E(48)+5Bmax+Pg(48,5)+Rc(48,48)+Rf(48,48)+6L(48)+Fs(48,48)+screen_sort(4)+T(48)]+25Q(48)+O(48)`.

This is coherent for the actual q=1 control. Scratch uses S1 at its supplied width, not a truncated horizon; candidate never sees scratch outcomes. All common numerical primitives are charged by the same checked version across the arms. No continuation/candidate-initial diagnostic gate is executed or charged; decision-bearing structural midpoint gates remain. This source review establishes no finite-transition equivalence or quality consequence from those choices.

## 6. Utility and resource scope

For the actually implemented one-clone utility structure, the allocated formula is

`2U + [B(h,h)+2E(h)+EvalCE(h,v)]`

`   + h[B(h,h−1)+2E(h−1)+2EvalCE(h−1,v)] + (16h+64)`.

It includes one common continuation, every unit's immediate physical deletion endpoint and its two-epoch recovery endpoint, with shared absolute streams120/121. Baseline development CE is reused from the selected full-state receipt; no new baseline gate is needed. Every complete failure-free cohort triggers these utilities even after feasibility failure. C-MAP-3 must be fixed before claiming the executed ledger equals this complete account.

Candidate starts at8 with at most three grow4 opportunities, so every candidate and same-width scratch state is at most20; screened reaches at most48. Thus the structural future bounds `4*(screened_upper+candidate_cap+S1(20))` and `8*utility(20)` are reasonable shape envelopes once the call-map discrepancies are repaired. They do not authorize the requested200B/20B ceilings, prove those ceilings sufficient, or account for a retry/extra seed. Root owns the scalar comparison and any resulting request-needed flags.

Hashing/digests, journal receipt serialization, filesystem copies, retained checkpoints/partial states and review activity remain separate instrumentation. Their volume and runtime are not bounded by these arithmetic formulas. Source/control-flow correctness and an adequate whole-stage proxy do not establish the300-second fit,30-minute batch or1GiB storage request. Those remain separate review gates.

**Initial-snapshot correction boundary, subsequently addressed in section7:** make actual candidate selection charge equal its event reservation/extra ledger; execute or explicitly revise the promised initialization input checks; charge and validate utility endpoints and align the clone description. No owner or snapshot files were edited here.

## 7. Bound delta_01 closure and current limitation

The authorized bounded pickup is `DELTA_01_BINDING.json`, SHA256 `16045c6c23af81240dd1444e369bb65263ad88873029756e8bbb2dc967f3dd51`, observed2026-10-13T07:19:12.529098+00:00. I read the saved delta only and verified the following hashes, without running its code:

| File under `delta_01/` | SHA256 |
|---|---|
| `engine.py` | `eeb8f6bbf12fed0ad58042699f98b7ebde9e174126d67d6ac4b2b1baaf9904ee` |
| `costs.py` | `9d9937ad65040445759157437625d884444642223420253ca3df269ecae342b3` |
| `numerics.py` | `1842400e32cb01fd341d08b8682bd57125fb148bd34c6df101b672f032c12512` |
| `OPERATION_MAP.md` | `21ff87718d257fb0328cd7a137cfe1359ecd2538d92c1ef77f6fa3c6e10b0123` |

The arithmetic methods in `costs.py` are unchanged. The existing-portion text diff only tightens the period condition to5; the appended `storage_bounds` is outside this review. I did not audit its derivation or durability changes. The `numerics.py` diff preserves the normal numerical operations, adding partial-state retention around the existing clone/grow/remove/fallback work. No normal-path array scan or extra model copy is introduced by these wrappers: the copy helper supplies the memo that deepcopy otherwise creates internally. Exception retention/serialization correctness and its resource cost remain with the separate durability review.

| Finding | Bound source closure |
|---|---|
| C-MAP-1 | Delta `engine:194–199,228–233` reserves and charges `selection_pair(h,hp)` consistently. `extra_used` now corresponds to the charged disjoint extra. The initial `528(96−h−hp)` excess is eliminated. |
| C-MAP-2 | Delta `engine:308–315` actually loops over fit, gate and development splits and calls `num._data` inside the allocated initialization operation. The existing allowance covers these scans; no cost formula changes. |
| C-MAP-3 endpoint ledger/checks | Delta `engine:460–473` computes both differences/unit, rejects nonfinite endpoint deltas, charges `endpoint_bookkeeping` at16h+64, and records work afterward. This closes the omitted-charge and validation findings. |
| C-MAP-3 clone prose | Delta `OPERATION_MAP.md:71` now says the selected-state load is journal I/O and lists one numerical continuation clone, matching `engine:416–436` and `costs.utility`. **Residual:** unchanged `snapshot/RESOURCE_BOUNDS.md:23` still says an additional initial selected clone. Correct that sentence; do not add a fictitious executed cost or silently alter the intended intervention. |

The delta also passes actual survivor widths to the full screened selector (`engine:287–288`), replacing the initial snapshot's count-only max-width charge. This is the existing declared actual-width cost method, not omitted self-statistics: `num.select_screened` still runs all its paired/self-statistic/repeated-CE work. The whole-screened upper bound retains max widths, so it remains conservative. Both pair and screened calls now use their actual state widths consistently. Epoch progress bookkeeping includes the preamble at the first successful batch callback (`engine:143–147,440–443`); the successful full-epoch cost is unchanged.

With these execution fixes, the intended normal-path formulas in sections4–6 match the paid numerical call structure, subject to the stated declared-proxy and valid-input scope. For clarity, additional manual substitution yields:

| Source-shape bound | Manual value |
|---|---:|
| One width48 screened block, cache and full fallback | 1,242,166,913 |
| One complete screened fit upper | 29,898,058,047 |
| Candidate cap at1.15·S1(16), floored | 2,274,498,564 |
| Matched scratch upper S1(20) | 2,446,746,411 |
| Four of each fitting arm | 138,477,212,088 |
| One width20 utility model | 860,182,345 |
| Eight utility models | 6,881,458,760 |

For the one-clone utility structure the explicit polynomial is `utility(h)=2054384h²+1832495h+1778845`; its384 bookkeeping units at h=20 are now charged. These shape totals fit the prospective200B/20B proxy requests. They are conditional resource envelopes, not measured costs, cap-admission forecasts, timing results, accepted resource approvals or permission to execute a real-data cohort. Root independently owns the scalar checks; no such check was duplicated here.

**Current handoff:** no remaining arithmetic or normal-call underreservation was found in the bound delta. Correct the single stale resource-document clone description and preserve the explicit cost-version delta from R1. Actual finite numerical equivalence, exact receipt/partial-state semantics, storage and runtime remain separate approval gates; this review does not close them.
