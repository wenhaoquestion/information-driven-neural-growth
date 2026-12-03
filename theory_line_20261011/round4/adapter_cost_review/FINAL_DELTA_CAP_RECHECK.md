# R04-E03-COST-T01: bounded delta cap recheck

**The selector-reservation and utility-bookkeeping defects are closed in the bound delta.** The initialization-check mapping is also repaired. Conditional arithmetic and cohort envelopes are acceptable within the stated operation map; final contract/cap-policy acceptance, current-source binding and a remaining resource-document correction are still required before the cost package is frozen for future fitting. This is not state, durability, storage, runtime or fitting clearance.

The original `CAP_RESERVATION_REVIEW.md` (`b8d28a2e97c86a879f2bf79fb68240531221cdd0fd8ce5c05665ae4c2ba06b81`) remains unchanged and describes the initial snapshot. It must not be cited as evidence that its repaired callsite defects remain present in this delta.

## Bound sources and evidence

The single bounded pickup is `DELTA_01_BINDING.json`, SHA-256 `16045c6c23af81240dd1444e369bb65263ad88873029756e8bbb2dc967f3dd51`. All eight changed-file hashes match the copied delta. No additional live-source inspection was performed.

| Relevant source | SHA-256 |
|---|---|
| `delta_01/engine.py` | `eeb8f6bbf12fed0ad58042699f98b7ebde9e174126d67d6ac4b2b1baaf9904ee` |
| `delta_01/costs.py` | `9d9937ad65040445759157437625d884444642223420253ca3df269ecae342b3` |
| `delta_01/OPERATION_MAP.md` | `21ff87718d257fb0328cd7a137cfe1359ecd2538d92c1ef77f6fa3c6e10b0123` |
| `delta_01/numerics.py` | `1842400e32cb01fd341d08b8682bd57125fb148bd34c6df101b672f032c12512` |
| Unchanged `snapshot/RESOURCE_BOUNDS.md` | `9e413fe579a025ce9fc9a84b867f50f87cd3c04604633cf9ccf8dd17fa75cc03` |
| Root's `attempt_001/RECEIPT.json` | `14b2bbbf8d678dfb084b3e00fd3c11cca60d39f0eb01be34a8bb986b9169d4fa` |

I read the bound source diffs and existing receipt. Root owns the sole scalar run; none of its checks, helpers, imports or simulations were rerun by this reviewer. The receipt binds initial cost source `5c6949a696ee4a3e938d5b85d5429d82f621ab6f7958e0797d042062bb09ece1`. The bounded cost diff changes only period validation and adds `storage_bounds`; all fitting/utility arithmetic used by the receipt is unchanged. The delta engine's actual-width correction matches the receipt's explicitly modeled corrected-call scenario. This explains the evidence bridge without pretending that the receipt executed the numerical engine.

## Closed findings

- **Original R1, selector price:** `delta_01/engine.py:228` now charges `selection_pair(h,hp)`. It agrees with `contest_extra(h,hp,kind)` used in admission (`194–199`) and `extra_used` (`233`). The formerly omitted max-width surcharge is gone. The full-tail/extra-budget decomposition no longer has that source mismatch.
- **Original R2, utility bookkeeping:** endpoint deltas, finite checks and records are constructed by `bookkeeping` (`460–469`) and charged through `endpoint_bookkeeping` (`470`). The per-model `work` accumulator includes the call before being placed in the final record. The same `utility_bookkeeping(h)` is already in the reservation. This closes the declared-payment omission.
- **Original R3, initialization:** `_run.initialize` now invokes `num._data` on fit, gate and development splits (`309–313`), matching the initialization allowance/comment. That particular map discrepancy is closed.
- **Utility-stage reservation:** `run_utilities` now sums the full enrolled candidate/scratch utility budgets and checks funds before any model is launched (`395–408`). It no longer relies only on a sequential per-model affordability check. The eligibility of complete failure-free cohorts is independent of feasibility outcomes. This is a source-level cap observation, not a separate durability acceptance.

