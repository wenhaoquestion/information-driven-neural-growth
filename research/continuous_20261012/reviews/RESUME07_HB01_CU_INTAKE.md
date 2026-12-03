# RESUME07 HB01 — independent centered-utility intake

Decision: **PASS for the frozen CU1–CU4 scoped manual theory package.** No kernel credit, scientific experiment acceptance, selector adoption, recovered-utility guarantee, or global research-gate completion follows. The original task requested an immediate strict-order obstruction, which the package satisfies. No blocking correction is needed within that scope.

## Integrity and active authorization

Checked live CONTROL: active, theory assigned R04-T-CENTERED-UTILITY01 under RESUME07; live STOP absent at initial, intermediate and final checks. Historical STOP archives were not treated as live controls. This review only writes this Markdown file and its JSON companion.

Manifest SHA-256 is `e70beacf5f5e3dd0599b2272fc4b16cbb6b3d023632b23b4f871017e7fe3c3bd`. All 37 listed entries match bytes and SHA-256 (492,179 bytes). The complete directory has 39 files and 500,978 bytes, including the manifest and its deliberately excluded freeze receipt. All 11 SOURCE_PINS entries match both the original source file and the copied snapshot. No target was imported, no data/model payload was opened, and no saved test or scalar script was replayed.

The full proof, source interface, both independent Markdown/JSON audits, local comparison, proposed diagnostic, scalar script/result/receipt, resource ledger, freeze receipt and source comparison were read. Decisive original-source passages were checked. A fresh stdlib AST text comparison reproduced all 12 saved comparison dispositions, including the three correctly reported differences (shared_metrics, engine gate, and _utility_model).

## Mathematical and source findings

CU1: exact subtraction of CE gives Delta = u_y + log(sum p_c exp(-u_c)), with u=a(v-mean(v)1). The positive u_y sign is correct; physical removal and centered removal differ only by a common-logit shift. Fixed nonempty evaluation rows permit averaging. This is an immediate endpoint only.

CU2: W=0, finite biases atanh(a), outgoing rows q,2q,3q,...,3q and the specified zero moment/age blocks give a valid real counterpart of the source state interface. All eight contributions are nonzero. Both states have logits (3/2)q at every finite input, the identical complete outgoing matrix, squared centered norms (2,8,18,18,18,18,18,18), optimizer fields, stable IDs and eligibility. State A's first two contributions are q/2 and q/4; B swaps them. At label0, f(s)=log(1+exp(-2s)+4exp(-s)) has strictly negative derivative. Hence I0(A)>I1(A)>0 and I1(B)>I0(B)>0, with no decimal evidence needed. All fields required by the declared mathematical interface are supplied. The source's concrete dtype validation, trained-state reachability and admission are correctly excluded.

CU3: the observation interface explicitly omits hidden activations and incoming parameters. Equal observations with opposite strict 0/1 answers establish the mandatory strict-order obstruction. It does not apply to a rule that observes the full state, abstains, or only needs a global minimizer.

CU4: bounding the exponential average between exp(-max u) and exp(-min u) gives the two-sided CE interval. Its magnitude is at most range(u), which is at most sqrt(2)||u|| by Cauchy–Schwarz. Tanh and triangle inequality give the stated dataset envelope. The bound supplies neither sign nor ranking.

Source mapping was independently checked against e07_numerics.py 76–110, 242–272 and 282–320, and e07_engine.py 16–20, 199–234 and 484–502. The code slices each parameter/moment/age group before immediate evaluation; immediate_delta subtracts the selected model's development CE, whereas recovered_delta subtracts the separately continued model. Candidate admission precedes norm selection. The actual source selector remains raw squared norm; raw and centered norms coincide for these particular mean-zero rows. Event8/step0 is an explicit supplied state, not a claimed training checkpoint.

## The pairwise versus global-minimum boundary is substantive

