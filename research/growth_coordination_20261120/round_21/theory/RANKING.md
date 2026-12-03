# Calibration and westbound shift selection

A root-only refit cannot change any westbound assignment under exact arithmetic. Every hour in a single issue receives the same strictly increasing transformation of its direct A probability. On the public delayed clock this allowed the root to save **349.95 nats** against the direct calendar on known west readings while selecting precisely the same hours in all 48 months. A tree can change the ranking. It can also improve its A score while losing busy hits. [Finite witnesses and original-schedule checker](check_west_rank.py)

## Which edits can change the top-k hours?

For each hour \(i\) write \(z_i=\operatorname{logit}(m_i)\). A tree sorts by \(z_i+b_i\), using a shared timestamp key at equality. An originally lower hour \(j\) can strictly overtake \(i\) only if \(b_j-b_i>z_i-z_j\). Equality passes the comparison to the tie key. If the gap from every originally selected hour to every outsider exceeds the largest allowed difference of 3 log-odds units, no legal tree edit can change that roster relative to the base. Smaller gaps within the selected set can change the ordering without changing the assignments.

With a common \(b\) all orderings and original ties survive. This remains true across an adaptive sequence of root refits because each budget is allocated within one issued panel. A convex mixture of *constant-offset* roots with common weights is likewise strictly increasing in \(m\). A stump bank can assign feature-dependent corrections and change the ordering. For the exclusive task the priorities are instead \(u_i(1-h_{1i})\) and \((1-u_i)h_{0i}\), and even a single root can change both hour and chosen direction. [Paired-event identification](IDENTIFICATION.md)

The argument uses exact mathematical probabilities. A floating-point transform could collapse distinct very close probabilities into a tie. The public and controlled ranking code uses the original emitted A scalars and fixed hash tie keys. The checker compares the actual ordered assignments. [Controlled scoring contract](../prototype/ANALYSIS_API.md) · [Public scoring contract](../evaluation/OUTCOMES_PROTOCOL.md)

## An adverse score change on legal controlled inputs

On the heterogeneous law let six hours have \(V=+1,H=+1,X=+1\), and the other 58 have \(V=+1,H=-1,X=-1\). The base A probabilities are .66668 and .61594. The true A probabilities are .84465 and .37107. Root zero assigns all six shifts to the first group. A legal stump gives the first group offset \(-1.5\) and the second group \(-1\). Its issued probabilities are .30858 and .37107, so all six hours switch to the second group. The stump saves **3.86159 expected A nats on the panel** and loses **2.84147 expected busy hits**. Every cell in this construction has positive probability under the registered law. It compares two frozen functions and makes no claim about the frequency of this specific nomination.

An absolute forecast-risk bound gives a different guarantee. Let \(p_i\) be the true busy probability given issue information, \(u_i\) the forecast, and \(D_i={\rm kl}(p_i\Vert u_i)\). If \(S_*,S_u\) are the respective maximizing \(k\)-hour sets, their symmetric difference has at most \(2k\) distinct hours. Full-forecast optimality, binary KL curvature and Cauchy–Schwarz imply

\[
 0\le R=\sum_{i\in S_*}p_i-\sum_{i\in S_u}p_i
 \le \sum_{i\in S_*\triangle S_u}|p_i-u_i|
 \le \sqrt{k\sum_iD_i}.
\]

Also \(R\le\min(k,H-k)\) for \(H\) intended hours, since each exchanged hour costs at most one expected hit. The square-root constant is sharp: for two hours and one slot take truth \((.5+e,.5-e)\) and forecast \((.5-e^2,.5+e^2)\). The regret is \(2e\), and total KL is \(4e^2+o(e^2)\). No independence among traffic outcomes is required to sum expected hits. Joint calibration and west log loss on an observed subset do not by themselves yield the needed absolute, full-issue divergences.

## Public schedules

Each policy assigned 3,490 shifts across the 48 target months. The table compares against the updating direct quarter calendar within the same scenario and clock. All-known loss uses the 31,385 naturally valid west readings, including the learner-visible readings. It differs from the masked-date primary endpoint.

| Permanent east outage | Months with a different west hour set | Hours replaced | Measured busy hits | All-known A nats saved vs calendar |
|---|---:|---:|---:|---:|
| Delayed, direct calendar | 0 | 0 | 305 | 0 |
| Delayed, gated root | 0 | 0 | 305 | 349.95 |
| Delayed, legacy | 0 | 0 | 305 | 252.49 |
| Delayed, A-support | 11 | 124 | 306 | 210.08 |
| Delayed, fixed bank | 18 | 172 | 292 | 367.75 |
| Prompt, direct calendar | 0 | 0 | 304 | 0 |
| Prompt, gated root | 0 | 0 | 304 | 387.84 |
| Prompt, legacy | 8 | 116 | 313 | 388.96 |
| Prompt, A-support | 9 | 119 | 313 | 428.39 |
| Prompt, fixed bank | 18 | 150 | 297 | 433.30 |

Each displayed schedule contains 365 naturally unknown west readings. For A-support versus legacy, the sharp west-hit difference over shared completions is **+1** on delayed releases and **0** on prompt releases. Matching counts of unknowns alone would not prove that cancellation. The assessment uses the same unknown outcome whenever policies choose the same hour. [Original public results](../evaluation/results.json) · [Issued schedules](../evaluation/schedule.csv.gz)

## Controlled assignments

For every original scored issue the checker recomputes the directed IDs from the issued A scalars and SHA tie keys, matches the six ordered IDs in the archive and prices the assigned hours under the true conditional A probabilities. It verifies both the root ranking identity and the KL regret bound across **1,382,400 arm-issues**. The following entries are mean **expected busy hits left below the true top-six oracle**, summed over 192 issues per seed, on two-block feedback and permanent B outage.

| Law | Direct base | Legacy | A-support | Fixed bank |
|---|---:|---:|---:|---:|
| Subgroup | 200.763 | 200.770 | 11.701 | 3.623 |
| Uniform A drift | 0 | .006 | 3.173 | 2.478 |
| B-only drift | 0 | .006 | 4.904 | .127 |
| Interaction | 199.106 | 199.112 | 203.107 | 200.426 |
| Stationary | 0 | .006 | 4.904 | .127 |

Under subgroup drift A-support changed the hour set on 158.25 issues per seed versus legacy. On interaction it changed 85.13 but left more expected hits unserved than legacy. Uniform A drift is itself monotone in the base, so the original direct schedule remains optimal despite systematic miscalibration of its probabilities. Holding A constant while changing B gives identical stationary and B-only A rankings under permanent loss of B. [Original decisions](../prototype/results/issued_schedules.npz) · [True probabilities and archive hashes](../prototype/results/controlled.json)
