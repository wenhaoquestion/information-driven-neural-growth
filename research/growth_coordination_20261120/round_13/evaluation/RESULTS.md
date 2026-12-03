# Spokane Street Bridge under the amended source rule

**The original registered primary has no score.** The original study is unavailable for all nine policies, both clocks, each month and year, and the full window. Both registered City responses contained 2,232 non-hourly timestamps within the 744 hourly slots in May 2022. That violated the original source contract. Before model scoring, a separate amendment kept every warm and holdout forecast, left the 744 warm outcomes unsettled, and preserved the site, years, passage threshold and both release clocks. Every performance, decision and cost result below belongs to the supplemental **Spokane 2017–2024, mixed-resolution hours withheld** replay. [Original outcome status](registered_outcome.json) · [Supplemental registration](SUPPLEMENTAL_REGISTRATION.md) · [Original source failure](source/source_receipt.json) · [Sealed source amendment](source/AMENDMENT.md)

Protected growth saved 91.187 nats against single-slot repair on the supplemental two-month release clock, over 15,585 settled hours in 2023–2024. Under supplemental one-month prompt release it lost 552.648 nats. Lower cumulative natural-log loss is better. [Registration](PROTOCOL.md) · [Official results](results.json)

The lowest-loss delayed policy was two fixed warm terms at 3,633.814 nats. Under prompt release, seasonal calendar had the lowest loss at 3,733.559. Against the two terms selected at the warm cut, protected growth lost 85.495 nats on delayed release and lost 218.423 nats on prompt release.

Both clocks issued 17,540 forecasts for unique local target hours. The counter recorded 2,474 hours with at least 50 bicycle or scooter passages and 13,111 hours below 50. 1,955 target hours had no valid outcome. Every policy issued on those hours. Missing outcomes contribute neither loss nor training feedback. The two clocks simulate historical availability under different issue-time assumptions. Under the delayed clock, keeping the anchor and testing a second term improved on replacing the anchor. Serving the residual selected during warm training was more accurate on both clocks.

## Full deployment and calendar periods

Each difference is protected growth minus the named policy. An entry is an offset applied to the signed product of two predicates from different calendar axes. The protected family retains the warm anchor A and can add at most one residual entry B with a different unordered pair. Repair can replace A with a new single entry. Both gate changes against fresh, previously issued incumbent and challenger probabilities.

| Policy | Delayed loss | Per 1,000 valid | Protected Δ | Prompt loss | Per 1,000 valid | Protected Δ |
| --- | --- | --- | --- | --- | --- | --- |
| Protected growth | 3,719.309 | 238.647 | +0.000 | 4,305.295 | 276.246 | +0.000 |
| Single-slot repair | 3,810.496 | 244.498 | -91.187 | 3,752.647 | 240.786 | +552.648 |
| Fixed warm anchor | 3,946.327 | 253.213 | -227.018 | 4,452.576 | 285.696 | -147.281 |
| Two fixed warm terms | 3,633.814 | 233.161 | +85.495 | 4,086.872 | 262.231 | +218.423 |
| Immediate residual | 3,797.808 | 243.684 | -78.499 | 4,112.216 | 263.857 | +193.079 |
| Full residual bank | 3,918.072 | 251.400 | -198.763 | 4,350.658 | 279.157 | -45.363 |
| Seasonal calendar | 3,738.853 | 239.901 | -19.544 | 3,733.559 | 239.561 | +571.736 |
| Quarter-smoothed calendar | 3,898.587 | 250.150 | -179.278 | 3,870.627 | 248.356 | +434.668 |
| 72-cell calendar | 4,260.788 | 273.390 | -541.479 | 4,237.111 | 271.871 | +68.184 |

