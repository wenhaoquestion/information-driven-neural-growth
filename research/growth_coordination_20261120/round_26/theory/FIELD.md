# Field exposure, bounded forecasts and scheduled hits

**Casewise saved 0.158 nats over uniform on fresh Broadway’s 2,976 measured audit hours with delayed feedback.** Both sealed field predictions for this window failed. The measured gain was positive, and the issued probabilities coincided on 83.3124% of all intended hours, below the predicted 90%. The complete-audit gain can have either sign once the 1,199 missing observations are included. [Sealed predictions](PREDICTIONS.md) · [Fresh Broadway scoring receipt](../evaluation/broadway_2019/results.json)

| Site and clock | Measured / intended audit hours | Uniform minus casewise, nats | Sharp complete-audit gain | Quiet / busy contributions | Exact equal / all intended |
|---|---:|---:|---:|---:|---:|
| Fresh Broadway delayed | 2,976 / 4,175 | +0.157551 | [−13.486609, +0.304250] | +0.157551 / 0 | 14,613 / 17,540 |
| Fresh Broadway prompt | 2,976 / 4,175 | +0.189669 | [−17.255379, +0.587403] | +0.189669 / 0 | 14,613 / 17,540 |
| Earlier Broadway delayed | 4,150 / 4,151 | 0 | [0, 0] | 0 / 0 | 17,516 / 17,516 |
| Earlier Broadway prompt | 4,150 / 4,151 | 0 | [0, 0] | 0 / 0 | 17,516 / 17,516 |
| Fremont delayed | 4,775 / 4,775 | −3.404280 | [−3.404280, −3.404280] | +27.324357 / −30.728637 | 3,623 / 17,540 |
| Fremont prompt | 4,775 / 4,775 | −6.761607 | [−6.761607, −6.761607] | −8.205100 / +1.443494 | 14,613 / 17,540 |

## Exposure and availability

On fresh Broadway, January 2019–December 2020, the native learner served a neutral global residual in the first 20 scored months. September–December 2020 received a global logit offset of −0.5 with delayed feedback and −0.25 with prompt feedback. On each clock 14,613 of 17,540 intended probabilities had no correction. All four wrappers partly retained each of the other 2,927 corrections. [Native issue receipt](../evaluation/broadway_2019/native/execution_receipt.json) · [Transform issue receipt](../evaluation/broadway_2019/transform_receipt.json)

Fresh Broadway had 12,453 measured A observations among 17,540 intended hours and 2,910 quiet and 66 busy observations on its audit dates. February and July 2019 and July–November 2020 had no valid audit observations. Among the four months with growth, only December 2020 supplied any measured audit hours, all 96 of them quiet. Their positive gain accounts for the entire primary. With delayed feedback missing labels can move the quiet subtotal between +0.157551 and +0.304250 nats, and the busy subtotal between −13.644161 and zero. Each complete-audit bound assigns one feasible label per missing hour to both forecasts on their original paths. [Scores by month and class](../evaluation/broadway_2019/score_groups.json.gz)

The historical Broadway control has zero exposure. On both clocks the original grower and bare bank issued identical A probabilities at all 17,516 intended hours in 2017–18. All four transforms therefore copy the bank, regardless of the audit mask or the missing hour's outcome. Fremont supplies a different control. Its original grower changed 13,917 of 17,540 probabilities over 19 months with delayed feedback and 2,927 over four months with prompt feedback. Full growth raised measured audit loss above the bare bank by 100.314 and 23.047 nats, respectively. This earlier adverse comparison motivated the new transforms. [Earlier Broadway aggregates](../../round_25/evaluation/broadway/results.json) · [Earlier Fremont aggregates](../../round_25/evaluation/fremont/results.json)

For a nonzero move and interior probabilities, the adverse proportional change satisfies 0 < s < 1. The casewise weight min(1, a/s) therefore exceeds the uniform weight a. In exact arithmetic, equality of the two issued probabilities is equivalent to zero movement by the original grower. An equality count for the *stored* probabilities also needs to accommodate rounding. Distinct scores can induce the same ranking, and different schedules can record the same hit count. A worst-case loss bound on a specified schedule compares the two forecasts on those same hours.

