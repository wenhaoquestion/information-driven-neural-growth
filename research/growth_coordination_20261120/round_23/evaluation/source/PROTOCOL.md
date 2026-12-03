# Source registration for two fixed field sites

For each site the previous four-state ordering is 00,10,01,11 for its own registered A,B field IDs. Busy means ≥25 accepted direct passages in the named hour. Both sites have 17,516 warm and 17,540 scored unambiguous local hours in 24+24 months. Preserve them separately through all reporting. [Study registration](../../BRIEF.md)

| Site and status | Resource | A | B | Warm window | Scored window |
|---|---|---|---|---|---|
| Fremont, fresh historical window | 65db-xm6k | fremont_bridge_sb | fremont_bridge_nb | 2013–14 | 2015–16 |
| Thomas, previously studied transfer | t8i6-tipf | pedestrian_northbound | pedestrian_southbound | 2022–23 | 2024–25 |

## Official definitions and first Fremont request

The City's Fremont description assigns `fremont_bridge_nb` to the east pathway and `fremont_bridge_sb` to the west. Its numeric column labels and definitions assign the east sidewalk to `fremont_bridge_sb` and west to `fremont_bridge_nb`. Use field IDs throughout. The two induction loops record pathway passages irrespective of travel direction. No compass direction or resolved sidewalk identity is inferred from the IDs. The City says monitoring began in October 2012 and defines `fremont_bridge` as the sum of both sidewalks. Only the allowlisted catalogue metadata informed registration. No data profiles, row previews or 2013–16 readings were consulted. [City catalogue](https://data.seattle.gov/d/65db-xm6k) · [Preserved metadata](fremont/catalog_metadata.json)

After the joint evaluation/source registration and explicit release, request exactly one CSV edition from `https://data.seattle.gov/resource/65db-xm6k.csv` with these decoded parameters in this order.

```
$select=date,fremont_bridge,fremont_bridge_sb,fremont_bridge_nb
$where=date >= '2013-01-01T00:00:00' AND date < '2017-01-01T00:00:00'
$order=date
$limit=100000
```

Freeze the first structurally valid HTTP-success edition with those four ordered headers, four tokens per row, parseable timezone-free Seattle wall timestamps inside the specified window and fewer than 100,000 records. Accept header-only as an empty edition. Preserve exact bytes as deterministic lossless gzip, request URI, original and compressed SHA-256s, status, UTC chronology and returned headers. Preserve failed attempts including any returned body and its hash. On transient failure retry identically, then use the canonical `cos-data.seattle.gov` host with the same query if the primary repeatedly fails or returns invalid structure. If neither succeeds, keep the full source-unavailable issue grid. Do not retrieve the program's prior 2017–25 Fremont edition or substitute a new window.

## Thomas custody

Read the exact Round 17 archived original Thomas St Overpass response. The compressed SHA-256 is `a9d9f944afbf92c090c4df1b85193ccc92784f6c9cf8dbff7b8e4e7534433c49`. The decoded SHA-256 is `b6fa9961e3675053d34b85767cedb2367934ba6350ed6438dd4c5cd49faef739`. Verify the previous source registry, implementation hashes, byte lengths, six-field headers, transport and independent measurement receipt. Reference the existing raw file without copying or refetching it. A and B are directly reported pedestrian travel directions. The combined field covers bicycles and pedestrians in both directions. Reconcile new measured labels and missing reasons against the original verified assessment and prior totals. The new date-hash mask and release-only files belong to this round; the previous cohort's coverage and earlier results are known. [Pinned City definitions](../../../round_17/evaluation/source/field_mapping.json) · [Original Thomas custody](../../../round_17/evaluation/source/implementation_lock.json)

## Grid, numeric validity and census

Enumerate America/Los_Angeles local wall hours and retain exactly one physical instant per accepted wall label. Exclude the nonexistent spring hour and both occurrences of the ambiguous autumn hour. Store offset-aware ISO timestamps in increasing physical order. For each site mark an entire wall hour unsupported if any record within it is off the hour, even fractionally. Collapse identical original numeric-token tuples from a native hour; distinct tuples invalidate both labels. Missing native row gives absent. Parse finite nonnegative integer counts. If every numeric field is valid, require total = A+B at Fremont and total = pedestrian north + pedestrian south + bicycle north + bicycle south at Thomas. Mismatch invalidates both directions. Otherwise settle each valid direct channel independently, retain recorded zeros separately and never infer an absent side from the total. Use Fremont reason `invalid_channel` for an unusable individual native field and Thomas's original `invalid_pedestrian_direction`. Preserve source-unavailable and under-resolved windows with every intended timestamp.

Each site writes `feedback.csv.gz` with exactly `timestamp,<native A field>,<native B field>`; `assessment.csv.gz` appends literally `A_reason,B_reason,A_count,B_count`, containing only accepted direct counts. Missing cells are CSV empty strings. Both files span the same 48 months in the same order. Native warm values pass through. During target months B is always blank, and A is blank on dates whose SHA-256 first byte over UTF-8 `R23-A|<resource_id>|YYYY-MM-DD` is below 64. Other valid A values release on their registered clock. The learner receives no counts, missingness codes or audit flags. `day_mask.csv` records date,sha256,first_byte,A_held_out (0 or 1) for all 731 scored dates per site.

Before either field prediction process starts, publish a dated source-only census signed by SHA-256, with intended rows for all dates, months, years and phases including zero-coverage periods. Report both sites' direct availability patterns, reasons, busy/quiet and genuine zero counts, audit-day and audit-hour coverage by class, administrative withholding, feedback exposure, raw-level quality and material outages. An independent UTC parser must check every original raw row, every timestamp, native validity, both separate files, every resource-specific date hash, all daily/monthly coverage and every contiguous missing/zero run. No predictions or actions enter the census. [Previous validation rules](../../../round_17/evaluation/source/PROTOCOL.md)