| Target period | Issued | Valid | Missing | ≥50 | Delayed Δ repair | Δ anchor | Δ two fixed | Prompt Δ repair | Δ anchor | Δ two fixed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2023–2024 | 17540 | 15585 | 1955 | 2474 | -91.187 | -227.018 | +85.495 | +552.648 | -147.281 | +218.423 |
| 2023 | 8758 | 8758 | 0 | 1291 | -148.192 | -170.605 | +57.128 | +244.397 | -18.232 | +235.425 |
| 2024 | 8782 | 6827 | 1955 | 1183 | +57.005 | -56.413 | +28.366 | +308.251 | -129.049 | -17.003 |
| 2023-01 | 744 | 744 | 0 | 30 | +0.000 | +0.000 | +38.742 | +0.000 | +0.000 | +48.384 |
| 2023-02 | 672 | 672 | 0 | 33 | +0.000 | +0.000 | +25.586 | -34.331 | -34.331 | +0.000 |
| 2023-03 | 743 | 743 | 0 | 80 | -26.810 | -26.810 | +0.000 | +76.024 | -36.726 | +0.000 |
| 2023-04 | 720 | 720 | 0 | 84 | -34.838 | -34.838 | +0.000 | +35.603 | -106.752 | -62.056 |
| 2023-05 | 744 | 744 | 0 | 218 | -13.229 | -13.229 | +0.000 | -15.133 | -28.989 | -4.196 |
| 2023-06 | 720 | 720 | 0 | 201 | -18.895 | -7.490 | +0.000 | -23.265 | -40.700 | -22.333 |
| 2023-07 | 744 | 744 | 0 | 217 | +12.853 | -28.287 | +0.000 | +17.944 | -58.539 | -20.026 |
| 2023-08 | 744 | 744 | 0 | 198 | -3.267 | +6.886 | +0.000 | +87.466 | +74.348 | +55.279 |
| 2023-09 | 720 | 720 | 0 | 47 | -32.425 | -57.636 | -20.945 | +47.612 | +90.689 | +116.888 |
| 2023-10 | 744 | 744 | 0 | 96 | -13.923 | -7.357 | +2.081 | +17.524 | +46.891 | +48.253 |
| 2023-11 | 719 | 719 | 0 | 70 | -2.597 | +12.330 | +11.900 | +3.828 | +23.163 | +14.686 |
| 2023-12 | 744 | 744 | 0 | 17 | -15.060 | -14.175 | -0.236 | +31.125 | +52.713 | +60.546 |
| 2024-01 | 744 | 338 | 406 | 3 | +12.353 | -5.998 | -0.072 | +5.661 | -29.398 | -21.850 |
| 2024-02 | 696 | 261 | 435 | 0 | +5.824 | -4.259 | -0.002 | +4.978 | -12.036 | -6.385 |
| 2024-03 | 743 | 743 | 0 | 99 | +14.073 | -16.772 | -0.005 | +2.410 | -63.050 | -37.238 |
| 2024-04 | 720 | 720 | 0 | 91 | +10.600 | -64.215 | -35.973 | +21.170 | -94.884 | -55.886 |
| 2024-05 | 744 | 744 | 0 | 170 | -4.164 | -42.070 | -24.636 | +8.952 | -75.003 | -46.111 |
| 2024-06 | 720 | 720 | 0 | 190 | -18.544 | -10.802 | +1.627 | -8.394 | -43.018 | -21.005 |
| 2024-07 | 744 | 744 | 0 | 229 | -13.459 | -15.756 | +9.423 | -3.660 | -48.153 | -11.490 |
| 2024-08 | 744 | 744 | 0 | 212 | +38.534 | +60.840 | +51.895 | +125.943 | +92.683 | +73.017 |
| 2024-09 | 720 | 709 | 11 | 158 | +41.326 | +68.958 | +44.295 | +128.455 | +94.306 | +59.059 |
| 2024-10 | 744 | 161 | 583 | 1 | -2.835 | -6.637 | -5.328 | +3.509 | +8.662 | +9.801 |
| 2024-11 | 719 | 199 | 520 | 0 | -6.500 | -5.688 | -3.542 | +3.430 | +7.562 | +9.243 |
| 2024-12 | 744 | 744 | 0 | 30 | -20.205 | -14.016 | -9.316 | +15.797 | +33.280 | +31.842 |

