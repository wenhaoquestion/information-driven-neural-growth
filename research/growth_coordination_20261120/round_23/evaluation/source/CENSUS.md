# Source coverage before forecasting

Published 2026-12-03T05:16:10.984838+00:00. Fremont has 4,775 valid held-out A readings across 199 dates; Thomas has 4,125 across 172 dates. Every intended audit hour has an accepted A reading at both sites. Each window contains 17,516 warm and 17,540 scored unambiguous local hours. [Registered protocol](PROTOCOL.md) · [Census for every date and month](census.json) · [Census SHA-256](census.sha256) · [Independent verification](source_verification.json)

| Site | Year | Intended | A valid | A busy | A zero | B valid | B busy | B zero | A exposed | B exposed | Audit dates | Held A quiet | Held A busy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fremont | 2013 | 8,758 | 8,756 | 4,775 | 292 | 8,756 | 4,948 | 196 | 8,756 | 8,756 | 0 | 0 | 0 |
| Fremont | 2014 | 8,758 | 8,758 | 4,737 | 333 | 8,758 | 4,897 | 238 | 8,758 | 8,758 | 0 | 0 | 0 |
| Fremont | 2015 | 8,758 | 8,755 | 4,638 | 430 | 8,755 | 4,868 | 302 | 6,476 | 0 | 95 | 1,071 | 1,208 |
| Fremont | 2016 | 8,782 | 8,782 | 4,674 | 430 | 8,782 | 4,752 | 339 | 6,286 | 0 | 104 | 1,130 | 1,366 |
| Thomas | 2022 | 8,758 | 6,971 | 2,831 | 1,924 | 6,971 | 3,214 | 1,755 | 6,971 | 6,971 | 0 | 0 | 0 |
| Thomas | 2023 | 8,758 | 8,758 | 2,934 | 2,973 | 8,758 | 3,416 | 2,794 | 8,758 | 8,758 | 0 | 0 | 0 |
| Thomas | 2024 | 8,782 | 8,782 | 3,556 | 1,354 | 8,782 | 4,440 | 1,007 | 6,720 | 0 | 86 | 1,264 | 798 |
| Thomas | 2025 | 8,758 | 8,758 | 3,400 | 1,197 | 8,758 | 4,252 | 1,006 | 6,695 | 0 | 86 | 1,268 | 795 |

## Fremont Bridge

A is `fremont_bridge_sb` and B is `fremont_bridge_nb`. The City’s dataset description and column descriptions assign the sidewalks differently. We retain field IDs because the loops count pathway passages in either travel direction. The registered 2013–16 response returned HTTP 200 on the first request in 5.399 seconds, with 35,064 native rows and 1,435,005 decoded bytes. The server reported October 14, 2026 as the last modification. [City definitions](https://data.seattle.gov/d/65db-xm6k) · [Saved metadata](fremont/catalog_metadata.json) · [Receipt](fremont/source_receipt.json) · [HTTP headers](fremont/http_headers.txt)

The direct channels were simultaneously missing for two warm hours on June 14, 2013 (09:00–10:00 PDT) and three scored hours on April 21, 2015 (11:00–13:00 PDT). Both episodes contain invalid individual channel fields. All other eligible hours have both direct readings. The three missing scored hours fall outside the audit dates. A exceeds or equals 25 in 2,574 audit hours; 2,201 are quiet. The release tape contains 12,762 valid scored A and zero scored B values. Recorded zeros occurred in 860 scored A and 641 scored B hours, with longest consecutive runs of seven and six hours respectively. [Source-hour coverage](fremont/coverage.json.gz) · [All runs](fremont/direction_runs.csv.gz) · [Audit dates](fremont/day_mask.csv)

## Thomas Street transfer

A is `pedestrian_northbound` and B is `pedestrian_southbound`. The original HTTP 200 edition from round seventeen contains 35,064 native records and 1,660,697 decoded bytes. This transfer used that pinned local archive. The publisher reported October 28, 2026 as the last modification. [City dataset](https://data.seattle.gov/d/t8i6-tipf) · [Original receipt](../../../round_17/evaluation/source/source_receipt.json) · [Reuse receipt](thomas/source_receipt.json)

Both pedestrian channels have invalid fields throughout the first 1,787 eligible warm hours, from January 1 through March 16, 2022 at 11:00 PDT. The two fields also have simultaneous 542-hour runs of recorded zeros from April 21 through May 14, 2023. We retain the published zeros. The count record alone cannot establish whether a zero reflects no passages or a sensor issue. Every scored hour has both direct readings. The 4,125 held A readings include 1,593 busy and 2,532 quiet hours. The release tape contains 13,415 valid scored A and zero scored B values. A and B record 2,551 and 2,013 scored zeros respectively. [Source-hour coverage](thomas/coverage.json.gz) · [All runs](thomas/direction_runs.csv.gz) · [Audit dates](thomas/day_mask.csv)

## Verification and access

Both editions reported one distinct timestamp for every wall hour. Every complete numeric row on the eligible grid passed its combined-total check. Neither edition had single-sided accepted hours, conflicting native rows, duplicate native counts or mixed-resolution hours. Each site’s four-year window skips four nonexistent local wall hours and four ambiguous local hours. The independent verifier walked in UTC, resolved every count from the raw bytes, checked every learner and assessment cell, daily mask and coverage subtotal, and reconstructed 1,883 Fremont and 3,665 Thomas contiguous missing or recorded-zero runs. The entire Thomas label-and-reason sequence also matched its round-seventeen digest. [Verifier](verify_source.py) · [Original Thomas measurements](../../../round_17/evaluation/source/coverage.json)

The JSON census supplies its ordered metric columns with a numeric row for every local date, month, year and phase. Both learner tapes contain timestamps and the two binary fields. The assessment files append accepted counts and reasons. Administrative withholding uses a resource-specific SHA-256 day mask in scoring and leaves original observations intact. A busy label requires at least 25 accepted passages. [Fremont feedback](fremont/feedback.csv.gz) · [Fremont assessment](fremont/assessment.csv.gz) · [Thomas feedback](thomas/feedback.csv.gz) · [Thomas assessment](thomas/assessment.csv.gz)
