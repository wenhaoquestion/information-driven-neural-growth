# Round 19 — Finding hours when only one pedestrian direction is busy

**On the registered two-month release clock, the growing tree covered four more exclusive events than root-only refitting at Elliott Bay, with 383 versus 379 observed hits in 2,618 shifts.** All 826 incompletely observed shifts per policy were shared, so the gain is exactly four under every compatible completion of the missing readings. On the registered synthetic law with a changing direction preference across groups, growth gained **140.33 hits per seed** in 1,152 shifts and improved on every one of 24 seeds. The strongest fixed-architecture controls were competitive on both studies. [Registered endpoints](BRIEF.md) · [Independent check of both primary contrasts](checks/primary_issues.json)

Each issue selected the highest-scoring direction at each hour, then the top 10% of hours rounded down. At Elliott Bay an exclusive hit required at least 25 pedestrian passages in the assigned direction and fewer than 25 in the other. Both policies began with the same fitted root and original four-state base. The tree could split, refit or merge up to four leaves. The comparator could refit only the root. Each changed the predicted north share among one-direction-only hours while keeping the probabilities of quiet, both-busy and discordant hours fixed. A new choice had at most four prospective releases to earn ln(10) in cumulative log gain before it could serve. [Tree and release contract](prototype/PROTOCOL.md) · [Public decision protocol](evaluation/OUTCOMES_PROTOCOL.md)

## Elliott Bay, 2023–25

The one-month and two-month feedback schedules are alternative replays of the same 36 monthly issues. Each policy issued for all 26,298 intended physical hours. The table uses exclusive hits on each policy's own complete selected pairs. The bounds give the difference on all selected hours by allowing every joint outcome consistent with the surviving direct readings and using the same physical outcome for both policies.

| Growing conditional tree versus conditional root | Two-month release | One-month release |
|---|---:|---:|
| Complete selected pairs, per policy | 1,792 | 1,794 |
| Exclusive hits, tree / root | 383 / 379 | 387 / 360 |
| Exclusive gain on complete pairs | +4 | +27 |
| Sharp full-schedule gain | **+4 to +4** | **+26 to +28** |
| Complete exclusive gain in 2023 / 2024 / 2025 | 0 / 0 / +4 | 0 / −3 / +30 |
| Exclusive gain on the base's fixed hours, complete (full bounds) | +5 (+4 to +6) | +2 (+1 to +3) |
| Ordinary busy hits on each policy's marginal schedule, complete gain (full bounds) | +3 (+1 to +5) | +5 (+5 to +6) |
| Four-state log loss, tree minus root on complete pairs | −39.858 nats | −43.710 nats |
| Average of the two marginal log losses, summed on complete pairs, tree minus root | +36.071 nats | +16.588 nats |

The absolute delayed totals could be 383–966 for growth and 379–962 for root. Their difference is identified because every changed assignment was completely observed. On the prompt clock, two hours could change the difference depending on their missing readings. Altering direction on 32 shared delayed hours contributed one net hit, and replacing 215 hours contributed three. Crossing the two original hour sets with both direction rules gives a second attribution that allows direction to matter on replaced hours. Averaged across the two orders of change, direction contributed 2.5 hits and hour selection 1.5 delayed, versus 14.5 and 12.5 on prompt complete pairs. [Original schedules and bounds](evaluation/RESULTS.md) · [Attribution definition](checks/decision_attribution.md) · [Public attribution results](checks/decision_public.md)

Growth earned the most observed exclusive hits among the 13 public policies under delay. On prompt release, the marginal-score root recorded 388 versus growth's 387 on slightly different sets of complete shifts. The pooled calendar had the lowest delayed complete-pair joint loss (18,087.31 nats), and the 2,871-function fixed stump bank had the lowest prompt loss (17,296.15). The bank beat growth's joint loss by 28.79 and 31.50 nats, respectively. For exclusive hits, growth minus bank had full bounds of −57 to +91 under delay and −101 to +123 under prompt release. Favorable results against the registered root therefore establish a more specific comparison than a ranking of all policies. [All policy outcomes and denominators](evaluation/RESULTS.md)

Growth installed two splits on each clock, first serving a split in October 2024 under delay and August 2024 under prompt release. Compared with the best historically fitted unsplit parent on their first months of service, the two delayed splits saved 5.049 and 6.081 nats. The two prompt splits saved 0.372 and lost 0.174. The first delayed split had earned only 0.444 nats beyond its fitted parent during confirmation. A crossing against a stale incumbent can include a benefit from refitting that parent. [Original split comparisons](evaluation/split_parent.csv) · [Why the gate can favor a split](theory/NOMINATION.md)

## What the controlled laws distinguish

Each seed had 24 warm panels and 192 scored panels of 64 physical hours, with six shifts per scored panel. The five laws used common random draws within a seed. Where the law changed, the change began on scored panel 33. Entries below are tree-minus-root realized exclusive hits, with paired seed means and approximate 95% intervals from 1.96 standard errors. Heterogeneous direction was the prespecified primary law. [All five controlled comparisons](prototype/results/tables.md)

