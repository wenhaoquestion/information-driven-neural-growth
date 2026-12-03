# What earlier probes bought in the synthetic study

Every planted pair received a post-onset test on every seed under both policies. Early abandonment reduced the mean first-probe wait by about 1,000 visits at all three signal strengths. Its effect on acquisition depended on whether the terminal test could distinguish the interaction. All values use the released chronological archives. The study has 24 paired seeds per condition and 10,240 post-onset visits per seed. [Protocol](../prototype/PROTOCOL.md) · [Runnable audit](weak_audit.py) · [All seed results](weak_audit.json)

| Parity coefficient | Policy | Median wait to first test | Caught on first test | Ever caught | Post-onset true-pair attempts | Passed / reached age 64 | Capped / all misses |
|---|---|---:|---:|---:|---:|---:|---:|
| 1.8 | Early | 804 | 24/24 | 24/24 | 24 | 24/24 | 0/0 |
| 1.8 | Fixed duration | 2,368 | 24/24 | 24/24 | 24 | 24/24 | 0/0 |
| 0.75 | Early | 816.5 | 8/24 | 21/24 | 60 | 21/40 | 1/3 |
| 0.75 | Fixed duration | 2,368 | 13/24 | 15/24 | 37 | 15/37 | 1/9 |
| 0.35 | Early | 838.5 | 0/24 | 3/24 | 110 | 3/21 | 3/21 |
| 0.35 | Fixed duration | 2,368 | 2/24 | 3/24 | 54 | 3/54 | 3/21 |

The age-64 denominator selects surviving attempts. At 0.75, early abandoned 20 of 60 true-pair attempts across 11 seeds. One of those 20 would have crossed the admission threshold at nominal age 64 if continued on the recorded head forecasts. That seed, 90909, acquired the pair later. At 0.35, early abandoned 89 of 110 true-pair attempts across all 24 seeds. None of the 87 with complete continuations would have passed. Two continuations ended after the scoring horizon. Seventeen of the 24 early runs reached a terminal true-pair test at least once. At 1.8 there were no true-pair dismissals. These continuations answer a one-window question. Later search and training would change following a different admission.

| Condition | Early minus fixed-duration loss, mean nats | Approx. 95% Monte Carlo interval | Early wins / ties / losses | Spurious admissions, early / fixed |
|---|---:|---:|---:|---:|
| Parity 1.8 | −286.07 | [−476.90, −95.25] | 14 / 0 / 10 | 32 / 14 |
| Parity 0.75 | −37.96 | [−144.97, 69.05] | 11 / 0 / 13 | 29 / 20 |
| Parity 0.35, diagnostic | +4.70 | [−7.62, 17.01] | 8 / 2 / 14 | 38 / 23 |
| Linear 1.8 | +1.79 | [0.94, 2.64] | 3 / 2 / 19 | 39 / 15 |
| Stationary | +2.07 | [0.41, 3.74] | 6 / 1 / 17 | 38 / 19 |

At 1.8, the arm that first tested the pair also scored better on all 24 seeds. At 0.75, 13 seeds acquired under both policies, eight under early alone, two under fixed duration alone, and one under neither. Within the 13 acquisitions shared by both policies, early reached admission an average of 1,470 visits later and lost 90.35 nats per seed. All eight early-only acquisitions favored early, by 317.99 nats on average. Taking all 24 seeds together, early saved 823.33 post-onset visits without the served true term per seed, counting every remaining visit in a miss.

At 0.35, only one of the three acquisitions per arm occurred on the same seed. Two seeds acquired only under early, two only under fixed duration, and 19 under neither. Early spent 193.29 more visits without the served true pair per seed. The positive mean loss persisted when deleting any one seed (+0.57 to +7.99 nats), while the paired Monte Carlo interval includes both signs.
