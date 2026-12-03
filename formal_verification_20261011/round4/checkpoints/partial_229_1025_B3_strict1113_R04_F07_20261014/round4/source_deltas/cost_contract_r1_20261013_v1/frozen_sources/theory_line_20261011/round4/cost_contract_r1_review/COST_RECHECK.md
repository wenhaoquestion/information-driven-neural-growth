# R04-E02-R1-THEORY-01: narrow independent cost recheck

**PASS within the specified caller domain.** The R1 paired-statistic interface and all-computed-row norm validation fit the retained v1 declared-proxy allowances. No cost coefficient, reservation, cap or simulator rerun is required by these two source changes alone. This is not validation of a numerical adapter, the complete legacy selector's detailed operation count, or permission to train. Root owns the separate scalar regression and final disposition.

CONTROL was active in round04 at the opening check, timestamp2026-10-13T06:40:48.134413+00:00, and neither STOP nor STOP.json existed. This review used source reading, manual algebra, byte hashes and AST/diff comparison only. It did not import or execute either contract, run a simulator/regression, invoke NumPy/learners, load model/data arrays, or access test predictions. This is the only file written by this review; it is below1MiB. Source/hash/write/orchestration overhead is unmetered and is not claimed to be zero or included in fitting proxy units.

## 1. Exact source binding

All22 R1 manifest members, all30 immutable v1 members and all7 R1 source bindings matched their recorded SHA256 values. The supplied patch exactly equals the text diff between frozen v1 and R1 `contract.py`. AST comparison found only `choose_challenger` and `accept_challenger` changed; the other23 top-level function/class definitions, including all costs, reservations, the ledger and simulator, are unchanged. This is byte/source verification, not a rerun of the stored regression receipts.

Paths below are relative to `experiment_line_20261011/round4/cost_contract/` unless otherwise stated.

| Artifact | SHA256 |
|---|---|
| `revisions/r1/MANIFEST_R1.json` | `8e3e0c5986c86b34057b8ea96b118d2f48561f4193c952dcaadb0dea1c307137` |
| `revisions/r1/COST_DETERMINATION_R1.md` | `fa598b670e06cad251fc269119d9d3b8c5908cc831f800290990f1efb3270757` |
| `revisions/r1/CALLER_CONTRACT_R1.md` | `e41062336bb2539846a58bdcb0e74bd2db74d1d616510aef661aeea4961c5bf1` |
| `revisions/r1/SOURCE_DIFF.patch` | `14fbe67af6cee484b61b46c5ec3d1382abf0c4cb5f25e8f1297c8db074a0fc88` |
| `revisions/r1/contract.py` | `f7c2687f3e654da590f0eece6ce66de07773280b586ca66005aae6f48954954f` |
| `revisions/r1/SOURCE_BINDINGS_R1.json` | `df76ad238d1df86ebef51d878516a42f954652a8155986c3deb5bbdc8266801e` |
| `revisions/r1/DEVELOPMENT_PROTOCOL_ADDENDUM_R1.md` | `a20f8c51560aee3e6c308c33f4344df7044d286bdd5ef1007ceb14fb23053964` |
| `MANIFEST_v1.json` | `02639ca4852720b4172b2f9b16d1e8becdb8466d568cf6d2153f2b7b149e1cc7` |
| `contract.py` | `d178f0c6130414cc4de4f6b9688db17d0b9130e26f13b4780d0d072e62079144` |
| `CONTRACT_v1.md` | `cfcf794ec6532241622e1be418bcfd96b1d4bb96aa4481496953ea0e9dac13b6` |

The directly read inherited sources are project-relative `experiment_line_20261011/round2/code/controller.py`, SHA256 `d84189630bfe0f88a9a330262f14d4ecb9bc04f3a54c91d06fb53dad14fe29fe`, lines125–135; and `experiment_line_20261011/round4/code/kernel.py`, SHA256 `221ae546ba0f37c8de8aaf722ddf56479712d348d7cbd4c86f7a7c983969806b`, lines117–120. The former defines the paired calculation and the separate CE score; the latter defines the retained per-row selection proxy.

## 2. Paired caller arithmetic and envelope

The domain is one continuation plus one challenger, matching ordered one-dimensional float64 gate loss vectors, configured G=662 (and G>=2), valid fixed kind `grow` or `delete`, and valid widths. The caller preserves the inherited subtraction, `gain.mean()`, and independent `gain.std(ddof=1)/sqrt(G)` reduction semantics. In particular, the mean inside std is separately counted. Arithmetic accounting is not permission to implement std using a hand-expanded alternative or reuse a previously computed paired mean.

Using the declared arithmetic proxy of G−1 additions per length-G sum, the paired arithmetic is:

`G subtraction + G mean + G std-mean + G centering + G squaring + (G−1) square-sum + 5 scalar operations = 6G+4`.

The five final scalar operations are forming the ddof denominator, variance division, its square root, sqrt(G), and SE division. Therefore no second mean pass, ddof operation or square root is silently removed.

Adding the cost determination's complete caller mapping gives

