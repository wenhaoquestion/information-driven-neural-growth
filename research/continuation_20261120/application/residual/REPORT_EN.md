# Did correcting residual odds help forecast high bike demand?

The residual tree increased 2012 mean log loss by **0.002852 nats per hour** relative to the online logistic forecast, or **24.91 nats over 8,734 recorded hours**. It improved log loss in four of twelve months. It also had a higher annual Brier score and lower threshold accuracy. The global offset control issued the same forecasts as the logistic baseline to working precision throughout the scored year. The comparison was specified before running the residual algorithm, after the author had seen the primary benchmark's annual results on the same dates. [Prespecified protocol](DESIGN.md) · [Hourly forecasts](hourly.csv)

| Predictor | Annual log loss | Brier score | Accuracy |
|---|---:|---:|---:|
| FTRL logistic, no growth | 0.150143 | 0.042724 | 94.23% |
| Residual tree on FTRL | 0.152995 | 0.044322 | 94.10% |
| Global odds-offset mixture on FTRL | 0.150143 | 0.042724 | 94.23% |

These are forecasts made before each hourly count became available. Each arm learned on all 8,645 available hours of 2011. All three continued their prescribed online updates throughout 2012. The outcome was at least 200 rentals in an hour and occurred in 4,243 scored hours. By December 2011, the global control's closest nonzero offset had log posterior odds of approximately −345 relative to the zero offset. Its fixed-offset prior gave the control little scope to respond to a later change. [Metrics and run receipt](metrics.json) · [Year-end 2011 state](state_2011.json)

### When the tree grew

The root split on hour ≥18 after 67 observations, on January 3, 2011 at 21:00. Six more promotions in 2011 brought the width to eight leaves. Five promotions occurred in the scored year. Each became operational on the next visit to its subtree. The final width was 13, below the 32-leaf cap. [Full trace with each inherited posterior](metrics.json)

| 2012 promotion time | Selected feature | Side visits since birth | Log evidence | Required |
|---|---|---:|---:|---:|
| Feb 19 17:00 | Hour ≥16 | 448 / 156 | 13.179 | 12.976 |
| Mar 5 14:00 | Hour ≥8 | 161 / 698 | 13.017 | 12.976 |
| May 2 15:00 | Hour ≥15 | 1,175 / 517 | 13.018 | 12.976 |
| Aug 12 00:00 | Hour ≥3 | 49 / 330 | 14.053 | 14.006 |
| Oct 20 21:00 | Saturday | 598 / 126 | 11.971 | 11.878 |

| Month | Residual minus FTRL, total nats | Month | Residual minus FTRL, total nats |
|---|---:|---|---:|
| January | +3.44 | July | +9.64 |
| February | +3.15 | August | +2.11 |
| March | −5.05 | September | +3.24 |
| April | −0.21 | October | +2.61 |
| May | +9.93 | November | −0.73 |
| June | +1.25 | December | −4.48 |

The evidence gate measures accumulated performance of a pair of side-specific offsets against the forecast in use while that leaf was active. The two sides may both benefit from adjusting the odds in the same direction. The gate addresses exact conditional calibration of the local forecast. Its crossing supplies no lower bound on future predictive gain. The finite-offset posterior also carries its training evidence forward, so a previously useful correction can persist after demand patterns change. This study measures subsequent loss directly on one dependent sequence. [Algorithm](residual_tree.py) · [Protocol and scope of guarantees](DESIGN.md)

### Replication and cost

During 2012 the tree updated 393,030 candidate sides, each holding five weights, and 31,256 deployed edge posteriors. Computing each row's five shadow increments once and broadcasting them across the 45 selected sides avoids 45 repeated evaluations of the same likelihood. FTRL updated 69,872 active tag weights in the same interval. The two-year run of all three arms, including archive and checkpoint I/O, took 2.03 seconds with peak process memory of 37.95 MiB on the recorded machine. The run receipt includes the environment and file hashes. Run `python -B run.py` and `python -B verify.py` in this directory with NumPy installed and the primary benchmark archive and forecast CSV available. [Runner](run.py) · [Metrics](metrics.json)

The synthetic fixture evaluated both sides' marginal likelihoods separately, using direct probabilities and batch sums. The largest discrepancy in log likelihood was \(7.11\times10^{-15}\). It verified three first-crossing samples, inherited edge posteriors, and zeroed descendant shadows. Reloading the 2011 checkpoint reproduced all 8,734 forecast triplets and all end-of-2012 predictor arrays exactly. The FTRL comparator matched the primary benchmark hour by hour. [Verification](verification.json) · [Checkpoint loader](checkpoint.py) · [Year-end 2012 state](state_2012.json)
