# Westbound forecasts at Seattle’s Mountains to Sound Trail, 2018–21

**Primary gain: -10.313 nats** over 7,774 valid date-withheld west readings under permanent east outage and two-month feedback (-0.001327 nats per withheld reading). The legacy-support tree had lower loss on the prespecified targets. Of those targets, 142 were busy and contributed +0.697 nats; 7,632 were quiet and contributed -11.010. A positive gain means the comparator accumulated more loss than the A-support tree. [Preregistered scoring rule](OUTCOMES_PROTOCOL.md)

A target was busy at 25 or more westbound pedestrian passages in a local hour. The date hash withheld west for all policies on the same days. East stayed hidden from the primary learner across the scored window. Under natural telemetry, valid east readings reached the learner at the usual delay and west remained held out on the same dates. All original forecasts enter these comparisons, including months with no new branch. [Site, raw fields, missingness and timing](source/README.md) · [Monthly source and release counts](availability.csv)

## Held-out west readings

| East feedback | Clock | Comparator | Valid withheld | Withheld gain, nats | Nats/reading | Busy gain | Quiet gain | All-valid west gain | Full audit-date gain range |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| permanent | delayed | legacy | 7774 | -10.313 | -0.001327 | +0.70 | -11.01 | -42.41 | [-10.3, -10.3] |
| permanent | delayed | root | 7774 | -43.540 | -0.005601 | +17.94 | -61.48 | -139.87 | [-43.5, -43.5] |
| permanent | delayed | bank | 7774 | -71.444 | -0.009190 | +19.47 | -90.91 | -157.67 | [-301.6, -71.3] |
| permanent | prompt | legacy | 7774 | +3.054 | +0.000393 | -10.27 | +13.32 | +39.43 | [2.9, 150.4] |
| permanent | prompt | root | 7774 | +8.609 | +0.001107 | -0.82 | +9.43 | +40.55 | [8.4, 155.9] |
| permanent | prompt | bank | 7774 | -14.520 | -0.001868 | -27.69 | +13.17 | -4.90 | [-494.0, 21.2] |
| natural | delayed | legacy | 7774 | +0.000 | +0.000000 | +0.00 | +0.00 | +0.00 | [0.0, 0.0] |
| natural | delayed | root | 7774 | -43.540 | -0.005601 | +17.94 | -61.48 | -139.87 | [-43.5, -43.5] |
| natural | delayed | bank | 7774 | -71.444 | -0.009190 | +19.47 | -90.91 | -157.67 | [-301.6, -71.3] |
| natural | prompt | legacy | 7774 | +0.000 | +0.000000 | +0.00 | +0.00 | +0.00 | [0.0, 0.0] |
| natural | prompt | root | 7774 | +8.609 | +0.001107 | -0.82 | +9.43 | +40.55 | [8.4, 155.9] |
| natural | prompt | bank | 7774 | -14.520 | -0.001868 | -27.69 | +13.17 | -4.90 | [-494.0, 21.2] |

The observed gain uses every valid withheld west reading whether or not east was measured. The last column extends that comparison to every audit-date hour, setting each naturally unknown west reading to the admissible label that minimizes or maximizes the shared gain. Reported zeros are quiet readings. An unknown west reading contributes no observed loss. [Every within- and across-scenario west contrast by class, month and year](west_gains.csv)

Under delayed feedback the A-support tree’s gain against the root was -43.540 nats, and its gain against the stump bank was -71.444. Under prompt feedback its gain against legacy was +3.054, comprising +13.320 on quiet readings and -10.265 on busy readings. The two clocks use the same withheld outcomes and different release histories.

| Year | Intended hours | Valid west | Missing west | West recorded zero | West busy | Valid east | East recorded zero | Complete pairs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2018 | 8758 | 8758 | 0 | 2986 | 354 | 8758 | 5644 | 8758 |
| 2019 | 8758 | 8758 | 0 | 5441 | 62 | 8758 | 5435 | 8758 |
| 2020 | 8782 | 8782 | 0 | 6721 | 148 | 8782 | 6592 | 8782 |
| 2021 | 8758 | 5087 | 3671 | 5087 | 0 | 5087 | 5087 | 5087 |

A direct zero remains an observed quiet hour; a missing count has neither class. Calendar updates used valid released west readings, even without east. The joint model estimated east conditional on west from released complete pairs and lifted each native west forecast back to four probabilities. Within each scenario, changing only west therefore gives the same joint and Bernoulli gain on a complete state. The numerical scorer checked this identity on all four states for every original forecast comparison. [All class and period counts](coverage.csv)

