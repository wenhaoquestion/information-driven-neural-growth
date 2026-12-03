# R04-E03-COST-T01 checked-operation cost disposition

**The amended arithmetic and conservative cohort envelopes pass this bounded cost review, conditional on their stated operation map. A concrete amended contract and final source freeze are required before fitting.** No remaining numerical cost-call mismatch was identified in the bound delta below. The initial selector/utility/init mapping findings are preserved and closed at the repaired delta; an inconsistent utility-clone sentence and final source bindings still need correction. This is not numerical state/fault acceptance, runtime/storage approval, or rollout clearance.

Requests: HB07-C-T01 and supporting HB07-C-T02. Only source and standard-library scalar work was performed. Snapshot files are immutable copies in this directory; no experiment implementation or previous evidence was edited.

## Version and evidence boundary

| File | Initial snapshot SHA256 | Relevant delta SHA256 |
|---|---|---|
| `costs.py` | `5c6949a696ee4a3e938d5b85d5429d82f621ab6f7958e0797d042062bb09ece1` | `9d9937ad65040445759157437625d884444642223420253ca3df269ecae342b3` |
| `engine.py` | `26b8fb1e116539827f8b89aa760ff11754c10eb7a2b31c71c348f061cde686e7` | `eeb8f6bbf12fed0ad58042699f98b7ebde9e174126d67d6ac4b2b1baaf9904ee` |
| `numerics.py` | `6d50b72ab276f4c2ab47e01f6abeab26fb9568b31dacf41f4f810693e46aef11` | `1842400e32cb01fd341d08b8682bd57125fb148bd34c6df101b672f032c12512` |
| `OPERATION_MAP.md` | `6db9920fab3567d5da969bb142522780b86123e52d0ed2581fcf84ab4cd5e424` | `21ff87718d257fb0328cd7a137cfe1359ecd2538d92c1ef77f6fa3c6e10b0123` |
| `RESOURCE_BOUNDS.md` | `9e413fe579a025ce9fc9a84b867f50f87cd3c04604633cf9ccf8dd17fa75cc03` | unchanged |

`SNAPSHOT.json` binds the first capture; `DELTA_01_BINDING.json` binds the one requested follow-up pickup. Cost arithmetic is unchanged between these two cost modules: the changed existing method restricts checkpoint period to five, and a new conditional storage method is separate from operation costs. Main-shape scalar results therefore transfer to the bound delta's arithmetic, with its repaired call sites as described below. They do not transfer automatically to later bytes. The coordinator's HB07 preflight is saved alongside the delta as supporting source evidence, not runtime acceptance.

`attempt_001/RECEIPT.json` records 8,130 successful independent scalar/integrity checks in one run, including affine expansions, branch envelopes and four sets of 64 hypothetical shape histories. It imports only the inspected standard-library cost module; no engine, numerical primitive, learner, optimizer, NumPy, model array, data or test/prediction file was executed or loaded. The four scenario sets are accounting comparisons, not model/configuration searches. Two independent source reviewers supply the operation-map and reservation reviews; their delta addenda govern the repaired findings.

## 1. Why the cost changes

The cost unit remains a declared arithmetic/scan/copy proxy. `scan(z)=2z+1` includes predicate entries, reduction and the failure decision. Metadata constants are declared macro allowances, not bounds on Python hash-table timing or hardware FLOPs. The inherited forward/training/SVD/QR arithmetic conventions remain; the change exposes additional executed validation and reduction work.

The shared additions include full p/m/v and coordinate-age/state validation; repeated public-entry data range/finite checks; every named forward, stable-CE, gradient and Adam intermediate scan; index checks at every minibatch; and source/destination checks at the actual clone/edit call sites. N=3102 produces 24 full batches of 128 and one batch of 30. The checked batch is `m(279h+174)+3882h+971`; an epoch also pays its entry preamble once. Epoch streams remain 15,575 and are shared between branches once per absolute epoch. CE/accuracy still share a single forward, with their actual separate reductions charged.

At d36/c6/N3102/G662/V671, constant learning rate, 120 epochs and five-epoch checkpoints:

| Category | Frozen R1 | Checked adapter | Delta |
|---|---:|---:|---:|
| State check A(h) | 352h+128 | 528h+354 | 176h+226 |
| Whole epoch E(h) | 877638h+374336 | 963036h+800192 | 85398h+425856 |
| Gate CE L(h) | 60242h+55621 | 62094h+144723 | 1852h+89102 |
| Checkpoint Q(h) | 61634h+60467 | 64014h+149926 | 2380h+89459 |
| Initialization I(h) | 696h+346170 | 872h+346412 | 176h+242 |
| Selected output O(h) | 62805h+61412 | 64851h+151949 | 2046h+90537 |
| Fixed fit S(h) | 106920911h+48708577 | 117230393h+102138551 | 10309482h+53429974 |

`S(h)=I(h)+120(E(h)+U)+25Q(h)+O(h)`. Initialization conservatively retains the larger inherited common-input allowance; the delta engine actually performs all three split validations. Shared costs must be applied to every applicable candidate, screened and scratch call. Since the procedures execute different numbers and shapes of those calls, common re-accounting is not a common multiplicative scaling of complete fit costs.