In the frozen witness, deleting any ID2–7 has harm f(11/8)-f(3/2), smaller than both ID0 and ID1 in BOTH states. Therefore the global argmin set is {2,...,7} in both states. A rule always selecting ID2 is globally optimal on these two examples. The witness proves that centered norm is not a universally correct ranking and that the unique norm minimum ID0 can be suboptimal, but it does not by itself prove that every rule on the restricted observation interface must sometimes choose a nonoptimal global deletion.

This is a real logical boundary, not a wording-only issue. It is not a blocker for the assigned pair-order task because the final proof, result and reviews all state it clearly. It also need not consume a new large research branch: an unregistered reviewer suggestion is to change only the six padding activations to 1/4. Their contributions become 3q/4, the common full coefficient becomes 21/4, and the two first contributions remain 1/2 and 1/4. By the same monotonicity, the unique global minimum becomes ID1 in A and ID0 in B. All eight activations remain in (0,1), predictions/norms still coincide across states, and optimizer/eligibility fields remain unchanged. This proposed strengthening is outside the frozen package and is NOT counted as an accepted original or kernel proof; the owner can independently check it if the global-choice claim is needed.

## Independent reviews, scalar evidence and accounting

The saved math reviewer reader_audit and source reviewer /root/failure_audit independently bind the final proof hash `5c614e5623ada9bcfbd9ec899f9c1b8cef12fed03f294bea12e76b82e7fe8ca1`. Both record the pair/global clarification and PASS the corrected scope. Their content, not just their PASS labels, supports the four checks above. This intake supplies an additional independent source/mathematical check; it does not reclassify manual arguments as Lean results.

The scalar evidence is one stdlib invocation, exit0, reported process duration 0.030561125 seconds, 96 small formula/bound cases. Saved values are I(A)=(0.2942669582593731,0.137274276285123,0.06622228645526018,...), and B swaps the first two. Reported maximum identity residual is 7.771561172376096e-16 and maximum shift residual is 2.498001805406602e-16. These are fixed illustrative scalar calculations, not full source float64 equivalence, checkpoint validation, a dataset sample or empirical frequency. The script was inspected as text and not rerun here.

The owner ledger charges the full separate 1,200-second command/review allowance and preserves the failed prefreeze wall guard. Its 782.785326-second parent wall figure includes reasoning/transport and is not CPU time. The guard exception remains historical evidence; this intake does not erase it or assert that wall timing was continuously measured. The declared allocation components sum to 1,200 and no hidden numerical replay is inferred from the metadata. This intake conservatively charges its own assigned 300 local-command seconds, includes finalization, uses one thread, creates less than 2 MiB, and preserves all historical task charges.

## Recommended next scientific question

Move from another norm counterexample to a signed, activation-aware certified immediate-CE diagnostic: can a source-faithful bound using L_ij = u_ij,y - p_i dot u_ij and class range R_ij establish L_ij <= Delta_ij <= L_ij + R_ij^2/8, then certify a deletion's immediate tolerance or a unique minimum only when dataset-averaged intervals separate? Prove or refute the bound and its exact assumptions, derive abstention conditions, and account for the required activation/logit/label extraction and reductions. Keep rounding, physical-deletion equivalence and total runtime/storage as separate unproved implementation obligations.

This question adds signed predictive/label alignment that CU4 discards. It is distinct from the inspected Round3 recovered-trajectory curvature/allocation bounds, which require finite-fit dynamics; nonetheless the owner should perform a bounded local dedup of immediate-CE screens before proceeding. Do not silently reinterpret the current .002 recovered/controller threshold as an immediate guarantee, adopt a selector, or read outcomes. The work can be a bounded source-only theorem/interface task before any separately admitted development diagnostic. The old NEXT_DIAGNOSTIC proposal is coherent but remains unexecuted and unadopted.

Canonical complete-original count remains 37/233 with one checked refutation and 195 unfinished, as in the CONTROL baseline read for this intake. This package adds zero formal credit and does not change either global gate.
