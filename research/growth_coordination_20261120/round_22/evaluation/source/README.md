# Chief Sealth Trail pedestrian coverage

**No northbound or southbound pedestrian reading settled in the 2017–20 evaluation period.** Of 35,056 intended Seattle hours, 29,921 had no native record and 5,135 had a native record with unusable pedestrian fields in both directions. None had a recorded pedestrian zero. The date hash selected 359 days and 8,615 intended audit hours. It yielded zero valid north readings, zero measured busy cases and zero measured quiet cases. All 48 months remain in the evaluation. An empty measured loss sum cannot establish a predictive tie. [Every timestamp and both source reasons](assessment.csv.gz) · [Monthly coverage](coverage.json) · [Date hashes](day_mask.csv)

| Period | Intended hours | Both directions valid | Native row absent | Both pedestrian fields invalid | Conflicting native records | Intended north audit hours | Valid north audit readings |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2014–16 warm | 26,298 | 16,770 | 9,526 | 0 | 2 | — | — |
| 2017 | 8,758 | 0 | 8,758 | 0 | 0 | 2,304 | 0 |
| 2018 | 8,758 | 0 | 8,758 | 0 | 0 | 2,111 | 0 |
| 2019 | 8,758 | 0 | 8,758 | 0 | 0 | 1,968 | 0 |
| 2020 | 8,782 | 0 | 3,647 | 5,135 | 0 | 2,232 | 0 |
| **2017–20** | **35,056** | **0** | **29,921** | **5,135** | **0** | **8,615** | **0** |

The latest accepted pedestrian pair was November 30, 2015 at 23:00 PST. Warm records supplied 16 busy north readings and 996 busy south readings at the registered threshold of ≥25 passages, with 10,585 and 10,166 genuinely recorded zeros respectively. The two conflicts occurred in 2014 and 2015. All 2016 warm issues lacked a native record. On the original release tape there are zero known target readings for either direction and zero known values administratively withheld. All four busy/quiet combinations remain feasible at each target hour. The absence of a valid count gives no evidence about traffic at that hour. [Released learner tape](feedback_permanent.csv.gz) · [Continuous missing and zero runs](direction_runs.csv.gz)

The City calls the counter out of service due to hardware issues and describes quarterly tube counts. The catalogue gives no date for that transition. The City returned 21,912 original rows at 21,910 distinct exact-hour wall labels. The ordered edition extends from January 1, 2014 through December 31, 2020. No subhourly rows or exact duplicate records appeared. The 2020 records with unusable pedestrian fields cannot substitute for direct north or south measurements. The first response was HTTP 200 on December 3, 2026 UTC and reported Last-Modified November 12, 2021. That header does not establish when the City first published individual records. [City catalogue](https://data.seattle.gov/d/uh8h-bme7) · [Publisher descriptions](catalog_metadata.json) · [Preserved original response](chief_sealth_2014_2020.csv.gz) · [Acquisition receipt](source_receipt.json)

A second parser decoded the archived response independently, evaluated north/south eligibility using decimal arithmetic, and projected physical UTC hours into Seattle local time. It matched both detached files, each of the 61,354 intended hours, every date digest, source reasons, zero runs and monthly counts. Autumn clock exclusions break otherwise continuous physical missing runs. The longest retained target run in both directions had 8,734 hours, November 5, 2017 at 02:00 PST through November 4, 2018 at 00:00 PDT. [Source registration](PROTOCOL.md) · [Independent audit](source_verification.json)
