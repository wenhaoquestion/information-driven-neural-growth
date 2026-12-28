# When can a learner choose its measurements in advance?

[Issue #27](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/27) · [Protocol](PROTOCOL.md) · [Lean proof](Paid.lean) · [Independent test](check.py) · [Exact results](examples.txt)

**One edit, one population, one worst-case bill.** When every combination of integer block gains is feasible, a learner can decide which blocks to measure before seeing any answers. This fixed plan matches the best deterministic adaptive strategy on query fees plus regret. The learner still uses the answers to decide whether to edit. With the same individual ranges but only 19 feasible combinations, adaptive acquisition costs 2 against the best fixed plan's 3.

## A decision a readout can face

Suppose a frozen readout may enable one specified residual unit for a known charge. On a finite population, a block's contribution to the reduction in loss is a known lower endpoint plus an unknown integer $x_i$ between $0$ and $w_i$. Subtract the sum of the lower endpoints from the charge to obtain an integer threshold $t$. Any known component of the gain can be absorbed in the same way.

For example, start at prediction zero and enable a unit whose output is one on a specified set of inputs and zero elsewhere. A ReLU on a binary feature realizes this unit. Under half squared loss on binary labels, the reduction on the active examples of block $i$ is $x_i-w_i/2$, where $w_i$ counts active examples and $x_i$ counts their positive labels. Measuring a block discloses its positive count. With no cross-block constraints, every count vector is possible. The example requires compatible price units so the normalized threshold is integral. The proof begins at the normalized game.

Nature fixes the entire vector. Before a single keep/edit decision, query any as-yet-unmeasured block for a known nonnegative integer fee $p_i$, or stop. Each disclosure is exact. If the full sum is $S$, regret relative to knowing all counts is $(S-t)_+$ for keeping and $(t-S)_+$ for editing, with $z_+=\max(z,0)$. The edit charge has already entered $t$. Minimize the maximum, over vectors, of the fees actually paid **on that vector** plus the terminal regret. A decision tie retains the current readout.

## The price of evidence

**Theorem.** Take any finite list of widths and fees, including zeros, and any integer threshold. Suppose every point of the Cartesian product of integer intervals is feasible. Write

$$
W=\sum_i w_i,\qquad H=\min\{t_+,(W-t)_+\},\qquad R=\sum_i\min\{w_i,2p_i\}.
$$

The least worst-case bill among deterministic adaptive policies is

$$
V=\min\{H,\lfloor R/2\rfloor\}.
$$

A fixed rule attains it.

1. If $H\le\lfloor R/2\rfloor$, buy nothing.
2. Otherwise buy precisely the blocks with $w_i>2p_i$ in list order, skipping equality.
3. Subtract the revealed sum from $t$ and let $U$ be the remaining width. At residual threshold $t'$, edit only if $(t')_+ < (U-t')_+$.

**Price of a particular first observation.** With block $i$ compulsory first and any adaptive continuation, the optimum is

$$
p_i+\min\{H,\lfloor (R-\min\{w_i,2p_i\})/2\rfloor\}.
$$

Compare this number directly with $H$ to ask if that measurement and its best continuation strictly improve on stopping. Compare with $V$ to ask if the block can start an optimal policy. The first-query identity is a strengthening derived during the proof of the [registered value and fixed rule](PROTOCOL.md). The fixed rule need not be unique.

### Proof

**Stopping and the fixed upper bound.** The all-zero and all-maximum completions attain the two worst regrets. Choosing the smaller gives $H$. After buying the specified set for total fee $P$, the remaining width satisfies $2P+U=R$. The smaller of the two terminal regrets is at most $\lfloor U/2\rfloor$ for every integer residual threshold, including those outside the interval. Thus the plan guarantees $P+\lfloor U/2\rfloor=\lfloor R/2\rfloor$ or uses the cheaper no-query action.

**The cost of going first.** Induct on the number of remaining blocks. With none left, stopping costs zero. Suppose the first query has width $w$ and price $p$. Removing it leaves total width $W'=W-w$ and capped sum $R'=R-\min(w,2p)$. By induction the optimal continuation after reply $x$ costs

$$
\min\{(t-x)_+, (W'-t+x)_+, \lfloor R'/2\rfloor\}.
$$

For every permitted reply this is at most $k=\min\{H,\lfloor R'/2\rfloor\}$, since $0\le x\le w$. If $k=0$ the bound is tight. Otherwise $t\ge k$, $W'+w-t\ge k$ and $W'\ge R'\ge 2k$. Choose the integer reply $x=\min(w,t-k)$. Then $k\le t-x\le W'-k$. The left inequality follows from $x\le t-k$. For the right inequality, $x=t-k$ leaves exactly $k$, and $x=w$ uses $W'+w-t\ge k$. This forces the continuation cost to be $k$. Charging the first fee gives the stated first-query price.

Each such price is at least $V$, since $R\le R'+2p$ and $p\ge0$. Stopping also costs at least $V$, completing the induction. The replies used for a lower bound are consistent with a single fixed world. Each queried position is removed and the product assumption allows every remaining completion after every reply. For a deterministic policy one can record the constructed path and fill the unqueried entries before play.

## Where the fixed plan fails

Let $A,B,C$ each range over the integers 0 through 6. Each observation costs 1 and $t=9$. In the full product of 343 worlds the optimal bill is 3. Keep exactly the following 19 worlds instead.

- $(0,b,6)$ for $0\le b\le6$
- $(6,0,c)$ for $0\le c\le6$
- $(a,0,0)$ for $1\le a\le5$

Each coordinate still attains every value. Both policies know the restricted support. Query $A$ first. If it is 0, read $B$. If it is 6, read $C$. Otherwise keep immediately. This costs at most 2 and has zero regret. Cost below 2 would permit at most one observation, yet even two preselected coordinates can leave sums 6 and 12 indistinguishable. The worlds $(0,0,6)$ and $(0,6,6)$ witness omitted $B$, $(6,0,0)$ and $(6,0,6)$ witness omitted $C$, and $(0,0,6)$ and $(6,0,6)$ witness omitted $A$. The wrong action on either side costs 3. Hence 2 is exact for adaptive policies. Every proper fixed subset incurs worst regret at least 3, and either buying all three or keeping without measurement attains 3. The product formula applied blindly would miss the adaptive saving.

## Exact results and scope

[Exhaustive search](check.py) groups full worlds by replies, minimizes over both terminal actions and all first queries at each history, and separately enumerates every fixed subset with optimal use of its answers. It does not use the price identity to prune. Every registered product instance matched the theorem and the specified subset. The check of the correlated boundary is separate from the universal Lean proof.

| Blocks | Instances | Strict savings vs stopping | Ties |
|---:|---:|---:|---:|
| 0 | 3 | 0 | 3 |
| 1 | 54 | 3 | 51 |
| 2 | 864 | 112 | 752 |
| 3 | 12,960 | 2,312 | 10,648 |
| Total | 13,881 | 2,427 | 11,454 |

For widths $(4,3,2)$ and fees $(1,2,1)$, a cheap first block alone does not justify acquisition. The threshold changes the decision.

| Threshold | Stop | A first | B first | C first | Optimum |
|---:|---:|---:|---:|---:|---:|
| 4 | 4 | 3 | 4 | 3 | 3 |
| 1 | 1 | 2 | 3 | 2 | 1 |

These are exact finite counts and costs. The game leaves out alternative edits, re-estimation of the candidate after disclosure, noisy evidence, randomized guarantees, expected costs, compute charges and prediction beyond the given population. It cannot establish that a new unit outperforms arbitrary refitting. With a fixed competing pair of predictors, the same argument applies whenever their normalized differences have the stated support.

## Closest results

- [Chen and Waggoner, *Informational Substitutes*, Corollary 2.3.1 and Fact 2.3.2](https://arxiv.org/pdf/1703.08636#page=16) use convex posterior value and Jensen's inequality for free signals under a probability law. Ignoring free evidence is also possible here. The cost of a first observation and the adaptive lower bound require additional arguments.
- [Boutilier et al., *Regret-based Utility Elicitation in Constraint-based Decision Problems*, §3.1 and Propositions 1–2](https://cs.uwaterloo.ca/~ppoupart/publications/elicitationIJCAI05/elicitationIJCAI05.pdf) use binary bound questions, span bounds and a halving strategy for minimax regret. Here a paid measurement reveals a coordinate exactly.
- [Vayanos et al., *Robust Active Preference Elicitation*, §§5.1–5.2](https://arxiv.org/pdf/2003.01899) treat offline minimax regret with a fixed number of pairwise queries and an online lookahead approach. Our action and uncertainty sets are much narrower. Stopping and heterogeneous prices enter a single worst-case objective.
- [Novak and Woźniakowski, *Tractability of Multivariate Problems*, vol. I, §4.2, Theorems 4.4–4.5](https://users.fmi.uni-jena.de/~novak/2008NW-Vol1.pdf#page=123) discuss the power of nonadaptive information for linear recovery. Their zero-reply argument motivates the comparison. Here a discrete reply must preserve regret on both sides of a moving threshold.

The claim is the formula and constructive equivalence in this game. The comparison does not assert priority for minimax elicitation or for the general idea of fixed information matching adaptive information.

## Reproduce and inspect

Use Linux, Bash, GNU coreutils, Python 3.12.3 and [Lean 4.34.1](https://github.com/leanprover/lean4/releases/tag/v4.34.1) on scratch. Put the release's bin directory on PATH and point TMPDIR at a writable scratch directory. No project dependencies beyond Lean's Init and the Python standard library are needed. From this directory run

```sh
bash verify.sh
```

The script builds a new copy with warnings as errors, checks the [axiom report](axioms.txt), replays the compiled module through Lean's own kernel, evaluates [Table.lean](Table.lean) and compares every stopping, optimal and prescribed-first bill to independent enumeration. It checks [SHA-256 hashes](SHA256SUMS) including the 13,883 generated rows, comprising the panel and the two extra arithmetic cases. The output remains in the printed scratch directory. To run just the executable challenge use `python3 -B check.py` and compare [examples.txt](examples.txt).

In [Paid.lean](Paid.lean), `Possible` enumerates achievable terminal sums. `Can false` is the inductive existence of a finite strategy meeting a bill limit. Each query node splits the remaining list at one position, reserves the fee and requires a subtree for every admissible reply. Under `Can true` the next position and stopping action are forced by the fixed scan. `Fixed` first permits the registered no-query shortcut. `exact_budget`, `no_adaptive_gain` and `first_query` prove the three budget statements. The boundary example uses a nonproduct set and is checked in Python and by the argument above.

**Check limitations.** A first local verification script omitted its own file from the copy used for checksum verification. Copying it fixed that step and the clean rerun matched. A separate isolated public-only arithmetic attempt on the two extra cases timed out after 330 seconds. One dispatch was made. Usage and monetary cost were unavailable, and no answer entered any result.
