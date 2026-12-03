# R04-E02-THEORY-01: development and failure review

**Decision: ready for a separately assigned numerical-adapter task. No concrete design blocker was found. This is not permission to fit data or execute the contingent development protocol.** The adapter must implement and pass the already required transition, durability and resource checks before the first fit. The current scalar package deliberately does not implement those behaviors; their absence does not justify refusing preparatory implementation.

## Exact reviewed source

The original manifest is SHA-256 `02639ca4852720b4172b2f9b16d1e8becdb8466d568cf6d2153f2b7b149e1cc7`. All 30 bound files matched their hashes during this source-only review. No manifest, source or internal audit was edited or rerun.

| Source relative to experiment `round4/cost_contract/` | SHA-256 |
|---|---|
| `DEVELOPMENT_PROTOCOL_v1.md` | `869bcd6cb4f8f22217dbfefd9a322d3c8424cccbadf12fab5b85a340903f536e` |
| `CONTRACT_v1.md` | `cfcf794ec6532241622e1be418bcfd96b1d4bb96aa4481496953ea0e9dac13b6` |
| `contract.py` | `d178f0c6130414cc4de4f6b9688db17d0b9130e26f13b4780d0d072e62079144` |
| `DESIGN_INTENT_v1.json` | `b78becadd4bf89651fa65035b67bdf2a9a4afd063fa1886b35f9705267d2f77d` |
| `RESOURCE_ACCOUNTING_v1.json` | `3a2b105811589ec6bc43c6bfa344eba458a030655fcde656827a746c31e8ffb2` |
| `review/ADVERSARIAL_REVIEW.md` | `cca464ec85cf99d5eba6c97a643366aa5f399904eeacb8dfa2203d71de906f1f` |
| `review/ADVERSARIAL_CHECKS.json` | `c6f9c05aee3113757cb3e39e2a8c686876d46ffbb4c232607e0692a80b6e2304` |
| `review/FINAL_REVIEW_ADDENDUM.md` | `b9576a2b14e3957f181264a5bbbc2c0d83ee84e13a516060b0bffc761c209537` |

I read the protocol, contract, scalar implementation and internal audit/failure-check source. Manifest hashing also read their bound scalar artifacts as bytes. I did not import the package, execute its simulations, load a learner/model array, or read raw data/test predictions.

## Four-seed falsifiers and data exposure

Protocol lines 3, 11–16 and 20–26 clearly distinguish exploratory development from fresh held-out confirmation. The old Landsat test and development history remain exposed; new identifiers or splits do not reset that history. The four fixed identifiers, their order, three arms, LR/schedule, full 120-epoch horizon, 25 checkpoint opportunities and earliest gate-minimum return are specified. Neither dynamic arm may use scratch results to make decisions. No replacement or sample-size extension is permitted.

The feasibility screen is falsifiable: it requires failure-free fitting, the upper candidate-minus-screened CE endpoint at most .005, candidate/same-width scratch mean work ratio at most 1.15, no greater mean returned parameter count, lower mean work than screened, and at least two candidate trajectories accepting both edit types. An incomplete cohort cannot satisfy the screen. The birth/deletion requirement exercises the mechanisms; it does not establish that either is useful.

The original useful-dynamic and conditional-scratch routes remain separately stated. A feasibility pass cannot replace their stronger quality conditions; none of these development outcomes supplies a fresh generalization result. Four optimization seeds and t(3) intervals are limited exploratory evidence conditional on the same dataset and inherited choices. The protocol makes no statistical-coverage proof or independent-dataset claim. Failure of any criterion after the four complete seeds closes this setting rather than permitting a cadence, norm, margin, seed or LR search.

Common forward reuse/checks apply to all relevant arms, while screened retains its structural midpoint screen and cached ranking/fallback. Consequently this is an instrumented procedure contrast, not a causal isolation of cadence, deletion norms or shared forwards. Changed early numerical-failure timing is disclosed rather than mislabelled whole-program equivalence.

## Failure semantics and the scalar boundary

Contract lines 44–46 require malformed/nonfinite computation to fail the whole trial, not to become an ordinary challenger rejection. Lines 113–115 explicitly identify `Ledger.fail` as an in-memory accounting sketch and require a future durable implementation. Protocol lines 26 and 42 block automatic retries, replacement seeds and complete-case primary claims after interruption/failure.

The arithmetic of `contract.py:199–208` is sound for its stated inputs. If completed work before the call is L, the operation reservation is r and completed work inside it is c with 0≤c≤r, the method first records L+c and then stores conservative total (L+c)+(r−c)=L+r. Thus the uncompleted residual remains unknown and reserved rather than silently becoming zero. Further `add` calls fail because `failure` is set. The internal four-case scalar check verifies that same identity for c=0,1,59,60 under r=60. It cannot exercise actual array mutation, process death or filesystem durability.

