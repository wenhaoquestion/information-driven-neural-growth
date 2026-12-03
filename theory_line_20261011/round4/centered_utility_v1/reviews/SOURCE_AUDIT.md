# Independent source and bounded duplication audit

Task R04-T-CENTERED-UTILITY01; reviewer `/root/failure_audit`; RESUME07. **PASS for the stated exact-real supplied-state claims CU1–CU4.** No blocking source or scope defect was found in the actual PROOF_NOTE.md inspected. This is a manual mathematical/source review, not target execution, a floating-point refinement, formal proof credit, or a literature-priority judgment.

CONTROL was active with the current theory task and owner at 2026-10-23 02:47:51 UTC; live STOP was absent. The actual task request and RESUME07 theory section were read. Only this review pair is written. Earlier packages and statuses remain unchanged.

## What was checked against actual source

Line numbers in this section refer to the preserved files in `theory_line_20261011/round4/deletion_gauge/source/`, whose hashes were recomputed rather than inherited from report text:

- numerics.py: `1842400e32cb01fd341d08b8682bd57125fb148bd34c6df101b672f032c12512`.
- engine.py: `660c1338de620185c0b56c47dffe844aee3c0be44492261e4b5125bccf000b61`.

These are the frozen deletion-gauge source versions. No claim is made that their whole-file hashes equal a later adapter version. The new statement uses the equations and supplied-state interface below; it does not run the Fitter, replace its initializer, or admit a Journal operation.

| Obligation | Actual source | Independent finding |
|---|---|---|
| Parameter and optimizer groups | numerics.py:23–24, 76–110 | Groups p/m/v/age each contain w,b,v,c. Shapes are (d,h),(h,),(h,C),(C,). p/m/v blocks are float64 in source; age blocks and IDs/born are int64. Real-array interpretation is explicitly separate from literal dtype execution. Q is optimizer group `v`, not parameter `p/v`. |
| Scalar and ID metadata | numerics.py:56–64, 85–109 | step and next_id are nonnegative integers within int64 range; coordinate ages are nonnegative and at most step; IDs/born are nonnegative, IDs distinct and below next_id. Zero moments/ages, step0, ids0…7,born0,next8 satisfy these mathematical constraints. |
| Legal evaluation rows | numerics.py:118–129 | Nonempty finite matrix with matching d, valid labels in 0…5. Two symbolic x=0,y=0 rows meet this low-level mathematical interface. This does not certify a complete production SyntheticData fixture or its enrollment. |
| Tanh and logits | numerics.py:282–299 | H=tanh(XW+b), z=HV+c, probabilities by stable softmax. With W=0 and b=atanh(a), finite a in (0,1) gives the intended constant activations over reals. |
| CE and averaging | numerics.py:302–320 | CE is stable log-sum-exp minus the labeled logit, then arithmetic mean. CU1 follows by exact-real algebra; it is not a float64 identity claim. |
| Physical deletion | numerics.py:242–266 | A fresh copy is sliced in W columns, b coordinates and V rows for all four groups; IDs/born are sliced. Output bias c and its optimizer entries, step, next_id remain. No survivor parameter update occurs in the immediate endpoint. |
| Width/eligibility | engine.py:15–19, 189–224 | h8→7 meets min4/max48. event8,born0 meets probation2. Event8 corresponds to an epoch40 deletion slot, but step0/event8 is only a supplied interface: no training history or budget admission is inferred. |
| Actual norm selector | numerics.py:456–463; engine.py:221–224 | Source computes raw squared outgoing norms and uses stable ID for ties. Centered norms are mathematical quantities here; this task does not change the source selector. For the witness rows raw and centered squared norms agree. |
| Immediate/recovered sign | engine.py:436–488, especially 483–484 | Immediate means deleted CE minus selected-state CE; recovered means refitted-deleted CE minus refitted-full-continuation CE. Positive immediate value is harm from deletion. Every unit is removed afresh from selected, not sequentially from a shrinking model. |
| Initialization boundary | numerics.py:132–143 | Frozen init uses seeded random W,V and b=0. The atanh-bias witness is not claimed to be such an initializer output or a reached checkpoint. |

Mathematical coordinate arrays are independent state fields; a literal implementation bridge would additionally require ordinary independent storage, as the existing DG note explains. No aliasing or floating-point validation was executed in this audit.

## Direct check of the new note

The actual final note was read in full, not just its task prompt. Its SHA256 is `5c614e5623ada9bcfbd9ec899f9c1b8cef12fed03f294bea12e76b82e7fe8ca1`. CU1 has the correct sign:

