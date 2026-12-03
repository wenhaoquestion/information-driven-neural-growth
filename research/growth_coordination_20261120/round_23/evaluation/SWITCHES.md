# What happened after the split decision?

At Fremont on two-month feedback, the entire held-out difference came from the decision serving May 2016. The guard installed the refitted parent and the unguarded policy installed the split. This increased the guard’s loss by 3.558 nats in the first three months. It recovered 0.798 nats over the remaining five months, leaving a loss of 2.760 nats. Forecasts differed across all eight remaining issues. Both orders gave the same attribution. The first displaced search after the initial three months occurred in September 2016. [Fremont delayed decisions](fremont/switches/delayed/switches.csv) · [Individual horizons](fremont/switches/delayed/horizons.csv)

The table prices actual withheld A readings. Positive values favor the guard. A G prefix applies the guard through the decision being changed, then continues under the unguarded rule. A U prefix does the converse. Each entry sums the effects of adjacent complete paths under a common subsequent rule. The first three issues start in the month served by that decision. The remaining contribution includes all subsequent fits, searches and closures. Changed decisions count effective changes of the learning state. Counts in the two orders refer to visits to the same site history.

| Site | Release delay | Prefix | Changed decisions of 24 | First three, nats | Later, nats | Total, nats |
|---|---|---|---:|---:|---:|---:|
| Fremont | 2 months | G | 1 | −3.558 | +0.798 | −2.760 |
| Fremont | 2 months | U | 1 | −3.558 | +0.798 | −2.760 |
| Fremont | 1 month | G | 2 | −1.414 | −1.709 | −3.123 |
| Fremont | 1 month | U | 2 | −1.690 | −1.433 | −3.123 |
| Thomas Street | 2 months | G | 0 | 0 | 0 | 0 |
| Thomas Street | 2 months | U | 0 | 0 | 0 | 0 |
| Thomas Street | 1 month | G | 4 | +15.545 | +0.252 | +15.797 |
| Thomas Street | 1 month | U | 3 | −1.906 | +17.703 | +15.797 |

On prompt Fremont feedback, the August 2015 closure changed both paths. Its initial three-month loss of 0.255 nats reversed to a net gain under either continuation, +9.705 on the G prefix and +0.649 on the U prefix. The second changed closure then cost 12.828 nats in March 2016 on the G prefix and 3.771 nats in February on the U prefix. Both histories recovered the same native loss difference. [Fremont prompt decisions](fremont/switches/prompt/switches.csv) · [Individual horizons](fremont/switches/prompt/horizons.csv)

On delayed Thomas Street feedback every ordinary choice left equivalent learning states. A review on the final terminal release had different parent and split dispositions, with no subsequent issue to serve. The two native paths tied on all 4,125 measured withheld readings. On prompt feedback the two prefix histories assigned the gain to different months. With G prefixes, the June and July 2024 decisions contributed +35.701 and −28.633 nats. The August and November 2025 decisions contributed −11.375 and +20.104. With U prefixes, the August 2025 decision lost 11.375 nats in the first three issues, then gained 17.703 in the final two issues. Quiet readings accounted for 17.526 of that later gain. Each effective disagreement at either site selected the refitted parent under G and the proposed split under U. [Thomas delayed decisions](thomas/switches/delayed/switches.csv) · [Thomas prompt decisions](thomas/switches/prompt/switches.csv) · [Individual prompt horizons](thomas/switches/prompt/horizons.csv)

## Work and verification

Each site and clock had 600 possible suffix issue visits across two prefix orders. The runner inspected each complete pending learning state, including unresolved reviews and due buffers, before reusing an equivalent continuation. The figures below are observed work and process costs on the original run. The process includes loading and checking native panels, both switch orders, export and verification. CPU under “engine” covers the switch engine alone. Saved visits count skipped forecasts. All original terminal releases settled with zero future service.

| Site | Delay | Executed / possible suffix visits | Visits skipped | Engine CPU s | Whole process wall s | Peak process MiB |
|---|---:|---:|---:|---:|---:|---:|
| Fremont | 2 | 16 / 600 | 584 | 0.192 | 2.539 | 68.8 |
| Fremont | 1 | 55 / 600 | 545 | 0.278 | 2.867 | 70.4 |
| Thomas Street | 2 | 0 / 600 | 600 | 0.169 | 2.581 | 66.5 |
| Thomas Street | 1 | 69 / 600 | 531 | 0.314 | 3.101 | 68.6 |

The engine verified every native forecast and search signature against the issued panels, including both final endpoints in each order. The adapter reconciled the sum of every switch at each original target month independently for held-out quiet, busy, and combined observations, and repeated the check on all valid A readings. Every output directory contains the states and dispositions in paths.json.gz, all 24 decision rows per order, all 300 chronological switch–target pairs per order, a summary, and process measurements. The original assessment counts appear once per target month when reporting denominators. [Fremont delayed summary](fremont/switches/delayed/summary.json) · [Fremont prompt summary](fremont/switches/prompt/summary.json) · [Thomas delayed summary](thomas/switches/delayed/summary.json) · [Thomas prompt summary](thomas/switches/prompt/summary.json) · [Frozen replay interface](switch_lock.json)
