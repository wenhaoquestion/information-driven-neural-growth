# Fixed parity measurements cut the noisy cost of one edit from quadratic to linear

[Issue #91](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/91) · [Frozen protocol](PROTOCOL.md) · [Lean theorem](Grid.lean) · [Exact replay](results.txt)

With three batches and independent reply errors of probability $1/8$, the best worst-row expected bill on the [two-address family](../79-formal/README.md) is **$\Theta(d^2)$ with the original columns**. Adding a fixed public list of at most $8d$ noisy address checks per block brings it to **$\Theta(d)$**. All purchases cost one. The extra checks never read the answer bit.

Both learners can use any final query set. The original learner can repeat bits, guess, spend heavily on rare paths or probe many candidate targets together. In blocks untouched by the first batch, a short second batch leaves plausible nearby targets after *every* reply string. Missing even a small fraction of their probability can cost more than the entire query budget.

## Model and bounds

Use $d\ge3$, $n=2^d$ and $M=2n$. Nature fixes a row $(i,j,b)$ with $0\le i,j<n$ and $b$ a bit before private randomization. Both learners know the support. The [released columns](../67-formal/PROTOCOL.md) are as follows.

* The outer fields are the $d$ bits of $i$. Each block $u$ has the $d$ bits of $j$ gated by $i=u$, returning zero elsewhere. All global complements are available.
* For each target $(u,v)$ and tag $0\le t<M$, two probes both equal $b$ at that target and are complementary elsewhere. The first is zero outside block $u$. Within it, at $j\ne v$, it reads bit $j-\mathbf 1_{\{j>v\}}$ of $t$, counting from zero and padding with zeros.

Each address field and its complement contribute one to the original row sum $S$. Each off-target probe pair contributes one. At the matching target they contribute $2b$ per tag. Thus for $T=d+nd+n^2M$, $S-T=(2b-1)M$. Keep incurs $(S-T)_+$ and edit incurs $(T-S)_+$. This is the [single-unit decision](../67-formal/README.md) under half squared loss, where enabling a unit changes a zero prediction to one and saves $y-1/2$ on a binary label $y$. The extra measurements leave $S$ and $T$ unchanged.

Choose up to three lists of queries, fixing each before any reply in that list. Pay for **every** copy. The observed bit is flipped independently on each purchase, including repeats. Stop freely before or between batches and act using the available history. The seed can jointly govern all choices. A policy’s bill is the maximum over rows of its expected purchases plus expected regret on that row. Let $B_0$ and $B_+$ be the infima of this bill with original and augmented measurements respectively.

Set $m=\lfloor(d-1)/10\rfloor$. The bounds proved below are

$$
m^2 \le B_0 \le \min\{n,(2d+1)^2+2(2d+1)\},
\qquad
\lfloor d/4\rfloor \le B_+ \le \min\{n,18d+7\}.
$$

The second lower bound also applies to $B_0$. These are order bounds. For example at $d=2000$ the original bill is at least $199^2=39601$ and the augmented bill at most $36007$. This example follows by substitution, without expanding a matrix of that size.

## Why the original representation costs quadratically

Take $m\ge1$ and write $D=m^2$. We will use

$$
D(1+D\,7^{2m})\le 2^d=n. \tag{1}
$$

Indeed $D\le2^{2m}$, $7^{2m}\le2^{6m}$ and $10m+1\le d$. In particular $D\le n/2$. For $m=0$ the stated quadratic lower bound is trivial.

Fix all private coins and pad stops with empty batches. Keep the reply noise random. Use one distribution throughout, uniform on blocks $i$, high inner addresses $n/2\le j<n$ and both bits $b$, independently. A probe *targets* $(i,j)$ if both addresses match. For a high $j$, the off-target tag position within block $i$ is at least $j-1\ge d+1$, beyond every bit of $t<2^{d+1}$. Consequently **all off-target probes on these rows return their orientation before noise**. Only a matching probe reads $b$.

### Two short lists cannot protect all plausible targets

In an outer block with no first-batch gated field or probe belonging to that block, the first replies have the same law for every $j,b$. Fix that block and any first transcript. Let $X$ be the second list of length $q<D$. Among the high addresses remove those targeted by any probe in $X$, leaving a set $J$ with at least $n/2-q$ elements. Conditional on this restriction, before seeing the second replies, the address and bit remain independent and uniform.

For a second reply string $y$, let $w_j$ be its likelihood at $j\in J$ multiplied by $8^q$. Each match with a true reply contributes a factor of 7 and each disagreement a factor of 1. Both bits give the same $w_j$. At this history the learner selects the same last list $Q$ for all surviving rows. For $j,k\in J$,

$$
w_j\le 7^{\Delta(j,k)}w_k,
$$

where $\Delta(j,k)$ counts occurrences in $X$ of gated bits in this block on which $j,k$ differ. Complements count equally. Other measurements agree before noise. The product bound compares likelihoods at the **same** string.

If $|Q|\ge D$, the learner already pays $D$ on this history. Otherwise partition $J$ into targets hit by a probe in $Q$ and targets missed, denoted $H$ and $U$. For **each** $j\in H$ there exists $k\in U$ with $\Delta(j,k)\le2m$.

To see this, select two disjoint groups of $2m$ low bit positions each, possible since $d-1\ge10m$. Flip one position from each group in $j$. This gives $4D$ distinct high addresses. Exclude the inner indices of all probes in $X$ and $Q$, even probes in other blocks. This removes fewer than $2D$ candidates. Every remaining candidate belongs to $U$. Now sum $\Delta(j,k)$ over the original grid of $4D$ candidates, using only the gated-bit count even on excluded candidates. Each purchased copy contributes at most $2m$ since a given position occurs in at most $2m$ flips. The sum is at most $2mq<2mD$. Thus some remaining candidate has count at most $2m$. The argument counts every repetition and allows targeted probes in both lists.

Write $W(A)=\sum_{j\in A} w_j$. Even if all the witnesses coincide, each hit has weight at most $7^{2m}W(U)$ and $|H|\le |Q|<D$. Therefore

$$
W(J)\le (1+D\,7^{2m}) W(U).
$$

For every missed target the two rows have identical distributions of the last replies. Any terminal decision, however it uses those replies, pays average regret $M/2=n$ over the two bits. Hence conditional on $J$ and $y$ the expected final bill is at least

$$
n\,W(U)/W(J)\ge D
$$

by (1). This also covers stopping without a final purchase. The bound holds separately at every second transcript, so choosing an expensive final batch only on selected histories cannot defeat it.

### Paying for the targets set aside

Average the result over second transcripts conditional on $J$. Including the second fees and dropping all subsequent costs on removed targets gives, in this untouched block at the fixed first history,

$$
q+\frac{|J|}{n/2}D\ \ge\ q+(1-2q/n)D\ \ge\ D.
$$

For $q\ge D$ the second fees alone suffice. This bound is uniform in the first transcript. A first purchase of length $a$ can touch at most $a$ outer blocks by gated fields or probes. Outer address bits can reveal the block but convey no inner information. If $a<D$, average over blocks and add the first fees to get at least $a+(1-a/n)D\ge D$. If $a\ge D$, those fees suffice.

This proves the uniform-distribution lower bound for each seed. Average over private coins and take the maximum over rows, which is at least that same row average. The row distribution never depends on the seed. No pathwise cap on spending was assumed.

## Upper bounds with independent flips

A fair immediate guess costs $n$ in either game. For the measurement policies, first estimate $i$, then estimate $j$ using only the estimated block, then buy $r=2d+1$ copies of the first tag-zero probe at the estimated target and take a majority. That probe is zero off target and equals $b$ on target.

If two noiseless words differ in $h$ bits, a competitor can tie or beat the truth in Hamming distance only if at least $h/2$ of those bits flip. With $Z$ the flip count, Markov's inequality on $7^Z$ bounds this probability by

$$
7^{-h/2}(7/8+7/8)^h=\alpha^h,\qquad \alpha=\sqrt7/4<2^{-1/2}.
$$

Here we used independence to obtain $\mathbb E[7^Z]=(7/8+7/8)^h$. This includes ties. In particular an $r$-copy majority fails with probability below $2^{-d}$.

**Original upper bound.** Read each outer bit $r$ times and each chosen inner bit $r$ times. Conditional on all earlier estimates being correct, each of the $2d+1$ majorities fails with probability below $2^{-d}$. A union bound over first failures gives expected regret at most $2(2d+1)$ on every row. Fees are $(2d+1)^2$ even when a wrong block is selected.

**Fixed redundant family.** Use one list of nonzero $d$-bit masks for the outer address, and the same list gated to each inner block. A mask reads the XOR of the selected address bits. A wrong inner block returns zero before noise. A repeated mask is a new paid read. For $d\ge4$ fix the lexicographically first list of length $8d$ satisfying

$$
\sum_{v\ne 0}\alpha^{\operatorname{wt}(Av)}\le 2^{-d}, \tag{2}
$$

where $A$ has the masks as rows, multiplication is over binary bits modulo two, and weight counts ones. This deterministic specification is made before nature's choice.

To prove existence, draw the rows independently uniformly from the nonzero masks. For each fixed nonzero difference $v$, the fraction giving one is $2^{d-1}/(2^d-1)>1/2$. Thus the expectation of the left side is at most

$$
(2^d-1)((1+\alpha)/2)^{8d}<2^d(5/6)^{8d}<2^{-d},
$$

using $\alpha<2/3$ and $(5/6)^4<1/2$. For $d=3$ the frozen list uses all seven nonzero masks three times each. Every nonzero difference has weight 12 and $7\alpha^{12}=823543/16777216<1/8$.

Choose a minimum-distance address, breaking ties by smaller integer. For each true address, the competitor differences run through all $v\ne0$. The pairwise estimate and (2) thus control the **maximum** address error by $2^{-d}$. Apply this first to the outer address, then conditional on its success to the active inner block. Include the final majority. Even charging every address error as a wrong action gives expected regret at most $2n\cdot 3\cdot 2^{-d}=6$. The three purchases cost at most $8d+8d+2d+1$.

## A linear floor even with parity checks

Fix any address pair and put equal probabilities on its two bits. Fix a private seed and consider a full stopped transcript of length $s$. The same replies force the same purchases and stopping decisions under both hypotheses. Every reply has likelihood ratio in $[1/7,7]$. The ratio for this transcript lies in $[7^{-s},7^s]$. Both hypotheses give it positive probability, so even the better terminal action has conditional error at least $1/(1+7^s)$.

Set $k=\lfloor d/4\rfloor$. Lengths $s\ge k$ cost at least $k$ in fees. On shorter paths the conditional regret is at least $2n/(1+7^k)\ge 2^k\ge k$, since $d\ge4k$. Average over transcripts and seeds, then take the worse of the two rows. This argument allows any number of adaptive batches.

## Exact small-instance check

[check.py](check.py) constructs all 128 rows of 2,102 original columns at $d=3$. The verification script compares each byte to the [released column generator](../67-formal/check.py). Each score uses only the original columns. The threshold remains 1,051. An inactive gated word is the all-zero word *before* noise. We sum over every estimated outer address and then every estimated inner address, including those reached after a wrong first estimate. A chosen tag-zero probe at a wrong pair reads zero before flips.

For each address the code groups the $2^{21}$ possible noisy replies by counts of ones per repeated mask. Binomial multiplicities and powers of seven give exact integer weights. The final seven flips are enumerated separately. The parity code here has pairwise distance 12, while the nearest repetition competitor is only seven bits away. Both measurement policies pay $21+21+7$ regardless of replies. The [exact fractions](results.txt) give the following worst bills over addresses at each bit, rounded here.

| Policy | Fees | $b=0$ | $b=1$ |
|---|---:|---:|---:|
| Fair guess | 0 | 8 | 8 |
| Repeat three bits seven times each | 49 | 49.099823 | 49.682139 |
| Repeat seven parity masks three times each | 49 | 49.099823 | 49.419120 |

Parity improves the worst bill at the same fees. Both policies lose to guessing at this depth. For $b=0$ they tie because no chosen first tag-zero probe can return one before noise. Parity decoding has positive tie probability. The smaller-index rule makes its error vary by address, so the maximum matters.

A separate arithmetic check agreed on the seven-copy error $p=3271/524288$, the worst bit, the repetition bill and the parity distance and bound. With $s=1-p$, correct pair selection under repetition has probability $s^6$, so the $b=1$ bill is $49+16(s-(s-p)s^6)$. The replay compares this formula exactly. It also tests a conditional example at $d=8$, with two gated bits and one targeted probe in the second batch. Even allowing perfect identification of the three heaviest remaining targets, at least $1852/1999$ of the conditional mass is uncovered across all eight possible reply strings. This last example checks the finite likelihood argument for $D=4$ and distance bound one, independently of the asymptotic choice of $m$.

## Kernel boundary

The central theorem [`Noisy.quadratic`](Grid.lean) treats any fixed untouched block, second reply string, final list and terminal rule. Supply the hit and missed lists on the surviving high addresses. For each hit supply a duplicate-free grid of $4m^2$ candidates with the incidence and inclusion conditions proved above. In the Lean definition, `inner` maps every probe to its inner index and every address column to zero. High candidates never have index zero. The incidence condition counts the function `delta` for every second purchase separately.

* [Channel.lean](Channel.lean) proves the likelihood comparison, the noisy sum for equal transcripts and the uncovered mass estimate.
* [Geometry.lean](Geometry.lean) uses the [actual released table](../67-formal/Nested.lean) to prove bit blindness on missed targets, off-target constancy at high indices, the gated distance identity and (1).
* [Decision.lean](Decision.lean) proves equal second likelihoods for the two bits and the final cost inequality. [Grid.lean](Grid.lean) derives the nearby witness by a count using [the earlier coverage lemma](../67-formal/Batches.lean) and specializes the cost to $D=m^2$.

Specifically, `bill` is the pair-averaged final fee plus regret scaled by $2\cdot 8^{|Q|}$, with every final noise outcome included. The theorem lower bounds the sum of `bill` weighted by $w_j$ on the two supplied lists by that same scale times $m^2$ times their total weight. Dividing by the scale and the positive weight gives the conditional bound. The proof includes the expensive-list case.

The construction of the lists and two-bit grid from the address space, the probability interpretation, averaging over earlier histories and seeds, the general linear floor and both upper bounds are on paper. The finite calculations use exact arithmetic outside Lean. No finite optimum or sharp leading constant is asserted.

## Relation to prior work and limits

[Gu, Li and Xu, Theorem 1](https://arxiv.org/pdf/2606.11448#page=2) give a lower bound on noisy query complexity using Boolean influence for functions on the full cube with bounded error. The columns here form a highly dependent promise, and one mistake can cost exponentially more than a query. [Zhu et al., Theorem II.1](https://arxiv.org/pdf/2306.11951#page=5) give an error-dependent adaptive bound for OR. [Goyal and Saks](https://sites.math.rutgers.edu/~saks/PUBS/rounds.soda.pdf#page=1) study the cost of limiting noisy parallel query rounds for OR. In this game the probes come with address fields, variable spending and permission to stop. A reduction that ignored these options would miss the central difficulty.

[Barg and Forney, Section II.C](https://user.eng.umd.edu/~abarg/reprints/rce.pdf#page=3) analyze random binary linear codes and their distance distributions. The construction here uses the shared distribution of differences from each word, excludes zero masks, and proves the finite estimate (2) directly. The representation is fixed before use. No adaptive changes to its masks are needed.

A fixed measurement design can therefore change the order of the price of evidence for one structural decision. The comparison gives both sides the same three batches and charges every read. It leaves mask implementation, search, decoding and memory unpriced. It relies on independent fresh noise, the specific tag layout and the growing mistake cost. It offers no trained-network or deployment evidence.

## Reproduce

Use Linux Lean 4.34.1 with `leanchecker`, Python 3.10 or later (tested with 3.12.3), Bash and GNU sha256sum. From the root of a checkout containing this directory and `67-formal`, set `TMPDIR` to a writable scratch directory and run

```bash
cd research/adaptive_growth/91-formal
python3 -B check.py
bash verify.sh
```

[verify.sh](verify.sh) verifies the [manifest](SHA256SUMS) and [input hashes](PREVIOUS.sha256), copies the earlier `check.py` as `previous.py`, builds all seven modules in fresh scratch space with warnings fatal, replays each kernel check and compares the axiom and result files. Sparse checkouts can supply the earlier files from commit `83756df678655f695bfa9cd8f2bff0d36073464f`. All [20 axiom reports](axioms.txt) use subsets of `propext`, `Classical.choice` and `Quot.sound`. `Noisy.quadratic` uses all three.