Procedure-specific additions remain separate. A residual-SVD proposal now costs `289030h+1885520+26k²+84k`, versus R1's `282650h+1521196+24k²+72k`; the delta includes residual subtraction, product normalization and named proposal scans. All-row norm selection is `562h+365`, versus `370h+136`. Each construction validates its own source; an edit also validates its destination and edit arguments. Clone is `1920h+562`; deletion of one unit is `2450h−264`.

The paired selector costs `528(h+h′)+8852` on this domain, rather than the old 7,975 allowance, because the actual caller validates both states, input loss vectors and scalar statistics. This is an operation-map change, not a reopened R1 paired-statistic objection. Screened selection is a different program: every retained row, including continuation, computes paired self-statistics where applicable and independently recomputes CE. Its bound is `sum(11G+112+A(width))+5(m−1)+16`; at two width-48 rows it is 66,205. The repaired engine supplies actual survivor widths; the worst-case reserve still uses 48.

Cached ranking pays the cache, every eligible ablation and its cancellation/tie checks. If the fallback executes, it additionally pays a new baseline gate, all physical deletions, their checked gates, differences/means/guards and sorting. Neither presumed rarity of near ties nor already computed cached losses permits dropping that fallback.

## 2. Disjoint event work and retained tail

For a candidate contest, `X(h,h′)` includes two challenger epochs, continuation clone and challenger construction, proposal/norm, both final gates and final pair selection. The two continuation epochs stay in ordinary work, and the two streams are paid once across both branches. Accepting and rejecting a proposed edit both pay X; the selected width changes only later epochs/checkpoints. On refusal, the detector remains paid, both ordinary epochs and their streams still run, and the outer loop still charges the checkpoint. No proposal, norm or branch work is charged as executed after a refusal.

Before admission, the source reserves those two continuation epochs plus X, the current checkpoint at `w=max(h,h′)`, and a continuation-only tail at w. Output is reserved at the maximum of w and every earlier checkpoint width. A future edit needs a fresh replacement reservation. The extra ledger includes the current detector once, X, and a bound for future detectors. Thus the old conditional tail proof can be reused structurally only after substituting the new covering charges and matching every actual charge to the reservation. An early smaller selected checkpoint changes O and the scratch comparator, but never erases earlier work.

The initial engine violated that matching condition: it reserved `selection_pair(h,h′)` but charged the default `(48,48)`, a difference `528(96−h−h′)` (40,128 at 8→12). The bound delta calls `selection_pair(h,h′)` at the paid call, so this specific defect closes. Initial utility bookkeeping was reserved but absent from the charged ledger; the delta adds the charged endpoint-bookkeeping call and its finite guards. Its initialization also now executes the three `_data` calls promised by the cost map. These historical findings remain in the initial report; none is reported as a current absence in the bound delta.

## 3. Cap version and shape-history consequences

| Quantity | Frozen R1 | Proposed checked version |
|---|---:|---:|
| Fixed16 reference | 1,759,443,153 | 1,977,824,839 |
| Total operational cap, floor(1.15 R16) | 2,023,359,625 | 2,274,498,564 |
| Extra cap, floor(.15 R16) | 263,916,472 | 296,673,725 |

The absolute caps increase by 251,138,939 and 32,757,253 respectively. Keeping the fractions is not keeping the old absolute policy. The correction is justified by the additional checked operations, but its prospective adoption must be explicit in the amended pre-fit contract and coordinator decision. It is not a retrospective discount, a reason to remove checks, or evidence of scientific improvement.

For the repaired actual-width charge model, all six contests remain admitted in all 64 supplied acceptance histories. The same is true in an explicit counterfactual that uses the new costs but retains the old absolute caps: minimum full-reservation slack remains 61,143,826. Thus **this finite main-shape calculation finds no admission-pattern change caused by the proposed cap increase**. It does not assert invariance for other shapes, modified budgets, future costs, failures or actual numerical trajectories. The initial inconsistent-charge model and a consistently max-width-charged comparison also retain the same admissions here; their slack does not excuse the earlier under-reservation defect.

All 25 checkpoint options remain visible for each history. In the repaired model, 892 of the 1,600 correlated cost-only options meet the 1.15 inequality; these are not frequencies or empirical success rates. Deletion-only acceptance returns width5 with work 1,049,888,574 and matched scratch 688,290,516, ratio **1.525356735**. Growth-only acceptance can return the epoch-0 width8 checkpoint after spending 1,961,437,587, ratio **1.886030876** against its matched scratch. Both remain negative examples despite obeying the fixed16 cap.

The scientific criterion remains measured candidate work against fresh scratch at the candidate's returned width, aggregated exactly as the declared cohort protocol requires, together with the unchanged quality requirements. A fixed16 operational cap cannot replace that criterion. Old frozen pilot failures, original .005/1.15 routes, prior negative results and their old ledgers remain untouched. Old width/cadence/probation logic and the form of the accounting partition may be reused. Old numerical totals, margins, ratios, output-width inequalities and admission counts must be regenerated and version-labelled before they are claimed for this adapter. The scalar regeneration here supports only the reviewed formulas; it is not an updated empirical pilot.