The delayed advantage came from 2023 (-148.192 nats). It reversed in 2024 (+57.005). Prompt protected growth lost in both years, by 244.397 and 308.251 nats. Immediate selection and the bank also changed rank across the clocks. The only policy to beat every alternative on the delayed clock kept both learned terms fixed for the entire holdout.

The machine-readable table contains all 36 pairwise comparisons for the entire holdout, each year and every month on each clock. Undefined per-valid rates are blank when a period has no settled hours. [All comparisons](contrasts.csv)

## What the counter measured

| Period | Intended | Valid totals | Missing | ≥50 | Recorded total = 0 | First side 0, other positive | Second side 0, other positive |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2017–2022 warm | 52572 | 50517 | 2055 | 11407 | 3511 | 3948 | 3122 |
| 2023 | 8758 | 8758 | 0 | 1291 | 1323 | 831 | 594 |
| 2024 | 8782 | 6827 | 1955 | 1183 | 545 | 488 | 648 |
| Both scored years | 17540 | 15585 | 1955 | 2474 | 1868 | 1319 | 1242 |

During warm, the longest uninterrupted run of recorded zero totals spanned 451 hours, 2022-08-26T15:00:00-07:00 through 2022-09-14T09:00:00-07:00.

During deployment, the longest uninterrupted run of recorded zero totals spanned 450 hours, 2023-09-03T18:00:00-07:00 through 2023-09-22T11:00:00-07:00.

The entirely unsettled warm months were 2022-01, 2022-05. In the holdout, 1,944 hours had combined totals inconsistent with the two recorded directions and 11 had no record. All 1,955 occurred in 2024. The 450-hour September 2023 zero run remains scored. Bridge access changes documented by the City provide context, while the cause of that zero run remains unknown. [City documentation and directional checks](source/README.md)

All explicit zeros remained in training and scoring as recorded. Counter gaps and direction-specific zeros limit what these labels can establish about actual traffic. The source report identifies the directional fields, the publisher’s description and any recorded interruptions. [Source provenance and interpretation](source/README.md) · [Monthly quality and zero-run counts](source/coverage.json)

## Warm commissioning and the price of waiting

After the first scored issue’s due warm release, each clock chose A from previously issued single-entry forecasts. The residual policies then reread the arrived warm history with A in place, preserving each month’s original q. All four offsets on A’s own unordered pair were masked when A was nonempty. Candidate IDs retain the original numbering. The delayed clock received the outstanding December 2022 warm labels on the following issue.

| Clock | Warm A | Fixed warm B | First gated B | First B served | Valid before | Fixed − protected before | Valid after | Fixed − protected after | First gated B at cut − anchor before |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | 1147 (hour ≥ 21 × month ≥ 8, +0.5) | 1170 (hour ≥ 21 × Saturday, -0.5) | 1170 (hour ≥ 21 × Saturday, -0.5) | 2023-03 | 1416 | -64.328 | 14169 | -21.166 | -64.328 |
| prompt | 25 (hour ≥ 1 × month ≥ 8, -1) | 1170 (hour ≥ 21 × Saturday, -0.5) | 1170 (hour ≥ 21 × Saturday, -0.5) | 2023-02 | 744 | -48.384 | 14841 | -170.039 | -48.384 |

Under each clock, protected growth first admitted the residual its fixed control had already selected, entry 1170. Serving it at the cut saved 64.328 nats over the first 1,416 valid delayed-clock hours and 48.384 over the first 744 prompt-clock hours. After those first installations the unchanged warm pair saved a further 21.166 and 170.039 nats respectively. Waiting and subsequent switches each contributed to the gap.

