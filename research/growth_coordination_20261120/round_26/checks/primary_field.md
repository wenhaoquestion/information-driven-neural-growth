# Independent field audit of protected forecasts

The 2019–20 Broadway archive supplies **2,976 measured northbound audit readings in 4,175 intended hours**. There were 66 busy readings, 2,910 quiet readings and 1,199 hours absent from the captured source. Of the quiet readings, 849 were recorded zero counts. An intended audit hour with no accepted count has an unknown outcome. The primary comparison is uniform-mixture loss minus casewise-cap loss on the two-month clock. [Independent reconstruction](primary_field.py) · [Machine-readable audit](primary_field.json) · [Registered estimand](../evaluation/OUTCOMES_PROTOCOL.md)

| Site and scored period | Audit dates | Intended audit hours | Measured busy | Measured quiet | Unknown |
|---|---:|---:|---:|---:|---:|
| Broadway 2019–20 | 174 | 4,175 | 66 | 2,910 | 1,199 |
| Broadway 2017–18 transfer | 173 | 4,151 | 87 | 4,063 | 1 |
| Fremont 2015–16 transfer | 199 | 4,775 | 2,574 | 2,201 | 0 |

All 17,516 fresh warm hours match the previous Broadway physical assessment, including the missing reading in January 2017. Both accepted directional labels were exposed during the new warm period. The 2019–20 response starts after that preserved edition ends. Later revision of the earlier source period remains unknown. Of all 17,540 intended fresh scored hours, 12,453 had accepted A and B, 9,477 A labels were released and all B labels were hidden. Recomputing the date hash on each 2019–20 local date assigned 50 busy / 1,870 quiet / 432 absent audit hours in 2019 and 16 / 1,040 / 767 in 2020. [Source registration](../evaluation/source/PROTOCOL.md) · [Fresh capture receipt](../evaluation/source/broadway/source_receipt.json) · [Inherited source editions](../evaluation/source/transfers.json)

## Original forecast prices

**The fresh two-month gain was +0.157551 nats on the 2,976 measured readings, or +0.00005294 nat per measured reading.** Casewise saved log loss on the measured subset. Its sharp full-audit interval includes gains and losses. Absolute prices below use natural logs on valid withheld A. Each gain is uniform minus casewise loss. The two transfers reuse the exact earlier issues, and their outcomes were known before Round 26. [All 22 absolute prices, ranks and contrasts](primary_field.json) · [Fresh issued transforms](../evaluation/broadway_2019/transform_receipt.json) · [Independent reconstruction code](primary_field.py)

| Cohort and clock | Uniform | Casewise | Measured gain | Busy gain | Quiet gain | Sharp full-audit gain |
|---|---:|---:|---:|---:|---:|---:|
| New Broadway delayed | 152.529835 | 152.372284 | +0.157551 | 0 | +0.157551 | [−13.486609, +0.304250] |
| New Broadway prompt | 155.802621 | 155.612952 | +0.189669 | 0 | +0.189669 | [−17.255379, +0.587403] |
| Older Broadway delayed | 197.048263 | 197.048263 | 0 | 0 | 0 | [0, 0] |
| Older Broadway prompt | 188.133233 | 188.133233 | 0 | 0 | 0 | [0, 0] |
| Fremont delayed | 1,608.942353 | 1,612.346633 | −3.404280 | −30.728637 | +27.324357 | [−3.404280, −3.404280] |
| Fremont prompt | 1,373.153790 | 1,379.915396 | −6.761607 | +1.443494 | −8.205100 | [−6.761607, −6.761607] |

On each fresh clock the grown forecast differed from the bare bank on 2,927 hours, including 551 intended audit hours. Only 96 of those audit hours were measured. All 96 were quiet in December 2020. The other 455 fell in September through November, with zero measured audit readings in each month. Another 744 absent audit hours had identical primary forecasts. For each missing hour the checker adds the smaller or larger of its two possible signed gains to the measured total. Assigning the corresponding label separately on each hour attains either endpoint. The fresh secondary, hourly-common minus subset-common, tied on measured readings on both clocks. On the full audit its bounds are [−0.0000843440, +0.0000006829] delayed and [−0.0000664065, +0.0000005771] prompt. [Monthly bounds and original memberships](primary_field.json)

