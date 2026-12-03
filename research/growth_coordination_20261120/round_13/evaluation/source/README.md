# Spokane Street Bridge issue grid and sensor coverage, 2017–2024

**The original registered transfer is unavailable.** The Seattle Department of Transportation describes hourly counts, but both registered endpoints returned the same CSV containing quarter-hour timestamps in May 2022. That violated the complete-response requirement. The failure applies to both release clocks, all nine policies and every target period. [Original registration](PROTOCOL.md) · [Field definitions](field_mapping.json) · [Both HTTP receipts](source_receipt.json) · [Original outcome status](original_availability.json)

**The amended transfer produced 15,585 settled hours out of 17,540 intended in 2023–2024.** There were 2,474 hours with at least 50 recorded passages. The named amendment removes the settlement of every warm wall hour with any subhourly record. It was sealed after examining the timestamp anomaly and before examining counts or fitting a model. The two analyses have separate registrations. [Amendment and chronology](AMENDMENT.md) · [Supplemental joint seal](../supplemental_lock.json) · [Complete amended coverage](coverage.json)

| Seattle local period | Intended | Settled | Missing | Positive | Valid combined zero | East zero | West zero |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2017–2022 warm | 52,572 | 50,517 | 2,055 | 11,407 | 3,511 | 7,459 | 6,633 |
| 2023 scored | 8,758 | 8,758 | 0 | 1,291 | 1,323 | 2,154 | 1,917 |
| 2024 scored | 8,782 | 6,827 | 1,955 | 1,183 | 545 | 1,033 | 1,193 |
| 2023–2024 scored | 17,540 | 15,585 | 1,955 | 2,474 | 1,868 | 3,187 | 3,110 |

Every intended hour remains in its monthly panel. Calendar exclusions remove the nonexistent spring hour and the whole ambiguous autumn wall hour each year. Both 2022 January and May have 744 issued hours and zero valid settlements. January had no source rows. In May each nominal hour had four quarter-spaced timestamps. All four values, including the :00 reading, were withheld under the supplement. Warm losses of coverage also include 24 missing records in October 2021 and 543 invalid combined counts across five other months. [Monthly coverage and exact missing times](coverage.json)

The longest uninterrupted gaps in the warm settlements were the two full 744-hour months. An additional 403-hour stretch had invalid totals from May 11, 2021 at 05:00 to May 27 at 23:00 PDT. The longest scored gap lasted 25 hours, from October 12, 2024 at 07:00 through October 13 at 07:00 PDT. Every one of those 25 reported totals disagreed with the two directions. [All gaps, dates and reasons](coverage.json)

The 2024 missing labels comprised 1,944 disagreements between the reported combined total and the sum of two valid directions, plus 11 absent September hours. Mismatches numbered 406 in January, 435 in February, 583 in October and 520 in November. Model evaluation therefore covers 338/744, 261/696, 161/744 and 199/719 hours in those four months, respectively. February and November each had zero events among the settled hours. No valid 2023 target was lost to these rules. Both directions were available at every settled hour in both phases. [Independent source check](source_verification.json)

## What zero runs establish

The longest valid combined-zero run in the scored period lasted **450 consecutive hours**, September 3, 2023 at 18:00 through September 22 at 11:00 PDT. Both directional counters read zero throughout. The longest warm combined-zero run lasted 451 hours, August 26 through September 14, 2022. All these explicit zeros counted as negative outcomes. During the holdout the east channel also recorded 1,319 zeros with positive west counts, while west had 1,242 zeros with positive east counts. Their longest respective runs were 14 and five hours. Physical gaps, missing settlements and the warm/scored boundary terminate a run. All 19,296 run records are available below. Sensor readings alone leave the cause of sustained zeros unresolved. [Directional and combined run ledger](channel_runs.csv.gz)

The City describes inductive loops on the south pathway, directional bicycle and scooter counts, and a combined field formed by adding the two channels. Its catalogue lists a monthly refresh frequency and an October 14, 2026 16:36:24 UTC data update. It supplies no explanation for May 2022’s clock resolution, the 2023 September zero run or the 2024 side-total disagreements. The study uses the archived edition and two simulated release clocks. [Preserved City metadata](catalog.json) · [City dataset](https://data.seattle.gov/d/upms-nr8w)

Changing bridge access could affect demand. SDOT identified the high-rise West Seattle Bridge closure and detours as potential influences on the counter’s volumes. It also documented a low-bridge closure following a December 2022 ice storm and the reopening to people cycling in January 2023. A further maintenance closure ended on October 10, 2023. These dates give context for the series. They do not resolve the September 2023 zero run. [SDOT 2023 traffic report, p. 15](https://www.seattle.gov/documents/departments/sdot/about/documentlibrary/reports/2023_traffic_report.pdf#page=15) · [January 2023 reopening](https://sdotblog.seattle.gov/2023/01/13/spokane-st-swing-bridge-reopening/) · [October 2023 reopening](https://sdotblog.seattle.gov/2023/10/25/spokane-st-swing-bridge-work-recap/)

## Source custody and reproduction

On December 1, 2026, the original source lock preceded the joint lock at 08:19:04 UTC. The publisher served the catalogue at 08:20:02 UTC. Field roles were frozen at 08:20:40 UTC, ahead of the primary CSV response at 08:20:55 and the fallback at 08:22:35 UTC. The source amendment was sealed at 08:25:56 and its joint supplement at 08:26:56 UTC, before the archived counts were processed. [Field-mapping receipt](field_mapping.json) · [Supplement registration](../supplemental_lock.json)

The City’s primary and canonical hosts each returned the same 2,808,219-byte CSV. It contains 71,581 original records, including 2,232 at a nonzero minute. All 744 affected wall hours belong to May 2022. The preserved gzip decodes to SHA-256 `3f61336f4e95dacf7433623393b28724c9a7c85876d53c405e08900131fdf725`. The loaders read those exact bytes. [Original City response](spokane_2017_2024.csv.gz) · [Frozen mapping from publisher field descriptions](field_mapping.json) · [Source implementation lock](implementation_lock.json)

`issue_grid.iter_calendar(2017, 2025)` yields the local offset-aware timestamp and 37 calendar predicates without reading sensor data. `issue_grid.iter_stream()` adds the nullable binary settlement. The independent verifier used a separate parser, physical UTC clock and feature implementation to check all 70,112 intended records, all 4,010 missing outcomes and all 19,296 maximal runs. The ordered issue-grid SHA-256 is `ebe1e96dda53a7fa808d3b0e1fe80c23406694b228855e7a9b09c2a0c9cf6fca`. [Loader](issue_grid.py) · [Independent verifier](verify_source.py) · [Verification receipt](source_verification.json)

From the project root, reproduce the receipts with the following commands.

```sh
d=research/growth_coordination_20261120/round_13/evaluation/source
.venv/bin/python -I -B "$d/issue_grid.py" --write-runs "$d/channel_runs.csv.gz"
.venv/bin/python -I -B "$d/verify_source.py"
```
