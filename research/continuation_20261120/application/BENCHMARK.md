# Did growing the demand model help?

A tree that kept splitting during 2012 predicted high-volume Capital Bikeshare hours more accurately than the same tree with its 2011 routing held fixed. Mean log loss fell from **0.22614 to 0.18447 nat per hour**, an 18.4% reduction. A continuously updated logistic regression using the same calendar and previous-hour information achieved the lowest log loss, **0.15014**. The raw tree offers explicit split decisions and a 25-leaf deployed model.

## Forecast and comparison

The target was at least 200 system-wide rentals during the next recorded hour. Each forecast used the known hour, month, day type and total from the immediately previous clock hour. We excluded the total for the forecast hour, its rental components and observed weather. When the previous clock hour was absent, the model received a missing-lag indicator. The forecast assumes the preceding total is available by the beginning of the next hour. These historical observations support a network-wide volume alert. Additional station and inventory observations would be needed to evaluate a station-level dispatch decision. [Design recorded before reading rental counts](DESIGN.md) · [UCI dataset and variable definitions](https://archive.ics.uci.edu/dataset/275/bike%2Bsharing%2Bdataset)

All 8,645 recorded 2011 hours were used for warm-up. Of these, 2,373 (27.45%) were high volume. For all 8,734 recorded 2012 hours, every arm issued its forecast before the new label was read. There were 4,243 positive outcomes (48.58%). The experiment used the source's calendar order, one threshold, no hyperparameter tuning and the same observed hour stream throughout.

| Method | Mean log loss (nat) | Brier score | Accuracy at 0.5 |
|---|---:|---:|---:|
| Growing tree | 0.184474 | 0.054519 | 92.00% |
| Frozen 2011 routing, updated leaf probabilities | 0.226138 | 0.066706 | 91.33% |
| Fixed hour × working day × lag cells | 0.157019 | 0.045308 | 93.98% |
| Online logistic with calendar/lag interactions | **0.150143** | **0.042724** | 94.23% |
| Monthly refit 32-leaf CART | 0.180898 | 0.054097 | 92.33% |
| Sequential combination of tree and logistic | 0.150223 | 0.042750 | 94.26% |

The raw tree started with one leaf in 2011, grew to 16 before the evaluation, and reached 25 by the end of 2012. The first split used a previous-hour count of at least 50. Nine further splits during evaluation used the working-day flag, lag thresholds, and hour-of-day cutoffs. The frozen control began with exactly the same parameters and the same routing and received every subsequent label for its probability updates. Their difference therefore measures the effect of allowing this implementation to continue growing along this stream, including changes to leaf probability estimates when children are initialized. [Full split log and monthly statistics](metrics.json)

**Failure cases.** Online logistic outperformed the raw tree on log loss in all twelve 2012 months. March had the largest gap. The tree scored 0.24946 and logistic scored 0.17092 across 743 hours. On working-day commute hours the growing tree had lower mean loss (0.13199) than during the remaining hours (0.19753), but the interaction-aware logistic model also did better within each group (0.10978 and 0.16019). A previous clock hour was missing on only 15 scored observations, all negative. Those cases provide little evidence about performance when reporting delays are widespread. The reported scores describe this single historical path. New cities and present-day demand remain untested.

The sequential combination started January 1 with tree/logistic weights 1/2 each. With the usual likelihood posterior updates, its cumulative likelihood is half the sum of the two individual path likelihoods. Its total excess log loss over the better constituent cannot exceed ln 2. Here it used essentially that entire allowance (0.693147 nat total, or 0.000079 per hour) and closely tracked the logistic model. The saved checkpoints contain the raw self-growing tree whose individual results are reported above.

## Work and reproduction

For 2012 the growing tree computed 393,030 shadow feature-candidate updates (45 predicates per observed hour). Online logistic updated 69,872 active coordinates. The twelve complete CART refits scanned 35,989,740 historical row-feature pairs and used 38,197 binary feature comparisons for its 2012 prediction paths. Those algorithm-specific counters measure different operations. The full benchmark of all arms ran in about 2.15 seconds with 42.8 MiB peak RSS on the recorded environment, excluding interpreter startup. [Run receipt](run_receipt.json)

From the project root, these commands reproduce all arms and verify the trace. Use Python with NumPy. Both scripts accept an explicit archive path and output directory. The full archived source has SHA-256 b70182d0d0508e9abbb79306ce5c0cec34869000f8220175ac83d11dbe845401.

~~~sh
.venv/bin/python -B research/continuation_20261120/application/benchmark.py
.venv/bin/python -B research/continuation_20261120/application/verify_benchmark.py
~~~

The verifier checks source timestamps, targets, exact previous-hour availability, pre-update predictions from both trees and all six overall scores. It then runs the full experiment in a temporary directory and compares the two checkpoints, hourly trace and aggregate metrics byte for byte. [Verification](verification.json) · [Hourly predictions](hourly_predictions.csv) · [End-2011 tree](bike_tree_2011.json) · [Final tree](bike_tree.json)

Data are from Hadi Fanaee-T (2013), *Bike Sharing*, UCI Machine Learning Repository, DOI 10.24432/C5W894. UCI lists the source under Creative Commons Attribution 4.0. The archive is distributed unmodified. The alert label and derived forecasts were generated for this application. [UCI source and license](https://archive.ics.uci.edu/dataset/275/bike%2Bsharing%2Bdataset)
