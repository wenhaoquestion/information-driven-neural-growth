# When a paid challenger earns its serving slot

**Verdict for the lead.** Replacement can earn its discovery cost against a genuinely equal-budget fixed subset. It can still miss the full bank's loss target on the very same source. The implemented warm route always serves **three resident candidates plus the incumbent** and evaluates a fourth candidate solely as a challenger. Accepting it displaces a resident on the next visit. The fixed subset can spend all four candidate slots on predictions. The original routing tree remains fixed throughout. [Work units and policy](COST_CONTRACT.md) · [Lead protocol](../BRIEF.md)

**Finite theorem.** With 16 independent fair bits, a hidden useful index chosen uniformly after an uninformative warm-up, and labels matching that bit with probability \(\sigma(2)\), the actual 64-visit, \(\log10\)-margin policy saves **at least 249.36 expected cumulative nats** in 4,096 visits against any fixed four-feature subset selected from the warm history. It also loses **at least 4.81 expected nats** against the actual warmed 16-feature bank, or 0.001174 nats per visit. The first comparison counts the lost fourth serving slot, all probe visits, possible discovery failure or eviction, and mixture restarts. The second charges the dense arm for its own warm posterior. Neither assumes the identity is known when the subset is selected. [Derivation](DISCOVERY.md) · [Exact numerical bounds](check_guarantee.py)

## Independent finite check

Sixteen paired deployments covered every possible hidden index once. All used the same 256 balanced warm visits and 4,096 scored post-warm visits. Forecasts preceded labels. The null control reused the random inputs but made labels independent of every feature. The table gives mean signed differences over complete deployments. Negative favors the adaptive bank. [Prespecified check](CHECK_PROTOCOL.md) · [All seed-level results and timings](check_discovery.json)

| Source | Adaptive / fixed / full mean loss per visit | Adaptive − fixed, cumulative | Adaptive − fixed, per visit | Adaptive − full, cumulative | Adaptive − full, per visit | Within 0.001 of full? |
|---|---|---:|---:|---:|---:|---|
| One persistent hidden signal | 0.407006 / 0.617152 / 0.394693 | **−860.75885** | **−0.210146** | **+50.43465** | **+0.012313** | No |
| No signal | 0.693154 / 0.693147 / 0.693147 | +0.02677 | +0.00000654 | +0.02677 | +0.00000654 | Yes |

Discovery initially cost 0.00414 nats per visit against fixed selection over the first 128 selective visits. By the end, the adaptive bank served the useful bit on **16/16** streams and the fixed bank on **4/16**. Over the full horizon adaptive beat fixed on 15 paths and lost on one. Under the null, three replacements across the 16 paths bought no aggregate gain. The review margin has no lifetime error guarantee. Even a persistent useful feature can eventually be evicted. [Admission and retention](BLOCK_BOUND.md)

| Deployment work per path | Adaptive | Fixed four | Full sixteen |
|---|---:|---:|---:|
| Candidate forecasts | 16,384 | 16,384 | 65,536 |
| Candidate label updates | 16,384 | 16,384 | 65,536 |
| Probe-only forecasts and updates, included above | 4,096 each | 0 | 0 |
| Block reviews | 64 | 0 | 0 |
| Incumbent forecasts and updates | 4,096 each | 4,096 each | 4,096 each |
| Peak counted numeric state | 528 B | 504 B | 1,624 B |

Each sparse arm also paid for the same warm state (4,096 candidate updates) and ranked all 16 candidates before selecting four. The common input generator materialized all 16 bits. The check traced candidate reads and independently reconstructed fixed and dense losses from sufficient statistics, agreeing within \(3.64\times10^{-12}\) nats. The adaptive arm made 16,384 block-score additions beyond its served mixture arithmetic. This is equality of candidate forecasts and updates, with separate accounting for all other resources. [Reproducible check](check_discovery.py) · [Cost contract](COST_CONTRACT.md)

**Decision scope.** On the selective source, adaptive saved 49,152 forecast/update pairs against full and lost 50.43 nats. If a particular application priced only those pairs, the observed break-even price would be 0.001026 nats per saved pair. The study assumes no such exchange rate. Free access to predictive coordinates, prior knowledge of the hidden index, short-lived or diffuse structure, and the cost of acquiring all features change the comparison. A query-access lower bound applies only if unqueried coordinates cannot feed another uncharged learner. The registered prototype study and the exploratory real-stream replays answer separate empirical questions. [Information-access obstruction](OBSTRUCTION.md) · [Prototype protocol](../prototype/PROTOCOL.md)

An independent reconstruction from block counts also recovered the adaptive losses within \(3.87\times10^{-12}\) nats. Over the same realized segments, access to better experts saved 862.94537 nats on the selective streams, while mixture weighting cost 2.18653 nats relative to the fixed bank. On the null streams the entire 0.02677-nat difference came from mixture weighting. [Segment reconstruction](check_segments.py)

## Reproduce

Run from the project root. The first command emits the complete finite check, including machine-dependent timings. The second evaluates the two theorem bounds using the Python standard library.

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_06/theory/check_discovery.py
python3 -B research/growth_coordination_20261120/round_06/theory/check_guarantee.py
~~~
