# Round 17 theory and verification

The fitted H=8 policy had lower issued log loss than coarse H=8 on both registered delayed comparisons. Fitted H=8 saved **39.21 nats per weak-stream seed** and **11.706 nats over the 35,080 Seattle direction-hours**. The controlled warm anchor alone beat fitted H=8 by 90.03 nats per seed. The public fixed warm fitted predictor beat it by 8.20 nats. These comparisons score the original issued predictions, including issues with no edit. [Controlled path audit](WEAK_PATHS.md) · [Public path audit](PUBLIC.md) · [Pre-outcome design](../BRIEF.md)

## Three different questions on the weak law

| Question | What was available | Result |
|---|---|---|
| Can the model represent the effect? | Correct \(+AB\), known \(ABC\), population optimum | At true −0.25 the fitted and fine optima gain 0.36971 nat per 64 cases over empty. The coarse optimum −0.5 gains 0.00328. |
| Can the learner find the tuple and fit it? | Correct warm anchor, empty incumbent, four independent changed training blocks, all 220 triples | Full fitting nominated \(ABC\) on 480/4,096 histories. The mean selected magnitude on those hits was .483. Naming \(ABC\) in advance reduced the mean fitted magnitude to .257. |
| Will it pass fresh confirmation? | Frozen true coefficient −0.25 and known tuple, compared with empty under persistent truth | Approval probability is 1.17–1.20% with one release and 68.20–68.97% with up to eight. After flat historical selection and fitting, the joint rate of finding **and** approving \(ABC\) by eight releases was 5.91%. With the tuple named but coefficient fitted it was 53.83%. |

The population coarse boundary lies at magnitude .249444369. The registered weak effect is just large enough to select −0.5 in the population, even though the derivative at zero can be nonzero over a whole interval where a grid still prefers empty. Four-block fitting also admits large sample-specific coefficients on the wrong triple. The one-review experiment and the first-passage calculation condition on a correct warm anchor, an empty incumbent and a persistent fully observed law. Positive effects in these conditional comparisons can coexist with larger loss than a fixed predictor across the actual sequence of approvals, replacements and delays. [Convex fitting proof](FIT.md) · [Extent of discovery error](DISCOVERY.md) · [Fresh-panel evidence](POWER.md)

## What confirmation certifies

A frozen, history-selected nominee may use the new predictable base on each issue. If the incumbent supplies the correct conditional joint law for each evaluated release, the cumulative likelihood ratio is a nonnegative martingale and the chance of a false upper crossing is at most 10% for that review. Earlier pending labels, outcome-dependent availability and dependence between directions can invalidate the product likelihood. A constructed pair of correlated outcomes with calibrated issue-time marginals passed with probability 14.80%. Timeout retains the incumbent even when the nominee is true. [Proof and finite first-passage examples](SEQUENTIAL.md)

Resetting for a new review permits many chances to edit. On stationary delayed streams, fitted H=8 approved 21 of 431 reviews opened from the exact true incumbent. Those approvals occurred on 21 of 24 seeds. Delayed coarse or fitted reviews can also lock out a better nominee or qualify at the end of a pulse. In a native fitted example, the first service occurred exactly as the pulse vanished, costing 9.97 expected nats on the next ten issues relative to H=1. A separate native history made the longer gate beneficial for refitting. [Stationary stopping and service](NULL_REVIEWS.md) · [Adverse histories and positive refit](LOCKOUT.md)

## Costs and fixed comparisons

The 24 delayed weak fitted H=8 paths performed 1,183 rankings and 11,191,180 scalar derivative evaluations. Of 4,527 original shadow panels, 1,081 were discarded after an earlier decision. On the public path, nine rankings led to three installations and 11,422 discarded shadow-row forecasts. Fitted nominees on the public holdout had magnitudes .083836–.238467. Coarse never left empty there. [Controlled resources and comparator intervals](WEAK_PATHS.md) · [Public direction-specific gains and resource counts](PUBLIC.md)

The fixed structural bank has a pathwise per-panel mixture loss bound. Its four-release weight updates and marginal row forecasts permit cumulative excess against a fixed expert to exceed its log-prior cost. A 192-block example incurred 20.65 excess nats on the delayed clock against a component with log-prior cost 8.17. The registered bank nevertheless beat the adaptive fitted H=8 path on the weak delayed panel by 88.76 nats per seed. [Mixture bound and counterexample](BANK.md)

## Reproduction

Run from the workspace root with the project Python environment. All nine programs are read-only with respect to study outputs. They use deterministic enumeration, a fixed independent Monte Carlo seed, native finite fixtures, or original ledger verification. The archive audits read the registered study paths for seeds 91700–91723. The independent nomination experiment uses seed 170042. [Complete numerical output for discovery and first passage](numerical_receipts.txt)

~~~sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
theory_dir=research/growth_coordination_20261120/round_17/theory
for part in fit discovery power lockout bank weak_paths null_reviews public
do
    .venv/bin/python -B "$theory_dir/check_$part.py" || exit 1
done
.venv/bin/python -B "$theory_dir/check_sequential.py" --native
~~~

The fitting check covers 75,791 legal anchor and residual configurations. The sequential checker includes exact rational enumeration and 12 native cases. The lockout checker covers 24 full-dictionary native paths and a terminal qualification without service. The ledger checks read the original predictions, actions and work counters. The independent experiments supply mechanism evidence alongside the fixed, registered comparators.
