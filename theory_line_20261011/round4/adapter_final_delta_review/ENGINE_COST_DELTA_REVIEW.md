# R04-E03-M001: final affected engine/cost source review

**PASS for the narrow successful-path cost delta.** Final engine `39c7ff6d…c3b1` does not add, remove, resize or reorder successful `num.*` primitive calls relative to the previously reviewed `eeb8f6bb…904ee` engine. The cost and numerical modules are byte-identical to the bound reviewed versions. The added fixture/dependency/receipt guards narrow valid execution and improve provenance; they do not change the common numerical charges, full training tails, checkpoint return rule or all-unit obligation. The prior resource-clone wording and numerical-source-binding discrepancies are corrected in the bound final documents. No new cost blocker was found in this affected-source scope.

This is not full-program acceptance, numerical equivalence testing, receipt/archive validation, crash-recovery proof, timing/storage clearance or authorization for fitting. In particular, the final documents' test and retained-run claims remain subject to root's separate evidence/provenance review. A completed synthetic candidate is not a completed three-arm/all-unit pipeline.

## Scope, guard and identities

CONTROL was active in round04 at the opening check, updated2026-10-13T07:51:16.736119+00:00, with no STOP override. Inputs were the saved `INTAKE.json`, `source/` copies and the earlier `adapter_cost_review/delta_01/engine.py`. I used text/diff/hash inspection and manual reasoning only: no imports, helper execution,8,130-check or64-history rerun, numerical tests, NumPy, arrays/model/data access or archive-payload reads. Only this review file was written. Source/read/write/orchestration overhead is unknown, not zero, and is outside fitting proxy work.

Paths in the table are relative to `theory_line_20261011/round4/adapter_final_delta_review/`.

| Bound input | SHA256 |
|---|---|
| `INTAKE.json` | `4cb1d73c523bb75a00fe5c9772a0c2c0f8bf48ea08999b3f13529e5053c0e13b` |
| `source/engine.py` | `39c7ff6d70f911cf240705c95024d52c9fab5475d73d0a8ca5189405f552c3b1` |
| `source/costs.py` | `9d9937ad65040445759157437625d884444642223420253ca3df269ecae342b3` |
| `source/numerics.py` | `1842400e32cb01fd341d08b8682bd57125fb148bd34c6df101b672f032c12512` |
| `source/HB08_ENGINE_DELTA.patch` | `4f02a14375c90b6e03b5c78931f0f50282e509e9952f458811ca3c1b417fa775` |
| `source/HB08_CHECKED_COST_POLICY_EN.md` | `9817a7e5837a9dd57b69a6cee68093cc52f563edfd1f288d96a7cb9232e944ae` |
| `source/HB08_POLICY_INTAKE.json` | `bf1ffc00b3f78f6d6ce5f3d9f439e77278fa0edef285bbc19cbe839b7e33912b` |
| `source/OPERATION_MAP.md` | `bcc98c2bea486ff7ec2048b40103d2a1a78a4df2613d05f3bd5d15706d84e8a2` |
| `source/RESOURCE_BOUNDS.md` | `c97b887e70495bddad234c5ec1958b9bc42fc59421a97d381045b6630ddf25e1` |
| `source/HB08_FINAL_BINDING.md` | `323eeb4a43318f71c55c133d24c009ceed399fa0e192ece681e10391bb51d767` |

The earlier compared engine is SHA256 `eeb8f6bbf12fed0ad58042699f98b7ebde9e174126d67d6ac4b2b1baaf9904ee`. Direct text comparison agrees with the substantive changes listed in the retained patch; the source hashes, rather than patch hunk line offsets, define this review. The intake binds the base manifest `ba0785c0623b6fba844c1dcf49d018104d4140e11c668fc2034779f2224d12aa` and HB08 addendum `b547d30c2faa53fb08d23ba3b7b3f65d79cf4d7b50199433bc1b29856b8c7865`. I did not reread their10,580 payload members or infer fresh archive validation from those manifest identities.

## Affected changes and their cost consequences

Line references below are to final `source/engine.py`.

1. **Fixture checks, lines89–90 and408–409.** Fitting and utility inputs must have the enrolled fixture specification. This compares provenance/shape/hash metadata before the numerical stage. It neither transforms inputs nor introduces a forward, gradient, training or evaluation call. A formerly accepted mismatched fixture may now fail; the pass is therefore conditional on the new guards succeeding, not equality of every old exception trace.

2. **Scratch dependency, lines93–96.** Before fitting scratch, the engine loads the completed candidate receipt for that seed and checks completion status and selected width. This enforces the already specified supplied-width comparator. It is a journal read plus metadata/width inspection, not another numerical clone or candidate fit. Scratch still calls fresh `num.init` at lines315–322; no candidate parameter or Adam state is assigned to scratch. The added journal load is real I/O/validation overhead under the disclosed instrumentation category, not zero-cost hardware work. It is outside the declared numerical primitive proxy and remains relevant to the separate I/O/runtime review.

3. **Stage metadata, lines303–305.** Recording `extra_cap` makes a synthetic fault-injection cap visible in the stage receipt. It changes no cap calculation: the candidate still uses the checked fixed16 reference, and the test-only override still only decreases the extra cap at lines108–112. It does not authorize using that override as a development setting. Additional metadata serialization belongs to the separately retained journal overhead.

