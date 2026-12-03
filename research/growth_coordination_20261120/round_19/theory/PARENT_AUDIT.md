# What did the approved splits add over refitting the same leaf?

On Elliott Bay’s two-block clock, the two conditional splits saved **11.13 nats** against their history-refitted parents in their first months of service, October and December 2024. The August confirmation alone gave the first split 9.69 nats against the incumbent, of which **only 0.44** came from splitting. In the delayed heterogeneous simulation, first-service structure saved 45.08 nats over 75 installations and improved the seed total in 19 of 24 seeds. Under the uniform shift, first-service structure **cost 37.18 nats**, even though the splits still beat their original incumbents by 23.21 nats in aggregate. These are observed paired losses on selected reviews and their first subsequent issues. [Public execution receipt](../evaluation/execution_receipt.json) · [Controlled archive manifest](../prototype/results/controlled.json)

## Three trees on the same rows

For each archived split nomination, S is the exact pre-edit incumbent, P keeps S’s topology and refits only the nominated leaf over all 11 offsets on the same four original history blocks, and T replaces that leaf by the two nominated children with their fixed offsets. P can equal S. The review adopted T when its evidence against S reached the registered upper threshold. For any fixed set of scored rows, the exact decomposition is

**L(S) − L(T) = [L(S) − L(P)] + [L(P) − L(T)].**

The first term measures the saving from recalibrating the old leaf. The second measures the additional saving from the split over that fitted parent. Each confirmation uses only the successive original shadow issues whose releases entered the review, with all their complete physical pairs. Discarded overlap issues do not contribute. The conditional arm sums direction log loss over discordant pairs. Its differences agree with four-state joint-loss differences over all complete pairs. The marginal arm sums one half the two binary marginal log losses per complete pair. Negative gains mean higher loss. The totals use nats and each review’s own data, so neither raw losses nor contrasts can be pooled across objectives to rank the arms.

First service uses the issue immediately after the decisive *release*, which is one or two block IDs after the decisive *panel* according to the clock. S, P and T use that issue’s common original q and features. T and P both have original first-service forecast tables. Only the counterfactual S at first service is reconstructed from its previously sealed tree. We verified all three against direct application of the frozen offsets where original arrays exist, checked that original confirmation S and service T equal the actually served forecasts, and reproduced every stage/closure total and every first-service parent contrast. Independent enumeration of the 11 parent refits on every approved split reproduced the ten-decimal winner with incumbent retention on ties. Selected confirmation gains include the selection threshold’s effect. First-service gains come from a later issue. Neither comparison estimates the full path under a policy that would have served P and continued searching from P. [Independent checker](check_parents.py) · [Frozen study design](../BRIEF.md)

## Elliott Bay

All eight upper crossings installed. Across both clocks and both growing arms, 30 archived split nominations closed with eight upper, six lower, fifteen horizon and one terminal-censored review. One delayed marginal closure reached its four-panel horizon at terminal release, and the prompt marginal closure at terminal release was censored. Neither supplied a first-service observation. All eight approved splits beat P on their confirmation data, six by at least ln 10. Six beat P on their first month of service. The prompt marginal gains over P totaled +9.59 on confirmation and −1.49 at first service. Each row pairs the three trees on the same local months.

| Delay | Objective | Used confirmation months | First service | Confirmation L(S) / L(P) / L(T) | Refit / split / total gain | Service L(S) / L(P) / L(T) | Refit / split / total gain |
|---:|---|---|---|---|---|---|---|
| 2 | conditional | 2024-08 | 2024-10 | 16.65 / 7.41 / 6.96 | 9.24 / 0.44 / 9.69 | 24.40 / 24.98 / 19.93 | -0.58 / 5.05 / 4.47 |
| 2 | conditional | 2024-10 | 2024-12 | 19.93 / 19.93 / 17.09 | 0.00 / 2.84 / 2.84 | 21.97 / 21.97 / 15.89 | 0.00 / 6.08 / 6.08 |
| 1 | conditional | 2024-07 | 2024-08 | 21.68 / 10.76 / 7.97 | 10.91 / 2.79 / 13.70 | 16.70 / 7.67 / 7.30 | 9.03 / 0.37 / 9.40 |
| 1 | conditional | 2024-12, 2025-01 | 2025-02 | 33.85 / 32.63 / 29.89 | 1.22 / 2.74 / 3.96 | 16.79 / 15.84 / 16.01 | 0.94 / -0.17 / 0.77 |
| 2 | marginal | 2023-03 | 2023-05 | 905.45 / 905.45 / 900.91 | 0.00 / 4.54 / 4.54 | 991.18 / 991.18 / 987.13 | 0.00 / 4.05 / 4.05 |
| 1 | marginal | 2023-01, 2023-02, 2023-03 | 2023-04 | 1381.96 / 1381.96 / 1378.78 | 0.00 / 3.18 / 3.18 | 1041.81 / 1041.81 / 1044.47 | 0.00 / -2.66 / -2.66 |
| 1 | marginal | 2023-12, 2024-01, 2024-02, 2024-03 | 2024-04 | 1538.04 / 1538.04 / 1533.66 | 0.00 / 4.38 / 4.38 | 134.63 / 134.63 / 134.60 | 0.00 / 0.03 / 0.03 |
| 1 | marginal | 2024-11 | 2024-12 | 198.92 / 198.05 / 196.03 | 0.87 / 2.02 / 2.89 | 310.23 / 309.00 / 307.86 | 1.24 / 1.14 / 2.38 |