Every one of the 5,087 settled west readings in 2021 was a recorded zero. The source audit found a 5,831-hour run of zeros on both meters from December 2020 through July 2021, followed by five months without valid pedestrian readings. The archive cannot distinguish true absence of passage from instrument behavior. [Recorded zero runs and gaps](source/README.md)

| Year | Hours | Audit hours | Valid west | Missing west | Busy | Quiet | Held-out gain nats | West Δ hits | Full west Δ | Exclusive Δ hits | Full exclusive Δ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2018 | 8758 | 2208 | 2208 | 0 | 90 | 2118 | -3.74 | +1 | [1, 1] | -3 | [-3, -3] |
| 2019 | 8758 | 2256 | 2256 | 0 | 12 | 2244 | -1.80 | +0 | [0, 0] | +0 | [0, 0] |
| 2020 | 8782 | 2231 | 2231 | 0 | 40 | 2191 | -1.31 | +0 | [0, 0] | +0 | [0, 0] |
| 2021 | 8758 | 1966 | 1079 | 887 | 0 | 1079 | -3.47 | +0 | [0, 0] | +0 | [0, 0] |

**Positive months under the primary clock.** 2018-10 (+1.03), 2019-04 (+0.10), 2019-05 (+0.32), 2021-02 (+0.36).

**Negative months under the primary clock.** 2018-09 (-3.00), 2018-11 (-0.50), 2018-12 (-1.26), 2019-03 (-0.93), 2019-06 (-0.26), 2019-07 (-0.16), 2019-08 (-0.40), 2019-09 (-0.26), 2019-10 (-0.12), 2019-11 (-0.05), 2019-12 (-0.06), 2020-01 (-0.04), 2020-02 (-0.03), 2020-03 (-0.06), 2020-04 (-0.23), 2020-05 (-0.15), 2020-06 (-0.19), 2020-07 (-0.27), 2020-08 (-0.33), 2021-01 (-0.49), 2021-03 (-0.71), 2021-04 (-0.17), 2021-05 (-2.22), 2021-06 (-0.23).

Months without a valid audit reading: 2021-08, 2021-09, 2021-10, 2021-11, 2021-12. [All 48 monthly denominators, including absent and single-class samples](west_scores.csv)

## All twelve paths

| Policy | Permanent delayed audit loss | Permanent prompt | Natural delayed | Natural prompt | Permanent delayed all-west loss | Complete joint loss | West hits | Exclusive hits |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a_support | 603.84 | 523.58 | 603.84 | 523.58 | 2,356.57 | 4,014.25 | 306 | 191 |
| legacy | 593.53 | 526.64 | 603.84 | 523.58 | 2,314.16 | 3,971.84 | 305 | 194 |
| root | 560.30 | 532.19 | 560.30 | 532.19 | 2,216.70 | 3,874.39 | 305 | 196 |
| bank | 532.40 | 509.07 | 532.40 | 509.07 | 2,198.90 | 3,856.58 | 292 | 183 |
| immediate | 540.35 | 498.71 | 540.35 | 498.71 | 2,199.11 | 3,856.80 | 305 | 194 |
| warm_root | 1,023.61 | 1,009.98 | 1,023.61 | 1,009.98 | 4,096.35 | 5,754.04 | 305 | 191 |
| warm_tree | 1,051.17 | 990.36 | 1,051.17 | 990.36 | 4,240.32 | 5,898.00 | 305 | 195 |
| topology | 614.70 | 527.10 | 614.70 | 527.10 | 2,416.34 | 4,074.03 | 298 | 191 |
| base | 635.02 | 628.48 | 635.02 | 628.48 | 2,566.65 | 4,224.34 | 305 | 193 |
| pooled | 626.72 | 623.64 | 626.72 | 623.64 | 2,578.74 | 4,236.43 | 313 | 194 |
| month | 636.83 | 635.71 | 636.83 | 635.71 | 2,565.66 | 4,223.35 | 304 | 185 |
| rolling | 753.54 | 668.19 | 753.54 | 668.19 | 3,189.19 | 4,846.88 | 62 | 60 |

The last four columns all use permanent outage and delayed feedback. Absolute losses are natural-log units and lower is better. West hits use every known west reading on a selected west hour; exclusive hit subtotals use complete pairs. [All proportions and absolute losses](west_scores.csv) · [Joint score bounds](joint_scores.csv) · [Every plan’s observed and feasible coverage](shift_coverage.csv)

**Permanent, delayed release.** The lowest measured audit loss was 532.40 nats for `bank`. A-support and legacy differed by +1 observed west hits (full range [1, 1]) and -3 observed exclusive hits (full range [-3, -3]). They chose 124 different hours per westbound plan; the exclusive plans reversed 52 directions on shared hours. The joint log-score gain on 31,385 complete hours was -42.41 nats, with full bounds [-42.41, -42.41].

