# Burke–Gilman Trail bicycle counts

At the counter north of NE 70th Street, **33,464 of 35,080 intended directional bicycle counts were usable in 2023–24**. Of those, 4,537 northbound hours and 4,602 southbound hours reached 25 passages. All 1,616 missing direction-hours occurred in November or December 2024. December had no published rows within the captured edition, so its issued predictions have a missing-label sensitivity interval and no observed loss rate. [Monthly coverage](coverage.json) · [Official reason for every scored direction-hour](direction_reasons.csv.gz)

Seattle’s Department of Transportation reports bicycle counts from wires embedded in the concrete and pedestrian counts from a separate infrared instrument. The City provides both modes’ directional channels and their combined total. We selected the six published columns and saved the field mapping before requesting observations. The catalogue designates the data public domain and its refresh frequency monthly. The response carried a last-modified timestamp of 2026-10-28 20:19:06 UTC. This is one later archival edition. Each simulated clock uses the availability schedule in the registration because the edition does not establish each month’s original publication date. [City dataset](https://data.seattle.gov/d/2z5v-ecg8) · [Captured catalogue](catalog.json) · [Field mapping](field_mapping.json) · [Source registration](PROTOCOL.md)

## Coverage by calendar year

Each intended hour has one northbound and one southbound issue. Both observed bicycle directions have the same coverage in this edition. The loader checks them individually.

| Period | Intended hours per direction | Settled hours per direction | North ≥25 | South ≥25 |
|---|---:|---:|---:|---:|
| 2017 warm | 8,758 | 8,758 | 2,537 | 2,702 |
| 2018 warm | 8,758 | 6,430 | 1,497 | 1,501 |
| 2019 warm | 8,758 | 8,758 | 2,750 | 2,579 |
| 2020 warm | 8,782 | 7,007 | 1,299 | 2,761 |
| 2021 warm | 8,758 | 1,462 | 99 | 110 |
| 2022 warm | 8,758 | 8,723 | 2,341 | 2,326 |
| 2023 scored | 8,758 | 8,758 | 2,358 | 2,393 |
| 2024 scored | 8,782 | 7,974 | 2,179 | 2,209 |

The archived CSV contained 61,032 rows at 60,312 distinct local timestamps. Collapsing 720 exact duplicates left no conflicting or subhourly source records. Spring’s nonexistent hour and both occurrences of autumn’s ambiguous hour are omitted from each annual issue grid. The two forecasts for each included hour are ordered north then south. [Frozen City response](burke_gilman_2017_2024.csv.gz) · [Retrieval and content hashes](source_receipt.json)

Warm commissioning had 41,138 valid paired hours, and 11,434 both-missing hours. Per direction, 9,070 hours had no native row and 2,364 had unusable bicycle readings. The longest continuous warm gap was 8,757 physical hours, from November 1, 2020 at 02:00 PST through October 31, 2021 at 23:00 PDT. Of 30,953 warm hours with all five numeric channels valid, all agreed with the recorded sum. [Coverage and availability of individual fields](coverage.json)

Each scored direction had 808 missing hours. Both bicycle channels were unusable for 39 hours from November 26 at 10:00 through November 28 at 00:00 PST, and 25 hours from November 29 at 00:00 through November 30 at 00:00 PST. All 744 December hours were absent. Of the 16,796 scored native hours with a unique record, both pedestrian fields were unavailable throughout. This prevented a five-channel sum check for every scored hour. The registered rule retained the directly observed bicycle counts at 16,732 of those hours. The two sides were simultaneously valid or simultaneously missing in every period. Missing-label bounds still allow each missing north or south outcome to take either value independently. [Every maximal gap and zero run](direction_runs.csv.gz) · [Count-quality rule](PROTOCOL.md)

Explicit zero is a settled negative. The scored north channel recorded 4,528 zeros and the south channel 3,311. On January 13–14, 2024 the longest scored zero runs were 15 hours north (18:00–08:00 PST) and 12 hours south (20:00–07:00 PST). The longest warm zero runs were 70 hours north and 50 hours south. These lengths describe the readings. The City record alone cannot determine whether an individual zero reflects no crossings or a sensor fault. [Per-direction runs](direction_runs.csv.gz)

## Reproduction

From the repository root, run the independent verification against the preserved City bytes.

```sh
python3 research/growth_coordination_20261120/round_15/evaluation/source/verify_source.py
```

The independent parser and UTC hour enumeration reproduced all 140,224 ordered direction-hours, 35,080 scored reasons and 7,956 maximal runs. The SHA-256 of the ordered timestamp, direction, 27 calendar bits and nullable label stream is `3df880a69a4c2913dde3c4c89cc3cd589914e8a07d3aaa8f499ff959a270c03b`. Python callers can import `iter_stream()` for those rows and `iter_missingness()` for the associated quality reason. [Loader](issue_grid.py) · [Independent reconstruction](verify_source.py) · [Verification receipt](source_verification.json) · [Source implementation seal](implementation_lock.json)
