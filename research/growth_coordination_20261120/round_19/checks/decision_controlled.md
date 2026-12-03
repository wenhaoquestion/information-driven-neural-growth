# Which hours and directions accounted for changes in coverage?

On the heterogeneous synthetic law with two-block feedback, the conditional tree averaged 591.25 exclusive hits against 450.92 from root-only refits over 1,152 assignments per seed. Their paired difference was **+140.33 [+132.64, +148.03] hits**. The contribution from changing hours was +90.58 [+82.61, +98.55], and the contribution from changing direction was +49.75 [+44.02, +55.48]. Each interval describes variation across 24 paired seeds. [Seed totals](decision_controlled.seeds.csv) · [Intervals](decision_controlled.means.csv)

Under the known generating probabilities on those same assignments, changing hours contributed +89.17 [+85.37, +92.97] expected hits and changing direction contributed +48.97 [+44.39, +53.56], for +138.14 [+133.21, +143.07] combined. Holding directions to the root rule while switching to the growing tree’s hours gave 574.71 expected hits. Holding hours to the root set while adopting the growing direction rule gave 534.52. The tree replaced 697.33 of the root assignments’ hours per seed, on average, and flipped direction on 4.79 shared hours. The direction contribution also values changes of direction on the two hybrid schedules. [All issued and hybrid selections](decision_controlled.issues.csv.gz)

All 24 seeds gained observed exclusive hits, and all 24 gained in true expectation. Scoring both plans and both hybrids under the growing forecast gave a predicted lift of +156.60 hits (+104.83 timing, +51.76 direction). The root forecast assigned -17.39 to the same change (+18.76 timing, -36.15 direction). At the six-hour cutoff the growing tree encountered ties on an average 168.92 of 192 issues and the root on 191.83; both used the registered SHA tie ordering. [Forecast-specific utilities and tie counts](decision_controlled.means.csv)

## Exclusive busy-direction hits

Positive differences favor growth. Values are mean cumulative changes per seed across 192 panels, with six choices among 64 hours per panel. Expected hits use the generating law. [All components and paired seed intervals](decision_controlled.means.csv)

| Law | Delay | Observed timing | Observed direction | Observed total [95% interval] | Expected timing | Expected direction | Expected total [95% interval] |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Heterogeneous | 2 | +90.58 | +49.75 | +140.33 [+132.64, +148.03] | +89.17 | +48.97 | +138.14 [+133.21, +143.07] |
| Heterogeneous | 1 | +89.35 | +47.27 | +136.62 [+128.40, +144.85] | +89.28 | +46.74 | +136.02 [+131.96, +140.08] |
| Uniform | 2 | -6.50 | -0.75 | -7.25 [-12.10, -2.40] | -1.33 | -0.34 | -1.66 [-4.11, +0.78] |
| Uniform | 1 | -1.54 | -0.38 | -1.92 [-7.06, +3.23] | -0.38 | -0.57 | -0.95 [-2.02, +0.12] |
| Interaction | 2 | +11.56 | +0.90 | +12.46 [-5.36, +30.27] | +14.15 | +2.00 | +16.15 [-1.65, +33.96] |
| Interaction | 1 | +8.17 | -1.62 | +6.54 [-9.20, +22.28] | +9.62 | -1.38 | +8.24 [-8.41, +24.90] |
| Volume | 2 | -0.10 | -3.77 | -3.88 [-8.85, +1.10] | +0.99 | -3.55 | -2.56 [-7.11, +1.98] |
| Volume | 1 | -2.15 | -6.44 | -8.58 [-14.27, -2.90] | +3.57 | -5.42 | -1.85 [-6.11, +2.41] |
| Stationary | 2 | +5.56 | -5.06 | +0.50 [-5.26, +6.26] | +4.23 | -4.74 | -0.51 [-4.95, +3.93] |
| Stationary | 1 | -3.23 | -5.23 | -8.46 [-14.75, -2.17] | +1.15 | -6.11 | -4.96 [-10.35, +0.44] |

