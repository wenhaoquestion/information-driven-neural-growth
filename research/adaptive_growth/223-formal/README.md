# A seventh synchronized list saves reads but leaves the reserve order unchanged

[Issue #223](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/223) · [Protocol](PROTOCOL.md) · [Counting in Lean](Fifth.lean) · [Terminal bound in Lean](Bridge.lean) · [Exact comparisons](results.txt)

**Seven global lists still require $\Theta(md^2)$ read capacity.** Here $n=2^d$, $m=\lceil d/\ln d\rceil$, and the worst fixed-input expected bill must be $O(md\ln d)$. A cap $K=O(d^2)$ forces a bill of at least $2^{d-o(d)}$. In a matched finite comparison, waiting for the sixth replies does save money at depth eight. Most of the improvement over the earlier six-list menu is attainable by prepaying for a second candidate.

| Access to ordinary reads at that expected rate | Least order of the total hard cap |
|---|---:|
| [Six global lists](../163-formal/README.md) | $md^2$ |
| Seven global lists | $md^2$ |
| [Six lists per edit, staggered](../175-formal/README.md) | $d^2\sqrt m$ |
| [Feedback after every read](../151-formal/README.md) | $d^2$ |

The timing matters. An edit hidden through the **fifth purchase** might reveal its block in the fifth replies. Two lists then suffice to read the inner address and act at the target. We let the learner see evidence about a whole group of new blocks in list four. For one member the real block is another three bits away. The fifth purchase must cover all possible choices of that member. By the time the learner can concentrate on one edit, it must already commit the sixth list without knowing that second change.

## Paid decision

Let $d\ge3$ be an integer. Nature fixes $m$ rows $(i,j,b)$ before the private seed. Both addresses are integers in $[0,n)$ and $b$ is a bit. Each purchase names one edit and one [original column](../67-formal/PROTOCOL.md).

* Read a bit of the outer address $i$, or a bit of $j$ gated to block $u$ (zero unless $u=i$). Global complements are available.
* A probe names a pair $(u,v)$, a tag $0\le t<2n$ and orientation $f\in\{0,1\}$. It returns $b$ at the pair and $f$ outside the block. Within the block on a miss, XOR $f$ with bit $j-\mathbf 1_{\{j>v\}}$ of $t$, counting from zero with zero padding.

On each original label $y$, enabling the proposed residual unit changes prediction zero to one and saves $y-1/2$ under half squared loss. Complementary pairs and missed probe pairs sum to one. Each of the $2n$ matching probe pairs sums to $2b$. The correct action thus keeps the unit off for zero and enables it for one. The cost of a mistake is $2n$.

Each read costs one and flips independently with probability $1/8$, including repeats. There are no [additional late summaries](../211-formal/README.md). Commit a whole list across the pool before receiving its replies. Allow arbitrary shared randomness, dependence on completed lists, early stopping and empty lists. Require all actions by the end of list seven. For reads $Q$ and mistakes $H$ use

$$
Q\le K\quad\text{on every row vector, seed and answer path},\qquad
B=\max_{\text{row vectors}}\mathbb E[Q+2nH].
$$

Unused capacity, memory and computation are free. An unrestricted policy can simulate all seven lists. Hence the [sequential expected fee bound](../151-formal/README.md#paid-reads-themselves-add-across-edits) also applies.

## Two successive changes of outer address

For $d\ge8$, put $N=\binom d3$. For any integer $1\le r\le m$ set

$$
g=1-K/n-2K/N,\qquad
U=\frac{3r\min(B,K)}{md}+\frac{3K}{rd}.
$$

We will prove that whenever $g>0$,

$$
\boxed{ B\ge n g\,7^{-U/g}. } \tag{1}
$$

The sparse anchors, first three purchases and terminal action price come from [the six-list proof](../163-formal/README.md). In that comparison the exceptional edit is already treated differently in list four. Charging list five as though the edit were still uniform after those answers would be unjustified. We change the comparison law and the real input mixture together.

### Rows and reference replies

Draw all auxiliary variables independently of the seed and noise, with the following conditional distributions.

1. For each edit $a$, draw an independent uniform block $i_a$ and an independent uniform integer $p_a$ from $\lfloor d/2\rfloor$ through $d-1$. The anchor row is $(i_a,2^{p_a},0)$.
2. Choose an independent uniform set $S$ of $r$ edits. For each member choose a pivot $u_a$ uniformly among the $N$ blocks three bits from $i_a$, then a destination $w_a$ uniformly among the $N$ blocks three bits from $u_a$. Use independent choices per member. Allow the second change to undo some or all of the first. Draw fresh independent uniform inner addresses $j_a$ and fair action bits $b_a$.
3. Mark $F$ uniformly in $S$ independently of these choices given $S$. The **alternative** retains anchors outside $S$, uses $(u_a,j_a,b_a)$ for unmarked members and $(w_F,j_F,b_F)$ for the mark. Only this one destination is used.

Both the all-anchor vector and the alternative are legal random inputs. All choices precede the policy, and none of the auxiliary variables is announced. Use a separate **reference** law to price the change between histories. Idle at block $x$ means giving the outer bits of $x$, inactive gate values and probe orientations, respecting complements. Apply fresh flips everywhere.

| Reference replies | Outside $S$ | Unmarked in $S$ | Marked |
|---|---|---|---|
| 1 and 2 | anchor | anchor | anchor |
| 3 | anchor | idle at $i_a$ | idle at $i_F$ |
| 4 | anchor | idle at $u_a$ | idle at $u_F$ |
| 5 | anchor | alternative | idle at $u_F$ |
| 6 and 7 | anchor | alternative | alternative |

Every answer string along a policy path has positive conditional probability on real rows. Thus even the reference law obeys the cap. The following statements are **before** conditioning on a good event.

* Through buying list three the policy has the all-anchor law, independent of $S$. The expected number of purchases so far is at most $\min(B,K)$.
* Through buying list four it can depend on $S$ but has seen no pivot information conditional on the anchors and $S$.
* Through buying list five, even given the pivots, $F$ is uniform in $S$ and the destinations remain unused. List four can be very informative about the pivots.
* Through buying list six the policy may have identified $F$. Conditional on the preceding draws other than the destinations, the reference purchases still leave $w_F$ uniform on its layer.

### Coverage and the price of changed answers

Assign gates and probes to their named blocks and charge outer fields to block zero as a conservative overcount. A touch only counts for the purchased edit. Let $G$ require all three misses below.

| Miss required | Failure probability at most | Reason |
|---|---:|---|
| List one misses each corresponding anchor block | $K/n$ | The first list precedes all replies. |
| Lists one through four miss each selected edit's pivot | $K/N$ | Each occurrence names at most one possible pivot on one edit. |
| Lists one through six miss the marked destination | $K/N$ | Even the mark-dependent sixth purchase is fixed before seeing destination information. |

These are unconditional bounds by the timing above. In particular the second line pays across the **whole** selected set. Therefore $\pi=\Pr_*(G)\ge g$, with a star denoting the reference law.

On the same realized history compare noiseless inputs to the channel. Define $A$ by adding the following counts over $S$ for lists one through three.

* Count reference inputs differing from idle at $i_a$.
* Count outer reads of coordinates changed from $i_a$ to $u_a$.

Let $Y$ count outer reads on $F$ in lists one through **five** whose coordinate changes from $u_F$ to $w_F$. Put $X=A+Y$. These counts include repeats and can be formed on every path.

On $G$, through three the two counts in $A$ suffice to reach idle at each pivot. In list four the reference is already idle there. The real unmarked rows give those same idle inputs through four, since the pivots were missed. From five onward unmarked replies are common. On the mark, the second change from idle at the pivot to idle at the destination costs at most $Y$ through five. It is valid even when both changes affect the same coordinate. List six uses the actual law throughout. Consequently the reference and real alternative prefix likelihoods through **six** satisfy

$$
L_*\le 7^{A+Y} L\qquad\text{on }G. \tag{2}
$$

Indeed the ratio per changed input is at most seven. Fixing the seed, auxiliary choices and the same answer path gives identical purchases in both likelihoods. No factorization of the allocation across edits is assumed.

### Averaging the charge

First, $\mathbb E_*[\mathbf 1_G A]\le 3r\min(B,K)/(md)$. For the reference departures from idle, keep only the first miss condition. List one then contributes zero. Conditional on these misses, the seed, outer anchors and first answers, the high positions $p_a$ are still uniform when list two is purchased. A gated field can differ from idle for at most one position. So can a probe. Indeed $2^{\lfloor d/2\rfloor}\ge d+2$ for $d\ge8$, hence even the smaller possible tag index $2^{p_a}-1$ on a miss exceeds $d$, the largest possibly nonzero index of a tag below $2n$. Only a target hit can contribute. Thus each nonglobal occurrence in list two contributes at most $2/d$ in expectation. List three is idle on $S$.

For the first outer change drop the event indicator. Conditional on the purchases through three and the anchors, an outer coordinate changes with probability $\binom{d-1}2/N=3/d$ on selection. Outer and nonglobal charges apply to disjoint types of purchases. Each early purchase concerns a selected edit with probability $r/m$, giving the bound on $A$.

For $Y$ again drop the indicator. Given the common purchases through five, $S$, anchors and pivots, each selected edit is marked with probability $1/r$ and each outer coordinate on it changes with probability $3/d$ given the mark. Hence

$$
\mathbb E_*[\mathbf 1_G X]\le
\frac{3r\min(B,K)}{md}+\frac{3K}{rd}=U. \tag{3}
$$

One can keep the final miss condition explicitly. Fix the common first five purchases and couple all possible marks using fixed reference noise for the fifth replies. For each mark $a$ this determines one sixth purchase, independent of its prospective $w$. Let $T_a$ be the layer members untouched on $a$ through that purchase, and write $Y_a(w)$ for the corresponding five-list count. Then

$$
rN\le rK+\sum_{a\in S}|T_a|,\qquad
d\sum_{a\in S}\sum_{w\in T_a}(A+Y_a(w))
\le drNA+3KN. \tag{4}
$$

Each mark may lose up to $K$ destinations, whereas **one** budget of $K$ early occurrences pays the second change across all marks. [Seven.survivors and Seven.fifth](Fifth.lean) prove (4) for arbitrary mark-dependent sixth projections, given the size and coordinate incidences of the layers.

### The final action without decoding

Fix a good prefix through six lists, the seed and all draws except the marked inner address and bit. The reference has used neither of those through five. On this prefix, the sixth list also misses the marked destination, so its answer law there is idle. The real alternative has missed that block throughout. The event itself imposes no further restriction on the two variables. Thus the prefix weights in (2) are constant in them and they retain their independent uniform laws. We can also fix the other edits' seventh answers because the whole last list is committed.

Let $l$ be the number of final reads on the mark, and let $v$ be the number of distinct inner targets probed in its real block in that list. For each of the $n-v$ remaining words, the answer distribution agrees at both action bits. Any decision, including one fixed at an earlier stop, then makes a mistake with probability one half. Final marked fees plus regret thus average at least

$$
l+2n\frac{n-v}{2n}=l+n-v\ge n.
$$

No recovery requirement entered. [Seven.Path.sevenLists](Bridge.lean) combines (2) with this price. It groups the early occurrences by edit, joins the marked prefix to lists four and five at the pivot, then applies the [last-list bound](../127-formal/Transfer.lean) after the common sixth weight.

The alternative mixture's real total bill dominates this marked charge on good paths. Average over the draws and seed, summing over prefixes with their true likelihoods. By (2), (3) and conditional Jensen for $7^{-x}$,

$$
B\ge n\,\mathbb E_*[\mathbf 1_G 7^{-X}]
\ge n\pi\,7^{-U/\pi}\ge ng\,7^{-U/g}.
$$

For fixed $U$, the function $x\mapsto x7^{-U/x}$ increases on $x>0$. This proves (1).

### Consequences

Write $c=\ln 2/\ln 7$. If $\limsup B/(md\ln d)\le C$ for a fixed $C\ge1$, then

$$
\liminf_{d\to\infty}\frac{K}{md^2}\ge\frac{c^2}{36 C}.
$$

Consider any subsequence with bounded cap ratio. There $K=O(d^3/\ln d)$, so $g=1-o(1)$. By (1) the polynomial bill requires $U\ge(c-o(1))d$. Take $r=\lfloor cd/(6C\ln d)\rfloor$, eventually between one and $m$. The first term in (3) is at most $(c/2+o(1))d$. Rearranging the second gives the claim. With only $K=O(d^2)$ assumed, take $r=\lceil\sqrt m\rceil$ and use $\min(B,K)\le K$. Then $U=O(d/\sqrt m)=o(d)$, giving the exponential bill bound.

## Matching service and exhaustion

Use the [six-list construction](../163-formal/README.md#how-far-can-pooling-still-help) with an empty seventh list. Here is the accounting for a fixed fraction $0<\lambda\le1$ of simultaneous retries. Set $\ell=\ln d$, $\alpha=\ln(4/\sqrt7)$, $\beta=\max(1,\ln 2/\lambda)$ and take the least odd integers

$$
h\ge ((1+\beta)\ell+2\ln\ell)/\alpha,\qquad t\ge d\ln 2/\alpha.
$$

1. Read each outer bit $h$ times, then each inner bit $h$ times in the estimated block. Use majorities after each list.
2. In list three take $t$ copies of each tag-zero orientation at the estimated pair. Accept equal majorities.
3. Of $s$ disagreements take the first $\min(s,k)$ by index, $k=\lfloor\lambda m\rfloor$. Run a fresh address search on those edits in lists four and five, using $t$ copies per bit. In six take $t$ copies of orientation zero at each new pair and output the majority. Guess fairly on every excess rejection.

Let $P=2dh+2t$ and $T=(2d+1)t$. On every path $Q=mP+\min(s,k)T\le mP+kT=O(md^2)$. This charges the partial group even when the pool cannot serve all rejections. Each retry starts with its full allocation. There is no partly read word to discard.

For odd $a$ the majority error $e_a$ is at most $e^{-\alpha a}$ by applying Markov to $7^Z$ for $Z$ flips, with expectation $(7/4)^a$. Put $p=e_t\le1/n$, $v=(1-e_h)^{2d}$ and $f=2p(1-p)$. The pair hits with probability $v$. The noiseless orientations are equal at a hit and opposite otherwise. Rejection probability $D$ and unconditional wrong agreement probability $W$ satisfy

$$
D=vf+(1-v)(1-f)\le 2p+2de_h,\qquad
W=vp^2+(1-v)p(1-p)\le p.
$$

For every fixed input $s$ is binomial with parameters $m,D$ by independent first attempts. Eventually $D\le d^{-\beta}/\ell$, so

$$
\Pr(s>k)\le 2^m D^{k+1}
\le (2\ell^{-\lambda})^m \exp(-\lambda\beta m\ell)\le 1/n.
$$

Conditional on the first attempts every purchased retry has error at most $(2d+1)p$ by charging the first wrong majority. Thus

$$
B\le mP+mDT+2nmW+2nmD(2d+1)p+nm\Pr(s>k)=O(md\ln d).
$$

This attains the order even at $\lambda=1$ with separate reserves. Smaller fixed $\lambda$ permits a smaller cap coefficient at higher initial cost. The optimal coefficient remains open.

## What waiting buys in a finite menu

The order result leaves room for savings. We tested whether a new recovery rule gains from the last feedback opportunity or simply from a better choice of reads. Both [frozen menus](PROTOCOL.md) may reserve a probe at a second pair. The six-list control must buy it before seeing any probe answers on the retry. The seven-list rule can wait for disagreement. Each menu optimizes its own repetitions. Both have the same peak constraints.

### Exact cost of a fresh retry

After a rejection, buy $t$ copies per address bit in lists four and five. Let $a=(1-e_t)^{2d}$ be the chance the resulting first pair is correct. For the second pair keep the outer estimate and flip one inner bit of **minimum absolute vote margin**, breaking ties uniformly. This uses reliability information in the spirit of [Chase's block decoding work](https://ieeexplore.ieee.org/document/1054746/). No code constraint links the address bits here.

For odd $j$ from one to $t$, write $C_j=\binom{t}{(t-j)/2}7^{(t+j)/2}/8^t$ for the mass of a correct majority of margin $j$, with $C_{\ge j}$ and $C_{>j}$ denoting tail sums. The unconditional chance the second pair is correct is

$$
b=(1-e_t)^d\sum_j 7^{-j}\left(C_{\ge j}^{\,d}-C_{>j}^{\,d}\right).
$$

The outer estimate must be correct. Start from all correct inner majorities with minimum margin $j$. Reverse the votes of the chosen bit. This preserves its absolute margin and the tie probabilities, with likelihood multiplier $7^{-j}$. Reversing again recovers the unique original configuration given the choice. The checker also counts configurations with one wrong bit directly, dividing by $s+1$ when $s$ other bits tie it.

A plain retry reads $r$ copies of a uniformly chosen orientation at the first pair. It costs $2dt+r$ with error $ae_r+(1-a)/2$. Here $r$ denotes repetitions, unrelated to the earlier group size. Alternatively buy $r$ copies of each orientation and accept agreement. Write $D,W,f$ as in the construction with $v=a$ and $p=e_r$. On disagreement decide by the majority of $k$ reads of a fresh uniform orientation at either the same or the second pair, as specified in advance. The probability of a disagreement **and** a hit there is $J=af$ for the same pair or $J=b(1-f)$ for the second. The exact error is

$$
W+D/2-J(1/2-e_k).
$$

A missed final pair gives a fair answer because the orientation is random. Each policy has peak $2dt+2r+k$. Prepayment costs this much on every retry and ignores the final vote on agreement. Waiting costs $2dt+2r+Dk$ in expectation. All charges are row independent. The control deliberately keeps the same decision rule. A six-list learner optimizing arbitrary use of raw votes is outside this comparison.

For the single [public arithmetic check](PROTOCOL.md#single-recovery-check) at $d=8$, $(t,r,k)=(5,3,5)$ with the second pair, the two hit probabilities are 0.771885031163 and 0.066332329765. Disagreement has probability 0.272837268580. Expected reads fall from 91 to 87.364186, and bills from 151.294764 to 147.658951. An independent calculation agreed with the margin count and local branch enumeration at the displayed precision.

### Allocation and results

Use odd repetitions through $2d+1$. Enumerate sorted initial vectors, each entry zero for immediate guessing or $h$ copies per address bit and per orientation at the estimated pair in the first three lists. Convolve rejection probabilities, charging fees and wrong agreements separately. Given $j$ rejections and remaining cap $z$, minimize the sum of expected retry bills over multisets of $j$ options with total peaks at most $z$. For each possible next retry subtract its peak, add its bill and solve for $j-1$. Zero-peak fair guessing is always feasible. Fresh noise makes identity immaterial. The code drops dominated retries and uses the protocol's tie rules. It checks the optimal initial vectors by enumerating ordered outcomes and checks retained retries by summing over hit classes, votes and orientations for both true bits.

The first two bill columns reproduce the [earlier menus](../175-formal/README.md) with staggered index order and synchronized service. Their active retries use one fixed orientation with $2d+1$ copies. The new menus can always match or improve the earlier synchronized value since their plain retry includes that length and randomizes the orientation on misses. The [walk](../151-formal/README.md#exact-finite-checks) takes unrestricted feedback with the earlier lead and validation settings $(1,1)$ at four and $(2,5)$ at eight. It pays for incomplete attempts and guesses on unfinished edits. All numbers are worst expected bills rounded to six decimals.

| Depth | Cap | Staggered | Synchronized | Walk | Guess | Prepaid six | Wait seven |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 90 | 48 | 48 | 86.800413 | 48 | 48 | 48 |
| 4 | 141 | 48 | 48 | 90.254523 | 48 | 48 | 48 |
| 4 | 189 | 48 | 48 | 90.740692 | 48 | 48 | 48 |
| 4 | 333 | 48 | 48 | 90.788250 | 48 | 48 | 48 |
| 8 | 504 | 566.145766 | 566.145766 | 304.374876 | 1024 | 524.819723 | 523.497240 |
| 8 | 636 | 546.302462 | 546.302462 | 300.686654 | 1024 | 508.090672 | 505.649621 |
| 8 | 764 | 542.535940 | 542.535940 | 300.391987 | 1024 | 507.635951 | 504.958814 |
| 8 | 1660 | 542.252893 | 542.252893 | 300.364661 | 1024 | 507.635951 | 504.958814 |

* At four both optimized new menus choose immediate guessing. At eight both choose $h=5$ on all four edits. The walk wins every depth-eight comparison.
* At 504 the initial phase spends 360. With two or more rejections, waiting reserves 53 for one plain retry and 91 for one second-pair retry. Each further rejection uses a guess. The probability of any such guess is 0.048175 to six decimals under both menus. At 636 both cover all four rejections.
* The new optima at 764 persist at 1660. The prepaid plan uses $(5,7,3)$ on the second pair, peaking at 748 overall. Waiting uses $(5,7,5)$, peaking at 756. Its bill falls by 2.677137 relative to prepayment. The much larger gain over the earlier menu already appears with six lists.

## Scope and verification

[Braverman et al., section 3.3, Theorem 4](https://arxiv.org/pdf/1906.05208#page=8) give one- and two-round noisy top-$k$ algorithms using $O(n^2)$ and $O(n^{4/3})$ pairwise comparisons. [Canonne and Gur, Theorem 4.1](https://arxiv.org/pdf/1702.05678#page=7) separate adjacent levels of adaptivity for property testing, counting $k+1$ query lists for $k$ rounds of adaptivity. Their comparisons and testing guarantees do not determine a pathwise reserve at a prescribed expected bill in this fixed gated menu. In the project, [late parity with one flip after aggregation](../187-formal/README.md) reduces the reserve by the allowed width. One more ordinary synchronized list cannot reproduce a growing width factor.

These conclusions price evidence for specified structural actions. The menu and labels have strong dependence and the penalty grows exponentially. The checks establish neither a global finite optimum nor a training or field effect. The proof leaves open the least number of global lists for a smaller order. In particular the sixth **replies** in this comparison can expose the final block.

With Linux Lean 4.34.1 including `leanchecker`, GNU `sha256sum` and Python 3.10 or later on the path, set `TMPDIR` to writable scratch and run from the repository root

```sh
bash research/adaptive_growth/223-formal/verify.sh
```

[verify.sh](verify.sh) checks [current hashes](SHA256SUMS) and [prior inputs](PREVIOUS.sha256), builds 14 modules with warnings fatal, replays each in the kernel, compares all [45 axiom reports](axioms.txt), replays seven released results and compares [check.py](check.py) output with [results.txt](results.txt). A sparse checkout needs the pinned base Git objects. The tested Python was 3.12.3.

* [Fifth.lean](Fifth.lean) proves the two counts in (4), including the conversion from purchases grouped by edit to one sum over occurrences. It uses the [earlier incidence bound](../163-formal/Fourth.lean).
* [Bridge.lean](Bridge.lean) proves the second likelihood change, actual marked prefix identity and terminal inequality for one fixed path. Its `tailCut` uses the earlier [Cut](../163-formal/Joint.lean) with its `fifth` slot now containing list six. The integer floor multiplies reference weight by $n$ for the price and $n\cdot 2\cdot 8^l$ to clear the uniform inner word, bit and last noise averages. Common outside weights cancel.
* The six new reports use only subsets of `propext`, `Classical.choice` and `Quot.sound`. The layer incidence formula, realization of the path hypotheses, adaptive independence, averaging, asymptotics and construction are paper arguments. The finite menus are exact rational computations.
