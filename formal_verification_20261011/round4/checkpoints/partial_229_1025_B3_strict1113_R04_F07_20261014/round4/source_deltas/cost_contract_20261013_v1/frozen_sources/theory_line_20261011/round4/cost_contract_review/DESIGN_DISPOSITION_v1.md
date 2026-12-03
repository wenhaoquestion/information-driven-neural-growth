# R04-E02-THEORY-01 independent design disposition

**REVISION REQUIRED before assignment of a numerical adapter.** The single-challenger design is causally coherent and exposes its unfavorable cost regimes. One concrete selector-interface mismatch prevents accepting this exact frozen package as the implementation contract. Correct that interface and return a versioned source delta for a bounded recheck. This does not reject the candidate family or authorize training.

Reviewed request: R04-E02-M001. Experiment package `cost_contract/MANIFEST_v1.json` SHA256 `02639ca4852720b4172b2f9b16d1e8becdb8466d568cf6d2153f2b7b149e1cc7`; all 30 entries matched. Contract `cfcf794ec6532241622e1be418bcfd96b1d4bb96aa4481496953ea0e9dac13b6`, scalar source `d178f0c6130414cc4de4f6b9688db17d0b9130e26f13b4780d0d072e62079144`, and development protocol `869bcd6cb4f8f22217dbfefd9a322d3c8424cccbadf12fab5b85a340903f536e` are the exact reviewed versions. No peer package or prior checkpoint was edited.

## R1 — preserve the paired reduction in the executable interface

The contract promises the inherited paired gate rule. Original `round2/code/controller.py:126–135` computes `gain = continuation_losses - challenger_losses`, then its mean and `std(ddof=1)/sqrt(n)`. In `cost_contract/contract.py:168–176`, `accept_challenger` instead reconstructs gain as `continuation_ce - challenger_ce`, subtracting two separately rounded means. The independent CE means remain appropriate for score ordering; they are not an exact replacement for the paired gain statistic at a strict floating-point boundary.

`PAIRED_SELECTION_PROBE.json` supplies a source-bound synthetic two-scalar witness:

| Quantity | Value |
|---|---:|
| Continuation scalar losses | .1, .1 |
| Challenger scalar losses | .08, .10400000000000001 |
| Mean of paired differences | .008 |
| Difference of separately computed means | .008000000000000007 |
| Paired ddof=1 standard error | .012000000000000004 |
| Strict growth threshold `.002 + .5 SE` | .008000000000000002 |

The paired reduction rejects growth while the existing scalar helper accepts it. With continuation width8 and challenger width12, the challenger's penalized score is also lower, so the difference can change the selected action, not merely a logged statistic. The probe executes only the scalar helper extracted from its AST; it imports no learner and loads no model/data arrays. It demonstrates why the proposed substitutions are not interchangeable. It is **not** a reconstruction of a 662-row gate decision, evidence that this occurred in a pilot, or an estimate of its frequency.

Required repair: make independently computed **paired mean gain** and **paired ddof=1 SE** explicit scalar inputs for growth and deletion eligibility. Retain independent continuation/challenger CE means for `(mean_CE+.001*width,width,order)` scoring. Specify the numerical adapter's per-example subtraction and reduction order, finite checks and strict/non-strict inequalities. Validate the extra scalar under the declared selection allowance or consistently amend that allowance if necessary. Add a source-only boundary regression; do not adjust margins, cadence, seeds, LR, cost target or outcome rules to hide the discrepancy. Real-arithmetic equality of two expressions is insufficient justification for preserving a floating decision protocol.

`STATE_CAUSAL_REVIEW.md` independently identified the mismatch. `PAIRED_SELECTION_REVIEW_ADDENDUM.md` independently reviewed the source and witness and agrees that the narrow revision precedes adapter assignment. Its revised disposition supersedes only the earlier readiness conclusion in `DEVELOPMENT_FAILURE_REVIEW.md`; that report's development/failure findings still stand.

## What passes within the present source scope

The fixed six-slot grow4/delete1 rule uses present metadata and a shape reservation before proposal/norm computation. No hindsight acceptance flag, future loss or test value enters the proposed pre-refit rule. The simulator's flags enumerate hypothetical outcomes only. The shared pre-refit parent, coordinate Adam moments/ages, full-state commit/rollback, stable IDs, output-bias retention, one global clip, absolute minibatch/learning-rate epochs, five-epoch birth clock and earliest gate-minimum full-state return are explicitly specified. They are requirements for a future adapter, not implemented numerical transitions verified here.

