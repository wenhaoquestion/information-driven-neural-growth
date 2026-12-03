# Thomas Street pedestrian counts, January–August 2026

All **11,662 intended direction-hours settled**. The counter recorded at least 25 pedestrian passages in 2,492 northbound hours and 2,992 southbound hours. Missing-label endpoints equal the observed loss difference for each pair of original forecasts over these eight months. Every eligible hour also had valid readings for the combined total and four components, and every sum agreed. [Coverage](coverage.json) · [Outcome and quality reason for each target direction-hour](direction_reasons.csv.gz)

| 2026 | Settled hours per direction | Northbound ≥25 | Southbound ≥25 | Northbound zeros | Southbound zeros |
|---|---:|---:|---:|---:|---:|
| January | 744 | 175 | 253 | 130 | 124 |
| February | 672 | 192 | 251 | 119 | 110 |
| March | 743 | 217 | 285 | 146 | 114 |
| April | 720 | 323 | 376 | 115 | 94 |
| May | 744 | 377 | 446 | 85 | 74 |
| June | 720 | 404 | 464 | 76 | 60 |
| July | 744 | 451 | 501 | 49 | 46 |
| August | 744 | 353 | 416 | 151 | 144 |
| **Total** | **5,831** | **2,492** | **2,992** | **871** | **766** |

## Sensor and editions

Seattle’s Department of Transportation reports pedestrian passages from a post-mounted infrared sensor at the bridge entrance. Embedded wires register bicycles. This study uses directly measured pedestrian passage counts in the two published directions. Sensor traffic is an observation from the site; it does not give the physical effect of scheduling a shift. [City listing](https://data.seattle.gov/d/t8i6-tipf) · [Pinned catalogue](../../../round_17/evaluation/source/catalog.json) · [Field definitions](../../../round_17/evaluation/source/field_mapping.json)

The scoped 2026 CSV contains 5,832 distinct native hourly timestamps. There were no duplicate, conflicting or off-hour records. The registered timezone rule excludes Seattle’s nonexistent March wall hour. Each other January–August hour receives a northbound issue followed by a southbound issue. Both directions had their longest observed zero run from August 28 at 22:00 through August 29 at 10:00 PDT, inclusive, or 13 physical hours. The recorded values cannot establish the cause of that run. [Every maximal run](direction_runs.csv.gz) · [Original City response](thomas_st_2026_jan_aug.csv.gz)

The 2026 response contains 283,399 decoded bytes, SHA-256 `fe5edb3121a2160d95f8f0a8981c128a7aab7a9d023c0375802bc0689879b0f9`. The response was collected on December 3, 2026 UTC. The City reported October 28, 2026 at 20:04:13 UTC as the resource’s last change. Historical publication dates by month are unavailable from this capture; the two release clocks are evaluation scenarios. [Request, response headers and custody](source_receipt.json) · [Preregistered source contract](PROTOCOL.md)

The 48 warm months use the original Round 17 edition. The warm stream matches its verified digest, including all 1,787 early 2022 hours missing in both directions and the 542-hour stretch of recorded zeros in both directions during April–May 2023. The original archive yielded 33,269 valid paired hours out of 35,056 intended warm hours. [Warm edition provenance](../../../round_17/evaluation/source/README.md)

## Independent verification

A separate CSV parser and physical UTC enumeration reconciled all 81,774 direction-hours, each nullable label, its reason and 27 original calendar bits. The verification covered every holdout reason row and all maximal missing or zero runs across both editions. The full sample digest is `70e0b16b8070d2c89ae14de6fba7088a320efbec4ed4003568de0f59896a2465`; the January–August 2026 sample digest is `0fe0022f40083c404d7d5c06c7c9413d95ded611d3d7ee33d0772a2228d24636`. The loader provides `iter_stream()` for original timestamp, direction, calendar predicates and nullable label and `iter_missingness()` for timestamp, direction, label and source reason over all 56 months. [Loader](issue_grid.py) · [Independent verifier](verify_source.py) · [Verification receipt](source_verification.json) · [Source implementation seal](implementation_lock.json)

From the repository root:

```sh
python3 -B research/growth_coordination_20261120/round_18/evaluation/source/verify_source.py
```
