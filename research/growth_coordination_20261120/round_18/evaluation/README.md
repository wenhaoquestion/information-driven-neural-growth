# Warm-start growth under a lifetime loss allowance at the Thomas Street Overpass

The protected policy issues one probability for each hour and travel direction by mixing a fixed warm fitted reference and an adaptive proposal. Both start from the same fitted interaction on the January 2022–December 2025 archive. Each month, before observing pedestrian counts or whether they are present, the protected policy chooses how much of the proposal to serve. Its 74.4-nat allowance covers adverse outcomes on every direction-hour it has issued, including those still pending. January–August 2026 supplies eight new monthly issues on each simulated feedback clock. [Registered evaluation](PROTOCOL.md) · [Registration hash](protocol_lock.json) · [Frozen shared interface](../prototype/API.md)

## What changed in the holdout

**The protected policy improved on the fixed warm reference by 2.283 nats with two-month feedback and 3.480 nats with one-month feedback.** The gain came from southbound forecasts. The quarterly calendar had the lowest cumulative loss among the 14 policies on both clocks. The protected policy and the fixed reference selected the same direction and hour for all 581 shifts per clock. [All forecasts, comparisons and decisions](RESULTS.md)

| Outcome | Two-month delay | One-month delay |
|---|---:|---:|
| Protected minus reference cumulative loss | −2.283 nats | −3.480 nats |
| Northbound contribution | +2.780 nats | +2.132 nats |
| Southbound contribution | −5.063 nats | −5.612 nats |
| Unrestricted proposal minus reference loss | −3.745 nats | −6.187 nats |
| Quarter calendar minus reference loss | −23.388 nats | −32.232 nats |
| Busy shifts covered by either primary policy, of 581 | 550 | 549 |
| Worst prefix loss above reference over completions of the then-outstanding outcomes | 37.200 nats | 37.200 nats |

The two predictors served identical functions until one confirmed replacement entered service in August under the delayed clock and in July under the prompt clock. August accounted for all 1,488 divergent direction-hours under delay. The policy used 31.87% of the proposal in that month. Under prompt feedback it used 31.61% in July and 32.41% in August, across 2,976 divergent direction-hours. It issued full exposure at zero charge in each preceding month. Of eight holdout releases, six delayed and seven prompt could affect a subsequent holdout forecast. Each clock finished with one censored review and zero terminal approvals. [Monthly quotes](exposure.csv) · [Original prospective reviews and subsequent service](review_service.csv)

The 74.4-nat policy first reserved 37.2 nats on both clocks. Its realized gain increased final free capital to 76.683 nats delayed and 77.880 nats prompt. All target labels were available, so the sharp fixed-issuance loss bounds equal the observed differences, and permanently missing rows charged zero in the holdout. The 14.88-nat policy gained 0.555 and 0.836 nats, respectively. The 297.60-nat policy served the entire proposal wherever it differed and captured its full observed gain. Discarding positive release gains cost 0.027 nats under prompt feedback and had zero effect under delay. [Capital ledger](prefixes.csv) · [Full sensitivity results](exposure.json)

At a 0.20 alert threshold, the protected policy added 16 false alarms and prevented 10 misses on each clock. At 0.50 it made identical decisions to the reference under delay and missed four additional busy cases under prompt feedback. The schedules and threshold decisions use their original issued probabilities. [Decision results](decisions.csv) · [Allocation comparisons](allocation_contrasts.csv)

Issuing the protected forecast cost 81.53 µs per intended direction-hour under two-month feedback and 85.74 µs under one-month feedback. The fixed reference cost 38.05 and 33.79 µs, respectively. These measurements include the warm fit at the first scored issue, amortized over all 11,662 direction-hours, and add one separately measured calendar to each standalone policy. The protected head reached simultaneous numeric peaks of 5,124,448 and 5,092,912 bytes before adding the calendar. [Measured standalone costs](costs.csv)

## Source and settlement