## Ordinary busy-direction hits

These schedules rank the two marginal busy probabilities on every original issue. A selected busy direction can earn a hit when both directions are busy. [All components and paired seed intervals](decision_controlled.means.csv)

| Law | Delay | Observed timing | Observed direction | Observed total [95% interval] | Expected timing | Expected direction | Expected total [95% interval] |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Heterogeneous | 2 | +31.21 | +20.38 | +51.58 [+43.76, +59.41] | +37.47 | +20.47 | +57.94 [+56.18, +59.70] |
| Heterogeneous | 1 | +38.52 | +21.23 | +59.75 [+54.05, +65.45] | +38.81 | +20.39 | +59.20 [+57.53, +60.86] |
| Uniform | 2 | +0.10 | -0.06 | +0.04 [-2.63, +2.72] | -0.24 | -0.13 | -0.37 [-1.77, +1.02] |
| Uniform | 1 | +2.56 | -0.60 | +1.96 [-2.42, +6.34] | +0.00 | -0.44 | -0.44 [-1.19, +0.31] |
| Interaction | 2 | +2.25 | +2.62 | +4.88 [-2.41, +12.16] | +4.58 | +1.71 | +6.29 [-1.33, +13.91] |
| Interaction | 1 | +2.27 | +0.44 | +2.71 [-6.09, +11.51] | +2.35 | -0.44 | +1.91 [-4.83, +8.66] |
| Volume | 2 | -0.10 | -1.23 | -1.33 [-4.43, +1.76] | +0.53 | -0.81 | -0.28 [-1.63, +1.07] |
| Volume | 1 | +0.83 | -2.21 | -1.38 [-5.83, +3.08] | +0.12 | -1.47 | -1.35 [-2.63, -0.07] |
| Stationary | 2 | +2.33 | -1.92 | +0.42 [-4.19, +5.02] | +0.43 | -2.03 | -1.60 [-4.05, +0.85] |
| Stationary | 1 | +5.19 | -2.65 | +2.54 [-3.86, +8.95] | +1.65 | -2.62 | -0.97 [-2.91, +0.98] |

## What the decomposition holds fixed

For each original issue, the two tree forecasts determine a set of six hours and a preferred direction on all 64 hours. Cross the hour set of either tree with the direction rule of either tree. The timing component averages the difference from changing hours under each of the two fixed direction rules. The direction component averages the difference from changing direction on each of the two fixed hour sets. Together these equal the growing tree’s hit total minus the root’s. For observed binary outcomes they can take half-hit values. The two mixed choices are hypothetical assignments computed on the original panel. [Registered identity](decision_attribution.md) · [Schedule protocol](../prototype/PROTOCOL.md)

The issue ledger preserves both original and both hybrid six-assignment lists, every preferred direction, tie counts, and all four utilities under realized outcomes, the known truth, and each model’s forecast. Each directed assignment is twice the hour index plus 0 for north or 1 for south. The 64 direction bits use little-endian order within each byte and 1 for south. Per-seed totals cover full, stable, changed, early and late periods. The interval is the paired seed mean ±1.96 sample standard errors. Since every direction label in the simulation is present, the two sharp completion bounds for each observed component equal its realized value. [Issued schedules and utilities](decision_controlled.issues.csv.gz) · [Seed totals by phase](decision_controlled.seeds.csv)

The checker reproduced all 184,320 original six-assignment schedules and checked direction/cutoff ties and observed and expected totals on all 4,800 original seed-window-policy records. Its fixture independently enumerated all joint outcomes on three hours, matched the frozen half-hit identity, and recovered the direct probability expectation to machine precision. [Audit receipt and source hashes](decision_controlled.json) · [Fixture](decision_controlled.fixture.json) · [Runnable checker](decision_controlled.py) · [Original decision export](../prototype/results/seed_decisions.csv)