The fixed policy’s B was available at the cut. The final column applies the first eventually admitted B to the earlier cases as a hindsight comparison. If the two Bs differ, this column answers a different question from the prospective fixed-policy comparison.

| Clock | Equal initial issued prefix | Valid in prefix | Protected changes vs A | Repair changes vs A | Protected − repair |
| --- | --- | --- | --- | --- | --- |
| delayed | 1416 | 1416 | -227.018 | -135.831 | -91.187 |
| prompt | 744 | 744 | -147.281 | -699.929 | +552.648 |

For each path, the sum of every installed change’s full-suffix contribution reproduces its cumulative loss relative to the original anchor. Subtracting the repair sum from the protected sum reproduces the whole-window comparison, including all periods without a change. The prefix uses absolute probability differences at most 10⁻¹². [Entry and attribution receipts](results.json)

## What the gate installed

The two gates start from the same warm-selected anchor. Protected compares a fresh candidate with its incumbent residual while keeping A fixed. Repair compares complete one-slot forecasts. A review must save at least ln(10) nats on its entire issued validation block to change subsequent service. In both cases the nomination and the measured advantage use different issue blocks.

| Clock | Gate | Closed tests | Qualified | Served changes | Months unchanged | Terminal tests | Terminal passed | Lost before next | No payback to end |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Protected growth | 10 | 4 | 4 | 20 | 1 | 0 | 2 | 0 |
| delayed | Single-slot repair | 10 | 3 | 3 | 21 | 1 | 0 | 1 | 0 |
| prompt | Protected growth | 13 | 4 | 4 | 20 | 0 | 0 | 3 | 2 |
| prompt | Single-slot repair | 17 | 5 | 5 | 19 | 1 | 0 | 1 | 0 |

| Clock | Gate | Validated | First served | Action | Old ID | New ID | Valid test hours | Test gain | Valid until next | Δ to next | Valid through end | Exact p ties | Δ to end | First favorable month |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Protected growth | 2023-01 | 2023-03 | fill | 0 | 1170 | 744 | 38.742 | 4415 | -103.768 | 14169 | 0 | -248.185 | 2023-03 |
| delayed | Protected growth | 2023-07 | 2023-09 | swap | 1170 | 1225 | 744 | 12.861 | 2183 | -6.964 | 9754 | 0 | +29.308 | 2023-09 |
| delayed | Protected growth | 2023-10 | 2023-12 | swap | 1225 | 1226 | 744 | 2.333 | 2086 | +11.218 | 7571 | 0 | -37.319 | 2024-09 |
| delayed | Protected growth | 2024-02 | 2024-04 | swap | 1226 | 1 | 261 | 4.513 | 5485 | +29.177 | 5485 | 0 | +29.177 | 2024-04 |
| delayed | Single-slot repair | 2023-04 | 2023-06 | swap | 1147 | 1225 | 720 | 81.271 | 5734 | -50.846 | 11962 | 0 | -142.295 | 2023-07 |
| delayed | Single-slot repair | 2024-01 | 2024-03 | swap | 1225 | 1217 | 338 | 10.168 | 5285 | +7.379 | 6228 | 4765 | +105.747 | 2024-03 |
| delayed | Single-slot repair | 2024-09 | 2024-11 | swap | 1217 | 1174 | 709 | 34.556 | 943 | -99.283 | 943 | 0 | -99.283 | 2024-12 |
| prompt | Protected growth | 2023-01 | 2023-02 | fill | 0 | 1170 | 744 | 48.384 | 1415 | -71.057 | 14841 | 0 | -317.320 | 2023-02 |
| prompt | Protected growth | 2023-03 | 2023-04 | swap | 1170 | 32 | 743 | 55.926 | 5855 | +126.496 | 13426 | 0 | +36.926 | 2023-04 |
| prompt | Protected growth | 2023-11 | 2023-12 | swap | 32 | 44 | 719 | 3.981 | 6467 | +133.233 | 7571 | 6502 | +108.083 | Never |
| prompt | Protected growth | 2024-09 | 2024-10 | swap | 44 | 84 | 709 | 133.241 | 1104 | +25.029 | 1104 | 742 | +25.029 | Never |
| prompt | Single-slot repair | 2023-02 | 2023-03 | swap | 25 | 1281 | 672 | 113.077 | 2927 | -286.396 | 14169 | 6556 | -665.679 | 2023-03 |
| prompt | Single-slot repair | 2023-06 | 2023-07 | swap | 1281 | 1226 | 720 | 19.703 | 2952 | +25.623 | 11242 | 0 | -36.562 | 2023-08 |
| prompt | Single-slot repair | 2023-10 | 2023-11 | swap | 1226 | 1225 | 744 | 5.038 | 3525 | -5.311 | 8290 | 0 | +64.273 | 2023-12 |
| prompt | Single-slot repair | 2024-04 | 2024-05 | swap | 1225 | 1229 | 720 | 5.467 | 2208 | -5.382 | 4765 | 3362 | -37.177 | 2024-05 |
| prompt | Single-slot repair | 2024-07 | 2024-08 | swap | 1229 | 1230 | 744 | 10.308 | 2557 | -24.784 | 2557 | 0 | -24.784 | 2024-08 |

