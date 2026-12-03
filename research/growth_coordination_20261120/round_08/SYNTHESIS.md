# Structural growth found a hidden interaction; most public admissions were redundant

Adding up to four pair terms found the concealed interaction on all 24 fresh synthetic parity streams. It improved on four pairs chosen before deployment and on a continuing all-input linear head. A fixed model with all 66 pair terms won overall. Across four reused public deployments, the growing arm admitted eight pairs. Seven were already expressible by the linear predictor on their route. The projections audit found no public loss gain from the sole genuinely new direction. Keep the current fixed-bank prospective trial comparison. [Registered controlled experiment](prototype/README.md) · [Public protocol](evaluation/PROTOCOL.md) · [Independent projection audit](checks/projection.md)

## Where growth helped

All synthetic arms use the same twelve signed input bits, incoming probability and per-route scalar AdaGrad rule. Each stream had 384 warm visits and 12,288 scored visits. The post-change signal began on visit 2,049. Each table entry is the average difference in cumulative log loss across 24 seeds; negative favors growing.

| Change | Grow minus warm fixed four, nats | Grow minus main effects | Grow minus full 66 |
|---|---:|---:|---:|
| Pair interaction | −1,891.85 | −2,091.44 | +261.49 |
| Linear | −17.95 | +0.80 | −271.40 |
| Stationary | −21.10 | +2.03 | −340.70 |

The fixed four contained the true pair in two parity seeds and won both. Growth won every other seed. In the constructed law, any additive-logit predictor that omits the true product pays at least 0.263940 extra expected nats per changed visit versus the correctly specified oracle, even when given the other 65 pair terms. This population result establishes an expressivity gap independent of search. It does not establish which trained predictor wins a finite deployment. [Finite-support proof](theory/LINEAR.md) · [Warm selection and seed results](prototype/results.json)

The growing model admitted the true pair at its first complete post-change test in all 24 seeds. The median wait to begin that test was 1,792 cases. Waiting for the first probe accounted for 359.75 of the 391.27 nats of mean post-change deficit versus full. A zero coefficient at admission preserves the next forecast. The following label trains that new coefficient, and only the second subsequent forecast can change. The executable two-visit identity check covered both labels and all signed four-bit inputs. [Stage accounting](checks/attribution.json) · [First possible effect](checks/coverage.md)

## Public chronology, work and model class

| Reused stream | Cases | Grow loss, nats | Grow minus fixed four | Grow minus continuing main | Admissions / new directions | Best tested head and loss |
|---|---:|---:|---:|---:|---:|---|
| I‑94 | 23,084 | 1,865.008 | +21.618 | −0.535 | 3 / 0 | Fixed four warm-selected pair terms, 1,843.391 |
| Beijing | 39,724 | 7,261.975 | −44.152 | +0.407 | 2 / 0 | Previous dense search with common weight-update clock, 7,015.496 |
| Jersey City | 17,516 | 2,302.365 | −18.481 | +0.090 | 2 / 1 | Previous full bank with weight sharing, 2,266.273 |
| Italian CO | 4,414 | 1,317.154 | −28.985 | −0.177 | 1 / 0 | Previous full bank with weight sharing, 1,267.457 |

The wins over warm fixed four on three streams did not establish a gain from increasing expressivity. On Jersey City, replaying the exact admission schedule with all added terms projected into the original linear span scored 2,301.800 nats. The raw products lost 0.565 against this control. On all three other streams the projected and raw models reproduced the same loss. Eight prespecified dictionary permutations preserved the sign of grow versus fixed four on every stream, with up to 0.102 nat variation per 1,000 scored cases. [Scores and prior controls](evaluation/results.json) · [Eight-order check](checks/order_report.md) · [Projection argument and measurements](checks/projection.md)

Growing paid one shadow product and five alternative forecasts and evidence updates on every public case. On I‑94 it evaluated 23,084 shadow and 17,293 served products, using 2,568 peak numerical bytes. Fixed four evaluated 92,336 served products and used 2,832 bytes, plus exhaustive warm screening. Full evaluated 22,853,160 served products and used 144,816 bytes. Measured median I‑94 times for forecast plus update were 29.31 µs for growing, 21.04 for fixed four, 28.17 for full and 18.54 for main. Fewer products alone did not make this implementation faster. [Work ledgers](evaluation/results.json) · [Measured phase times](evaluation/timing.json)

The default full quadratic head was unstable on the correlated public features. A fixed dimension-normalized step, frozen before that audit read the scores, removed 88.5–91.4% of its excess loss against main and eliminated all 2,071 rounded-to-one forecasts. It still lost to both sparse pair heads and to main on each stream. Width, regularization and optimizer choices therefore limit what the comparison establishes about exhaustive quadratic prediction. [Scale control and implementation](checks/scale_report.md)

## Verification and next test

I recalculated every completed synthetic review's likelihood ratio and independently reproduced the parity comparisons from the issued probabilities. Raw and fixed-dimensional projected recurrences were reconciled with the public ledgers, and the independent public audit passed. Ending a recorded nonpromising probe early could have freed 40.1% of the original parity probe cases without abandoning a true pair on those recorded windows. Reusing those cases prospectively changes the search trajectory, so it requires a new test. [Likelihood audit](checks/evidence.md) · [Public verification](evaluation/verification.json)

Round nine tests whether ending weak probes early actually advances discovery and reduces loss on new streams, including weak signals and false fills. On the public routes it also tests screening out pair products that are already representable by the main effects, charging the grid construction and filtering. Neither December forecast panel has been scored. [Round-nine design](../round_09/BRIEF.md)
