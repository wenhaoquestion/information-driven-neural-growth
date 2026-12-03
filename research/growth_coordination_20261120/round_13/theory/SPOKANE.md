# When did the protected Spokane forecast beat every single entry?

On the supplemental delayed replay, the two occupied terms together beat all 1,421 single-entry forecasts by at least \(\ln 10=2.302585\) nats in **4 of 22 served months**. They beat both of their own one-term ablations by that margin in **10 of 22**. On the prompt clock, the counts were **0 of 23** and **5 of 23**. A single fixed entry chosen in hindsight beat protected growth over the pooled occupied months on both clocks. These are retrospective comparisons of issued marginal log loss. The original registered primary outcome is unavailable because the source edition contained subhour observations in the warm period. [Original outcome](../evaluation/registered_outcome.json) · [Supplemental registration](../evaluation/SUPPLEMENTAL_REGISTRATION.md)

## Pooled occupied exposure

Each clock issued 24 scored months in 2023–2024. The first two delayed months and the first prompt month served only the warm anchor and are outside this diagnostic. Every occupied month had some valid outcomes. The fixed-single comparator may select one full-dictionary ID after seeing all outcomes on the stated exposure, then must retain it for all those months. The monthwise comparator may select a fresh best ID in hindsight each month.

| Quantity | Two-month delay | One-month delay |
|---|---:|---:|
| Occupied months | 22 | 23 |
| Intended / valid hours on those months | 16,124 / 14,169 | 16,796 / 14,841 |
| Issued protected loss, nats | 3,326.858 | 4,008.648 |
| Best fixed single loss, nats | 3,204.547 | 3,299.786 |
| Best fixed single minus protected | −122.311 | −708.861 |
| Sum of monthwise-best single losses minus protected | −425.795 | −1,025.827 |
| Warm anchor alone minus protected | +227.018 | +147.281 |
| Current residual alone minus protected | −80.200 | +133.893 |
| Issued single-slot repair minus protected | +91.187 | −552.648 |
| Issued fixed warm two-term control minus protected | −21.166 | −170.039 |

Positive differences favor the served protected forecast. The pooled best fixed single on both clocks is ID 1179, offset \(+0.5\) on the product of the signed hour-at-least-22 and month-at-least-February predicates. Its forecast uses each clock's own seasonal base as originally issued. The delayed protected policy beat the deployed repair policy on these months while losing to this hindsight fixed entry and to the actual fixed warm two-term control. [Issued dictionary](../evaluation/domain.json) · [Execution receipt](../evaluation/execution_receipt.json)

## Monthly gains on served forecasts

For \(G=h+A+B\), columns \(A-G\) and \(B-G\) give the losses with logits \(h+A\) and \(h+B\), respectively, minus the loss at \(G\). “Best−G” uses the minimum loss among all 1,421 original single entries, including empty and all offsets on the anchor pair. The ID in parentheses is the lowest original ID within \(10^{-10}\) nat of the minimum to accommodate calendar aliases. Gains use the actual minimum before formatting. A dash means that the clock served only its anchor. Valid-hour counts are common to both clocks. Values are nats.