`CE(z-u,y)-CE(z,y) = u_y + log(sum_c p_c exp(-u_c))`.

Deleting raw contribution a*v differs from deleting centered contribution u=a*(v-mean(v)1) only by a common-logit shift. The identity depends on the full signed contribution, probabilities and true label; optimizer state is absent only because this is the immediate endpoint.

For CU2, V is identical in the two states and its per-ID centered squared norm vector is `(2,8,18,18,18,18,18,18)`. The activation-weighted contributions are `(q/2,q/4,q/8,…,q/8)` and `(q/4,q/2,q/8,…,q/8)`. Their sums are both `3q/2`, so full predictive distributions agree for every finite input. All eight contributions are nonzero. The full p/m/v/age/ID/clock constraints are explicitly supplied, not left to an informal parameter-only construction.

For common label0 evaluation, `f(s)=log(1+exp(-2s)+4exp(-s))` is strictly decreasing. A has deleted logits q and 5q/4 for IDs0 and1; B swaps them. Thus `I0(A)>I1(A)>0` and `I1(B)>I0(B)>0`. The reversal is **pairwise**. The other six effects are `f(11/8)-f(3/2)` and are smaller than both of these effects; the witness does not reverse the global least-harmful unit. The unique centered-norm minimizer remains ID0 in both states.

CU3 correctly restricts its observation interface: even full V, probabilities, labels, per-ID norms and common optimizer metadata omit the differing hidden biases/activations. It does not say the complete parameter states are equal. A deterministic mandatory strict-order answer from this interface cannot be right on both; a tie, abstention, statistical heuristic or sufficiently wide bound is not refuted. Recovering the pair order is different from choosing a globally optimal deletion, and immediate order says nothing about the order after Adam recovery.

CU4 is valid: the exponential average lies between exp(-max u) and exp(-min u), giving `u_y-max u ≤ Δ ≤ u_y-min u`. Cauchy–Schwarz gives `range(u) ≤ sqrt(2)||u||₂`. Dataset averaging and the tanh bound |a|<1 preserve the stated absolute envelope. This is an elementary magnitude bound, not an order/sign guarantee or an efficiency result.

## Bounded local duplication result

The search/read scope is the existing round2 research notes, deletion_gauge package, and round4 review notes. This is not an exhaustive repository/literature search and does not establish priority. Exact overlapping earlier claims are:

| Earlier source claim | Overlap | Difference retained by CU1–CU4 |
|---|---|---|
| DG1, deletion_gauge/SOURCE_INTERFACE.md:41–47 and PROOF_NOTE.md:23–60 | Common-logit-shift CE invariance and actual tanh/Adam source domain. | DG1 varies outgoing class-common translations and preserves the full ordinary training trajectory coupling. CU varies hidden biases/activations while keeping V fixed; no Adam coupling is claimed. |
| DG2, SOURCE_INTERFACE.md:49–55; PROOF_NOTE.md:62–89 | Physical fixed-ID deletion and immediate versus continued recovery definitions. | DG2 preserves every fixed-ID immediate/recovered effect under translation. CU reverses a fixed pair's immediate order through hidden activations; recovery is unresolved. |
| DG3, SOURCE_INTERFACE.md:57–63; PROOF_NOTE.md:91–119 | Six-class width-eight active supplied-state witness, eligibility and monotone f argument. | DG3 changes raw-norm-selected ID while fixed-ID utilities remain unchanged. CU keeps even V and all centered norms unchanged while utilities differ. DG3's active-unit template and CE monotonicity are reused ingredients, not new claims here. |
| DG4, SOURCE_INTERFACE.md:65–67; PROOF_NOTE.md:123–127 | Centered row norm removes a class-common outgoing translation. | That identity establishes invariance only and explicitly makes no estimator-quality claim. CU supplies the additional activation-information obstruction; re-proving DG4 alone would not do this. |
| round2/research/ADAM_STATE_OBSTRUCTION.md:7–38, 88–96 | Restricted-observation impossibility reasoning and distinction between immediate and finite-fit endpoints. | The prior pair has equal parameters/predictions/immediate losses/current gradients but different deleted-unit first moments and opposite 42-step recovery signs. CU has identical optimizer fields and V, differing hidden biases, and an immediate pair-order reversal. It is neither a second proof of the first-moment obstruction nor a recovered-order result. |
| round4/review/HISTORICAL_UTILITY_INTERPRETATION.md:13–42 | Physical immediate/recovery measurements and the warning that immediate harm is not irreducibility. | Those are historical empirical endpoints, not an exact same-output/same-centered-norm state-pair theorem. Their values are not recomputed or used as evidence for this construction. |

