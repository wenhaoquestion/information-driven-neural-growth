# Final bounded prose review — R04-E03-COST-T01

**PASS for the three exact versions below.** The numerical formulas, cohort totals, hypothetical-history qualifications and initial-versus-repaired source distinctions agree with the independent source report, bound delta_01 and root's saved scalar receipt. No mathematical correction is required. This is a source/prose review, not approval of a numerical implementation, fault handling, timing, storage or real-data fitting.

CONTROL was active in round04, updated2026-10-13T07:24:57.799200+00:00, with no STOP override when this review began. I read the three prose files, the saved receipt and relevant already-bound operation-map text, and manually checked the algebra. There was no new live-source pickup, import, helper/test execution, scalar rerun, numerical learner, array/model/data access or owner diagnostic run. Only this review file was written.

## Bound documents

All paths in this section are relative to `theory_line_20261011/round4/adapter_cost_review/`.

| Reviewed file | SHA256 |
|---|---|
| `COST_DISPOSITION_v1.md` | `910ab896f185a2cb16a2a26dda76bf4f68204e3f47b8eb851c42874eea4af131` |
| `FORMAL_SOURCE_DELTA_v1.md` | `3db49f77656ab10bcc9cdcfb5612cd1f19dc1a63e2adfcae947f26a1469db64a` |
| `DECISION_ZH_v1.md` | `f3c229ed1213f0fc8a98378ff338b532b0b4573fa3671f45388d2a472bf5367c` |

Comparison evidence: `COST_MAPPING_REVIEW.md`, SHA256 `20d3c4b855de6d23a33e6676acf75530dbd7397397da05697ec352413231d797`; `attempt_001/RECEIPT.json`, SHA256 `14b2bbbf8d678dfb084b3e00fd3c11cca60d39f0eb01be34a8bb986b9169d4fa`; and `DELTA_01_BINDING.json`, SHA256 `16045c6c23af81240dd1444e369bb65263ad88873029756e8bbb2dc967f3dd51`. The source report records the exact initial/delta cost, engine, numerical and operation-map hashes. This prose pass does not expand that source boundary.

## Manual arithmetic checks

The batch partition24·128+30=3102, epoch expression `963036h+800192`, fixed expression `117230393h+102138551`, and displayed category deltas agree with the prior independent expansion. Multiplying fixed16 by the unchanged fractions and flooring gives2,274,498,564 and296,673,725. Their increases over the old absolute caps are251,138,939 and32,757,253. The documents correctly distinguish keeping fractions from retaining the old numeric admission policy.

The screened block terms sum to1,242,166,913. Adding initialization,120 streams,24 such blocks,25 checkpoints and selected output yields29,898,058,047. This does not double-count an additional120 training epochs. Four screened bounds plus four candidate caps plus four width20 scratch bounds give138,477,212,088. The utility polynomial `2054384h²+1832495h+1778845` gives860,182,345 at h=20 and6,881,458,760 for eight models. The single continuation clone and full16h+64 bookkeeping allowance agree with the repaired call structure. Both cohort bounds are below the proposed200B/20B arithmetic ceilings; the prose does not treat this as resource adoption or runtime/storage proof.

For the selected-width ceiling, write

`S(h)=117230393h+102138551`, `O(h)=64851h+151949`.

For positive integer h, S(h)>0. Thus

`100(T+64851h+151949) <= 115(117230393h+102138551)`

is equivalent to

`100T−(115·102138551−100·151949) <= (115·117230393−100·64851)h`.

The constant difference is `11745933365−15194900=11730738465`; the positive width coefficient is `13481495195−6485100=13475010095`. Dividing by this positive coefficient and using integer h proves exactly

`h >= ceil((100T−11730738465)/13475010095)`.

The sign and both coefficients in `FORMAL_SOURCE_DELTA_v1.md:31–39` are correct. No extra assumption about a positive numerator is needed; h remains restricted to its permitted positive-integer domain. This is a fixed-path cost condition, not a checkpoint-selection rule or replacement for the cohort ratio of means.

## Evidence and interpretation checks

The receipt records8,130 successful checks, one scalar compute thread, no NumPy/learner import, and0.377439 seconds of measured scalar work. The prose accurately attributes this to root's independent scalar run. My review did not rerun it.

The receipt's corrected-charge and new-cost/old-absolute-cap scenario sections both show64 supplied histories with all six opportunities admitted. The old-cap minimum full-reservation slack is61,143,826. This supports the narrow statement that the cap increase does not change admission patterns in that finite accounting family. It does not excuse the original inconsistent reservation, establish numerical reachability, or imply invariance under other shapes/cost versions/failures.

The892/1,600 cost-only option count, deletion-only work1,049,888,574 against scratch688,290,516, and growth-only initial-checkpoint work1,961,437,587 match the receipt. The rounded ratios1.525356735 and1.886030876 match its stored values. The prose repeatedly identifies these as correlated hypothetical choices, not frequencies, quality estimates or empirical success rates. It also keeps the operation cap separate from returned-width scratch comparison and unchanged quality thresholds. Any reference to regenerating numerical “margins” in `COST_DISPOSITION_v1.md:69` is an accounting/budget-slack statement in that context; it does not authorize changing the explicitly preserved scientific thresholds.

`FORMAL_SOURCE_DELTA_v1.md` states the macro-cost, branch-cardinality, complete-tail and no-retry hypotheses and labels kernel work pending. It does not elevate scan metadata allowances or inherited SVD/Adam proxy conventions into verified hardware-operation counts. Its arithmetic obligations are versioned refinements of the existing source inventory, not new empirical or unit-usefulness claims.

## Current obligations remain correctly scoped

The three repaired initial findings are closed only at the bound delta engine `eeb8f6bbf12fed0ad58042699f98b7ebde9e174126d67d6ac4b2b1baaf9904ee`: actual-width selector charging, all three initialization input checks, and charged/validated utility bookkeeping. The documents do not report their original absence as a current delta defect.

The unchanged resource document still contains the extra initial numerical-clone sentence, while the delta operation map says the selected-state load is journal I/O. The delta operation map's detailed scan table still labels the old numerical source hash `6d50b72a…` as reviewed; the actual bound numerical delta is `1842400e…`. The final document/source-binding refresh requirements therefore have concrete support at this bound version. No conclusion is made about a later owner correction that has not been separately bound.

A prospective amended cost contract, explicit cap adoption, exact final source freeze and separately owned numerical/failure/runtime/storage checks remain prerequisites. The reviewed prose states those boundaries without requesting a new scientific strategy, altered seed, changed threshold or additional empirical search. Later source changes receive a bounded final-delta review; they are not automatically covered by this pass.

Before final binding, root appended scope paragraphs to the disposition and Chinese decision after a separate hash-only observation of later live changes. I read those appended paragraphs and rebound the two document hashes above; the formal-source delta is unchanged. The added prose expressly limits all open clone/source-binding findings to the inspected snapshot/delta and does not claim they persist in newer live files. It leaves acceptance of later changed engine/durability/document bytes to one final bounded comparison. That qualification is appropriate and does not change the arithmetic pass. I did not inspect those later live files or repeat their hash observation.