When a month's served correction is one constant logit offset, full growth is a strictly increasing function of the bank probability q. Each common-weight forecast preserves that order. The casewise cap also does, since its lower and upper endpoints are strictly increasing affine functions of q and clipping takes only minima and maxima of strictly increasing functions. With exact arithmetic and the same tie key, the bank, full growth and all four transforms then have identical A-busy schedules even when growth changes every probability. Exclusive-direction schedules additionally depend on the original joint conditionals.

## Loss on the same hours and hits on each schedule

On fresh Broadway the hourly- and subset-common policies tied on measured audit loss while issuing different probabilities on 2,183 delayed and 1,464 prompt hours. Their sharp complete-audit gain intervals were [−0.00008434, +0.00000068] and [−0.00006641, +0.00000058] nats, respectively. The subset theorem covers any selection with at least the monthly K. Seven fresh monthly audit sets were empty and one nonempty set fell below K. Summing the actual prices on all measured audit hours gives 4.574181 nats for delayed subset-common, versus realized excess −0.172720 relative to the bank. Earlier Broadway had zero price on every set. [Fresh same-hour budgets](../evaluation/broadway_2019/same_set_budgets.csv.gz)

| Site and clock | Total shifts per design | A-busy hits, casewise / uniform | Exclusive hits, casewise / uniform | Sharp hit-gain bounds, A / exclusive |
|---|---:|---:|---:|---:|
| Fresh Broadway delayed | 1,746 | 258 / 258 | 257 / 257 | [0, 0] / [0, 0] |
| Fresh Broadway prompt | 1,746 | 256 / 256 | 272 / 272 | [0, 0] / [0, 0] |
| Earlier Broadway delayed | 1,744 | 380 / 380 | 530 / 530 | [0, 0] / [0, 0] |
| Earlier Broadway prompt | 1,744 | 380 / 380 | 534 / 534 | [0, 0] / [0, 0] |
| Fremont delayed | 1,746 | 1,691 / 1,703 | 195 / 208 | [−12, −12] / [−13, −13] |
| Fremont prompt | 1,746 | 1,707 / 1,707 | 230 / 230 | [0, 0] / [0, 0] |

These are measured hits. The fresh delayed A-busy schedules selected exactly the same 1,746 hours and both had 506 unknown assignments, yielding individual complete-hit bounds of [258, 764] and a sharp difference of zero. On prompt Fremont the exclusive plans shared just 1,724 assignments, and both retained [230, 231] individual hit bounds. The same unknown observation contributed identically to both, fixing the hit difference at zero. [Fresh scheduling results](../evaluation/broadway_2019/results.json) · [Earlier Broadway scheduling results](../evaluation/broadway_2017/results.json) · [Fremont scheduling results](../evaluation/fremont_2015/results.json)

On delayed Fremont casewise fully retained 4,922 corrections and partly retained 8,995. Its excess audit loss over the bare bank was +6.095042 nats, compared with +100.314029 for full growth and +2.690763 for uniform. Both sealed Fremont inequalities held on this previously studied case. On the casewise A schedule alone, casewise actually saved 9.982132 nats over the bank. Its all-label worst excess on those very hours was 18.325918. Its schedule nevertheless captured 12 fewer busy hours than uniform’s schedule. [Fremont same-hour budgets](../evaluation/fremont_2015/same_set_budgets.csv.gz)

## Relative to the controls

Absolute entries are measured withheld A losses in nats. Each cell shows delayed / prompt. The month calendar led both fresh Broadway assessments. Full growth had a greater advantage over the bare bank than any protected variant on that window.

