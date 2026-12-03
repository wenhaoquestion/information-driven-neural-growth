# A joint-loss guarantee for expected exclusive hits

Small *absolute* joint KL error to the true law guarantees small expected decision regret. On the delayed heterogeneous archive the growing conditional tree left **13.22 expected hits** below the true-probability oracle over the 160 changed issues, compared with **151.69** for root-only refitting. The fixed stump bank left **9.21**. On the hidden interaction, the growing tree left **132.69**. These are expected hits on the original issued feature panels with each policy's original assignments, averaged over 24 seeds. [Read-only checker](check_regret.py) · [Original decisions and state order](../prototype/ANALYSIS_API.md)

## Proof for one frozen issue

Condition on the issue information and features. Let \(\theta_i\) be the true four-state distribution on hour \(i\), and \(q_i\) the forecast distribution. Let \(S_*\) maximize the sum of the true exclusive-event probabilities over the feasible \(K\) assignments and \(S_q\) maximize the sum of the forecast probabilities. Each direction-hour contributes its singleton mass. Write \(D_i=D_{\rm KL}(\theta_i\Vert q_i)\). For either direction \(j\), coarsen the four states to “state \(j\)” and its complement. The log-sum inequality and binary KL curvature give

\[
D_i \ge {\rm kl}(\theta_{ij}\Vert q_{ij}) \ge 2(\theta_{ij}-q_{ij})^2.
\]

For the second step, the binary KL as a function of its first argument has value and derivative zero at equality and second derivative \(1/[t(1-t)]\ge4\). Let \(n_i\) count assignments of hour \(i\) in the symmetric difference \(S_*\triangle S_q\). It is zero, one, or two. Optimality for \(q\) and Cauchy–Schwarz yield

\[
\begin{aligned}
0\le R_{\rm hit}
&=\sum_{ij\in S_*}\theta_{ij}-\sum_{ij\in S_q}\theta_{ij}\\
&\le\sum_{ij\in S_*\triangle S_q}|\theta_{ij}-q_{ij}|\\
&\le\sqrt{(\sum_i n_i)(\sum_i n_iD_i)/2}
 \le \sqrt{2K\sum_iD_i}.
\end{aligned}
\]

The square-root bound uses \(\sum_i n_i\le2K\) and \(n_i\le2\). At most \(K\) hits can be earned, so \(R_{\rm hit}\le\min\{K,\sqrt{2K\sum_iD_i}\}\). The argument needs true conditional probabilities and allows dependence within and across hours for this expected count. If \(q\) has the correct aggregate-state probabilities, \(D_i\) reduces to true discordance times binary KL of the direction. An empirical joint or marginal log-loss difference between two learners alone gives no ordering of expected hits.

The square-root constant is sharp in a limit. For one slot and one hour, take \(d=1-\epsilon^2\), correctly forecast the aggregate, and set the true north share on discordance to \(1/2+\epsilon\) and the forecast share to \(1/2-\epsilon^2\). The direction flips, costing \(2d\epsilon\) expected hits. The joint divergence is \(d[2\epsilon^2+o(\epsilon^2)]\). The ratio to \(\sqrt{2D}\) approaches one. If all relevant assignment margins are large, a sharper result is possible: forecast perturbations that never cross a ranking boundary preserve the entire schedule. [Assignment geometry](DECISIONS.md)

## Original held-out schedules

For each 64-hour controlled panel the checker computes the Bayes value by summing its six largest true best-direction probabilities. It reads the six archived direction-hour IDs per arm, checks feasibility and forecast score optimality, and verifies each selected state's true probability against the exported expected hits. It then evaluates the inequality on **599,040 scored arm-issues** across all five laws, 24 seeds, two feedback clocks, 13 arms and 192 issues. The table gives changed-window sums averaged over seeds under two-block release. Hit regret is the difference from the oracle. The last two columns give the cumulative joint KL and the sum of the panelwise hit bounds for growth. [Original probability archive manifest](../prototype/results/controlled.json) · [Published per-seed scores](../prototype/results/seed_scores.csv)

| Law | Oracle expected hits | Grow regret | Root regret | Grow joint KL, nats | Sum of bounds, hits |
|---|---:|---:|---:|---:|---:|
| Heterogeneous | 522.31 | 13.22 | 151.69 | 86.26 | 290.02 |
| Uniform | 502.22 | 8.05 | 6.72 | 68.89 | 259.89 |
| Hidden interaction | 522.34 | 132.69 | 149.17 | 502.11 | 879.11 |
| Shared volume | 336.03 | 10.11 | 7.87 | 983.50 | 960.00 |
| Stationary | 394.56 | 9.12 | 8.93 | 41.06 | 207.04 |

The bound can be loose. In the volume law all 160 growing-tree panel bounds reached their trivial cap of six on every seed, although actual mean regret was only 10.11 hits over the whole changed window. The aggregate volume misspecification contributes to joint KL while the best exclusive assignment can be unchanged. On the heterogeneous law the archived Bayes value of 522.31 is close to the independent design expectation \(160\times3.264331=522.29\). The public archive does not supply the true conditional state probabilities required for this regret calculation.