| Month | Valid hours | Delayed \(A-G\) | Delayed \(B-G\) | Delayed best−G (ID) | Prompt \(A-G\) | Prompt \(B-G\) | Prompt best−G (ID) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2023-02 | 672 | — | — | — | 34.331 | −73.391 | −97.509 (1) |
| 2023-03 | 743 | 26.810 | −29.409 | −49.220 (1) | 36.726 | −72.839 | −92.348 (1) |
| 2023-04 | 720 | 34.838 | −35.954 | −56.931 (1) | 106.752 | −45.986 | −45.986 (1) |
| 2023-05 | 744 | 13.229 | 5.729 | 2.057 (494) | 28.989 | 38.384 | −4.882 (494) |
| 2023-06 | 720 | 7.490 | −0.517 | −8.799 (838) | 40.700 | 23.655 | −4.408 (838) |
| 2023-07 | 744 | 28.287 | −11.066 | −28.831 (1224) | 58.539 | 4.866 | −35.632 (1224) |
| 2023-08 | 744 | −6.886 | −8.145 | −13.769 (943) | −74.348 | −74.348 | −92.802 (943) |
| 2023-09 | 720 | 57.636 | 32.425 | **20.298** (1) | −90.689 | 157.113 | −90.689 (1) |
| 2023-10 | 744 | 7.357 | 13.923 | −10.482 (1) | −46.891 | 96.819 | −46.891 (1) |
| 2023-11 | 719 | −12.330 | 2.597 | −18.833 (1180) | −23.163 | 77.242 | −25.093 (1180) |
| 2023-12 | 744 | 14.175 | 24.192 | −6.751 (1) | −52.713 | 109.283 | −52.713 (1) |
| 2024-01 | 338 | 5.998 | −11.121 | −22.573 (4) | 29.398 | −15.783 | −15.783 (4) |
| 2024-02 | 261 | 4.259 | −3.938 | −7.065 (1236) | 12.036 | −6.209 | −6.211 (1236) |
| 2024-03 | 743 | 16.772 | −15.377 | −18.386 (1299) | 63.050 | −6.797 | −11.069 (1299) |
| 2024-04 | 720 | 64.215 | −10.667 | −10.667 (1) | 94.884 | −35.163 | −35.163 (1) |
| 2024-05 | 744 | 42.070 | 4.088 | −0.383 (1299) | 75.003 | −8.387 | −12.991 (1299) |
| 2024-06 | 720 | 10.802 | 18.466 | −11.744 (1223) | 43.018 | 20.878 | −9.283 (1223) |
| 2024-07 | 744 | 15.756 | 15.396 | −24.091 (1168) | 48.153 | 17.548 | −21.708 (1168) |
| 2024-08 | 744 | −60.840 | −36.984 | −79.120 (1279) | −92.683 | −92.683 | −134.444 (1279) |
| 2024-09 | 709 | −68.958 | −41.548 | −88.215 (554) | −94.306 | −94.306 | −140.719 (554) |
| 2024-10 | 161 | 6.637 | 2.810 | **2.810** (1) | −8.662 | 13.812 | −8.662 (1) |
| 2024-11 | 199 | 5.688 | 2.351 | **2.351** (1) | −7.562 | 12.542 | −7.562 (1) |
| 2024-12 | 744 | 14.016 | 2.549 | **2.549** (1) | −33.280 | 87.642 | −33.280 (1) |

Delayed May 2023 beat every single by 2.057 nats, just below the threshold. All four delayed threshold crossings had the same lowest-ID monthwise best comparator, ID 1. Two occurred on incomplete panels, with 161 of 744 and 199 of 719 intended rows valid in October and November 2024. Selecting exposure by actual occupancy makes the pooled comparison conditional on this policy's installation history. Each month's two-term forecast was already fixed when its own labels arrived. The unknown joint law of hourly outcomes and settlement eligibility would be needed for a likelihood-test error interpretation. The counts above have only their observed loss interpretation. [All-singles diagnostic and assumptions](EVIDENCE.md)

## Reproduction

The checker verifies the implementation run's SHA-256 receipts for the compressed panel ledger, issue events and full dictionary, and the registered supplemental amendment seal. It reconstructs the 37 signed calendar features from the archived local timestamp and every offset from its original ID. It verifies each scored panel's probability hash, including the stored bank and shadow probabilities, then reproduces the protected, anchor, repair, fixed and immediate served probabilities on **all intended rows** with maximum absolute difference zero. On occupied issues it computes each single-entry loss twice, using the original base logits and an independent odds-update formula. Only nonmissing outcomes enter the loss. An issue with zero valid rows would retain its exposure and contribute no threshold crossing. The checker also prints the per-month anchor and residual IDs. [Runnable checker](check_spokane.py) · [Forecast and source registration](../evaluation/SUPPLEMENTAL_REGISTRATION.md)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_13/theory/check_spokane.py
~~~