## 4. Whole-cohort and utility envelopes

Candidate starts at eight and has at most three grow4 opportunities, so every reachable candidate/challenger and matched scratch width is at most 20. Deletions cannot enlarge it. Screened remains bounded by 48.

A screened five-epoch block uses the conservative sum below; mutually incompatible maxima are deliberately allowed together:

| Block term | Units |
|---|---:|
| Ten width-48 epoch equivalents | 470,259,200 |
| Five complete construction bounds | 599,145 |
| Width-48, k5 proposal | 15,760,030 |
| Cached ranking, all 48 eligible | 31,455,832 |
| Full fallback, all 48 eligible | 705,274,195 |
| Six final/midpoint gates | 18,751,410 |
| Full two-row screened selector | 66,205 |
| Structural sort and detector | 896 |
| **One block** | **1,242,166,913** |

Ten epoch equivalents are three ordinary epochs, first refit for up to five branches, and second refit for continuation plus one structural survivor. Five constructions cover continuation, two growth and two deletion alternatives. Six gates cover four structural midpoints plus two finals. Streams are outside the block and counted 120 times overall. A screened fit is I(8)+120U+24 blocks+25Q(48)+O(48); it does not also add another 120 training epochs.

| Conditional reservation | Units |
|---|---:|
| One screened fit | 29,898,058,047 |
| One candidate fit cap | 2,274,498,564 |
| One scratch fit at width20 | 2,446,746,411 |
| **Four of each: twelve fits** | **138,477,212,088** |
| Requested fitting ceiling | 200,000,000,000 |
| One width20 utility model | 860,182,345 |
| **Eight utility models** | **6,881,458,760** |
| Requested diagnostic ceiling | 20,000,000,000 |

The utility program has two shared streams, one continuation clone, two continuation epochs and its CE endpoint, then h physical deletions each with an immediate CE endpoint, two recovery epochs and a recovered CE endpoint. It reuses the bound fit baseline CE and performs all h units. The declared endpoint bookkeeping is included. At the main shape this is `2054384h²+1832495h+1778845`, increasing for positive h. The repaired utility entrypoint now also checks the sum of all eligible model reservations before proceeding. Complete failure-free cohorts failing feasibility still require diagnostics; partial/failed fitting does not authorize subset replacement.

The 200B/20B operation ceilings have enough room for these conditional bounds. This does not approve those ceilings or prove 300 seconds/fit, 30 minutes/batch, 1 GiB retained artifacts, or the delta's separate proposed storage revision. Journaling, hashing, serialization, exception capture, archive retention and orchestration remain separately bounded/measured resources. Failed work is not zero; the implementation's full outstanding reservation and unknown residual policy remains a prerequisite to apply these cohort bounds to failures. We did not execute projected fitting or independently accept that failure machinery.

## 5. Concrete completion requirements

1. Freeze an amended cost contract naming `R04-E03-checked-operations-v1`, the exact final cost/engine/numerical sources, all changed expressions, the numerical R16/caps, and the prospective cap policy. Obtain the coordinator's separate pre-fit adoption; current synthetic implementation permission is not real-data permission. Preserve all older versions and negative evidence.
2. Align `RESOURCE_BOUNDS.md` with the repaired operation map: its utility paragraph still claims an additional initial selected-state numerical clone, while the actual engine and cost formula use a journal load plus one continuation clone. If a new numerical clone is intended instead, add and charge it and regenerate the bound. Under the currently inspected program, the correct amendment is to remove the extra-clone claim.
3. Refresh the final numerical-source review binding. The detailed OPERATION_MAP scan table labels the old numerical hash as reviewed; the captured numerical delta adds partial-copy/fallback preservation. Its normal-path scan arithmetic remains the same on inspection, but the final manifest must bind the actual implementation and its bounded delta review rather than treating the old hash as current acceptance. Regenerate any owner forecasts under that final version and compare to this independent record.
4. Complete the separately owned numerical state/fault, whole-stage reservation/enforcement, timing and storage reviews before any fit. This review closes no such acceptance gate. If later source changes touch a charged primitive, call multiplicity, schedule, cap, output policy or utility branch, perform one bounded final-delta recheck instead of extending this moving-source review indefinitely.

These are actionable source/version corrections, not a request for another model, seed, threshold or diagnostic search. The source-model result is saved for coordinator pickup without an outbound retry. Research and full-formal gates remain **not_met**. New conditional arithmetic obligations are listed in `FORMAL_SOURCE_DELTA_v1.md`; no kernel proof is claimed.

Final hash-only observation found later changes in OPERATION_MAP, RESOURCE_BOUNDS, engine, durability and its tests; costs and numerics still matched the reviewed delta at that observation. `FINAL_LIVE_HASH_OBSERVATION.json` preserves those identities. The later changed bytes were not inspected for acceptance. In particular, the resource-document correction above describes the bound delta, not a claim that later live prose still contains it. The final owner freeze needs one bounded check of those relevant changes; this review stops at its explicitly bound sources.
