# An online demand model that can add local experts

At the start of each hour, predict the probability of at least 200 bike rentals across a city's network. An online logistic model supplies a baseline. A single leaf initially calibrates its log odds. It can create two independently calibrated child experts when a candidate partition consistently predicts the observed outcomes better than any common offset in a specified interval. Forecasts, model size and the condition selecting each expert are inspectable. Both fitted city models can be used immediately or updated one observation at a time. [Washington checkpoint](washington.json) · [Seoul checkpoint](seoul.json) · [Reusable growth rule](branch.py)

## Forecast, then learn

Run from the project root with its NumPy-enabled Python environment.

~~~sh
app=research/continuation_20261120/application/shared_offset
.venv/bin/python "$app/forecast.py" predict --model "$app/seoul.json" \
  --at 2018-12-01T00:00 --working-day 0
~~~

The saved state has 584 rentals in the previous hour. The model follows the branch for at least 300 previous-hour rentals, issues a baseline probability of 0.99479 and a locally calibrated probability of 0.99808. The returned `adaptive` probability corresponds to the growing model evaluated below. `guarded` combines it with the baseline using their past forecast losses. This is the first hour after the archived data ends, so the example has no observed outcome in this study. For an arbitrary later hour, supply its finalized `--previous-count` if available. A missing argument automatically uses the saved count only for consecutive hours, otherwise the lag is marked missing.

To try an illustrative observation without modifying the shipped state, save the update to a new path. Subsequent predictions may select that path with `--model`. Send completed local hours in chronological order through one writer per model. Saved state is replaced atomically.

~~~sh
.venv/bin/python "$app/forecast.py" learn --model "$app/seoul.json" \
  --at 2018-12-01T00:00 --working-day 0 --actual-count 230 --out /tmp/seoul-updated.json
.venv/bin/python "$app/forecast.py" init --out /tmp/bike-new.json
~~~

## What earned the first leaf?

In Washington the tree's first 1,034 observations favored different calibration for hours with fewer than 50 previous-hour rentals and hours with at least 50. On February 15, 2011, cumulative log evidence reached 7.590 nats against a threshold of 7.496. The model started applying distinct corrections on subsequent observations. On any leaf, the code monitors 45 candidate bits using observations collected after that leaf's birth. It permits at most 32 leaves and requires 16 observations on each side. The competing shared correction can be any constant logit offset from −2 to 2. Under that conditional null, the probability of ever splitting any such leaf is at most 5% over the whole tree. The guarantee concerns that specified probability law and historical evidence. The effect on future predictions is measured below. [Design](DESIGN.md) · [Anytime guarantee](THEORY.md) · [Growth rate in a stationary model](POWER_EN.md)

## Historical forecast results

The base model, routing predicates, target and hyperparameters were identical across cities. Each model learned from scratch in its own city. The predictors use calendar information, the working-day flag, and the previous count when it comes from exactly one hour earlier. Weather, the current rental count and the Seoul service-status field were excluded. Every scored forecast preceded its label update.

| Mean log loss in nats per scored hour | Washington | Seoul |
|---|---:|---:|
| Hours in warm-up / evaluation | 8,645 / 8,734 | 4,380 / 4,380 |
| Fraction reaching 200 rentals in evaluation | 48.58% | 84.82% |
| Fixed-architecture online logistic model (FTRL) | 0.150143 | 0.109950 |
| FTRL with a single adapting offset mixture | 0.150143 | 0.109950 |
| **FTRL with growing local calibration** | **0.146881** | **0.105559** |
| Same model, routing frozen immediately after warm-up | 0.146881 | 0.105216 |
| Equal-prior sequential mixture of FTRL and the growing model | 0.146961 | 0.105717 |
| Leaves at evaluation start / end | 6 / 6 | 5 / 6 |

The relative reductions against FTRL were 2.17% in Washington and 3.99% in Seoul. The growing model beat FTRL in 10 of 12 Washington calendar months and 5 of 6 full or partial Seoul months. Brier scores also improved from 0.04272 to 0.04221 and from 0.02857 to 0.02796. The global offset control matched FTRL to the precision of the scores.

**How much did expanding during evaluation add?** The frozen-routing control starts as an exact copy, then continues learning all its predictions, including the underlying FTRL weights. Washington issued identical forecasts because no further split occurred. Seoul added its sixth leaf on November 16, 2018. Its post-warm-up growth increased cumulative loss by 1.50 nats across the evaluation period. Most of the gain over FTRL in these runs is attributable to the ability to use calibrations in partitions already learned during warm-up. The two historical paths do not establish that continued expansion improves real forecasts after deployment. The matched [change experiment](SHIFT_EN.md) isolates a condition in which continued expansion does help.

The two-component mixture starts at equal weights at the evaluation boundary, then adjusts after each label. Over that segment its cumulative log loss is at most the better of the two components plus one bit (0.69315 nats), by the joint likelihood identity for mixtures. This comparison concerns these two pre-defined component paths. The shared-offset variant was developed after earlier Washington benchmark scores were known. The frozen-routing diagnostic and the mixture were added after the initial shared-offset scores. All these comparisons are exploratory. Chronological scoring protects individual predictions from seeing their labels; it does not remove research-time selection of a model using the same historical datasets.

Earlier versions show why the baseline matters. The raw growing Bernoulli tree improved on its own frozen routing in both cities but had higher loss than FTRL in both. A different rule that compared child offsets directly to the incoming forecast reached 0.152995 in Washington and 0.103505 in Seoul. It can grow in response to a common bias across both branches. The choice of what the unsplit parent is allowed to learn has a measurable effect. [Washington raw-tree benchmark](../BENCHMARK.md) · [Earlier calibration comparison](../residual/REPORT_EN.md) · [Seoul raw and residual models](../seoul/RESULT.md)

## Reproduce

The run reads local, checksum-verified source archives. It regenerates the aggregate results and two shipped states in this directory. The separate verifier replays all guarded prefixes for both cities, checks the aggregates and saved predictions, compares the branch likelihood with direct calculations, and exercises the command-line interface. It writes its test states to temporary storage.

~~~sh
app=research/continuation_20261120/application/shared_offset
.venv/bin/python -B "$app/run.py"
.venv/bin/python -B "$app/verify.py"
.venv/bin/python -B "$app/shift.py"
~~~

Washington uses 2011 for warm-up and 2012 for evaluation. Seoul uses the first half of its 8,760 records for warm-up and retains all service closure hours. The choices of a system-wide binary target and the same threshold in both cities let us test the model on a precisely specified task. Station-level shortages and dispatch actions require different outcomes. Both original datasets are CC BY 4.0. We derived the hourly labels and pre-hour features. [Hadi Fanaee-T, Bike Sharing, UCI](https://archive.ics.uci.edu/dataset/275/bike%2Bsharing%2Bdataset) · [Sathishkumar Veerappampalayam Easwaramoorthy, Seoul Bike Sharing Demand, UCI](https://archive.ics.uci.edu/dataset/560/seoul%2Bbike%2Bsharing%2Bdemand) · [Full-precision results and split dates](results.json)

Online tree growth with anytime error control has published predecessors. The contribution here is a concrete growth decision against an adaptable common calibration, its analysis, the runnable model and its empirical comparisons. [Amoukou, Mishra & Veloso, ICML 2026](https://proceedings.mlr.press/v306/i-amoukou26a.html) · [Prior methods and likelihood-ratio construction](../PRIOR_ART_EN.md)
