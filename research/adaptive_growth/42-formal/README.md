# Four feasible worlds suffice to make the next measurement matter

[Issue #42](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/42) · [Frozen protocol](PROTOCOL.md) · [General theorem](Selection.lean) · [Four-world proof](Four.lean) · [Separate enumeration](check.py)

**Four is the minimum support size.** A learner deciding whether to add a specified unit can pay 2 in the worst case while every fixed measurement order costs at least 3. Either learner can stop after any reply or before paying anything. With three or fewer worlds, a fixed order can match every feasible adaptive budget.

## Decision

A world is a complete integer vector of normalized loss savings on named blocks. The learner knows the feasible vectors, fees and threshold. It pays to see individual entries, each at most once. Write $S$ for the sum over **all** blocks and $T$ for the threshold. Keeping incurs regret $(S-T)_+$ and editing incurs $(T-S)_+$ relative to an informed decision. Minimize the maximum over worlds of

$$
\text{fees paid on that path} + \text{regret of the terminal action}.
$$

Both policies are deterministic. The fixed policy commits to a permutation and chooses at each history between stopping and buying the next entry. The adaptive policy can instead purchase any unread entry. Each may use all known constraints when stopping. Prefer keep on a terminal minimax tie and stop on an acquisition tie.

We minimize the number of worlds across all finite positive dimensions, common integer widths $w\ge 1$, nonnegative integer fees and integer thresholds. Every coordinate must attain all values from 0 to $w$. The support must be a proper subset of the product. Equal columns are allowed.

For example, on binary labels, adding a unit that changes the readout from zero to one saves $y-1/2$ per example under half squared loss. Use one active example per binary coordinate. With $6m$ coordinates and zero net fixed charge, the edit threshold is $3m$. A known structural charge enters the threshold as in the [original normalization](../27-formal/PROTOCOL.md). The comparison isolates how to acquire evidence for one edit. It makes no claim about the benefit of that architecture over retraining, or about unseen populations.

## Why fewer worlds cannot work

Consider an adaptive policy meeting a budget on at most three worlds. Induct on the number of unread positions. If it stops, any order permits the same action. Otherwise commit to its first query. At most one reply leaves two or more worlds, since the reply groups are disjoint. Use the induction hypothesis in that group to commit to a single remaining order at the budget left after the first fee. If no such group exists, any suffix works. Every other feasible reply identifies a world, so the fixed policy can stop there with zero regret. This works even for a constant observation or a zero fee. Conversely, an adaptive policy can follow any permutation.

The argument also explains why **a four-world separation needs a two-against-two first split** in this domain. Every first query has at least two replies by the marginal condition. With any other split only one group can need further information, and that group has at most three worlds. The same construction works. Thus the common full range must be binary at the minimum.

## A matching example

Take $2m$ copies of the triple $ABC$ as separate positions in each vector, each costing 1 to observe. Use $T=3m$ and the following support. Each column takes both values, and the copies contribute to the sum even if their values can be inferred.

| Triple | Sum | Informed action | Wrong action costs |
|---|---:|---|---:|
| 001 | $2m$ | Keep | $m$ |
| 011 | $4m$ | Edit | $m$ |
| 100 | $2m$ | Keep | $m$ |
| 101 | $4m$ | Edit | $m$ |

**Choosing the next coordinate.** Read A. On zero read B, on one read C. Edit exactly when the second reply is one. This pays 2 with zero regret. No single first position always decides the action, by the pairs below. A policy guaranteeing less than 2 must stop after at most one observation, incurring at least $m$ somewhere.

**Committing to an order.** Read one copy each of A, B and C to decide exactly for 3. For the lower bound take any permutation. Its first two positions omit at least one of the three types, even when they repeat a type. Choose an omitted type and the indicated pair.

| Omitted type | Keep world | Edit world | Common replies on the other types |
|---|---|---|---|
| A | 001 | 101 | B = 0, C = 1 |
| B | 001 | 011 | A = 0, C = 1 |
| C | 100 | 101 | A = 1, B = 0 |

The two worlds have identical transcripts through the second purchase. Stopping anywhere on that common prefix yields the same action on both and costs at least $m$ on one of them. Continuing spends at least 3. The argument charges fees and mistakes on the same world and allows every stopping rule.

Since either policy can also stop immediately for $m$, the two optima for any positive integer $m$ are

$$
V_{\mathrm{adaptive}}=\min(m,2),\qquad V_{\mathrm{fixed}}=\min(m,3).
$$

At $m=3$, six copies preserve the sums of four endpoint rows from the [earlier 19-world example](../27-formal/README.md) while giving each position a full binary marginal. Dropping the intermediate rows alone would leave holes in the original integer ranges. At $m=4$ even the fixed player strictly prefers purchasing information to stopping immediately.

## Checks, ties and boundaries

[Exact output](results.txt) from [Python](check.py) uses the expanded vectors. At each state it minimizes over the worst regrets of the two terminal actions and the cost of continuing. Each purchase adds one to the maximum continuation bill across its feasible replies. For a fixed order the suffix is identical across replies. For the adaptive policy each child optimizes anew over all unread positions.

| Support | Positions | Stop | Adaptive | Best fixed | Length-three prefixes by optimal fixed bill |
|---|---:|---:|---:|---:|---|
| Four, $m=1$ | 6 | 1 | 1 | 1 | 120 at 1 |
| Four, $m=2$ | 12 | 2 | 2 | 2 | 1,320 at 2 |
| Four, $m=3$ | 18 | 3 | 2 | 3 | 4,896 at 3 |
| Four, $m=4$ | 24 | 4 | 2 | 3 | 3,072 at 3 and 9,072 at 4 |
| Earlier restricted 19 | 3 | 3 | 2 | 3 | 6 at 3 |
| Earlier full 343 | 3 | 9 | 3 | 3 | 6 at 3 |

The enumeration treats physical positions separately. With more than three positions, stopping initially costs at most 4 in every tested case. Any policy making a fourth purchase on even one feasible path cannot improve on that initial stop. Hence three levels suffice for each order's exact optimum and for the adaptive optimum. With exactly three positions the search is complete without this argument. At $m=4$ the 3,072 best prefixes are precisely the $6\cdot8^3$ that include all three types. All 14 nonempty proper subsets tied in each of the four runs, including controls with constant coordinates.

The last two rows reconstruct the [released comparison](../27-formal/README.md) at $T=9$ and unit fees. The restricted support consists of $(0,b,6)$ and $(6,0,c)$ for $b,c$ from 0 to 6, plus $(a,0,0)$ for $a$ from 1 to 5. All six orders still cost 3 with optimal stopping. The full product removes the advantage. An independent arithmetic check of the public $m=3$ problem also gave 2 and 3. The formal and executable checks require no external answer.

## What Lean checks

[Selection.lean](Selection.lean) represents affordability by induction on legal policy trees. A stop supplies a common action within the remaining budget for every surviving row. A query proves it can pay the fee and supplies a continuation at the reduced budget for each answer. Impossible replies can stop vacuously. A fixed query consumes the head of the list. An adaptive query removes any occurrence. The list can contain repeated signals, one occurrence per physical slot.

- `thresholdFloor` proves equivalence at **every** natural budget between adaptive feasibility and existence of a feasible fixed permutation on at most three worlds. It permits arbitrary natural-valued observations and any integer total function. The sum game is a specialization.
- [Four.lean](Four.lean) computes the total from all 18 slots. `support` checks four distinct vectors and their full binary ranges. `adaptiveBill` gives feasibility exactly from 2 upward. `fixedBill` gives feasibility exactly from 3 upward for every list of these signals, including every permutation. Its upper bound uses the no-query tie.
- The first-split consequence, the general $m$ family and the earlier examples are mathematical deductions or executable checks outside the Lean statements. [All six axiom reports](axioms.txt) use only subsets of `propext`, `Classical.choice` and `Quot.sound`.

From this directory, use Lean 4.34.1 with `leanchecker`, Python 3.9 or later, GNU `sha256sum` and a writable scratch directory exported as `TMPDIR`. The first command runs the finite check alone. The second verifies the [manifest](SHA256SUMS), builds both modules in fresh scratch with warnings as errors, replays both through the kernel and compares both reports.

```sh
python3 -B check.py
bash verify.sh
```

## Relation to prior work

[Hellerstein, Kletenik, Liu and Witter, proof of Theorem 7](https://arxiv.org/pdf/2208.03810#page=11) use an address function in stochastic Boolean evaluation. Our A selects which bit matters in the same way. The four-row restriction makes that rule agree with a threshold on an unweighted sum. [Nielsen, Rohwedder and Schewior, Theorem 1](https://arxiv.org/pdf/2507.05877#page=2) establish a tight factor of two for evaluating k-of-n functions under independent inputs and expected cost. Here the support is known, dependence can be exact, the cost is worst-case and accepting regret is legal. The minimum concerns support cardinality only. It leaves dimension, randomized policies, uncertain support and noisy measurements open.
