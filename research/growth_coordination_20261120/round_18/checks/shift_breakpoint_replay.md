# How much could the forecast change before the observation shifts moved?

On the January 2024–December 2025 Thomas Street archive, the fixed plan remained optimal throughout the entire interpolation from the warm fitted reference to fitted H=8 in **13 of 24 months on each release clock**. In the other 11 months, the exposure chosen by the protected replay exceeded the first strict change in optimality. The resulting schedule covered two more busy direction-hours than the fixed plan under delayed releases and one more under prompt releases. The unrestricted schedule covered four fewer on each clock. Each plan allocated 1,746 shifts. A hit means the chosen direction-hour recorded at least 25 pedestrian passages. [Original forecast panels](../../round_17/evaluation/panels.csv.gz) · [Protected mixture receipt](../../round_17/checks/protected_mix.json) · [Monthly breakpoint and outcome data](shift_breakpoint_replay.json)

## Coverage and forecast expectations

“Forecast hits” sums each plan’s own issued probabilities over its selected rows. “Predicted lift” scores the plan *and the reference schedule* with the same forecast, isolating the change of assignments. All chosen rows settled. Each observed difference therefore also gives both sharp completion bounds. [Directional results, shared and discordant counts](shift_breakpoint_replay.json)

| Release | Schedule | North / south shifts | Replaced reference shifts | Forecast hits | Predicted lift | Observed hits | Observed change vs fixed, north / south |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Two blocks | Fixed reference | 61 / 1,685 | 0 | 1,470.67 | 0 | 1,633 | 0 / 0 |
| Two blocks | Protected mixture | 36 / 1,710 | 88 | 1,472.60 | +1.00 | 1,635 | −14 / +16 |
| Two blocks | Unrestricted fitted H=8 | 86 / 1,660 | 233 | 1,478.31 | +6.34 | 1,629 | +22 / −26 |
| One block | Fixed reference | 73 / 1,673 | 0 | 1,476.35 | 0 | 1,630 | 0 / 0 |
| One block | Protected mixture | 56 / 1,690 | 163 | 1,479.39 | +2.51 | 1,631 | −1 / +2 |
| One block | Unrestricted fitted H=8 | 105 / 1,641 | 235 | 1,482.76 | +7.34 | 1,626 | +37 / −41 |

On delayed releases, protected and reference selected 1,658 identical shifts. Their 88 unique selections on each side captured 71 and 69 events. On prompt releases they shared 1,583, and their 163 unique selections each captured 133 and 132. Compared directly with unrestricted, protected replaced 145 assignments and captured six more events on the delayed clock. It replaced 72 and captured five more on the prompt clock. The probability-based gains are forecast expectations. The counts measure coverage under these schedules and do not establish an effect of staffing on pedestrian activity. [Comparison records](shift_breakpoint_replay.json)

## When the first assignment could change

Each row below gives the largest exposure λ* through which the fixed plan remains an expected-hit maximizer, the actual protected exposure, and the number of reference assignments it replaced. Thresholds are rounded for display. In the 13 omitted months on each clock the threshold exceeded one, and all three schedules selected the same direction-hours. [Exact rational thresholds, all binding pairs and monthly budgets](shift_breakpoint_replay.json)

| Month | Two-block λ* | Issued λ | Replaced | One-block λ* | Issued λ | Replaced |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2024-01 | .09521 | .68986 | 20 | .25120 | .55928 | 22 |
| 2024-02 | .12722 | .37284 | 4 | .25605 | .98840 | 12 |
| 2024-05 | .03822 | .60617 | 8 | .00359 | .92654 | 20 |
| 2024-11 | .06431 | .31490 | 8 | .00907 | .53785 | 29 |
| 2024-12 | .19840 | .32233 | 4 | .01066 | .54106 | 13 |
| 2025-01 | .02972 | .33210 | 4 | .13170 | .56542 | 4 |
| 2025-02 | .01269 | .35721 | 4 | .01900 | .59599 | 8 |
| 2025-03 | .17234 | .30718 | 5 | .46710 | .51017 | 10 |
| 2025-05 | .06262 | .31739 | 11 | .04751 | .52428 | 16 |
| 2025-11 | .01209 | .32308 | 16 | .09971 | .52918 | 24 |
| 2025-12 | .53230 | .56227 | 4 | .07859 | 1.00000 | 5 |

No strict crossing occurred at zero. All reference schedules at zero reproduced the official selections and ranked order. In 23/24 months on each clock, at least one feasible exchange had equal intercept and slope, so its tie persisted for the whole interval. At the exact interior threshold the original fixed plan still attained the maximum forecast hit sum in all 11 months. The official hash tie rule already selected a different optimum at that equality in 10/11 months on each clock. Immediately above the threshold, the fixed plan lost optimality in all 11. No actual protected exposure landed exactly on that first boundary. [Monthly tie and right-limit counts](shift_breakpoint_replay.json)

## Independent checks and scope

The checker compared a selected direction with its opposite and both directions of every unselected hour, producing 2,301,190 exchange inequalities per clock. It used exact integer numerators for the original binary64 probabilities and exact rational crossing locations. It independently reproduced all 96 ranked endpoint allocations from their published direction-hours and SHA tie keys. The issued protected probabilities reproduced all 48 archived monthly digests using the replay’s three float64 arithmetic operations. Their ranked schedules also agreed with exact interpolation at the recorded exposure. A fixture enumerated 270 feasible plans across 40 small grids, evaluated 182 exposure values including exact ties at zero and on both sides of a positive threshold, and checked the shared-missing and discordant-label bounds across 32 complete assignments. [Runnable checker](shift_breakpoint_replay.py) · [Checks, coordinate witnesses and input SHA-256 digests](shift_breakpoint_replay.json) · [Original official schedules](../../round_17/evaluation/schedule.csv.gz)

This is a historical replay of the original R17 fitted H=8 proposal, which began with an empty residual. The allowance was 74.4 nats. The replay used the archived monthly exposures chosen before settlement. It supplies no evidence about the new 2026 target period or the Round 18 warm-start proposal. [Registered diagnostic](shift_breakpoints.md) · [Protected replay verification](../../round_17/checks/protected_mix.verification.json)
