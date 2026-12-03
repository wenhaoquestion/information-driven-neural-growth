# What the immediate pair comparison measures on the field calendars

Direct pair admission beat the immediate fixed-pair control at both sites and clocks. Against a global-only correction, it lost at both Fremont clocks and at delayed Thomas, and tied exactly at prompt Thomas. In the delayed Fremont primary, both classes favored global: **49.597 nats on quiet hours and 61.977 on busy hours**. During the five months before the direct pair entered service, the fixed-pair control served that exact candidate and saved 18.340 nats over direct. Over the next 19 months it cost 303.228 more than direct while repeatedly fitting different pairs. [Fremont outcomes](../evaluation/fremont/results.json) · [Thomas outcomes](../evaluation/thomas/results.json)

Fremont used the `fremont_bridge_sb` counter for 2015–16 after 2013–14 warm-up. Thomas used `pedestrian_northbound` for 2024–25 after 2022–23 warm-up. A busy hour recorded at least 25 passages on the specified counter. Fremont supplied 2,201 quiet and 2,574 busy withheld readings, Thomas 2,532 quiet and 1,593 busy. These are development cohorts with previously examined outcomes. [Field registration](../evaluation/OUTCOMES_PROTOCOL.md)

## Original scores by class

Each cell gives **quiet / busy / total** held-out nats. Gain is comparator loss minus direct loss on the same original hours. The first column also reports direct's absolute loss and its rank among the 14 historical and new arms.

| Site, clock and direct result | Global minus direct | Staged minus direct | Fixed pair minus direct |
|---|---:|---:|---:|
| Fremont delayed · 1706.566 (11th) | −49.597 / −61.977 / **−111.574** | −46.221 / −43.486 / **−89.707** | +223.072 / +61.815 / **+284.887** |
| Fremont prompt · 1415.248 (8th) | −17.874 / −2.150 / **−20.024** | −17.874 / −2.150 / **−20.024** | +91.849 / +70.328 / **+162.177** |
| Thomas delayed · 1568.190 (9th) | −72.748 / +26.768 / **−45.980** | −18.717 / +7.498 / **−11.220** | +221.261 / +40.044 / **+261.305** |
| Thomas prompt · 1466.295 (tied 5th) | 0 / 0 / **0** | +77.556 / −28.734 / **+48.822** | +26.513 / +49.053 / **+75.566** |

Bare bank minus direct was −100.314 / −43.071 nats on Fremont delayed / prompt and −45.980 / −24.794 on Thomas. Direct beat the immediate fixed-stump control by +301.985 / +230.660 on Fremont and +253.268 / +89.057 on Thomas. The lowest withheld loss among all arms belonged to the direct quarter calendar on delayed Fremont (1473.363), the bare bank on prompt Fremont (1372.177), and the month calendar on both Thomas clocks (1390.664 delayed, 1385.906 prompt). [Published field comparison](../evaluation/README.md)

## Pricing the admission interval

There are 23 nested hour thresholds and three mutually exclusive day labels. Of 325 feature pairs, 253 are hour–hour and three are day–day. Every one of those 256 has an impossible joint cell. Only the **69 hour-threshold × day-label pairs** can have eight known A values in each of four cells. All 69 passed support on every immediate fixed-pair search at both sites and clocks. The control scans all 325 at each opening and immediately serves its best fit. Direct can hold a pair permanently, refitting its offsets as later released data allow.

For each direct global-to-pair admission, the immediate fixed-pair control served exactly the candidate's feature IDs **and offsets** from review opening up to first direct service. This includes the extra pending month under two-month feedback. The following partition prices those original issues, all remaining global issues and all issues on which direct served the accepted pair. Each entry gives **months / valid held hours / fixed-pair minus direct nats**. The admission-interval grouping uses the later review disposition retrospectively.

| Site and clock | Awaiting a pair later admitted | Other global issues | Direct serving a pair |
|---|---:|---:|---:|
| Fremont delayed | 5 / 912 / −18.340 | 0 / 0 / 0 | 19 / 3,863 / +303.228 |
| Fremont prompt | 4 / 768 / −20.166 | 4 / 720 / +12.088 | 16 / 3,287 / +170.255 |
| Thomas delayed | 5 / 792 / +4.200 | 5 / 839 / +60.057 | 14 / 2,494 / +197.048 |
| Thomas prompt | 0 / 0 / 0 | 24 / 4,125 / +75.566 | 0 / 0 / 0 |

