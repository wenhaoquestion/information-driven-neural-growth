# Elliott Bay Trail paired pedestrian counts

Of **26,298 intended holdout hours**, 17,882 had usable pedestrian readings in both directions, 5,638 had only a northbound reading, four had only a southbound reading, and 2,774 had neither. Among the complete pairs, **2,663 hours were busy in exactly one direction**: 2,494 northbound only and 169 southbound only. Busy means at least 25 direct pedestrian passages in a named direction. Individual known labels remain available on partially observed hours. [Every holdout hour and its two source reasons](pair_reasons.csv.gz) · [Complete monthly coverage](coverage.json)

| Year or phase | Issued hours | Both readings available | North reading only | South reading only | Neither reading | Both quiet | North busy only | South busy only | Both busy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2018–22 warm | 43,814 | 42,289 | 22 | 1 | 1,502 | 17,895 | 1,615 | 685 | 22,094 |
| 2023 | 8,758 | 3,203 | 4,412 | 1 | 1,142 | 49 | 2,014 | 5 | 1,135 |
| 2024 | 8,782 | 5,942 | 1,226 | 3 | 1,611 | 2,081 | 180 | 60 | 3,621 |
| 2025 | 8,758 | 8,737 | 0 | 0 | 21 | 4,582 | 300 | 104 | 3,751 |
| **2023–25** | **26,298** | **17,882** | **5,638** | **4** | **2,774** | **6,712** | **2,494** | **169** | **8,507** |

The four rightmost columns classify only complete hours. The separate northbound and southbound marginals include 23,520 and 17,886 known holdout readings respectively. Of those, 14,421 northbound and 8,679 southbound readings met the busy threshold. For a partial hour, the known side constrains the two possible completions. Each missing side retains both possible labels under the registered shared-hour bounds. [Source protocol](PROTOCOL.md) · [Coverage and channel checks](coverage.json)

## Instrument and availability

The City describes embedded wires for bicycles, an infrared instrument for pedestrian counts, and equipment replacement in **summer 2024**. The catalogue does not give the exact replacement day. Availability and the mix of complete outcomes vary substantially across years. The annual rows retain these differences; the archive cannot identify how much the hardware change contributed. The combined total is explicitly defined as the sum of the two pedestrian and two bicycle directions. The published title also mentions scooters, but the six-column dictionary contains no independent scooter count. [City dataset](https://data.seattle.gov/d/4qej-qvrz) · [Publisher metadata](catalog_metadata.json) · [Six field definitions](field_mapping.json)

The City returned records at all 70,128 nominal local timestamps across 2018–25, with no duplicates or subhourly observations. The calendar excludes spring’s nonexistent local hour and the entire ambiguous autumn wall hour. Missing outcomes come from unusable source fields or failed consistency checks. In 2025 all five numeric fields were valid at each eligible hour, but 21 totals did not agree with their four components, so both labels are unknown at those hours. No such mismatch occurred in earlier years. In the full holdout 13,837 valid totals agreed, 21 disagreed and 12,440 records had at least one unusable component. [Captured response](elliott_bay_2018_2025.csv.gz) · [Query, headers and hashes](source_receipt.json)

The longest northbound holdout gap spanned 1,611 physically consecutive hours, from April 17, 2024 at 06:00 through June 23 at 08:00 PDT. The longest southbound gap was 1,631 hours from August 29, 2023 at 02:00 through November 5 at 00:00 PDT. Separate from missingness, northbound reported 4,637 explicit zeros and southbound 4,699. Both directions recorded a 476-hour run of zeros from March 22, 2025 at 00:00 through April 10 at 19:00 PDT. The registered rules retain these zeros. The source cannot distinguish genuinely quiet hours from an unflagged instrument problem. [All observed-zero and missing runs](direction_runs.csv.gz)

## Edition and reproduction

The City’s first registered response had 3,346,100 decoded bytes, SHA-256 `e0b37c4b5409eed1ac5631b8bfa83b298a5c31d214fdbaac5cfe74607da5c760`. It was retrieved on December 3, 2026 UTC; the server reported October 28, 2026 at 20:22:11 UTC as the last modification. The evaluation simulates delayed releases because the archive does not report first-publication times by month. [Retrieval receipt](source_receipt.json) · [Pre-acquisition seal](source_lock.json)

An independent decimal parser and physical UTC enumeration reproduced all 70,112 physical hours, their 26 calendar predicates, both nullable labels and exclusion reasons. It matched all 26,298 holdout reason records, monthly and yearly counts, and every continuous missing and zero run. The complete ordered sample SHA-256 is `520979e75c2f6cfba4ceb95276095d313eecfe1b006bf4d4c9f2b64f2419909e`; the holdout sample digest is `1e4ab9b07981b2580879a45987f5fd0a6f13323d63bdd3eccb4483bffad686ac`. Use `issue_grid.iter_stream()` for (timestamp, north label, south label) and `iter_missingness()` for those fields followed by both source reasons. [Loader](issue_grid.py) · [Independent verifier](verify_source.py) · [Verification receipt](source_verification.json) · [Source implementation seal](implementation_lock.json)

```sh
python3 -B research/growth_coordination_20261120/round_19/evaluation/source/verify_source.py
```
