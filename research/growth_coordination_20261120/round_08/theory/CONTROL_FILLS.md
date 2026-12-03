# Admissions in the registered synthetic streams

All 24 parity runs admitted the true pair on its first complete post-change probe. The same runs admitted 14 other pairs. The linear and stationary controls admitted 19 and 21 interactions respectively, although their generating logits contained only main effects. All runs finished with at least one unused slot.

| Regime, 24 runs each | True admissions | False before / after onset | Runs with a false admission | Terminal occupied / unused slots | Completed reviews |
|---|---:|---:|---:|---:|---:|
| Parity | 24 | 4 / 10 | 12 | 38 / 58 | 4,554 |
| Linear | 0 | 4 / 15 | 13 | 19 / 77 | 4,588 |
| Stationary | 0 | 4 / 17 | 13 | 21 / 75 | 4,579 |

An admission is true only when it adds the generating pair A,B in the parity regime on or after visit 2,049. The 2,048-visit prefix shares the same labels and features across conditions within each seed. Its four false admissions therefore repeat across the three rows of the table. In the stationary regime, one admitted pair happened to be A,B. Its coefficient in that law is zero.

The parity pair received a complete 64-visit window in all 24 seeds. The inclusive count of post-change labels to admission ranged from **512 to 4,160**, with a median of **1,856**. Each control also tested the designated A,B IDs after onset in all 24 seeds. Those controls had 60 completed A,B reviews each, versus 24 for parity. A true pair that passes its first review becomes a resident and stops consuming further probes.

| Regime | Runs ending with 0 / 1 / 2 / 3 / 4 pairs |
|---|---|
| Parity | 0 / 12 / 10 / 2 / 0 |
| Linear | 11 / 8 / 4 / 1 / 0 |
| Stationary | 11 / 6 / 6 / 1 / 0 |

For comparison, one block under an exactly fair, fixed parent has false-admission probability 0.0036899643. In this replay, the parent learns its coefficients, receives a varying baseline, and makes repeated comparisons. The observed fraction of false admissions among reviews of a pair absent from the generating logit was 14/4,530 for parity, 19/4,588 for linear and 21/4,579 for stationary. The finite counts describe these trajectories. [Fair-parent calculation](CHECK.md)

## Verification

The independent replay regenerates the shuffled IDs, baseline, masks, and labels from the registered Python seeds. It fits the growing model from the 384 warm observations and recomputes all block likelihoods, decisions, and main and pair coefficient updates over 12,288 deployment visits. Across all 884,736 scored predictions the largest absolute difference from the issued growing probability was $3.34\times10^{-16}$. Every scheduled probe ID and every admission row and pair matched. The largest admission-score discrepancy was $7.11\times10^{-15}$ nats. The script verifies the three ledger hashes against the study receipt. Its model replay covers the growing arm; the comparison arms have their own study verification. [Registry](../prototype/PROTOCOL.md) · [Study receipt](../prototype/results.json) · [Replay script](check_control_fills.py)

Run from the project root.

```sh
.venv/bin/python -B research/growth_coordination_20261120/round_08/theory/check_control_fills.py
```
