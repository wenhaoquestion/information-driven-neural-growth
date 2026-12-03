# Which historical Elliott Bay readings could narrow the hit contrast?

The 2023–25 delayed growing-tree versus root comparison is already exact at **+4 exclusive hits**. Its prompt counterpart could be resolved with **four individual direction readings at two hours**. The growing-tree versus fixed stump bank comparisons are less well identified. Guaranteeing their exact differences would require **263 readings under delayed release or 339 under prompt release**, if the missing measurements could be recovered. [Original schedules](../../round_19/evaluation/schedule.csv.gz) · [Original results](../../round_19/evaluation/RESULTS.md)

## Guaranteed remaining width

Each policy originally selected 2,618 directional shifts across 36 months. One unit of hypothetical verification reveals whether one previously unmeasured direction crossed the original 25-passage threshold at an intended hour. Already accepted bits are free. The metric is the **smallest worst-case width** (upper minus lower, in hits) after at most K readings, allowing queries to depend on answers. The actual interval's location after verification depends on the bits found.

| Release and comparison | Complete-pair hit difference | Initial sharp interval | K=0 | 1 | 2 | 5 | 10 | 25 | 50 | 100 | Readings for exact difference |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Delayed, grow − root | +4 | [+4,+4] | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Prompt, grow − root | +27 | [+26,+28] | 2 | 2 | 1 | 0 | 0 | 0 | 0 | 0 | 4 |
| Delayed, grow − bank | +16 | [−57,+91] | 148 | 147 | 146 | 143 | 138 | 123 | 107 | 82 | 263 |
| Prompt, grow − bank | +11 | [−101,+123] | 224 | 223 | 222 | 219 | 214 | 199 | 174 | 124 | 339 |

**Prompt grow − root.** The two unresolved hours were June 4, 2025, at 21:00 and 22:00 Seattle time. Growth alone scheduled southbound at 21:00. Root alone scheduled northbound at 22:00. A combined-total mismatch invalidated both direction readings at each hour under the original quality rules. For an exclusive hit, the selected direction must be busy and its counterpart quiet. One direct reading can rule out the hit, but another possible answer leaves it open. Two readings at the same hour guarantee a one-hit reduction in width. The annual paired intervals were [0,0] in 2023, [−3,−3] in 2024 and [+29,+31] in 2025.

**Grow − bank.** Under delayed release, 33 hours need only the missing south reading to remove one hit of width, including one hour when both policies selected opposite directions. Another 115 hours have both readings unavailable and only one policy scheduled. Resolving each of those requires both readings in the worst case. The prompt comparison has 109 one-reading hours, including five opposite-direction selections, and 115 two-reading hours. An optimal allocation first resolves one-reading hours, then resolves two-reading hours in pairs. The 2024 records account for most of these queries.

| Year | Delayed grow − bank interval | One-reading / two-reading hours | Prompt grow − bank interval | One-reading / two-reading hours |
|---|---:|---:|---:|---:|
| 2023 | [−1,0] | 0 / 1 | [−3,+2] | 4 / 1 |
| 2024 | [−68,+79] | 33 / 114 | [−109,+110] | 105 / 114 |
| 2025 | [+12,+12] | 0 / 0 | [+11,+11] | 0 / 0 |

## Independent reconstruction

For each pair of schedules, the program joins original assignments to the direct meter bits for all 26,298 physical hours. At each hour it enumerates the joint states consistent with the accepted readings, then calculates growth's exclusive-hit indicator minus the control's on the **same state**. Equal assignments cancel even when both readings are absent. Summing the hourly minima and maxima reproduces all four original full-period bounds and all 12 annual bounds. The complete-pair contributions also reproduce the original observed differences.

For each ambiguous hour, the code enumerates its possible reading sets, partitions feasible states by the answers, and records the largest remaining interval width for each set. A budget-allocation dynamic program minimizes the sum of these local widths over hours. For each archived ambiguous hour, the code verifies that at least one compatible state preserves the worst width for *every* local reading set simultaneously. Choosing such a state at each hour supplies a joint worst case even for an adaptive audit. A fixed allocation reaching the dynamic program's bound supplies the matching guarantee. This uses the original unconstrained completion rule across hours. No missing outcome value is assigned to the actual archive.

The JSON identifies every actionable hour by offset timestamp, original readings and reason flags, both policy assignments, possible contributions and which direction readings suffice. It includes every integer budget and annual frontiers. The inputs are the pinned Round 19 assessment-mask, schedule and result files with verified reproduction hashes. This is a historical measurement feasibility calculation. It gives no evidence that recoverable meter records exist and estimates no outcome for 2026. Run `python3 research/growth_coordination_20261120/round_20/checks/audit_frontier_control.py` from the repository root. [Actionable hours and all budgets](audit_frontier_control.json) · [Code](audit_frontier_control.py)
