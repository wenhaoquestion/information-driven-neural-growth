# Learning pedestrian interaction strength at the Thomas Street Overpass

On delayed release, fitted H=8 saved 11.706 nats against coarse H=8 over 35,080 settled direction-hours. Its sharp full-panel loss difference runs from -11.706 to -11.706 nats. Fitted lower throughout.

On prompt release, fitted H=8 saved 13.940 nats against coarse H=8 over 35,080 settled direction-hours. Its sharp full-panel loss difference runs from -13.940 to -13.940 nats. Fitted lower throughout.

The City counter records directional pedestrian passages on the Thomas Street Overpass in Seattle. Each monthly issue predicted at least 25 passages in one direction during an hour. January 2022 through December 2023 supplied the warm period. The January 2024 through December 2025 holdout contained 35,080 direction-hours, 15,648 settled positives and 0 missing labels. The same northbound and southbound targets were issued before their outcomes or availability were known. Delayed feedback arrives after two month-starts and prompt feedback after one. [Registered evaluation](PROTOCOL.md) · [Source and coverage](source/README.md)

All target months settled completely, so every missing-label bound equals the measured contrast. The first two warm months remained in the chronology despite having no usable readings. The City archive was retrieved after the study dates, and the release schedules simulate when feedback became available.

On delayed feedback the primary gain was 0.334 nats per 1,000 direction-hours. Fixed warm fitted triple had the lowest observed loss, 8.204 nats below fitted H=8. With the same 1,746-shift budget, fitted H=8 covered 1,629 busy shifts against 1,632 for coarse H=8.

On prompt feedback the primary gain was 0.397 nats per 1,000 direction-hours. Fixed warm fitted triple had the lowest observed loss, 6.886 nats below fitted H=8. With the same 1,746-shift budget, fitted H=8 covered 1,626 busy shifts against 1,631 for coarse H=8.

## Loss across all policies

| Policy | Delayed nats | Per 1,000 valid | Fit8 − policy | Prompt nats | Per 1,000 valid | Fit8 − policy |
| --- | --- | --- | --- | --- | --- | --- |
| Fitted triples, H=8 | 10,589.179 | 301.858 | +0.000 | 10,523.412 | 299.983 | +0.000 |
| Coarse triples, H=8 | 10,600.885 | 302.192 | -11.706 | 10,537.353 | 300.381 | -13.940 |
| Fitted triples, H=1 | 10,595.359 | 302.034 | -6.180 | 10,544.577 | 300.587 | -21.165 |
| Coarse triples, H=1 | 10,600.885 | 302.192 | -11.706 | 10,537.353 | 300.381 | -13.940 |
| Fine grid, H=8 | 10,597.014 | 302.081 | -7.836 | 10,539.446 | 300.440 | -16.034 |
| Seasonal calendar | 10,600.885 | 302.192 | -11.706 | 10,537.353 | 300.381 | -13.940 |
| Fixed warm anchor | 10,600.885 | 302.192 | -11.706 | 10,537.353 | 300.381 | -13.940 |
| Fixed warm fitted triple | 10,580.975 | 301.624 | +8.204 | 10,516.526 | 299.787 | +6.886 |
| Immediate fitted triples | 10,610.794 | 302.474 | -21.616 | 10,521.206 | 299.920 | +2.207 |
| Fixed fine-grid bank | 10,612.032 | 302.509 | -22.854 | 10,524.374 | 300.011 | -0.962 |
| Fitted pair, H=8 | 10,875.178 | 310.011 | -286.000 | 10,531.214 | 300.206 | -7.801 |
| Quarter calendar | 10,886.398 | 310.331 | -297.220 | 10,722.644 | 305.663 | -199.232 |
| Pooled 144-cell calendar | 12,687.098 | 361.662 | -2,097.920 | 12,500.858 | 356.353 | -1,977.446 |

