# How missing Spokane counts could change the paired result

Across the 17,540 intended hours of 2023–2024, either policy could have the smaller total log loss if all 1,955 excluded labels are free. If the true count lies between the City's reported total and its east-plus-west sum whenever those disagree, **protected has lower loss on the delayed clock and repair has lower loss on the prompt clock** for every compatible completion. This sensitivity uses the issued forecasts from *Spokane 2017–2024, mixed-resolution hours withheld*. The original registration remains unavailable. [Source amendment](../evaluation/source/AMENDMENT.md) · [Issued-panel receipt](../evaluation/execution_receipt.json)

| Release clock and window | Accepted hours only | All hours, excluded labels free | All hours, count bracket |
|---|---:|---:|---:|
| Delayed, 2023 | −148.192 | [−148.192, −148.192] | [−148.192, −148.192] |
| Delayed, 2024 | +57.005 | [−669.314, +974.686] | [+71.686, +133.686] |
| **Delayed, combined** | **−91.187** | **[−817.506, +826.494]** | **[−76.506, −14.506]** |
| Prompt, 2023 | +244.397 | [+244.397, +244.397] | [+244.397, +244.397] |
| Prompt, 2024 | +308.251 | [−663.719, +781.281] | [+363.281, +425.781] |
| **Prompt, combined** | **+552.648** | **[−419.322, +1,025.678]** | **[+607.678, +670.178]** |

Entries are cumulative protected-minus-repair log loss in nats. Negative values favor protected. The delayed-clock advantage over the two years comes from 2023. Under the bracket, repair has lower loss on **both** clocks in 2024. Each interval is sharp for its own clock. The two clock-specific extremes can require different labels for the same hour. [Monthly, annual and combined results](missing_bounds.json)

## Which hours change the bounds?

The City reports a total and two directional counts. On 15,585 of the 17,540 intended hours, the total equals the sum of the directions. Among those accepted hours, 13,111 are below 50 and 2,474 are at or above 50. Among 1,944 disagreements, both readings fall below 50 on 1,687 hours and both are at or above 50 on 189 hours. On each of the 68 straddles, the reported total is at least 50 and the directional sum is below 50. Eleven hours have no row. [City source receipt](../evaluation/source/source_receipt.json) · [Field definitions](../evaluation/source/field_mapping.json)

| Month with excluded hours | Intended | Numerically equal | Unequal, both <50 | Unequal, both ≥50 | Straddle | Absent |
|---|---:|---:|---:|---:|---:|---:|
| 2024-01 | 744 | 338 | 379 | 19 | 8 | 0 |
| 2024-02 | 696 | 261 | 381 | 42 | 12 | 0 |
| 2024-09 | 720 | 709 | 0 | 0 | 0 | 11 |
| 2024-10 | 744 | 161 | 463 | 97 | 23 | 0 |
| 2024-11 | 719 | 199 | 464 | 31 | 25 | 0 |
| Other 19 months combined | 13,917 | 13,917 | 0 | 0 | 0 | 0 |
| **All 24 months** | **17,540** | **15,585** | **1,687** | **189** | **68** | **11** |

The bracket determines 1,876 extra binary labels and leaves 79 unknown. Both readings can be wrong, including on the same side of the threshold. The physical count could lie outside their range. The bounds condition on the 15,585 accepted labels as recorded and do not establish sensor accuracy. The amended evaluation continues to exclude all 1,955 originally withheld hours on both clocks. [Every month's counts](missing_bounds.json) · [Amended source verification](../evaluation/source/source_verification.json)

## Why the bounds are sharp

For issued probabilities $p$ (protected) and $r$ (repair), an hour contributes $d_0=\log(1-r)-\log(1-p)$ at label zero and $d_1=\log r-\log p$ at label one. Sum the appropriate $d_y$ for all fixed labels. Add $\min(d_0,d_1)$ for every free hour to get the lower endpoint. Adding $\max(d_0,d_1)$ gives the upper endpoint. Each straddling integer-count bracket admits at least one count on either side of 50. With no constraints across hours, choosing each free label for its endpoint attains the sum. Each policy uses the same label on that hour. These are ranges over possible label completions of a fixed forecast panel. A learner trained on subsequently filled-in labels could issue different forecasts.

The code independently reconstructs the local-hour grid with DST round trips, verifies the preserved City bytes and the released forecast panel against their receipts, and checks every scored ledger label and timestamp on both clocks. It matches the accepted-only paired contrasts for all 24 months, both years and the full period. It checks that interval widths equal the sum of the per-hour label-dependent differences and that monthly and annual endpoints add to the combined endpoints. Reproduce with `python3 missing_bounds.py` from this directory. [Calculation](missing_bounds.py) · [Counts, endpoints and input hashes](missing_bounds.json) · [Published accepted-hour scores](../evaluation/results.json)
