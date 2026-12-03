# The matched fixed bank edged out growth on the 2021–2022 continuation

The matched fixed bank incurred **2,284.2666 nats** across 17,516 scored hours. Local bank growth incurred **2,284.3785**, a paired excess of **+0.111808 nats**, or +0.00000638 per hour. The proposal tree grew from seven leaves to eight. Only one new gate opened, so the local and global guards issued identical forecasts on every hour. The fixed bank also saved 11.2020 nats against online logistic regression and 41.3698 against the frozen single-calibration tree. [All scores and costs](results.json) · [Prospective protocol](PROTOCOL.md)

| Policy | Cumulative log loss (nats) | Mean per hour |
|---|---:|---:|
| Matched fixed bank | 2,284.266648 | 0.130410 |
| Local growing-bank guard | 2,284.378456 | 0.130417 |
| Global hard/fixed-bank guard | 2,284.378456 | 0.130417 |
| Hard growing bank | 2,284.504358 | 0.130424 |
| Fixed-structure online logistic (FTRL) | 2,295.468613 | 0.131050 |
| Frozen single-calibration tree | 2,325.636463 | 0.132772 |

The forecast was whether at least 40 qualifying rides would start in the upcoming hour. The original detector and FTRL warmed continuously on 17,540 eligible hours in 2019–2020. At January 1, 2021, the fixed and growing banks received exactly the same learned incumbent and candidate-side offset weights in each of seven leaves. Each bank scored one incumbent and 45 candidate predictors per visit. The new test years, including both clock-change exclusions in each year, were fixed before reading their records. [Source coverage and service-area change](PROVENANCE.md) · [Hourly forecasts](predictions.csv.gz)

## What the split earned

On **July 27, 2022 at 05:00 local**, the 13,731st scored label, the lifetime detector promoted the predicate *hour ≥5* at deployment leaf 3. This was the route for hours before 06:00 with fewer than 30 prior starts or a missing lag. The leaf had 6,244 search visits including pre-deployment history. Its log evidence reached 11.5494 against a threshold of 10.6736. The models agreed through that hour. The first changed forecast occurred at 01:00 on July 28.

| After the split on its own route | Subsequent visits | Cumulative loss (nats) |
|---|---:|---:|
| Retained parent bank | 674 | 50.940081 |
| Hard-routed child banks | 674 | 51.177791 |
| Local parent/child mixture | 674 | 51.051889 |

Hard growth cost 0.237710 nats relative to the updating parent. Mixing reduced that excess to 0.111808 and left final child weight 0.44085. The seven commissioning leaves partition the entire scored path. Leaf 3 contributed the full primary difference and the six other leaves contributed zero. There were zero nested promotions. This path therefore measures the value of one new pair of child banks. It supplies no comparison of different local weights across multiple new branches. [Per-leaf totals and complete split record](results.json)

Both guards tied the fixed bank in 2021. The +0.111808-nat difference arose in 2022. The first 3,143 hours before the May 12, 2021 service expansion were also exact ties. The published archive covers a changing network, and a single deployment cannot identify the effect of the expansion. [City announcement](https://www.hobokennj.gov/news/mayor-bhalla-mayor-fulop-and-lyft-launch-unified-citi-bike-system-in-hoboken-and-jersey-city)

## Forecast and search costs

| Standalone policy | Predictive banks at end | Bank forecast/update pairs | Component forecast/update pairs | Proposal candidate-side updates | Counted numeric bytes at end |
|---|---:|---:|---:|---:|---:|
| Matched fixed bank | 7 | 17,516 | 805,736 | 0 | 28,456 |
| Hard growing bank | 8 | 17,516 | 805,736 | 788,220 | 69,456 |
| Global guard | 9 | 18,190 | 836,740 | 788,220 | 73,472 |
| Local guard | 9 | 18,190 | 836,740 | 788,220 | 73,472 |

Each growing policy maintained the original proposal process in addition to its predictive banks. Local weighting added 674 parent-bank visits. Those visits evaluated and updated 31,004 extra five-offset components relative to the fixed bank. The global and local policies required the same number of banks because this path had one promotion. The actual combined implementation retained one further scalar to issue both guards and occupied 73,480 counted numeric bytes. The byte counts exclude common FTRL, interpreter overhead, dictionaries, event metadata and temporaries. The capped single-calibration control retained 32,728 numerical bytes, including its dormant search arrays. FTRL made 140,128 coordinate updates in deployment. [Full resource counters](results.json) · [Resource accounting](score.py)

Across three replays, median forecast-plus-update time per hour on this machine was **22.86 µs for the matched fixed bank** and **63.67 µs for the combined growing implementation**. FTRL took 3.53 µs and the capped single calibration took 9.22 µs on top of the base. The growing-bank call includes its proposal process and returns the hard forecast and both guards together. Feature construction, scoring and I/O are excluded from model-call timings. The full paired replay, including warm-up and ledger writing, took 3.23–3.31 seconds. [Timed replay](timing.json) · [Repeated-run timings and verification](verification.json)

## Reproduce

The source importer rebuilds the fresh aggregates from the operator's cache or downloads, with the verified 2019–2020 aggregate supplied by round three. The driver and the verifier also work offline from the included hourly series. To additionally reaggregate all 24 fresh ZIP archives in the independent verifier, use its raw-cache option as shown below. [Source code](source.py) · [Driver](run.py) · [Verifier](verify.py)

```sh
r=research/growth_coordination_20261120/round_04/evaluation
.venv/bin/python -B "$r/source.py" --cache /tmp/growth-jersey-city-2021-2022
.venv/bin/python -B "$r/run.py"
.venv/bin/python -B "$r/verify.py" --raw-dir /tmp/growth-jersey-city-2021-2022
```

The verifier reconstructed all six forecast paths, the proposal schedule, gate likelihoods, resource counts and disjoint calendar and leaf totals. Its maximum absolute probability discrepancy was below 7 × 10⁻¹³. [Verification receipt](verification.json) · [Implementation fingerprint](implementation_lock.json)