The source and outcome protocols were sealed before the first target request. The separate City query retrieved only the registered 2026 dates. The eight target months contain 5,831 unambiguous local hours, each scored northbound and southbound. All 11,662 direction-hours settled. The City recorded at least 25 pedestrian passages on 2,492 northbound and 2,992 southbound hours. All 5,831 five-channel sums matched. The original warm archive contains 3,574 unavailable direction-hours. The early 2022 outages remain in the history. The public clocks simulate availability after one or two month-starts. Original publication vintages and staffing effects are unavailable. [Raw edition and request](source/source_receipt.json) · [Quality and outages](source/README.md) · [Independent source verification](source/source_verification.json)

## Evidence

| Record | What it contains |
|---|---|
| [Original forecast panels](panels.csv.gz), [issue and settlement receipts](issues.jsonl.gz) | All 14 probabilities on each intended warm and scored case. The native records preserve the incumbent, nominee, original prospective shadows, due releases, lane weights, quotes and returned reservations. |
| [Row liabilities](row_liabilities.csv.gz), [capital prefixes](prefixes.csv), [monthly exposures](exposure.csv) | Original row reserves and worst labels, quote-time odds and eventual realized and pessimistic gains. Each prefix includes the full adverse liability of every unresolved issue. |
| [Warm commissioning](commission.json), [candidate fits](candidate_fits.csv.gz), [ranked alternatives](candidate_losses.csv.gz), [fixed warm selection](warm_fit_losses.csv.gz), [bank weights](bank_weights.csv.gz) | Predictor components and physical term IDs, full-precision coefficients, structural search and the four-block fixed bank. |
| [Scores and decisions](RESULTS.md), [all loss contrasts](contrasts.csv), [original scheduled shifts](schedule.csv.gz) | Each policy, month and direction, threshold alerts, budgeted observation shifts, exact missing-label bounds and full forecast spectra. |
| [Component service](mechanism.json), [review stages](stage_service.csv), [state durations](state_runs.csv) | Fresh evidence, overlapping discarded shadows, terminal settlements, effective deployments and subsequent service. |
| [Standalone costs](costs.csv), [native counters](work.json), [measured timings](timing.json), [allocation profiles](allocations.json), [raw standalone timings and state](standalone_costs.json) | Separate calendar, structural learners, quote, mixture, pricing and release costs. A standalone protected policy pays for both fully commissioned heads and one calendar. |

The primary bound holds for every binary completion with fixed issuance. Its worst prefix sums settled pessimistic loss and full outstanding reservations. For the Bayesian comparator, missing labels contribute zero. For one lane the valid-row cumulative log loss divided by 1,488 is at most the better ingredient's lane loss in those units plus ln 2. With d lanes the analogous sum of bounds allows d ln 2. In the machine-readable exposure summary, the auxiliary field `valid_plus_returned` contains the cumulative valid-row gain and `final_free` contains the cash after the last reservation is returned. The Bayesian comparator uses its own fitted weights and sends one frozen weight per issue. [Exposure and Bayesian lane results](exposure.json)

## Reproduction

Run these commands from the repository root in the project environment. The launcher verifies the frozen executable package and the original source bytes, stages its imports in an isolated directory, and runs three chronological passes under the shared numerical lock. The separate profile replays each component against the original issued values. The independent verifier reconstructed 2,289,672 served probabilities, all 93,296 original row reservations and all 128 scored protection prefixes across the two clocks and four allowance policies. A fresh execution matched all 21 deterministic artifacts byte for byte. Hardware and load affect the measured timings. [Execution seal](implementation_lock.json) · [Run receipt](execution_receipt.json) · [Fresh replay hashes](reproduction.json) · [Independent audit](verification.json)

```sh
d=research/growth_coordination_20261120/round_18/evaluation
out=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
.venv/bin/python -B "$d/execute.py" --output-dir "$out"
.venv/bin/python -B "$d/outcomes.py" --directory "$out"
.venv/bin/python -B "$d/mechanism.py" --directory "$out"
.venv/bin/python -B "$d/exposure.py" --directory "$out"
.venv/bin/python -B "$d/profile_native.py" --directory "$out"
.venv/bin/python -B "$d/base_costs.py" --directory "$out"
.venv/bin/python -B "$d/price_standalone.py" --directory "$out"
.venv/bin/python -B "$d/verify.py" --directory "$d"
```
