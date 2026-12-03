# Can unsettled hours change a fresh review’s conclusion?

**Six of 49 review decisions could change if every 2025 Spokane hour had settled.** Five of the six actually installed an edit. The remaining one was the delayed one-slot May review, which failed on the valid labels. The other 43 decisions hold for every admissible completion. The two clocks contributed 18 delayed reviews (six per arm) and 31 prompt reviews (12 mutable-two, nine protected-two and ten mutable-one). The source had 106 missing hours in May due to invalid totals and 591 in July due to conflicting records. Neither category qualified for a count bracket, so the free-label and count-bracket intervals coincide in every review. [Source mask](../evaluation/source/coverage.json) · [Issued probabilities](../evaluation/panels.csv.gz) · [Review releases](../evaluation/issues.jsonl.gz)

The delayed two-slot policies’ May insertion survives even the least favorable completion, with a minimum gain of about **12.817 nats**. Their shared July replacement gained **7.575 nats** on 153 settled hours, but its 744-hour gain could range from **−298.184 to +153.316 nats**. On the prompt clock, July’s mutable-one rejection holds even under the most favorable completion, at **+0.328 nats**, below the 2.303-nat threshold. All three delayed November reviews qualified only at terminal settlement and never served. The prompt December terminal review failed.

## Reviews in May and July

Both missing-label treatments give the interval shown. *Both* means that some completions qualify and others fail. Numbers are rounded to three decimals. Shared rows identify two arms with identical states, forecasts and gains. All loss values are nats. The final column gives the first month of actual service for an installed edit.

| Clock | Trial month | Arm | Incumbent → nominee IDs | Valid / issued | Settled gain | Complete-month interval | Possible test result | Observed action |
|---|---|---|---|---:|---:|---|---|---|
| Delayed | May | Mutable two / Protected two | 1174 → 1174+1282 | 638/744 | +45.124 | [+12.817, +65.817] | Pass | Installed Jul |
| Delayed | May | Mutable one | 1174 → 55 | 638/744 | +0.059 | [−12.928, +7.072] | Both | Rejected |
| Delayed | Jul | Mutable two / Protected two | 1174+1282 → 1174+1336 | 153/744 | +7.575 | [−298.184, +153.316] | Both | Installed Sep |
| Delayed | Jul | Mutable one | 1174 → 1124 | 153/744 | +23.457 | [−202.814, +163.686] | Both | Installed Sep |
| Prompt | May | Mutable two | 1174+1282 → 11+1282 | 638/744 | −125.827 | [−147.280, −77.280] | Fail | Rejected |
| Prompt | May | Protected two | 1174+1282 → 11+1174 | 638/744 | −119.799 | [−141.273, −65.273] | Fail | Rejected |
| Prompt | May | Mutable one | 55 → 12 | 638/744 | −241.950 | [−286.868, −151.868] | Fail | Rejected |
| Prompt | Jul | Mutable two | 1174+1336 → 1124+1336 | 153/744 | +21.192 | [−219.643, +146.857] | Both | Installed Aug |
| Prompt | Jul | Protected two | 1174+1336 → 1174+1192 | 153/744 | +13.158 | [−77.381, +140.619] | Both | Installed Aug |
| Prompt | Jul | Mutable one | 1124 → 1192 | 153/744 | +0.059 | [−49.672, +0.328] | Fail | Rejected |

## Reviews in completely settled months

For each review below, the free and bracket intervals both reduce to its settled gain. The observed qualification decision therefore also holds on the complete panel. Months with no nomination contribute no review.