The formula structure separates ordinary continuation updates from additional challenger updates, proposals, copies, gates, selection, detector checks, full mandatory tails and output restoration. The maximum reachable/prior checkpoint width is reserved for output; selecting an earlier narrow model cannot erase later work. Common forward/check changes apply to all applicable controls, and the screened reference must still pay cached ranking and any actual fallback. Declared operation proxies do not become hardware FLOPs or runtime guarantees.

The fixed16 operational cap is not a guarantee against returned-width scratch. All 64 default shape histories admit every contest, so cadence and one challenger cause the projected reduction; the budget rule is not shown to be a selective detector. Terminal deletion-only and early-small-checkpoint returns can fail the scientific cost test. The correlated 1,600 options are neither empirical frequencies nor quality evidence. No old fixed-trace oracle cost or quality is transferred to the changed trajectory.

One secondary interface clarification is advisable in the same source revision: the prose says invalid norm statistics fail, while `choose_challenger` checks only eligible rows. State whether norms are computed only for eligible units or whether every computed norm must pass. At all reachable deletion slots of this exact six-slot schedule every retained unit is already eligible; this is not a demonstrated default-path error or an additional reason to reject the family.

## Obligations after source repair, before any fit

These are already necessary adapter deliverables, not claims of defects merely because this no-training package lacks a numerical implementation:

1. Map each real operation, finite scan/reduction, reference cached-ranking fallback and call receipt to its common cost category; verify full-run and partial-call reservations against candidate, reference, scratch and utility stage bounds. Preserve the whole tail and selected checkpoint policy on budget refusal.
2. Exercise synthetic full-state birth/deletion/rejection, old/new moments and ages, clipping, metadata, absolute streams and checkpoint ties. Check canonical paired selection and shared CE/accuracy forwards on finite inputs. A source-only scalar pass cannot replace these numerical adapter tests.
3. Durably synchronize pre-call intents and bind source-state/request identities, completed ledger and reserved upper work. Preserve partial states and unknown in-flight residuals; verify crash-before-call, mid-call, before-success-receipt, corrupt/missing receipt and restart handling. Block the entire run/cohort on unresolved affordable intents or failures. Do not export `Ledger.total` alone as exact failed work: after `fail`, it is a lower bound and the residual reservation remains charged.
4. Preserve retained decision-bearing finite checks and implement the newly promised intermediate/gradient/state guards. Removed diagnostic gates deliberately change early exception timing. Do not claim whole-program failure equivalence; invalid numerical states fail the trial, not a normal candidate rejection.
5. Freeze the reviewed adapter and concrete full-stage fitting/utility reservations under a separate coordinator task before any development rollout. The four-seed, three-arm plan remains exploratory: its failure/quality/cost/size/edit-use conjunction, original .005/1.15 routes, no replacement/extension rule and test-exposure restrictions remain unchanged.
6. Perform all-unit immediate deletion and paired two-epoch recovery for every complete failure-free cohort, including cohorts that fail feasibility; do not interpret “successful complete fitting” as permission to censor unfavorable feasibility outcomes. Failed partial cohorts do not trigger this endpoint. Utility calls use the same durable guards and separate diagnostics cap. Birth/deletion acceptance and compactness do not establish useful units.

The future adapter must demonstrate all these obligations before fitting. This review assigns no adapter, launches no learner and grants no test access. Existing frozen pilot findings and failed hard-bound/orientation adoption routes remain intact. The full-source assurance mandate also remains open: these cost identities and conditional reservation statements are source-level obligations, not newly completed Lean proofs.

## Single next action

**Return one versioned correction of R1, with its boundary check and the norm-scope clarification, for independent source recheck.** Preserve this v1 package and all prior attempts. Once the corrected interface passes, the coordinator may separately decide whether to assign adapter preparation; numerical rollout still needs the later source/state/failure review. A new training batch is not needed to resolve this objection.

The stable review is saved for coordinator pickup. Previous automatic rejection of direct cross-chat sending is respected; this task does not retry or route a message indirectly. Both whole-project acceptance gates remain unmet.
