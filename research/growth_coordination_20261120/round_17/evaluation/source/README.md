# Thomas Street Overpass pedestrian measurements

All **35,080 intended 2024–25 direction-hours** had usable pedestrian readings. At least 25 pedestrian passages were recorded in 6,956 northbound hours and 8,692 southbound hours. Every held-out hour had a combined count that agreed with the sum of four measured components. For this archive the registered binary-label completion bounds therefore collapse to the observed difference for each pair of original forecast paths. [Coverage for all 48 months](coverage.json) · [Reason for each scored direction-hour](direction_reasons.csv.gz)

| Year | Intended hours per direction | Settled hours per direction | Northbound ≥25 | Southbound ≥25 |
|---|---:|---:|---:|---:|
| 2022 warm | 8,758 | 6,971 | 2,831 | 3,214 |
| 2023 warm | 8,758 | 8,758 | 2,934 | 3,416 |
| 2024 scored | 8,782 | 8,782 | 3,556 | 4,440 |
| 2025 scored | 8,758 | 8,758 | 3,400 | 4,252 |

## Measurement and gaps

The City's catalogue places the counter at the bridge entrance of the Thomas Street Overpass. A post-mounted infrared sensor detects pedestrians, while embedded wires detect bicycles. The fields identify the direction of travel for each mode. This study counts pedestrian passages in each direction. A valid zero is a settled negative. No staffing action or response to a forecast is observed in the City archive. [City dataset](https://data.seattle.gov/d/t8i6-tipf) · [Captured catalogue](catalog.json) · [Field definitions](field_mapping.json)

Both directions were missing from the start of January 2022 through March 16 at 11:00 PDT, a run of 1,787 included hours. The source contains rows in this interval with all five numeric fields unavailable. January and February are retained as entirely unsettled warm panels. Both pedestrian series also recorded a 542-hour sequence of explicit zeros from April 21, 2023 at 22:00 through May 14 at 11:00 PDT. The registered rule keeps those warm negatives. Agreement with the combined field alone cannot diagnose the cause of simultaneous zeros. In the holdout, northbound had 2,551 explicit zeros and southbound had 2,013. The longest held-out zero runs were 12 and 11 hours respectively, ending November 5, 2024 at 10:00 PST. [All maximal missing and zero runs](direction_runs.csv.gz)

## Source edition and verification

After field and evaluation registration, the City returned the scoped CSV for 2022–25 with HTTP 200. It contained 35,064 distinct native hourly rows and no duplicates or subhourly timestamps. Its 1,660,697 decoded bytes have SHA-256 `b6fa9961e3675053d34b85767cedb2367934ba6350ed6438dd4c5cd49faef739`. The server reported October 28, 2026 at 20:04:13 UTC as its last change. This later edition provides the measured outcomes. Calendar-month release delays in the evaluation are simulated because this edition does not identify historical first publication times. [Original scoped response](thomas_st_2022_2025.csv.gz) · [Exact query, HTTP headers and checksums](source_receipt.json) · [Source registration](PROTOCOL.md)

A second parser and independent UTC enumeration verified all 70,112 ordered direction-hours with their 27 calendar inputs, nullable labels and missingness reasons. It reproduced the 35,080 scored reason records and 3,665 maximal runs. Both implementations omit the nonexistent spring wall hour and both occurrences of the ambiguous fall hour, then emit northbound before southbound. The complete sample digest is `7e1e88645f4c0e93c88d0fedf0d5dafc0c28ccd9999489394b3eedc993795a59`; the scored digest is `b3d818cdf91fe92a52e38e42061af931a6a29acb23f16b6b5af5159968cba5d2`. Use `issue_grid.iter_stream()` for timestamp, native direction, bits and label, or `issue_grid.iter_missingness()` for timestamp, native direction, label and reason over all 48 months. [Source loader](issue_grid.py) · [Independent parser](verify_source.py) · [Verification receipt](source_verification.json) · [Source implementation seal](implementation_lock.json)

From the repository root, reproduce the verification using the preserved response.

```sh
python3 -B research/growth_coordination_20261120/round_17/evaluation/source/verify_source.py
```
