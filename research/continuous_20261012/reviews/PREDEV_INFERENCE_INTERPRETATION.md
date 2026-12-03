# Prospective interpretation of the frozen development decisions

Task PREDEV-INFERENCE-01 • 2026-10-15  
**Disposition: two reporting clarifications; no new blocker, criterion, arm, seed or hold.** Both global gates remain unmet. This is a source interpretation table, not a new experiment protocol.

The exact inputs are bound in [the companion JSON](PREDEV_INFERENCE_INTERPRETATION.json). The main [development protocol](../../../experiment_line_20261011/round4/cost_contract/DEVELOPMENT_PROTOCOL_v1.md) has SHA-256 **869bcd6cb4f8f22217dbfefd9a322d3c8424cccbadf12fab5b85a340903f536e**; its [R1 addendum](../../../experiment_line_20261011/round4/cost_contract/revisions/r1/DEVELOPMENT_PROTOCOL_ADDENDUM_R1.md) has SHA-256 **a20f8c51560aee3e6c308c33f4344df7044d286bdd5ef1007ceb14fb23053964**.

## Fixed statistical interpretation

For the four specified seeds, define \(d_i=\mathrm{CE}_{candidate,i}-\mathrm{CE}_{screened,i}\) and \(q_i=\mathrm{CE}_{scratch,i}-\mathrm{CE}_{candidate,i}\). For either four-element contrast \(z\), the prescribed paired interval is
\[
[\bar z-t_{0.975,3}s_z/2,\ \bar z+t_{0.975,3}s_z/2],
\qquad s_z^2=\tfrac13\sum_{i=1}^4(z_i-\bar z)^2.
\]
The denominator is four **paired seed differences**, not eight arm observations, development rows or neurons. Keep the prescribed two-sided 95% endpoints; do not substitute a different one-sided interval after observing results. This is algebraic unpacking of protocol line 20, not an independent coverage theorem.

These are exploratory summaries for the fixed seeds, dataset, selected procedure and inherited development history. They do not establish independent-dataset replication, generalization, isolated causal growth effects, or nominal-coverage assumptions absent from the protocol. The earlier [development failure review](../../../theory_line_20261011/round4/cost_contract_review/DEVELOPMENT_FAILURE_REVIEW.md), lines 24–30, already makes that limitation explicit; protocol lines 3, 11–14 and 24 preserve it. No new seed or split repairs exposure.

## Two concrete reporting risks

**“Scratch equivalence” is too strong.** Protocol line 24 requires only the upper endpoint of \(q\) to be at most .005, together with the scratch cost criterion. This bounds scratch's disadvantage in one direction; no lower endpoint restriction establishes two-sided closeness. Report **“scratch margin-noninferiority plus cost route met”**. Preserve the existing inequality; add no equivalence test or second threshold.

**The scratch route cannot accompany a feasibility pass.** Let \(C,S>0\) be the cohort mean complete-fitting proxies for candidate and matched-width scratch, and \(r=C/S\). Feasibility requires \(r\le23/20\). Scratch's cost rule \(S/C\le17/20\) instead requires \(r\ge20/17\). Since \(400>391\), \(20/17>23/20\). Therefore a scratch-route success necessarily fails candidate feasibility on cost. The open interval \((23/20,20/17)\) meets neither cost route. These are implications of lines 22–24, not changed thresholds.

Both rules use **ratios of means** (equivalently ratios of sums). An average of per-seed ratios is another statistic and cannot be substituted. Feasibility and the separately stated routes should be reported as separate flags; feasibility failure must not suppress a favorable scratch result. Any feasibility failure still closes this candidate's rollout at the frozen setting (line 26).

## Outcome table

