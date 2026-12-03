# How many of six observations could a population split improve?

On a 64-hour issue drawn from the heterogeneous post-change law, the best refitted root yields **2.37426 expected exclusive hits out of six**. The population split on \(A\) gives **3.26433**, a gain of **0.89008 hit per issue**. On the hidden interaction law the same 0.89008 improvement is attainable with four leaves. Greedy population growth takes the \(H\) split and gains **zero** exclusive hits, even though it improves joint log loss. [Tree gain proof](SPLITS.md) · [Enumeration and order statistics](check_capacity.py)

## Finite-panel calculation

For each hour, choose the direction with larger forecast singleton mass \(d\max(u,1-u)\), then select the six largest such priorities. For busy coverage use \(c+d\max(u,1-u)\) to rank the hours. In all cases evaluate the chosen direction by the appropriate **true** event probability. The 16 equiprobable configurations of \(V,H,A,B\) determine all model and generating probabilities examined here. They are independent across the 64 intended hours.

Group the configurations by their forecast priority, highest first. Let \(P_j\) be the cumulative probability of the first \(j\) groups and \(v_j\) the conditional mean true hit probability among records assigned from group \(j\). The first \(j\) groups occupy \(\min(6,Z_j)\) slots, where \(Z_j\sim\mathrm{Binomial}(64,P_j)\). Consequently

\[
E[\mathrm{hits}]=\sum_j v_j\big[A(P_j)-A(P_{j-1})\big],\qquad
A(P)=6-\sum_{k=0}^{5}(6-k){64\choose k}P^k(1-P)^{64-k}.
\]

No independence between the different cumulative counts is needed. Within tied groups in these examples, a deterministic time-index/direction tie key may prefer one direction. The calculation verifies that each direction represented in such a group has the same conditional mean payoff. The collection of tied types is exchangeable across hour positions and these forecasts have no directional ties within an hour. The checker groups equal mathematical priorities, checks gaps and confirms the selection formula against exhaustive feasible schedules on a three-hour fixture. The decision report treats near ties and binary64 differences in the original implementation. [Decision and tie analysis](DECISIONS.md)

## Five persistent post-change laws

All entries are expected hits on one new 64-hour panel with six slots. “Greedy” starts at the population-optimal refitted root on the post-change distribution and takes strictly improving conditional splits within the registered depth and grid. “True” uses both the true total discordance and its true direction. The controlled study measures finite-history training, delayed reviews and actual service separately.

| Law | Exclusive, base | Exclusive, refitted root | Exclusive, greedy | Exclusive, true | Busy, refitted root | Busy, true |
|---|---:|---:|---:|---:|---:|---:|
| Heterogeneous \(+A\) | 2.37426 | 2.37426 | 3.26433 | 3.26433 | 3.96008 | 4.34835 |
| Uniform +1 | 1.47763 | 3.13895 | 3.13895 | 3.13895 | 4.35126 | 4.35126 |
| Hidden \(+AB\) | 2.37426 | 2.37426 | 2.37426 | 3.26433 | 3.96008 | 4.34835 |
| Shared volume | 2.10018 | 2.10018 | 2.10018 | 2.10018 | 4.91160 | 4.91160 |
| Stationary | 2.46595 | 2.46595 | 2.46595 | 2.46595 | 4.00008 | 4.00008 |

The uniform law needs only a common +1 correction. On hidden \(AB\), splitting on \(H\) adjusts the logits by \(+.125\) for \(H=-1\) and \(-.125\) for \(H=+1\). This improves directional calibration on the flattened \(H,V\) response. It preserves the direction and the order of every pair of exclusive priorities, including equality classes, on the full cube. On the volume law the unchanged direction tree has 5.97540 nats excess joint loss per 64 hours relative to truth; the base and true models still induce the same exclusive priority ordering. A change in the expected level of hits while the optimal assignment stays the same gives an assessment of task difficulty, without an opportunity for the tree to change that assignment profitably.

## The stump bank on the hidden interaction

Fix \(H,V\) and the weights formed from prior releases. In a mixture of stumps the predicted direction \(u\) is a sum of functions that each depend on at most one remaining sign. Conditional on \(AB=+1\) or \(-1\), each individual fair sign has the same mean and distribution. Hence the mixture has the same conditional **mean forecast** under either parity. Jensen's inequality for Bernoulli cross-entropy gives a lower bound attained, within this cell, by the common value
\[
\bar u=\tfrac12[\sigma(.35H+.10V+1)+\sigma(.35H+.10V-1)].
\]
Indeed half the mass on each of the two constant signed offsets ±1 realizes \(\bar u\) for every \(H,V\). This describes what any choice of *fixed current weights* could achieve on average. The history-weighted registered bank uses its own weights. The best such population mixture has excess **3.33398 joint nats per 64 hours** relative to the correct four-leaf function. Its expected exclusive count is 2.37426.

This score bound leaves room for a stump mixture to improve a targeted ranking. Put half the mass on a stump over \(A\) and half on a stump over \(B\). Each stump uses zero in the negative branch and +1.5 in the positive branch. The combination can favor the \(A=B=+1\) subpopulation at the top of the list even though it cannot recover parity across all four quadrants. It obtains **2.86529 expected exclusive hits**, above the flattened optimum for log loss, while increasing joint excess to **5.79235 nats per panel**. These fixed weights are a capacity example. [Actual registered stump-bank definition](../prototype/API.md) · [Executable witnesses](check_capacity.py)