| Paired strategies | Delayed observed | Lower | Upper | Prompt observed | Lower | Upper |
| --- | --- | --- | --- | --- | --- | --- |
| fit8 − coarse8 | -11.706 | -11.706 | -11.706 | -13.940 | -13.940 | -13.940 |
| fit1 − coarse1 | -5.526 | -5.526 | -5.526 | +7.224 | +7.224 | +7.224 |
| fit8 − fit1 | -6.180 | -6.180 | -6.180 | -21.165 | -21.165 | -21.165 |
| coarse8 − coarse1 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 |
| fit8 − fine8 | -7.836 | -7.836 | -7.836 | -16.034 | -16.034 | -16.034 |
| fit8 − fixed_fit | +8.204 | +8.204 | +8.204 | +6.886 | +6.886 | +6.886 |
| fit8 − immediate | -21.616 | -21.616 | -21.616 | +2.207 | +2.207 | +2.207 |
| fit8 − bank | -22.854 | -22.854 | -22.854 | -0.962 | -0.962 | -0.962 |
| coarse8 − bank | -11.148 | -11.148 | -11.148 | +12.979 | +12.979 | +12.979 |
| fit8 − pair8 | -286.000 | -286.000 | -286.000 | -7.801 | -7.801 | -7.801 |
| fit8 − base | -11.706 | -11.706 | -11.706 | -13.940 | -13.940 | -13.940 |

With delayed feedback the fitted-minus-coarse loss changed from -5.526 nats at H=1 to -11.706 at H=8. The difference in differences was -6.180. Fitted H=8 had +42.072 nats northbound and -53.778 southbound against coarse H=8. It had lower loss in 10 months, equal loss in 2 and higher loss in 12.

With prompt feedback the fitted-minus-coarse loss changed from +7.224 nats at H=1 to -13.940 at H=8. The difference in differences was -21.165. Fitted H=8 had +50.682 nats northbound and -64.622 southbound against coarse H=8. It had lower loss in 11 months, equal loss in 1 and higher loss in 12.

A negative loss difference favors the first strategy. The 2 × 2 comparison distinguishes fitted versus coarse coefficients at a fixed horizon from changing the maximum evidence horizon for one coefficient family. The fine grid, fixed bank, lower-order pair and calendars were prespecified operational comparisons.

