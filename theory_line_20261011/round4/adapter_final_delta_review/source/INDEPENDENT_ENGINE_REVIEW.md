# R04-E03 independent engine source review

**Disposition: no remaining actionable blocker found in this bounded static review.** The two identified implementation findings are corrected in the exact engine version below. This receipt is a source review, not a numerical test execution or rollout clearance.

Reviewed sources (SHA256):

- `engine.py`: `dec7e732a149ae27d44e32c13d2f857c1427b4786b054c532a11ee0a369ccc6b`
- `tests/test_engine.py`: `18f77ffc0dd2e390875c3cfffd1d748d14796c39cad0526fa40849f7a7dc6f3c`

The reviewer owns the numerical primitives; the root owns the engine and integration tests. This is an independent review of the root-owned orchestration, not a claim of independent implementation of the entire adapter.

## Findings and verified corrections

1. **Enrolled fixture identity.** Previously a journal created for fixture A could receive a complete cohort on fixture B because fit receipts were compared only with each other. `Fitter.__init__` now checks `data.specification() == journal.config['fixture']` before starting model work (`engine.py:89–90`). `run_utilities` enforces the same equality before loading the cohort (`engine.py:399–401`) and retains its per-fit identity check (`engine.py:408–411`).
2. **Matched-scratch dependency before fitting.** Previously any allowed scratch width could consume a full run, with mismatch discovered only at cohort certification. `Fitter.__init__` now loads the same seed's completed candidate receipt and checks its failure-free status and selected width before scratch fitting (`engine.py:93–96`). The later complete-cohort width check remains (`engine.py:374–379`).

The final source also reconciles local fitting work against the durable receipt total before producing a terminal success payload (`engine.py:342–343`). A mismatch raises and follows the existing outer stage-failure path; it is not silently replaced by either ledger.

## Other reviewed behavior

The source retains all120 epochs, checkpoints0/5/.../120, strict improvement for earliest CE ties, and restoration of the complete selected state. The candidate uses six pre-refit opportunities, metadata/budget admission before norms or proposals, common absolute two-epoch branch streams, and complete ordinary training after refusal. Its reservation retains the mandatory tail and the largest possible selected checkpoint's output cost. The screened control retains one structural survivor plus continuation, the structural midpoint query, charged cached ranking and actual physical-deletion fallback. The removed continuation midpoint is not used for selection.

Cohort certification requires every enrolled seed's three failure-free arms. Utilities cover every selected candidate and matched-scratch unit, including cohorts whose feasibility flag is false. They use immediate physical deletion, a common unchanged continuation, and exactly the absolute recovery epochs120/121 from the selected complete optimizer state. Complete utility reservation precedes execution; failed/incomplete cohorts do not authorize a subset or replacement. Global durable guards and stage failure handling remain in the call path.

The test source includes a forced six-refusal full120-epoch cohort, complete utility coverage, an admitted-event/checkpoint-tie fixture, and failure/fixture/rollout boundary checks. Numerical unit and integration executions and their receipts are root-owned; this review did not run or rerun them. It does not independently certify the full durable serializer, every declared cost bound, or future wall-time/storage feasibility.

CONTROL was active round04 and STOP absent at save. The final source/control read-and-hash check took 0.000476583 seconds; earlier inspection, reasoning and orchestration overhead was not timed and is unknown. Only this new review file was written. No runtime source was edited, no model or data was loaded, and no real-data, held-out-test, quality, whole-project or Lean-verification claim is made.