| Clock | Gate | Effective | Intended before next | Valid | Any p change, valid | Material change, valid | First material valid change | Old/new products equal, issued | A/new B directions |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Protected growth | 2023-03 | 4415 | 4415 | 4415 | 4415 | 2023-03-01T00:00:00-08:00 | — | Distinct |
| delayed | Protected growth | 2023-09 | 2183 | 2183 | 2183 | 2183 | 2023-09-01T00:00:00-07:00 | 2092 | Distinct |
| delayed | Protected growth | 2023-12 | 2927 | 2086 | 2086 | 2086 | 2023-12-01T00:00:00-08:00 | 2927 | Distinct |
| delayed | Protected growth | 2024-04 | 6599 | 5485 | 5485 | 5485 | 2024-04-01T00:00:00-07:00 | 5072 | Distinct |
| delayed | Single-slot repair | 2023-06 | 6575 | 5734 | 5734 | 5734 | 2023-06-01T00:00:00-07:00 | 3046 | — |
| delayed | Single-slot repair | 2024-03 | 5879 | 5285 | 776 | 776 | 2024-03-02T00:00:00-08:00 | 5039 | — |
| delayed | Single-slot repair | 2024-11 | 1463 | 943 | 943 | 943 | 2024-11-01T00:00:00-07:00 | 743 | — |
| prompt | Protected growth | 2023-02 | 1415 | 1415 | 1415 | 1415 | 2023-02-01T00:00:00-08:00 | — | Distinct |
| prompt | Protected growth | 2023-04 | 5855 | 5855 | 5855 | 5855 | 2023-04-01T00:00:00-07:00 | 2575 | Distinct |
| prompt | Protected growth | 2023-12 | 7319 | 6467 | 709 | 709 | 2024-09-01T00:00:00-07:00 | 6599 | Distinct |
| prompt | Protected growth | 2024-10 | 2207 | 1104 | 362 | 362 | 2024-10-01T10:00:00-07:00 | 773 | Distinct |
| prompt | Single-slot repair | 2023-03 | 2927 | 2927 | 2343 | 2343 | 2023-03-01T01:00:00-08:00 | 584 | — |
| prompt | Single-slot repair | 2023-07 | 2952 | 2952 | 2952 | 2952 | 2023-07-01T00:00:00-07:00 | 2829 | — |
| prompt | Single-slot repair | 2023-11 | 4366 | 3525 | 3525 | 3525 | 2023-11-01T00:00:00-07:00 | 4366 | — |
| prompt | Single-slot repair | 2024-05 | 2208 | 2208 | 624 | 624 | 2024-05-04T00:00:00-07:00 | 1584 | — |
| prompt | Single-slot repair | 2024-08 | 3671 | 2557 | 2557 | 2557 | 2024-08-01T00:00:00-07:00 | 3671 | — |