| Issued policy | Fresh Broadway | Earlier Broadway | Fremont |
|---|---:|---:|---:|
| Bare bank | 152.598 / 155.839 | 197.048 / 188.133 | 1,606.252 / 1,372.177 |
| Full domain-aware direct | 151.252 / 155.104 | 197.048 / 188.133 | 1,706.566 / 1,395.224 |
| Uniform | 152.530 / 155.803 | 197.048 / 188.133 | 1,608.942 / 1,373.154 |
| Casewise | 152.372 / 155.613 | 197.048 / 188.133 | 1,612.347 / 1,379.915 |
| Hourly common | 152.425 / 155.676 | 197.048 / 188.133 | 1,611.086 / 1,376.720 |
| Subset common | 152.425 / 155.676 | 197.048 / 188.133 | 1,611.089 / 1,376.731 |
| Original direct | 151.252 / 155.104 | 197.048 / 188.133 | 1,706.566 / 1,415.248 |
| Staged, either menu | 151.252 / 155.104 | 197.048 / 188.133 | 1,616.858 / 1,395.224 |
| Domain-aware immediate pair | 175.982 / 168.151 | 225.820 / 202.949 | 2,069.537 / 1,653.097 |
| Original immediate pair | 174.411 / 167.271 | 224.851 / 200.076 | 1,991.453 / 1,577.426 |
| Immediate three-band | 175.567 / 169.494 | 225.430 / 202.949 | 2,109.059 / 1,664.555 |
| Immediate stump | 168.626 / 165.205 | 220.127 / 195.299 | 2,008.551 / 1,645.908 |
| Global-only residual | 151.252 / 155.104 | 197.048 / 188.133 | 1,594.991 / 1,395.224 |
| Guarded native | 158.200 / 160.386 | 185.434 / 186.160 | 1,542.626 / 1,380.893 |
| Unguarded native | 161.838 / 159.408 | 185.434 / 186.160 | 1,539.867 / 1,377.770 |
| Native root | 152.694 / 155.807 | 187.193 / 190.649 | 1,495.931 / 1,527.633 |
| Native immediate | 155.462 / 157.314 | 196.115 / 190.526 | 1,541.002 / 1,376.753 |
| Quarter calendar | 147.442 / 147.557 | 187.591 / 187.792 | 1,473.363 / 1,402.835 |
| Pooled calendar | 143.481 / 143.330 | 210.183 / 209.114 | 1,687.139 / 1,644.122 |
| Month calendar | 142.014 / 142.008 | 192.877 / 192.569 | 1,500.665 / 1,478.353 |
| Rolling calendar | 392.373 / 390.445 | 441.355 / 427.911 | 3,420.170 / 3,305.202 |

## Cost per intended scored hour

The first two columns are standalone issuance times for the bare bank and fully served growth. The last four are incremental issuance times in microseconds per intended scored hour. Adding one increment to full growth charges the common trajectories once and gives a component-sum estimate for the corresponding wrapper. Each entry uses the median of three timed passes. Releasing labels still costs the same as full growth.

| Site and clock | Bank | Full growth | Uniform extra | Casewise extra | Hourly common extra | Subset common extra |
|---|---:|---:|---:|---:|---:|---:|
| Fresh Broadway delayed | 0.57 | 36.70 | 1.170 | 1.241 | 1.182 | 1.705 |
| Fresh Broadway prompt | 0.56 | 43.87 | 1.095 | 1.147 | 1.130 | 1.586 |
| Earlier Broadway delayed | 0.56 | 64.84 | 0.057 | 0.059 | 0.055 | 0.057 |
| Earlier Broadway prompt | 0.55 | 52.31 | 0.057 | 0.058 | 0.055 | 0.057 |
| Fremont delayed | 1.34 | 20.97 | 5.719 | 5.720 | 5.826 | 8.225 |
| Fremont prompt | 0.57 | 50.71 | 1.252 | 1.242 | 1.280 | 1.809 |

The earlier Broadway native search still incurred its cost while serving the neutral bank. The wrapper's zero-movement path added under 0.06 µs per intended hour. [Fresh Broadway wrapper times](../evaluation/broadway_2019/incremental_costs.json) · [Earlier Broadway wrapper times](../evaluation/broadway_2017/incremental_costs.json) · [Fremont wrapper times](../evaluation/fremont_2015/incremental_costs.json)

The checker reads the evaluator's aggregate score, exposure, risk and timing tables and hash-bound issue summaries. It compares monthly and whole-window prices, reconciles both shifts, and checks all 18 historical controls against their Round 25 scores and A-busy hits on each transfer path. Its output includes the six complete 22-arm rankings, native release costs, wrapper peak traced allocations and same-set budgets. Run `python3 -B research/growth_coordination_20261120/round_26/theory/check_field.py --prices` from the project root. [Aggregate checker](check_field.py)