The historical denominator correction in HISTORICAL_UTILITY_DENOMINATOR_ADDENDUM.md:7–27 was also read. It corrects unique-state language; none of those empirical counts is evidence or a sample size for CU. No payload or saved numerical state was opened.

Within these explicitly searched/read sources, no earlier completed statement was found with the same conjunction: identical V and predictions, identical centered per-ID norms and moments, all eight active contributions, and opposite strict immediate ordering for IDs0/1. This is a bounded local distinction, not novelty certification or independent-original credit.

## Final supporting-document check

The actual SOURCE_INTERFACE.md, DEDUP.md and NEXT_DIAGNOSTIC.md were also read in full. **PASS**, with no blocking finding. Their hashes are bound in the JSON companion. SOURCE_PINS.json and the parent's source-only AST comparison receipt were read. Independently, a full textual diff of the two pinned numerics snapshots and two pinned engine snapshots confirms the claimed relevant correspondence: numerics differs only by returning the already-computed correctness mask; engine adds binding/execution/metadata changes while preserving candidate_event and the immediate/recovered endpoint subtractions. This is a text comparison, not an execution-equivalence proof. The four copied Python-source hashes were recomputed and agree with the source pins.

The final bounded local comparison also included the complete copied round2 CLAIMS.md, round3 FORMALIZATION_INTERFACE.md:190–207, and targeted duplication/newborn/utility passages in MECHANISM_RESULTS.md. The round3 note specifically warns that the old Adam obstruction cannot be transferred to an interface that observes the completed continuation. DEDUP.md preserves the distinction: CU omits hidden activations for an immediate endpoint and does not claim an obstruction after observing a continuation. The duplication/newborn material concerns optimizer transformations or finite updates, which CU does not perform. The supporting note correctly treats CU1 and CU4 as elementary algebra and the package's related claims as not four independent originality/coverage credits.

NEXT_DIAGNOSTIC.md is only a proposed separately authorized development-checkpoint diagnostic. Its log-space formula, per-checkpoint pair denominators, missingness/failure retention, all-unit versus eligibility-specific summaries and dependency warning are coherent. It explicitly requires a floating error policy and charges extraction/forward/copy/storage work; it does not adopt the activation envelope as a ranker or assert efficiency/recovery guarantees. No diagnostic implementation or execution was reviewed or performed.

## Findings and limits

- PASS: source sign, physical deletion, full optimizer/ID fields, tanh realization, all-active witness and observation-interface boundary.
- PASS: distinction from DG1–DG4 and the earlier Adam first-moment result.
- Scope clarification requested, saved by owner, and read in final note line 52: explicitly say pairwise reversal is not global-minimum reversal. The existing formulas already imply this limitation.
- Unproved: literal float64 atanh realization/equality/order, source validation execution, fixed-seed reachability, real-data incidence, recovered order, controller choice or gate acceptance, practical superiority, runtime savings, formal proof completeness and literature priority.

## Files read and accounting

Full decisive reads: current PROOF_NOTE.md and final supporting documents listed above; task source/TASK_REQUEST.txt; prior deletion_gauge PROOF_NOTE.md, SOURCE_INTERFACE.md and RESULT_STATUS.json; ADAM_STATE_OBSTRUCTION.md; relevant source ranges above; historical utility definition ranges and its complete denominator addendum. CONTROL's current ownership/task section and RESUME07's theory section were inspected. A broad filename inventory and targeted local text search located these sources; truncated aggregate output was followed by targeted untruncated reads for decisive passages.

The machine-readable companion binds actual inspected hashes and the final note hash after its clarity edit. Eighteen shell read/hash/search/diff/time invocations in total are recorded through final handoff: ten initial reads, two proof/gate reads, an intermediate output hash, four supporting-document/source comparisons, and one final output size/hash command. The full text-diff command returns status1 because differences exist, not because a numerical test failed. No interpreter, target/NumPy import, numerical/scalar check, learner, data payload or test was executed. The full assigned **180-second local-command allocation is charged conservatively**, including finalization commands; tool-reported tiny shell times are not used as end-to-end timing. Wall timestamps are observation records, not CPU time. Both output files are restricted to this reviews directory.