A material change exceeds 10⁻¹² in absolute probability. Direction counts compare signed pair products on the actual issued interval. Distinct dictionary IDs can induce the same calendar function, opposed functions, or equal probabilities on a subset of the hours. Seattle provides no ground-truth causal interaction label.

Each downstream Δ is new-model minus old-model loss on the same valid future cases and their original seasonal base. The first interval ends before the next actual change. The full suffix extends to the end of 2024. A positive Δ means the changed forecast increased loss. On the protected path the old and new IDs above refer to B, with A retained. On the repair path they refer to the entire one-slot term. [All reviews and follow-up](results.json) · [Calendar entry catalog](domain.json) · [Every issued term, nominee and pending review](service.csv)

## Operational thresholds

At each threshold t the illustrative cost is t times false alarms plus (1−t) times missed high-volume hours. A positive change in cost favors single-slot repair. On-switches mean protected alone alerted. Off-switches mean repair alone alerted.

| Clock | Threshold | Issued alerts | Valid alerts | Alerts missing y | False alarms | Missed busy | Switched on valid | On y=0 / 1 | Off y=0 / 1 | Cost Δ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | 0.20 | 5098 | 4574 | 524 | 2334 | 234 | 641 | 200 / 50 | 312 / 79 | +0.80 |
| delayed | 0.50 | 2875 | 2597 | 278 | 943 | 820 | 756 | 195 / 220 | 232 / 109 | -74.00 |
| delayed | 0.80 | 885 | 885 | 0 | 218 | 1807 | 553 | 69 / 262 | 71 / 151 | -23.80 |
| prompt | 0.20 | 5672 | 4956 | 716 | 2757 | 275 | 1215 | 626 / 69 | 336 / 184 | +150.00 |
| prompt | 0.50 | 3444 | 3054 | 390 | 1318 | 738 | 1408 | 459 / 345 | 279 / 325 | +80.00 |
| prompt | 0.80 | 1281 | 1175 | 106 | 326 | 1625 | 951 | 180 / 464 | 70 / 237 | +42.60 |

At a 0.50 threshold, delayed protected growth saved 74.0 illustrative units relative to repair. The prompt clock added 80.0 units. At threshold 0.20, delayed incurred 0.8 extra units despite its lower overall log loss. Unsettled alerts are included in the issued counts and excluded from these utility comparisons.

Action counts for every arm, month and year retain unsettled alerts and both directions of disagreement with repair. All other paired switches are in the official results. The experiment measures how the issued decisions differed. No intervention outcomes or monetary operating costs were observed. [All policies’ decisions](decisions.csv) · [All paired decisions](results.json)

## Computing and storing the forecasts

Warm time includes all warm-origin releases. The first scored head issue includes selecting the anchor, any required warm reread and issuing that month. Its time is included across the 24 scored months. The standalone calendar measurements time cell-count updates and issue-time smoothing for each of the three bases separately. For a correction policy, the warm, issue and release figures sum separately measured calendar and native head components. Costs use intended hours as the denominator. The common feature grid, calendar discovery, serialization, numerical verification and disk storage are measured outside these model calls.