## Controlled paths

The checker repriced 22,543 closed split nominations on the five registered laws, two clocks and 24 seeds. The ordinary conditional arm had 721 upper crossings (718 installed), the marginal arm 260 (259 installed) and the restricted named-predicate conditional diagnostic 135 (133 installed). The six terminal upper crossings contribute to confirmation and have zero future service. Their origins on the zero-based block clock were heterogeneous conditional (prompt, seed 91907, block 215), stationary conditional (delayed, seeds 91910 and 91922, blocks 214 and 215), interaction marginal (delayed, seed 91921, block 214) and interaction named (prompt, seeds 91908 and 91915, blocks 215 and 212). The root-only conditional, root-only marginal and fixed-topology gated arms proposed no splits. Warm-commissioned structures and the immediate arm have different admission rules.

The uniform-law marginal gate also admitted splits whose aggregate **confirmation** losses were worse than P’s, by 4.60 delayed and 4.92 prompt. None of the 49 delayed qualifications reached ln 10 against P, though all reached it against S. On the heterogeneous law, 36 of the 75 delayed conditional installations had zero or negative first-service split gain. The remaining events were large enough to yield the positive aggregate. The restricted diagnostic under interaction saved 40.21 nats at first service on the delayed clock, while the unrestricted conditional arm lost 5.84. That restricted arm has advance knowledge of the candidate predicates.

### Review and installation counts

“Paths” counts seeds with at least one effective installation. Each controlled cell has 24 possible paths. “Terminal” counts all closures on terminal release, including horizon and boundary closures. “Censored” is the subset that could not reach either boundary or the four-panel horizon. Upper minus installed counts terminal qualifications. The last three columns classify events by the extra gain L(P) − L(T). The named diagnostic had zero split nominations under uniform, volume and stationary on both clocks.