The fresh casewise policy ranked ninth of 22 on both clocks. The monthly calendar had the lowest measured loss, 142.01432 nats delayed and 142.00796 prompt. Full growth, at 151.25249 and 155.10429, also beat casewise. Casewise saved 0.22586 nats relative to the bare bank on each clock. Older Broadway had zero exposure to any of the transforms. Fremont was adverse on both clocks, and the quarter calendar and bare bank were respectively the strongest delayed and prompt comparators. [All original field comparisons](primary_field.json)

## Break-even and scheduled shifts

The weighted calculation orients the outcome toward the full-growth forecast. At changed hours the uniform-minus-casewise gain equals w(Y′−t), where w is the increase in oriented log odds and t is the ratio of the increased quiet-event loss to w. Summing this equality uses the original unrounded probabilities. The rates below divide by the total w. The measured window’s margin predicts its own gain sign, subject to that window’s observed outcomes. [Derivation and prespecified comparison](directional_protocol.md) · [Year, class and endpoint calculations](primary_field.json)

| Cohort / clock | Changed measured audit hours / months | Weighted observed | Weighted break-even | Difference |
|---|---:|---:|---:|---:|
| New Broadway delayed | 96 / 1 | 1.000000 | 0.948645 | +0.051355 |
| New Broadway prompt | 96 / 1 | 1.000000 | 0.951185 | +0.048815 |
| Older Broadway, each clock | 0 / 0 | Undefined | Undefined | Undefined |
| Fremont delayed | 3,863 / 19 | 0.109682 | 0.113209 | −0.003527 |
| Fremont prompt | 840 / 4 | 0.184617 | 0.256640 | −0.072023 |

The registered cross-study comparison puts the delayed controlled band margin at +0.221717 and fresh Broadway at +0.051355, a difference of +0.170363. Broadway’s rate is conditional on the 96 measured, positively weighted hours. [Controlled reconstruction](primary_controlled.json) · [Directional protocol](directional_protocol.md)

The fresh casewise and uniform schedules assigned the same directions and hours under each design. Both allocated 1,746 shifts, 1,240 measured and 506 unknown. With delayed feedback each had 258 measured hits for northbound busy and 257 for exclusive busy in the assigned direction. With prompt feedback these were 256 and 272. The sharp paired hit difference was [0, 0] for both designs on both clocks, since any completion changes both policies together. Older Broadway schedules also tied. Delayed Fremont recorded 1,691 casewise against 1,703 uniform A-busy hits and 195 against 208 exclusive hits. Prompt Fremont recorded 1,707 each and 230 each. These are counter readings under fixed historical schedules. [Assignments, coverage and attainable bounds](primary_field.json)

## Verification scope

The checker validates 96 original issues per site, including warm issues, on both native and transformed panels. It checks all 18 native and four transform commitments in each issue, validates the original release masks and matches each transfer panel to its R25 digest. The evaluator’s transform code is never imported. An independent projection, an analytic hourly maximum and a bisection over the sorted adverse movements reconstruct the four issued A probabilities with a maximum observed absolute discrepancy of 1.12 × 10⁻¹⁶ across all three cohorts (test tolerance 2 × 10⁻¹²). It verifies bank conditional preservation, both attainable binary excesses, each per-issue maximum and the top-K sum. It rebuilds both shift plans from unrounded original probabilities and the timestamp/field tie rule. All paired bounds use the same feasible outcome for the shared physical hour. [Reproducible code](primary_field.py) · [Transfer digests](../evaluation/source/transfers.json)

All six independently reconstructed score tables now agree with the published outcomes, including all 132 absolute clock–policy prices and ranks, signed primary and secondary scores, class contributions and attainable missing-label bounds. Across the three cohorts the checker matched **460,768 original shift assignments** by design, rank, hour and direction. It also matched the corresponding known hits and sharp paired hit bounds. [New Broadway official prices](../evaluation/broadway_2019/results.json) · [Prior Broadway official prices](../evaluation/broadway_2017/results.json) · [Fremont official prices](../evaluation/fremont_2015/results.json)

The evaluator’s clean replays passed on all three cohorts. The independent reader checked every recorded digest against its original local file, covering 18 fresh files and 11 per transfer. [New Broadway clean receipt](../evaluation/broadway_2019/reproduction.json) · [Prior Broadway clean receipt](../evaluation/broadway_2017/reproduction.json) · [Fremont clean receipt](../evaluation/fremont_2015/reproduction.json)
