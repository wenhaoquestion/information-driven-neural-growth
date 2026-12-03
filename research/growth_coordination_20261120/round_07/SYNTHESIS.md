# When intermittent search loses information

Searching on square-spaced sweeps saved roughly ten thousand challenger forecast/update pairs per 16,384 synthetic visits. It missed useful features between sweeps. The recurring-change penalty remained positive in every one of 32 trials when the phases were shifted. An exploratory fixed linear model using all 16 inputs beat both search models on mean loss in every primary synthetic condition. In the four reused public deployments the same all-feature linear rule lost to both search models. The trials distinguish limits on observing an input, limits on the forecast model, and the cost of acquiring additional observations. [Controlled experiment](prototype/README.md) · [Public replays](evaluation/RESULTS.md) · [Fixed linear comparator](checks/all_bits_protocol.md)

## Controlled evidence

Each value below is an average over 32 independent seeds. A pair consists of a shadow forecast and its reached-side update. All forecast losses are prequential natural log loss. The full input dictionary was materialized by the simulator, but the candidate bank's issued probability used only its residents and incumbent.

| Data law | Square minus dense loss, nats | Mean pairs saved | Square loss premium per saved pair | All-16 additive minus dense, nats |
|---|---:|---:|---:|---:|
| Lasting change | +307.90 | 10,026 | 0.03071 | −589.13 |
| Recurring change | +2,158.34 | 10,206 | 0.21148 | −247.03 |
| Stationary | +18.47 | 10,128 | 0.00182 | −456.82 |
| Recurring, phase shifted | +1,773.85 | 10,194 | 0.17401 | Outside the registered additive diagnostic |

The approximate paired 95% Monte Carlo interval spans zero in the stationary condition (−37.15 to +74.08). On the original recurring calendar, the sparse bank had no chance to probe during the B, D or returning-A spells. It served the returning A in eight seeds, all through retention. Dense search served the returning signal in all 32. Phase shifting reduced the mean penalty, and the dense arm still won on all 32 shifted streams. The fixed four-slope logistic head beat both search arms on every stationary seed. The all-16 linear comparator pays 16 feature reads and slope updates per visit and stores 144 numerical bytes on its single route. This additional comparator was frozen after the primary results were known, before scoring its own forecasts. [Acquisition audit](checks/discovery.json) · [Fixed-four audit](checks/additive_report.md) · [All-feature results](checks/all_bits_synthetic.json)

The independent bit carried predictive information that the serving roster could not recover from other inputs. The square arm served neither the active signal nor the warm anchor on 210,725 of the 262,720 B, D and returning-A rows. Conditioning on the known simulator law, the two unavailable inputs account for 57,590.64 nats out of 64,709.47 nats of expected excess against the fully informed oracle over those rows. The remaining 7,118.83 nats arise from the differences between issued and conditionally optimal probabilities. The oracle uses the generating law; the dense learner has to estimate it. [Conditional information calculation](checks/blind_information.json) · [Schedule and power proofs](theory/README.md)

## Reused real deployments

| Stream | Cases | Dense / square search loss, nats | Square minus dense | Shadow pairs saved | Square minus dense with common weight-update clock | Lowest-loss tested head |
|---|---:|---:|---:|---:|---:|---|
| I‑94 | 23,084 | 1,851.948 / 1,852.427 | +0.478 | 3,444 | +0.007 | Warm-selected four-bit additive, 1,849.778 |
| Beijing | 39,724 | 7,015.824 / 7,023.436 | +7.613 | 12,876 | +0.342 | Dense search under the common clock, 7,015.496 |
| Jersey City | 17,516 | 2,279.144 / 2,278.684 | −0.460 | 2,886 | −0.017 | Full fixed bank with weight sharing, 2,266.273 |
| Italian CO | 4,414 | 1,282.999 / 1,282.999 | 0.000 | 0 | 0.000 | Full fixed bank with weight sharing, 1,267.457 |

The primary rule blends 5% prior mass back into the resident weights after a challenger review. Skipping probes therefore changes how often weights are renewed. I ran a diagnostic that applies the same transition after every completed block in both policies. On Beijing the loss premium fell from 7.613 to 0.342 nats. Every admission, eviction, time and shadow count stayed the same as in the respective primary arm. Italian CO never reached a route visit where the calendars differed and the probabilities matched bit for bit. Warm-up and all costs apply as registered. [Common-clock intervention](checks/common_clock.md) · [Per-stream resource accounting](evaluation/results.json)

On Beijing the instrumented search heads took 30.61 and 28.40 µs per forecast plus update for dense and square search. The native full bank with sharing took 23.23 µs and the fixed four-bit additive head 6.54 µs. These timings exclude shared input construction and differ in instrumentation. A matched native arithmetic benchmark found that narrowing a single numerical kernel from 45 served features to four reduced forecast-plus-update computation from 1.163 to 0.154 µs on prepared I‑94 inputs. It measures kernel throughput, while the deployment timings include per-case overhead. [Deployment timings](evaluation/timing.json) · [Matched-kernel timing](checks/native_benchmark.md)

## Independent checks and next experiment

I rescored the archived probabilities and counted each actual challenger window from the issued rosters. For the primary recurring condition I reproduced 2,158.336780 additional nats at 10,206 fewer pairs, averaged across all 32 seeds. I also reconciled every public-archive admission and eviction with the independent common-clock intervention. A separate likelihood integral found that nearly tied evictions can change later rosters. All four signs held with an alternative numerical ordering, including a 2,139.27-nat recurring penalty. The public-source verification and all four published loss ledgers passed. [Lead reconciliation](checks/lead_reconciliation.json) · [Sensitivity to equivalent evictions](checks/discovery_loss.json) · [Public-source verification](evaluation/verification.json)

The synthetic data-generating logit was additive in the supplied features. Its fixed all-input linear baseline changes the interpretation of the earlier apparent gain from search. The next experiment admits a new **pairwise interaction** beyond an already adapting all-input linear model. It compares the growing model with fixed linear, fixed sparse-interaction and full interaction models and charges both screening and prediction. All December prospective forecasts remain sealed and unscored. [Round-eight brief](../round_08/BRIEF.md)
