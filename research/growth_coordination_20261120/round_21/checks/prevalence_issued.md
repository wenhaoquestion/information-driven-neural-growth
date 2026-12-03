# Did the A-support tree change the expected number of busy hours or distinguish different hours?

On the registered subgroup simulation with the second meter permanently unavailable, **237.33 of the 242.91 nats gained per seed** over the legacy-support tree remained after matching the predicted number of busy hours in each panel. At the Mountains to Sound counter, the delayed A-support tree **lost 10.31 nats** relative to legacy on withheld west readings. A change in the predicted monthly total accounted for 6.66 nats of that loss and differences across hours accounted for 3.65. Gains below are comparator loss minus A-support tree loss. Positive favors the A-support tree. [Registered comparison](prevalence_protocol.md)

## Public original west-meter forecasts, 2018–21

On the permanent-outage delayed path, the A-support and legacy trees selected 3,366 of the same 3,490 west observation hours. Across 48 months they predicted 1,138.55 versus 1,105.34 busy hours over all 35,056 intended hours. The A-support tree gained 0.70 nats on the 142 known withheld busy readings and lost 11.01 on the 7,632 known withheld quiet readings. Of the 8,661 intended hours on withheld dates, 887 lacked a usable west label. The score on all 31,385 known readings includes the withheld cohort. Under prompt release, only three of 3,490 selections differed from legacy and the score gain was +3.05 nats, of which +4.53 came from changing the total and −1.47 from the residual. Under natural feedback, the two support rules issued identical probabilities on both clocks.

The fixed bank, root and quarter-base comparisons had identical values under permanent and natural feedback for each clock. Each row gives the two-order mean of the components. “Common” counts the overlap of the original west-busy schedules over 48 months, at the original probability precision and tie order.

| Feedback | Release | Comparator | Withheld gain | From total | Across hours | All known gain | From total | Across hours | Common / 3,490 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Permanent | Delayed | Legacy support | -10.31 | -6.66 | -3.65 | -42.41 | -28.77 | -13.64 | 3,366 |
| Both | Delayed | Refittable root | -43.54 | -36.02 | -7.52 | -139.87 | -121.11 | -18.75 | 3,366 |
| Both | Delayed | Quarter base | +31.18 | +40.53 | -9.34 | +210.08 | +229.38 | -19.30 | 3,366 |
| Both | Delayed | Fixed stump bank | -71.44 | -60.74 | -10.70 | -157.67 | -148.79 | -8.88 | 3,267 |
| Permanent | Prompt | Legacy support | +3.05 | +4.53 | -1.47 | +39.43 | +44.63 | -5.20 | 3,487 |
| Both | Prompt | Refittable root | +8.61 | +3.74 | +4.87 | +40.55 | +36.58 | +3.97 | 3,371 |
| Both | Prompt | Quarter base | +104.90 | +99.44 | +5.46 | +428.39 | +423.26 | +5.13 | 3,371 |
| Both | Prompt | Fixed stump bank | -14.52 | -18.46 | +3.94 | -4.90 | -25.03 | +20.13 | 3,290 |
| Natural | Delayed | Legacy support | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | 3,490 |
| Natural | Prompt | Legacy support | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | 3,490 |

For the delayed permanent-outage primary, matching legacy's total to the tree's first gave −6.80 nats from changing the total, followed by −3.51 from differences across hours. Matching the tree to the legacy total first gave −3.79 across hours, followed by −6.53 from the total. The paths give the same original score difference. The monthly ledger includes both orders, their busy and quiet contributions, original expected totals, offsets and counts. For example, the September 2018 loss of 3.00 nats came from six busy and 186 quiet measured withheld hours. In May 2021 the loss was 2.22 nats on 192 quiet hours and zero busy hours. [All public month and class contributions](prevalence_issued.public.issues.csv.gz) · [Public totals](prevalence_issued.public.json)

## Controlled subgroup change, permanent second-meter outage

Each of the 24 seeds contributed 192 scored panels and 1,152 selected hours per clock. Across seeds the held-out cohort included 38,751 busy and 34,852 quiet readings. Under delayed release the mean gains against legacy were +124.46 nats on busy and +118.45 on quiet. The symmetric total contribution was +5.58 nats [2.88, 8.27] and the residual across hours was +237.33 [229.60, 245.06]. Brackets are paired seed means ±1.96 standard errors. Matching totals first gave +4.71 from the total and +238.19 from the residual. Reversing the order gave +236.47 from the residual and +6.44 from the total. The known generating probabilities yield a similar decomposition on the exact same held-out hours.