**Permanent, prompt release.** The lowest measured audit loss was 498.71 nats for `immediate`. A-support and legacy differed by +0 observed west hits (full range [0, 0]) and +4 observed exclusive hits (full range [4, 4]). They chose 3 different hours per westbound plan; the exclusive plans reversed 124 directions on shared hours. The joint log-score gain on 31,385 complete hours was +39.43 nats, with full bounds [38.63, 650.13].

**Natural, delayed release.** The lowest measured audit loss was 532.40 nats for `bank`. A-support and legacy differed by +0 observed west hits (full range [0, 0]) and +0 observed exclusive hits (full range [0, 0]). They chose 0 different hours per westbound plan; the exclusive plans reversed 0 directions on shared hours. The joint log-score gain on 31,385 complete hours was +0.00 nats, with full bounds [0.00, 0.00].

**Natural, prompt release.** The lowest measured audit loss was 498.71 nats for `immediate`. A-support and legacy differed by +0 observed west hits (full range [0, 0]) and +0 observed exclusive hits (full range [0, 0]). They chose 0 different hours per westbound plan; the exclusive plans reversed 0 directions on shared hours. The joint log-score gain on 31,385 complete hours was +0.00 nats, with full bounds [0.00, 0.00].

Each plan selected floor(H/10) assignments within a month. Because both paths used the same feasible state on every hour, shared slots cancel under all possible completions. Their observed totals can depend on different subsets of known outcomes. [All per-hour assignments](schedule.csv.gz) · [Full membership and disagreements](shift_choices.csv.gz) · [Paired action gains](shift_gains.csv) · [Hour and direction changes](schedule_attribution.csv) · [Primary bound witnesses](bounds_witness.csv.gz)

## What access to east changed

**Delayed feedback.** Bit-identical native west forecasts under the two east scenarios: a_support, root, bank, immediate, warm_root, warm_tree, topology, base, pooled, month, rolling.

**Prompt feedback.** Bit-identical native west forecasts under the two east scenarios: a_support, root, bank, immediate, warm_root, warm_tree, topology, base, pooled, month, rolling.

| Same policy | Permanent versus natural west gain, delayed | Prompt | West Δ hits, delayed | Prompt | Changed west forecasts, delayed | Prompt |
| --- | --- | --- | --- | --- | --- | --- |
| a_support | +0.00 | +0.00 | +0 | +0 | 0 | 0 |
| legacy | +10.31 | -3.05 | -1 | +0 | 12164 | 12387 |
| root | +0.00 | +0.00 | +0 | +0 | 0 | 0 |
| bank | +0.00 | +0.00 | +0 | +0 | 0 | 0 |
| immediate | +0.00 | +0.00 | +0 | +0 | 0 | 0 |
| warm_root | +0.00 | +0.00 | +0 | +0 | 0 | 0 |
| warm_tree | +0.00 | +0.00 | +0 | +0 | 0 | 0 |
| topology | +0.00 | +0.00 | +0 | +0 | 0 | 0 |
| base | +0.00 | +0.00 | +0 | +0 | 0 | 0 |
| pooled | +0.00 | +0.00 | +0 | +0 | 0 | 0 |
| month | +0.00 | +0.00 | +0 | +0 | 0 | 0 |
| rolling | +0.00 | +0.00 | +0 | +0 | 0 | 0 |

Natural-minus-permanent loss is positive when the permanently masked path forecast the common withheld west readings better. A changed forecast here means its native west probability differed by more than 10⁻¹². The two paths share the west mask throughout. [All telemetry contrasts, including naturally unknown targets](west_gains.csv)

## Branch service and cost

Both growing policies use the same west loss, same warm root, same four-release search window, and the same confirmation gate. A-support permits a split if each child has an observed west target; legacy requires a complete, discordant west/east pair in each child. A-root can update the overall west rate without opening a branch. The fixed bank reweights its prespecified stump functions from the last four released blocks; the baseline calendars also update whenever valid west observations arrive.

| East | Clock | Policy | Reviews | Installed splits | Refits | Merges | Months serving distinct leaf offsets | Terminal upper crossings | Terminal censors | A-supported split sites failing legacy test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| permanent | delayed | a_support | 14 | 4 | 1 | 4 | 31 | 0 | 0 | 570 |
| permanent | delayed | legacy | 12 | 1 | 6 | 1 | 8 | 0 | 0 | 808 |
| permanent | delayed | root | 11 | 0 | 7 | 0 | 0 | 0 | 0 | 0 |
| permanent | prompt | a_support | 21 | 3 | 1 | 2 | 47 | 0 | 0 | 411 |
| permanent | prompt | legacy | 18 | 2 | 6 | 2 | 11 | 0 | 0 | 925 |
| permanent | prompt | root | 16 | 0 | 10 | 0 | 0 | 0 | 0 | 0 |
| natural | delayed | a_support | 14 | 4 | 1 | 4 | 31 | 0 | 0 | 459 |
| natural | delayed | legacy | 14 | 4 | 1 | 4 | 31 | 0 | 0 | 459 |
| natural | delayed | root | 11 | 0 | 7 | 0 | 0 | 0 | 0 | 0 |
| natural | prompt | a_support | 21 | 3 | 1 | 2 | 47 | 0 | 0 | 327 |
| natural | prompt | legacy | 21 | 3 | 1 | 2 | 47 | 0 | 0 | 327 |
| natural | prompt | root | 16 | 0 | 10 | 0 | 0 | 0 | 0 | 0 |

