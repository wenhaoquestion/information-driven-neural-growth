# A third measurement batch can save an unbounded factor

[Issue #67](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/67) · [Frozen protocol](PROTOCOL.md) · [Lean lower bound](Nested.lean) · [Finite checks](check.py) · [Results](results.txt)

**Two opportunities to use previous answers can be arbitrarily more valuable than one.** On a family with $n=2^d$ addresses at each of two levels, the optimal randomized two-batch bill is exactly $n$. Three batches suffice for $2d+1$. At $n=16$ this gives **16 versus at most 9**, even though both players can stop and guess. The gap also survives when both players can beat the best immediate guess by buying information.

## Decision and timing

A learner chooses whether to keep its readout or enable a specified unit. Both players know the same finite support of binary rows. Every column takes both values and all columns are distinct. For the full row sum $S$ and known threshold $T$, keeping incurs regret $(S-T)_+$ and editing incurs $(T-S)_+$. One realization uses binary labels and a unit changing a zero readout to one. Under half squared loss this saves $y-1/2$ per example. Here $T$ is half the population size, giving zero net fixed charge in the [original normalization](../27-formal/PROTOCOL.md).

Nature fixes the row before private randomness. In each batch the learner selects a set of unread columns before seeing any of its replies. It pays one for **each** selected entry, even if the first answer would have sufficed. It can stop before buying or after any batch. Batch choices, stopping and terminal actions may share a private seed. Write $B_r$ for the minimum, over strategies with at most $r$ batches, of the maximum over rows of expected fees plus terminal regret on the same path.

## Two levels of addressing

For $d\ge3$, use all $2n^2$ rows $(i,j,b)$ where $0\le i,j<n$ and $b$ is a bit. Address $i$ identifies a block and $j$ a pair in the block. Set $M=2n$ for the main family. The same construction works for every integer $1\le M\le4n$.

| Column family | Values | Count |
|---|---|---:|
| Outer address | Each bit of $i$ and its complement | $2d$ |
| Inner address | For each block $u$, each bit of $j$ gated by $i=u$ (zero elsewhere), and its global complement | $2nd$ |
| Probes | For each target $(u,v)$ and each tag $0\le t<M$, two columns as below | $2n^2M$ |

At the target **both probes read $b$**. Elsewhere they are complements. The first probe is zero outside block $u$. Within $u$, omit address $v$ and write the $d+2$ bits of $t$, low bit first, at the first $d+2$ remaining addresses in increasing order. Fill remaining positions with zeros. There is room because $2^d\ge d+4$.

The address bits distinguish blocks and the active inner bits distinguish pairs. A matching probe distinguishes the two rows in a pair. All address columns vary, and all unsigned ones are zero at $(0,0,0)$, which separates them from their complements. Outer bits vary across blocks even at $j=0$. Gated bits vary only inside their own block. Within a field the bit patterns are distinct. Each probe varies with $b$ at exactly one target, distinguishing it from all address columns and probes for other targets. For a given target, an outside block distinguishes the two orientations and the tag bits distinguish probes of the same orientation.

Each address column and its complement contribute one together. Each pair of probes contributes one except at its target, where the pair contributes $2b$. Thus, including every unread entry,

$$
T=d+nd+n^2M,\qquad S=d+nd+(n^2-1)M+2Mb,\qquad S-T=(2b-1)M.
$$

Edit is optimal exactly when $b=1$. The wrong action costs $M$.

## Why any two-batch mixture pays at least n when M ≥ 2n

Use the **same uniform average over rows** for each private seed. Fix the seed, including any random choices that would be used later. Treat stopping as taking empty remaining batches.

Suppose the first batch costs $k$. Mark each block whose gated bits or probes it buys. It marks $t\le k$ blocks. The outer address bits may disclose $i$ in full. In any unmarked block, every first reply is constant across that block's $2n$ rows. Therefore the entire second batch is common to those rows.

In one such block let that batch cost $q$, and let its probes target $h$ distinct inner addresses there. Then $h\le q$. For each of the $n-h$ other pairs both rows still have identical transcripts. A common terminal action incurs regret $M$ on one row. The conditional mean of second-batch fees plus regret is at least

$$
q+\frac{(n-h)M}{2n}\ \ge\ q+n-h\ \ge\ n.
$$

This includes the choice to buy nothing more. Grant zero remaining cost on marked blocks. The uniform mean of the **whole** bill is at least $k+(n-t)n/n=k+n-t\ge n$.

For any randomized strategy with bill $C(x,s)$ on row $x$ and seed $s$,

$$
\max_x \mathbb E_s C(x,s)
\ \ge\ \frac{1}{2n^2}\sum_x \mathbb E_s C(x,s)
\ =\ \mathbb E_s\left[\frac{1}{2n^2}\sum_x C(x,s)\right]
\ \ge\ n.
$$

Thus one row has high expected cost before the coins are drawn. Neither a bound on the sizes of individual batches nor an error-probability constraint is required.

## Policies and what the gap measures

- **Three batches.** Read the $d$ outer bits, then the $d$ inner bits gated by the decoded block, then one probe at the decoded target. This costs $2d+1$ on every row with zero regret.
- **Two batches.** After reading the outer bits, buy all $n$ unflipped tag-zero probes in that block, one per inner address. Their OR equals $b$ because all the probes away from their target return zero. This costs $d+n$ even on a row with an early positive reply.
- **No purchases.** A fair immediate guess costs $M/2$ on every row. This is optimal among policies that never buy because the two rows in a pair require opposite actions.

At $M=2n$, guessing attains the two-batch lower bound, so $B_2=n$. At $M=4n$ the scan beats guessing and $n\le B_2\le n+d$. For either margin, $B_3\ge1$ because with a fixed seed either the first purchase costs at least one on every row or the policy stops without buying and averages $M/2$ on each pair. Consequently

$$
\frac{B_2}{B_3}\ \ge\ \frac{2^d}{2d+1}\ \longrightarrow\ \infty.
$$

**A further bound on scale.** Even fully sequential policies pay at least $2d-1+(2d+2)/n^2$ in worst-row expectation here. To see this, fix a seed and expand each batch into binary queries in a predetermined order, retaining every fee. For each pair record the depth of the first query separating it, starting at 1, or infinity if the policy stops with the pair unresolved. Its mean bill is at least this depth capped at $2d+1$, since stopping together costs $M/2\ge n\ge2d+1$ on average. The first $h$ levels contain at most $2^h-1$ nodes and each query separates at most one pair. Sum the lower bounds $n^2-(2^h-1)$ on the numbers of pairs with depth greater than $h$ for $h=0,\ldots,2d$. Divide by $n^2$ and average over seeds. Together with the policies above this gives $B_2/B_3\sim n/(2d)$ in both large-margin families.

## Independent finite checks

[Python](check.py) expands the binary matrix, detects variation within blocks and pairs, checks uniqueness, marginal ranges and sums, and charges complete sets of distinct positions before using any answers. All reported policy bills are worst-row expectations. Brackets denote bounds on the optimum.

| n | M | Rows | Columns | Sums | Fair guess | Two-batch scan | Three-batch rule | Optimal two-batch bill |
|---:|---:|---:|---:|---|---:|---:|---:|---:|
| 8 | 16 | 128 | 2,102 | 1,035 or 1,067 | 8 | 11 | 7 | 8 |
| 8 | 32 | 128 | 4,150 | 2,043 or 2,107 | 16 | 11 | 7 | [8, 11] |
| 16 | 32 | 512 | 16,520 | 8,228 or 8,292 | 16 | 20 | 9 | 16 |
| 16 | 64 | 512 | 32,904 | 16,388 or 16,516 | 32 | 20 | 9 | [16, 20] |
| 8 | 1 | 128 | 182 | 90 or 92 | 1/2 | 11 | 7 | 1/2 |
| 8 | 2 | 128 | 310 | 153 or 157 | 1 | 11 | 7 | 1 |

At $M=1,2$, the initial choice argument gives a floor of $\min(1,M/2)$, so both players optimally guess and tie. An independent arithmetic check of the public $n=8,M=16$ case also found 2,102 distinct columns, margin 16, two-batch optimum 8 and a three-batch guarantee of 7.

**Exhaustive relaxation at eight addresses.** First buy a subset of outer blocks. Reveal $i$ for free and resolve the row if its block was bought. Otherwise buy a subset of targets in that block, then receive $j$ for free and the answers to the selected tag-zero probes. This can simulate any original plan at no greater cost. Pay once per marked block in the first batch. For an unmarked block, $i$ determines the original first replies. Pay once per distinct target in that block from the original second batch. Once $j$ is supplied, all original replies are inferable except possibly at the matching target, where the purchased representative reveals $b$. The information is supplied only after each subset is chosen.

For the uniform row average, [the check](results.txt) minimizes over both terminal actions per transcript, all 256 final subsets per revealed block and all 256 initial subsets. At $M=16$ all subsets tie at both stages. At $M=32$ only the full final subset is optimal in an unresolved block and all initial subsets still tie. Both relaxed values are 8. These tie counts apply to the easier game. The exact original optimum for $M=4n$ and the exact three-batch optimum at large margins remain open here.

## Formal scope and reproduction

[Batches.lean](Batches.lean) represents a deterministic plan by a first list, a second list chosen from the first replies and a terminal decision from both transcripts. It allows even repeated queries at full price. `untouched` and `deterministic` prove the two counting steps. Dummy owners for global or nonseparating queries only give extra coverage credit.

[Mixtures.lean](Mixtures.lean) puts the hard row outside the seed quantifier. As in [#60](../55-formal/Mixture.lean), strict expected-cost comparisons must add and respect pointwise dominance. `tickets` verifies these laws for sums over finite seed lists, including repeated seeds for rational weights. For arbitrary real probabilities, the interpretation is supplied above by finite averaging. There are finitely many legal histories and deterministic plans. Pre-sampling private choices induces a distribution over those plans.

[Nested.lean](Nested.lean) connects `twoBatch` to actual column sums and threshold regret. [Encoding.lean](Encoding.lean) checks distinct rows and columns, full marginals, both decodings, the final zero regret, the OR identity and the arithmetic of exceeding any integer factor. The query counts of the exhibited policies, real-probability interpretation, immediate-guess arguments and sharper sequential bound are analytical. Lean does not solve an optimization over distributions.

With Lean 4.34.1 including `leanchecker`, Python 3.10+, GNU `sha256sum` and `TMPDIR` exported to writable scratch, run from this directory. The first command runs the finite check alone. The second checks the [manifest](SHA256SUMS), builds four modules with warnings as errors, replays them through the kernel and compares the [15 axiom reports](axioms.txt) and exact outputs. The only axioms reported are `propext`, `Classical.choice` and `Quot.sound`.

```sh
python3 -B check.py
bash verify.sh
```

## Prior work and limits

[Canonne and Gur, Definition 4.2 and section 4.3](https://arxiv.org/pdf/1702.05678#page=10) count $k$ adaptive transitions across $k+1$ query sets. Our two and three batches correspond to $k=1$ and $k=2$. Claim 4.3 gives a deterministic upper bound for iterated addressing. [Lemma 4.4](https://arxiv.org/pdf/1702.05678#page=11) bounds randomized linear queries with a success requirement. The argument here directly prices fees and errors on a restricted binary support. [Hellerstein et al., proof of Theorem 7](https://arxiv.org/pdf/2208.03810#page=11) use one address for stochastic Boolean evaluation. The [earlier project construction](../55-formal/README.md) likewise needs only two batches. Gating the second address inside the first block introduces another decision about which evidence to buy.

This construction uses a known, highly dependent support with many columns and a growing wrong-action cost. It isolates the value of another feedback opportunity for a common edit decision. Learning the support, noisy replies, computation and future accuracy are outside the model. The comparison cannot establish whether adding capacity beats retraining.
