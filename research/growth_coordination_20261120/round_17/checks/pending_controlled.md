# What did reranking change while a fitted nominee awaited confirmation?

On the weak law with delayed release, issuing the immediate fitted model instead of the frozen nominee would have **added 3.04 nats per seed** on subsequent shadow panels. The paired 95% interval was −9.98 to +16.06. On the same panels, the actually served H8 incumbent had lower loss than either alternative, by 83.96 nats against immediate and 80.92 against the frozen nominee. The incumbent also had the lowest mean observed loss of the three forecasts in each of the other nine law–clock comparisons. [Preregistered diagnostic](pending_forecasts_protocol.md) · [All seed-level results](pending_controlled.json)

## Three forecasts on the same cases

The table includes every second or later shadow that H8 actually issued, including shadows later discarded. Differences are mean summed natural-log loss per seed over those issues. An immediate-minus-nominee difference above zero favors the frozen nominee. Expected differences use the known generating probabilities on the same cases. The interval is the observed mean ±1.96 paired seed standard errors across all 24 seeds. Every case settled, so each sharp missing-label interval is exactly its observed difference.

| Law | Delay | Selected cases | Immediate − nominee [95%] | Expected immediate − nominee | Immediate − incumbent | Nominee − incumbent |
|---|---:|---:|---:|---:|---:|---:|
| Weak | 2 | 214,016 | +3.04 [−9.98, +16.06] | +8.50 | +83.96 | +80.92 |
| Weak | 1 | 203,520 | +24.95 [+12.17, +37.73] | +16.81 | +76.01 | +51.06 |
| Medium | 2 | 224,576 | +31.54 [+23.30, +39.79] | +28.82 | +70.60 | +39.05 |
| Medium | 1 | 236,864 | +46.31 [+34.16, +58.46] | +41.54 | +73.32 | +27.01 |
| Strong | 2 | 201,856 | −9.51 [−17.93, −1.10] | −10.86 | +8.32 | +17.83 |
| Strong | 1 | 215,424 | −7.50 [−14.21, −0.79] | −5.10 | +12.09 | +19.59 |
| Pulse | 2 | 215,680 | −9.32 [−18.70, +0.06] | −6.13 | +18.85 | +28.17 |
| Pulse | 1 | 206,592 | −2.62 [−12.35, +7.11] | −3.97 | +13.24 | +15.86 |
| Stationary | 2 | 215,552 | −8.35 [−17.66, +0.97] | +1.52 | +62.36 | +70.70 |
| Stationary | 1 | 203,776 | −2.77 [−12.21, +6.67] | +0.90 | +39.90 | +42.67 |

Immediate reranking improved the nominee's observed and expected forecasts on the strong law at both delays. On the medium law it worsened both. On stationary data the observed difference favored immediate while the conditional expected difference favored the frozen nominee. The diagnostic conditions on the H8 path emitting a subsequent shadow. All three forecasts were available on each selected issue, but the incumbent alone was served by H8. [Known and expected totals for each comparator](pending_controlled.json)

## Which panels were pending?

Each row accounts for all 4,608 scored panels across 24 seeds. “Cap wait” means the review had already issued eight shadows and was still awaiting a release. “No nominee” means a search was available but did not open a review. In the last column the two numbers are immediate-minus-nominee nats per seed, on subsequently used and subsequently discarded shadows. Their sum gives the primary contrast above. The prompt clock has no discarded-panel exposure.

| Law | Delay | Opening | Subsequent used | Subsequent discarded | Cap wait | No nominee | Used / discarded nats |
|---|---:|---:|---:|---:|---:|---:|---:|
| Weak | 2 | 1,183 | 2,263 | 1,081 | 81 | 0 | +1.54 / +1.50 |
| Weak | 1 | 1,428 | 3,180 | 0 | 0 | 0 | +24.95 / — |
| Medium | 2 | 766 | 3,097 | 412 | 333 | 0 | +38.04 / −6.50 |
| Medium | 1 | 907 | 3,701 | 0 | 0 | 0 | +46.31 / — |
| Strong | 2 | 642 | 2,860 | 294 | 329 | 483 | −4.01 / −5.50 |
| Strong | 1 | 735 | 3,366 | 0 | 0 | 507 | −7.50 / — |
| Pulse | 2 | 1,154 | 2,318 | 1,052 | 84 | 0 | −5.83 / −3.49 |
| Pulse | 1 | 1,380 | 3,228 | 0 | 0 | 0 | −2.62 / — |
| Stationary | 2 | 1,174 | 2,276 | 1,092 | 66 | 0 | −0.62 / −7.73 |
| Stationary | 1 | 1,424 | 3,184 | 0 | 0 | 0 | −2.77 / — |

Each panel contains 64 cases. Exact immediate–nominee prediction equality occurred on 4 delayed and 10 prompt medium panels, and on 324 delayed and 441 prompt strong panels. All 64 cases matched on those panels. Exact immediate–incumbent equality occurred on 608 delayed and 546 prompt strong panels. Outside those cases the respective probabilities differed. The nominee and incumbent differed on every selected case. Absolute losses, counts of matches within $10^{-12}$, and the three paired comparisons for both used and discarded shadows appear per seed in the JSON. [Numerical ledger](pending_controlled.json)

## Cost and verification

Immediate fitting reranked on all **192 scored issues per seed**, fitting 42,240 triple amplitudes. On the delayed weak law, H8 searched 49.29 times per seed on average and fitted 10,844 amplitudes. Native scored issue and release time averaged **771.7 and 8.8 ms** per seed for immediate, and **189.8 and 9.1 ms** for fitted H8. These are measurements of the whole operational paths in the original study. The immediate model incurred that search cost even on months excluded from the pending-only diagnostic. The archived issue timer includes first-cut commissioning. Terminal release timing is separate. [Native resource accounting](../prototype/costs.md) · [Per-law and per-seed operation counts and timings](pending_controlled.json)

The scorer verifies the five original case archives and corresponding event ledgers against the completed manifest. It locates each subsequent shadow by review origin and one-based stage, checks the archived shadow-incumbent probabilities against the served H8 probabilities, and reconciles used stage losses with the authoritative release receipts. For discarded stages it scores the preserved forecasts on their original labels. Every scoped clock, law and seed was retained. The analysis changes no nominees, review decisions or served model states. Reproduce with the project virtual environment's Python and `pending_controlled.py`. [Scorer](pending_controlled.py) · [Original controlled ledger](../prototype/results/controlled.json)