| Period | Direction | Intended | Valid | Missing | ≥25 | Delayed Δ | Lower | Upper | Prompt Δ | Lower | Upper |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2024–2025 | both | 35080 | 35080 | 0 | 15648 | -11.71 | -11.71 | -11.71 | -13.94 | -13.94 | -13.94 |
| 2024 | both | 17564 | 17564 | 0 | 7996 | -5.13 | -5.13 | -5.13 | -7.30 | -7.30 | -7.30 |
| 2025 | both | 17516 | 17516 | 0 | 7652 | -6.57 | -6.57 | -6.57 | -6.64 | -6.64 | -6.64 |
| 2024-01 | both | 1488 | 1488 | 0 | 390 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2024-02 | both | 1392 | 1392 | 0 | 473 | +0.00 | +0.00 | +0.00 | -3.36 | -3.36 | -3.36 |
| 2024-03 | both | 1486 | 1486 | 0 | 637 | -3.00 | -3.00 | -3.00 | -3.08 | -3.08 | -3.08 |
| 2024-04 | both | 1440 | 1440 | 0 | 697 | +2.75 | +2.75 | +2.75 | +3.37 | +3.37 | +3.37 |
| 2024-05 | both | 1488 | 1488 | 0 | 801 | +3.04 | +3.04 | +3.04 | +3.59 | +3.59 | +3.59 |
| 2024-06 | both | 1440 | 1440 | 0 | 835 | +0.51 | +0.51 | +0.51 | +0.67 | +0.67 | +0.67 |
| 2024-07 | both | 1488 | 1488 | 0 | 919 | +1.23 | +1.23 | +1.23 | +1.52 | +1.52 | +1.52 |
| 2024-08 | both | 1488 | 1488 | 0 | 851 | +1.77 | +1.77 | +1.77 | +2.11 | +2.11 | +2.11 |
| 2024-09 | both | 1440 | 1440 | 0 | 819 | +1.44 | +1.44 | +1.44 | +0.37 | +0.37 | +0.37 |
| 2024-10 | both | 1488 | 1488 | 0 | 739 | -6.49 | -6.49 | -6.49 | -6.38 | -6.38 | -6.38 |
| 2024-11 | both | 1438 | 1438 | 0 | 478 | -4.02 | -4.02 | -4.02 | -3.83 | -3.83 | -3.83 |
| 2024-12 | both | 1488 | 1488 | 0 | 357 | -2.37 | -2.37 | -2.37 | -2.29 | -2.29 | -2.29 |
| 2025-01 | both | 1488 | 1488 | 0 | 504 | -1.24 | -1.24 | -1.24 | -1.22 | -1.22 | -1.22 |
| 2025-02 | both | 1344 | 1344 | 0 | 429 | -4.85 | -4.85 | -4.85 | -4.76 | -4.76 | -4.76 |
| 2025-03 | both | 1486 | 1486 | 0 | 599 | -1.53 | -1.53 | -1.53 | -1.47 | -1.47 | -1.47 |
| 2025-04 | both | 1440 | 1440 | 0 | 741 | +2.22 | +2.22 | +2.22 | +2.18 | +2.18 | +2.18 |
| 2025-05 | both | 1488 | 1488 | 0 | 832 | +0.35 | +0.35 | +0.35 | +0.31 | +0.31 | +0.31 |
| 2025-06 | both | 1440 | 1440 | 0 | 869 | +1.33 | +1.33 | +1.33 | +1.27 | +1.27 | +1.27 |
| 2025-07 | both | 1488 | 1488 | 0 | 894 | +1.18 | +1.18 | +1.18 | +1.11 | +1.11 | +1.11 |
| 2025-08 | both | 1488 | 1488 | 0 | 802 | +0.73 | +0.73 | +0.73 | +0.66 | +0.66 | +0.66 |
| 2025-09 | both | 1440 | 1440 | 0 | 699 | -3.49 | -3.49 | -3.49 | -3.45 | -3.45 | -3.45 |
| 2025-10 | both | 1488 | 1488 | 0 | 595 | +0.46 | +0.46 | +0.46 | +0.44 | +0.44 | +0.44 |
| 2025-11 | both | 1438 | 1438 | 0 | 421 | -0.20 | -0.20 | -0.20 | -0.22 | -0.22 | -0.22 |
| 2025-12 | both | 1488 | 1488 | 0 | 267 | -1.53 | -1.53 | -1.53 | -1.50 | -1.50 | -1.50 |
| 2024–2025 | northbound | 17540 | 17540 | 0 | 6956 | +42.07 | +42.07 | +42.07 | +50.68 | +50.68 | +50.68 |
| 2024–2025 | southbound | 17540 | 17540 | 0 | 8692 | -53.78 | -53.78 | -53.78 | -64.62 | -64.62 | -64.62 |
| 2024 | northbound | 8782 | 8782 | 0 | 3556 | +25.38 | +25.38 | +25.38 | +34.57 | +34.57 | +34.57 |
| 2024 | southbound | 8782 | 8782 | 0 | 4440 | -30.52 | -30.52 | -30.52 | -41.87 | -41.87 | -41.87 |
| 2025 | northbound | 8758 | 8758 | 0 | 3400 | +16.69 | +16.69 | +16.69 | +16.11 | +16.11 | +16.11 |
| 2025 | southbound | 8758 | 8758 | 0 | 4252 | -23.26 | -23.26 | -23.26 | -22.75 | -22.75 | -22.75 |

The two coarse policies left the warm seasonal forecast unchanged on both clocks. A finer coefficient grid reduced delayed loss by less than fitting, and slightly increased prompt loss versus coarse. Immediate fitted reselection lost to H=8 on the delayed clock but narrowly beat it on the prompt clock. These control paths appear in the tables regardless of which had lower loss.

The bounds hold the two original forecast paths fixed. For each missing direction-hour they use one common unknown binary outcome and add the smaller or larger paired loss difference. They can determine, reverse or leave unresolved the ordering on the full intended panel. The two directions share measurement conditions and release dates. The CSVs include directional results within every month, all 78 policy pairs and available-case denominators. [Scores](scores.csv) · [Pair contrasts and bounds](contrasts.csv) · [Primary bounds](bounds.csv) · [Endpoint witnesses](bounds_witness.csv.gz)

## Which shifts would have been selected

The original month-start forecasts allocate exactly floor(H/10) observation shifts across H distinct intended hours, with at most one direction chosen per hour. The greatest unrounded probability wins. The previously registered hash breaks ties. Ranks are frozen before any observation settles. A covered event is a chosen direction-hour with at least 25 recorded pedestrian passages.

