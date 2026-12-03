# HB07 moving-source adapter preflight

**Three concrete gaps were identified in the initial snapshot; follow-up edits for all three landed during this moving-source inspection. A final bounded delta review is required, not another implementation task.**

The primary engine snapshot is `adapter/engine.py`, SHA256 **26b8fb1e116539827f8b89aa760ff11754c10eb7a2b31c71c348f061cde686e7**. Exact hashes for the other eight inspected source/test/map files, line anchors and limitations are in `HB07_ADAPTER_PREFLIGHT.json`.

## 1. Whole-stage failure protection exists in the journal but is not connected to the engine

`durability.py:550–635` now provides `begin_stage`, `finish_stage` and `fail_stage`, including an open-stage restart blocker and retained exception state. The inspected `engine.py` AST calls none of them. `Fitter.run` begins initialization directly, and `run_utilities` likewise performs independent numerical calls without a surrounding stage. `certify_complete_cohort` at line323 validates only the caller-supplied complete fit names.

Consequently an interruption **between two successfully closed numerical calls** leaves neither an open numerical intent nor an enrolled incomplete fit/utility stage. Reopening the journal can accept work for another fit; certification can omit the interrupted fit by supplying only another complete three-arm subset. No corrupt receipt or missing numerical call is needed. A STOP raised by the engine's between-call `journal.guard()` also has no outer engine exception handler invoking `fail_stage`.

Wire each actual fit and utility entrypoint to stage enrollment before its first numerical operation, close only after its durable terminal receipt, and latch outer exceptions through `fail_stage`. Bind the intended cohort roster before fitting and certify that roster, rather than an arbitrary supplied subset. A synthetic cohort can have a small predeclared roster; this does not require running the real four-seed cohort. This is a current integration gap, not a criticism of the newly implemented journal APIs themselves.

## 2. Actual fixture identity is not matched to the journal configuration

`make_journal` at lines28–37 binds `data.specification()` and the algorithm configuration into the journal identity. `Fitter.__init__` at lines77–85 verifies that its argument is an allowed synthetic fixture and that the journal passes its own guard, but never compares the supplied data/configuration with that enrolled identity.

Two different valid generated fixtures A and B therefore permit an A-enrolled journal with B used for numerical fitting. The durable intent's configuration then identifies A while the fit's terminal payload identifies B. This discrepancy does not require real data, a forged fixture or tampering with saved receipts. Require exact task/algorithm/fixture equality before stage enrollment and numerical work, and bind the fit request/roster to that identity. Apply the same enrolled-fixture check to utility entrypoints; their current comparison to individual fit payloads alone does not repair the original enrollment mismatch.

## 3. Charged pair selection and reserved contest work use different widths

`engine.py:214` pays `self.cost.selection_pair()` without widths. In `costs.py:184–192`, omitted widths both default to48. But `contest_extra` at lines249–259 reserves `selection_pair(h,hp)`, and the engine increments `extra_used` by that smaller width-specific total.

Thus both the full-tail reservation and extra-contest ledger can understate the actually paid selector charge. For the principal shape d36/c6, `A(h)=528h+354`; at parent width8/challenger width12 the discrepancy is `2A(48)−A(8)−A(12)=40,128` units. This is direct source algebra, not a new diagnostic or trained example. A later per-call total-cap check does not repair the earlier extra-budget reservation or guarantee the mandatory tail remains affordable.

Pass the actual widths to the paid selector call, or explicitly use the same conservative charge in reservation, actual charge and extra accumulation. Do not treat default arguments as zero-cost bookkeeping.

## Limited positive findings and cost-amendment boundary

The normal synthetic fixture factory enforces tiny generated shapes and excludes the reserved development seeds; `run_real_data` unconditionally raises. This is an API restriction, not a claim of tamperproof Python isolation. Source inspection of physical p/m/v/age edits, preserved output bias/IDs, global clipping and coordinate-age Adam found no specific finite-transition divergence. Numerical equivalence and complete state fidelity remain untested by this review.

The journal has concrete synchronized intents, source/config/state bindings, receipt chains, conservative residual accounting, partial-state preservation, duplicate-call blocking and new stage APIs. These positive source features do not close the engine integration issues above. No completed synthetic receipt was present in the inspected package; test files alone are not passing evidence.

New finite/intermediate/state checks must be charged. `OPERATION_MAP.md` expressly proposes computing R16 caps from the amended `Costs.fixed(16)`, and `engine.py:94–95` does so. The fractions remain1.15/.15, but the numerical operational caps are not thereby the unchanged R1 caps. Before any real-data use, bind the cost amendment and its cap policy separately; preserve the original R1 numbers and disclose any resulting admission-policy change. This is a version/approval boundary, not permission to omit checks or reuse old hypothetical trajectory claims. The coordinator is assigning a separate narrow cost-map review; I did not duplicate it.

The owner may already be resolving these issues in its active turn. Recheck the final relevant byte delta and integration receipts once published; do not dispatch duplicate work or treat this moving snapshot as final acceptance.

## Moving-source pickup before return

The final captured engine is SHA256 **eeb8f6bbf12fed0ad58042699f98b7ebde9e174126d67d6ac4b2b1baaf9904ee**. Its source now pays `selection_pair(h,hp)`, resolving the specific cost-call mismatch. Its AST also contains stage begin/finish/fail calls in the fit/cohort and per-model utility paths, and it now references `journal.config`. These follow-up edits supersede the initial absence findings; **do not report the earlier missing wrappers/config reference as current defects**.

The owner was still editing while the final read returned. Presence of these changes alone is not a complete semantic or runtime check: final stage completion, exact enrolled-fixture matching and failure boundaries need a bounded review of the frozen delta. This preflight neither asserts a remaining absence nor accepts the evolving implementation. Original source-backed findings and both snapshot hashes are retained for traceability; no diagnostic/learner was run, and no extra work was dispatched.
