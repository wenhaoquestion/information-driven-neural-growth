# What persists when the two trees never change again?

**Later learning did not increase the average guarded advantage over its frozen counterpart on either delayed primary prefix order.** On G prefixes the actual later gain was +13.93 nats per seed, compared with +49.14 if both choices were frozen. Their paired difference was −35.21 [−72.92, +2.50]. On U prefixes the actual gain was +14.76 versus +17.57 frozen, a difference of −2.81 [−28.36, +22.74]. Both intervals include zero. The generating-law differences were −32.50 and −4.59, respectively. [Joined switch estimates and paired uncertainty](frozen_persistence_controlled.join.json)

The arm initially taking G improved over its own frozen tree by 226.94 later nats per seed on G prefixes. The arm initially taking U improved by 262.15. Their difference gives −35.21. On U prefixes those gains were 252.73 and 255.54. Within each comparison the arms share the same rule after the initial decision, and the same target readings recur in multiple switch suffixes. These individual adaptation gains are sums over those visits. They cannot be read as gains of an entire deployment.

| Original prefix, delayed main law | Initial three, actual / frozen | Later, actual / frozen | Later difference, quiet / busy | Later difference per original held-out reading | Positive / tied / negative seeds for later difference |
|---|---:|---:|---:|---:|---:|
| G | +0.32 / +0.55 | +13.93 / +49.14 | −47.57 / +12.36 | −0.01149 | 8 / 0 / 16 |
| U | −0.51 / −0.65 | +14.76 / +17.57 | −43.64 / +40.83 | −0.00092 | 11 / 0 / 13 |

In the G-prefix decisions where G chose the refitted parent, the later advantage fell from +48.90 frozen to +11.94 actual. Decisions where G retained the incumbent went from +0.24 to +2.00. On U prefixes the parent substitutions went from +31.67 to +14.45, while retaining the incumbent went from −14.10 to +0.32. Retaining the incumbent and subsequently learning therefore recovered part of the loss that a permanent rejection would have produced on U prefixes. [Results by chosen role](frozen_persistence_controlled.join.json)

## Frozen forecasts on the published Round 22 streams

On the delayed common-shift-then-subgroup simulation, the frozen guarded choice gained **49.14 nats per seed** over the frozen unguarded choice after the first three issues on G prefixes [13.64, 84.65]. On U prefixes it gained **17.57 nats** [−6.91, 42.06]. Generating-law expectations for those later gains were +46.92 and +19.51. The first three issues alone gave +0.55 and −0.65 nats. A substantial later contribution was therefore possible from the originally selected trees continuing to predict, before crediting any subsequent learning. Each estimate averages all 24 seeds in its original stratum. Intervals use 1.96 sample standard errors. [Registered comparison](frozen_persistence_protocol.md) · [Frozen results by seed and outcome class](frozen_persistence_controlled.json)

| Original law and feedback delay | Original prefix | Changed closures | First three, frozen gain | Later, frozen gain | Later, expected frozen gain | Seeds with no changed closure |
|---|---|---:|---:|---:|---:|---:|
| Common then subgroup, 2 | G | 57 | +0.55 | +49.14 | +46.92 | 0 |
| Common then subgroup, 2 | U | 50 | −0.65 | +17.57 | +19.51 | 0 |
| Common then subgroup, 1 | G | 64 | +0.52 | +13.44 | +10.74 | 0 |
| Common then subgroup, 1 | U | 59 | −0.10 | +12.62 | +12.67 | 0 |
| Persistent subgroup, 2 | G | 27 | +0.29 | +11.69 | +7.69 | 7 |
| Persistent subgroup, 2 | U | 21 | +0.28 | +6.31 | +2.81 | 7 |
| Stationary, 2 | G | 19 | +0.29 | +9.97 | +8.17 | 12 |
| Stationary, 2 | U | 19 | +0.28 | +9.47 | +8.00 | 12 |

