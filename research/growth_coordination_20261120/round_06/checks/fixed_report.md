# A fixed four-feature head wins on I-94

The registered fixed bank is a suitable control for spending four five-offset experts on warm-selected features. All its experts use one feature apiece. A second fixed policy selected four complementary features on warm data and fitted them jointly as an online logistic correction to the shared FTRL forecast. This policy recorded the lowest loss of the six arms in this audit on I-94. The replacement and growing-width policies both beat it on the other three streams. The stronger of the two fixed heads changes across streams. [Selection protocol](fixed_protocol.md) · [Implementation](fixed_additive.py)

| Historical stream | Scored hours | Fixed additive loss, nats | Fixed four minus additive | Replacement minus additive | Grow 1→3 minus additive | Full 45 minus additive |
|---|---:|---:|---:|---:|---:|---:|
| I-94 traffic | 23,084 | 1,849.78 | +13.72 | +11.41 | +4.39 | +13.18 |
| Beijing PM2.5 | 39,724 | 7,051.18 | +20.05 | −14.02 | −19.01 | −1.85 |
| Jersey City starts | 17,516 | 2,310.42 | +2.85 | −20.11 | −25.16 | −26.15 |
| Italian CO | 4,414 | 1,294.94 | −10.56 | −10.80 | −8.12 | −25.83 |

The four difference columns sum paired case losses. Positive values favor the fixed additive head. Replacement minus additive in nats per 1,000 cases is +0.494, −0.353, −1.148 and −2.447 respectively. The first three archives have appeared in earlier rounds. Italian CO was registered before source acquisition and uses historical measurements. Differences between the two model classes combine feature selection, joint fitting and update rules. The matched four-expert comparison answers the narrower membership-policy question. [Full pairwise results and forecast checksums](fixed_results.json) · [Registered bank results](../evaluation/results.json)

**Deployment work.** Both sparse designs access four distinct candidate-bit identities per reached route. Both reread the four selected bits to validate each update ticket. The additive head generates one joint probability and updates four slopes, an intercept and one shared gradient accumulator. Its numeric payload is 64 bytes per reached leaf, or 320–448 bytes per stream. The replacement bank retains 2,352–3,264 bytes in NumPy arrays. These counts exclude shared inputs and routing, Python objects, tickets and allocator overhead. Across the four streams, mean per-call forecast/update times were 2.41–2.46 / 1.82–1.86 μs for additive and 15.00–15.61 / 9.93–10.34 μs for instrumented replacement in one serial pass. They cover head calls only. [Recorded timing and bytes](fixed_results.json)

**Commissioning.** All arms pay the same warm FTRL and 45-feature router cost. The alternative additionally retains all warm triples, routes them with the final warm tree, solves four supervised forward-selection problems per leaf using the full feature table, and replays the warm cases to initialize the online head. It can use records predating each final leaf. Measured additional time was 0.018–0.138 s per stream. An eight-byte signed-bit matrix covering all warm rows would occupy 0.73–6.31 MB across the four streams. The implementation fits each leaf separately and allocates other temporary arrays. This comparator tests a different allocation of training and deployment work. [Warm counts, selection and timing](fixed_results.json)

The check reproduced all four registered bank forecast sequences byte for byte on all 84,738 hours. A separate vector implementation of the additive update, fed the registered row, routed label and FTRL probability, reproduced every reported additive cumulative loss. From the project root, run the two commands in order. [Verification receipt](fixed_verification.json)

```sh
.venv/bin/python -B research/growth_coordination_20261120/round_06/checks/fixed_additive.py
.venv/bin/python -B research/growth_coordination_20261120/round_06/checks/fixed_verify.py
```