| Clock | Trial month | Arm | Incumbent → nominee IDs | Hours | Gain (point interval) | Observed action |
|---|---|---|---|---:|---:|---|
| Delayed | Jan | Mutable two / Protected two | 1174 → 370+1174 | 744 | −14.854 | Rejected |
| Delayed | Jan | Mutable one | 1174 → 538 | 744 | −23.101 | Rejected |
| Delayed | Mar | Mutable two / Protected two | 1174 → 1174+1282 | 743 | +0.767 | Rejected |
| Delayed | Mar | Mutable one | 1174 → 56 | 743 | −13.418 | Rejected |
| Delayed | Sep | Mutable two | 1174+1336 → 1124+1336 | 720 | −94.353 | Rejected |
| Delayed | Sep | Protected two | 1174+1336 → 13+1174 | 720 | −6.863 | Rejected |
| Delayed | Sep | Mutable one | 1124 → 13 | 720 | −5.719 | Rejected |
| Delayed | Nov | Mutable two / Protected two | 1174+1336 → 308+1174 | 719 | +46.296 | Terminal pass, unserved |
| Delayed | Nov | Mutable one | 1124 → 308 | 719 | +19.179 | Terminal pass, unserved |
| Prompt | Jan | Mutable two / Protected two | 1174 → 369+1174 | 744 | −43.183 | Rejected |
| Prompt | Jan | Mutable one | 1174 → 370 | 744 | −30.997 | Rejected |
| Prompt | Feb | Mutable two / Protected two | 1174 → 1174+1282 | 672 | +9.930 | Installed Mar |
| Prompt | Feb | Mutable one | 1174 → 56 | 672 | +3.665 | Installed Mar |
| Prompt | Mar | Mutable two | 1174+1282 → 1282+1286 | 743 | +0.078 | Rejected |
| Prompt | Apr | Mutable two | 1174+1282 → 1282+1286 | 720 | −0.935 | Rejected |
| Prompt | Apr | Mutable one | 56 → 55 | 720 | +43.582 | Installed May |
| Prompt | Jun | Mutable two / Protected two | 1174+1282 → 1174+1336 | 720 | +12.488 | Installed Jul |
| Prompt | Jun | Mutable one | 55 → 1124 | 720 | +89.285 | Installed Jul |
| Prompt | Aug | Mutable two | 1124+1336 → 13+1124 | 744 | −52.498 | Rejected |
| Prompt | Aug | Protected two | 1174+1192 → 13+1174 | 744 | −1.033 | Rejected |
| Prompt | Aug | Mutable one | 1124 → 13 | 744 | −2.511 | Rejected |
| Prompt | Sep | Mutable two | 1124+1336 → 1124+1257 | 720 | +307.734 | Installed Oct |
| Prompt | Sep | Protected two | 1174+1192 → 1174+1257 | 720 | +259.558 | Installed Oct |
| Prompt | Sep | Mutable one | 1124 → 1257 | 720 | +206.723 | Installed Oct |
| Prompt | Oct | Mutable two | 1124+1257 → 364+1257 | 744 | −66.271 | Rejected |
| Prompt | Oct | Protected two | 1174+1257 → 308+1174 | 744 | +0.065 | Rejected |
| Prompt | Oct | Mutable one | 1257 → 308 | 744 | +0.083 | Rejected |
| Prompt | Nov | Mutable two | 1124+1257 → 363+1257 | 719 | −36.339 | Rejected |
| Prompt | Nov | Protected two | 1174+1257 → 364+1174 | 719 | +8.148 | Installed Dec |
| Prompt | Nov | Mutable one | 1257 → 364 | 719 | +11.585 | Installed Dec |
| Prompt | Dec | Mutable two | 1124+1257 → 314+1257 | 744 | −28.347 | Terminal fail |

## Calculation and verification

For an issued review, let $p_i$ be the incumbent’s probability and $a_i$ the challenger’s. A success contributes $g_i(1)=\log(a_i/p_i)$ to the challenger’s gain. A failure contributes $g_i(0)=\log[(1-a_i)/(1-p_i)]$. Let $G_{\rm valid}$ be the sum on settled hours. If an unsettled hour $i$ has admissible labels $D_i$, the sharp complete-month gain interval for these two issued forecasts is

$$
\left[G_{\rm valid}+\sum_{i\,\mathrm{unsettled}}\min_{y\in D_i}g_i(y),\quad
G_{\rm valid}+\sum_{i\,\mathrm{unsettled}}\max_{y\in D_i}g_i(y)\right].
$$

For free completion, $D_i=\{0,1\}$. For the registered sensitivity, a usable bracket between the reported combined count and the sum of the two directions can force the label. Picking each hour’s smaller or larger gain attains the respective endpoint. Each unconstrained hour’s contribution to the interval width is the absolute difference of the two forecast logits. Different reviews can require different endpoint-attaining completions. [Registered bracket rule](../evaluation/PROTOCOL.md) · [Independent calculator](check_review_masks.py)

A complete nonempty month passes at gain $\ge\ln 10$. A lower endpoint at or above the threshold certifies a pass on every admissible completion. An upper endpoint below it certifies a failure on every completion. Otherwise both decisions are attainable. The actual gate used only valid labels and required at least one. A terminal qualification cannot serve an edit. The calculation holds both forecasts and their selected history fixed. It does not retrain on imputed labels, assign probabilities to completions, or supply a likelihood-ratio calibration guarantee.

The checker compares each settled gain and decision against the native release, matches incumbent and challenger IDs to the opening issue, and verifies both endpoint constructions on an exhaustive five-row fixture. It reads the gated policies’ original served and shadow probabilities directly from the issued ledger and checks the released per-hour masks against the archived source classifications. All decision comparisons use full precision. [Gate chronology](../prototype/API.md)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_14/theory/check_review_masks.py
~~~
