# How much native gain occurred beyond the reach of a recent switch?

On the delayed common-then-subgroup simulation, the original guarded policy gained **14.256 held-out nats per seed** over the unguarded policy. On issues with no reachable disagreement among the preceding three decision times, including the current issue, this gain was **13.859 nats on guarded prefixes and 14.245 on unguarded prefixes**. Each figure is an exact signed contribution from decisions at least three issues old *on those issues*. Older decisions can also help or hurt on issues with recent disagreements. Their total contribution over the full deployment remains unidentified by this check. [Registered decomposition](../BRIEF.md) · [Numerical summary](time_support.json)

## Where the gains occurred

G is the guarded rule and U the unguarded rule. On each native prefix we recorded the first issue that could serve a different decision if the other rule were applied at closure. The covered set is the union of that issue and the next two. Even when two such windows overlap, each issue and held-out reading enters its subset once. All gains below are U loss minus G loss. Counts span 24 seeds. Gains are means of the 24 seed totals, in natural-log nats. The generating-law column scores the archived true A probability on exactly the same held-out rows. [Seed, phase and class totals](time_support.seeds.csv) · [Individual issues and most recent switch ages](time_support.issues.csv.gz)

| Feedback delay | Native prefix | Different decisions, T→P / T→I | Covered issues / 4,608 | Held-out readings, covered / uncovered | Covered gain | Uncovered gain | Covered / uncovered expected gain |
|---|---|---:|---:|---:|---:|---:|---:|
| 2 issues | G | 48 / 9 | 169 | 2,735 / 70,838 | +0.397 | +13.859 | +0.490 / +14.273 |
| 2 issues | U | 38 / 12 | 148 | 2,343 / 71,230 | +0.011 | +14.245 | +0.343 / +14.420 |
| 1 issue | G | 47 / 17 | 180 | 2,867 / 70,706 | +1.022 | +12.102 | +0.743 / +12.973 |
| 1 issue | U | 45 / 14 | 170 | 2,699 / 70,874 | +0.492 | +12.632 | +0.668 / +13.048 |

Both partitions recover the same native per-seed full gain for a given clock. The full observed and expected means are +14.256 and +14.763 nats for delayed feedback, and +13.124 and +13.716 for prompt feedback. Among delayed seeds, uncovered observed gains were positive / tied / negative on 18 / 2 / 4 guarded prefixes and 16 / 2 / 6 unguarded prefixes, with ties within 10⁻¹⁰ nats. Different partitions can put different signs on the same seed’s uncovered subtotal. [Machine-readable summary](time_support.json)

| Feedback delay | Native prefix | Stable issues 24–55 | Common shift 56–119 | Subgroup shift 120–215 |
|---|---|---:|---:|---:|
| 2 issues | G | +0.056 / +0.051 | +2.070 / +2.252 | +11.733 / +11.971 |
| 2 issues | U | +0.126 / +0.044 | +2.072 / +2.445 | +12.047 / +11.932 |
| 1 issue | G | +0.297 / +0.358 | +6.179 / +6.033 | +5.626 / +6.582 |
| 1 issue | U | +0.244 / +0.276 | +6.460 / +6.158 | +5.928 / +6.614 |

The phase table gives uncovered observed / expected mean gains. Phase follows the **outcome issue**. A disagreement near a phase boundary can cover outcomes in the following phase. The two clocks and prefix orders reuse the same 73,573 physical seed–issue–row targets. [Original simulation manifest](../../round_22/prototype/results/controlled.json)

## Why an uncovered outcome isolates older decisions

Fix one seed, one clock, one prefix rule and an outcome on issue s. Let Δ(t,s) be the difference in its loss between adjacent hybrids when the switch occurs at t, oriented toward G as in the registration. Telescoping over all switch times gives the native endpoint difference at that outcome. This is a pointwise identity for either binary label, so averaging under the archived generating probability also preserves it.

For t>s, adjacent hybrids share every decision that could influence s, hence Δ(t,s)=0. At t≤s, the two histories up to the disposition at t agree. If both rules choose the same operational state there, the subsequent common rule receives the same tree, pending reviews, buffers and original inputs. Its forecasts coincide by induction. Both native policies use the same parent computation, review stopping rules and fallback. Their only forecasting difference on a common history is the extra split-over-parent condition at a split closure. The first-service records locate its first possible effect even when the selected action retains the incumbent and no installation ID exists. [Original gate implementation](../../round_22/prototype/gate_head.py) · [Original decision and service ledger](../../round_22/prototype/results/common_subgroup_permanent.jsonl.gz)

For an uncovered s, no nonzero Δ(t,s) is possible at t=s, s−1 or s−2. Its entire native gain therefore equals the sum for t≤s−3. Before the first disagreement, the native forecasts were bit-identical at every row. On covered issues the native gain can contain both recent and older terms, including terms of opposite signs. Adding all uncovered gains leaves the signed older terms on covered issues unknown. Neither the near-versus-later comparison nor the role of subsequent searches follows from the uncovered subtotal alone.

## Receipt and timing checks

The adapter verified the archived arrays and review file against the Round 22 manifest, regenerated each assessment mask, and checked every nonterminal split’s first eligible issue against its release and native I/P/T service receipt, including retained incumbents. The chosen receipt probability vector matched the native endpoint exactly on every row. All 230 reachable disagreements had three available future issues. Terminal split reviews numbered 21 / 5 on delayed G / U and 19 / 6 on prompt G / U. None contributed a future issue. The maximum covered-plus-uncovered reconciliation error was 2.14×10⁻¹⁴ nats. Independent comparisons against Round 22 full and post-change seed totals agreed within 5.33×10⁻¹⁴ nats across both clocks, prefixes and class scores. The calculation used original simulation records only and performed zero fits or suffix deployments. [Reproducible script](time_support.py) · [Round 22 endpoint comparator](../../round_22/checks/primary_controlled.json)

Run `.venv/bin/python -B research/growth_coordination_20261120/round_23/checks/time_support.py` from the repository root to regenerate the numerical and per-issue outputs.
