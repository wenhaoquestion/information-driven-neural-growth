# Seattle Fremont Bridge monthly issue grid, 2017–2025

All **8,758 calendar-eligible hours in 2025** had a valid reported combined count. Of those, 3,736 met the event threshold of 100 passages, and 95 recorded zero. The three earlier City CSV editions supplied 70,112 intended warm hours and 70,101 usable labels. Their 11 unavailable settlements were consecutive hours on April 18, 2023, from 00:00 through 10:00 PDT. Each unavailable hour remains in its assigned monthly issue block. [City dataset and field definitions](https://data.seattle.gov/Transportation/Fremont-Bridge-Combined-Bicycle-and-Scooter-Counte/65db-xm6k) · [Month and year coverage](coverage.json)

| Seattle local period | Raw wall hours | Spring and fall exclusions | Intended | Settled | Events | Zero counts |
|---|---:|---:|---:|---:|---:|---:|
| 2017–2024 warm | 70,128 | 16 | 70,112 | 70,101 | 25,991 | 1,506 |
| 2025 scored | 8,760 | 2 | 8,758 | 8,758 | 3,736 | 95 |

The calendar excludes the nonexistent spring wall hour and both physical instances of the ambiguous autumn wall hour. The City supplied all 8,760 nominal 2025 wall-hour rows. At every eligible 2025 hour both side counts were valid and summed to the combined count. These editions describe sensor passages on the two bridge sidewalks. The simulated public-data release clocks assume access to complete earlier monthly batches. The archive alone cannot establish their historical availability dates. [Eligibility and release rules](PROTOCOL.md)

The source registration was sealed at 07:55:05 UTC on December 1, 2026 and the joint evaluation registration at 07:56:57 UTC. The first scoped City response completed at 07:57:50 UTC. Its 359,953 CSV bytes have SHA-256 `3159d3e0e8f1396f3d39b6e42c580124ce74c400668795b6f517072415d4dc8e`. The 2017–2024 warm editions were read from the earlier pinned archives. [Source registration](source_lock.json) · [Joint registration](../protocol_lock.json) · [Source receipt with URL and response metadata](source_receipt.json) · [Preserved 2025 CSV](fremont_2025.csv.gz)

## Loader and verification

`issue_grid.iter_calendar(start_year=2017, end_year=2026)` yields an offset-aware Seattle timestamp and the ordered 37 binary calendar predicates. It reads no source observations. `issue_grid.iter_stream()` adds a third field carrying the nullable binary settlement. Its 108 calendar blocks run from January 2017 through December 2025 in physical-time order. The accompanying timestamp supplies the issue grouping, hour, month and weekday class. Hourly traffic totals are used only to determine the eventual settlement. [Loader](issue_grid.py)

A separate parser enumerated physical instants in UTC, rebuilt all four source editions and checked timestamps, predicates, outcomes and exclusions across all 78,870 intended hours. The 70,101 prior valid entries matched the preceding hourly loader, while all 17,540 intended 2023–2024 entries matched the earlier monthly forecast ledger, including its 11 missing outcomes. The ordered SHA-256 over the complete issue grid is `c6a87d42752a3ae371b991e56a4dbf8f952ce7f61901571434acf12f7c73c56a`. [Independent verification](source_verification.json) · [Implementation and custody hashes](implementation_lock.json)

Run the following commands from the project root to reproduce the coverage and independent verification receipts.

```sh
d=research/growth_coordination_20261120/round_12/evaluation/source
.venv/bin/python -I -B "$d/issue_grid.py"
.venv/bin/python -I -B "$d/verify_source.py"
```