| Release | Comparator | Realized gain | From total | Across hours | Expected gain | From total | Across hours | Mean common / 1,152 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Delayed | Legacy support | +242.91 | +5.58 | +237.33 | +243.74 | +3.52 | +240.22 | 594.79 |
| Delayed | Refittable root | +242.43 | +5.33 | +237.10 | +244.10 | +4.02 | +240.08 | 592.50 |
| Delayed | Common base | +239.15 | +1.71 | +237.44 | +241.20 | +0.76 | +240.44 | 592.50 |
| Delayed | Fixed stump bank | -8.62 | +2.74 | -11.36 | -7.74 | +3.24 | -10.98 | 686.46 |
| Prompt | Legacy support | +224.30 | +3.66 | +220.64 | +226.82 | +3.23 | +223.58 | 581.79 |
| Prompt | Refittable root | +224.53 | +3.99 | +220.53 | +226.85 | +3.57 | +223.28 | 579.08 |
| Prompt | Common base | +221.43 | +0.53 | +220.90 | +224.35 | +0.69 | +223.66 | 579.08 |
| Prompt | Fixed stump bank | -26.50 | +2.67 | -29.17 | -26.22 | +3.10 | -29.32 | 684.12 |

The bank comparison reverses the result. The A-support tree's delayed totals contributed +2.74 nats against the bank, while the matched-total residual cost 11.36. On all 12,288 known hours per seed, delayed realized gains against legacy were +993.98 nats (+17.89 from totals and +976.08 across hours). Against the bank they were −29.48 (+15.30 and −44.78). Results for all-known realized and expected loss, individual seeds, both paths and each class appear in the numerical tables. [Controlled summaries and intervals](prevalence_issued.controlled.json) · [Issue-level data](prevalence_issued.controlled.issues.csv.gz)

## What the decomposition measures

For each issue the comparator's log odds are shifted by one constant until its predicted A-busy count matches the tree's count. Separately, the tree is shifted to the comparator's count. Both matches use every intended hour, including those later unmeasured. The evaluation then scores the original forecasts and both shifted forecasts on identical rows. Under the first ordering, changing the comparator's total is the first step. Under the second, moving from the total-matched tree to the original tree is the last step. Their average defines the reported total contribution. Subtraction from the original gain gives the residual, so the two contributions always add to that gain.

A uniform log-odds shift preserves ranking. The recorded overlaps use original probabilities and the original timestamp or synthetic hour tie keys. A matched-total residual can still reflect confidence changes at the same ranks. It can also reflect a different mean on the withheld subset, since only the full issue's mean is constrained. Neither component alone establishes improved identification of busy hours. These calculations reuse both forecasts as issued and fit no policy. [Lead solver and numerical fixture](prevalence.py) · [Historical all-quiet precursor](prevalence_r20.md)

## Verification and cost

The adapter matched 960 public issue/arm digests and checked original gains, busy and quiet counts and gains, and west-schedule overlap against the official results on all 768 month/clock/scenario/comparator rows. On the controlled archive it verified the manifest digests of the five used arrays per seed and independently checked the release mask. All 192 seed/clock/comparator realized and expected score summaries matched the published score tables, and all 36,864 per-issue schedule overlaps matched the original six-slot assignments.

The public comparison required 1,536 potential shifts, of which 1,216 needed bisection. The controlled comparison required 73,728, of which 66,664 needed bisection. Each nontrivial shift used the registered helper's 64 iterations. The maximum absolute difference between a matched and target predicted count was 2.85 × 10⁻¹⁴ public and 1.43 × 10⁻¹⁴ controlled. On these archival runs the adapter took about 6 s public and 53 s controlled, including archive reading, scoring and writing issue-level records, before the separate checks against the official output tables. From the repository root run `.venv/bin/python -B research/growth_coordination_20261120/round_21/checks/prevalence_issued.py public` and repeat with `controlled`. [Adapter](prevalence_issued.py) · [Official public outcomes](../evaluation/results.json) · [Controlled score export](../prototype/results/seed_scores.csv)
