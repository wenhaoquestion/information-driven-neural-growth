# Can restarting split search recover a useful interaction?

The epoch detector clears a leaf's candidate statistics on a schedule while its served predictor keeps learning. It spends the leaf's error budget across these attempts and needs one candidate bank per leaf. The reset-once control clears the same statistics only when the fitted model is commissioned. The lifetime control keeps its entire history. Each detector uses the same shared-prior rule for serving probabilities. [Model and comparison](BRIEF.md) · [Implementation](prototype/epoch.py)

**Detection result.** For a fair gate, fixed base 0.5 and a lasting change to branch offsets ±1, a fresh late epoch e typically needs about 18.1 ln(e) labeled visits. Even with arbitrary onset within an epoch, delay is O(log W) with high probability after W post-cut visits, under this model and with room to grow. The all-history detector takes order W for the same signal. Address-and-epoch error spending bounds the probability of any false promotion after commissioning by 5% on the stated common-offset null. Earlier warm-up tests consume a separate budget. Signal strength and the available visit horizon both matter. [Proof and boundaries](theory/README.md)

**Forecast result on known shifts.** In 24 paired 3,072-visit simulations per condition, a persistent parity interaction appeared on deployment visit 902. With 2,048 warm-up visits, the median recurring-epoch delay was 102 visits, the reset-once median was 932, and lifetime search missed all 24 shifts by the horizon. Epochs saved 227.62 cumulative nats against lifetime and 101.82 against reset-once at this age. For an interaction lasting only 384 visits, epochs detected it on every path but cost about 0.693 nats over lifetime. Unchanged paths tied. At warm-up age 256 the persistent-shift saving over lifetime was 131.23 nats. A count-based reconstruction with a separately coded adaptive FTRL checked all 432 detector paths and window losses to 2 × 10⁻¹¹ nats. [Registered experiment](prototype/PROTOCOL.md) · [Results](prototype/results.json) · [Independent reconstruction and boundary counterexample](checks/check_shifts.py)

**Stronger fixed-structure comparator.** Each warm leaf already has side-specific likelihood weights for every candidate. The secondary fixed bank uses those predictors immediately. Give half the prior to staying with the incumbent and half to choosing a single candidate, spread uniformly over the 45 choices. Continue likelihood-weighting the candidates and updating each visited side, with no structural promotions. In each original leaf, its cumulative loss is at most ln 2 above the incumbent or ln(90) above any one of the 45 warmed candidate trajectories. The proof is the finite mixture likelihood identity on that leaf's visits. This comparator computes all 46 component forecasts per reached leaf. The hard tree can eventually learn deeper conditional partitions. [Forecaster and exact enumeration test](checks/fixed_bank.py)

| Previously studied deployment | Epoch minus frozen, cumulative nats | Fixed bank minus frozen | Fixed bank minus FTRL |
|---|---:|---:|---:|
| Washington | 0 | −2.54 | −31.03 |
| Seoul | 0 | −28.75 | −49.49 |
| I-94 | 0 | −10.53 | −4.62 |
| Beijing | 0 | −46.80 | −33.76 |

The four previously studied deployments are exploratory. Recurring epochs made 197 resets and 3,416,490 candidate-side updates, opened zero splits, and issued the frozen model's forecasts on all 75,922 observations. Their apparent improvements against the lifetime detector in Seoul and on I-94 came entirely from avoiding loss-making promotions. The fixed bank used information in the warmed search states without expanding. A separate batch marginal calculation checked its four totals to 10⁻¹¹ nats. [Full historical replay](checks/prior_deployments.json) · [Batch marginal verification](checks/bank_marginals.py)

## Jersey City deployment

The new evaluation covers 2019 commissioning and all eligible 2020 hours. The target, features, search rules and scoring contrasts were registered before accessing trip outcomes. The first source validation halted because the September 2020 archive repeated 13,451 October trip records. Before any model scoring, the team verified full-field multiset containment in the October archive and registered an amendment retaining only the copies in their proper month. The original source build remains recorded as halted. This preserves the intended count of published starts per hour and all eligible hours. The March 2020 New Jersey order provides historical context. Its causal effect cannot be isolated by this replay. [Protocol](evaluation/PROTOCOL.md) · [Source amendment](evaluation/SOURCE_AMENDMENT.md) · [Availability and coverage audit](checks/DATA_AUDIT.md)

| Jersey City, 8,782 scored hours | Cumulative loss (nats) | New splits |
|---|---:|---:|
| Fixed bank, secondary comparator | **1,660.5532** | 0 |
| Online logistic regression | 1,675.3500 | 0 |
| Frozen routing | 1,692.7368 | 0 |
| Lifetime shared-prior | 1,693.0157 | 3 |
| Reset-once shared-prior | 1,692.7368 | 0 |
| Recurring-epoch shared-prior | 1,693.4299 | 1 |

The primary difference was **+0.4142 nats for epochs versus lifetime**. Their hard components respectively cost 20.31 and 28.94 nats over freezing. Both detectors processed 395,190 candidate sides, and recurring epochs cleared 29 completed banks. The registered timing of the statewide order did not control any detector.

The lifetime model also supplies the first natural test of the previous round's multi-route result. Hard growth saved 1.1160 nats on one original leaf and cost 30.0578 on another. Local weighting saved **0.7062 nats versus global** and **0.0131 versus frozen**. A decomposition using a single independent hard/frozen weight per original leaf assigned 0.7062242 nats of savings to the two leaves making different choices. The nested gate changed the cumulative result by less than 0.000001 nats. This is a small real benefit of allowing different structural choices across the two routes, on a backbone that lost substantially when forced to commit. [Official replay](evaluation/results.json) · [Independent route decomposition](checks/jersey_routes.py)

**Decision.** Use the fixed bank as the incumbent for the next test of structural growth. It saved 14.7967 nats (0.88%) over FTRL and 32.1836 (1.90%) over frozen routing on the new deployment. It did so without changing the partition and with 16,032 bytes of bank arrays. Separate marginal-likelihood calculations agreed with its online forecasts' total losses within 10⁻¹¹ nats across all five deployments. This strengthens the benchmark for a claim about adding capacity. A direct matched comparison now asks whether newly opened branches can learn useful interactions deeper than the one-step bank can express. [All five fixed-bank comparisons](checks/bank_marginals.json) · [Next-round design](../round_04/BRIEF.md)

**Operational limitation.** On 91,708 of the 323,343 qualifying 2020 starts the ride was still underway at the close of its start hour. A source that sees rides only at completion would have assigned a different preceding-hour lag category on 45.8% of eligible lagged forecasts. The measured performance presumes timely operator departure counts. The public monthly release alone cannot supply them in real time. Simultaneous intervals for conditional expected epoch loss differences all included zero. These qualifications apply independently of the exact realized replay scores. [Source and conditional-risk audit](checks/DATA_AUDIT.md)
