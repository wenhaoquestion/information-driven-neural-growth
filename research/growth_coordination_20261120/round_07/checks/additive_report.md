# When a fixed four-bit predictor is enough

The fixed additive head beat both search schedules on all 32 stationary seeds. With one lasting change, the result depended on whether warm selection had already included the feature whose signal would emerge. Dense search also beat the fixed head on 30 of the 32 recurring seeds. Intermittent search beat it on five. Each comparison includes all 16,384 pre-update forecasts per seed. [Comparator protocol](additive_protocol.md) · [Frozen synthetic design](../prototype/PROTOCOL.md)

| Regime | Mean additive loss, nats | Dense minus additive, mean [95%] | Dense wins | Square minus additive, mean [95%] | Square wins |
|---|---:|---:|---:|---:|---:|
| Lasting | 10,234.89 | −2,116.14 [−2,680.25, −1,552.02] | 25/32 | −1,808.24 [−2,348.56, −1,267.92] | 25/32 |
| Recurring | 10,525.82 | −1,610.27 [−1,888.40, −1,332.13] | 30/32 | +548.07 [+359.59, +736.56] | 5/32 |
| Stationary | 10,335.79 | +522.54 [+478.25, +566.84] | 0/32 | +541.01 [+470.92, +611.10] | 0/32 |

Positive differences favor fixed additive. Intervals use 1.96 paired-seed standard errors for the mean under this simulator. All 32 warm selections contained the persistent anchor. Seven also contained the feature A that later became useful. In the lasting regime, fixed additive won all seven by an average of 882.22 nats versus dense and 1,082.92 versus square. Search won all 25 seeds where the fixed roster excluded A, by 2,955.67 nats for dense and 2,617.76 for square. Once the fixed roster contains both informative bits, its joint logistic predictor can learn both effects. A one-feature offset mixture and a joint additive predictor have different representational limits. [All 96 paired seed results](additive_verification.json)

**Resources.** Each fixed additive forecast uses four selected signed bits in one output, then updates four slopes, one intercept and a shared gradient accumulator. The implementation rereads the four bits for ticket validation. Each scored run therefore costs 65,536 selected-bit reads in each pass, 65,536 slope updates, 16,384 intercept updates and 16,384 accumulator updates. Its one-route numeric payload is 64 bytes. Commissioning scans the full 384 × 16 warm table during each of four supervised selection stages and subsequently replays the warm cases. The synthetic harness materializes all 16 source bits per row for every arm. Counts of five-offset bank experts and scalar logistic slopes describe different computations. [Inputs, indices, charges and forecast hashes](additive_results.json)

**Independent verification.** A separate generator reproduced every warm and scored input, and the unchanged round-six head issued byte-identical probabilities on all 1,572,864 scored cases in the three primary regimes. A separate BFGS warm fit and weighted-residual computation reproduced all 32 selected subsets. An independent scalar coefficient update reproduced every issued probability within 3.34 × 10⁻¹⁶. Rerunning the control after the official freeze reproduced its entire output file byte for byte. The bank-minus-additive differences above were computed from released per-case probabilities. The phase-offset sensitivity contains the two search schedules and has no archived fixed-head arm in this comparison. [Verification receipt](additive_verification.json) · [Code and data fingerprints](additive_lock.json)

From the project root, reproduce the fixed control and check its pairings against the released ledgers.

```sh
.venv/bin/python -B research/growth_coordination_20261120/round_07/checks/additive_control.py
.venv/bin/python -B research/growth_coordination_20261120/round_07/checks/additive_compare.py
```
