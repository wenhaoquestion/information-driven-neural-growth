# The parent hurdle on the Mountains to Sound Trail

On the historical site that motivated the hurdle, requiring a split to beat its refitted parent **lost 2.587 nats** under two-month feedback. Both policies could fall back to the parent. On 142 withheld busy hours the guarded policy gained 5.035 nats, while on 7,632 quiet hours it lost 7.622. Its probabilities equaled the unguarded policy on all 887 unknown audit hours, so the full-cohort loss difference is fixed. Under one-month feedback the hurdle **lost 10.584 nats**. This supplementary replay was registered after the Chief Sealth source audit and after the earlier Mountains to Sound branch results were known. It is a development-site comparison. [Registration](predecessor_protocol.md) · [Sealed issues](predecessor_issuance.json) · [Scored contrasts and bounds](predecessor_results.json)

| Guarded gain over unguarded with fallback | Two-month delay | One-month delay |
|---|---:|---:|
| Measured held-out west, nats | −2.587 | −10.584 |
| Per measured held-out reading | −0.000333 | −0.001361 |
| Busy / quiet contribution | +5.035 / −7.622 | +4.265 / −14.850 |
| Sharp bounds, all 8,661 held-out hours | [−2.587, −2.587] | [−157.905, −10.405] |
| All 31,385 measured west hours | −18.273 | −40.895 |
| First forecast difference, Seattle local time | August 1, 2018 at 08:00 | February 1, 2018 at 00:00 |
| Months / issued hours with different forecasts | 8 / 3,034 | 47 / 16,296 |
| Measured held-out hours with different forecasts | 800 | 3,694 |

With two-month feedback every difference occurred from August 2018 through March 2019. Contributions in chronological order were −0.584, +1.437, +0.837, +0.995, −1.449, −1.282, −1.255 and −1.286 nats. With prompt feedback the annual contributions were −9.745, +2.370, +0.844 and −4.052. Five months had no known audit reading. Their missing outcomes contribute uncertainty when the forecasts differ. [All 48 months per comparison](predecessor_months.csv) · [Original source coverage](../../round_21/evaluation/source/README.md)

## The fallback and fixed alternatives

| Held-out west loss, nats | Two-month delay | One-month delay |
|---|---:|---:|
| Guarded, with fallback | 587.967 | 552.080 |
| Unguarded, with fallback | 585.380 | 541.496 |
| Guarded, no fallback | 714.139 | 584.852 |
| Unguarded, no fallback | 585.380 | 541.496 |
| Original whole-nominee ln(10) | 603.841 | 523.585 |
| Archived fixed stump bank | **532.397** | **509.065** |
| Archived refittable root | 560.301 | 532.194 |
| Archived quarter / pooled / month / rolling calendars | 635.025 / 626.722 / 636.828 / 753.538 | 628.481 / 623.638 / 635.712 / 668.191 |

Within the guarded pair, parent fallback improved measured performance by 126.172 nats delayed and 32.772 prompt. The two unguarded variants issued identical west probabilities. With fallback disabled, the guard lost 128.759 delayed and 43.356 prompt. The previous ln(10) gate scored worse than the guarded-with-fallback policy by 15.874 delayed and better by 28.495 prompt. The fixed stump bank and the refittable root both beat the guarded primary on both clocks. [All measured class scores and pairwise comparisons](predecessor_results.json)

| Original split reviews · T / P / I dispositions | Delayed | Prompt |
|---|---:|---:|
| Guarded, with fallback | 1 / 4 / 4 | 1 / 4 / 10 |
| Unguarded, with fallback | 2 / 0 / 4 | 3 / 0 / 8 |
| Guarded, no fallback | 1 / 0 / 10 | 1 / 0 / 16 |
| Unguarded, no fallback | 2 / 0 / 4 | 3 / 0 / 8 |
| Original ln(10) | 4 / 0 / 4 | 3 / 0 / 5 |

T means the proposed split entered service, P the historically fitted parent entered service and I the incumbent continued. Every split choice in this replay was nonterminal. On the guarded delayed path, four split reviews would have chosen T under the unguarded rule on that same history. All four chose P. On the guarded prompt path, five such reviews chose P four times and I once. These matched-history actions explain how the deployed trees could diverge. The full loss values include each deployment's subsequent searches, confirmations and service. [Issued trees, releases and dispositions](predecessor_actions.jsonl.gz)

## Costs and reproducibility

On the delayed clock, the guarded and unguarded primary paths ranked 47,617 and 42,365 candidates, priced 16 and 11 split-confirmation stages and closed 9 and 6 split reviews. The additional parent computation after probability-array reuse covered 14,541 and 8,711 forecast rows and 6,623 and 3,984 loss rows. On the prompt clock the corresponding candidate counts were 113,398 and 55,161, stages 28 and 17, new parent forecast rows 11,660 and 7,989, and new parent loss rows 8,926 and 6,118. Both primary policies require parent predictions for fallback. The additional incremental comparison is one subtraction of already available losses on each consumed split stage. Work counts reflect each policy's own later history. The no-fallback unguarded and original heads also produced separately counted audit-only parent forecasts. Native accounting includes the subsequent three-function service comparisons. [Per-arm operation counts, bytes, commissioning and one-pass timings](predecessor_costs.json)

The issuer ran the five registered heads once on each clock with the locked model and the permanent-outage learner tape. Each clock consumed 96 original base panels and 96 first-due or terminal feedback panels, containing 70,112 hours apiece. The first 35,056 commissioned the heads and the next 35,056 formed the scored window. Every original auxiliary vector, direct west base, feature matrix and release matched its Round 21 commitment. All 192 full-precision west and four-state forecast commitments for the ln(10) control matched the original A-support issues, including commissioning. The forecast and action files were sealed before the separate scorer opened the assessment file. The fixed bank, root and calendars were read from their original forecast archive. To check the scores without retraining, run the scorer against these sealed files. [Single-pass issuer](predecessor_issue.py) · [Score-only reader](predecessor_score.py) · [All issued binary and joint arrays](predecessor_forecasts.npz) · [Artifact and model digests](predecessor_issuance.json)