A newly suggested split counts as an installation only when it receives later service. The matched-parent audit compares the split with a separately fitted unsplit parent on its actual confirmation releases and first subsequent issued panel using the released west labels. The public primary uses the separately withheld west labels. [Full review decisions](review_service.csv) · [Split versus fitted parent](split_parent.csv) · [All enumerated support](fit_support.csv)

| Permanent outage clock | Split nominated | First served | Also legacy-eligible at nomination | History gain vs fitted parent | Confirmation gain vs parent | First-service gain vs parent |
| --- | --- | --- | --- | --- | --- | --- |
| delayed | 2018-01 | 2018-05 | True | +8.482 | +2.896 | +4.530 |
| delayed | 2018-07 | 2018-09 | False | +3.956 | +4.775 | -7.720 |
| delayed | 2019-01 | 2019-04 | False | +6.859 | -1.761 | -1.213 |
| delayed | 2020-11 | 2021-01 | False | +10.465 | -0.324 | -0.241 |
| prompt | 2018-01 | 2018-02 | True | +3.718 | +0.606 | +0.414 |
| prompt | 2018-02 | 2018-03 | True | +2.871 | +0.007 | +2.271 |
| prompt | 2018-12 | 2019-02 | False | +6.530 | -2.062 | -0.842 |

[Review decisions, first effective dates, unserved proposals and split versus unsplit-parent gains](MECHANISM.md) · [All prospective releases](stage_service.csv) · [Branch service](state_runs.csv) · [Split/parent comparisons](split_parent.csv)

| Permanent delayed policy | First scored issue ms | Issue µs/hour | Release µs/hour | Numeric peak sum MiB | Traced peak MiB | Candidates | Ineligible splits |
| --- | --- | --- | --- | --- | --- | --- | --- |
| a_support | 23.98 | 1.891 | 0.233 | 2.344 | 24.673 | 73,366 | 183 |
| legacy | 12.79 | 1.546 | 0.227 | 2.344 | 24.673 | 4,308 | 896 |
| root | 12.13 | 1.415 | 0.192 | 2.344 | 24.675 | 396 | 0 |
| bank | 0.42 | 0.612 | 0.487 | 0.278 | 2.328 | 0 | 0 |
| immediate | 12.90 | 2.082 | 0.175 | 2.344 | 24.674 | 106,541 | 567 |
| warm_root | 10.86 | 0.589 | 0.156 | 2.344 | 24.675 | 0 | 0 |
| warm_tree | 23.89 | 0.963 | 0.161 | 2.344 | 24.673 | 0 | 0 |
| topology | 24.94 | 1.450 | 0.217 | 2.344 | 24.673 | 615 | 0 |
| base | 0.08 | 0.112 | 0.069 | 0.018 | 0.189 | 0 | 0 |
| pooled | 0.07 | 0.104 | 0.064 | 0.014 | 0.186 | 0 | 0 |
| month | 0.09 | 0.113 | 0.062 | 0.027 | 0.197 | 0 | 0 |
| rolling | 0.07 | 0.108 | 0.066 | 0.012 | 0.183 | 0 | 0 |

Three standalone replays compare each native calendar-plus-model forecast with its original issued digest. The first scored issue includes commissioning. Release includes terminal settlement. Separate maxima for numeric calendar and head state give an upper bound on simultaneous memory. The Python-visible allocation peak comes from a separate traced replay. Search and bank counts capture the grouped work and equivalent candidate or expert rows. The independent schedule timing charges the common cardinal hashes separately. [All policies, clocks, native costs and commissioning work](costs.csv) · [Schedule pricing](schedule_costs.csv) · [Original replay costs](standalone_costs.json)

Rebuild from the repository root after the original forecast, assessment, service and pricing receipts are present.

```sh
python3 -B research/growth_coordination_20261120/round_21/evaluation/make_report.py
```

[Forecasts including exact native west probabilities](panels.csv.gz) · [Original execution](execution_receipt.json) · [All numerical outcomes](results.json)
