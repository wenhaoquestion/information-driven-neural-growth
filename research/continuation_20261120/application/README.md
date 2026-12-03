# Initial Bernoulli-tree benchmark for high bike-share demand

The follow-up model can update a local correction before deciding whether a new split is needed. It includes a stronger predictive baseline, fitted states for two cities, and a direct comparison with freezing the routing after warm-up. [Current working model and usage](shared_offset/README.md) · [研究概要](../../../SELF_GROWING_MODEL_ZH.md)

Before each hour begins, estimate the probability that Capital Bikeshare will record at least 200 rentals across its network. The model starts with one Bernoulli predictor. An active leaf tracks how well two simpler groups could have predicted the labels it subsequently saw. When their cumulative log-likelihood advantage pays the leaf's testing threshold, the model permanently installs a split. Each new leaf can later do the same. The routing decisions, fitted probabilities and all state required for future growth are saved in JSON.

## Use the fitted model

Run from the project root. The prediction and learning CLI uses the Python standard library.

~~~bash
python3 research/continuation_20261120/application/bike.py predict \
  --at 2013-01-02T08:00 --working-day 1 --previous-count 145
~~~

The supplied model was trained through December 31, 2012. For the example inputs it returns probability 0.85135, the routing conditions, and the leaf's 36 past observations. The date and count are illustrative. The example has no observed future outcome in this dataset. The actual application predicts *this hour's* total; the previous hour's finalized total must be available. Omit the previous-count argument when unavailable.

When a new hour has finished, use its actual count to update the model. The following stores an example update in a separate file. Subsequent forecasts and updates can select that file with `--model`.

~~~bash
python3 research/continuation_20261120/application/bike.py learn \
  --at 2013-01-02T08:00 --working-day 1 --previous-count 145 \
  --actual-count 210 --out /tmp/bike_updated.json
~~~

To start a new stream from one leaf, run `bike.py init --out /tmp/bike_new.json`. The feature schema expects a local whole-hour timestamp and the public working-day flag. The learner refuses an observation at or before the saved timestamp. File replacement is atomic; run label updates in timestamp order through a single writer.

## Evidence from a real chronological stream

The prototype reached 16 leaves after 8,645 warm-up hours in 2011. Each of the following 8,734 observed hours in 2012 was scored before its label was revealed, then used to update each model. Nine more leaves were created. The raw growing tree improved mean log loss by 18.4% over freezing the year-end routing and continuing to update the probabilities. The online logistic model attained the lowest loss among the individual prespecified arms.

| 2012 model | Mean log loss (nats/hour) | Brier score | Accuracy |
|---|---:|---:|---:|
| 2011 routing frozen, leaf probabilities updated | 0.22614 | 0.06671 | 91.33% |
| Self-growing tree | 0.18447 | 0.05452 | 92.00% |
| Monthly refitted CART, 32 leaves | 0.18090 | 0.05410 | 92.33% |
| Fixed hour × working day × lag buckets | 0.15702 | 0.04531 | 93.98% |
| Online logistic model with interactions | 0.15014 | 0.04272 | 94.23% |
| Sequential half-prior mixture of growing tree and logistic | 0.15022 | 0.04275 | 94.26% |

![Model size over two years and monthly forecast loss on the evaluation year](growth_and_loss.png)

The first split occurred on February 14, 2011, after 1,011 hours. It separated hours with at least 50 rentals in the preceding hour. The score was 7.605 nats against a 7.496-nat threshold. This supplies an auditable answer to *when* capacity grew and *why*. For a fixed constant-probability null, the mathematical guarantee concerns false creation of leaves under its conditioning assumptions. Ruling out the null does not guarantee that a new leaf will improve future predictions under drift. The written design, code and full pre-update output permit checking both. [Theory and limitations](APPLICATION_THEORY.md) · [Recorded experiment design](DESIGN.md) · [All hourly forecasts](hourly_predictions.csv) · [Growth events and monthly scores](metrics.json)

## Reproduction and attribution

~~~bash
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
.venv/bin/python research/continuation_20261120/application/check_model.py
.venv/bin/python research/continuation_20261120/application/benchmark.py --out /tmp/bike-raw-replay
.venv/bin/python research/continuation_20261120/application/verify_benchmark.py --out /tmp/bike-raw-replay
~~~

The benchmark uses NumPy and the bundled, unmodified public archive. The raw tree, test counters and prediction path run without third-party libraries. Data attribution: Hadi Fanaee-T (2013), *Bike Sharing*, UCI Machine Learning Repository, DOI 10.24432/C5W894, licensed CC BY 4.0. We derived an hourly binary target and pre-hour predictors from the original observations. The benchmark concerns historical system-wide demand in one city; evaluating station shortages, dispatcher actions or current traffic requires different data. [UCI dataset and license](https://archive.ics.uci.edu/dataset/275/bike%2Bsharing%2Bdataset) · [Related streaming-tree research](PRIOR_ART_EN.md) · [Model implementation](model.py) · [Fitted state](bike_tree.json)
