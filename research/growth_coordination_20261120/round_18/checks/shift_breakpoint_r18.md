# The 2026 forecast updates left every observation shift in place

The fixed warm reference, unrestricted warm-start proposal and protected forecast selected **the same 581 direction-hours in the same monthly rank order** on each release clock. The fixed plan maximized forecast hits over the full range from zero to 100% proposal weight in each of the eight months. The protected policy’s loss allowance therefore had no effect on which shifts the schedule covered, even after the proposal began issuing different probabilities. [Monthly results and witnesses](shift_breakpoint_r18.json) · [Original ranked schedules](../evaluation/schedule.csv.gz)

## Where a change could first have occurred

In seven delayed and six prompt months the reference and proposal issued identical probabilities. Their primary protected exposure was one. In the remaining three clock-months the forecasts differed on every one of the 1,488 direction-hours, yet all 74 selected shifts stayed in place even at full exposure. The first strictly better feasible exchange in each would require extrapolation past the proposal. Each number in the last column counts selected-direction / feasible-alternative pairs tying at that first extrapolated threshold. [Exact rational thresholds and all binding coordinates](shift_breakpoint_r18.json) · [Actual pre-issue exposures](../evaluation/exposure.csv)

| Release | Month | Actual proposal weight | First crossing if extrapolated | Binding exchange pairs |
| --- | --- | ---: | ---: | ---: |
| Two blocks | August | 0.318669 | 2.128001 | 231 |
| One block | July | 0.316075 | 2.658682 | 115 |
| One block | August | 0.324078 | 2.122398 | 231 |

No exchange became strictly better at zero or elsewhere in [0,1]. February through August had feasible exchanges tied for the full interval under both clocks. Their slopes and intercepts were identical, and the registered hash consistently selected the same assignment. January had no such tie on either clock. On every panel the protected schedule ranked directly from its archived probabilities also agreed with the rank under exact rational interpolation at the issued exposure, including panels where the issued row probability differed by one binary64 step from the nearest exact value. [Tie, rounding and selection checks](shift_breakpoint_r18.json)

## Expected and observed hits

Each clock offered 11,662 direction-hours across both directions, all of which settled. All three plans spent the monthly budget of one shift per ten hours, rounded down, with at most one direction per hour. They selected 12 northbound and 569 southbound shifts in total. A hit was a selected direction-hour recording at least 25 pedestrian passages. “Forecast hits” sums the respective model’s probabilities on the 581 selected rows. Scoring each plan and the fixed plan with a common forecast gives exactly zero predicted lift, zero observed lift and sharp completion bounds of [0, 0] for every comparison. [Plan overlaps and signed directional bounds](shift_breakpoint_r18.json) · [Official allocation totals](../evaluation/allocations_by_policy.csv)

| Release | Observed hits / selected | Hit rate | North hits / shifts | South hits / shifts | Forecast hits, fixed / protected / unrestricted |
| --- | ---: | ---: | ---: | ---: | ---: |
| Two blocks | 550 / 581 | 94.66% | 7 / 12 | 543 / 569 | 519.696 / 519.707 / 519.730 |
| One block | 549 / 581 | 94.49% | 7 / 12 | 542 / 569 | 519.860 / 519.884 / 519.935 |

The audit read the sealed panels and issue receipts, cross-checked all 16 primary exposures against the exposure export, and reconstructed all 48 official ranked schedules with their original tie hashes and row probabilities. It applied the previously tested exact exchange calculation to the fresh holdout. Its small-grid fixture checks every feasible plan under zero and positive ties and enumerates sharp bounds under missing labels. The same schedule can coexist with changed forecast log loss. These observational counts measure coverage at the chosen times and directions. [Registered calculation](shift_breakpoints.md) · [Runnable adapter](shift_breakpoint_r18.py) · [Input and code digests](shift_breakpoint_r18.json) · [Public forecast results](../evaluation/RESULTS.md)