Under delayed common-then-subgroup drift, 48 G-prefix decisions substituted the refitted parent P for the proposed split T and nine retained the incumbent I. Their later frozen gains averaged +48.90 and +0.24 nats per seed, respectively. For U prefixes, 38 substitutions of P contributed +31.67, and 12 retentions of I contributed −14.10. Quiet and busy observations contributed +47.17 and +1.98 on G prefixes, and +43.54 and −25.97 on U prefixes. These sums are conditional on the original reached nominations. [Per-switch probabilities' original commitments and future loss components](frozen_persistence_controlled.issues.jsonl.gz)

## Frozen comparators and exposure

Each split closure supplies I, its historical unsplit parent P and split T. Both rules share the same review evidence. At every ordinary closure with different selections, the scorer takes the entire chosen tree for each rule and recomputes its original leaf offsets on each future target's features and unmodified base probability. Block j becomes effective at j plus its feedback delay. All three direct probabilities at the first affected issue must match the original sparse arrays bit-for-bit, and the actual selected role must also reproduce the native forecast commitment. Terminal decisions have no future service. Scoring uses permanently held-out A rows, summing Bernoulli losses separately for quiet and busy outcomes. Expected loss replaces the realized A with its generating probability on the identical held-out row. [Frozen scoring code](frozen_persistence_controlled.py) · [Original Round 22 case manifest](../../round_22/prototype/results/controlled.json)

The delayed main stratum has 73,573 original held-out readings. Its G-prefix frozen suffixes visit 2,777 withheld readings in the first three issues and 124,034 later, while U-prefix suffixes visit 2,376 and 109,681. Each order reaches 60,225 distinct withheld readings. The later frozen gains correspond to 0.01603 and 0.00573 nats per original held-out reading, respectively. Overlap gives the same reading a separate contribution for each change that still has a live frozen comparator. Only actual switch effects telescope across a prefix order. This calculation forecasts the two original selected functions forward and performs zero fits.

## Other schedules and laws

Each entry is a later mean in nats per seed, after the first three future issues. The difference is the gain from adaptation on the G-decision arm minus the corresponding gain on the U-decision arm.

| Cohort | Prefix | Actual gain | Frozen gain | Difference [paired interval] | Generating-law expected difference |
|---|---|---:|---:|---:|---:|
| Common then subgroup, prompt | G | +12.22 | +13.44 | −1.21 [−29.24, +26.81] | +2.39 |
| Common then subgroup, prompt | U | +12.79 | +12.62 | +0.17 [−29.62, +29.96] | +0.91 |
| Persistent subgroup, delayed | G | +12.47 | +11.69 | +0.78 [−15.02, +16.59] | +5.08 |
| Persistent subgroup, delayed | U | +12.47 | +6.31 | +6.16 [−7.72, +20.03] | +10.08 |
| Stationary, delayed | G | +3.51 | +9.97 | −6.47 [−14.64, +1.70] | −4.54 |
| Stationary, delayed | U | +3.52 | +9.47 | −5.95 [−13.75, +1.85] | −4.31 |

### How the two actual arms were recovered

For each prefix order, the published horizon ledger gives the signed U-decision loss minus G-decision loss on each target of each changed switch. The initial hybrid has the saved native R22 U issue losses on G prefixes, and G issue losses on U prefixes. In chronological switch order, the preceding hybrid supplies one arm's four target-specific components (realized quiet/busy and expected quiet/busy). The signed published difference recovers the other arm. Its target losses then become the preceding hybrid for the next switch. This preserves later splits, refits and retirements in both arms while avoiding another execution of the learning algorithm. The separate frozen scores let each arm's improvement over its own original tree be measured at the same hours. [Join implementation and sign fixture](frozen_persistence_controlled.join.py) · [Published R23 switch ledger](../prototype/results/controlled.json)

The join verified original review times, selected I/P/T functions, full suffix lengths and held-out counts across 316 ordinary switches, 42,110 target-issue visits and 671,279 held-out hour visits. At every first effective issue, the actual and frozen loss components agreed on both arms to within 3.56 × 10⁻¹⁵ nat. One delayed stationary U-prefix terminal disagreement had zero exposure. Run `.venv/bin/python -B research/growth_coordination_20261120/round_23/checks/frozen_persistence_controlled.py`, then the adjacent `frozen_persistence_controlled.join.py`. The frozen receipt pins the three R22 case/event archives, and the join pins the published R23 switch and horizon files. Both use original seeds 92200–92223. [Per-switch three-window results](frozen_persistence_controlled.join.json)