| Law | Delay | Arm | Nominated | Upper | Installed | Paths | Terminal | Censored | Confirm ≤0 | Confirm ≥ln 10 | First service ≤0 |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| public | 2 | conditional | 7 | 2 | 2 | 1 | 0 | 0 | 0 | 1 | 0 |
| public | 1 | conditional | 7 | 2 | 2 | 1 | 0 | 0 | 0 | 2 | 1 |
| public | 2 | marginal | 8 | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 0 |
| public | 1 | marginal | 8 | 3 | 3 | 1 | 1 | 1 | 0 | 2 | 1 |
| hetero | 2 | conditional | 779 | 75 | 75 | 24 | 17 | 6 | 14 | 39 | 36 |
| hetero | 1 | conditional | 938 | 90 | 89 | 24 | 13 | 8 | 14 | 46 | 46 |
| uniform | 2 | conditional | 908 | 81 | 81 | 24 | 21 | 9 | 28 | 16 | 50 |
| uniform | 1 | conditional | 1079 | 95 | 95 | 24 | 17 | 13 | 31 | 23 | 61 |
| interaction | 2 | conditional | 939 | 51 | 51 | 20 | 19 | 11 | 4 | 20 | 27 |
| interaction | 1 | conditional | 1230 | 75 | 75 | 23 | 16 | 15 | 10 | 24 | 47 |
| volume | 2 | conditional | 1024 | 48 | 48 | 17 | 16 | 9 | 11 | 8 | 31 |
| volume | 1 | conditional | 1264 | 73 | 73 | 19 | 16 | 14 | 14 | 27 | 57 |
| stationary | 2 | conditional | 987 | 61 | 59 | 19 | 18 | 6 | 10 | 18 | 35 |
| stationary | 1 | conditional | 1209 | 72 | 72 | 20 | 21 | 17 | 13 | 20 | 53 |
| hetero | 2 | marginal | 851 | 47 | 47 | 24 | 18 | 8 | 8 | 25 | 16 |
| hetero | 1 | marginal | 1070 | 53 | 53 | 24 | 19 | 10 | 11 | 24 | 25 |
| uniform | 2 | marginal | 831 | 49 | 49 | 24 | 18 | 13 | 22 | 0 | 33 |
| uniform | 1 | marginal | 997 | 61 | 61 | 24 | 18 | 16 | 30 | 1 | 34 |
| interaction | 2 | marginal | 978 | 11 | 10 | 6 | 23 | 12 | 0 | 3 | 5 |
| interaction | 1 | marginal | 1169 | 13 | 13 | 7 | 22 | 14 | 1 | 5 | 6 |
| volume | 2 | marginal | 959 | 2 | 2 | 1 | 23 | 12 | 2 | 0 | 1 |
| volume | 1 | marginal | 1205 | 11 | 11 | 7 | 23 | 15 | 1 | 1 | 7 |
| stationary | 2 | marginal | 973 | 7 | 7 | 5 | 24 | 13 | 2 | 1 | 4 |
| stationary | 1 | marginal | 1238 | 6 | 6 | 3 | 23 | 17 | 0 | 1 | 5 |
| hetero | 2 | named | 173 | 25 | 25 | 24 | 0 | 0 | 0 | 20 | 3 |
| hetero | 1 | named | 212 | 24 | 24 | 24 | 0 | 0 | 0 | 21 | 3 |
| interaction | 2 | named | 724 | 40 | 40 | 13 | 11 | 7 | 3 | 31 | 13 |
| interaction | 1 | named | 806 | 46 | 44 | 15 | 10 | 5 | 4 | 27 | 13 |

### Absolute losses and seed-level gains

The three gain columns within each cell always run **refit, split, total**. The final column gives each gain’s count of positive/zero/negative seed totals, in that same order. A seed with zero qualifying events has zero confirmation loss and gain. A seed with zero installed events has zero first-service loss and gain. The sign tolerance is 10⁻⁸ nat. Individual displayed terms are rounded independently to two decimals. The public rows represent one chronological path per clock. For the named diagnostic under uniform, volume and stationary, all six cells have zero losses/gains and 0/24/0 signs for every contrast.

