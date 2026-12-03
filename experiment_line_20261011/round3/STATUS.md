# Round 3 status

2026-10-11. Completed exploratory compact-control study, independently reconstructed. Both digit test sets remain exposed. Questions addressed separately: growth-path value at the same final width, and compact architecture discovery under charged search budgets. Archived cached/screened/grow-only references were reused.

All round1 (558) and round2 (739) manifest entries pass independent verification. New work is confined to round3. Executed 72 conditional-width tuning trials, a 30-start/38-segment budget search, 2 smoke runs and 24 unique pilot models (48 reporting aliases). All selections and model/source locks precede repeated test evaluation. All 136 records and 427 checkpoint metrics are independently reconstructed; zero training failures. A premature selector invocation failed before producing any selection and is preserved separately.

Primary Q1: same-width scratch minus screened CE +0.007132, descriptive 95% interval [-0.028352,+0.042616], fit/checkpoint work ratio 0.681136 at exactly matching shape. Primary Q2 selected width24 at 22.233356B search cost within 22.309159B budget; CE difference +0.021188, interval [-0.007081,+0.049456], width ratio 1.613445 and fit work ratio 1.233396. Both fail the frozen +0.005 consistency criterion; grid also fails compactness. Higher fixed-model accuracy does not replace CE.

Decision: compact controls did not erase the observed dynamic CE/size/cost tradeoff, but wide uncertainty does not prove growth-path value. Preserve the unresolved result; stop controller tweaks on exposed tests and do not scale automatically. REPORT.md specifies the minimum independently sourced next evaluation. One-off versus amortized discovery costs and task-only versus historical q-development allocations are explicit.

New metered work 208.401666B, model-stage wall time 62.430s, maximum process RSS 74.24MB. Existing single-thread CPU runtime only. See [English report](REPORT.md), [Chinese decision](DECISION_ZH.md), [review](review/REVIEW.md), [results](RESULTS.json) and [formalization interface](FORMALIZATION_INTERFACE.md).
