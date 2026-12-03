# Dense and square-spaced discovery

Over 16,384 visits the square schedule is guaranteed to save **9,600–12,672 challenger forecast/update pairs** against dense search with the same three residents at commissioning and the same replacement rule. It gives a dormant feature no opportunity at all in the registered B, D and returning-A episodes. A feature retained from an earlier episode can still contribute on the very first returning visit. These are calendar and accounting results. Actual loss depends on the stream, admissions, evictions and weight transitions. [Schedule proof and episode table](SCHEDULE.md) · [Registered protocol](../prototype/PROTOCOL.md)

| Result | Comparison and interpretation |
|---|---|
| **Exact charged work** | One complete sweep uses \(64(16-3+e)\) shadow pairs, where \(e\) counts start-of-sweep residents evicted **before their own slot**. Both arms also pay for 49,152 resident pairs. If the roster stays fixed, square saves exactly 9,984 pairs. |
| **Discovery opportunity** | The dense arm can give every dormant ID 2–3 full windows in each registered recurring episode. Square gives each ID 1, 0, 1, 0 and 0 windows in A, B, C, D and returning A, respectively, conditional on continued absence. A clean close permits service only after a winning review and then only from the following visit. |
| **Finite loss against dense** | On a constructed 16,384-visit stream with two pulses wholly in different square gaps, dense admits the same feature twice. Square saves 10,112 pairs and loses **3,175.224690 nats**, or **0.314006 nats per saved pair**. A stationary control with neutral features instead has equal loss and 9,984 saved pairs. [Derivation and assumptions](TRADEOFF.md) |
| **Matched fixed width** | Starting from identical trained top-three rosters, square can evict a feature that returns during two idle periods. On this separate 6,144-visit source, keeping the original three saves **at least 598.2795 expected nats** and **2,496 actual pairs** against square. Genuine append-once keeps the feature too, winning at least 602.2779 expected nats for 3,456 additional pairs. [Fixed-three and append-once proof](PULSES.md) |

The gap between successive square windows for a fixed ID grows with the square root of elapsed visits. More generally, giving every possible onset a complete \(B\)-visit trial within \(D\) visits requires at least \(\lceil(T-D+1)/(D-B+1)\rceil\) trials for each continuously dormant ID. At the registered return onset, if A is absent, the simulated population implies a loss penalty of at least 0.2597107 expected nats per blind visit against an oracle that knows its effect and inspects the bit. This oracle bound does not quantify the achieved loss of the dense learner. [Covering and admission bounds](TRADEOFF.md) · [Registered population calculation](SCHEDULE.md)

The query obstruction concerns which current coordinates the issued predictor can use. It still applies to an access-restricted bank when a common harness materializes all 16 bits, while any upstream materialization cost is paid by both arms. A base model reading the dormant bit changes that information set. The measured work ratio prices candidate pairs alone. The registered study accounts separately for feature construction, actual accesses, warm commissioning, reviews, memory and time. [Model and accounting interface](../prototype/API.md)

## Executable checks

- The exhaustive calendar enumeration covers **157,305 dense** and **653 square** legal trajectories in a small instance. Exact rational convolution checks a 24-visit noisy two-pulse example over all feature and label outcomes. [Checker](check_schedule.py) · [Results](check_schedule.json)
- Independent roster enumeration verifies attainable work extrema for all **160** start-roster and horizon combinations in a five-feature instance. [Roster checker](check_roster_bounds.py)
- A block-marginal calculation independently reconstructs the two-pulse losses, all promotions and both work counters. Replaying two within-block label orderings through the prototype agreed to **\(9.1\times10^{-13}\) nats**. [Block checker and prototype comparison](check_pulse_bank.py)

The matched-width certificate also checks both expected-loss bounds and replays four bank policies against a saved set of outcomes. [Fixed-width checker](check_fixed_pulse.py)

Run from the project root.

~~~sh
python3 -B research/growth_coordination_20261120/round_07/theory/check_schedule.py
python3 -B research/growth_coordination_20261120/round_07/theory/check_roster_bounds.py
.venv/bin/python -B research/growth_coordination_20261120/round_07/theory/check_pulse_bank.py --prototype
.venv/bin/python -B research/growth_coordination_20261120/round_07/theory/check_fixed_pulse.py --replay
~~~
