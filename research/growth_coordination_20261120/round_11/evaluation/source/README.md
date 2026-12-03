# Seattle Fremont Bridge hourly source, 2017–2024

The 2023–2024 continuation contains **17,529 valid scored hours and 6,867 events**. The six pinned warm years provide 52,572 valid hours. The target is at least 100 combined sensor passages in a local hour at Fremont Bridge. The dataset covers both sidewalks. The city catalogue currently describes the counter as recording bicycles and scooters. [City dataset and field descriptions](https://data.seattle.gov/Transportation/Fremont-Bridge-Combined-Bicycle-and-Scooter-Counte/65db-xm6k) · [Registered source contract](PROTOCOL.md)

| Seattle period | Raw wall-hour rows | Calendar exclusions | Missing or invalid totals on eligible clocks | Model rows | Events | Explicit zeros | Missing prior-hour inputs |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2017–2022 warm | 52,584 | 12 | 0 | 52,572 | 19,124 | 1,255 | 7 |
| 2023 scored | 8,760 | 2 | 11 | 8,747 | 3,401 | 121 | 2 |
| 2024 scored | 8,784 | 2 | 0 | 8,782 | 3,466 | 130 | 1 |

The City returned a row for each requested wall hour. Seattle’s two spring gaps and two ambiguous fall wall hours in the scored interval were excluded. Another eleven rows had unusable reported totals on April 18, 2023, from 00:00 through 10:00 PDT inclusive. The next eligible hour therefore had an unavailable prior-hour input. Each fall fold also left one scored hour without a valid predecessor. All retained hours with reported sides passed the combined-total check. [Coverage and phase boundaries](coverage.json) · [Individual excluded hours and year totals](source_verification.json)

The warm observations come from the original City CSV editions collected in rounds nine and ten. At the 2020→2021 join, the 2020 closing total of eight supplied the next hour’s lag. At the 2022→2023 join, the closing total of 25 supplied the first scored hour’s lag. The first scored hour recorded 43 passages. Both joins use exactly 3,600 elapsed seconds, with Seattle local UTC offsets retained. Restoring the earlier 2019 and 2021 cut flags gives both previously published sample hashes exactly. [Earlier sources and acquisition rules](../../../round_10/evaluation/source/README.md) · [Independent reconstruction](verify_source.py)

The new City query used only four registered fields and the local half-open interval 2023-01-01 to 2025-01-01. The source and monthly policies were locked at 07:35:06 UTC on December 1, 2026. The evaluation registration followed at 07:35:57 UTC. The City returned the first complete response at 07:37:02 UTC. The preserved gzip decompresses to all 717,376 original CSV bytes, SHA-256 `2664a446472baf3fd4fdb9183485ec04fae6d6fd633eab106c56e254e0da0c6c`. [Source registration](source_lock.json) · [Evaluation registration](../protocol_lock.json) · [Response URL, ETag, times and hashes](source_receipt.json) · [Preserved City response](fremont_2023_2024.csv.gz)

The callable `source.continuation.iter_stream()` yields Seattle timestamp, 45 calendar and prior-count bits, eight FTRL tags, binary target and deployment indicator. An independent physical-UTC enumeration and a separate three-file parser checked every one of the 70,101 records, including combined totals and lags. The common ordered sample SHA-256 is `ed20f89dac5da258c713d16c97b9f169d4a26560bddab809506b0763518dbf2f`. The model regime assumes the previous hour’s count arrives in time. The monthly sensitivity study has its own frozen release-clock assumptions. [Source custody](implementation_lock.json) · [Separate monthly protocol](../monthly/PROTOCOL.md)

From the project root, run the following commands to reproduce coverage, the canonical sample hash and the independent verification.

```sh
d=research/growth_coordination_20261120/round_11/evaluation/source
.venv/bin/python -B "$d/continuation.py"
.venv/bin/python -B "$d/continuation.py" --emit | shasum -a 256
.venv/bin/python -B "$d/verify_source.py"
```
