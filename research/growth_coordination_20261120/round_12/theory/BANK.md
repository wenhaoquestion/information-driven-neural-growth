# The delayed fixed-share bank on the issued-score scale

Round 5 already proved the sharp bound on the marginal log loss of one sealed panel, and gave a cumulative bound for an aggregator with a separate posterior on each admissible feedback chain. Round 12 runs **one** bank. It updates weights from each released block's **mean** loss and mixes 5% of the initial prior back in. The primary endpoint remains **total** loss over valid hours. The distinction from the head-to-head replacement test is important: these bank bounds hold pathwise under arbitrary label dependence and give no false-installation probability. [Round 5 marginal bound](../../round_05/theory/MARGINALS.md) · [Round 5 chain construction](../../round_05/theory/DELAYED_COMPARATOR.md) · [Round 12 contract](../prototype/API.md)

## Accounting for the actual update

The identities use real arithmetic on the probabilities encoded by the sealed logits and mixture weights. The native checker compares the resulting probabilities and weights at floating-point tolerance.

Write \(n_t\) for the number of valid hours, \(a_{hi}\) for entry \(i\)'s issued likelihood of the observed label on hour \(h\), and \(\bar L_{it}=-n_t^{-1}\sum_h\log a_{hi}\). Omit blocks with zero valid hours from the loss and weight update. They still occupy time on the calendar clock. Let \(w_t\) be the bank's actual issue weights, \(A_{it}=\exp(-\bar L_{it})\), \(Z_t(w)=\sum_i w_i A_{it}\), and \(\bar L_{{\rm bank},t}\) its issued marginal loss divided by \(n_t\). The Round 5 Hölder bound gives nonnegative slack

\[
 g_t=-\log Z_t(w_t)-\bar L_{{\rm bank},t}\ge0 .
\]

For accounting, apply the same 5% share update to the **same sealed expert trajectories** in chronological order as though all earlier blocks had settled. Let \(v_t\) be these virtual weights immediately before block \(t\), including all preceding warm blocks in this calculation. Having received a block with weights \(v\), the recursion is \(v'_j=\sum_i v_i A_i T_{ij}/Z(v)\), where \(T_{ij}=0.95\,{\bf1}\{i=j\}+0.05\pi_j\), and \(\pi\) is the original prior. With fixed expert identities this virtual calculation needs no new forecasts. Dependencies of the common base on the actual released history are retained.

The actual normalized loss has the exact decomposition

\[
\sum_t\bar L_{{\rm bank},t}
=-\sum_t\log Z_t(v_t)
+\sum_t\log\!\frac{Z_t(v_t)}{Z_t(w_t)}
-\sum_t g_t .
\]

For consecutive nonempty scored blocks in chronological order, expanding the first term's product gives a sum over paths of expert identities. A path \(i_1,\ldots,i_T\) has mass \(v_{1,i_1}\prod_{j=1}^{T-1}T_{i_j i_{j+1}}\), multiplied by its likelihood \(\prod_j A_{i_j j}\). A zero-valid release gives no transition. Keeping one path in the sum therefore upper-bounds the first term by the path’s sum of mean losses plus its negative log mass. The virtual initial weights need to include pending warm blocks at the scoring cut. They are an accounting device, unavailable to a real issuer until those blocks arrive.

With prompt settlement the actual and virtual weights coincide. Under the two-block delay, the second term prices the missing update at each issue. It can have either sign. In a two-sign example with base \(1/2\), positive pair sign, the five registered entries and initial prior, that term totals **+0.062942** nats for two all-success blocks and **−0.067171** for a success block followed by a failure block. One per-chain comparator allowance from Round 5 cannot be assigned to this single delayed bank without accounting for its actual weights.

## Why hours and blocks give different comparisons

When every nonempty scored block has \(n\) valid hours, multiplying the whole formula by \(n\) converts it to the primary total-nat endpoint. With varying \(n_t\), the exact total is \(\sum_t n_t[-\log Z_t(v_t)+\log (Z_t(v_t)/Z_t(w_t))-g_t]\). These multipliers prevent a single telescoping product for the total. The one-panel inequality itself continues to hold for every block.

An executable example uses twelve repetitions of an all-success block followed by an all-failure block, keeping the same base and pair sign as above. Each positive block has one valid row and each negative block 64, or vice versa. Both length assignments give the same expert mean losses block by block, the same bank weights and the same probabilities at corresponding issues. The best fixed entry for total loss switches from offset −1 to +1 when the lengths are exchanged. With delay two the bank’s **sum of block means** is 16.132147 nats on each schedule, but its **total excess** over the corresponding best fixed entry is respectively 276.387654 and 259.513643 nats. Every row in this artificial example is valid. The original Round 5 alternating-panel example used updates from full panel likelihood; these figures exercise Round 12’s actual mean-loss and prior-sharing rules. [Executable decomposition and native replay](check_bank.py)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_12/theory/check_bank.py --prototype
~~~
