# When a directional split earns more exclusive hits

With two-block feedback, structural growth added **140.33 observed hits per seed** over a refitted root on the heterogeneous simulation (paired 95% interval 132.64–148.03). The corresponding gain using the true event probabilities on the issued schedules was 138.14. At Elliott Bay, growth covered **383 versus 379** identified events across 2,618 assignments per policy. Every compatible completion gives the same four-hit difference, all in 2025. With prompt feedback the two contrasts were +136.62 per seed and +27 observed public hits, with a full public range of +26 to +28. [Controlled results](../prototype/README.md) · [Public assessment](../evaluation/RESULTS.md) · [Independent synthesis](../SYNTHESIS.md)

| Question | Result |
|---|---|
| What is learned from a split? | Holding total discordance fixed makes the joint loss difference equal to the conditional direction loss difference on every complete hour. Best-child gain over a refitted parent combines discordance-weighted conditional mutual information with a change in the approximation error of the available leaf offsets. [Score identity](SCORES.md) · [Split proof](SPLITS.md) |
| Can the tree represent and discover the signal? | With opposite directional shifts across two groups, the population split gains 0.89008 expected hit per six-shift issue. For the two-sign interaction, the same gain is available with four leaves. Neither sign helps as the first split. A strictly improving split on another sign uses the depth needed to recover the interaction and leaves the entire exclusive ranking unchanged. The full interaction appeared in four of 24 delayed paths. [Capacity](CAPACITY.md) · [Original issued trees](HIDDEN_PATHS.md) |
| What does an approved split establish? | The gate compares against the frozen incumbent. The first delayed public split earned 9.69 confirmation nats, of which only 0.44 came from a split over the history-refitted parent. The two installed splits subsequently saved 11.13 nats over those parents on their first service months. On the uniform simulation, first-service splits cost 37.18 nats over the refitted parent. [Nomination experiment](NOMINATION.md) · [Original review audit](PARENT_AUDIT.md) |
| When is the gate calibrated? | A 10% upper-crossing bound applies to one fresh review if its block likelihood factors have conditional mean at most one under the incumbent. Within-hour dependence is compatible with a conditional direction test and with a geometric average of correctly specified busy-margin factors. Repeated tests, selected completeness and dependence between hours each need separate treatment. [Conditions and finite power examples](EVIDENCE.md) |
| When does an improved forecast change assignments? | The preferred direction follows the larger singleton mass. An hour must cross the budget cutoff to change which hours receive observers. A legal split can save 1.516 expected joint nats and lose 2.240 expected hits on the same 64 hours. Even correct busy marginals can induce the wrong hour under an independence assumption. [Decision proofs and counterexamples](DECISIONS.md) · [Joint-KL regret bound on 599,040 issued arm-panels](REGRET.md) |

The delayed fixed stump bank earned 592.79 controlled hits versus 591.25 for growth, with a paired grow-minus-bank interval of −8.23 to +5.15. On the public holdout the bank saved 28.79 additional joint nats over growth. The grow-minus-bank exclusive-hit range was −57 to +91. Growth also lost 7.25 hits to root refitting under a uniform directional shift. On Elliott Bay the tree scored 26,272 candidates against 308 for the root under delayed feedback. There were 2,663 observed discordances on 26,298 intended hours, including 169 south-only events. [Controlled comparisons and costs](../prototype/README.md) · [Public score, availability and cost audit](PUBLIC.md)

## Reproduce the checks

Run from the project root with its Python environment and the original simulation and public receipts present. Each script reads existing artifacts or uses finite fixtures. The nomination experiment prints the independently reproduced counts. The receipt records the successful checks and their output digests. [Verification receipt](verification.json)

```sh
r19=research/growth_coordination_20261120/round_19/theory
for script in "$r19"/check_*.py; do
    .venv/bin/python -B "$script" || exit 1
done
.venv/bin/python -B "$r19/check_decisions.py" --native
.venv/bin/python -B "$r19/check_nomination.py" | diff "$r19/nomination.json" -
```
