# Would allowing arbitrary within-hour dependence change these reviews?

Doubling the evidence cutoffs preserved every original branch of both primary policies on both clocks. Across the six gated arms it changed **0 of 69 delayed reviews and 4 of 120 prompt reviews**. All four changes would retain the incumbent in place of an approved replacement. The 189 reviews include 141 replacements, 48 insertions or deletions, 12 terminal reviews and 11 reviews with no valid observations. These counts describe the original issued paths. [Published forecasts](../evaluation/panels.csv.gz) · [Native issue and release ledger](../evaluation/issues.jsonl.gz)

## Why double the log thresholds?

For an hour and a fixed null model, let \(r_N,r_S\) be the likelihood ratios of an alternative to that null for the valid northbound and southbound labels. Use ratio one for an excluded direction. Suppose that, conditional on all prior hours and the information fixed at issue, the null gives each included direction's Bernoulli marginal. This requires predictable inclusion or the same marginal property conditional on the observed mask. Then
\[
 E[\sqrt{r_N r_S}\mid\mathcal F_{h-1}]
 \le \sqrt{E[r_N\mid\mathcal F_{h-1}]E[r_S\mid\mathcal F_{h-1}]}\le1 .
\]
The direction labels may have arbitrary dependence within the hour. Iteration across hours gives \(E[\exp(G/2)\mid\text{opening information}]\le1\) on the monthly panel. Under correct incumbent marginals, thresholds \(2\log20\) on joint and removal gains bound each separate-rule departure probability by 1/20. Under correct cut marginals, \(2\log10\) on the incremental gain bounds nomination acceptance by 1/10. A standard single comparison uses \(2\log10\). These are per-review bounds under the stated sequential null. Monthly marginal calibration alone would leave dependence across hours unrestricted. [Review guarantee and counterexamples](GUARANTEES.md)

## Results on the original proposals

The table gives original replacement branch counts as nominee / cut / incumbent. “Changed” counts all original reviews whose branch differs after doubling every applicable threshold, including direct reviews and terminal qualifications.

| Policy | Delayed reviews | Delayed replacements, T/K/S | Changed | Prompt reviews | Prompt replacements, T/K/S | Changed |
|---|---:|---:|---:|---:|---:|---:|
| Standard joint | 12 | 2/0/6 | 0 | 22 | 6/0/14 | 0 |
| Strict joint | 12 | 2/0/6 | 0 | 22 | 6/0/14 | 1 |
| Separate with fallback | 11 | 1/1/3 | 0 | 21 | 3/3/5 | 0 |
| Separate without fallback | 12 | 0/0/8 | 0 | 19 | 3/0/14 | 1 |
| Protected two | 11 | 5/0/2 | 0 | 18 | 7/0/8 | 1 |
| Mutable one | 11 | 5/0/2 | 0 | 18 | 7/0/8 | 1 |

The four changes came from three distinct prompt comparisons. Each cell below gives **north / south** contributions in nats on the original validation month. All three tests originally chose the nominee. The same forecasts and labels at the doubled thresholds select the incumbent.

| Validation month and policy | Joint gain \(G(S,T)\) | Removal gain \(G(S,K)\) | Incremental gain \(G(K,T)\) | Binding comparison |
|---|---:|---:|---:|---|
| Dec 2023, strict joint | 3.239 / 1.735 | 5.802 / 6.961 | −2.563 / −5.225 | 4.974 < \(2\log20\) |
| May 2024, protected two and mutable one | 1.132 / 1.608 | 9.589 / −0.850 | −8.457 / 2.458 | 2.740 < \(2\log10\) |
| Aug 2024, separate without fallback | 10.573 / 6.540 | 12.648 / 1.410 | −2.074 / 5.130 | 3.055 < \(2\log10\) |

On the delayed **separate-with-fallback** path, the February 2024 fallback had removal gains **12.213 / 13.173** and incremental gains **−3.233 / −4.069**. Its September approved nominee had joint gains **1.359 / 9.822** and incremental gains **17.232 / 16.654**. On the prompt separate path, August's fallback had positive joint gains in both directions (**11.182 / 7.339**), while incremental gains were **−4.913 / 2.445**. It was a different proposal from the no-fallback review that month. Combining directions can hide opposing contributions even when the branch stays the same.

Every terminal review retained the incumbent at both settings. Eleven had an entirely missing December 2024 panel. The remaining terminal review was the delayed separate arm's November replacement, with 655 valid hours in each direction and a joint gain of −26.907 nats. The complete checker output retains all original decisions, directional valid counts, terminals, state IDs and directional gain components. It verifies the three published-file digests against the execution receipt and reconciles the recomputed gains and original decisions with every release. Changing one branch in a running learner would alter its subsequent states and proposals. This sensitivity provides no new deployed loss trajectory or empirical test of conditional calibration. [Execution receipt](../evaluation/execution_receipt.json) · [Read-only checker](check_directions.py)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_15/theory/check_directions.py --reviews
~~~
