# What produced the Spokane loss difference?

Under the amended two-month release scenario, protected growth saved **91.187 nats** against single-slot repair. Serving the warm anchor alongside the chosen second term **cost 80.200 nats** compared with serving the second term alone. The one-slot choices inherited from protected growth saved **171.387 nats** against repair. Under prompt release the signs reversed. Serving both terms saved 133.893 nats, while the inherited one-slot choices cost 686.541 nats. [Registered identity](coexistence.md) · [Numerical results by clock, month, occupancy and served IDs](coexistence_public_results.json)

The original registered Spokane transfer has no score. The City edition mixed hourly and subhourly timestamps in May 2022. The amended retrospective analysis withheld all 744 affected warm labels and preserved their issues. On each clock, the 2023–2024 holdout had 17,540 issued hours, 15,585 settled hours, 2,474 high-volume events and 1,955 missing labels. Both release clocks use assumed month-start publication cutoffs. [Original outcome](../evaluation/registered_outcome.json) · [Supplemental registration](../evaluation/SUPPLEMENTAL_REGISTRATION.md) · [Sealed execution receipt](../evaluation/execution_receipt.json)

| Clock and protected slots | Issued | Settled | Protected minus one-slot shadow | Shadow minus repair | Protected minus repair |
| --- | ---: | ---: | ---: | ---: | ---: |
| Delayed, anchor alone | 1,416 | 1,416 | 0.000 | 0.000 | 0.000 |
| Delayed, both occupied | 16,124 | 14,169 | +80.200 | −171.387 | −91.187 |
| Prompt, anchor alone | 744 | 744 | 0.000 | 0.000 | 0.000 |
| Prompt, both occupied | 16,796 | 14,841 | −133.893 | +686.541 | +552.648 |

The shadow retains the protected anchor while its second slot is empty. Once that slot is occupied, it uses the protected policy’s actual second term alone, on the same issued base probability. This measures the direct effect of including the anchor on those forecasts. The shadow inherits its choices from the two-slot policy and has no search of its own. Training an independent one-slot selector could lead to different choices. Cumulative losses for protected, shadow and repair were 3,719.309, 3,639.109 and 3,810.496 nats under delayed release, and 4,305.295, 4,439.187 and 3,752.647 under prompt release. [All served-ID histories](coexistence_public_results.json) · [Registered policy comparisons](../evaluation/RESULTS.md)

The clock totals conceal changes in direction. Under delayed release, including the anchor reduced loss in 11 months, raised it in 11 and made no difference in two. In September 2023 the protected second term and the repair term were identical, so the entire 32.425-nat saving came from including the anchor. In September 2024 including it cost 41.548 nats. Under prompt release, including the anchor saved 157.113 nats in September 2023, yet the one-slot choice cost 204.725 nats that month. The actual two-slot forecast therefore lost 47.612 nats to repair. Every hour’s issued shadow probability and signed loss contributions are available, with blank loss fields for missing outcomes. [Hour-level audit](coexistence_public_hours.csv.gz)

<details>
<summary>Contributions on all 24 issued panels, in nats</summary>

“Both” is protected minus shadow. “Choice” is shadow minus repair. Their unrounded sum equals the primary difference for the month.

| Month | Settled | Delayed both | Delayed choice | Prompt both | Prompt choice |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2023-01 | 744 | 0.00 | 0.00 | 0.00 | 0.00 |
| 2023-02 | 672 | 0.00 | 0.00 | +73.39 | −107.72 |
| 2023-03 | 743 | +29.41 | −56.22 | +72.84 | +3.18 |
| 2023-04 | 720 | +35.95 | −70.79 | +45.99 | −10.38 |
| 2023-05 | 744 | −5.73 | −7.50 | −38.38 | +23.25 |
| 2023-06 | 720 | +0.52 | −19.41 | −23.66 | +0.39 |
| 2023-07 | 744 | +11.07 | +1.79 | −4.87 | +22.81 |
| 2023-08 | 744 | +8.15 | −11.41 | +74.35 | +13.12 |
| 2023-09 | 720 | −32.43 | 0.00 | −157.11 | +204.73 |
| 2023-10 | 744 | −13.92 | 0.00 | −96.82 | +114.34 |
| 2023-11 | 719 | −2.60 | 0.00 | −77.24 | +81.07 |
| 2023-12 | 744 | −24.19 | +9.13 | −109.28 | +140.41 |
| 2024-01 | 338 | +11.12 | +1.23 | +15.78 | −10.12 |
| 2024-02 | 261 | +3.94 | +1.89 | +6.21 | −1.23 |
| 2024-03 | 743 | +15.38 | −1.30 | +6.80 | −4.39 |
| 2024-04 | 720 | +10.67 | −0.07 | +35.16 | −13.99 |
| 2024-05 | 744 | −4.09 | −0.08 | +8.39 | +0.56 |
| 2024-06 | 720 | −18.47 | −0.08 | −20.88 | +12.48 |
| 2024-07 | 744 | −15.40 | +1.94 | −17.55 | +13.89 |
| 2024-08 | 744 | +36.98 | +1.55 | +92.68 | +33.26 |
| 2024-09 | 709 | +41.55 | −0.22 | +94.31 | +34.15 |
| 2024-10 | 161 | −2.81 | −0.02 | −13.81 | +17.32 |
| 2024-11 | 199 | −2.35 | −4.15 | −12.54 | +15.97 |
| 2024-12 | 744 | −2.55 | −17.66 | −87.64 | +103.44 |

</details>

The adapter verified the forecast, issue and dictionary hashes against the completed execution receipt, checked both clocks’ target timestamps and outcomes, and matched all issued anchor, protected and repair probabilities exactly. Across either clock the largest discrepancy between the two per-hour contributions and the loss difference computed directly from the archived forecasts was 3.2 × 10⁻¹⁵ nats or less. The fixture also covers an empty anchor, deletion and missing labels. [Reproduction code](coexistence_public.py) · [Fixture receipt](coexistence_public_fixture.json)
