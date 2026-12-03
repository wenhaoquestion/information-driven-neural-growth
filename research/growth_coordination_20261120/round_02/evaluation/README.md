# Beijing deployment · no new splits in 39,724 forecasts

**Local retained-parent weighting and the global hard/frozen mixture tied exactly, at 7,096.1391 cumulative nats.** Four promotions during the first quarter of 2010 produced five deployment leaves. All five leaves stayed intact through December 2014. Hard growth, frozen routing and both weighting policies issued exactly the same probability on every scored hour. The fixed-structure online logistic model (FTRL) saved **13.0398 nats** over each tree policy. [Locked protocol](PROTOCOL.md) · [Full-precision results](results.json)

This was the single registered deployment. At the beginning of each hour, the task was to predict whether PM2.5 at the US Embassy in Beijing would reach 100 µg/m³, using calendar information and the previous hour's reading if available. We fixed the cut at April 1, 2010 before accessing the archive. All 39,724 observed targets through the end of 2014 contributed to the comparison. The 1,940 deployment hours missing a target supplied neither a score nor an update. Both observed zeros were included. [Data provenance and missingness](PROVENANCE.md)

| Policy | Cumulative log loss (nats) | Mean nats per scored hour |
|---|---:|---:|
| Fixed-structure online logistic (FTRL) | 7,083.099312 | 0.178308 |
| Frozen routing, updating calibration | 7,096.139080 | 0.178636 |
| Hard growth | 7,096.139080 | 0.178636 |
| Global hard/frozen mixture | 7,096.139080 | 0.178636 |
| Local retained-parent weighting | 7,096.139080 | 0.178636 |

The paired local-minus-global loss was **0 nats** in each of the 57 calendar months. There were **zero post-deployment promotions, zero distinct deployment leaves with a promotion, and zero nested promotions**. With no new gates, this deployment supplies no observation of whether different splits would favor different weights. The global mixture stayed at its initial 50% hard weight. [Monthly totals, topology and gate records](results.json)

## What differed across the five trained leaves?

The differences below describe calibration in the partition already present at deployment. All four tree policies had the displayed tree loss separately. A missing lag takes the false side of all seven concentration cutoffs.

| Deployment leaf ID | Route at deployment (lag in µg/m³) | Hours | FTRL loss | Each tree policy's loss | Tree minus FTRL |
|---:|---|---:|---:|---:|---:|
| 3 | Sun–Fri, lag <75 or missing | 17,605 | 923.083342 | 921.080252 | −2.003090 |
| 5 | Saturday, lag <100 or missing | 3,358 | 479.666422 | 489.600916 | +9.934494 |
| 6 | Saturday, lag ≥100 | 2,306 | 530.978097 | 532.171281 | +1.193185 |
| 7 | Sun–Fri, 75 ≤ lag <150 | 9,164 | 4,487.048106 | 4,487.048110 | +0.000004 |
| 8 | Sun–Fri, lag ≥150 | 7,291 | 662.323345 | 666.238522 | +3.915177 |

The Saturday route with lag below 100 or missing contributed 9.93 nats of the trees' 13.04-nat loss disadvantage. The largest group, leaf 3, saved 2.00 nats. The hourly ledger retains the deployment leaf, hard leaf, visited gates, target and all five pre-update probabilities. The disjoint leaf totals can be reconstructed directly from those rows. [Prediction ledger](predictions.csv.gz) · [Per-leaf totals and route predicates](results.json)

| Warm-up split, local time | Observed label number | Node | Predicate | Log evidence / threshold |
|---|---:|---:|---|---:|
| 2010-01-03 15:00 | 40 | 0 | Saturday | 10.0406 / 7.4955 |
| 2010-01-08 02:00 | 147 | 1 | Previous PM2.5 ≥75 | 9.6490 / 9.2873 |
| 2010-01-23 16:00 | 521 | 2 | Previous PM2.5 ≥100 | 9.3536 / 9.2873 |
| 2010-02-22 23:00 | 1,180 | 4 | Previous PM2.5 ≥150 | 10.6807 / 10.6736 |

## Cost of keeping the search open

Hard growth searched for further splits throughout deployment. At each labeled hour it updated one side of each of 45 candidate splits. Frozen routing continued updating the serving leaf's five calibration weights. Each row below describes the work to run that policy on its own. The paired replay shared FTRL and the hard backbone to avoid duplicating identical work.

| Policy | Leaf forecast/update pairs | Candidate-side updates | Extra retained-parent forecast/update pairs | Mixture-weight updates | Final tree and mixture numeric bytes |
|---|---:|---:|---:|---:|---:|
| FTRL | 0 | 0 | 0 | 0 | 0 |
| Frozen | 39,724 | 0 | 0 | 0 | 23,480 |
| Hard | 39,724 | 1,787,580 | 0 | 0 | 23,480 |
| Global | 79,448 | 1,787,580 | 0 | 39,724 | 46,968 |
| Local | 39,724 | 1,787,580 | 0 | 0 | 23,480 |

The count for each five-leaf tree includes 200 bytes of served weights, 22,920 bytes of search arrays and a 360-byte candidate index. The capped frozen implementation retains its unused search arrays. The global implementation carries both trees and one scalar. The byte counts exclude FTRL, routing objects, interpreter overhead and temporaries. Every policy uses the same FTRL trajectory, which made 317,792 deployment coordinate updates and finished with 421 active coordinates. These are operation and state counts. No end-to-end timing was measured. [Accounting code](diagnostics.py)

## Reproduction

Run from the project root with the included archive. The recorded environment used Python 3.12.14 and NumPy 2.3.5.

```sh
round=research/growth_coordination_20261120/round_02/evaluation
.venv/bin/python -B "$round/run.py"
.venv/bin/python -B "$round/verify.py"
```

The driver supports `--out DIRECTORY` for writing a separate replay. The verifier reconstructs the chronology, uses its own FTRL calculation and finds candidate crossings from prefix likelihoods. It computes mixture forecasts from differences in log marginal likelihoods, checks each hourly ledger entry, and reconciles the monthly and deployment-leaf totals. [Driver](run.py) · [Verifier](verify.py) · [Verification receipt](verification.json) · [Prospective lock](protocol_lock.json)