The empty strata have zero additive contribution. In every month across the four cells, the **actually served** fixed-pair and direct feature sets differed. Once direct took a previously shadowed pair, the immediate arm had already chosen its next pair. The table therefore measures the complete policies, including repeated searches and future offsets.

- **Fremont delayed.** Direct and staged first changed topology in June 2015, calendar issue 29. Direct admitted hour ≥19 × weekday. It gained 16.484 nats over incumbent, 13.325 over the global refit and 7.768 / 6.601 over the hour / weekday stumps in the four exposed confirmation months. Staged admitted the identical weekday component. Their assessed probabilities first diverged in the 19 subsequent service months. The direct arm refit its pair once, effective at issue 34.
- **Fremont prompt.** Direct admitted hour ≥7 × weekday in September 2015, issue 32. It gained 25.635 / 37.842 over its two component fits. Staged considered the exact hour stump, which lost 1.117 nats to its incumbent, and stayed global through the assessment window.
- **Thomas delayed.** In November 2024, issue 34, both policies moved beyond their global incumbents. Direct admitted hour ≥12 × Sunday and staged admitted its hour component. Direct's forward gain over Sunday was 2.355 nats, just above $\log 10=2.303$. The two arms' A probabilities differed on 262 of the 2,494 held readings following that decision. The resulting staged-minus-direct gain was −11.220.
- **Thomas prompt.** The review opened at issue 28 with identical +0.25 global incumbents and refits. The hour ≥15 × weekday pair gained 12.108 over the incumbent, 9.032 over weekday, and only 1.732 over the hour stump. Direct retained the global offset. Staged nominated that same hour stump, which gained 10.376 over the incumbent and entered service in September 2024, issue 32. Direct and global issued identical A probabilities on all 17,540 scored hours. The comparison with staged gained 48.822 nats over the 16 later months. This records a field instance of the single-nominee mechanism and its subsequent outcomes. [Constructed single-nominee comparison](ORDER.md)

## What the searches cost

Numbers in the search columns are **pair candidates examined / eligible**, summed over original openings. The final column gives measured median **bank-plus-direct / bank-plus-fixed-pair** scored issuing time in µs per intended hour. It includes the initial scored opening and counts the shared calendar and bank once for each standalone policy. The checker also recalculates incremental issue and full release measurements from the three timed passes recorded in each cost artifact.

| Site and clock | Direct pair scans | Immediate fixed-pair scans | Standalone issue µs/hour |
|---|---:|---:|---:|
| Fremont delayed | 325 / 69 | 1,625 / 345 | 8.55 / 21.56 |
| Fremont prompt | 650 / 138 | 1,950 / 414 | 12.54 / 21.94 |
| Thomas delayed | 650 / 138 | 1,625 / 345 | 13.83 / 13.56 |
| Thomas prompt | 1,950 / 414 | 1,950 / 414 | 18.91 / 15.07 |

The prompt Thomas direct arm continued to price all pairs at each opening despite ending with the same A forecasts as global-only. Its additional stump comparisons and prospective validation still required work. [Fremont standalone costs](../evaluation/fremont/standalone_costs.json) · [Thomas standalone costs](../evaluation/thomas/standalone_costs.json)

Each site's clean reissue reproduced 29 deterministic artifacts byte for byte. The read-only checker matches their original issue and result hashes to those receipts, verifies standalone cost accounting, joins the original scalar A forecasts to the archived labels by timestamp, regenerates every date mask, and verifies the learner-visible A on every scored hour. It prices all six new arms, reproduces the class and whole-window native comparisons, checks installed states against the decision clock, and verifies the cost medians. Run `python3 -B research/growth_coordination_20261120/round_24/theory/check_field.py` from the repository root. [Checker](check_field.py) · [Fremont clean reissue](../evaluation/fremont/reproduction.json) · [Thomas clean reissue](../evaluation/thomas/reproduction.json)