Two implementation boundaries must remain explicit. First, `Ledger.total` alone is the completed lower bound after failure; aggregation must consume the conservative failure charge and outstanding intents, not report only that property as final paid work. Second, the unused in-memory `reservations` list and Boolean `automatic_retry` field are not durable/global blockers. A numerical wrapper must enforce them across every stage and restart. These are adapter obligations already required by the contract, not hidden current guarantees.

Before fitting, the adapter review must show:

1. A synchronized durable pre-call intent binding operation, immutable source/configuration and source-state identity, completed ledger and reservation before potentially mutating work. Success requires durable output/receipt completion before resolving that intent.
2. Retention of the partial full state, completed charges and conservative unknown residual on exceptions/interruption. Unresolved, malformed or mismatched terminal receipts, orphan partials and explicit failures block the whole development cohort and any automatic retry. A crash between returned computation and receipt persistence remains unresolved.
3. Global checks across all twelve fit requests and every utility branch, with no alternate command, restart or later stage bypass. No failed request may be replaced by a seed or silently reused as a successful request.
4. Synthetic residue/fault checks covering incomplete intent, partial state/output, unmatched success receipt and failure-report serialization. Failure dumping must preserve the original outstanding intent even if dumping itself fails or encounters nonfinite values. Previous accepted global-intent guards should be retained, not replaced by this dataclass.

These checks are a concrete pre-fit acceptance queue for the later task. This source-only review does not certify that an unimplemented runner already passes them.

## Unit endpoints and diagnostic gating

Protocol lines 30–34 operationalize immediate deletion and a fixed two-epoch recovery contrast against a common continued branch. Absolute streams 120/121, shared initial selected full state, no survivor reselection and full per-unit enumeration make the endpoint concrete. Earlier checkpoint selection does not authorize charging fewer original fitting epochs. A recovered delta at most .002 refutes the particular observed-model statement that every unit exceeds that threshold; positive values remain conditional on these data, intervention and recovery budget.

For the adapter specification, make one interpretation explicit before fitting: **“after successful complete fitting” means after all twelve fits complete without numerical/operational failure, including cohorts that fail a feasibility quality/cost/size criterion.** It does not mean diagnostics only for feasibility-pass cohorts. Conversely, no automatic utility evaluation or recovery should launch on partial/failed fits. This clarification implements the stated full-cohort evidence rule; it does not add another arm or redesign the candidate.

All immediate-deletion forwards, copies and two-epoch recovery branches, including the common continuation, need the same durable intent/failure and full-state protections. They require their separate worst-case diagnostic reservation within the proposed 20B ceiling. A diagnostic failure leaves that diagnostic/development record incomplete and cannot justify complete-case unit claims, a post-hoc subset or extra recovery. Already completed fit outcomes and charges remain reportable as such; they are not erased.

## Resource limits and oracle scope

The future request specifies at most two compute threads, one numerical batch at a time, 30 minutes per approved batch, 300 seconds per fit, 1 GiB new artifacts, 200B fitting/selection proxy and 20B diagnostics. These are requested ceilings, not presently measured numerical costs or an authorization. The protocol correctly requires a source-derived full-stage reservation before approval; the current candidate R16 cap alone does not prove that the screened-reference/diagnostic stages fit their separate limits. A faithful implementation whose worst-case reservations cannot fit must return a revised request before execution. Deadline/STOP handling and bounded partial-state dumping belong to the adapter, with consumed work retained.

The resource ledger preserves two scalar attempts plus the internal independent audit; hypothetical projected training W is not counted as executed training. Unknown historical/IO/review overhead is disclosed. The candidate's full-tail and historical-output reservations protect the declared absolute cap while retaining every epoch and eligible checkpoint. The cap is based on S(16), not a promise about the unknown returned-width S(h*); the existing deletion/early-checkpoint counterexamples correctly expose that distinction.

There is no hidden winner oracle: metadata legality and shape-based admission precede paid norm/SVD computation; the challenger is formed from the pre-refit parent; only actually refitted final gate outcomes choose acceptance. Simulation flags enumerate hypothetical outcomes after admission. They do not estimate a success probability or authorize historical winner labels as runtime inputs. Reducing opportunities and changing deletion ranking changes the path, so the old fixed-trace oracle's quality/cost does not transfer. The text states this explicitly.

## Disposition and review resources

Proceed only to a separately assigned adapter implementation and synthetic validation task. Preserve the four-seed protocol and utility-gating clarification; require a frozen source/operation mapping, durable guards, exact full-stage resource reservations and independent hash-bound review before the first fit. No present issue forces closing or redesigning this candidate at the source-contract stage.

Active CONTROL and absence of STOP were checked before review batches. This review used source reads, hashes and manual scalar algebra only; no diagnostic/model/optimizer/evaluator run, array access, raw/test read or new numerical trial occurred. The sole written artifact is this report under the assigned theory review directory, below 3 MiB. I sent no messages to other chats and modified no peer or frozen source. Source-reading/hash/authoring overhead was not exhaustively timed and is not represented as training work.
