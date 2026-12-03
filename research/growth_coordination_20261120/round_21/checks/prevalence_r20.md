# How much of the earlier north-meter score difference came from predicted prevalence?

On the 2,351 north readings withheld from the Round 20 masked, delayed learner, observed-reading growth saved **224.10 nats** against complete-only growth. Matching each month's total predicted north-busy events assigns **137.13 nats** of this saving to the change in that total and **86.97 nats** to the remaining differences across hours. Against the observed-reading stump bank, the same grower **lost 92.56 nats**. The monthly total accounted for 76.74 nats of that loss. This historical precursor uses only forecasts issued for Elliott Bay in January–August 2026 and their original north assessment. [Original evaluation](../../round_20/evaluation/RESULTS.md) · [Original withheld-meter endpoint](../../round_20/checks/withheld_north.md)

## What the comparison holds fixed

Let G be the observed-reading grower and C either complete-only growth or the observed-reading bank. For each issue, sum each model's north-busy probabilities across **all intended hours**, including hours later missing or administratively withheld. Holding the original C probabilities fixed, add a common constant to their log odds until the adjusted probabilities sum to G's issued total. Write this forecast as C@G. Independently shift G to C's total to obtain G@C. Each fitted constant uses issued probabilities alone. For interior probabilities the sum is continuous and strictly increasing in the offset, so the match is unique. A common odds shift preserves each model's ranking and its original ties within that month.

For either evaluation subset let L denote total binary log loss. The original difference is L(G) − L(C). There are two paths between the same forecasts.

| Path | Contribution of predicted prevalence | Residual contribution across hours |
|---|---|---|
| Change the monthly total first | L(C@G) − L(C) | L(G) − L(C@G) |
| Change the hourly forecasts first | L(G) − L(G@C) | L(G@C) − L(C) |

Each row adds to the original difference. The reported components average the two paths equally. On the masked delayed withheld comparison against complete-only growth, changing the total first assigns −140.89 nats to prevalence and −83.21 to the residual. Changing the hourly forecasts first assigns −133.37 and −90.73, respectively. Both paths are preserved for every month, including exact agreements. [Monthly contributions](prevalence_r20.csv)

## Results on the two original cohorts

All values are grower loss minus comparator loss, in nats. Negative favors the grower. The 2,351-hour cohort is genuinely withheld from the masked learner. For the natural-feedback learner, those same hours form a matched evaluation cohort, and their readings arrived under its ordinary release clock. The 5,590-hour cohort contains all naturally known north readings, including the 2,351. The source recorded zero north-busy outcomes in both cohorts.

| Feedback | Release | Comparator | 2,351 hours total | Prevalence | Residual | 5,590 hours total | Prevalence | Residual |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Masked | Delayed | Complete-only tree | −224.10 | −137.13 | −86.97 | −498.30 | −317.21 | −181.09 |
| Masked | Delayed | Observed-reading bank | +92.56 | +76.74 | +15.82 | +223.62 | +164.28 | +59.33 |
| Masked | Prompt | Complete-only tree | −298.78 | −200.90 | −97.88 | −677.35 | −451.31 | −226.04 |
| Masked | Prompt | Observed-reading bank | +24.99 | +18.69 | +6.30 | +68.02 | +49.10 | +18.91 |
| Natural | Delayed | Complete-only tree | −224.52 | −148.22 | −76.29 | −525.23 | −340.78 | −184.45 |
| Natural | Delayed | Observed-reading bank | +97.42 | +70.97 | +26.45 | +207.90 | +151.23 | +56.67 |
| Natural | Prompt | Complete-only tree | −302.23 | −205.16 | −97.07 | −688.10 | −460.59 | −227.51 |
| Natural | Prompt | Observed-reading bank | +24.52 | +17.42 | +7.09 | +65.95 | +47.71 | +18.25 |

The residual includes differences in the spread of probabilities, even if the models rank every hour identically. For two quiet readings, forecasts (0.1, 0.9) and (0.4, 0.6) have identical rankings and the same predicted total of one, yet the first incurs 0.981 more nats because its high-probability miss is costly. Matching the total over every intended hour also permits differences in the total assigned to a particular subset. On this all-negative north endpoint the residual therefore cannot establish discrimination between busy and quiet readings, a southbound event rate or exclusive-hit coverage.

## Reproduction and cost

The script verified all 96 original joint-vector commitments for the three arms across 32 public issues, reconstructed the north marginal as P(10)+P(11), adjusted both directions for each comparison and opened the separately verified north assessment only after all shifts were fixed. The original probability sum and matched sum, offset, numerical residual and iteration count are retained for every shift. For example, in the 744-hour masked delayed August issue, complete-only growth predicted 487.46834 busy hours and observed-reading growth predicted 478.94961. Shifting the complete-only log odds by −0.170397 matched the latter total.

Of 128 shift vectors, 24 already matched totals and 104 required a numerical solve. Bisection used 5,269 dense vector evaluations, or 3,856,368 row evaluations. The maximum absolute discrepancy was 5.69 × 10⁻¹⁴ predicted events against a tolerance of 2 × 10⁻¹² per issue. The floating-point transformations introduced no order reversals or new ties. One run spent 0.93 s reading and verifying forecasts, 0.20 s computing and checking shifts, and 0.12 s reading the assessment and scoring. These are offline diagnostics with original predictions held fixed and exclude output serialization.

From the repository root run `.venv/bin/python research/growth_coordination_20261120/round_21/checks/prevalence_r20.py`. [Code](prevalence_r20.py) · [Issue sums, offsets, paired paths and timings](prevalence_r20.json) · [Monthly scores and both decompositions](prevalence_r20.csv)
