# R04-E02-R1-THEORY-01 independent source recheck

**PASS: the narrow paired-statistic objection is cleared at the versions below.** The computed-norm domain and complete-cohort utility clarifications also pass. This permits the coordinator to consider a separately assigned adapter task; it is not adapter implementation, numerical-equivalence, fitting or test-access clearance. No concrete source blocker remains within this recheck.

## Version binding and inspection

| Artifact | SHA-256 |
|---|---|
| R1 `MANIFEST_R1.json` | `8e3e0c5986c86b34057b8ea96b118d2f48561f4193c952dcaadb0dea1c307137` |
| R1 `contract.py` | `f7c2687f3e654da590f0eece6ce66de07773280b586ca66005aae6f48954954f` |
| `SOURCE_DIFF.patch` | `14fbe67af6cee484b61b46c5ec3d1382abf0c4cb5f25e8f1297c8db074a0fc88` |
| `CALLER_CONTRACT_R1.md` | `e41062336bb2539846a58bdcb0e74bd2db74d1d616510aef661aeea4961c5bf1` |
| `DEVELOPMENT_PROTOCOL_ADDENDUM_R1.md` | `a20f8c51560aee3e6c308c33f4344df7044d286bdd5ef1007ceb14fb23053964` |
| Original v1 manifest, preserved | `02639ca4852720b4172b2f9b16d1e8becdb8466d568cf6d2153f2b7b149e1cc7` |
| Original theory disposition | `fbd3c9789f4d43a220db0926029f044010378240ff680e9788da6ee893066d4b` |
| Original paired-selection review addendum | `94984910b0bcb4a023b853546cabc601924f38938dcb65945ad414671566d2f3` |

I independently rehashed all 22 R1 entries and all 30 original manifest entries. All matched. The saved patch exactly equals a fresh text diff between the original and R1 scalar sources. A read-only AST comparison found only the module docstring and `choose_challenger` / `accept_challenger` changed; all remaining executable nodes, constants, cost formulas and simulation logic are identical. No source function or package was executed.

## Paired selection

At revised lines 169–184, `accept_challenger` accepts `paired_mean_gain` and `paired_se` independently from continuation/challenger CE means. All four statistics must be finite and SE nonnegative; invalid statistics raise rather than produce ordinary rejection. Growth uses the original strict `paired_mean_gain > .002 + .5*paired_se`; deletion uses the original inclusive `-paired_mean_gain <= .002`. The CE means are used only in the unchanged score tuples. Failed eligibility cannot be rescued by a better score; equal score prefers lower width, then continuation's order 0.

The caller contract specifies one-dimensional, identically ordered float64 gate losses, actual configured row count with at least two rows, elementwise subtraction before `gain.mean()` and `gain.std(ddof=1)/sqrt(n)`, and separately reduced CE scores. It preserves inherited NumPy reduction semantics and requires an adapter runtime-version binding. It explicitly disallows reconstructing the paired mean, reassociating reductions, or substituting compensated/widened sums while claiming exact inherited behavior. Fixed `grow`/`delete` kinds are a caller precondition; this helper is not a general arbitrary-kind selector.

These changes remove the contradiction identified in the original review. With the supplied witness statistics, `.008` is below `.008000000000000002`, so the corrected strict growth test rejects independently of the favorable CE score. This is a source/manual implication, not another execution of the fixture. The original helper's acceptance remains preserved in the prior records.

I read the existing coordinator witness receipt (`HB05_PAIRED_SELECTION_AUDIT.json`, `93a045711aecd64da0f85391d78bb60d32f989de9112bafce533cf76b5726bb0`), which records original-source rejection on the synthetic length-two float64 fixture. I did not rerun it. The owner's 151-check regression is supporting prior evidence, not a new check performed by this review. Neither a two-item fixture nor this scalar repair establishes a reachable model pair, a historical pilot error, frequency of occurrence, or binary equivalence of the eventual 662-row numerical adapter.

## Norm domain and current-state boundary

At revised lines 146–166, all supplied norms are checked for finiteness and nonnegativity before birth-eligibility filtering. An invalid computed ineligible row therefore fails. Valid eligible rows retain `(norm2, stable_ID)` ordering. Metadata-illegal minimum-width and growth calls do not imply that deletion norms were computed; the caller contract correctly prohibits norm work and this chooser after a legal/budget skip.

For admitted deletion, the caller must compute every current shared pre-refit outgoing-row norm using float64 `(V*V).sum(axis=1)` in the specified stored-row semantics, before either branch is trained, and pass every computed row through validation. No cached future norm, post-refit state or retrospective winner label is allowed. Computation and checks remain charged.

The default-path scope is stated accurately: possible birth clocks 4/12/20 precede deletion clocks 8/16/24 by at least four ticks, so all retained units at those deletion slots meet the unchanged two-tick probation. The wider invalid-row domain is a clarification beyond valid default histories, not evidence of a changed default heuristic.

## Utility trigger and remaining obligations

The development addendum explicitly includes **every complete failure-free fitting cohort**, including cohorts failing quality, cost, size or edit-use feasibility. All selected candidate and matched-width scratch units retain the fixed immediate-deletion and two-epoch recovery endpoints. Partial/failed fits do not automatically trigger diagnostics, replacement fits or complete-case claims. Interrupted utility work remains charged and incomplete; STOP, unresolved intents and approved resource limits take precedence. This closes the prior wording ambiguity without conditioning the utility sample on favorable results.

The source repair does not implement the numerical caller, full-state Adam transitions, paired reductions on actual gate losses, common-control operation mapping, durable intents/receipts, global unresolved/failure guards or bounded diagnostics. Those remain separately reviewed adapter obligations. Unchanged cost expressions are verified syntactically here; concrete scan/operation accounting remains a later mapping obligation and the parent's cost review, not a new hardware-cost certification. The original four-seed design, thresholds, comparator, discovery accounting and no-extension rules remain unchanged.

## Review resources

Active CONTROL and absent STOP were checked before review batches. New work comprised text/metadata reads, hashes, a text/AST comparison and manual reasoning. I did not run the owner's 151 checks, any scalar helper, the exhaustive simulator, NumPy, a learner/optimizer, or an evaluator. No saved model arrays, raw data or test predictions were loaded. The only new artifact is this report under the assigned theory review directory, below 1 MiB. Source/hash/authoring overhead was not exhaustively timed and is not claimed as zero; there was no new learner or diagnostic execution. No peer source, original package or prior review was edited.
