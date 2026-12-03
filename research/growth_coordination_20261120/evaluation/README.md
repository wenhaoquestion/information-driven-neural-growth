# Freezing routing won on westbound I-94

An exact copy of the six-leaf deployment tree saved **10.4612 cumulative nats** over continued growth in 23,084 hourly forecasts. Both arms kept learning from every observed count. The growing tree added a seventh leaf on April 4, 2016. That split changed 3,550 subsequent forecasts. The fixed-architecture online logistic baseline had the lowest loss of the three. [Locked protocol](PROTOCOL.md) · [Complete results](results.json)

The task was to predict at the start of the hour whether westbound I-94 traffic at Minnesota station 301 would reach 4,000 vehicles. The model used calendar features and the immediately preceding hour's count when available. We chose the threshold and the January 1, 2016 deployment date before downloading any observations and warmed up on 17,491 earlier hours. Just before deployment we copied the complete tree. Both arms then received the same online FTRL probabilities and updated their reached leaf's calibration after scoring. [Dataset and coverage](PROVENANCE.md) · [Replay](run.py)

| Predictor | Cumulative log loss (nats) | Mean nats per hour | Leaves at deployment → end |
|---|---:|---:|---|
| Fixed-architecture online logistic (FTRL) | 1,867.5741 | 0.080903 | — |
| Frozen routing, updating leaves | 1,873.4840 | 0.081159 | 6 → 6 |
| Continued growth | 1,883.9452 | 0.081613 | 6 → 7 |
| Equal-prior sequential mixture of growing and frozen | 1,874.1772 | 0.081189 | Both trajectories |

The primary paired difference was **+0.00045318 nats per hour**, or 0.558% more cumulative loss than freezing. The tree arms were exactly tied through the forecast for April 4 at 20:00, the 1,499th scored observation. After receiving that label, a depth-two leaf split on whether the hour was 20:00 or later. The two forecasts first differed at 21:00. The leaf had accumulated 6,319 visits and its log evidence had reached 10.6799 against a threshold of 10.6736. The size of the evidence at the split describes observations received up to that hour. The paired deployment loss measures what happened to forecasts thereafter. [Split records and monthly losses](results.json)

![Month-end cumulative growing-minus-frozen log loss from deployment through September 2018. The two trees were tied until April 2016. Growing held a small cumulative lead in summer 2016, then finished 10.46 nats behind.](monthly_loss.png)

Growth won 15 calendar months, freezing won 15, and the first three were ties. By September 2016, growth had saved 1.60 cumulative nats. October reversed that lead. The deployment mixture finished 0.6931 nats above frozen routing. These comparisons describe one station, target and deployment date. The replay assumes the previous count was finalized when the next hour began. [Hourly prediction ledger](predictions.csv.gz) · [UCI source](https://archive.ics.uci.edu/dataset/492/metro+interstate+traffic+volume)

## Split times and cost

Each timestamp below is the local hour whose observed label triggered the split. A new pair of children serves subsequent forecasts on that route.

| Phase | Local timestamp | Stream observation | Predicate | Leaves after |
|---|---|---:|---|---:|
| Warm-up | 2012-10-05 12:00 | 70 | Previous vehicles ≥ 4,000 | 2 |
| Warm-up | 2012-10-16 19:00 | 325 | Hour ≥ 18 | 3 |
| Warm-up | 2013-01-06 16:00 | 2,232 | Sunday | 4 |
| Warm-up | 2013-01-19 11:00 | 2,504 | Hour ≥ 6 | 5 |
| Warm-up | 2013-06-27 18:00 | 5,929 | Hour ≥ 19 | 6 |
| Deployment | 2016-04-04 20:00 | 18,990 | Hour ≥ 20 | 7 |

For each of 23,084 deployment labels the growing model updated the observed side of 45 candidate splits, for 1,038,780 candidate updates. Frozen routing made zero candidate updates and still updated its five served offset weights on every label. Average growing width at prediction time was 6.935 leaves. Final growing and frozen trees respectively retained 32,088 and 27,504 bytes of candidate likelihood, count and null-grid arrays. Served weights added 280 and 240 bytes, and each tree had a 360-byte candidate index. These array sizes exclude Python object overhead, FTRL and temporary allocations. The shared FTRL ended with 349 active coordinates. [Cost fields](results.json) · [Project cost definitions](../COSTS.md)

## Reproduction and validation

From the project root, with the included UCI archive and the project's NumPy environment, run the following commands. The recorded run used Python 3.12.14 and NumPy 2.3.5. The figure additionally uses Matplotlib. The driver checks the source data and locked implementation hashes before scoring. Use its `--out` option to write a replay to a separate directory.

```sh
study=research/growth_coordination_20261120/evaluation
.venv/bin/python -B "$study/run.py"
.venv/bin/python -B "$study/verify.py"
.venv/bin/python -B "$study/plot.py"
```

The verifier reconstructed the hourly features directly in vehicle units, replayed FTRL and the original growth rule, and recomputed frozen leaf predictions using a separate posterior calculation. It reproduced every scored forecast within numerical tolerance, all six split dates and thresholds, the 33 monthly totals and the primary difference. A second run of the driver produced byte-identical predictions and JSON results. [Verifier](verify.py) · [Verification receipt](verification.json) · [Protocol and code hashes](protocol_lock.json)