| Change | Two-block release | One-block release |
|---|---:|---:|
| Direction preference varies with one feature | +140.33 [132.64, 148.03] | +136.62 [128.40, 144.85] |
| Same direction shift everywhere | −7.25 [−12.10, −2.40] | −1.92 [−7.06, 3.23] |
| Hidden two-feature interaction | +12.46 [−5.36, 30.27] | +6.54 [−9.20, 22.28] |
| Both-busy traffic increases | −3.88 [−8.85, 1.10] | −8.58 [−14.27, −2.90] |
| Stationary | +0.50 [−5.26, 6.26] | −8.46 [−14.75, −2.17] |

On the primary delayed law, tree and root averaged 591.25 and 450.92 hits. The known generating probabilities gave a gain of 138.14 expected hits [133.21, 143.07]. The symmetric hour/direction attribution assigned 90.58 realized hits to changing hours and 49.75 to changing directions. The fixed stump bank averaged 592.79 hits, 1.54 more than growth. On the prompt clock growth led the bank by one hit. A diagnostic supplied with the relevant predicate averaged 594.83 under delay, and the true-probability schedule averaged 604.08. For the hidden interaction, only four delayed seeds ever served the full required topology. The exact correction appeared on just 18 of 3,840 changed issues. On the stationary law, accepted delayed splits lost 23.44 nats in aggregate against their fitted unsplit parents on first service. [Paired schedules and controls](prototype/README.md) · [Independent attribution](checks/decision_controlled.md) · [Hidden-interaction paths](theory/HIDDEN_PATHS.md) · [Structural service](prototype/results/structural_report.md)

## What incomplete measurement and model choice allow us to conclude

At Elliott Bay 17,882 hours had both readings, including 2,494 north-only busy, 169 south-only busy, 8,507 both busy and 6,712 both quiet. Of the other hours, 5,638 had only a north reading, four had only a south reading and 2,774 had neither. Complete coverage rose from 3,203 hours in 2023 to 5,942 in 2024 and 8,737 in 2025. The City records a hardware replacement in summer 2024 without an exact date. The archive retained a 476-hour run of directly reported zeros in 2025 and excluded both directions on 21 inconsistent totals. No missing reading was filled from the combined total. The full-schedule bounds describe possible values consistent with these records. Neither clock measures a causal effect of staffing or equipment replacement. [Source audit](evaluation/source/README.md) · [Scoring and bounds](evaluation/OUTCOMES_PROTOCOL.md)

For these trees, joint log-loss differences equal conditional direction-loss differences on complete discordant pairs. The marginal score evaluates a distinct target and can rank the same forecasts differently. Under the delayed fitted base and a fixed observation mask, the 5,642 single-direction readings could contribute 9.18 units of local Fisher information beyond 160.44 from complete pairs, about 12.74% of the gap to ideal full measurement. A retrospective check on 32 actual grow/root reviews found that scoring surviving bits could reject one delayed split earlier. Two terminal reviews remained open at their original stop. This check holds original nominees fixed. Value on a subsequently re-learned path and any outcome-dependent sensor failure remain unresolved. [Score identity](theory/SCORES.md) · [Model-based information](checks/partial_information.md) · [Surviving-meter protocol](checks/observed_evidence_protocol.md) · [Original review comparisons](checks/observed_evidence.json)

The fully observed Thomas Street predecessor illustrates a separate limitation. Replacing the independence product with the joint quarter table reduced delayed joint loss by 1,170.95 nats in 2024–25 and 476.36 nats in January–August 2026. It nevertheless recorded 563 versus 573 exclusive hits earlier and 221 versus 221 later. Both models had the same marginals and chose the same direction at each hour. Their dependence assumptions changed which hours crossed the budget cutoff. [Thomas Street predecessor](checks/dependence_thomas.md)

## Cost and verification

On the primary synthetic law under delay, growth scored about 73,530 historical candidates per seed versus 582 for the root. Both peaked at 70,528 retained numeric bytes including warm history. Serial later-issue medians were 134.4 versus 67.4 µs per 64-hour panel. At Elliott Bay the delayed tree scored 26,272 candidates versus 308 for root, with 215 eligible split locations and 144 rejected for lack of discordant examples in both children. Median issue costs, including the calendar and amortized commissioning, were 0.617 versus 0.589 µs per physical hour. Costs vary with hardware and workload, and schedule ranking is charged separately. [Controlled costs](prototype/costs.md) · [Public standalone costs](evaluation/standalone_costs.json)

The independent primary check reproduced the two decisive contrasts from archived predictions and outcomes. A clean controlled run reproduced all five numerical archives byte for byte, and the public replay reproduced 19 deterministic files. The field result supports a small, identified delayed gain over conditional root refitting at this site. The much larger controlled gain applies when a changing direction preference is visible to a single split. [Primary audit](checks/primary_issues.py) · [Controlled replay](prototype/reproduction.json) · [Public replay](evaluation/reproduction.json)
