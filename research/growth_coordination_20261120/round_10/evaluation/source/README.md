# Seattle Fremont Bridge continuation

The continuation provides **35,056 eligible warm hours in 2017–2020 and 17,516 eligible scored hours in 2021–2022**. The event is at least 100 combined sensor passages in a Seattle local hour. The preserved City of Seattle Department of Transportation CSV contains one timestamp, a combined count and a count for each sidewalk. The current catalogue covers bicycles and scooters. Counts represent passages recorded by the sensor. [City dataset and field definitions](https://data.seattle.gov/Transportation/Fremont-Bridge-Combined-Bicycle-and-Scooter-Counte/65db-xm6k) · [City metadata capture](catalog.json) · [Original measurement and eligibility rules](PROTOCOL.md)

| Period | Published wall-hour rows | Spring and fall hours omitted | Eligible | At least 100 passages | Recorded zero | Missing prior-hour count |
|---|---:|---:|---:|---:|---:|---:|
| Warm, 2017–2020 | 35,064 | 8 | 35,056 | 13,032 | 716 | 5 |
| Scored, 2021–2022 | 17,520 | 4 | 17,516 | 6,092 | 539 | 2 |

The existing 2017–2020 byte edition supplies all warm hours. Restoring its original 2019 deployment flags reproduces the round-nine reference hash. The team locked the new-source registration on November 21, 2026 and verified it with the separately locked scoring protocol before requesting the 2021–2022 response on December 1 UTC. The first primary request succeeded. The 712,957 unmodified CSV bytes have SHA-256 `7862f523545d6a8b86c0765ab6e01e457f0569777f80d10f4aa2b94aed11e58d`. The receipt records the exact scoped query, HTTP response, server ETag and time, modification date, byte lengths and gzip hash. [Source registration lock](source_lock.json) · [Scoring protocol lock](../protocol_lock.json) · [Response receipt](source_receipt.json) · [Lossless 2021–2022 CSV](fremont_2021_2022.csv.gz) · [Earlier warm byte edition](../../../round_09/evaluation/new_source/fremont_2017_2020.csv.gz)

Both editions contain one record for every requested wall-hour label. All eligible combined totals were nonnegative integers and matched the sum of their two reported sides. The clock rules removed one nonexistent spring hour and one ambiguous fall hour in each year. The two missing scored lags followed the two excluded autumn folds. The 2020-12-31 23:00 Pacific warm count was eight. It became the prior-hour input on 2021-01-01 00:00, when the new recorded total was zero. [Coverage and exact boundary samples](coverage.json)

The entry point `source.continuation.iter_stream()` yields the offset-aware local timestamp, 45 binary inputs, eight FTRL tags, the binary target, and a Boolean deployment flag. A separate parser enumerated physical UTC hours across both editions and rebuilt every model input and target. The complete canonical sample SHA-256 was `61a1207f22865c35e8863b7606faf53e275d83232c1da5cec528ca60fb45831b`. The per-year check retained 8,758 scored hours in each of 2021 and 2022, with 2,931 and 3,161 events respectively. [Independent validation](source_verification.json) · [Loader and receipt hashes](implementation_lock.json)

From the project root, the following commands reproduce coverage, the ordered sample digest and the independent row-by-row check.

```sh
d=research/growth_coordination_20261120/round_10/evaluation/source
.venv/bin/python -B "$d/continuation.py"
.venv/bin/python -B "$d/continuation.py" --emit | shasum -a 256
.venv/bin/python -B "$d/verify_source.py"
```

The replay assumes access to the preceding eligible hourly count and post-hour feedback. The public Seattle dataset is refreshed monthly. The two archived byte editions preserve the historical record used for this study. [City publication metadata](https://data.seattle.gov/Transportation/Fremont-Bridge-Combined-Bicycle-and-Scooter-Counte/65db-xm6k)