| Policy | Delayed shifts | Known hits | Unknown shifts | Possible hits | Σ issued p | Prompt shifts | Known hits | Unknown shifts | Possible hits | Σ issued p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Fitted triples, H=8 | 1746 | 1629 | 0 | 1629–1629 | 1,478.3 | 1746 | 1626 | 0 | 1626–1626 | 1,482.8 |
| Coarse triples, H=8 | 1746 | 1632 | 0 | 1632–1632 | 1,462.9 | 1746 | 1631 | 0 | 1631–1631 | 1,466.5 |
| Fitted triples, H=1 | 1746 | 1628 | 0 | 1628–1628 | 1,474.4 | 1746 | 1630 | 0 | 1630–1630 | 1,483.2 |
| Coarse triples, H=1 | 1746 | 1632 | 0 | 1632–1632 | 1,462.9 | 1746 | 1631 | 0 | 1631–1631 | 1,466.5 |
| Fine grid, H=8 | 1746 | 1631 | 0 | 1631–1631 | 1,478.2 | 1746 | 1627 | 0 | 1627–1627 | 1,489.9 |
| Seasonal calendar | 1746 | 1632 | 0 | 1632–1632 | 1,462.9 | 1746 | 1631 | 0 | 1631–1631 | 1,466.5 |
| Fixed warm anchor | 1746 | 1632 | 0 | 1632–1632 | 1,462.9 | 1746 | 1631 | 0 | 1631–1631 | 1,466.5 |
| Fixed warm fitted triple | 1746 | 1633 | 0 | 1633–1633 | 1,470.7 | 1746 | 1630 | 0 | 1630–1630 | 1,476.3 |
| Immediate fitted triples | 1746 | 1622 | 0 | 1622–1622 | 1,485.4 | 1746 | 1621 | 0 | 1621–1621 | 1,490.7 |
| Fixed fine-grid bank | 1746 | 1624 | 0 | 1624–1624 | 1,481.7 | 1746 | 1620 | 0 | 1620–1620 | 1,487.5 |
| Fitted pair, H=8 | 1746 | 1658 | 0 | 1658–1658 | 1,537.7 | 1746 | 1651 | 0 | 1651–1651 | 1,523.9 |
| Quarter calendar | 1746 | 1640 | 0 | 1640–1640 | 1,435.6 | 1746 | 1647 | 0 | 1647–1647 | 1,451.0 |
| Pooled 144-cell calendar | 1746 | 1655 | 0 | 1655–1655 | 1,435.2 | 1746 | 1659 | 0 | 1659–1659 | 1,442.7 |

| Clock | Schedules | Shared | Shared unknown | First only | Second only | Unknown first only | Unknown second only | Known hit Δ | Full lower | Full upper |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | fit8 − coarse8 | 1574 | 0 | 172 | 172 | 0 | 0 | -3 | -3 | -3 |
| delayed | fit1 − coarse1 | 1617 | 0 | 129 | 129 | 0 | 0 | -4 | -4 | -4 |
| delayed | fit8 − fit1 | 1695 | 0 | 51 | 51 | 0 | 0 | 1 | 1 | 1 |
| delayed | coarse8 − coarse1 | 1746 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| delayed | fit8 − base | 1574 | 0 | 172 | 172 | 0 | 0 | -3 | -3 | -3 |
| delayed | coarse8 − base | 1746 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| delayed | fit8 − bank | 1594 | 0 | 152 | 152 | 0 | 0 | 5 | 5 | 5 |
| delayed | coarse8 − bank | 1508 | 0 | 238 | 238 | 0 | 0 | 8 | 8 | 8 |
| delayed | fit8 − pair8 | 1420 | 0 | 326 | 326 | 0 | 0 | -29 | -29 | -29 |
| prompt | fit8 − coarse8 | 1552 | 0 | 194 | 194 | 0 | 0 | -5 | -5 | -5 |
| prompt | fit1 − coarse1 | 1550 | 0 | 196 | 196 | 0 | 0 | -1 | -1 | -1 |
| prompt | fit8 − fit1 | 1668 | 0 | 78 | 78 | 0 | 0 | -4 | -4 | -4 |
| prompt | coarse8 − coarse1 | 1746 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | fit8 − base | 1552 | 0 | 194 | 194 | 0 | 0 | -5 | -5 | -5 |
| prompt | coarse8 − base | 1746 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | fit8 − bank | 1543 | 0 | 203 | 203 | 0 | 0 | 6 | 6 | 6 |
| prompt | coarse8 − bank | 1460 | 0 | 286 | 286 | 0 | 0 | 11 | 11 | 11 |
| prompt | fit8 − pair8 | 1416 | 0 | 330 | 330 | 0 | 0 | -25 | -25 | -25 |

