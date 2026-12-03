# Which crossed residuals use an interaction?

**On the delayed interaction law, permitting nonadditive offsets on the direct learner’s already selected pair gained 239.85 held-out nats per seed** [232.87, 246.83]. All 24 seeds improved. The expected gain under the generating law was 243.89 nats [240.49, 247.29]. Across all 192 scored issues, the factual direct learner gained 250.15 nats per seed over the bare bank. The matched additive correction accounted for 10.30 nats and the remaining 239.85 came from the unrestricted four-cell fit. [Preregistered endpoint](offset_interaction.md) · [Per-seed and per-installation results](offset_interaction.json)

All 24 first direct pair admissions selected the planted features 0 and 1. The 24 admissions and 43 later accepted refits produced 67 nonadditive crossed states. The exact signed finite difference ranged from +1.5 to +4.5 logits over those states. They served 3,588 blocks; the remaining 1,020 blocks used the zero residual. Among the 67 constrained alternatives, 32 used two additive main effects, 30 depended only on the first feature and five only on the second. The whole-window gain was 123.05 nats per seed on quiet readings and 116.80 on busy readings. It was 0.07779 nat per original withheld reading (73,998 readings) and 0.09987 per reading under crossed service (57,639). [Recorded states, feature IDs, offsets and scores](offset_interaction.json)

On the first issue served after the structural admission, 22 of 24 direct states beat their matched additive alternative and two lost. The mean first-issue gain was 1.50 nats across the 24 seeds (1.52 expected). Across full service spans including later refits, 66 of 67 states gained and one lost. Those 67 spans share 24 streams; uncertainty estimates use the seed as the replicate.

### Both learners and all registered laws

Each row reports nats per seed, including seeds with no crossed service. Positive increments favor the factual correction over the constrained additive alternative. Intervals are paired means ±1.96 seed standard errors.

| Law, feedback delay | Learner | Seeds with crossed service | Bank to additive gain | Increment from unrestricted cells [95% interval] | Expected increment | Positive / tied / negative seeds |
|---|---|---:|---:|---:|---:|---:|
| Interaction, 2 | Direct | 24 | +10.30 | +239.85 [232.87, 246.83] | +243.89 | 24 / 0 / 0 |
| Interaction, 2 | Staged | 23 | +7.31 | +158.03 [136.47, 179.59] | +162.09 | 23 / 1 / 0 |
| Interaction, 1 | Direct | 24 | +10.82 | +227.08 [197.55, 256.61] | +231.36 | 22 / 0 / 2 |
| Interaction, 1 | Staged | 24 | +5.95 | +163.63 [135.21, 192.04] | +167.73 | 23 / 0 / 1 |
| Main effect, 2 | Direct | 5 | −0.75 | −1.09 [−2.39, +0.20] | −0.97 | 1 / 19 / 4 |
| Main effect, 2 | Staged | 4 | +3.64 | −0.49 [−1.29, +0.31] | −0.58 | 1 / 20 / 3 |
| Stationary, 2 | Direct | 1 | −0.41 | −0.30 [−0.90, +0.29] | −0.07 | 0 / 23 / 1 |
| Stationary, 2 | Staged | 1 | −0.62 | +0.04 [−0.04, +0.13] | +0.001 | 1 / 23 / 0 |

As an additional paired accounting, the delayed direct learner’s 84.82-nat advantage over staged separates into 81.82 nats [58.64, 105.00] from their difference in nonadditive increments and 2.99 [−2.03, +8.02] from the difference between the matched additive forecasts. Exposures differ: staged served 2,346 crossed blocks and had one seed with no pair. This calculation preserves the pair selected and the service dates of each factual arm; it does not assign the entire advantage to effect size independently of discovery timing.

In prompt seed 92405, the direct arm selected features 5 and 6, and later served a four-cell tuple that depended solely on feature 5 for 128 blocks. Its whole-window increment over the additive comparison was −4.37 nats. Prompt seed 92417 selected 0 and 11 and lost 4.40 nats. The controlled primary had no such feature-selection errors. Every initial pair admitted on the main-effect and stationary controls had a nonzero finite difference, showing why the classification also needs a held-out outcome comparison.

## Comparator and measurement

On each originally selected feature pair, the diagnostic preserves the nomination's four released blocks, their as-issued bank probabilities and their known A readings. It finds the lowest penalized Bernoulli loss among every additive tuple reachable on the native grid. There are 555 such tuples among 14,641 possible four-cell surfaces. Both alternatives pay ½Σd² over the same four cells, including four payments if all coordinates equal the same nonzero constant. The existing policy selected the pair, fitted the factual state and determined its service dates. Both forecasts then use the identical updating bank on future targets until the next actual replacement. Outside crossed service they issue the same probability. The diagnostic never changes a nomination, refit, approval, bank update or forecast ledger. [Preregistered comparison](offset_interaction.md) · [Executable fixture and scorer](offset_interaction.py)

The signed finite difference D = d₀₀ − d₀₁ − d₁₀ + d₁₁ is computed in exact grid units. D≠0 identifies nonadditivity **in the correction to the bank logit**. A given corrected probability can still rise or fall when the bank changes, even with a frozen tuple. The two-feature additive restriction retains a global shift and both main effects compatible with the grid. This is a comparison on the selected pair and service span; a separately deployed additive-only search could reach different pairs or service dates.

The delayed direct diagnostic evaluated 37,185 additive tuple objectives (555 for each of 67 effective pair states). The 12,725 known historical row visits required 139,975 row-by-grid log losses. The reconstructed factual probabilities on every delayed primary crossed span matched the issued ones bit-for-bit. The output pins each original case and event archive and lists each fit history, support count, both objectives, first-service commitment and both offset tuples. Run `.venv/bin/python -B research/growth_coordination_20261120/round_24/checks/offset_interaction.py` from the project root, or add `--fixture` for the deterministic parity and grid checks. [Executable scorer](offset_interaction.py) · [Original archive manifest](../prototype/results/controlled.json)
