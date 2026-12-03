# Directly proposing an interaction on an evolving bank

**On the registered Fremont comparison, the direct pair correction increased loss by 111.574 nats relative to the global correction.** Across 4,775 withheld hourly readings under two-month feedback, the global correction accumulated 1,594.991 nats and the direct pair 1,706.566. Global minus direct was −0.02337 nats per reading. Both classes contributed to the loss, −61.977 nats on 2,574 busy hours and −49.597 on 2,201 quiet hours. The direct pair ranked 11th of 14 policies. The quarter calendar ranked first at 1,473.363 nats. All 4,775 withheld readings were measured. [Fremont scores and all 13 comparators](fremont/RESULTS.md) · [Field registration](PROTOCOL.md)

| Site and scored window | Delay | Held-out hours | Global loss | Direct pair loss | Global minus direct | Direct rank | Best baseline |
|---|---:|---:|---:|---:|---:|---:|---|
| Fremont 2015–16 | 2 months | 4,775 | 1,594.991 | 1,706.566 | −111.574 | 11 | Quarter calendar |
| Fremont 2015–16 | 1 month | 4,775 | 1,395.224 | 1,415.248 | −20.024 | 8 | Original bank |
| Thomas Street 2024–25 | 2 months | 4,125 | 1,522.210 | 1,568.190 | −45.980 | 9 | Month calendar |
| Thomas Street 2024–25 | 1 month | 4,125 | 1,466.295 | 1,466.295 | 0 | 5, tied | Month calendar |

On delayed Fremont feedback, staged growth beat direct pair by 89.707 nats and the bare bank beat it by 100.314. Direct pair beat the immediately fitted fixed pair by 284.887. The held-out mean probability for direct pair was 0.546 against an observed rate of 0.539. Its Brier score was 0.10777, versus 0.10126 for global. [Direct comparisons](fremont/direct_comparisons.csv) · [Calibration](fremont/calibration.csv)

## Admissions, rejections and shift decisions

The delayed Fremont learner’s first review proposed hour ≥19 crossed with weekday. There were 351 candidate stumps and pairs, 95 with enough support in every leaf. In 2,156 later released confirmation hours, the pair beat the served incumbent by 16.48 nats, the refitted global by 13.32 and the two component stumps by 7.77 and 6.60. It entered service in June 2015. On that month's 216 held-out readings it lost 17.51 nats against its preceding state. The topology stayed for the remaining 19 months, including one offset refit. Prompt Fremont instead admitted hour ≥7 crossed with weekday from September 2015. [Original proposals, support and decisions](fremont/MECHANISM.md)

Under delayed Thomas Street feedback, hour ≥12 crossed with Sunday entered service in November 2024. Its 2.355-nat advantage over the Sunday component just cleared ln(10), about 2.303. It lost 6.08 nats in its first held-out issue versus the preceding state. On prompt feedback the direct learner retained one global leaf throughout. At the May 2024 opening the proposed pair beat the incumbent by 12.108 nats and its second component by 9.032, but its 1.732-nat gain over the first component fell short. The prompt direct and global policies issued equal forecasts. [Thomas Street review ledger](thomas/MECHANISM.md) · [All Thomas comparators](thomas/RESULTS.md)

Each plan selected the top floor(H/10) hours in each of the 24 months, for 1,746 scheduled hours. The table reports the number of selected hours with at least 25 recorded A passages. Each direct-minus-global hit bound is a point. Fremont had three naturally missing scored A readings outside the audit sample. Both policies treated those hours identically in the primary loss extension. Its full-calendar gain was −426.672 nats. Thomas had every scored A reading. Historical publication times and staffing effects are unavailable. [Fremont shift outcomes](fremont/shift_coverage.csv) · [Thomas shift outcomes](thomas/shift_coverage.csv) · [Monthly and missing-label bounds](fremont/shift_gains.csv)

| Site | Delay | Direct pair busy hits | Global busy hits | Difference |
|---|---:|---:|---:|---:|
| Fremont | 2 | 1,687 | 1,703 | −16 |
| Fremont | 1 | 1,692 | 1,707 | −15 |
| Thomas Street | 2 | 1,438 | 1,448 | −10 |
| Thomas Street | 1 | 1,471 | 1,471 | 0 |

## Costs and custody

On delayed Fremont, median standalone issuance cost was 8.550 µs per scored hour for bank plus direct pair, 1.729 µs for bank plus global and 0.639 µs for the bare bank. Release cost was 1.750, 0.765 and 0.603 µs per scored hour, respectively. The immediately fitted pair cost 21.562 µs per issued hour. The bank and calendar were measured once as shared infrastructure and inside each standalone replay. Three timed passes and a separate allocation trace preserved the original issue hashes. Each site report includes the actual fit, rejected-candidate, routing and shadow work. [Fremont costs](fremont/costs.csv) · [Thomas costs](thomas/costs.csv) · [Source packaging work](source/packaging_costs.json)

Both evaluations reused the historical editions, masks, clocks and observed outcome distributions studied in Round 23. They are development-site evidence for the newly specified residual policy. The incoming bank reproduced all 140,224 warm and scored site-clock forecasts bit for bit, including all 70,160 scored forecasts. A separate numerical reconstruction of the fixed bank from its 2,871 experts agreed within 7.13 × 10⁻¹⁴ on every target marginal. Original forecasts, challenger and component prices, label-free fitting inputs and raw measurements remain separately indexed. [Pinned sources and original-bank verification](source/README.md) · [Public numerical seal](implementation_lock.json) · [Reproduction instructions](REPRODUCTION.md) · [Independent verification](verification.json)

The independent verifier reproduced 841,344 original policy joint/scalar forecasts, 539,907 confirmation-role scalars, 12,144 historical candidate rows and all 66 gate dispositions across the two sites. It checked 4,914 period-by-policy-pair comparisons and 97,776 schedule assignments per site. Two fresh field replays also reproduced 58 deterministic files byte for byte and repriced every current policy. The two versions of a synthetic service-test fixture produced identical trajectories; both are recorded in the custody addendum. [Independent audit](verification.json) · [Clean replay receipts](reproduction.json) · [Fixture custody](service_custody_addendum.json)
