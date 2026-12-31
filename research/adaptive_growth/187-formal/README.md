# How wide must recovery measurements be?

[Issue #187](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/187) · [Frozen protocol](PROTOCOL.md) · [Fourth list](Incurred.lean) · [Terminal cost](Terminal.lean) · [Exact bills](results.txt)

**Width of order $d/\ln d$ is necessary and sufficient.** Let $m=\lceil d/\ln d\rceil$. With six synchronized lists and width one through the third, the required deterministic read cap for worst-row expected bill $O(md\ln d)$ has order

$$
\boxed{K=\Theta(md^2/s)}\qquad (1\le s\le d).
$$

The lower constant can depend on the allowed coefficient of the expected bill. In particular, a quadratic cap requires $s=\Omega(m)$. At $s=o(m)$ with that cap, even a policy that makes decisions directly has worst expected bill at least $2^{d-o(d)}$.

| Information available to the pool | Cap order for the stated bill |
|---|---:|
| [Six synchronized lists, width one](../163-formal/README.md) | $md^2$ |
| Six synchronized lists, late width $s$ | $md^2/s$ |
| [Six lists per edit, arbitrary interleaving, width one](../175-formal/README.md) | $d^2\sqrt m$ |
| [Feedback after every read, width one](../151-formal/README.md) | $d^2$ |

Width of order $\sqrt m$ already matches the interleaved reserve. To match the last row one needs a further factor of order $\sqrt m$ in width. When $s/m$ diverges the synchronized reserve falls below the width-one sequential scale. That comparison changes the price of joint information. A sequential learner with the same late menu and stage access can always simulate the lists. We do not optimize such a sequential learner here.

## Structural decision and information

For integers $d\ge3$ set $n=2^d$. Nature fixes all rows $(i_a,j_a,b_a)$ before private coins. Each edit has two addresses in $[0,n)$ and a bit. Keep the [original columns](../67-formal/PROTOCOL.md).

* An outer field reads a bit of $i_a$. A field gated to block $u$ reads a bit of $j_a$ if $i_a=u$ and zero otherwise. Retain complements and duplicate singleton checks.
* A probe names a block $u$, an inner target $v$, a tag $0\le t<2n$ and an orientation $f$ in $\{0,1\}$. It returns $b_a$ at the matching pair and $f$ outside the block. Within the block on a miss it returns $f$ XOR bit $j_a-\mathbf 1_{\{j_a>v\}}$ of $t$, low bit first with zero padding. Thus the two tag-zero orientations give $(b_a,b_a)$ on a hit and $(0,1)$ on a miss.

Turning on the specified residual unit changes prediction zero to one. On an original binary label $y$ the saving under half squared loss is $y-1/2$. All label pairs sum to one except the $2n$ matching probe pairs, each summing to $2b_a$. Thus enabling saves $(2b_a-1)2n$, and a wrong keep or enable decision costs $2n$.

In lists four through six an extra read may take the XOR of one to $s$ distinct bits of a single outer address or of a single gated inner field, within one edit. These measurements add no labels to the loss. Charge one per actual read, with one independent flip of probability $1/8$ even for repeated measurements. The question for structural adaptation is how much simultaneous sensing can offset delayed feedback at fixed loss. It depends on pricing the whole measurement at one.

Commit each list across the pool before any of its replies. Lists may be empty. Permit arbitrary joint randomness, stopping, reallocation after any completed list and decisions using all answers. Computation, storage and unused capacity are free. Count all reads $Q$ and all incorrect actions $H$. Require a final action for every edit and measure

$$
Q\le K\text{ on every row vector, seed and reply path},\qquad
B=\max_{\text{row vectors}}\mathbb E[Q+2nH].
$$

## A construction that covers simultaneous failures

### Three lists for a fresh decision

Use the [grouping argument](../103-formal/README.md#sufficiency-by-grouping) with $g=\lceil d/s\rceil$ groups per address. In list four read masks within each outer group. In list five do the same for the inner address gated to the estimated block. In list six take a majority of $R=2d+1$ copies of orientation zero with tag zero at the new pair. Always pay

$$
T=8dg+10d+1\le 27d^2/s
$$

per served edit, even on an incorrect address.

For clarity, take $4(d+a)$ nonzero masks per group of size $a$, allowing repeats. For noiseless words at distance $w$, a competitor can tie or win only with at least $w/2$ flips among those positions. If $Z$ counts these flips then $\mathbb E 7^Z=(7/4)^w$, giving probability at most $\alpha^w$ for $\alpha=\sqrt7/4$. For a uniform nonzero mask, any nonzero difference has odd overlap with probability greater than $1/2$. Hence for independent such masks forming the binary matrix $A$,

$$
\mathbb E\sum_{v\ne0}\alpha^{\operatorname{wt}(Av)}
\le (2^a-1)((1+\alpha)/2)^{4(d+a)}<1/n
$$

since $\alpha<2/3$ and $(5/6)^4<1/2$. Fix the lexicographically first mask list with sum at most $1/n$ for each group. Summing the two address costs and $R$ gives $T$ above since the group sizes sum to $d$ per address and $g\le 2d/s$. Decode by nearest word with smaller index winning ties. Differences from any transmitted word have the same bound. The final majority error at the correct pair is at most $\alpha^R<1/n$. A union bound over first failures gives expected loss at most $2(2g+1)$ per fresh decision, conditional on **any** past before recovery.

For $s\ge m$, skip the initial lists and serve everyone directly. Then $Q=mT$ and $B\le m(T+4g+2)=O(md\ln d)$. This is useful when paying for a full initial test would itself exceed the desired reserve.

### Validate first when the width is small

For $s\le m$ take the least odd $h\ge4\log_2 d$. Estimate each outer bit by majority of $h$ copies in list one and each gated inner bit likewise in list two. In list three use $R$ copies of **each** tag-zero orientation at the estimated pair. Accept an agreement of the two majorities as the action. Reject otherwise. The initial fee per edit is $P=2dh+2R$.

Write $p_t$ for the strict majority error in odd $t$ independent reads. Set $v=(1-p_h)^{2d}$, $e=p_R$ and $f=2e(1-e)$. Each edit has rejection probability $D$ and unconditional wrong agreement probability $W$ given by

$$
D=vf+(1-v)(1-f),\qquad W=ve^2+(1-v)e(1-e).
$$

Indeed a miss gives opposite noiseless orientations, so precisely one flipped majority produces an agreement. These probabilities are the same on every row. Since $p_h\le\alpha^h\le d^{-2}$ and $e<1/n$, we have $D\le 2/d+2e$ and $W\le e$.

If only $k$ full recovery slots are reserved, serve rejections in index order, then guess fairly on every unserved edit. For $J\sim\operatorname{Bin}(m,D)$ the fee on a path with $J$ rejections is $mP+T\min(J,k)$ and

$$
B\le mP+2nmW+(T+4g+2)\mathbb E\min(J,k)+n\mathbb E[(J-k)_+].
$$

A small mean number of failures alone would not pay for the last term. **Take $k=m$.** Combine all required recoveries into the same three final lists. Even all rejections fit in $m(P+T)=O(md^2/s)$ since $s\le m$. The expected bill is at most $mP+2nmW+mD(T+4g+2)=O(md\ln d)$. This validation rule also works at larger widths if the target is only $O(d^2)$ capacity.

## Why a narrower recovery cannot suffice

Only the **outer inputs to list four** need a width bound in the following lower bound. Allow even arbitrary Boolean functions of one field in the late lists, with no width restriction on gated measurements or lists five and six. Each read still addresses just one edit and at most one gate.

Take $d\ge8$, $N=\binom d3$ and any $1\le r\le m$. Define

$$
\gamma=1-K/n-2K/N,\qquad
U=\frac{3r\min(B,K)}{md}+\frac{3sK}{rd}.
$$

For $\gamma>0$ we prove

$$
B\ge n\gamma\,7^{-U/\gamma}. \tag{1}
$$

The first term in $U$ pays to change the early history of $r$ edits. The second pays to change list four on one of them. A single late answer can depend on several changed inputs, but a gated read can still reach only one block.

### Two legal inputs and a reference experiment

Use the [synchronized comparison](../163-formal/README.md) with the following independent draws except as conditioned below. Generate them independently of private randomness and flips.

1. For each edit draw a uniform outer address $i_a$ and a uniform position $p_a$ from $\lfloor d/2\rfloor$ through $d-1$. Use $(i_a,2^{p_a},0)$ as its **anchor**.
2. Draw a uniform size-$r$ subset $S$ of edits. For each selected edit draw $u_a$ uniformly among the $N$ addresses at Hamming distance three from $i_a$. Draw an independent uniform inner address $j_a$ and a fair bit $b_a$. The **alternative** vector replaces the selected anchors by $(u_a,j_a,b_a)$, leaving the others fixed.
3. Mark an edit $F$ uniformly in $S$. The mark changes neither legal input. None of the draws is disclosed.

For the reference experiment an idle edit at $i$ returns the outer fields of $i$, all gates inactive and every probe at its orientation. Honor complements and evaluate functions on those fields. Use the ordinary flips after choosing each noiseless answer.

| Lists | Outside $S$ | Selected peers | Mark $F$ |
|---|---|---|---|
| 1 and 2 | anchor | anchor | anchor |
| 3 | anchor | idle at $i_a$ | idle at $i_F$ |
| 4 | anchor | alternative | idle at $i_F$ |
| 5 and 6 | anchor | alternative | alternative |

Write $\Pr_*,\mathbb E_*$ for this experiment. Every finite answer path has full support at fixed seed, so the cap still holds. The **purchases** through list three have the anchor law and are independent of selection. Their total expected length is at most $\min(B,K)$. The fourth purchase can respond to the selected subset but has no information about the mark within it. Through the choice of list five the reference experiment still has no information about the marked alternative given the anchors, selection, mark and peer alternatives.

### Block coverage

Charge each gated measurement or probe to its named block and every global read to dummy block zero, always within its own edit. Even a wide read gets just one block. Let $G$ require three sets of misses.

* List one misses all corresponding anchor blocks. The failure probability is at most $K/n$ by uniformity and the fixed first list.
* Lists one through three miss each selected edit's alternative block. Conditional on the anchors and subset these purchases are independent of the alternative blocks. A read can hit at most one candidate on one edit. The failure probability is at most $K/N$ in total.
* Lists four and five miss the marked alternative block on the mark. The independence through purchase five above gives another $K/N$ bound, even if peer replies redirected the entire fifth list.

Hence $\pi=\Pr_*(G)\ge\gamma$. This uses the length of the actual lists, including repeats, before conditioning on success.

### Counting the changes on a common path

Fix a seed and a joint answer path. On $G$ each selected alternative answers like idle at $u_a$ through list three, and the marked one does so through list five. Bound the number of changed noiseless replies between the reference and alternative through five by a count $X$ defined on all paths as follows.

* On each selected edit in lists one through three count departures of reference signals from idle at $i_a$, plus outer positions read that differ between $i_a$ and $u_a$.
* On the mark in list four count differing outer input positions with multiplicity. Idle gates and probes are invariant between idle blocks. A changed function value requires at least one changed input. Other edits already use their actual signals in list four. The fifth list uses actual signals throughout.

We have

$$
\mathbb E_*[\mathbf 1_G X]\le U. \tag{2}
$$

For the departures from idle keep only the first set of misses in $G$. Then list one has no departures. Conditional on the seed, anchor blocks, first misses and first replies, the positions $p_a$ remain uniform and list two is committed. An active gated bit can differ at only one position. A probe can also differ at only one position, since on an inner miss the tag index is at least $2^{\lfloor d/2\rfloor}-1\ge d+1$ and all these bits vanish. Thus each nonglobal list-two occurrence costs at most $2/d$ in expectation. List three is already idle on the selected edits.

For differing outer positions drop the indicator. Through list three each outer occurrence changes with probability $3/d$. The two early counts charge disjoint types of reads. Multiplying by the independent selection probability $r/m$ and the expected purchase bound gives the first term of $U$.

For list four again drop the indicator. Given the anchors, subset and history at commitment, the mark is uniform among $r$ choices and its alternative block is uniform on its layer. Expand only the outer positions for counting. Each position changes on $\binom{d-1}2=3N/d$ alternatives for its own edit. The sum over all marks and their alternatives is at most $3NsK/d$ since there are at most $sK$ such positions. Dividing by $rN$ proves the second term in (2). This is the allocation bound [`Late.fourthWide`](Incurred.lean). Neither concentration of reads on a few edits nor cancellations inside an XOR can increase it.

### From changed signals to action loss

Let $w_*,w$ denote the likelihoods of the same prefix through five under the reference and alternative, fixing the auxiliary draws and seed. On $G$,

$$
w_*\le 7^X w.
$$

There is one channel factor per purchased reply. A changed signal costs at most a factor seven, the ratio $(7/8)/(1/8)$. All common factors cancel on the same path, including the peer replies in list four that may determine the next purchase. No independence across adaptive schedules is assumed.

On $G$ the prefix likelihoods and event membership at fixed replies are independent of $j_F,b_F$. These remain uniform. Fix the outside replies in list six as well, whose law on this history is independent of those variables. Suppose the marked part of list six has length $\ell$ and probes $v$ distinct inner targets in block $u_F$. For each of the other $n-v$ addresses the final reply distribution is identical under both bits, even with arbitrary address functions. The expected marked final reads plus marked loss are therefore at least

$$
\ell+n(1-v/n)\ge n.
$$

The argument includes empty lists, early stopping and decisions made without decoding. [`Late.Path.payment`](Terminal.lean) combines this charge with the prefix comparison after clearing denominators.

Under the legal alternative mixture the full expected bill is at most $B$ and includes this marked contribution. Sum it over good prefixes, integrating over the seed and draws. Conditional Jensen for the convex function $7^{-x}$ and (2) give

$$
B\ge n\mathbb E_*[\mathbf 1_G7^{-X}]
\ge n\pi\,7^{-U/\pi}\ge n\gamma\,7^{-U/\gamma}.
$$

### Consequences

Let $L=\ln 2/\ln 7$ and suppose $\limsup B/(md\ln d)\le C$ for fixed $C\ge1$. On any subsequence with $sK/(md^2)$ bounded, $K=O(d^3/\ln d)$, so $\gamma\to1$. Taking logs of (1) gives $U\ge(L-o(1))d$. Choose $r=\lfloor Ld/(6C\ln d)\rfloor$, eventually in $[1,m]$. The first term in $U$ is at most $(L/2+o(1))d$. Hence $3sK/(rd)\ge (L/2-o(1))d$. Since $r/m\to L/(6C)$, taking the least subsequential limit gives

$$
\liminf\frac{sK}{md^2}\ge\frac{L^2}{36C}.
$$

This also holds if the ratio tends to infinity. With $s=1$ we recover the synchronized order. More directly, if $K=O(d^2)$ and $s=o(m)$, take $r=\lceil\sqrt{sm}\rceil$ and use $\min(B,K)\le K$. Then $U=O(d\sqrt{s/m})=o(d)$ regardless of the bill, proving the exponential obstruction.

## Exact checks at short addresses

Use the [frozen menus](PROTOCOL.md#matched-finite-checks) at the eight caps from [#177](../175-formal/README.md). The validation family V uses an arbitrary vector of initial odd sizes through $R$, with the same size for address bits and each orientation on an edit. Zero opts for an immediate fair guess. The direct family D skips the test and buys only late service. A suffix gives the width. Walk uses the [pooled width-one rule](../151-formal/README.md#exact-finite-checks) with per-bit stopping lead and validation count $(1,1)$ at four, $(2,5)$ at eight. It retries on rejection, pays for partial attempts, honors completion on the last read and guesses on every unfinished edit.

For each recovery design split the addresses into groups of size $a$, with $L'$ reads per group. Let $p$ be group success under nearest-word decoding with uniform ties. The fee and worst error are

$$
c=2(d/a)L'+R,\qquad E=p_R+(1-2p_R)(1-p^{2d/a}).
$$

On a miss the last noiseless probe is zero. Thus bit one attains the worst error. A fair guess has $c=0,E=1/2$. Translation by the true codeword preserves distances even when two inputs have identical words. [check.py](check.py) counts flips per mask, accumulating each competitor's distance minus that of the truth. A negative entry loses and $t$ zero entries give success $1/(1+t)$. For at most 15 reads it also checks the entire diagonal of the released confusion matrix. Even-weight masks alone fail to distinguish a group from its complement, so success stays at most $1/2$ even after repetition.

Enumerate sorted initial vectors. For each positive size use $D,W$ above with $e=p_h$, charging $(2d+2)h+2nW$. Charge $n$ for each initial guess. Convolve the independent rejection indicators. At balance $k$ and count $j$ choose a multiset of $j$ recoveries minimizing $\sum(c+2nE)$ with $\sum c\le k$, including guesses. Direct service uses $k=K,j=m$. The all-ones decision vector simultaneously attains every worst error, and initial probabilities are row independent. Consequently the reduction to counts is exact within these families. The script reconstructs the validated bills by ordered initial outcomes and checks all reached peaks. [Exact output](results.txt) retains the optimal vectors and multisets, using the first lexicographic representative for detailed prices.

| Depth | Cap | Guess | Walk | V1 | D1 | V2 | D2 | V4 | D4 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 90 | **48** | 86.800413 | **48** | **48** | **48** | **48** | **48** | **48** |
| 4 | 141 | **48** | 90.254523 | **48** | **48** | **48** | **48** | **48** | **48** |
| 4 | 189 | **48** | 90.740692 | **48** | **48** | **48** | **48** | **48** | **48** |
| 4 | 333 | **48** | 90.788250 | **48** | **48** | **48** | **48** | **48** | **48** |
| 8 | 504 | 1024 | **304.374876** | 566.145766 | 747.259754 | 545.406079 | 588.463137 | 535.608012 | 530.449866 |
| 8 | 636 | 1024 | **300.686654** | 546.302462 | 711.260519 | 517.771288 | 588.463137 | 504.292281 | 530.449866 |
| 8 | 764 | 1024 | **300.391987** | 542.535940 | 711.260519 | 512.523805 | 588.463137 | 498.340833 | 530.449866 |
| 8 | 1660 | 1024 | **300.364661** | 542.252893 | 711.260519 | 512.131654 | 588.463137 | 497.901451 | 530.449866 |

Entries are worst expected bills rounded to six decimals. V1 reproduces the earlier optimized synchronized cost exactly, including its tie with the index-order comparison in #177. At depth four all six optimized families choose immediate guesses. At eight the unrestricted walk wins every comparison. V2 and V4 improve on V1 at every cap. Direct width four beats validated width four at 504 and loses at the other three caps.

All depth-eight validated optima use five initial copies on each edit for a total of 360. At 764, V1 buys seven copies per address bit for up to three retries at 129 each. The probability of needing a fourth retry and hence guessing is 0.003620. V2 and V4 fit three 113-read recoveries and a 65-read recovery on four rejections, spending exactly 764. With fewer rejections each gets 113. V2 repeats the four-bit overlapping design and V4 uses masks 4 through 15, twice for a full recovery and once for the smaller one. They have identical expected fees of 470.698303 and expected wrong agreements of 0.015207. Their expected retry errors differ at 0.066483 and 0.038782 respectively. These are finite comparisons within the registered choices. Different measurements, confidence rules and use of vote margins remain possible.

### Independent partial-service calculation

The [public example](PROTOCOL.md#public-calculation-for-independent-checking) at 764 uses seven initial copies instead. Take $r_0=D$ with $h=7,e=p_7$. For the binomial rejection count the expected numbers served by the first two slots together and by the third are

$$
A=4r_0-4r_0^3+2r_0^4,\qquad C_3=4r_0^3-3r_0^4.
$$

The first two get the paired design with $a=2,p=2111917199/2147483648$. The third gets $a=1,p=7/8$. Denote their errors from the formula above by $E_2,E_1$. Guess on a fourth rejection. The peak is $504+226+33=763$. The probability of any forced guess is $r_0^4$, the expected fees are $M=504+113A+33C_3$, and the worst bill is

$$
M+512(4W+A E_2+C_3 E_1+r_0^4/2).
$$

An independent calculation and the ordered path enumeration agree to six decimals on **0.000123**, **551.247445** and **581.208460**. This allocation loses to the optimized V2 policy.

## Scope and prior work

[Chung, Lee, Kim and Hero, Proposition 1 and Theorem 1](https://arxiv.org/pdf/1809.00901#page=2) relate average parity size to exact binary recovery when a random subset of queries is received. [Gu, Li and Xu, Theorem 1](https://arxiv.org/pdf/2606.11448#page=2) lower-bound noisy Boolean query complexity in terms of total influence. Here reads are chosen in stages, every reply is noisy and the loss prices wrong actions even if addresses are never reconstructed. The pooled hard cap and the expected bill constrain different parts of the same history. The width factor enters only where the learner must distribute the fourth list before seeing which edit still needs the information.

This result concerns a specified structural intervention and a stylized sensor price. It gives no sharp cap constant, training improvement or field prediction. In particular, charging by the number of mask inputs would change the construction's cost.

## Reproduction and proof boundary

Use Linux, Lean 4.34.1 with `leanchecker`, GNU `sha256sum`, Python 3.10 or later and a writable scratch `TMPDIR`. From the repository root run

```sh
bash research/adaptive_growth/187-formal/verify.sh
```

[verify.sh](verify.sh) checks the [manifest](SHA256SUMS) and [30 pinned inputs](PREVIOUS.sha256), builds in a fresh directory with warnings fatal and replays each module in the kernel. The run with Python 3.12.3 passed 18 module replays, all 63 [axiom reports](axioms.txt) including 13 new ones, and byte comparisons of seven earlier result files and the current one. No proof placeholders were used.

* [Late.lean](Late.lean) proves single-block coverage, hidden replies and likelihood transfer with one flipped output per read. [Incurred.lean](Incurred.lean) proves the fourth-list sum for any common list given the per-coordinate layer counts. `Late.fourthWide` uses `propext` and `Quot.sound`.
* [Terminal.lean](Terminal.lean) prices any last decision and combines it with the likelihood comparison on a good path. `Late.Path.payment` additionally uses `Classical.choice`.
* The mixture construction, conditional independence, layer counts, mapping of paths to likelihoods, averaging, asymptotics and upper bounds are paper arguments. The exact synthetic checks are outside Lean. They also verify the incidence count and its bound on actual parity changes for all 8,174 nonempty masks at depths three through twelve.
