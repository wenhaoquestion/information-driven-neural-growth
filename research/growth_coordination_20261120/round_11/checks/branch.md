# Keeping two learning paths after a growth decision

On the strong simulated shift the explicit pair beat the new factor on all 17 seeds where the gate correctly identified CD after onset. It saved 43.86 nats per such seed. On the other seven seeds the factor beat the explicit pair by 839.04 nats on average. On the weak shift the corresponding averages were 37.07 in favor of the explicit pair and 182.40 in favor of the factor. We independently recovered the actual gate from each saved 64-visit likelihood test, reconstructed the hidden coordinates from the seed, checked the shared rank-one prefix and rescored all 120 trajectories. The split was examined after inspecting the original totals. [Gate and cost attribution](attribution.md) · [Secondary analysis protocol](branch_protocol.md)

| Full-stream loss difference versus the selected factor, nats | Two-path likelihood mixture | Commit after 64 labels | Commit after 256 labels |
|---|---:|---:|---:|
| Strong disjoint, mean over 24 seeds | −31.42 | +8.48 | +92.19 |
| Weak disjoint, mean over 24 seeds | −27.57 | −5.17 | +1.50 |
| Linear change | −2.76 | −1.97 | −2.52 |
| Existing edge reverses sign | −46.35 | −21.00 | −7.73 |
| Stationary | −3.42 | −2.27 | −3.01 |
| Seattle 2023–2024, all 17,529 hours | −2.76 | −2.86 | −2.75 |

All three rules forecast from the equal-prior Bayesian mixture until their specified commitment time. The capped rules then keep their current higher-weight branch. For the full mixture, the product of its issued likelihoods equals the arithmetic mean of the two branches' likelihood products on that route. Its excess above the better complete branch is bounded by ln 2 per opened route. The bound held on every trajectory. It requires immediate feedback and continued training on each branch's own path. We verified it using pre-label mixture probabilities and an independent endpoint calculation. The capped rules lose this protection when a late signal invalidates their earlier choice.

On the strong law, keeping both learners required 249,984 dual-learner visits across 24 seeds. The 64- and 256-label caps needed 1,536 and 6,144. On the seven seeds that did not confirm CD after onset, committing at 256 cost 423.79 nats per seed relative to continuing the mixture. Seattle had a single birth followed by 1,620 visits. Both caps kept the explicit branch. The full mixture scored 2,277.78 nats, the unchanged rank-one head 2,276.82, and the fixed four-feature additive model 2,234.49. These are exact replays of issued forecasts. The counts quantify additional learner visits; elapsed time for a combined deployment was not measured. [Per-seed and per-route results](branch.json) · [Replay](branch.py)
