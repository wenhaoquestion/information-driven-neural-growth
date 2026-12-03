# When does abandoning an interaction test early help?

For a strong new interaction, redirecting the next visit after negative evidence saved **286.07 nats on average** and reduced the median wait for a trained contribution from **2,433 to 869 visits**. Both policies found the pair on all 24 seeds. With a smaller interaction, early rejection found the pair on more seeds and also discarded one true-pair test that would have passed at 64 visits. On a stationary law it doubled the number of false admissions. [Protocol](PROTOCOL.md) · [Source freeze](freeze.json)

## Loss and discovery

Each value is a mean over the same 24 seeds with 12,288 scored visits per seed. Both search policies started from the same 384-row warm linear fit, traversed pairs in the same order, and admitted only at age 64 with the same threshold. The primary contrast subtracts fixed-duration loss from early-rejection loss. Negative values favor early rejection. The approximate 95% intervals are based on paired differences across seeds.

| Change | Early minus fixed 64, nats | Paired interval | Early wins / ties / losses | Seeds with a trained true pair, early / fixed 64 |
| --- | ---: | ---: | ---: | ---: |
| Strong interaction (+1.8) | −286.07 | [−476.90, −95.25] | 14 / 0 / 10 | 24 / 24 |
| Weaker interaction (+0.75) | −37.96 | [−144.97, +69.05] | 11 / 0 / 13 | 21 / 15 |
| Linear change (+1.8) | +1.79 | [+0.94, +2.64] | 3 / 2 / 19 | No true pair |
| Stationary | +2.07 | [+0.41, +3.74] | 6 / 1 / 17 | No true pair |
| Secondary interaction (+0.35) | +4.70 | [−7.62, +17.01] | 8 / 2 / 14 | 3 / 3 |

![Discovery of the trained interaction by visit, across all strong, weaker and diagnostic seeds](acquisition.png)

At +0.75, 13 seeds acquired the pair under both policies, eight only under early rejection, two only under fixed duration, and one under neither. Median delays among the observed acquisitions were 3,302 visits for early and 2,369 for fixed duration, with different denominators. On the 13 common acquisitions the median paired early-minus-fixed delay was +2,012 visits. At +0.35, just one of the three successes per arm occurred on the same seed. The figure includes every miss in its denominator. [Per-seed discovery and loss records](results.json)

Mean cumulative natural-log losses for the full set of controls:

| Change | Early | Fixed 64 | Warm fixed four pairs | Full 66 pairs | Main effects only | Bare base |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Strong interaction | 5,935.43 | 6,221.50 | 8,210.80 | 5,947.03 | 8,299.08 | 8,474.48 |
| Weaker interaction | 7,630.26 | 7,668.22 | 7,935.40 | 7,684.47 | 7,938.37 | 8,359.40 |
| Linear change | 5,658.42 | 5,656.63 | 5,674.78 | 5,931.18 | 5,656.34 | 8,479.06 |
| Stationary | 7,795.26 | 7,793.18 | 7,815.04 | 8,133.18 | 7,792.30 | 8,328.93 |
| Secondary interaction | 7,823.39 | 7,818.70 | 7,844.34 | 8,035.24 | 7,827.53 | 8,336.86 |

The fixed four spent supervised warm evidence on all 66 pairs and then jointly fit its four chosen coefficients. The full model trained all 66 from the first warm visit. The main-only model continued to train every main effect. Per-seed signed losses are recorded for the complete deployment, before onset and after onset. [Control initialization](../../round_08/prototype/API.md) · [Complete comparisons](results.json)

## What an early rejection discarded

The following counts pool 24 runs per row. The abandonment denominator includes every completed candidate test; unfinished probes are charged by their actual length. A false fill is an admitted pair other than a genuinely active interaction at that admission. All admissions on the linear and stationary streams are false fills under their generating laws.

| Change | Abandoned / all early-arm closures | Abandoned | False fills, early / fixed 64 | Runs reaching four slots, early / fixed 64 |
| --- | ---: | ---: | ---: | ---: |
| Strong interaction | 5,887 / 6,843 | 86.03% | 32 / 14 | 5 / 0 |
| Weaker interaction | 7,480 / 8,024 | 93.22% | 29 / 20 | 4 / 1 |
| Linear change | 5,956 / 7,017 | 84.88% | 39 / 15 | 3 / 0 |
| Stationary | 8,207 / 8,785 | 93.42% | 38 / 19 | 2 / 1 |
| Secondary interaction | 8,331 / 8,904 | 93.56% | 38 / 23 | 4 / 3 |

