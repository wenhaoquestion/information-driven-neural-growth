# Placing 1,746 observation shifts on the Burke–Gilman Trail

The separate gate covered **five more high-volume direction-hours than the standard joint gate** under delayed release, 1,256 versus 1,251 known hits. All 77 selected direction-hours with missing labels were common to both schedules, so the full-panel difference is exactly +5. Under prompt release the separate gate had three fewer known hits, and the sharp difference ranges from **−13 to +7**. A hit is an assigned direction-hour with at least 25 reported bicycle passages. [Registered decision rule](allocation_protocol.md) · [Monthly schedules and results](allocation.json)

Across January 2023–December 2024, each arm could cover 1,746 of 17,540 intended hours, with one direction per selected hour. Monthly schedules used the original issued probabilities, a budget of 10% rounded down, and the registered hash order for exact ties. Under delayed release, both gates assigned 100 northbound and 1,646 southbound shifts. Their five-hit difference came from southbound assignments. Under prompt release the separate gate assigned 55 northbound shifts and the joint gate assigned 76. [Every selected shift, issued probability and label](allocation_shifts.csv.gz)

| Separate gate minus comparator | Delayed known difference | Delayed sharp range | Prompt known difference | Prompt sharp range |
|---|---:|---:|---:|---:|
| Standard joint gate | +5 | +5 | −3 | [−13, +7] |
| Separate gate without deletion fallback | +4 | +4 | −7 | [−17, +3] |
| Original seasonal calendar or fixed warm predictor | +10 | +10 | −5 | [−23, +10] |
| Quarter calendar | +19 | [+9, +29] | +8 | [−15, +28] |
| Pooled 144-cell calendar | +2 | [−12, +16] | −14 | [−43, +12] |

The **pooled 144-cell calendar** had the most known hits of the fixed-form calendar and warm controls on both clocks, 1,254 delayed and 1,255 prompt. It chose southbound for every shift. The separate gate's difference from this calendar has an uncertain sign on both clocks. The original seasonal base, fixed warm anchor and fixed warm two-term model selected exactly the same shifts as each other. Each paired range uses the missing labels on the two schedules' exclusive selections. [Shift ledger](allocation_shifts.csv.gz) · [Directional calendar definition](../BRIEF.md)

## Timing and ties

The two gates selected the same 872 shifts in 2023 under each release clock. In 2024 they changed 111 assignments across six delayed-release months and 139 assignments across nine prompt-release months. For delayed release the largest positive monthly difference was +3 in June and the largest negative difference was −3 in August. All missing-label uncertainty in the prompt paired difference came from December 2024. Each gate selected ten missing direction-hours that the other did not select that month. [Monthly comparisons](allocation.json)

Averaging the coverage over equally scored hours changes the combined delayed difference from +5 to **+3.44 expected hits**, with exact cancellation of missing labels. For prompt release the expected difference on known labels becomes **−3.50**, with a sharp range of **[−13.50, +6.50]**. Both differences again arise entirely in 2024. For the delayed separate gate, 21 of 24 months had a group of hours tied at the cutoff from which only some could receive shifts. No eligible hour tied its two directions on either of the two gates or clocks. [Tie sensitivity](allocation_ties.md) · [Exact paired bounds and attainable hit counts for all arms](allocation_ties.json)

## All registered arms and the uniform reference

| Deterministic schedule | Delayed known hits | Delayed selected missing | Prompt known hits | Prompt selected missing |
|---|---:|---:|---:|---:|
| Separate gate | 1,256 | 77 | 1,241 | 74 |
| Separate without fallback | 1,252 | 77 | 1,248 | 74 |
| Standard joint or stricter joint | 1,251 | 77 | 1,244 | 74 |
| Pooled 144-cell calendar | 1,254 | 77 | 1,255 | 77 |
| Seasonal base, warm anchor or fixed warm two-term model | 1,246 | 77 | 1,246 | 77 |
| Quarter calendar | 1,237 | 77 | 1,233 | 77 |
| Protected two, mutable one or their 50:50 mixture | 1,229 | 77 | 1,223 | 77 |
| Immediate mutable two | 1,216 | 74 | 1,201 | 74 |

Rows grouping several arms had identical deterministic selected slots on both clocks. The uniform feasible reference chooses each month's required hours uniformly and each selected direction with probability one half. Its expected known hits are **455.24**. Across all completions of missing labels, its expected total ranges from **455.24 to 535.56** on both clocks. Choosing shifts uniformly removes the dependence on model forecasts and release timing. These are retrospective observation-coverage counts at an illustrative staffing level. [Deterministic totals including uniform expectation](allocation.json) · [Marginal-probability optimality and finite examples](allocation_theory.md)