| Clock | Year | Direction | Fit8 shifts | Coarse8 shifts | Fit8 settled | Fit8 hits | Coarse8 hits | Shared | Known Δ | Lower | Upper |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | 2024 | both | 874 | 874 | 874 | 816 | 818 | 805 | -2 | -2 | -2 |
| delayed | 2025 | both | 872 | 872 | 872 | 813 | 814 | 769 | -1 | -1 | -1 |
| delayed | 2024 | northbound | 33 | 0 | 33 | 24 | 0 | 0 | 24 | 24 | 24 |
| delayed | 2024 | southbound | 841 | 874 | 841 | 792 | 818 | 805 | -26 | -26 | -26 |
| delayed | 2025 | northbound | 53 | 0 | 53 | 43 | 0 | 0 | 43 | 43 | 43 |
| delayed | 2025 | southbound | 819 | 872 | 819 | 770 | 814 | 769 | -44 | -44 | -44 |
| prompt | 2024 | both | 874 | 874 | 874 | 814 | 817 | 775 | -3 | -3 | -3 |
| prompt | 2025 | both | 872 | 872 | 872 | 812 | 814 | 777 | -2 | -2 | -2 |
| prompt | 2024 | northbound | 56 | 0 | 56 | 48 | 0 | 0 | 48 | 48 | 48 |
| prompt | 2024 | southbound | 818 | 874 | 818 | 766 | 817 | 775 | -51 | -51 | -51 |
| prompt | 2025 | northbound | 49 | 0 | 49 | 39 | 0 | 0 | 39 | 39 | 39 |
| prompt | 2025 | southbound | 823 | 872 | 823 | 773 | 814 | 777 | -41 | -41 | -41 |

A uniform feasible randomized plan would cover between 779.18 and 779.18 expected busy shifts over the full holdout. Model schedules share the same budget of 1,746. Positive paired hit differences favor the first schedule. Shared unknown slots cancel. The lower endpoint subtracts uncertain shifts unique to the second plan, and the upper includes uncertain shifts unique to the first. The sum of scheduled probabilities is a forecast. Staffing effects and monetary costs were unobserved. [Every selected shift](schedule.csv.gz) · [All allocation comparisons](allocation_contrasts.csv) · [Coverage by policy](allocations_by_policy.csv) · [Uniform schedule](uniform_allocation.csv)

| Clock | Threshold | Fit8 alerts | Known alerts | Unknown alerts | False alarms | Misses | All switches vs coarse8 | On, y=0/1 | Off, y=0/1 | Unknown on/off | Known cost Δ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | 0.20 | 20962 | 20962 | 0 | 5507 | 193 | 188 | 35/37 | 95/21 | 0/0 | -24.80 |
| delayed | 0.50 | 16021 | 16021 | 0 | 2413 | 2040 | 532 | 81/98 | 152/201 | 0/0 | +16.00 |
| delayed | 0.80 | 6020 | 6020 | 0 | 347 | 9975 | 986 | 37/378 | 59/512 | 0/0 | +9.20 |
| prompt | 0.20 | 20958 | 20958 | 0 | 5492 | 182 | 248 | 88/46 | 99/15 | 0/0 | -27.00 |
| prompt | 0.50 | 16019 | 16019 | 0 | 2384 | 2013 | 648 | 107/145 | 180/216 | 0/0 | -1.00 |
| prompt | 0.80 | 6180 | 6180 | 0 | 358 | 9826 | 1101 | 47/442 | 60/552 | 0/0 | +11.60 |

The delayed fit8-minus-coarse8 illustrative alert-cost differences were -24.8, +16.0, and +9.2 at the three thresholds. The most known busy shifts on this clock came from fitted pair, h=8 (1,658 covered).

The prompt fit8-minus-coarse8 illustrative alert-cost differences were -27.0, -1.0, and +11.6 at the three thresholds. The most known busy shifts on this clock came from pooled 144-cell calendar (1,659 covered).

Threshold alerts use p ≥ t without a monthly capacity limit. The illustrative cost weights false alarms by t and misses by 1−t on valid outcomes. [Every threshold decision](decisions.csv) · [Paired threshold switches](action_switches.csv)

## Which coefficients reached service

Every policy used the same seasonal base and, where applicable, the same frozen warm anchor. At an available issue the search used the latest four released blocks. For each fitted tuple it tested derivative signs at −1 and +1, then bisected any interior root. The coarse grid searched ±0.5 and ±1, while the fine grid also admitted ±0.125 and ±0.25. The bank combined the fine-grid entries and empty using their fixed priors and four-block likelihoods.