At +0.75, the early arm abandoned 20 post-onset tests of the true pair across 11 seeds. One would have qualified if continued to its original 64th visit. At +0.35, it abandoned 89 such tests across all 24 seeds, with no observed continuations qualifying. This comparison reconstructs the discarded test against the same parent over the remainder of that single window. A fresh successor cannot be admitted before the original window would close. End-of-stream continuations are marked censored. After any hypothetical admission, the two subsequent model paths could differ. [Actual and counterfactual per-test evidence](results.json)

## Work and the dictionary filter

Across all 120 seed and condition runs, early rejection closed 39,573 tests, including 35,861 abandonments. Fixed duration closed 22,646. The early arm still computed one shadow product and five component probabilities on every active probe visit. It made 1,364,939 such visits versus 1,449,344 for fixed duration, made 1,083,606 four-alternative stopping checks, and ended with 96 partially observed probes. Serving more admitted products also cost work. In strong parity, for example, early used 11,161 shadow products and 17,048 served products per run on average; fixed duration used 12,168 and 11,408. [Work and partial-window audit](ledger_verification.json)

On the independent 12-bit synthetic cube, all 66 distinct pair products are orthogonal to the intercept and main effects. The raw and filtered policies therefore have the same predictions for each stopping rule. On an unsplit grid covering all 7,776 feasible public predicate states, the builder retained **651 of 990 pairs**. It verified an exact integer identity across every grid row for all 339 exclusions. An independent categorical calculation agreed on every pair. Construction required 7,698,240 products; the retained pairs occupied 10,416 bytes of packed IDs. Filtering each pair against the original main effects can leave two retained products dependent on one another after admission. The API therefore also computes the incremental rank along the actual served roster. [Dictionary verification](dictionary_verification.json) · [Builder and certificates](pair_dictionary.py)

The timing fixture used two constrained 12-bit routes, 384 warm visits and 4,096 deployed visits. Filtering retained 39 and 48 of 66 pairs on the two routes. Times below are medians from seven serial passes rotating policy order. Timed forecast/update calls include tickets, input validation and counters. Peak bytes count retained numerical buffers.

| Policy | Forecast μs/visit | Update μs/visit | Peak bytes across both routes |
| --- | ---: | ---: | ---: |
| Raw, fixed 64 | 13.78 | 10.66 | 304 |
| Raw, early | 14.56 | 12.80 | 376 |
| Filtered, fixed 64 | 13.89 | 10.82 | 1,744 |
| Filtered, early | 14.39 | 12.71 | 1,768 |
| Warm fixed four | 8.86 | 8.56 | 416 |
| Full 66 pairs | 9.14 | 8.54 | 3,392 |
| Main effects only | 7.81 | 7.65 | 224 |

On this fixture, all four search configurations made 4,096 shadow forecasts. Early stopping closed 122 tests versus 63 with fixed duration, and added 3,218 stopping checks. The explicit filtered lists used 1,392 index bytes; the raw traversal generated the next pair without a list. Filtering took 2.06 ms in the untraced run. Elapsed costs depend on the implementation, grid and hardware. The receipt includes the profiled construction time, allocation measurements, repeated timing samples and final per-route rank checks. [Timing and resource receipt](timing.json)

## Integration and verification

The API accepts an optional route-to-pair dictionary and supplies the candidate, route age, decision, evidence and partial-window state. A fixed64 head with an implicit raw dictionary matched the original round-eight head exactly on all 1,913 interleaved fixture visits, including learned state and original counters. Tests exercised first E₄ crossings at ages 18, 63 and 64, unchanged 64-visit resident skips, independent route clocks, empty and exhausted dictionaries, and the zero-coefficient admission boundary. The independent ledger audit verified all 8,847,360 served probabilities by hash, reconstructed every one of the 62,219 test closures and 357 admissions, and reproduced period and total losses within 1.82 × 10⁻¹² nat. [API](API.md) · [Stopping tests](verification.json) · [Ledger audit](ledger_verification.json)

From the project root:

```sh
d=research/growth_coordination_20261120/round_09/prototype
.venv/bin/python -B "$d/test_stop_head.py"
.venv/bin/python -B "$d/test_dictionary.py"
.venv/bin/python -B "$d/study.py"
.venv/bin/python -B "$d/check_ledgers.py"
.venv/bin/python -B "$d/timing.py"
.venv/bin/python -B "$d/plot_acquisition.py"
```

The frozen study checks source hashes and verifies deterministic ledgers. All raw inputs, probabilities, shadow IDs, shadow probabilities and per-visit log evidence are retained. [Strong interaction](parity18_ledger.npz) · [Weaker interaction](parity075_ledger.npz) · [Linear change](linear18_ledger.npz) · [Stationary](stationary_ledger.npz) · [Secondary diagnostic](parity035_diagnostic_ledger.npz)
