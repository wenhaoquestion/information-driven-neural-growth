# R04-E02-R1-THEORY-01 source correction disposition

**PASS for the exact R1 source correction.** The paired-selector objection R1 and the computed-norm / complete-cohort diagnostic clarifications are closed for the reviewed composition of the original v1 package and this R1 delta. No further source revision is requested within this narrow recheck. The original v1 helper by itself remains unrepaired; its prior disposition and all frozen packages are preserved.

Request: R04-E02-R1-M001, under R04-E02-R1 / HB05-C-E01. The source package is `experiment_line_20261011/round4/cost_contract/revisions/r1/`. Its manifest SHA256 is `8e3e0c5986c86b34057b8ea96b118d2f48561f4193c952dcaadb0dea1c307137`; the unchanged original manifest is `02639ca4852720b4172b2f9b16d1e8becdb8466d568cf6d2153f2b7b149e1cc7`. All 22 revised and 30 original manifest members matched. Exact file bindings are in `INTERFACE_R1.json` and this review's manifest.

## Findings closed

| Finding | Evidence and disposition |
|---|---|
| Paired floating selection | `accept_challenger` now receives finite paired mean gain and paired SE separately from both CE means. Growth retains strict `gain > .002 + .5*SE`; deletion retains inclusive `-gain <= .002`. CE score, width and continuation-order ties are unchanged. The caller contract preserves ordered float64 elementwise subtraction, `gain.mean()` and the independent `gain.std(ddof=1)/sqrt(n)` reduction, with an eventual runtime binding. **Closed at source-contract level.** |
| Computed norm domain | For an admitted deletion, the caller computes all current pre-refit outgoing-row squared norms; the helper validates every computed norm before eligibility filtering. Stable-ID ties remain deterministic. Metadata/budget skips compute no norms. **Clarification accepted.** |
| Complete-cohort utility diagnostics | Every complete failure-free 12-fit cohort receives the fixed all-unit immediate-deletion and paired two-epoch recovery diagnostics, including failures of quality, cost, size or edit-use feasibility. Failed/partial fitting does not automatically trigger diagnostics or replacement fitting. STOP, unresolved intents and resource guards still take precedence; interrupted diagnostics remain charged and marked incomplete. **Clarification accepted.** |

The synthetic two-scalar witness is retained: paired mean `.008`, paired SE `.012000000000000004`, and threshold `.008000000000000002` reject growth in R1; v1's separately rounded mean difference `.008000000000000007` accepted it. The independent root check confirms v1 accept / R1 reject. This is an interface regression, not a reachable model construction, a 662-row gate reconstruction, evidence of a historical pilot error, or an error-frequency estimate.

The complete-source diff changes only the module docstring and the two helpers `choose_challenger` and `accept_challenger`. Constants, cost expressions and simulator logic are unchanged. All default retained units already satisfy probation at deletion clocks 8/16/24; the broader invalid-norm domain therefore does not establish a changed valid default heuristic.

## Cost decision and independent evidence

The declared selection charge remains `12G+31 = 7975` at G=662. The specifically mapped single-challenger caller, including the separately counted mean inside std and the documented scalar checks, is bounded by `8G+35 = 5331`. Its surplus is `4G−4 = 2644`. Existing final-gate CE means must be reused; repeated reductions need their own accounting. This bound does not certify the full legacy selector with continuation self-statistics and repeated CE reductions, arbitrary wrapper checks, or a different reduction implementation. No reference-control saving is authorized.

All-h norm work and validation are bounded by `2hC+3h+3e−3 <= 2hC+6h−3` for 1<=e<=h, within the retained `2hC+6h+8+A(h)`. Metadata scans remain in their existing category. The full declared charges and reserves remain; no surplus is refunded. **Cost-formula delta: zero.** These are conditional operation-proxy mappings, not hardware FLOPs or measured runtime bounds. Actual numerical call sites still need verification.

The independent root script passed 38 integrity, AST, scalar boundary, invalid-input, stable-ID, probation and allowance checks in one run. Some scalar sentinels isolate API behavior without claiming realizable loss vectors or legal full trajectories. Two independent reviewers separately passed the source/protocol and accounting rechecks (`SOURCE_RECHECK.md`, `COST_RECHECK.md`). The owner's 151 checks are prior supporting evidence, not part of this new 38-check count. No full-history replay was needed because the cost formulas and flag-driven simulator are unchanged; no new empirical trajectory is inferred.

## Implementation boundary and disposition handoff

This source pass supports separately assigned adapter preparation. It does not establish numerical equivalence, state fidelity, durable failure accounting, rollout feasibility, useful units or scientific success. The six pre-fit obligations in the preserved `cost_contract_review/DESIGN_DISPOSITION_v1.md` remain: actual operation mapping and reservations; synthetic full-state/stream/paired-selection checks; durable intents, receipts and restart tests; decision-bearing finite guards; frozen adapter and full-stage resource review; and uncensored complete-cohort diagnostics under the same guards. Thresholds .005/1.15, four seeds, cadence, learning rate, comparator, no-extension and test restrictions are unchanged.

During final packaging, shared CONTROL and `research/continuous_20261012/reviews/HB06_R1_IMPLEMENTATION_CLEARANCE.json` showed that the coordinator had already accepted the source repair using the completed independent reports and separately assigned experiment task R04-E03. This disposition completes the targeted peer recheck; it does not duplicate that assignment or authorize its real-data fits. Theory performed no adapter implementation, learner/NumPy import, model-array/raw-data/test/prediction read or training. Both whole-project acceptance gates remain **not_met**. Arithmetic refinements are source-reviewed and kernel pending, as inventoried in `FORMAL_SOURCE_DELTA_R1.md`.

The stable package is saved for coordinator pickup. No direct cross-chat send was attempted or retried. The next dependency is the separately assigned adapter's independent source/state/cost/failure review before any real-data fit; there is no remaining R1 source blocker identified here.
