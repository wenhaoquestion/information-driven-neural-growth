# I-94 data provenance

John Hogue (2019), *Metro Interstate Traffic Volume*, UCI Machine Learning Repository, DOI 10.24432/C5X60B. UCI distributes these hourly measurements of westbound traffic at Minnesota Department of Transportation ATR station 301 under CC BY 4.0. The archived ZIP in this folder is the original download. The derived forecast ledger selects one row per local hour, constructs a binary target, and adds lagged counts, predictions and leaf counts. [UCI catalog and variable definitions](https://archive.ics.uci.edu/dataset/492/metro+interstate+traffic+volume) · [License](https://creativecommons.org/licenses/by/4.0/)

The catalog and its variable descriptions were read before the protocol was locked. A web text preview returned `(400) Unicode decoding error` for the binary download link. A binary HTTP download from that same official URL succeeded after the protocol lock, on November 20, 2026, Pacific time. [Official ZIP](https://archive.ics.uci.edu/static/public/492/metro%2Binterstate%2Btraffic%2Bvolume.zip) · [Archived copy](data/metro.zip) · [Protocol lock and implementation hashes](protocol_lock.json)

| Source object | Bytes | SHA-256 |
|---|---:|---|
| UCI ZIP, saved as `data/metro.zip` | 405,547 | `b99aeabcbd6cc86f642da3a79d90883425798f58abd3b3302da2fa19dda73768` |
| ZIP member `Metro_Interstate_Traffic_Volume.csv.gz` | 405,373 | `0b3679ac15173f79c6dc6c5ef8a0798d806fa5c5d7f05c84a5fa711bd1b05f07` |
| Decompressed CSV | 3,237,208 | `749c90d720360a4215bb15345526073c079ba4cc95e3fa558796d083f85fce9e` |

Of 48,204 source rows, 40,575 distinct timestamp labels remained after retaining the first row of each hour. There were 7,629 additional rows across 5,445 repeated timestamps. All repeated volumes agreed. Gaps were left in place. For each phase, the following counts refer to retained hourly observations. [Data and coverage checks](results.json)

| Phase | First local hour | Last local hour | Hours | At least 4,000 vehicles | Prior hour unavailable |
|---|---|---|---:|---:|---:|
| Warm-up | 2012-10-02 09:00 | 2015-12-31 23:00 | 17,491 | 7,546 | 1,682 |
| Deployment | 2016-01-01 00:00 | 2018-09-30 23:00 | 23,084 | 10,310 | 907 |

Before selection, the project application reports identified Washington Capital Bikeshare and Seoul Bike Sharing Demand as the two previous shared-offset deployment streams. The earlier experiment protocols included Optical Digits, Pendigits and Landsat. Searches of project report and implementation text and the formal claims registry for the Metro Interstate name, station and DOI returned no earlier evaluation. [Existing shared-offset results](../../continuation_20261120/application/shared_offset/README.md) · [Formal claim registry](../../../formal_verification_20261011/audit/CLAIM_REGISTRY.md)