| Clock | Policy | Warm s | Issue µs/hour | Release µs/hour | Head + base peak numeric bound B |
| --- | --- | --- | --- | --- | --- |
| delayed | Protected growth | 0.184 | 9.839 | 3.199 | 2,468,080 |
| delayed | Single-slot repair | 0.184 | 0.187 | 3.213 | 112,376 |
| delayed | Fixed warm anchor | 0.182 | 0.156 | 0.128 | 100,472 |
| delayed | Two fixed warm terms | 0.182 | 9.883 | 0.129 | 2,468,080 |
| delayed | Immediate residual | 0.184 | 9.943 | 3.171 | 2,468,080 |
| delayed | Full residual bank | 0.185 | 16.185 | 2.458 | 2,479,416 |
| delayed | Seasonal calendar | 0.007 | 0.015 | 0.106 | 16,464 |
| delayed | Quarter-smoothed calendar | 0.007 | 0.014 | 0.101 | 7,248 |
| delayed | 72-cell calendar | 0.004 | 0.010 | 0.057 | 2,640 |
| prompt | Protected growth | 0.186 | 10.300 | 3.194 | 2,468,080 |
| prompt | Single-slot repair | 0.186 | 0.213 | 3.227 | 78,152 |
| prompt | Fixed warm anchor | 0.188 | 0.163 | 0.128 | 66,248 |
| prompt | Two fixed warm terms | 0.188 | 10.277 | 0.129 | 2,468,080 |
| prompt | Immediate residual | 0.187 | 10.303 | 3.206 | 2,468,080 |
| prompt | Full residual bank | 0.185 | 16.563 | 2.457 | 2,479,416 |
| prompt | Seasonal calendar | 0.007 | 0.014 | 0.105 | 15,720 |
| prompt | Quarter-smoothed calendar | 0.007 | 0.014 | 0.105 | 6,504 |
| prompt | 72-cell calendar | 0.004 | 0.010 | 0.057 | 1,896 |

On delayed release, the protected head’s first scored issue took 170.68 ms against 1.40 ms for repair. Protected reread 71 released warm months with 49,773 valid labels. The fixed two-term head reread the same warm history to select B. Its subsequent head-plus-base updates averaged 0.129 µs per intended hour against 3.199 µs for protected. The fixed model also had lower loss on both clocks.

The byte bound adds the separately retained peaks of model and standalone base, and includes buffers awaiting the release of a label. It can exceed their simultaneous peak. Persistent Python object metadata, transient allocation traces, the packed issue grid and audit files are separate scopes. The end-of-horizon release expense is included even when no further decision can take effect. [Full native work and cost accounting](costs.csv) · [Three native timing passes](timing.json) · [Isolated native head allocations](allocations.json) · [Standalone base timing and allocations](base_costs.json)

The original numerical artifacts below archive both release clocks together. The separate source download and downstream reports fall outside this subtotal. Compressed output belongs to the published audit record, independently of how much live state a policy requires.

| Audit artifact | Published bytes | Bytes after decompression |
| --- | --- | --- |
| panels.csv.gz | 1,998,872 | 37,678,336 |
| issues.jsonl.gz | 52,983 | 495,615 |
| bank_weights.csv.gz | 612,313 | 1,535,015 |
| domain.json | 62,240 | 62,240 |
| work.json | 6,057,988 | 6,057,988 |
| commission.json | 1,050,733 | 1,050,733 |
| timing.json | 48,951 | 48,951 |
| Total | 9,884,080 | 46,928,878 |

### Native head work at the first scored issue

