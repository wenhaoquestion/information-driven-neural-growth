# Seattle Fremont Bridge hourly crossings

The City of Seattle Department of Transportation publishes hourly sensor counts from the two sidewalks of the Fremont Bridge. This evaluation asks whether at least 100 passages will be recorded in the coming hourly bin. The count represents sensor passages in either travel direction. The catalogue currently names bicycles and scooters together. The source does not identify individuals or provide separate mode counts for this target. The four-year extract, UTC acquisition receipt and 45-feature sample sequence are preserved here. [City catalogue and schema](https://data.seattle.gov/Transportation/Fremont-Bridge-Combined-Bicycle-and-Scooter-Counte/65db-xm6k) · [City counter programme](https://www.seattle.gov/transportation/projects-and-programs/programs/bike-program/bike-counters) · [Source registration](PROTOCOL.md) · [Eleven-model Seattle results](RESULTS.md)

The source, threshold, periods, features, fallback and eleven policies were locked at **08:14:34 UTC on November 21, 2026**, using public metadata. The first successful CSV response carried the city server time 08:14:59 UTC. The local receipt includes the exact query, complete raw byte count, ETag, Last-Modified date and hashes. The first response contained all 35,064 requested wall-hour rows. The gzip file decompresses to the original CSV byte for byte. The saved source has no license or login dependency for replay. [Original metadata capture](catalog.json) · [Registration receipt](source_lock.json) · [City response and hash](source_receipt.json) · [Preserved CSV](fremont_2017_2020.csv.gz)

| Seattle local period | Source wall-hour rows | Spring gaps excluded | Fall folds excluded | Included hours | ≥100 passages | Explicit zeros retained | Included hours with missing lag |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2017–2018 warm fit | 17,520 | 2 | 2 | 17,516 | 6,436 | 233 | 3 |
| 2019–2020 deployment | 17,544 | 2 | 2 | 17,540 | 6,596 | 483 | 2 |

The city supplied a row for every requested wall time, including the four spring and four fall transition hours across the full interval. Each spring row had no valid physical instant and each fall wall hour had two possible physical instants. The predeclared filter excluded all eight. All other walls had exactly one record, an integer nonnegative total and two side counts that summed to it. The five missing lags are the opening warm hour and the first eligible hour after each of the four unassigned fall folds. The first deployment hour uses the last eligible warm observation. Source times are emitted with explicit Pacific offsets and compared in elapsed time. The source never imputes missed targets or infers outages from zero counts. [Coverage, phase boundaries and ordered sample digest](coverage.json) · [Independent month-by-month validation](source_verification.json)

The five-part row interface is `(timestamp, bits, tags, y, deployed)`, returned by `source.iter_stream()`. The 45 bits use only calendar information and the exact previous physical hour’s combined count. The eight tags feed the common online FTRL baseline. The target threshold counts real passages without scaling. For a timestamped example, `source.py --emit` writes local timestamp, observed total, previous total or null, all bits, all tags, label and phase as one JSON array per line. The SHA-256 of these lines is **3fdbdbd96847e1e3f4636141a6779252d655de4ba5c84b9c9ea053e98de188d5**. [Loader and command-line entry point](source.py) · [Implementation custody receipt](implementation_lock.json)

From the project root, the following commands reproduce the source coverage and independently reconstruct every issued input using a physical UTC-hour grid and a second predicate implementation.

```sh
d=research/growth_coordination_20261120/round_09/evaluation/new_source
.venv/bin/python -B "$d/source.py"
.venv/bin/python -B "$d/source.py" --emit | shasum -a 256
.venv/bin/python -B "$d/verify_source.py"
```

The study retrospectively models immediate hourly feedback. Seattle's published open dataset refreshes monthly. Preserving this edition allows reproducibility even if the city revises older readings. A later public download with a different raw hash represents a different edition. [City metadata and publication frequency](https://data.seattle.gov/Transportation/Fremont-Bridge-Combined-Bicycle-and-Scooter-Counte/65db-xm6k) · [Pinned uncompressed and compressed hashes](source_receipt.json)
