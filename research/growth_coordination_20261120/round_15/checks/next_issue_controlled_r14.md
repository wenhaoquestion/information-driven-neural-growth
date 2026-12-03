# First effective forecasts on Round 14 standard replacement reviews

Every standard joint-gate replacement review on the add-then-retire-original law contributes once. At release, each alternative chooses the incumbent S, proposed replacement T, or the common subset K. Only then is its choice evaluated on the one subsequent issue at which it could first serve. Terminal reviews have zero exposure. All cumulative differences below are nats per seed, including decisions where the forecasts agreed. Intervals are paired means ±1.96 standard errors over the 24 original seeds.

| Delay | Alternative minus standard | Nonterminal / total reviews | Valid next cases | Changed decisions | Observed difference [95% interval] | Conditional expected difference | Seed wins / ties / losses |
|---:|---|---:|---:|---:|---:|---:|---:|
| 2 | Stricter joint | 1,288 / 1,310 | 82,432 | 98 | +0.29 [-2.29, +2.86] | +1.28 | 10 / 0 / 14 |
| 2 | Separate, no fallback | 1,288 / 1,310 | 82,432 | 225 | +7.67 [+3.82, +11.52] | +5.01 | 6 / 0 / 18 |
| 2 | Separate, with fallback | 1,288 / 1,310 | 82,432 | 340 | -14.07 [-18.52, -9.62] | -14.06 | 24 / 0 / 0 |
| 1 | Stricter joint | 2,244 / 2,260 | 143,616 | 112 | -0.09 [-1.88, +1.70] | +1.18 | 13 / 0 / 11 |
| 1 | Separate, no fallback | 2,244 / 2,260 | 143,616 | 342 | +4.78 [+1.51, +8.04] | +5.24 | 9 / 0 / 15 |
| 1 | Separate, with fallback | 2,244 / 2,260 | 143,616 | 527 | -23.87 [-28.65, -19.10] | -24.00 | 24 / 0 / 0 |

## Which choices account for the difference?

The first five rows within each clock partition the full fallback-versus-standard contrast. The last two rows regroup the same opportunities by whether the added signed coefficient is part of the true law on the next issue. Each subgroup contributes its loss sum divided by all 24 seeds.

| Delay | Decision or truth class | Service issues | Differing decisions | Observed contribution | Conditional expected contribution |
|---:|---|---:|---:|---:|---:|
| 2 | Choices agree | 948 | 0 | +0.00 | +0.00 |
| 2 | Delete when standard retained S | 115 | 115 | -7.76 | -7.28 |
| 2 | Delete when standard selected T | 125 | 125 | -7.23 | -7.80 |
| 2 | Retain S after failure on the raised joint threshold | 54 | 54 | -0.33 | +0.85 |
| 2 | Retain S after passing the raised threshold and failing the increment | 46 | 46 | +1.24 | +0.17 |
| 2 | New signed coefficient true on next issue | 87 | 9 | +0.80 | +0.51 |
| 2 | New signed coefficient false on next issue | 1,201 | 331 | -14.87 | -14.57 |
| 1 | Choices agree | 1,717 | 0 | +0.00 | +0.00 |
| 1 | Delete when standard retained S | 185 | 185 | -11.17 | -11.56 |
| 1 | Delete when standard selected T | 219 | 219 | -13.41 | -13.45 |
| 1 | Retain S after failure on the raised joint threshold | 56 | 56 | +0.52 | +1.01 |
| 1 | Retain S after passing the raised threshold and failing the increment | 67 | 67 | +0.18 | -0.00 |
| 1 | New signed coefficient true on next issue | 73 | 8 | +0.20 | +0.47 |
| 1 | New signed coefficient false on next issue | 2,171 | 519 | -24.07 | -24.47 |

At delay 2, raising the joint threshold alone contributed +0.29 nats per seed. Adding the incremental test while retaining S on rejection contributed +7.39 more. Allowing deletion when the replacement failed contributed -21.74 relative to that no-fallback choice.

At delay 1, raising the joint threshold alone contributed -0.09 nats per seed. Adding the incremental test while retaining S on rejection contributed +4.87 more. Allowing deletion when the replacement failed contributed -28.65 relative to that no-fallback choice.

## Chronology, expense and scope

The standard choice equalled its recorded decision on all 3,570 reviews. On each of 3,532 distinct first-service panels its selected full-ID state equalled the archived state, and the probabilities matched to 1.1e-16. The prospective decisions used only the review’s settled labels. The conditional expected score uses the original generator probabilities at the next issue’s realized inputs.

Compared with issuing only the standard incumbent and proposed replacement, reconstructing the common subset on all reviews adds 228,480 case forecasts, 228,288 signed term–row products and 228,480 settled row losses. The offline audit computed 678,144 case forecasts for the three possible next states. Those forward evaluations use archived inputs and contribute no search or historical reranking cost. Allocation and timing for actual continuously running policies are separate from these logical counts.

Choosing an alternative here changes this single issue only. A full policy taking that edit could have different later incumbents, nominations and review opportunities. This audit estimates neither the cumulative effect of that alternative path nor its deployment cost. [Registered estimand](next_issue.md) · [Summary, seed intervals and digests](next_issue_controlled_r14.json) · [Every review](next_issue_controlled_r14_reviews.csv.gz) · [Reproduction](next_issue_controlled.py)