On delayed release, commissioning from 29,970 valid warm direction-hours gave signed-pair anchor ID 0. The fixed warm fitted residual selected physical ID 154 (hour>=20 × saturday × northbound) at coefficient -0.07428. [Warm decisions and original scores](commission.json)

On prompt release, commissioning from 31,458 valid warm direction-hours gave signed-pair anchor ID 0. The fixed warm fitted residual selected physical ID 154 (hour>=20 × saturday × northbound) at coefficient -0.09258. [Warm decisions and original scores](commission.json)

| Clock | Policy | Opened/closed tests | Upper | Lower | H cap | Terminal censor | Terminal approvals | Installed | Same-tuple refits | Shadows used | Discarded | Residual months |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | fit8 | 9 | 3 | 5 | 0 | 1 | 0 | 3 | 0 | 16 | 8 | 22 |
| delayed | coarse8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| delayed | fit1 | 12 | 2 | 5 | 5 | 0 | 0 | 2 | 0 | 12 | 0 | 22 |
| delayed | coarse1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| delayed | fine8 | 10 | 3 | 6 | 0 | 1 | 0 | 3 | 0 | 14 | 9 | 22 |
| delayed | pair8 | 11 | 6 | 5 | 0 | 0 | 1 | 5 | 0 | 13 | 11 | 22 |
| prompt | fit8 | 9 | 3 | 5 | 0 | 1 | 0 | 3 | 0 | 24 | 0 | 23 |
| prompt | coarse8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | fit1 | 24 | 8 | 2 | 14 | 0 | 0 | 8 | 1 | 24 | 0 | 23 |
| prompt | coarse1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | fine8 | 8 | 5 | 3 | 0 | 0 | 0 | 5 | 0 | 21 | 0 | 23 |
| prompt | pair8 | 20 | 9 | 11 | 0 | 0 | 1 | 8 | 1 | 24 | 0 | 23 |

| Clock | Policy | Nominated | First service | Action | New physical term | Coefficient | Historical gain | Fresh gain | Fresh panels | Fresh valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | fit8 | 2024-01 | 2024-03 | fill | hour>=20 × saturday × northbound | -0.12797 | +6.36 | +4.87 | 1 | 1488 |
| delayed | fit8 | 2024-07 | 2024-10 | swap | hour>=22 × sunday × northbound | -0.12523 | +5.62 | +3.52 | 2 | 2976 |
| delayed | fit8 | 2025-07 | 2025-12 | swap | hour>=22 × saturday × northbound | -0.11695 | +1.11 | +2.57 | 4 | 5904 |
| prompt | fit8 | 2024-01 | 2024-02 | fill | hour>=20 × saturday × northbound | -0.14303 | +8.10 | +5.08 | 1 | 1488 |
| prompt | fit8 | 2024-06 | 2024-09 | swap | hour>=22 × sunday × northbound | -0.12270 | +6.41 | +3.32 | 3 | 4416 |
| prompt | fit8 | 2025-06 | 2025-12 | swap | hour>=22 × saturday × northbound | -0.11588 | +1.07 | +3.48 | 6 | 8782 |

| Clock | Policy | First service | Edit | Months to next change | Subsequent settled rows | Validation gain | Actual gain before next edit | Gain if held to end |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | fit8 | 2024-03 | fill | 7 | 10270 | +4.87 | -7.74 | +11.57 |
| delayed | fit8 | 2024-10 | swap | 14 | 20442 | +3.52 | +0.71 | +0.62 |
| delayed | fit8 | 2025-12 | swap | 1 | 1488 | +2.57 | -0.48 | -0.48 |
| prompt | fit8 | 2024-02 | fill | 7 | 10222 | +5.08 | -4.83 | +11.97 |
| prompt | fit8 | 2024-09 | swap | 15 | 21882 | +3.32 | +2.56 | +2.46 |
| prompt | fit8 | 2025-12 | swap | 1 | 1488 | +3.48 | -0.49 | -0.49 |

No coarse policy opened a review on either clock. The fitted H=8 policy installed three weak negative triple coefficients per clock. Its first fill passed the positive likelihood boundary on the first fresh panel, then lost to the previous state over its first seven months of actual service. Later tests on each clock included a useful second change and a final December change that slightly increased loss in its only served month. Holding a fitted value fixed across fresh releases permitted evidence to accumulate, with eight already-issued comparison panels subsequently discarded on delayed feedback.

