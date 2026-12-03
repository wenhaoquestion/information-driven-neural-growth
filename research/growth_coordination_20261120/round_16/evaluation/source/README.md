# Burke–Gilman bicycle direction-hours in 2025

**14,580 of the 17,516 intended direction-hours had usable bicycle counts.** The counter recorded at least 25 bicycle passages in 1,858 northbound hours and 1,895 southbound hours. Every month supplied some usable labels. The 2,936 missing outcomes were paired across directions. All came from existing hourly records with unusable bicycle channels. [Monthly coverage and reasons](coverage.json) · [Complete target ledger](direction_reasons.csv.gz)

## Two source editions

The 96 warm months through December 2024 come from the unmodified Round 15 archive. A separate six-field query to the City of Seattle targeted only January through December 2025. Its first successful response on December 1, 2026 contained 8,760 distinct hourly timestamps in 348,581 decoded bytes. The City reported October 28, 2026 at 20:19:06 UTC as the last modification. All timestamps were on the hour, with no duplicate records. The two editions preserve the observations available at archive retrieval. The prompt and delayed clocks simulate historical publication times that these records cannot establish. [Source registration](PROTOCOL.md) · [Prior source custody](../../../round_15/evaluation/source/source_receipt.json) · [2025 query, timestamps and digests](source_receipt.json) · [Preserved 2025 response](burke_gilman_2025.csv.gz)

Seattle’s Department of Transportation describes bicycle detection using wires in the trail and a separate infrared pedestrian sensor at the counter north of NE 70th Street. The combined field covers both directions of both modes. Both pedestrian channels were missing at every included 2025 hour, so the five-field sum check could never be applied in 2025. A valid directional bicycle sensor reading still settles its own label under the registered rule. A recorded zero is a valid negative. The archive alone cannot diagnose sensor failure or confirm the physical absence of traffic. [City dataset](https://data.seattle.gov/d/2z5v-ecg8) · [Pinned catalogue](../../../round_15/evaluation/source/catalog.json) · [Official field definitions](../../../round_15/evaluation/source/field_mapping.json)

## Which months had usable counts?

Each included local hour has a north issue followed by a south issue. The table counts hours, so each missing hour accounts for two missing directional outcomes in this edition. The registered calendar excludes Seattle’s nonexistent March wall hour and both occurrences of its ambiguous November wall hour.

| 2025 | Intended hours | Both directions settled | Both missing | North ≥25 | South ≥25 |
|---|---:|---:|---:|---:|---:|
| January | 744 | 744 | 0 | 45 | 52 |
| February | 672 | 672 | 0 | 22 | 24 |
| March | 743 | 560 | 183 | 94 | 97 |
| April | 720 | 353 | 367 | 113 | 115 |
| May | 744 | 575 | 169 | 206 | 211 |
| June | 720 | 378 | 342 | 190 | 192 |
| July | 744 | 552 | 192 | 295 | 297 |
| August | 744 | 744 | 0 | 356 | 356 |
| September | 720 | 720 | 0 | 296 | 302 |
| October | 744 | 744 | 0 | 138 | 144 |
| November | 719 | 719 | 0 | 77 | 78 |
| December | 744 | 529 | 215 | 26 | 27 |
| **Total** | **8,758** | **7,290** | **1,468** | **1,858** | **1,895** |

The longest of 29 missing runs per direction lasted 145 contiguous hours, from May 26 at 00:00 through June 1 at 00:00 PDT. North recorded 1,854 explicit zeros, including an 11-hour run from January 18 at 19:00 through January 19 at 05:00 PST. South recorded 1,281 zeros, including a nine-hour run from February 7 at 21:00 through February 8 at 05:00 PST. Outcomes for the two directions are separately free in the registered missing-label sensitivity. For warm commissioning, 57,870 of 70,112 intended hours had both bicycle directions available and 12,242 hours had both missing. [All 8,979 maximal warm and target runs](direction_runs.csv.gz) · [Coverage by direction and month](coverage.json)

## Reproduction

Run the independent source reconstruction from the repository root.

```sh
python3 -B research/growth_coordination_20261120/round_16/evaluation/source/verify_source.py
```

A separate six-field parser and UTC hour enumeration checked all 157,740 issued direction-hours, their 27 input bits and nullable labels. It verified each of the 17,516 target reason records and all maximal runs. The warm sample digest matches Round 15 exactly. The target sample SHA-256 is `37ec83072920790066dd69983a50dd87e76d1d4cf4d853893302f22618fea307`. The combined ordered sample SHA-256 is `4a83752081157eedefa06ac0dd3b92b9ac91034c0a83f2add8af459298569a70`. The Python loader exposes `iter_stream()` for timestamps, direction, 27 calendar inputs and nullable labels, and `iter_missingness()` for timestamps, direction, labels and source reasons across all 108 months. [Loader](issue_grid.py) · [Independent verification](verify_source.py) · [Verification receipt](source_verification.json) · [Source implementation seal](implementation_lock.json)