The engine also passes actual survivor widths to screened selection. The width48 screened envelope remains conservative and still reserves cache plus complete fallback. The cost class now explicitly requires checkpoint period5. Neither change licenses a different scientific schedule.

## Existing scalar receipt and its limits

The root receipt reports8130 checks in0.377439 seconds, one thread, zero learner/NumPy/model/data access. It evaluates four distinct accounting cases,64 hypothetical acceptance histories each: corrected actual-width charges, initial snapshot charges, consistently reserved max-width charges, and corrected charges with the old absolute caps. Every case admits all384 potential events, has892/1600 checkpoint options passing the cost-only comparison, and has no cap violation. The initial snapshot case nevertheless has up to255024 unrecorded extra units, so its lack of an observed projection breach did not make the source mismatch valid.

Under the corrected updated accounting, fixed16 is1,977,824,839, total cap2,274,498,564 and extra cap296,673,725. The old fixed16 was1,759,443,153. These are changed absolute charges under additional common checked-operation costs, with unchanged1.15/.15 fractions. A counterfactual using the **old absolute caps with new costs** still admits every projected event; its minimum full-reservation slack is61,143,826. Thus enlarging the absolute caps was not needed to rescue admission in these64 shape histories. That observation does not choose the policy on the coordinator's behalf, prove a future trajectory feasible, or replace explicit acceptance of the amended budget convention.

The receipt supplies separate updated evidence for the892/1600 count; equality with the old count is not a general invariance theorem or an empirical success rate. Corrected ratios range approximately0.772499–1.886031, so the selected-width scientific cost test still fails for some checkpoint choices despite all events fitting the operational budget. No quality or learned-path conclusion follows.

The bound main-shape request is138,477,212,088 fitting/selection units for twelve fits and6,881,458,760 diagnostic units for eight models, below the proposed200B and20B proxy ceilings. These totals rely on the unchanged shape/operation assumptions: four screened fits with width48 and cache plus full fallback, four capped candidate fits, four scratch fits at candidate-returned width≤20, and all-unit diagnostics for four candidate plus four scratch models≤20. They include the now-paid bookkeeping but no extra initial numerical clone. They are conditional source/proxy bounds, not executed training expenditures or a guarantee about full runtime/storage.

## Remaining current obligations

1. **Correct the unchanged resource prose.** `RESOURCE_BOUNDS.md:23` still says there is both an initial selected-state clone and a common continuation clone. Current engine and corrected operation map use a canonical selected-state load as journal I/O and only the common continuation numerical clone. Remove that stale extra-clone statement so the explanatory branch count agrees with the actual formula. No additional numerical clone or altered utility endpoint is required by this correction.
2. **Freeze the explicit amended cost contract and cap policy.** Bind the checked formulas, current source/caller mapping, revised absolute fixed16 caps and unchanged scientific returned-width ratio under an accepted version before fitting. Keep historical costs and original contracts immutable. The scalar old-cap stress result supports a transparent policy decision; it does not silently authorize the larger caps or change .005/1.15 scientific criteria.
3. **Complete the current numerical-source binding.** The operation map's detailed scan review still cites numerical source `6d50b72a…`, while the bound delta is `1842400e…`. Final source-map acceptance must name the current implementation and explicitly account for the scope of its partial-copy/failure-capture changes. This is a version-binding obligation, not a newly established arithmetic defect. Durable storage, failure-capture validity and instrumentation accounting belong to their separate reviewers; this addendum does not duplicate or certify them.

The new `storage_bounds` method is expressly conditional and outside this cap review's acceptance. Neither the corrected proxy envelope nor the scalar receipt grants the proposed storage increase, establishes the original1GiB requirement, certifies deadlines, or authorizes real-data fitting. Those pre-fit conditions remain open independently of the closed source defects above.

## Review resources

CONTROL was active and STOP absent before each new source batch. Work was limited to copied source/receipt text, hashes and manual interpretation. No scalar/learner/numerical script, test, simulation, NumPy import, model/array/raw/test read or new paid resource occurred. Only this addendum was written; original reports, snapshots and owner files remain unchanged. Reading/hash/authoring overhead was not exhaustively timed; it is not assumed zero and is not a training-proxy measurement.
