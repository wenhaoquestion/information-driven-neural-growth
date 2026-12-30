# Choosing the next measurement can beat every randomized order by an unbounded factor

[Issue #55](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/55) · [Protocol](PROTOCOL.md) · [Concrete Lean theorem](Binary.lean) · [Executable check](check.py) · [Exact results](results.txt)

A learner deciding whether to add one specified unit can first identify **which** measurement matters, then pay for just that measurement. A learner committed to an order can also learn which measurement matters. Even with private randomness and early stopping it may have to pay for many intervening entries.

**Result.** For every $d\ge3$, let $n=2^d$. There is a known support of $2n$ binary rows, with distinct nonconstant columns and unit query fees, for which the optimal adaptive bill $A$ and optimal fixed-order bill $F$ satisfy

$$
1\le A\le d+1,\qquad \frac{n+1}{2}\le F\le d+\frac{n+1}{2}.
$$

Thus $F/A\ge (2^d+1)/(2(d+1))$ diverges. At 64 addresses the fixed player pays at least 32.5 in worst-row expectation, while the adaptive player can guarantee 7. The construction uses $2d+4n^2$ columns. The parameter $n$ counts addresses.

## Decision and timing

Nature chooses a complete row before the learner's private randomness. For its sum $S$ over **all** columns and a known integer threshold $T$, keeping incurs regret $(S-T)_+$ and editing incurs $(T-S)_+$. The objective is

$$
\min_{\pi}\max_x\,\mathbb{E}_{\pi}
\left[\text{queries paid on }x+\text{regret on }x\right].
$$

An exact query discloses one unread entry. Both players know the support. Either can stop at any history, including immediately, and randomize stopping and the terminal action. The fixed player draws any permutation before replies and can only stop or read its next entry. The adaptive player can select any unread entry. All choices can use a shared private seed.

The [earlier four-world example](../42-formal/README.md) compared deterministic policies with repeated columns. Here the columns are all different. As in the [original decision](../27-formal/PROTOCOL.md), consider binary labels and a candidate unit that changes a zero readout to one on each example. With half squared loss the saving is $y-1/2$ per label. This construction sets $T$ to half the number of examples, corresponding to zero net fixed charge. The learner pays to reveal labels for that one edit decision.

## A binary support whose own sum encodes the action

Rows are indexed by $(i,b)$ with $0\le i<n$ and $b$ a bit. Set $M=2n$. Use two kinds of columns.

1. Include each of the $d$ address bits of $i$ and its complement.
2. For each target address $j$ and each integer tag $0\le t<M$, add two probes. At $i=j$, **both** read $b$. At all other addresses, in increasing order, place the $d+1$ bits of $t$ from low to high followed by zeros in the first probe. Put the complementary values in the second probe at those addresses.

For example, take $d=3$, target 2 and tag 5. The two probes across addresses 0 through 7 read $(1,0,b,1,0,0,0,0)$ and $(0,1,b,0,1,1,1,1)$. Together they contribute one at every other address and $2b$ at address 2.

Every probe varies with $b$ at exactly its target. This separates targets and distinguishes probes from address columns. Within a target, $n-1\ge d+2$ leaves at least one padding zero, so the two orientations differ there, and the tag bits distinguish all tags in one orientation. Signed address bits are distinct on the full set of addresses. Every column attains both values. The address and matching probe distinguish every pair of rows.

The address columns contribute $d$. Each of the $n-1$ other groups contributes $M$, and the matching group contributes $2Mb$. Consequently

$$
S=d+(n-1)M+2Mb,\qquad T=d+nM,\qquad S-T=(2b-1)M.
$$

The correct action is exactly $b$ with 1 meaning edit. A wrong action costs $M$. The padding and tag bits let columns differ while keeping their total contribution controlled.

## Why private randomness cannot remove the gap

**One common lower bound for every order.** Fix all the player's coins, including coins for later decisions. For address $i$, let $r_i$ be the one-based position of the first probe targeting it. The two rows $(i,0),(i,1)$ give identical replies before that probe. They either both reach it, paying at least $r_i$ apiece, or both stop earlier with the same action. In the latter case one incurs regret $M$. The average bill on the pair is at least

$$
\min(r_i,M/2)=\min(r_i,n).
$$

The $n$ positions $r_i$ are distinct, so the $k$-th smallest is at least $k$. Capping at $n$ preserves each of these lower bounds. Averaging uniformly over all $2n$ rows gives at least $(n+1)/2$ for **every** frozen seed. Write $C(x,s)$ for the path bill at row $x$ and seed $s$. Then

$$
\max_x\mathbb E_s C(x,s)
\ \ge\ \frac{1}{2n}\sum_x\mathbb E_s C(x,s)
\ =\ \mathbb E_s\left[\frac{1}{2n}\sum_x C(x,s)\right]
\ \ge\ \frac{n+1}{2}.
$$

The same averaging distribution works for all seeds. Nature needs only the resulting row with high expected cost. This is the distributional lower-bound direction of [Yao's principle](https://doi.org/10.1109/SFCS.1977.24). It needs no minimax equality.

**Policies and positive cost.** Read the $d$ unsigned address bits. The adaptive player now buys any matching probe and incurs zero regret. A legal fixed competitor commits to those same initial bits followed by one representative per address in a uniformly random cyclic rotation, then all remaining columns. It stops on reaching its known target. Each address has uniform rank from 1 to $n$, yielding the stated upper bound. A single deterministic rotation costs $d+n$ in the worst case. Randomizing the rotation saves $(n-1)/2$ relative to that particular order.

For either player, fixing the seed at the root gives either an immediate stop, costing $M/2$ on average over each pair, or at least one paid query on every row. Averaging again gives $A\ge\min(1,M/2)=1$ here.

**A sharper scale check.** The same counting idea gives $A\ge d-1+(d+2)/n$. Fix an adaptive tree. Assign each pair its first separating query depth, starting at 1, or infinity if the pair stops together. Its mean bill is at least that depth capped at $d+1$, since $M/2=n\ge d+1$. Within the first $h$ levels there are at most $2^h-1$ query nodes, each capable of separating only one pair. At least $n-(2^h-1)$ pairs therefore have depth greater than $h$. Sum these counts for $h=0,\ldots,d$ and divide by $n$ to get the bound. It holds after mixing. Combined with the upper bounds, this gives $F/A\sim n/(2d)$ along this family.

## Finite checks and ties

[Python](check.py) expands every column, tests distinctness and full ranges, checks the exact differing positions in each pair, and computes the explicit policies' bills row by row. The fixed lower bound and ratio columns are certificates. The four policy columns report actual worst-row costs.

| Addresses | Columns | Adaptive rule | One order | Random rotation | Immediate fair guess | Fixed lower bound | Ratio at least |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 | 262 | 4 | 11 | 7.5 | 8 | 4.5 | 9/8 |
| 16 | 1,032 | 5 | 20 | 12.5 | 16 | 8.5 | 17/10 |
| 32 | 4,106 | 6 | 37 | 21.5 | 32 | 16.5 | 11/4 |
| 64 | 16,396 | 7 | 70 | 38.5 | 64 | 32.5 | 65/14 |

For eight addresses, the row sums are 115 and 147 at $T=131$. An independent arithmetic check on this public case also obtained 262 distinct columns, $F\ge9/2$ and the adaptive bill 4. Two separate finite calculations clarify what the bounds mean.

- **Easier fixed game.** Disclose the address for free after the order is fixed. Delete address queries and repeated targets, preserving the order of first hits. Before the relevant hit, all removed replies are inferable from the address. After the hit, the action is known. With a uniform bit at each address, backward induction across a pair compares the cost of a common stop with two query fees plus the remaining pair bill. All $8!=40{,}320$ reduced orders give mean $9/2$. This is a relaxation of the original fixed game.
- **Adaptive average.** On each surviving set of rows, minimize total regret for a terminal action or pay the set size and sum the optimal child costs after a query. Any previously queried column is constant there. Skipping constant queries is safe because they charge a fee without refining the set. The exact uniform-row optimum is $13/4$. Thus $13/4\le A\le4$ at this size. The calculation does not identify the exact worst-row optimum.

At $d=3$ with only $M=1$ or $2$ tags per target and the threshold adjusted accordingly, a fair immediate guess costs $1/2$ or $1$. The root lower bound proves both players tie at those values. The margin is essential. The same address structure alone cannot force purchases.

## Formal scope and reproduction

- [Order.lean](Order.lean) defines the costs of fixed stopping trees. Both branches share the same remaining list. It proves the pair and aggregate bounds even for arbitrary finite lists of queries.
- [Mixture.lean](Mixture.lean) proves the existence of one hard row outside the seed quantifier. `Comparison` requires strict comparisons to add and forbids a pointwise larger bill from being strictly cheaper. `tickets` verifies both properties for sums over a finite seed list, including repeated seeds for rational weights.
- [Family.lean](Family.lean) connects the bound to actual sums over both orientations of every column. [Binary.lean](Binary.lean) verifies the concrete code, distinct rows and columns, full marginals, `binaryBound`, the decoder and zero final regret. `unbounded` certifies that the fixed lower bound exceeds any requested integer multiple of $d+1$ for some $d\ge3$.
- The probability interpretation is elementary and outside Lean. There are finitely many histories and deterministic plans, so pre-sampling all decisions gives a distribution over a finite set. For arbitrary real weights, strict expected cost satisfies both comparison properties by addition and monotonicity of a finite weighted sum. The paper also supplies the count of $d+1$ legal adaptive queries, the positive and sharper adaptive lower bounds and the cyclic competitor. The formalization does not optimize over probability distributions.

From this directory, with Lean 4.34.1 including `leanchecker`, Python 3.10+, GNU `sha256sum` and `TMPDIR` exported to writable scratch, run the finite check alone or the full verification, respectively.

```sh
python3 -B check.py
bash verify.sh
```

The full check verifies the [manifest](SHA256SUMS), rebuilds in fresh scratch with warnings as errors, replays four modules and compares [17 axiom reports](axioms.txt) and the [finite results](results.txt). Only `propext`, `Classical.choice` and `Quot.sound` occur.

## Prior work and limits

[Hellerstein, Kletenik, Liu and Witter, proof of Theorem 7](https://arxiv.org/pdf/2208.03810#page=11) use an address function for a growing gap in exact Boolean evaluation on uniform inputs. [Nielsen, Rohwedder and Schewior, Theorem 1](https://arxiv.org/pdf/2507.05877#page=2) obtain a tight factor of two for k-of-n evaluation on independent inputs under expected cost. Our threshold acts on a restricted, highly dependent support. The distinct columns realize both the decision and a large penalty for errors through their unweighted sum. Only measurement fees and terminal regret are priced. This result concerns evidence acquisition for a specified edit. It offers no guarantee about learning the support, noisy observations, competing architectures, retraining costs or future accuracy.
