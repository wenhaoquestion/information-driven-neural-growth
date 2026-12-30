# How many possible final measurements does one edit need?

[Issue #79](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/79) · [Protocol](PROTOCOL.md) · [Lean certificate](Randomized.lean) · [Exact replay](results.txt)

A learner can decide whether to enable one specified unit for a bill linear in address depth $d$ on the [released two-address family](../67-formal/README.md). This requires a large choice of measurements even when the learner ultimately buys only one final set. For each fixed $C>2$, the least number $K_C(d)$ of sets available per private seed for a worst-row expected bill at most $Cd$ satisfies

$$
\boxed{\displaystyle K_C(d)\sim\frac{4^d}{(C-2)d}} \qquad (d\to\infty).
$$

For $0<C\le 2$ the target is eventually impossible even with unlimited choice. For example, at $d=4$ the target $3d=12$ needs **at least 16 and at most 44** sets. At $d=3$ it needs none.

The finite lower bound in Lean already forces order $4^d/d$ for fixed $C$. The sharp leading constant comes from also counting the replies needed to select an entry, proved below on paper. The size parameter counts possible sets. A short program can describe the partition used here. This result gives no lower bound on physical storage or model parameters.

## One decision, three purchases

Use $d\ge3$, $n=2^d$, $N=n^2$ and $M=2n$. A target is a pair $(i,j)$ with $0\le i,j<n$. There are two rows per target, indexed by $b\in\{0,1\}$. Everyone knows the support. All $2T$ binary columns are available, where $T=d+nd+NM$.

* Buy any bit of the outer block $i$ or its complement.
* For each block $u$, buy any bit of $j$ gated by $i=u$ (zero elsewhere), or its global complement.
* For each target $(u,v)$ and tag $0\le t<M$, two probes both equal $b$ at the target. Elsewhere the probes are complements. The first is zero outside block $u$. Inside it, write the tag bits low to high at addresses other than $v$ in increasing order, padding with zeros. In particular the first tag-zero probe is one exactly on the target's $b=1$ row.

Each pair of complementary address fields contributes one to the full sum $S$. The matching probes contribute $2b$ per tag in place of one. Thus $S-T=(2b-1)M$. Keeping incurs regret $(S-T)_+$ and editing incurs $(T-S)_+$. This implements the [single-unit decision](../67-formal/README.md) on binary labels under half squared loss. Changing a zero readout to one saves $y-1/2$ per label $y$, so the total saving is $S-T$. There is no additional fixed edit charge.

Nature fixes one row before the private seed. The seed fixes the entire strategy, including a menu of at most $K$ sets **before any replies**. After up to two unrestricted batches the learner may buy one menu entry. Every batch is fixed before its replies. Stop for free at any point between batches or before starting. Entries can overlap one another. If any member has already been read, the entire entry is ineligible. No pruning, union or rewriting. Unused entries cost nothing.

For a strategy write $B$ for the maximum over rows of the expected total on that row, including both purchases and regret. Charge the whole selected set even if one reply already determines the decision. A mistake costs $2n$. We allow guessing and early stopping throughout. Let $K_C(d)=\infty$ if no strategy achieves the target.

## Sufficiency and controls

Partition the $N$ targets in lexicographic order into consecutive groups of size at most $g$ using $\lceil N/g\rceil$ groups. Store one entry per group containing its first tag-zero probes, one per target. Read all $d$ outer bits, then the $d$ inner bits gated to that block. Choose the group containing the decoded target and take the OR of its replies. Exactly one group member can return one, and it returns $b$. Every purchased entry is eligible.

This costs at most $2d+g$ with zero regret. Choose $g=\lfloor(C-2)d\rfloor$ once it is positive. For $g=1$ the bill is $2d+1$, the unrestricted three-batch control. There is also a tie using half as many entries. Skip the lowest inner bit and buy both possible probes, paying $2d-1+2$. In general, skipping $r$ low bits uses $N/2^r$ entries and costs $2d-r+2^r$ for $0\le r<d$.

With two batches only, a fair immediate guess pays $n$ in expectation on each row. Reading $i$ and buying all $n$ probes for that block in batch two pays $d+n$. The following bound at $K=0$ proves that the guess is optimal even against arbitrary adaptive second purchases.

## A finite lower bound

For each integer $u\ge0$ with $2u\le n$,

$$
\boxed{\displaystyle B\ \ge\ 2u-\frac{Ku^2}{N}.}
$$

Fix a seed. Use the **same uniform distribution on all rows** for every seed. Average the two bills at each target, then sum over targets, so the total is $N$ times the uniform mean. Set the desired contribution per target to $\lambda=2u$. Treat stopped paths as having empty remaining batches.

1. A first purchase of $k$ columns marks at most $k$ blocks via gated fields or probes. Set aside all targets in those blocks. First fees alone contribute $Nk\ge kn\lambda$, enough for those targets. In each other block all first replies are constant across $j,b$, even if they disclose $i$.
2. In such a block the common second batch of size $q$ can probe at most $q$ targets there. Set them aside too. The second fees in this block contribute $nq\ge q\lambda$.
3. On each remaining target the two rows have identical transcripts so far. They select the same final entry or both stop. If no purchased probe distinguishes them, the action is the same and the pair's average regret is $n\ge\lambda$. If the final entry distinguishes them, its size $z$ is paid on both rows. The deficit from $\lambda$ is at most $(\lambda-z)_+$.

One entry can distinguish at most $z$ distinct targets across **all** histories because each column distinguishes at most one. Its total deficit allowance is at most $z(2u-z)_+\le u^2$. For $z\le 2u$ the product equals $u^2-(z-u)^2$, and for larger $z$ it vanishes. Summing over the menu bounds the total deficit by $Ku^2$. Overlapping entries only overcount the allowance. Divide by $N$, average over seeds and take the maximum over rows, which is at least their mean. No step selects a different adverse row for each seed.

At $K=0$ take $u=n/2$ to obtain $n$. The same argument on paper works for real $\lambda\in[0,n]$ with allowance $\lambda^2/4$ per entry. Thus if $B\le Cd$ and $2Cd\le n$, taking $\lambda=2Cd$ forces $K\ge N/(Cd)$. In the integer certificate alone, $u=\lceil Cd\rceil$ gives $K\ge N/\lceil Cd\rceil$ once $2u\le n$.

## Counting earlier replies gives the constant

Assume $B\le L=Cd<n$. Some deterministic plan in the mixture has uniform mean at most $L$, since the uniform mean averaged over seeds is at most $L$ and the legal game is finite. Work with this plan only. Keep the targets in step 3 where the final entry distinguishes the two rows. Write $H$ for their number and $x=H/N$.

Every other target can be charged $n$ in aggregate using steps 1 and 2 with $\lambda=n$ and the missed pairs' regret in step 3. Consequently $n(N-H)\le NL$ and $x\ge1-L/n>0$. We now use a **separate** bound on the same total, dropping all costs of the other targets. This avoids counting earlier fees twice.

For a kept target $p$ let $\ell_p$ be the number of replies before the final batch and $z_p\ge1$ its selected entry size. Both rows at $p$ pay at least $\ell_p+z_p$. Overbars below average uniformly over these $H$ targets. Thus $L\ge x(\bar\ell+\bar z)$.

Distinct reply strings before the final batch are prefix-free. The first length is fixed, and equal first strings determine equal second lengths, even for empty batches. Each string determines a single entry of size $z$ and therefore occurs for at most $z$ kept targets. Grouping by string gives

$$
\sum_{p=1}^H \frac{2^{-\ell_p}}{z_p}\le 1.
$$

Indeed each distinct string of length $\ell$ contributes at most $2^{-\ell}$, and its binary extensions to the maximum length are disjoint from the others' extensions. This is the [prefix-code bound](https://web.stanford.edu/class/ee376a/files/2017-18/lecture_6.pdf#page=2). Taking the geometric mean and using base-two logarithms yields

$$
\bar\ell \ge \log H-\overline{\log z}.
$$

For integers $z\ge1$, $2^{z-1}\ge z$ by induction. Hence $z-\log z\ge1$, and

$$
L\ge x(\log H+1)=x(2d+\log x+1)\ge 2d+1-o(1).
$$

The last estimate uses $1-x\le Cd/2^d$. This rules out $C\le2$ eventually. Together with the singleton construction it also puts the unrestricted three-batch optimum within $o(1)$ of $2d+1$.

For the menu constraint, let $h_A$ count kept targets selecting entry $A$. Then $h_A\le |A|$ even when different strings choose the same entry. Cauchy–Schwarz gives

$$
H\bar z=\sum_A h_A |A|\ge\sum_A h_A^2\ge H^2/K.
$$

Here $H>0$ forces $K>0$. By concavity $\overline{\log z}\le\log\bar z\le\log(L/x)$. Combining the bounds gives

$$
\frac{xN}{K}\le\bar z\le L/x-\log H+\log(L/x)
=(C-2)d+\log d+\log C+o(1).
$$

For fixed $C>2$, $x\to1$ and the partition upper bound has $\lfloor(C-2)d\rfloor$ targets per full group. The leading constants agree. These estimates leave the lower-order terms unresolved.

## Exact checks on complete rows

[check.py](check.py) expands rows independently of the previous column generator, checks distinctness and sums, and runs the strategies through paid batch queries. It tests every row and seed for each listed strategy, including the full price of each OR group. The seed average precedes the maximum over rows. [Full results](results.txt) include every tested group size, a mixture of two cyclic offsets and rejection of an overlapping entry. The code also checks the integer bound for every allowed $u$ on each strategy.

| Strategy | $d=3$ sets | Bill | $d=4$ sets | Bill |
|---|---:|---:|---:|---:|
| Fair guess | 0 | 8 | 0 | 16 |
| Two-batch scan | 0 | 11 | 0 | 20 |
| Full address, singleton | 64 | 7 | 256 | 9 |
| Skip one bit | 32 | 7 | 128 | 9 |
| Full address, groups of four | 16 | 10 | 64 | 12 |
| Skip two bits | 16 | 8 | 64 | 10 |
| Rotate block allocations | — | — | 44 | 95/8 |

For $d=4$, $u=8$ gives $B\ge16-K/4$. At $K=15$ this is $49/4>12$. A separate arithmetic check of the public example agreed on this exclusion and on sufficiency of 64 sets. The [additional comparator](MIXTURE.md) improves sufficiency. Uniformly rotate six consecutive blocks among 16. In those six skip two inner bits, in the others skip three. The menu has $6\cdot4+10\cdot2=44$ entries per seed. Each rotation costs 10 in six blocks and 13 in ten. **Every fixed rotation fails** the worst-row target of 12, yet the mixture costs $(6\cdot10+10\cdot13)/16=95/8$ on every row. Optimality of this mixture and the exact minimum at $d=4$ remain open here. For $d=3$, $8<3d$, so the guess alone suffices.

## What the kernel checks

* [Capacity.lean](Capacity.lean) proves `Stored.square` and `Stored.menuCredit`. The formal sum over both rows of each target doubles the deficit allowance.
* [Menu.lean](Menu.lean) models a deterministic seed by lists of purchases and functions of earlier replies. The final list must be empty or a committed entry. `Stored.finalPair` and `Stored.deterministic` prove the charge using [the released coverage lemma](../67-formal/Batches.lean). Lists allow repeats at full price. Legal sets embed by fixing an order and padding stops with empty lists. Unreachable histories can always stop. The relaxation also assigns dummy targets to address columns, so it can overestimate coverage.
* [Randomized.lean](Randomized.lean) uses the actual [binary columns and loss](../67-formal/Nested.lean). `Stored.uniform` specializes the total to this matrix. `Stored.commonRow` and `Stored.randomized` put one row outside the seed comparison. For that row, the theorem rules out a strict comparison placing $N$ times its bill plus $Ku^2$ below the constant $2uN$. Strict comparisons must add and respect pointwise dominance. [BatchGap.tickets](../67-formal/Mixtures.lean) verifies these laws for uniform lists of seeds with repetitions. `Stored.fifteen` proves $49$ times the list length is at most four times the summed cost on some row. Use a nonempty list to divide by its length.

On paper, nonnegative real weights summing to one also satisfy the two laws by linearity and monotonicity. Any private randomization induces weights on finitely many legal plans after fixing the entire seed. The embedding of strategies, real interpretation, real cap extension, explicit upper policies and reply-count argument are analytical. The matrix replay is finite synthetic evidence. No exhaustive policy search is claimed.

## Relation to earlier work

[Canonne and Gur, Claim 4.3 and Lemma 4.4](https://arxiv.org/pdf/1702.05678#page=10) use iterated addressing to separate adjacent levels of decision-tree adaptivity, including a randomized linear-query lower bound in their regime. Their $k$ adaptive transitions permit $k+1$ query batches. The addressing idea carries over. Here we hold the batch limit at three, restrict the number of available final sets, and price errors together with individual binary measurements.

[Kurtz, Theorem 2](https://arxiv.org/pdf/2409.12630#page=5) gives agreement of optimal first-stage solutions with two-stage robust optimization for at least $n_\xi+1$ policies under hypotheses including convex uncertainty and a continuous objective concave in uncertainty for each decision pair. There the realized scenario selects among recourse decisions. Our finite support is nonconvex and the learner only sees purchased replies. Each stored object buys more information before the keep/edit decision. That recourse bound does not settle this question.

The result isolates the breadth of measurement choice that supports cheap evidence gathering for **one** edit. It depends on known, highly structured rows, growing mistake cost, and unpriced menu preparation and lookup. It makes no comparison of trained networks or claim of gains in a field deployment.

## Reproduce

Use a checkout containing this directory and [the released input directory](../67-formal/README.md), or a sparse checkout with commit `5c3d6a077363bfa3df57028995ca9d580d1a17aa` available. From the repository root, with a writable scratch directory in `TMPDIR`, run

```bash
cd research/adaptive_growth/79-formal
python3 -B check.py
bash verify.sh
```

The [verification script](verify.sh) checks [local hashes](SHA256SUMS) and [previous inputs](PREVIOUS.sha256) (the prior `check.py` is copied as `previous.py`). It builds in a fresh scratch directory, fails on Lean warnings, replays all six modules with `leanchecker`, and compares [axiom reports](axioms.txt) and finite results. It compares every matrix byte and the thresholds to the released generator. The two matrices have 128 rows by 2,102 columns and 512 rows by 16,520 columns.

Tested with Linux Lean 4.34.1, Python 3.12.3, Bash and GNU sha256sum. All 16 axiom reports use only subsets of `propext`, `Classical.choice` and `Quot.sound`. The main `Stored.randomized` and `Stored.fifteen` reports use all three.
