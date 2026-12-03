# Field source census before numerical issuance

Published 2026-12-03T05:47:19.772299+00:00. Broadway has 4,150 valid A readings among 4,151 intended audit hours. Its 87 busy audit hours are 2.10% of the valid sample. The previously measured Fremont window has 4,775 valid audit readings and 2,574 busy. These are different sites and observation periods. [Source registration](PROTOCOL.md) · [Census for every physical date and month](census.json) · [Independent checks](source_verification.json)

| Site | Year | Intended | Valid A / B | Busy A / B | Zero A / B | Released A / B | Held dates | Audit quiet / busy / missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Broadway | 2015 | 8,758 | 8,758 / 8,758 | 156 / 86 | 2,120 / 1,691 | 8,758 / 8,758 | 0 | 0 / 0 / 0 |
| Broadway | 2016 | 8,782 | 8,782 / 8,782 | 179 / 257 | 1,524 / 1,016 | 8,782 / 8,782 | 0 | 0 / 0 / 0 |
| Broadway | 2017 | 8,758 | 8,757 / 8,757 | 182 / 200 | 2,027 / 1,430 | 6,671 / 0 | 87 | 2,045 / 41 / 1 |
| Broadway | 2018 | 8,758 | 8,758 / 8,758 | 214 / 242 | 2,095 / 1,579 | 6,694 / 0 | 86 | 2,018 / 46 / 0 |
| Fremont | 2013 | 8,758 | 8,756 / 8,756 | 4,775 / 4,948 | 292 / 196 | 8,756 / 8,756 | 0 | 0 / 0 / 0 |
| Fremont | 2014 | 8,758 | 8,758 / 8,758 | 4,737 / 4,897 | 333 / 238 | 8,758 / 8,758 | 0 | 0 / 0 / 0 |
| Fremont | 2015 | 8,758 | 8,755 / 8,755 | 4,638 / 4,868 | 430 / 302 | 6,476 / 0 | 95 | 1,071 / 1,208 / 0 |
| Fremont | 2016 | 8,782 | 8,782 / 8,782 | 4,674 / 4,752 | 430 / 339 | 6,286 / 0 | 104 | 1,130 / 1,366 / 0 |

## Broadway Cycle Track

A is the reported northbound bicycle count (`nb`), B the southbound count (`sb`). The counter recorded time and direction with two tube sensors. The City reports retirement due to hardware problems and subsequent quarterly counts. The registered 2015–18 historical hourly request returned HTTP 200 on its first attempt in 1.266 seconds. The response contained 35,064 rows and 1,365,621 bytes; the server reported November 12, 2021 as the last modification. [City field catalogue](https://api.us.socrata.com/api/catalog/v1?ids=j4vh-b42a&search_context=data.seattle.gov) · [Preserved original response](broadway/broadway_2015_2018.csv.gz) · [HTTP custody](broadway/source_receipt.json)

The one missing eligible hour occurred January 3, 2017 at 09:00 PST on a held-out date. Both direct count fields were invalid, so its A label can be quiet or busy for bounds. All other eligible hours have both direct readings. Every fully observed eligible combined field equals its two components; no mixed-resolution, duplicate or conflicting native hours appear in the original response. Warm 2015–16 contributes 17,540 eligible hours. Across 17,516 scored hours in 2017–18 there were 396 busy A and 442 busy B hours. Learners received 13,365 valid scored A, including 309 busy; every scored B was suppressed. [Audit date hashes](broadway/day_mask.csv) · [Monthly and daily reason totals](broadway/coverage.json.gz)

The native record contains 4,122 scored northbound zeros and 3,009 southbound zeros. The longest warm zero runs were 181 and 81 hours, respectively. During scoring the longest northbound zero run lasted 112 hours (July 12–17, 2018), and the southbound run lasted 116 hours (March 18–22, 2018). They remain recorded quiet labels under the registered rule; the archive alone cannot distinguish a period without riders from a counter outage. [Every missing and recorded-zero run](broadway/direction_runs.csv.gz) · [Separate assessment](broadway/assessment.csv.gz) · [First-due feedback tape](broadway/feedback.csv.gz)

## Fremont Bridge transfer

The 2013–16 Fremont archive, scored 2015–16, retains its original field IDs, audit-day key and release tape. Three simultaneous A/B missing hours fall on April 21, 2015 (11:00–13:00 PDT), outside the audit dates. Of the 17,540 scored hours, 17,537 are valid A, 9,312 are busy and 860 are recorded zeros. Held-out A includes 2,201 quiet and 2,574 busy across 199 dates. The original field metadata disagree about sidewalk assignments; the IDs refer to pathway counters. The verifier reread the preserved City bytes, compared every native output and rehashed both archived clock-specific bank input files. [Original site definitions and coverage](../../../round_23/evaluation/source/CENSUS.md) · [Transfer custody and original probability paths](fremont/source_receipt.json) · [Fremont day masks](fremont/day_mask.csv)

Each independent check used a physical UTC enumeration of the local clock, original CSV token validation, explicit 25-passage thresholding, source and release masks and all daily/monthly/annual/phase sums. Both four-year grids omit four nonexistent civil hours and both physical copies of four ambiguous civil hours. Every intended row is retained. Every unobserved direct direction has a missing reason, and both observed zeros and administrative withholding have their own counts. [Independent raw replay and checks](verify_source.py) · [Numerical census digest](census.sha256)
