# Scoring the predictions on the original streams

The delayed common-then-subgroup cohort has 24 seeds, 73,573 withheld A readings and 4,608 scored issue times per prefix order. Positive gain means U loss minus G loss. Each order assigns the same observed **14.256418 nats per seed**. The decisions whose consequences reach those hours differ between orders. [Sealed predictions](PREDICTIONS.md) · [All numerical verdicts](prediction_results.json)

| Primary mean nats per seed | First three | Later | Later minus first three, paired interval | Positive / tied / negative contrast |
|---|---:|---:|---|---:|
| Guarded prefixes, observed | +.3216 | +13.9349 | **+13.6133 [4.9896, 22.2371]** | 17 / 0 / 7 |
| Unguarded prefixes, observed | −.5057 | +14.7621 | **+15.2678 [6.2213, 24.3143]** | 17 / 0 / 7 |
| Guarded prefixes, known-law expectation | +.3422 | +14.4207 | +14.0785 [5.6590, 22.4980] | 19 / 0 / 5 |
| Unguarded prefixes, known-law expectation | −.1574 | +14.9202 | +15.0776 [6.7130, 23.4421] | 20 / 0 / 4 |

The later-greater prediction held on both orders. The near means differ by +.8272 nats on guarded minus unguarded prefixes, as predicted by the numerical inequality. Its paired interval across seeds was [−.0535, +1.7079]. The corresponding later difference is exactly the opposite on each seed. Thus the two primary mechanisms agree in direction on these data, even though the near contributions differ in sign. The original controlled paths were already known in Round 22. The switch interventions are new calculations on those same paths and do not supply a new independent test cohort. [Target-window verification](RECENT_WINDOW.md) · [Registered phase and individual horizon tables](../prototype/results/tables.md)

Both sparsity predictions held. Only 57/4,608 (1.24%) of the guarded-prefix opportunities and 50/4,608 (1.09%) of the unguarded-prefix opportunities changed the disposition. The same original arms had already exposed sparse disagreements in Round 22. Every primary seed had at least one change in each order. There were 22 and 18 strict reversals between the first-three and whole-suffix signs, respectively. The sums of the absolute whole-switch gains were 1,095.897 and 605.750 nats versus a net +342.154 in each order. This is why a change count or a share of a signed total can conceal substantial unfavorable switches. [Switch ledger](../prototype/results/controlled_switches.csv.gz)

Among the changed decisions G chose P versus I 48/9 times on its own prefixes and 38/12 on U prefixes. All 57 guarded-prefix changes and 47 of 50 unguarded-prefix changes involved at least one different later search. The lead's independent frozen-comparator check found that simply continuing the two original fork trees would give later gains of +49.14 and +17.57 nats per seed. Allowing subsequent learning reduced these to +13.93 and +14.76. Persistence can therefore explain a large later gain while later learning attenuates it in aggregate. These are matched counterfactual comparisons conditional on each prefix order. [Frozen continuation](../checks/frozen_persistence_controlled.md) · [Frozen and actual paths matched by origin](../checks/frozen_persistence_controlled.join.json)

| Other controlled cohort | Later minus first three on G prefixes | Later minus first three on U prefixes |
|---|---:|---:|
| Same law, prompt | +11.323 [4.884, 17.762] | +12.458 [6.030, 18.887] |
| Persistent subgroup, delayed | +12.160 [−.648, 24.968] | +12.159 [−.602, 24.919] |
| Stationary, delayed | +3.195 [1.193, 5.197] | +3.231 [1.344, 5.118] |

The stationary endpoint check reproduced twelve ties, twelve gains and zero losses. In the persistent subgroup control seven seeds never changed disposition under either order, and both intervals for later minus near include zero. The measured Fremont delayed endpoint was −2.760 nats on 4,775 readings, and the Thomas delayed endpoint was exactly zero on 4,125. The protocol made no directional field prediction. Both field decomposition identities use each site's own measurements, classes and calendar. [Separate field checks](FIELD.md) · [Executable controlled prediction scorer](check_predictions.py)
