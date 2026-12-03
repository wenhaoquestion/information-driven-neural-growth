# First effective forecasts on Round 15 standard replacement reviews

Every standard joint-gate replacement review on the add-then-retire-original law contributes once. At release, each alternative chooses the incumbent S, proposed replacement T, or the common subset K. Only then is its choice evaluated on the one subsequent issue at which it could first serve. Terminal reviews have zero exposure. All cumulative differences below are nats per seed, including decisions where the forecasts agreed. Intervals are paired means ±1.96 standard errors over the 24 original seeds.

| Delay | Alternative minus standard | Nonterminal / total reviews | Valid next cases | Changed decisions | Observed difference [95% interval] | Conditional expected difference | Seed wins / ties / losses |
|---:|---|---:|---:|---:|---:|---:|---:|
| 2 | Stricter joint | 1,260 / 1,284 | 80,640 | 84 | -0.82 [-3.03, +1.39] | +0.75 | 14 / 0 / 10 |
| 2 | Separate, no fallback | 1,260 / 1,284 | 80,640 | 216 | +5.63 [+3.14, +8.12] | +4.75 | 5 / 0 / 19 |
| 2 | Separate, with fallback | 1,260 / 1,284 | 80,640 | 327 | -13.70 [-17.58, -9.82] | -13.73 | 23 / 0 / 1 |
| 1 | Stricter joint | 2,252 / 2,273 | 144,128 | 151 | +0.84 [-1.40, +3.09] | +0.86 | 12 / 0 / 12 |
| 1 | Separate, no fallback | 2,252 / 2,273 | 144,128 | 362 | +3.70 [+0.07, +7.33] | +5.21 | 9 / 0 / 15 |
| 1 | Separate, with fallback | 2,252 / 2,273 | 144,128 | 532 | -23.71 [-27.76, -19.65] | -22.66 | 24 / 0 / 0 |

## Which choices account for the difference?

The first five rows within each clock partition the full fallback-versus-standard contrast. The last two rows regroup the same opportunities by whether the added signed coefficient is part of the true law on the next issue. Each subgroup contributes its loss sum divided by all 24 seeds.

| Delay | Decision or truth class | Service issues | Differing decisions | Observed contribution | Conditional expected contribution |
|---:|---|---:|---:|---:|---:|
| 2 | Choices agree | 933 | 0 | +0.00 | +0.00 |
| 2 | Delete when standard retained S | 111 | 111 | -7.22 | -6.85 |
| 2 | Delete when standard selected T | 132 | 132 | -7.32 | -7.85 |
| 2 | Retain S after failure on the raised joint threshold | 51 | 51 | -0.58 | +0.74 |
| 2 | Retain S after passing the raised threshold and failing the increment | 33 | 33 | +1.43 | +0.23 |
| 2 | New signed coefficient true on next issue | 54 | 6 | +0.28 | +0.35 |
| 2 | New signed coefficient false on next issue | 1,206 | 321 | -13.98 | -14.07 |
| 1 | Choices agree | 1,720 | 0 | +0.00 | +0.00 |
| 1 | Delete when standard retained S | 170 | 170 | -9.94 | -10.47 |
| 1 | Delete when standard selected T | 215 | 215 | -14.42 | -13.03 |
| 1 | Retain S after failure on the raised joint threshold | 93 | 93 | +1.06 | +0.80 |
| 1 | Retain S after passing the raised threshold and failing the increment | 54 | 54 | -0.40 | +0.04 |
| 1 | New signed coefficient true on next issue | 62 | 11 | +0.61 | +0.66 |
| 1 | New signed coefficient false on next issue | 2,190 | 521 | -24.31 | -23.32 |

At delay 2, raising the joint threshold alone contributed -0.82 nats per seed. Adding the incremental test while retaining S on rejection contributed +6.45 more. Allowing deletion when the replacement failed contributed -19.33 relative to that no-fallback choice.

At delay 1, raising the joint threshold alone contributed +0.84 nats per seed. Adding the incremental test while retaining S on rejection contributed +2.86 more. Allowing deletion when the replacement failed contributed -27.41 relative to that no-fallback choice.

## Chronology, expense and scope

The standard choice equalled its recorded decision on all 3,557 reviews. On each of 3,512 distinct first-service panels its selected full-ID state equalled the archived state, and the probabilities matched to 1.1e-16. The prospective decisions used only the review’s settled labels. The conditional expected score uses the original generator probabilities at the next issue’s realized inputs.

Compared with issuing only the standard incumbent and proposed replacement, reconstructing the common subset on all reviews adds 227,648 case forecasts, 227,328 signed term–row products and 227,648 settled row losses. The offline audit computed 674,304 case forecasts for the three possible next states. Those forward evaluations use archived inputs and contribute no search or historical reranking cost. Allocation and timing for actual continuously running policies are separate from these logical counts.

Choosing an alternative here changes this single issue only. A full policy taking that edit could have different later incumbents, nominations and review opportunities. This audit estimates neither the cumulative effect of that alternative path nor its deployment cost. [Registered estimand](next_issue.md) · [Summary, seed intervals and digests](next_issue_controlled_r15.json) · [Every review](next_issue_controlled_r15_reviews.csv.gz) · [Reproduction](next_issue_controlled.py)

The independently evolving fallback and standard policies accumulated -121.05 nats per seed at delay two and -127.44 at delay one for fallback minus standard over all 12,288 issued cases per seed. Those full-path totals include subsequent decisions on different histories. The difference between a full-path total and this fixed-opportunity total has no unique attribution to later service. [Registered full-policy results](../prototype/results/summary.json)