Positive historical gain measures selection on the four released blocks. Each fresh evidence update compares the frozen two correction functions at that month’s original base. Upper or lower crossing stops the test. Discarded overlapping shadows were issued and priced but supplied no subsequent decision evidence. An approval after the last issue has zero service. Neither an actual interaction nor its coefficient is identified by these station counts. [Every issued state and fitted value](service.csv) · [Closed reviews](reviews.csv) · [All used and discarded shadows](evidence.csv) · [Effective edits](edits.csv)

## Fitting, forecasting and scheduling costs

| Clock | Policy | Searches | Ranked representations | Tuple fits | Derivatives | Bisections | Boundary fits | Interior fits | Bank expert × rows | Original shadow rows | Used valid | Discarded rows |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | fit8 | 9 | 638 | 621 | 26703 | 25461 | 0 | 621 | 0 | 35080 | 23658 | 11422 |
| delayed | coarse8 | 24 | 6648 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| delayed | fit1 | 12 | 851 | 828 | 35604 | 33948 | 0 | 828 | 0 | 17656 | 17656 | 0 |
| delayed | coarse1 | 24 | 6648 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| delayed | fine8 | 11 | 6083 | 0 | 0 | 0 | 0 | 0 | 0 | 33594 | 20636 | 12958 |
| delayed | pair8 | 11 | 1066 | 1045 | 44935 | 42845 | 0 | 1045 | 0 | 35080 | 18906 | 16174 |
| delayed | fixed_fit | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| delayed | immediate | 24 | 1703 | 1656 | 71208 | 67896 | 0 | 1656 | 0 | 0 | 0 | 0 |
| delayed | bank | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 19399240 | 0 | 0 | 0 |
| prompt | fit8 | 9 | 638 | 621 | 26703 | 25461 | 0 | 621 | 0 | 35080 | 35080 | 0 |
| prompt | coarse8 | 24 | 6648 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | fit1 | 24 | 1703 | 1656 | 71208 | 67896 | 0 | 1656 | 0 | 35080 | 35080 | 0 |
| prompt | coarse1 | 24 | 6648 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | fine8 | 11 | 6083 | 0 | 0 | 0 | 0 | 0 | 0 | 30712 | 30712 | 0 |
| prompt | pair8 | 20 | 1939 | 1900 | 81700 | 77900 | 0 | 1900 | 0 | 35080 | 35080 | 0 |
| prompt | fixed_fit | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | immediate | 24 | 1703 | 1656 | 71208 | 67896 | 0 | 1656 | 0 | 0 | 0 | 0 |
| prompt | bank | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 19399240 | 0 | 0 | 0 |