`(6G+4)+(2G+1)+9+2+5+4+5+5 = 8G+35`.

In order, these additions cover the optional derived-gain finite scan/reduction/failure branch; four scalar finite validations; SE nonnegativity; kind/eligibility/rejection; both penalized scores; their finite validation; and the final lexicographic comparison. The five-comparison allowance is sufficient for three-component tuple comparison: equality and less-than checks can be bounded by five primitive comparisons. These are the document's declared macro-operation conventions for checks/branches, not literal Python bytecodes, all NumPy internal validation work, or hardware FLOPs.

The two independent CE means are the same outputs already paid by the two final gates' G+1 allowances (`contract.py:59–60`); their separate mathematical role does not require repeating those reductions. Recomputing them in an adapter would need an explicit mapping, rather than claiming them free. For the specified caller no continuation self-difference, self-mean or self-SE is required: continuation is unconditionally eligible.

The retained charge is `2(6G+14)+3=12G+31`. Its surplus over the mapped caller envelope is `4G−4`, positive on G>=2. At G=662 the paired arithmetic is3976, the mapped caller envelope5331, the retained charge7975, and the surplus2644. R1 correctly retains all7975 units, with no refund or smaller reserve. Its justification is the full two-candidate envelope, not an unsupported assertion that the old `+14` had unused validation slots.

**Scope limitation:** the complete old `select_candidate` loop computes paired statistics even for continuation and separately repeats each row's CE mean. The5331 bound does not certify a call to that entire routine. A later adapter must implement the specified single-challenger caller, or separately account for whatever additional reductions/checks it actually executes. This review does not certify the coarse legacy proxy as a complete detailed count for an arbitrary controller.

## 3. All-h norm mapping

For an admitted legal deletion, h is positive and1<=e<=h rows are eligible. Before either refit branch, the caller computes all h rows as float64 `(V*V).sum(axis=1)`, then validates every computed norm before filtering. The mapping is:

`hC squares + h(C−1) sums + 4h validation/reduction/branch work + 3(e−1) minimum comparisons`

`= 2hC+3h+3e−3 <= 2hC+6h−3`.

The4h term is h finite tests, h nonnegative tests, h conjunctions, and h−1 Boolean reductions plus one failure branch. Three primitive comparisons per competing two-component `(norm2,stable_ID)` key suffice. No square root or sort is involved. This fits the unchanged `2hC+6h+8+A(h)`; the full+8 and separate state check A(h) are retained. Finite V alone does not justify omitting the norm overflow check.

The metadata legality/eligibility scan remains in `T(h)=512+6h`. R1 still performs metadata-only admission before norms. For example, the pre-admission `any` and post-admission eligibility comprehension each need at most h subtractions and h comparisons, with the short-circuit reduction also linear; they can be mapped within the6h term under the same proxy convention, with fixed overhead in512. The future adapter must not introduce unpriced repeated scans or sorting. If metadata makes deletion illegal, or the budget refuses it, it must not compute norms or call this post-admission chooser.

The earlier eligible-only validation has been expanded to the declared all-computed-row domain. At the frozen default deletion clocks8,16,24, the latest preceding birth clocks4,12,20 are already at least four ticks old, exceeding two-tick probation. Thus every retained default-path unit is eligible at those slots; the source change still matters for the general scalar interface and invalid-input handling. Its accounting was already based on all h rows, so no coefficient increase follows.

## 4. Remaining boundary and disposition

R1's helper checks four finite statistics and nonnegative SE, consumes the supplied paired gain for eligibility, and retains independent CE means for scores. The caller pins ordered vectors, dtype and runtime reduction semantics. Score finiteness remains a caller/adapter obligation already present in v1; the helper does not itself add that check. Its price is explicitly inside the mapped envelope. The optional gain scan is priced but is not newly mandated by this determination. Shape/metadata validation and actual operation-to-charge mapping must be reviewed when the numerical adapter exists.

No numerical controls were changed in this source revision. The old screened controller retains its own decision-bearing structural midpoints and cached-ranking/fallback obligations. R1 does not authorize transferring the single-challenger self-statistic omission into that controller, claiming a common-control saving, or applying the5331 bound to it. All v1 symmetric common-check and shared-forward obligations remain pending adapter validation.

The utility addendum requires already specified diagnostics for every complete failure-free cohort, including feasibility failures. Those diagnostics remain separately reserved and charged; the clarification grants no fitting-proxy credit and does not fit them into7975. Partial/failed cohorts, STOP and unresolved intents still block automatic execution.

The scalar simulator is structurally unchanged and consumes supplied acceptance flags, not this numerical gate helper. Since all source-derived cost formulas and reservations are identical, there is no need to rerun its64 histories solely for R1. This observation says nothing about the realized acceptance history or quality of a future numerical trajectory. The source correction and separately owned regression cannot establish662-row binary equivalence, model reachability or historical pilot error.

**Narrow conclusion:** preserve the v1 selection and deletion charges, cost delta0. No additional cost revision is requested. Continue only through the separately assigned adapter/source-mapping and failure-test review boundary; no adapter execution or training is authorized by this recheck.