| Clock | Policy | Head warm s | First issue incl. commissioning s | Commissioning subset s | Steady issue µs/hour | Release µs/hour | Traced peak above cut-call entry B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Protected growth | 0.177 | 0.1707 | 0.1705 | 0.094 | 3.093 | 1,111,247 |
| delayed | Single-slot repair | 0.178 | 0.0014 | 0.0013 | 0.097 | 3.107 | 571,116 |
| delayed | Fixed warm anchor | 0.175 | 0.0014 | 0.0013 | 0.067 | 0.022 | 551,908 |
| delayed | Two fixed warm terms | 0.175 | 0.1716 | 0.1715 | 0.077 | 0.024 | 1,111,247 |
| delayed | Immediate residual | 0.177 | 0.1725 | 0.1724 | 0.096 | 3.065 | 1,111,247 |
| delayed | Full residual bank | 0.178 | 0.1538 | 0.1481 | 7.708 | 2.352 | 1,111,719 |
| delayed | Seasonal calendar | 0.005 | 0.0001 | 0.0000 | 0.038 | 0.026 | 82,904 |
| prompt | Protected growth | 0.179 | 0.1787 | 0.1786 | 0.101 | 3.089 | 1,111,343 |
| prompt | Single-slot repair | 0.179 | 0.0015 | 0.0013 | 0.113 | 3.123 | 571,292 |
| prompt | Fixed warm anchor | 0.182 | 0.0014 | 0.0013 | 0.068 | 0.023 | 551,316 |
| prompt | Two fixed warm terms | 0.182 | 0.1787 | 0.1786 | 0.081 | 0.025 | 1,111,343 |
| prompt | Immediate residual | 0.180 | 0.1788 | 0.1787 | 0.094 | 3.102 | 1,111,343 |
| prompt | Full residual bank | 0.179 | 0.1602 | 0.1543 | 7.706 | 2.353 | 1,111,559 |
| prompt | Seasonal calendar | 0.005 | 0.0001 | 0.0000 | 0.038 | 0.027 | 82,904 |

Steady issue time excludes the first scored call. Cut-call tracing includes temporary allocation visible to Python and NumPy, including model growth during that call. RSS, input preparation and disk use fall outside that peak.

| Clock | Policy | Cut reread months | Reread rows | Valid reread | Reread payload B | Cut score hour×entry | Cut bank hour×entry | Peak warm archive B | Peak pending B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Protected growth | 71 | 51,828 | 49,773 | 2,384,088 | 70,528,341 | 0 | 2,384,088 | 78,864 |
| delayed | Single-slot repair | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 78,864 |
| delayed | Fixed warm anchor | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 66,960 |
| delayed | Two fixed warm terms | 71 | 51,828 | 49,773 | 2,384,088 | 70,528,341 | 0 | 2,384,088 | 66,960 |
| delayed | Immediate residual | 71 | 51,828 | 49,773 | 2,384,088 | 70,528,341 | 0 | 2,384,088 | 66,960 |
| delayed | Full residual bank | 71 | 51,828 | 49,773 | 2,384,088 | 0 | 70,528,341 | 2,384,088 | 586,272 |
| delayed | Seasonal calendar | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | Protected growth | 72 | 52,572 | 50,517 | 2,418,312 | 71,582,589 | 0 | 2,418,312 | 45,384 |
| prompt | Single-slot repair | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 45,384 |
| prompt | Fixed warm anchor | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 33,480 |
| prompt | Two fixed warm terms | 72 | 52,572 | 50,517 | 2,418,312 | 71,582,589 | 0 | 2,418,312 | 33,480 |
| prompt | Immediate residual | 72 | 52,572 | 50,517 | 2,418,312 | 71,582,589 | 0 | 2,418,312 | 33,480 |
| prompt | Full residual bank | 72 | 52,572 | 50,517 | 2,418,312 | 0 | 71,582,589 | 2,418,312 | 293,136 |
| prompt | Seasonal calendar | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Hour×entry columns count logical candidate evaluations. The implementation shares signed pair products and four-offset evaluations across entries. The per-policy CSV records physical arithmetic, bank normalizations and effective served terms separately. [Native commissioning vectors and eligible full IDs](commission.json) · [Persistent state checkpoints](work.json)

Run `python3 make_report.py` in the evaluation directory to reproduce the report, cost, contrast, decision and per-issue service tables. The standalone calendar benchmark command is `python base_costs.py --directory .`. Repeated wall-clock timings vary by machine load. [Generator](make_report.py) · [Frozen execution receipt](execution_receipt.json) · [Physical grid and coverage verification](source/source_verification.json)