**Scientific reporting authority:** the complete-cohort outcome rows below describe accepted scientific results only after successful certification of the complete planned attempt, including all required unit diagnostics. Before certification, fitting summaries are internal audit evidence. A failed or unknown scientific child/utility attempt is quarantined; closed fitting stages alone do not authorize a new accepted primary result or scientific release. This is the existing [HB10 outcome policy](HB10_E05_OUTCOME_POLICY_v1_EN.md), lines 13–16 and 36, SHA-256 **79200101ac9f35aa826e1978ed2245d3b9266ed5dcc739f4627904471e79cf45**. It adds no gate or statistical condition.

Here “feasibility” means the full conjunction in line 22: failure-free complete fitting, upper \(d\) endpoint ≤.005, \(C/S\le1.15\), no greater mean returned parameter count than screened, at least two trajectories accepting both edit types, and lower mean fitting proxy than screened. “Dynamic route” means lower \(q\) endpoint >.005 and \(C/S\le1.15\). “Scratch route” means upper \(q\) endpoint ≤.005 and \(S/C\le.85\).

| Fitting outcome | Accurate report and existing consequence |
| --- | --- |
| Incomplete/interrupted/numerically failed cohort | Incomplete. Preserve charges and evidence; no complete-case primary result, replacement seeds or automatic utility launch. |
| Feasibility passes; dynamic route passes | Both development criteria met. No whole-project or generalization conclusion follows. |
| Feasibility passes; dynamic route fails | Feasibility only. Useful-dynamic superiority is unestablished; scratch route cannot also pass. |
| Feasibility fails; dynamic route passes | Separate dynamic-route criteria met, but another feasibility requirement failed. Close this candidate's rollout and report both findings. |
| Scratch route passes | Candidate feasibility necessarily fails. Report the scratch margin-noninferiority/cost result; close the candidate rollout. Do not call it equivalence. |
| Feasibility fails; neither route passes | Candidate feasibility failed; neither separate route established. This does not establish equality or absence of benefit. |
| Fitting completes; utility stage is later interrupted | Retain raw fitting artifacts and any internal fitting summary **for audit only**. The overall attempt and utility stage are incomplete/quarantined. Surviving closed fitting stages do not authorize a new accepted primary/scientific result or release; do not claim all-unit completion. |

For **every complete failure-free fitting cohort**, including all feasibility-failure rows, the prescribed all-unit diagnostics remain required before complete planned-attempt certification. R1 lines 7–11 explicitly resolve that trigger. A favorable quality contrast cannot waive an unfavorable cost/size/edit-use condition or reopen tuning. A pass does not automatically authorize another experiment.

Boundary wording matters: upper \(d=.005\) passes that noninferiority component; lower \(q=.005\) fails the strictly-greater dynamic rule; upper \(q=.005\) passes the scratch quality component if its cost rule also passes. Failing a superiority criterion can reflect insufficient separation from the margin; it does not establish the opposite route or zero effect.

## Scope retained from earlier reviews

The .002 unit threshold remains a descriptive fixed-model intervention endpoint. Neurons are not independent replicates, and their rows do not enlarge the four-seed interval denominator. No arbitrary candidate/scratch neuron pairing is justified. [PREDEV_UNIT_INTERPRETATION](PREDEV_UNIT_INTERPRETATION.md) already covers the full endpoint scope; [PREDEV_COST_INTERPRETATION](PREDEV_COST_INTERPRETATION.md) already covers proxy versus operational resources and discovery accounting. Those reviews are not repeated here.

No contradictory numerical threshold rule was identified in the protocol: the apparent scratch/feasibility tension resolves by reporting the separate branches. The concrete wording risk is the overstrong “equivalence” label and the possibility of suppressing routes after feasibility failure. This guidance changes no rule or admission and does not audit a future analysis implementation. The protocol supplies no joint-coverage claim for the conjunction of screen requirements.

CONTROL was active; STOP and STOP.json were absent at 2026-10-15 08:19:58 UTC. Only metadata/text reading, hashing and these two reports were performed; no metrics/results/data, target imports, tests, numerical scripts, models or compilers were accessed/executed. No external statistical theorem or literature claim is relied upon.

