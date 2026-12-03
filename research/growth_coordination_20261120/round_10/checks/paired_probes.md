# Did the compression error change which Seattle tests passed?

The compressed and exact rankings chose different pairs for **241 of 268** completed 64-hour tests when both ranked the same previous forecasts. Only four of those disagreements changed whether the next test qualified for admission. Two favored each selector. The other 237 disagreements ended with both candidates rejected. Across all 268 tests each selector qualified three candidates on this shared history. The separately deployed exact policy qualified two, since an earlier different admission changes its later forecasts and search. [Prespecified comparison](paired_probes_protocol.md) · [Every nomination and closing score](paired_probes.json)

| At the end of a 64-visit test | Exact nominee failed | Exact nominee passed |
|---|---:|---:|
| Compressed nominee failed | 263 | 2 |
| Compressed nominee passed | 2 | 1 |

There were 279 nominations on 11 routes. All received a first subsequent observation. Eleven windows were incomplete at the end of 2022 and were excluded from the pass table. Across completed windows the sum of the candidate mixtures' log likelihoods relative to the served forecast was 28.95 nats lower for compressed choices. This measures shadow forecasts during confirmation. The loss actually incurred by the model depends on the probabilities it served, including what a newly added term learned later.

The reconstructed serving losses on 17,516 hours were 2,441.007 nats for compressed nomination, 2,443.967 for the original sequential scan, 2,439.527 for exact nomination, and 2,422.081 for the fixed four-feature additive correction. Thus compressed saved **2.961 nats** against sequential scanning and cost **18.925 nats** against the best fixed forecast among the 14 registered policies. Measured forecast and update times were 35.32 µs for compressed, 30.18 for scanning, 33.13 for exact, and 6.30 for the four-feature correction. At alert probability 0.50 compressed changed six actions relative to the sequential scan, with two fewer misses and two extra false alarms. Across the full study it reported 508 false alarms and 543 misses. The archive comparison assumes hourly access to counter readings. [All policies and decisions](../evaluation/results.json) · [Measured time](../evaluation/timing.json) · [Uncertainty on expected loss](public_risk.md) · [Data availability](availability.md)

The audit matched the published ledger digest and joined each timestamp and outcome to the source-derived input. It reconstructed the full residual matrix from the compressed arm’s own issued probabilities, decoded the compressed ranking directly from that matrix, applied the original exclusions and matched every nomination. Each nominee's five likelihood components started afresh on the next route visit. All served loss totals and the compressed arm’s actual closings reconciled. Every new comparison starts from the same recorded serving state. Extended alternative training paths require a separate replay. [Reproduction script](paired_probes.py)

```sh
.venv/bin/python -B research/growth_coordination_20261120/round_10/checks/paired_probes.py
```
