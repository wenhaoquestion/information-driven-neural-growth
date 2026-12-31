# How many address bits must one noisy measurement combine?

[Issue #103](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/103) · [Frozen protocol](PROTOCOL.md) · [Lean bound](Threshold.lean) · [Exact results](results.txt)

**The optimal bill is $\Theta(d^2/s)$ uniformly for $1\le s\le d$.** Here $d$ is the depth of each of two addresses and $s$ is the largest number of address bits a single paid measurement can combine. In this three-batch game a bill linear in $d$ requires allowing measurements of width proportional to $d$. Width $\lfloor\sqrt d\rfloor$ gives order $d^{3/2}$.

The upper bound uses fixed groups of bits. The lower bound allows adaptive selection from **all** legal masks, as well as repeated reads, the full tagged probes, early guesses and rare expensive paths. The proof extends to arbitrary Boolean functions of the selected bits of one gated field or the outer address. The important constraint is on the **second** batch. Allowing wider measurements only in the last batch cannot restore linear cost when second-batch width is sublinear.

## One decision and its price

Use the [released rows](../67-formal/PROTOCOL.md) and [noisy model](../91-formal/PROTOCOL.md). Fix integers $d\ge3$ and $1\le s\le d$. Set $n=2^d$ and $M=2n$. Nature chooses $(i,j,b)$ before private coins, with $i,j$ integers in $[0,n)$ and $b$ a bit. All policies know the support.

* Original address fields give bits of $i$ and, for each block $u$, bits of $j$ gated by $i=u$, returning zero outside the block. Their global complements are available.
* Each target $(u,v)$ and tag $0\le t<M$ has two probes. Both return $b$ at that target. Elsewhere they are complementary. The first probe is zero outside block $u$. Within it at $j\ne v$, the probe reads bit $j-\mathbf 1_{\{j>v\}}$ of $t$, low bit first with zero padding.
* An extra read selects any nonempty subset of at most $s$ positions and returns their XOR. It uses either $i$ or a single block's gated $j$. Every block has these checks from the outset. No check uses $b$ or crosses blocks.

The original row sum $S$ has threshold $T=d+nd+n^2 M$. Every original complementary pair sums to one except the $M$ matching probe pairs, each summing to $2b$. Hence $S-T=(2b-1)M$. Keeping costs $(S-T)_+$ in regret and editing costs $(T-S)_+$. This models enabling one specified unit that changes a zero prediction to one on binary labels under half squared loss. The saving is $y-1/2$ per label $y$, hence $S-T$ overall. Extra measurements leave that saving unchanged.

Each purchase returns its true bit flipped independently with probability $1/8$. Pay one per copy, even within a batch. Commit each of at most three batches before any of its replies. Stop freely before or between purchases of whole batches. A private seed can jointly choose queries, stopping and action. Let $B(d,s)$ be the infimum over policies of the maximum over rows of expected purchases plus expected regret on that row.

Write $g=\lceil d/s\rceil$, $m=\lfloor(d-1)/10\rfloor$ and $D=m^2$. Our explicit bounds are

$$
\max\{1,\lfloor d/4\rfloor,\lceil D/s\rceil\}
\quad\le B(d,s)\le\quad
\min\{n,(2d+1)(2d+3),8dg+10d+4g+3\}.
$$

In particular $d^2/(400s)\le B(d,s)\le 30d^2/s$. The constants give a uniform guarantee, with no claim of sharpness.

## Sufficiency by grouping

Split each address into $g$ consecutive groups of at most $s$ bits. Estimate all groups of $i$ in one batch, then all groups of $j$ in the estimated block in one batch. Buy $2d+1$ copies of the first tag-zero probe at the estimated pair in the last batch. This probe equals $b$ at the target and zero everywhere else. Use majority for the final decision.

For two noiseless reply strings differing in $h$ positions, a competitor can tie or beat the truth in Hamming distance only when the number $Z$ of flips in those positions is at least $h/2$. By independence and Markov's inequality,

$$
\Pr(Z\ge h/2)\le 7^{-h/2}\mathbb E[7^Z]
=7^{-h/2}(7/8+7/8)^h=\alpha^h,\qquad \alpha=\sqrt7/4.
$$

This gives error below $2^{-d}$ for the final majority since $\alpha<1/\sqrt2$. For an address group of size $a$, choose $L=4(d+a)$ nonzero masks within that group. Specifically fix the lexicographically first length-$L$ list whose binary matrix $A$ satisfies

$$
\sum_{v\ne0} \alpha^{\operatorname{wt}(Av)}\le 2^{-d}.
$$

Here $v$ ranges over all nonzero $a$-bit differences, multiplication is modulo two and weight counts ones. Such a list exists. For independent uniform nonzero masks, any given difference has odd overlap with fraction $2^{a-1}/(2^a-1)>1/2$ of the masks. The expected sum is at most $(2^a-1)((1+\alpha)/2)^L<2^{-d}$ because $\alpha<2/3$ and $(5/6)^4<1/2$. All repeats are paid.

Decode each group by nearest word, preferring smaller indices on ties. Differences from **any** true word run through the same list of $Av$. The displayed sum bounds the conditional error of every group, given correct earlier estimates. A union bound over first failures, including the last majority, gives expected regret at most $2n(2g+1)2^{-d}=4g+2$. The fees are $2(4dg+4d)+2d+1$, even on a wrong block. This proves the grouping bound. Since $g\le2d/s$, $s\le d$ and $d\ge3$, its coefficient relative to $d^2/s$ is at most $16+10+11/d<30$.

A fair immediate guess pays $n$. Repeating each ordinary bit $2d+1$ times and then the same final probe $2d+1$ times costs $(2d+1)^2$ in fees and at most $2(2d+1)$ in regret. This recovers the [width-one control](../91-formal/README.md), since singleton masks duplicate original fields. At $s=d$, one group per address gives the previous $18d+7$ guarantee.

## Necessity for adaptive policies

### Elementary floors

Fix an address pair and average its two bits equally. Freeze the private coins, leaving the noise random. At any complete stopped transcript of length $r$, the same replies force the same choices under both bits. Each reply changes their likelihood ratio by a factor between $1/7$ and 7. Conditional error is therefore at least $1/(1+7^r)$. With $k=\lfloor d/4\rfloor$, if $r\ge k$ the fees suffice for a floor of $k$. Otherwise regret is at least $2n/(1+7^k)\ge2^k\ge k$. The floor of one follows because a nonempty transcript costs at least one and an empty transcript incurs average regret $n$. Average over seeds, then take the worse row.

### Count the inputs of a mask without changing the observation

Assume $d\ge11$. Fix a seed and pad stopped paths with empty batches. Use the same distribution for every seed, uniform and independent over $i$, the high half $n/2\le j<n$, and $b$. Each off-target tag position in the active block is at least $j-1\ge d+1$. Since $t<2^{d+1}$, every off-target probe on these rows equals its orientation before noise.

Fix a block untouched by gated reads or probes in the first batch. Within this block all first answers have a common distribution across $j,b$. Condition on a first transcript. The second list $X$ of length $q$ is now fixed. Define $I(X)$ by counting each original read once and each extra mask once per selected position. Thus $I(X)\le sq$. The expansion is a counting device. There are still exactly $q$ independent noisy replies, each with its original law.

Suppose $I(X)<D$. Remove the high targets directly probed by $X$ in this block. Let $J$ be the remaining addresses, so $|J|\ge n/2-q$. Before seeing second replies, conditional on this restriction $j$ is uniform on $J$ and the bit is still fair. Fix any second reply string $y$. Write $w_j$ for its likelihood at $j$ times $8^q$, the product of a 7 per match and a 1 per mismatch. Both bits give the same weight.

For $j,k\in J$, let $\Delta(j,k)$ count occurrences of differing active inner bits in the expanded second list. An original inner field or its complement contributes one when that bit differs. One mask output can differ only if at least one of its inputs differs. All other replies agree before noise. In particular **even when several differences cancel under XOR**, the number of differing true outputs is at most $\Delta(j,k)$. Consequently

$$
w_j\le 7^{\Delta(j,k)}w_k.
$$

This argument works for any fixed Boolean function of each listed set of inputs. It requires no simulation of a noisy parity by noisy individual bits.

### A short final purchase misses too much probability

The history selects a common final list $Q$. If $|Q|\ge D$, fees already give the conditional floor $D$. Otherwise split $J$ into targets directly probed in $Q$ (set $H$) and the rest (set $U$). Only an original matching probe can see $b$.

For each $j\in H$, take two disjoint sets of $2m$ low bit positions each. There is room since $d-1\ge10m$. Flip one position from each set in $j$ to form a grid of $4m^2=4D$ distinct high candidates. Discard inner indices of probes in $X$ or $Q$, including probes of other blocks. This removes fewer than $2D$ candidates, and all remaining ones belong to $U$. Every input occurrence of $X$ contributes to the differing-bit count for at most $2m$ grid candidates. Thus the total count across the entire grid is at most $2m I(X)<2mD$. Some remaining $k\in U$ has $\Delta(j,k)\le2m$.

Writing $W(A)=\sum_{j\in A} w_j$, each hit therefore has weight at most $7^{2m}W(U)$. We may reuse the same witness. Since $|H|\le|Q|<D$,

$$
W(J)\le (1+D\,7^{2m})W(U).
$$

At a missed target both bits give identical final reply distributions. Every action rule then pays average regret $n$, even if it uses all final answers. Thus conditional on $J,y$ the final fee plus expected regret is at least

$$
n\frac{W(U)}{W(J)}\ \ge\ \frac{n}{1+D\,7^{2m}}\ \ge\ D.
$$

The last inequality follows from $D\le2^{2m}$, $7^{2m}\le2^{6m}$ and $10m+1\le d$. It also implies $2D\le n$. This is a lower bound for the **terminal decision** without imposing address recovery. It holds separately at every $y$, including histories where the learner chooses to guess or spend heavily. It puts no width restriction on the final masks.

### Pay for earlier coverage and average over seeds

Set $R=\lceil D/s\rceil$. If $q\ge R$, batch two alone suffices. Otherwise $I(X)\le sq<D$. Average the **final** floor over $y$ conditional on $J$, drop subsequent costs for removed targets and pay $q$ once for everyone. This gives

$$
q+\frac{|J|}{n/2}D\ \ge\ q+(1-2q/n)D\ \ge\ D\ \ge\ R.
$$

This applies to every first transcript in every untouched block. A first batch of length $a$ can touch at most $a$ blocks since no read joins blocks. If $a\ge R$ its own fees suffice. Otherwise averaging and adding first fees gives at least $a+(1-a/n)R\ge R$. Average over seeds and take the maximum over rows, which is at least the same fixed row average. No adversary sees the seed.

Since $d\le20m$ for $d\ge11$, $R\ge d^2/(400s)$. For smaller depths the floor of one suffices. On paper the same lower bound holds if only second-batch inner masks are width limited. First and final mask widths played no role. In the second list we can count an outer mask once regardless of width because its reply law is constant inside the block and contributes zero to the differing-bit count.

## Finite controls and a failure of disjoint pairing

[check.py](check.py) independently expands all 512 depth-four rows of 16,520 original columns and scores them at $T=8260$. [verify.sh](verify.sh) compares every byte with the [released column generator](../67-formal/check.py). The experiment uses the [frozen lists](PROTOCOL.md), 12 reads per address and nine copies of the final tag-zero probe. It enumerates all $2^{12}$ noisy words per address, splitting ties uniformly among nearest addresses. For each row it sums over **all** estimated outer and inner addresses. On a wrong block the noiseless address word is all zeros, with the same independent flips as on an active block. All 33 reads are charged.

| Depth four policy | Maximum width | Bill at bit zero | Bill at bit one |
|---|---:|---:|---:|
| Fair guess | — | 16 | 16 |
| Repeated single bits | 1 | 33.079433 | 42.512857 |
| Disjoint pairs | 2 | 33.079433 | 44.010324 |
| Overlapping pairs and singletons | 2 | 33.079433 | 39.686226 |
| Only two-bit masks | 2 | 33.079433 | 57.891870 |
| Masks 4 through 15 | 4 | 33.079433 | 39.629124 |

The [exact fractions](results.txt) show that grouping need not improve a fixed small design. The disjoint pairs lose to repetition here. Overlap helps at identical fees. Using only even masks confounds every address with its bitwise complement, so all words yield ties. When $b=0$ every chosen first tag-zero probe equals zero before noise, explaining the common bill. Guessing beats all these measurement policies.

**Independent arithmetic check.** A two-bit group sends each bit and their XOR twice. The probability of decoding it correctly is

$$
p=(7^6+6\cdot7^5+7\cdot7^4+2\cdot7^3)/8^6=14749/16384.
$$

By linearity of the code and uniform tie breaking take the zero word. With zero or one flip the truth wins. There are three ways to place two flips in the same repeated pair, each giving a three-way tie. The other twelve two-flip patterns give two-way ties. With three flips only the eight patterns having one flip per repeated pair retain the truth, each in a four-way tie. With more flips some competitor is strictly closer, since a competitor toggles any two repeated pairs. These counts give the displayed coefficients. Both addresses are correct with probability $p^4$. With nine-copy majority error $e=166583/67108864$, the worst bill is $33+32[p^4e+(1-p^4)(1-e)]$. A separate public calculation and the row replay agree exactly.

At **depth eight** we double the repetitions per four-bit group and use 17 final copies. The nearest-word choices factor across disjoint groups, including their uniform ties. Enumerating all local words verifies the same success probability at every group input. If a group succeeds with probability $z$ and has $a$ bits, both addresses are correct with probability $z^{16/a}$. This uses independence on the active block conditional on first success. Any wrong pair yields a zero probe before noise. With 113 fees each, the worst bills are **229.814365** for single bits and **177.059779** for pairs. Both beat the fair guess at 256. This is a group calculation, without expanding the depth-eight matrix. Neither depth establishes a finite optimum.

The replay also checks all 496 combinations of high five-bit addresses and nonzero five-bit masks on a two-by-two candidate grid. It tests the numerical inequalities for every $s$ at depths 3 through 256.

## What Lean verifies

[**Width.threshold**](Threshold.lean) gives the conditional bound $R$ including the second fees, under the stated surviving-list and grid hypotheses. Its key step [**Width.incidence**](Incidence.lean) gives the stronger **final-only** floor $D$ when $I(X)<D$. This final-only step is the one used above when paying for removed targets. The supplied final list and action can depend arbitrarily on the history.

* [Masks.lean](Masks.lean) models original columns and one-bit functions of lists of positions at a single gate. `gate` checks the XOR specialization. `aggregate` bounds input occurrences by $sq$. `contraction` proves that compression cannot increase the distance between the two true reply strings. `same` proves equality between the two bits absent a matching original probe.
* [Incidence.lean](Incidence.lean) applies the [earlier grid witness](../91-formal/Grid.lean) to the expanded second list and just the original columns of the last list. The grid premise requires $4D$ distinct candidates, at most $2m$ incidences per expanded occurrence, and inclusion of each unmarked candidate in the missed list. The earlier owner map assigns address columns index zero, outside the high half. The likelihood and final costs use the actual lists. `mass` scales a second likelihood by $8^q$. `price` scales the pair-averaged final cost by $2\cdot8^{|Q|}$, summing all final flip outcomes and using the [original regret](../67-formal/Nested.lean).
* [Threshold.lean](Threshold.lean) proves the integer ceiling rules, the factor 400 for $d\ge11$ and the arithmetic for paying for removed blocks or targets.

The construction of the high-address lists and candidate grid, their application at each history, probability normalization and averaging over histories and seeds are paper arguments. So are the elementary floors, the grouping construction, and the upper-bound constants. The finite checks are exact synthetic calculations separate from the kernel proofs.

## Prior work and interpretation

[Chung, Lee, Kim and Hero, Proposition 1 and Theorem 1](https://arxiv.org/pdf/1809.00901#page=6) study recovery of all binary labels from randomly chosen parity subsets. Their sample rates depend on average degree, with a specified soliton design covering a broad range of maximum degrees. [Kim and Chung's conference paper](https://doi.org/10.1109/ISIT44484.2020.9174227) considers varying degree and worker reliability. In their [longer analysis, Section II and Theorem 1](https://arxiv.org/pdf/2001.11775#page=5), queries are independently sampled, the degree distribution and its maximum stay fixed as the label count grows, and error rates can depend on degree and worker. With degree-independent noise their recovery threshold exhibits inverse average-degree dependence.

Here the controlled quantity is a maximum width that can grow with depth. The learner chooses subsets using prior replies and can buy probes directed at individual targets. Its task is one action with growing mistake cost. Neither random-design coverage nor failure to recover the whole label vector proves the lower bound. Instead we compare the likelihoods of nearby targets left outside the last purchase.

A fixed representation with enough inputs per read can make evidence for one structural choice cheap. This is a result about paid noisy measurements. It assumes free mask availability, computation and storage, and independent noise even for wide masks. [Installation costs and reach limits](../98-scheduler/README.md) are separate questions. The model supplies no training or field evidence.

## Reproduce

Use Lean 4.34.1 with `leanchecker`, Bash, GNU sha256sum and Python 3.10 or later. Set `TMPDIR` to writable scratch storage and run from the repository root.

```bash
cd research/adaptive_growth/103-formal
python3 -B check.py
bash verify.sh
```

The script checks the [manifest](SHA256SUMS) and [released input hashes](PREVIOUS.sha256), builds ten modules with warnings fatal in a fresh directory, replays each with `leanchecker` and compares the reports and results exactly. It uses the sibling directories `67-formal` and `91-formal` or the pinned base `361036c38043250cf9819783d4a91144fa58cf5f` for a sparse checkout. It copies the earlier `check.py` as `previous.py`. Tested on Linux with Python 3.12.3. All [33 axiom reports](axioms.txt) use subsets of `propext`, `Classical.choice` and `Quot.sound`. `Width.incidence` and `Width.threshold` use all three.