| Clock | Policy | Warm seconds | First scored head issue s | Issue µs/direction-hour | Release µs/direction-hour | Peak retained numeric bound B | Peak kernel workspace B | Schedule ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | fit8 | 0.056 | 0.0201 | 6.832 | 0.212 | 401,672 | 1,106,584 | 17.87 |
| delayed | coarse8 | 0.056 | 0.0065 | 4.715 | 0.147 | 354,176 | 1,048,344 | 29.53 |
| delayed | fit1 | 0.058 | 0.0210 | 10.007 | 0.166 | 377,864 | 1,105,592 | 18.49 |
| delayed | coarse1 | 0.052 | 0.0064 | 5.251 | 0.133 | 354,176 | 1,048,344 | 27.71 |
| delayed | fine8 | 0.054 | 0.0079 | 3.226 | 0.175 | 401,672 | 1,287,832 | 15.48 |
| delayed | base | 0.004 | 0.0001 | 0.008 | 0.105 | 32,928 | 0 | 19.35 |
| delayed | anchor | 0.055 | 0.0002 | 0.073 | 0.141 | 141,656 | 306,648 | 15.64 |
| delayed | fixed_fit | 0.056 | 0.1080 | 3.177 | 0.124 | 1,298,816 | 2,760,392 | 20.07 |
| delayed | immediate | 0.053 | 0.0180 | 18.194 | 0.167 | 354,176 | 1,107,680 | 18.85 |
| delayed | bank | 0.055 | 0.0111 | 3.169 | 1.688 | 352,520 | 329,560 | 23.18 |
| delayed | pair8 | 0.058 | 0.0370 | 11.207 | 0.180 | 401,536 | 1,101,400 | 18.74 |
| delayed | quarter | 0.006 | — | 0.019 | 0.136 | 14,496 | 0 | 22.69 |
| delayed | cell144 | 0.003 | — | 0.005 | 0.059 | 5,280 | 0 | 18.24 |
| prompt | fit8 | 0.060 | 0.0192 | 6.661 | 0.197 | 324,368 | 1,107,958 | 14.14 |
| prompt | coarse8 | 0.062 | 0.0058 | 4.899 | 0.141 | 300,608 | 1,048,344 | 13.31 |
| prompt | fit1 | 0.057 | 0.0183 | 18.057 | 0.199 | 324,368 | 1,110,022 | 17.51 |
| prompt | coarse1 | 0.060 | 0.0057 | 5.047 | 0.137 | 300,608 | 1,048,344 | 13.64 |
| prompt | fine8 | 0.051 | 0.0074 | 2.717 | 0.209 | 324,368 | 1,287,832 | 12.78 |
| prompt | base | 0.004 | 0.0001 | 0.008 | 0.109 | 31,440 | 0 | 12.97 |
| prompt | anchor | 0.052 | 0.0002 | 0.056 | 0.135 | 88,088 | 306,648 | 20.99 |
| prompt | fixed_fit | 0.056 | 0.1308 | 3.799 | 0.131 | 1,298,816 | 2,915,312 | 12.60 |
| prompt | immediate | 0.054 | 0.0239 | 18.150 | 0.142 | 300,608 | 1,110,022 | 11.91 |
| prompt | bank | 0.054 | 0.0138 | 3.029 | 1.688 | 298,952 | 329,560 | 16.13 |
| prompt | pair8 | 0.056 | 0.0361 | 20.921 | 0.210 | 324,232 | 1,110,438 | 16.52 |
| prompt | quarter | 0.004 | — | 0.008 | 0.113 | 13,008 | 0 | 17.74 |
| prompt | cell144 | 0.004 | — | 0.005 | 0.061 | 3,792 | 0 | 13.82 |

On delayed feedback, fitting with H=8 cost 6.832 µs per intended direction-hour to issue, against 4.715 for coarse H=8, 3.169 for the full bank and 0.008 for seasonal. The shared schedule tie-key pass computed 35,080 digests in 30.76 ms.

On prompt feedback, fitting with H=8 cost 6.661 µs per intended direction-hour to issue, against 4.899 for coarse H=8, 3.029 for the full bank and 0.008 for seasonal. The shared schedule tie-key pass computed 35,080 digests in 38.78 ms.

Three chronological timing passes cover native heads. The three standalone calendars reproduced every issued value in three timed passes and a separate traced run. Head-plus-calendar figures sum the separate medians. First scored head issue includes warm commissioning; releases include terminal settlement. Retained numeric bounds add component peaks; fitted workspace, Python metadata, pending labels, overlapping shadows, bank arrays and separate traced peaks have distinct columns. Schedule time excludes label lookup and learning. Generating or serializing the original panels, feature arrays and audit files is outside these per-arm timings. [All 26 cost records](costs.csv) · [Head timing](timing.json) · [Native work](work.json) · [Allocation traces](allocations.json) · [Standalone calendar](base_costs.json) · [Schedule costs](schedule_costs.json) · [Audit storage](audit_storage.json)

## Original evidence and reproduction

The matched H=1/H=8 differences and difference in differences are available by direction and period. Full-precision search and bank receipts contain every original eligible representation and weight. [Matched horizon contrasts](matched_horizons.csv) · [Search candidate losses](candidate_losses.csv.gz) · [Issued bank weights](bank_weights.csv.gz) · [Original issue probabilities and labels](panels.csv.gz)

[Historical, fresh and later gain](review_service.csv) · [Released and discarded comparison stages](stage_service.csv) · [Contiguous fitted-state runs](state_runs.csv) · [Fresh-state numerical replay](reproduction.json) · [Independent public verifier](verify.py)

From this directory, `python3 outcomes.py --directory .` reconstructs scores, schedules and bounds. Run `python3 base_costs.py --directory .` to benchmark native calendars and `python3 make_report.py` to regenerate the report and CSVs from the numerical receipts. [Execution receipt](execution_receipt.json) · [Model seal](implementation_lock.json) · [Source receipt](source/source_receipt.json)
