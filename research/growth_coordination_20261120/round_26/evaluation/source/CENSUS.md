# Broadway 2019–20 source census

Of 17,540 intended scored hours, the City archive contains both directions at 12,453 and neither at 5,087. The registered holdout contains 4,175 hours across 174 dates. Of these, 2,976 have accepted northbound readings, including 66 busy and 2,910 quiet. The remaining 1,199 hours retain unknown labels. Seven complete scored months have no measured northbound audit outcome. Model evaluation keeps their intended hours and reports null measured rates. [Complete numerical census](census.json) · [Independent checks](source_verification.json) · [Registration](PROTOCOL.md)

## Coverage by year

| Year | Intended | Valid A / B | Busy A / B | Recorded zero A / B | Released A / B | Held dates | Held quiet / busy / missing |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2017 | 8,758 | 8,757 / 8,757 | 182 / 200 | 2,027 / 1,430 | 8,757 / 8,757 | 0 | 0 / 0 / 0 |
| 2018 | 8,758 | 8,758 / 8,758 | 214 / 242 | 2,095 / 1,579 | 8,758 / 8,758 | 0 | 0 / 0 / 0 |
| 2019 | 8,758 | 7,342 / 7,342 | 221 / 384 | 1,493 / 1,037 | 5,422 / 0 | 98 | 1,870 / 50 / 432 |
| 2020 | 8,782 | 5,111 / 5,111 | 65 / 39 | 2,154 / 1,962 | 4,055 / 0 | 76 | 1,040 / 16 / 767 |

A is the City northbound field nb and B is its southbound field sb. A recorded hour is busy for a direction at 25 accepted passages. All 17,516 intended 2017–18 warm assessment rows match the frozen R25 raw edition, including the missing hour at 09:00 PST on January 3, 2017. R26 warm feedback provides both available directions. There is no overlap between that archive and the new query; later revisions to the earlier dates were not surveyed. [Edition hashes and transfer references](transfers.json) · [New and original raw checks](source_verification.json)

## Scored months

| Month | Intended | Measured both | Audit intended | Audit busy | Audit quiet | Audit missing |
|---|---:|---:|---:|---:|---:|---:|
| 2019-01 | 744 | 744 | 288 | 7 | 281 | 0 |
| 2019-02 | 672 | 0 | 240 | 0 | 0 | 240 |
| 2019-03 | 743 | 743 | 192 | 4 | 188 | 0 |
| 2019-04 | 720 | 720 | 168 | 3 | 165 | 0 |
| 2019-05 | 744 | 744 | 120 | 4 | 116 | 0 |
| 2019-06 | 720 | 720 | 168 | 8 | 160 | 0 |
| 2019-07 | 744 | 0 | 192 | 0 | 0 | 192 |
| 2019-08 | 744 | 744 | 264 | 5 | 259 | 0 |
| 2019-09 | 720 | 720 | 120 | 2 | 118 | 0 |
| 2019-10 | 744 | 744 | 168 | 8 | 160 | 0 |
| 2019-11 | 719 | 719 | 192 | 6 | 186 | 0 |
| 2019-12 | 744 | 744 | 240 | 3 | 237 | 0 |
| 2020-01 | 744 | 744 | 240 | 4 | 236 | 0 |
| 2020-02 | 696 | 696 | 168 | 4 | 164 | 0 |
| 2020-03 | 743 | 743 | 144 | 2 | 142 | 0 |
| 2020-04 | 720 | 720 | 120 | 3 | 117 | 0 |
| 2020-05 | 744 | 744 | 72 | 3 | 69 | 0 |
| 2020-06 | 720 | 720 | 216 | 0 | 216 | 0 |
| 2020-07 | 744 | 0 | 120 | 0 | 0 | 120 |
| 2020-08 | 744 | 0 | 192 | 0 | 0 | 192 |
| 2020-09 | 720 | 0 | 96 | 0 | 0 | 96 |
| 2020-10 | 744 | 0 | 144 | 0 | 0 | 144 |
| 2020-11 | 719 | 0 | 215 | 0 | 0 | 215 |
| 2020-12 | 744 | 744 | 96 | 0 | 96 | 0 |

The absent months are February and July 2019 and July through November 2020. All 5,087 missing target hours have reason absent for both directions. The remaining 12,453 eligible pairs each satisfy the combined-count check. The learner receives 9,477 scored northbound labels, of which 220 are busy, and zero scored southbound labels. Audit dates, including dates in missing months, were fixed by the R26 hash on local civil dates. [Every date mask](broadway/day_mask.csv) · [Per-day field and reason counts](broadway/coverage.json.gz)

The returned edition spans January 1, 2019 at 00:00 through December 31, 2020 at 23:00. It includes 12,456 native rows. The eligible wall-hour grid removes DST gaps and both copies of a repeated local hour. For both 2017–18 and 2019–20, two nonexistent spring hours and two ambiguous autumn hours are excluded. The independent checker enumerated every UTC instant, validated all 70,112 direction targets and reconstructed both tapes. [Row-level assessment](broadway/assessment.csv.gz) · [Release-only tape](broadway/feedback.csv.gz)

The archive reports no rows throughout July–November 2020. That interval contains 3,671 eligible hours; the intervening autumn clock change splits it into contiguous physical sequences of 2,953 and 718 eligible hours. The longest recorded-zero stretches in the scored years started December 1, 2020 at 00:00 PST and lasted 425 hours northbound and 255 hours southbound. The published field definitions describe hardware failure and subsequent quarterly tube counts. The archive does not distinguish inactivity, counters reading zero and hardware problems within a run of reported zeros. Registered zero readings remain observed quiet. [All zero and missing runs](broadway/direction_runs.csv.gz) · [Preserved City catalogue](../../../round_25/evaluation/source/broadway/catalog_metadata.json)

## Transport and retained editions

The first bounded City request returned HTTP 200 in 3.259508 seconds. The response contains 484,913 bytes, preserved in 57,980 gzip bytes. The City HTTP headers list November 12, 2021 23:48:48 GMT as last modified. This is a later historical edition. [Preserved CSV response](broadway/broadway_2019_2020.csv.gz) · [Original HTTP headers](broadway/http_headers.txt) · [Acquisition receipt](broadway/source_receipt.json)

The retrospective 2017–18 Broadway and 2015–16 Fremont cohorts refer to their original R25 files in place. They preserve 4,150 and 4,775 measured withheld A cases, respectively. Each retains its original issue, schedule, field mapping, date-mask key and clocks. Both retained original raw responses and every transfer artifact in the manifest passed SHA-256 verification. [Immutable transfer paths and hashes](transfers.json) · [R25 source and coverage](../../../round_25/evaluation/source/CENSUS.md)
