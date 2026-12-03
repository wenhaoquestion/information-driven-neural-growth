# Northbound forecasts on administratively withheld measurements

The independent assessment stream supplies 2,351 northbound readings on dates when the registered mask suppressed that meter. There were 5,590 measured northbound hours across January–August 2026, including those 2,351. Both clocks scored the same hours. A lower loss means a more accurate probability for at least 25 northbound pedestrian passages. [Registered secondary comparison](target_identification.md) · [Source denominators and fixture](withheld_north.fixture.json)

| Masked feedback | Withheld growth difference, nats | Nats per withheld reading | Different north marginals | All measured growth difference, nats | Nats per measured reading | Different north marginals |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Delayed | -224.0971 | -0.0953199 | 1,248 / 2,351 | -498.2996 | -0.0891413 | 2,736 / 5,590 |
| Prompt | -298.7828 | -0.1270876 | 1,967 / 2,351 | -677.3549 | -0.1211726 | 4,415 / 5,590 |

The difference is observed-reading growth minus complete-pair growth. The table below shows each arm’s own cumulative north marginal log loss. The two fixed banks use the same dictionary and reweight it under their respective observed-reading or complete-pair likelihood. [All paired controls, per-reading scores and direction of differences](withheld_north.json)

| Model | Delayed, withheld | Prompt, withheld | Delayed, all measured | Prompt, all measured |
| --- | ---: | ---: | ---: | ---: |
| Observed-reading growth | 3,967.735 | 3,871.551 | 9,377.408 | 9,146.902 |
| Complete-pair growth | 4,191.832 | 4,170.334 | 9,875.707 | 9,824.257 |
| Fixed joint base | 4,170.485 | 4,170.334 | 9,824.807 | 9,824.257 |
| Fixed bank, observed-reading weights | 3,875.177 | 3,846.565 | 9,153.790 | 9,078.886 |
| Fixed bank, complete-pair weights | 4,163.724 | 4,159.277 | 9,812.936 | 9,798.947 |

## Monthly observed-reading minus complete-pair growth

| 2026 month | Withheld / known | Withheld busy | Delayed withheld nats | Prompt withheld nats | Delayed all-known nats | Prompt all-known nats |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2026-01 | 144 / 503 | 0 | +0.0000 | +0.0000 | +0.0000 | +0.0000 |
| 2026-02 | 240 / 672 | 0 | +0.0000 | +0.0000 | +0.0000 | +0.0000 |
| 2026-03 | 383 / 743 | 0 | +0.0000 | -30.7764 | +0.0000 | -60.2681 |
| 2026-04 | 312 / 720 | 0 | +0.0000 | -53.1429 | +0.0000 | -117.8662 |
| 2026-05 | 264 / 744 | 0 | -43.7474 | -41.4331 | -109.8504 | -119.6123 |
| 2026-06 | 432 / 720 | 0 | -73.6624 | -73.3036 | -111.2979 | -119.5760 |
| 2026-07 | 312 / 744 | 0 | -59.2361 | -55.5962 | -140.2608 | -131.6089 |
| 2026-08 | 264 / 744 | 0 | -47.4512 | -44.5306 | -136.8906 | -128.4234 |

The checker reconstructs each north marginal as P(10) + P(11), verifies the original joint-vector commitments for five arms on all 16 clock-months, then evaluates the north Bernoulli log loss against the separate assessment. It verifies the issue-grid match, the masked-feedback date hash, both source files and the execution receipt’s panel digests. Full paired results include the 3,239 visible readings separately, exact counts of different north probabilities, and contributions from busy and quiet readings. [Runnable audit](withheld_north.py) · [Original forecast panels](../evaluation/panels.csv.gz) · [Execution seal](../evaluation/execution_receipt.json)

Every southbound assessment reading is absent. The north marginal identifies predictive performance for that meter. Assigning the unmeasured south indicator equal to north wherever north is measured, and setting both quiet elsewhere, remains compatible with all observed data and gives every policy zero exclusive hits. [Identification result](target_identification.md)