4. **Final reconciliation, lines342–343.** After the already charged output call, the engine compares durable receipt work since the fit prefix with the local `spent`. It makes a mismatch fail instead of publishing a complete-fit receipt. It changes no successful operation multiplicity or charge. This is a receipt-ledger integrity check, not an extra model evaluation. The fixed metadata/control conventions and disclosed journal instrumentation must not be represented as a literal count of every interpreter integer instruction.

5. **Secondary failure preservation, lines356–361 and callers311,401,425,500.** `_fail_stage_preserving` invokes the existing stage-failure machinery but catches a secondary dump exception. The surrounding code then re-raises the original fitting/cohort/utility exception; the explicit reservation-refusal path raises its original exception too. No failure becomes a normal rejection, no automatic retry is introduced, and no successful-path numerical call is affected. This inspection does not prove that a durable blocker or complete partial-state dump always survives: those properties depend on the separately reviewed journal implementation, filesystem and failure point.

## Preserved normal call map and mandatory work

The actual-width pair-selection repair remains in the final engine: admission/extra accounting and the paid selector use the same `selection_pair(h,hp)`. The screened selector retains actual survivor widths, and its complete self-statistic/repeated-mean implementation is unchanged in `numerics.py`. Proposal, all-row norm selection, cached ranking plus possible full fallback, both branch constructions, their training and gates, shortlist and selection have no changed successful numerical call in this delta. Thus there is no new hidden common-control saving or cost transfer between arms.

The120-epoch loop at lines324–334 still runs ordinary epochs or the fixed two-epoch event paths, with checkpoints every five epochs. The candidate admission logic, refused-event ordinary continuation and full-tail reservation are unchanged from the reviewed delta. Accepted and rejected challengers retain their incurred charges. Candidate-final evaluations do not replace separately charged checkpoints. Earliest minimum-CE selection remains unchanged, and lines335–341 restore and evaluate the selected full state after the entire horizon. The added reconciliation occurs after that work; it cannot truncate the tail or choose a larger returned width to improve a ratio.

All three split `_data` checks remain inside allocated initialization at lines317–322. The earlier initialization mapping defect is not reopened.

Cohort certification at lines368–402 still requires every enrolled arm/seed, complete120-epoch states and matched candidate/scratch widths. Utility entry at lines405–431 reserves the sum for all candidate/scratch models in the certified cohort. `feasibility_passed` is passed through to reporting rather than used to skip unfavorable complete cohorts. Every selected unit is traversed at lines468–478; each receives physical deletion, an immediate endpoint, two recovery epochs and a recovered endpoint. Lines479–489 still validate and charge both endpoint deltas. The same shared absolute streams120/121 and single continuation clone remain. No unit subset, new selected baseline evaluation, extra numerical clone or utility survivor reselection was introduced.

The exact retained numerical and cost hashes mean the earlier conditional expressions remain applicable to this successful call map:

- `S(h)=117230393h+102138551` and checked fixed16 reference1,977,824,839;
- candidate total/extra caps2,274,498,564 and296,673,725;
- screened upper29,898,058,047, twelve-fit upper138,477,212,088;
- `Utility(h)=2054384h²+1832495h+1778845`, giving the eight width20-model upper6,881,458,760.

These are retained reviewed formulas, not newly executed calculations or evidence that a real cohort finishes or satisfies quality/cost criteria. No old hypothetical-history count has been reinterpreted as observed acceptance frequency.

## Policy adoption and document closure

The bound HB08 policy explicitly adopts `R04-E03-checked-operations-v1` and the1.15/.15 checked-fixed16 reference rule prospectively, subject to final source binding. It names both new numeric caps and the increases from R1. It requires corresponding charges for candidate, screened and scratch, preserves original historical ledgers, and keeps the scientific selected-width1.15 comparison and quality rule separate. The policy copy and `HB08_POLICY_INTAKE.json` agree on the exact cost hash and adoption scope. This closes the earlier requirement that the larger absolute operational caps be explicitly adopted rather than silently treated as the old R1 caps.

This is only adoption of an accounting specification: the policy does not grant real-data rollout,1200 additional synthetic seconds,16GiB storage, or a change to scientific endpoints. I have not turned the conditional200B/20B fitting/utility envelopes into accepted actual-resource budgets.

`OPERATION_MAP.md:41` now names the retained final numerical hash `1842400e…` and explains the partial-state helper delta against the earlier `6d50b72a…` hash. Its line71 and `RESOURCE_BOUNDS.md:35` both identify selected-state receipt loading as I/O and count exactly one numerical continuation clone. They agree with final engine lines435–455 and the unchanged utility formula. This closes the two residual documentation/source-binding issues from the prior bound-delta review. Test-run statements elsewhere in those documents were not independently accepted here; root owns that evidence review.

## Remaining trust boundary

No affected-source cost correction is requested at the exact hashes above. The pass covers unchanged successful numerical call accounting, preserved full-tail/all-unit obligations, prospective policy adoption and the two document closures. It does not accept unreviewed later bytes or the final durability implementation as a whole. Actual receipt provenance, complete three-arm/all-unit execution, failure persistence, I/O scaling, runtime and storage remain separate gates. Further source changes that affect calls, checks, multiplicity, caps, selected-state policy or utility membership require their own bounded delta review.