| Law, delay, arm | Stages pooled | L(S) / L(P) / L(T) | Refit / split / total gain | Positive/zero/negative paths for refit · split · total |
|---|---|---|---|---|
| public 2 conditional | confirm | 36.58 / 27.34 / 24.05 | 9.24 / 3.29 / 12.53 | 1/0/0 · 1/0/0 · 1/0/0 |
| public 2 conditional | service | 46.37 / 46.95 / 35.82 | -0.58 / 11.13 / 10.55 | 0/0/1 · 1/0/0 · 1/0/0 |
| public 1 conditional | confirm | 55.53 / 43.39 / 37.86 | 12.13 / 5.53 / 17.67 | 1/0/0 · 1/0/0 · 1/0/0 |
| public 1 conditional | service | 33.48 / 23.51 / 23.31 | 9.97 / 0.20 / 10.17 | 1/0/0 · 1/0/0 · 1/0/0 |
| public 2 marginal | confirm | 905.45 / 905.45 / 900.91 | 0.00 / 4.54 / 4.54 | 0/1/0 · 1/0/0 · 1/0/0 |
| public 2 marginal | service | 991.18 / 991.18 / 987.13 | 0.00 / 4.05 / 4.05 | 0/1/0 · 1/0/0 · 1/0/0 |
| public 1 marginal | confirm | 3118.93 / 3118.06 / 3108.47 | 0.87 / 9.59 / 10.46 | 1/0/0 · 1/0/0 · 1/0/0 |
| public 1 marginal | service | 1486.67 / 1485.43 / 1486.93 | 1.24 / -1.49 / -0.26 | 1/0/0 · 0/0/1 · 0/0/1 |
| hetero 2 conditional | confirm | 3279.12 / 3179.94 / 3025.40 | 99.18 / 154.55 / 253.72 | 21/0/3 · 23/0/1 · 24/0/0 |
| hetero 2 conditional | service | 1496.13 / 1478.17 / 1433.09 | 17.96 / 45.08 / 63.03 | 16/0/8 · 19/0/5 · 20/0/4 |
| hetero 1 conditional | confirm | 4096.24 / 3987.33 / 3796.15 | 108.91 / 191.18 / 300.09 | 21/0/3 · 23/0/1 · 24/0/0 |
| hetero 1 conditional | service | 1725.76 / 1711.10 / 1684.73 | 14.66 / 26.37 / 41.03 | 17/0/7 · 17/0/7 · 20/0/4 |
| uniform 2 conditional | confirm | 3968.33 / 3739.23 / 3700.59 | 229.10 / 38.63 / 267.74 | 23/1/0 · 17/0/7 · 24/0/0 |
| uniform 2 conditional | service | 1632.29 / 1571.89 / 1609.07 | 60.39 / -37.18 / 23.21 | 18/1/5 · 6/0/18 · 14/0/10 |
| uniform 1 conditional | confirm | 4536.39 / 4324.67 / 4241.61 | 211.73 / 83.05 / 294.78 | 24/0/0 · 20/0/4 · 24/0/0 |
| uniform 1 conditional | service | 1889.29 / 1803.48 / 1840.09 | 85.81 / -36.61 / 49.20 | 23/0/1 · 5/0/19 · 21/0/3 |
| interaction 2 conditional | confirm | 2698.80 / 2636.08 / 2548.20 | 62.71 / 87.89 / 150.60 | 16/6/2 · 20/4/0 · 20/4/0 |
| interaction 2 conditional | service | 1102.82 / 1098.33 / 1104.17 | 4.49 / -5.84 / -1.35 | 11/6/7 · 10/4/10 · 10/4/10 |
| interaction 1 conditional | confirm | 4315.47 / 4206.25 / 4099.18 | 109.21 / 107.08 / 216.29 | 22/1/1 · 22/1/1 · 23/1/0 |
| interaction 1 conditional | service | 1592.10 / 1566.13 / 1591.00 | 25.97 / -24.87 / 1.11 | 19/1/4 · 8/1/15 · 13/1/10 |
| volume 2 conditional | confirm | 2068.53 / 1974.33 / 1921.97 | 94.20 / 52.35 / 146.55 | 17/7/0 · 15/7/2 · 17/7/0 |
| volume 2 conditional | service | 808.59 / 803.02 / 836.71 | 5.56 / -33.69 / -28.13 | 9/7/8 · 2/7/15 · 6/7/11 |
| volume 1 conditional | confirm | 3174.21 / 3067.23 / 2959.93 | 106.97 / 107.30 / 214.27 | 19/5/0 · 18/5/1 · 19/5/0 |
| volume 1 conditional | service | 1226.26 / 1209.15 / 1251.24 | 17.11 / -42.09 / -24.98 | 13/5/6 · 2/5/17 · 5/5/14 |
| stationary 2 conditional | confirm | 3153.99 / 3047.99 / 2976.72 | 106.00 / 71.27 / 177.27 | 18/5/1 · 18/5/1 · 19/5/0 |
| stationary 2 conditional | service | 1246.72 / 1231.07 / 1255.41 | 15.65 / -24.34 / -8.69 | 13/5/6 · 9/5/10 · 10/5/9 |
| stationary 1 conditional | confirm | 4188.18 / 4066.62 / 3969.23 | 121.57 / 97.39 / 218.95 | 20/4/0 · 19/4/1 · 20/4/0 |
| stationary 1 conditional | service | 1592.16 / 1584.78 / 1629.03 | 7.39 / -44.25 / -36.87 | 12/4/8 · 2/4/18 · 4/4/16 |
| hetero 2 marginal | confirm | 5466.11 / 5415.29 / 5330.58 | 50.82 / 84.71 / 135.53 | 19/1/4 · 24/0/0 · 24/0/0 |
| hetero 2 marginal | service | 1970.97 / 1966.17 / 1937.52 | 4.80 / 28.65 / 33.45 | 13/1/10 · 21/0/3 · 21/0/3 |
| hetero 1 marginal | confirm | 5954.95 / 5884.82 / 5794.71 | 70.13 / 90.11 / 160.24 | 20/1/3 · 24/0/0 · 24/0/0 |
| hetero 1 marginal | service | 2225.10 / 2225.00 / 2202.61 | 0.10 / 22.39 / 22.49 | 13/1/10 · 18/0/6 · 17/0/7 |
| uniform 2 marginal | confirm | 5928.29 / 5771.62 / 5776.22 | 156.66 / -4.60 / 152.07 | 24/0/0 · 12/0/12 · 24/0/0 |
| uniform 2 marginal | service | 2075.38 / 2022.62 / 2035.95 | 52.76 / -13.33 / 39.43 | 22/0/2 · 5/0/19 · 19/0/5 |
| uniform 1 marginal | confirm | 6954.82 / 6768.24 / 6773.16 | 186.58 / -4.92 / 181.65 | 24/0/0 · 10/0/14 · 24/0/0 |
| uniform 1 marginal | service | 2564.10 / 2509.20 / 2518.14 | 54.90 / -8.94 / 45.96 | 24/0/0 · 8/0/16 · 22/0/2 |
| interaction 2 marginal | confirm | 1350.54 / 1335.65 / 1322.20 | 14.89 / 13.45 / 28.34 | 6/18/0 · 7/17/0 · 7/17/0 |
| interaction 2 marginal | service | 432.46 / 432.45 / 432.37 | 0.01 / 0.07 / 0.09 | 2/18/4 · 3/18/3 · 3/18/3 |
| interaction 1 marginal | confirm | 1780.31 / 1772.57 / 1743.18 | 7.75 / 29.38 / 37.13 | 4/18/2 · 6/17/1 · 7/17/0 |
| interaction 1 marginal | service | 558.61 / 559.93 / 554.68 | -1.33 / 5.25 / 3.92 | 3/18/3 · 4/17/3 · 4/17/3 |
| volume 2 marginal | confirm | 325.30 / 319.56 / 319.98 | 5.75 / -0.42 / 5.33 | 1/23/0 · 0/23/1 · 1/23/0 |
| volume 2 marginal | service | 78.68 / 79.19 / 79.83 | -0.51 / -0.64 / -1.15 | 0/23/1 · 0/23/1 · 0/23/1 |
| volume 1 marginal | confirm | 1673.56 / 1655.32 / 1643.53 | 18.25 / 11.78 / 30.03 | 6/18/0 · 7/17/0 · 7/17/0 |
| volume 1 marginal | service | 437.94 / 434.95 / 435.24 | 2.99 / -0.29 / 2.70 | 5/18/1 · 3/17/4 · 4/17/3 |
| stationary 2 marginal | confirm | 981.83 / 968.46 / 963.69 | 13.37 / 4.78 / 18.15 | 5/19/0 · 3/19/2 · 5/19/0 |
| stationary 2 marginal | service | 304.66 / 306.38 / 308.48 | -1.72 / -2.10 / -3.82 | 2/19/3 · 2/19/3 · 2/19/3 |
| stationary 1 marginal | confirm | 739.05 / 725.03 / 717.87 | 14.02 / 7.16 / 21.18 | 3/21/0 · 3/21/0 · 3/21/0 |
| stationary 1 marginal | service | 257.06 / 255.17 / 259.21 | 1.89 / -4.04 / -2.14 | 2/21/1 · 0/21/3 · 1/21/2 |
| hetero 2 named | confirm | 1137.53 / 1136.03 / 1037.62 | 1.51 / 98.41 / 99.92 | 9/7/8 · 24/0/0 · 24/0/0 |
| hetero 2 named | service | 517.23 / 519.99 / 481.50 | -2.75 / 38.48 / 35.73 | 6/7/11 · 21/0/3 · 20/0/4 |
| hetero 1 named | confirm | 1159.15 / 1166.24 / 1070.38 | -7.08 / 95.85 / 88.77 | 8/5/11 · 24/0/0 · 24/0/0 |
| hetero 1 named | service | 535.58 / 539.26 / 487.71 | -3.68 / 51.56 / 47.88 | 8/5/11 · 21/0/3 · 20/0/4 |
| interaction 2 named | confirm | 1803.16 / 1782.03 / 1672.62 | 21.14 / 109.41 / 130.54 | 12/11/1 · 13/11/0 · 13/11/0 |
| interaction 2 named | service | 824.00 / 820.09 / 779.88 | 3.91 / 40.21 / 44.12 | 7/11/6 · 12/11/1 · 12/11/1 |
| interaction 1 named | confirm | 2287.19 / 2258.45 / 2134.61 | 28.74 / 123.83 / 152.58 | 12/8/4 · 15/8/1 · 16/8/0 |
| interaction 1 named | service | 923.84 / 927.45 / 883.30 | -3.61 / 44.15 / 40.54 | 8/9/7 · 12/9/3 · 13/9/2 |

The checker verifies the public CSV/JSONL hashes in the execution receipt and all ten controlled NPZ/JSONL hashes in the runtime-linked manifest. Run `.venv/bin/python -B research/growth_coordination_20261120/round_19/theory/check_parents.py` from the workspace root. It reads the original forecasts and outcomes. It issues no forecasts and calls no learner.
