# Six synchronized batches lose the order gain from sharing

[Issue #163](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/163) · [Frozen protocol](PROTOCOL.md) · [Fourth list](Fourth.lean) · [Joint histories](Joint.lean) · [Cost bound](Cuts.lean) · [Exact results](results.txt)

**No.** At $m=\lceil d/\ln d\rceil$ noisy structural decisions, a six-batch pool needs order $md^2$ deterministic read capacity to attain a worst-row expected bill of order $md\ln d$. This exceeds the desired capacity by a factor of order $d/\ln d$. We use natural logarithms throughout unless a base is marked.

| Service at the same expected rate | Necessary and sufficient total reserve |
|---|---:|
| Shared, feedback after each read [#154](../151-formal/README.md) | $\Theta(d^2)$ |
| Shared, six global lists | $\Theta(md^2)$ |
| Equal reserves, six global lists | $\Theta(md^2)$ |

The obstruction arises **before the fourth list answers**. The pool must allow for several edits having missed their blocks together. It may use all earlier observations to decide how to split list four. Under one comparison law, however, the list must serve many possible choices of a difficult edit at once. Waiting for the fourth replies before choosing the fifth list still leaves a substantial chance that one such edit enters the last list without any inner information.

There is a constant tradeoff. Increasing the allowed coefficient of the expected bill can reduce the required fraction of the separate reserves arbitrarily. We give upper and lower bounds proportional to the reciprocal of that coefficient for large fixed coefficients. They do not identify the optimal constant.

## Game

Fix $d\ge3$ and $n=2^d$. Nature chooses all rows $(i_a,j_a,b_a)$ before the learner's private coins. The two addresses are integers from zero through $n-1$ and $b_a$ is a bit. Each read targets one edit and one [original width-one column](../67-formal/PROTOCOL.md).

* Outer fields read one bit of $i_a$. A gated field names a block $u$ and reads one bit of $j_a$ when $i_a=u$, zero otherwise. Global complements are available. Singleton checks duplicate fields.
* A probe has block $u$, target $v$, tag $0\le t<2n$ and orientation $f\in\{0,1\}$. On the target pair both orientations read $b_a$. Outside the block it returns $f$. Within the block on a miss it returns $f$ XOR bit $j_a-\mathbf 1_{\{j_a>v\}}$ of $t$, low bit first with zero padding.

On the original labels, enabling the specified residual unit changes prediction zero to one and saves $y-1/2$ on label $y$ under half squared loss. Every pair of labels sums to one except the $2n$ matching probe pairs, each summing to $2b_a$. Total saving is $(2b_a-1)2n$. Thus the correct decision is to keep at zero or enable at one.

Each read costs one and flips independently with probability $1/8$, including repeats. Commit each of at most six lists **across all edits** before seeing any of its answers. Allow joint private randomness, arbitrary dependence on all past answers, stopping and empty lists. Count all $Q$ reads actually bought and all $H$ wrong final decisions. Every edit needs a decision. Require

$$
Q\le K\text{ on every row vector, seed and reply path},\qquad
B=\max_{\text{row vectors}}\mathbb E[Q+2nH].
$$

Storage, computation, the menu itself and unused capacity are free. Equal caps prohibit borrowing across edits. An unrestricted pool can execute a batched strategy by ignoring answers until each list ends. Thus the [sequential fee bound](../151-formal/README.md#paid-reads-themselves-add-across-edits) also applies here.

## A lower bound for all six-list rules

Write $N=\binom d3$. For $d\ge8$ and every integer $1\le r\le m$ define

$$
g=1-K/n-2K/N,\qquad
U=\frac{3r B}{md}+\frac{3K}{rd}.
$$

When $g>0$ we prove the finite inequality

$$
B\ \ge\ n g\,7^{-U/g}. \tag{1}
$$

Each $r$ gives a separate inequality for the same policy. The first term in $U$ pays for changing the histories of $r$ edits together. The second pays for changing list four on just one edit, averaged over those $r$ possibilities. Charging list four on the entire group would lose the separation.

### Two mixtures and an auxiliary response law

Sample the following variables independently except for the stated conditionings.

1. For each edit draw a uniform block $i_a$ and an inner anchor $z_a=2^{p_a}$ with $p_a$ uniform from $\lfloor d/2\rfloor$ through $d-1$. The **anchor vector** uses rows $(i_a,z_a,0)$.
2. Choose a uniform size-$r$ subset $S$ of edits. For $a\in S$, draw $u_a$ uniformly among the $N$ blocks at Hamming distance three from $i_a$, independently across edits. Draw independent uniform inner addresses $j_a$ and fair bits $b_a$. The **alternative vector** replaces the selected rows by $(u_a,j_a,b_a)$ and retains all other anchors.
3. Mark an edit $F$ uniformly in $S$. This auxiliary index does not change either real vector. Neither the index nor the mixture draws are disclosed to the rule.

Both mixtures are legal lower-bound inputs drawn independently of the seed and channel noise. The following reference experiment is only a device for comparing likelihoods. An **idle** edit at block $i$ keeps the outer fields of $i$ and returns the inactive values for every gate and the orientation for every probe, respecting complements. Apply fresh flips to every answer as usual.

| Lists | Outside $S$ | In $S$ except $F$ | $F$ |
|---|---|---|---|
| 1, 2 | anchor | anchor | anchor |
| 3 | anchor | idle at $i_a$ | idle at $i_F$ |
| 4 | anchor | alternative | idle at $i_F$ |
| 5, 6 | anchor | alternative | alternative |

Every finite reply string has full support after fixing the seed, so the pathwise cap holds in this experiment too. All purchases through list three have the same law as on the anchor vector since list three is fixed before its replies. In particular their total expected length is at most $B$. Through the choice of list four, the reference history can depend on $S$ but is independent of $F$ given $S$ and the anchors. Through the choice of list five it is still independent of $u_F,j_F,b_F$ given the anchors, subset, mark and other alternatives. These are statements about the reference experiment **before** imposing any favorable event.

### Most reference paths leave the marked block untouched

Assign each gated field and probe to its named block, and assign each global field to block zero as a harmless overcount. Say a purchase touches a block only for its own edit. Let $G$ require all three conditions below.

* List one misses every anchor block on its respective edit. Failure probability is at most $K/n$ by the uniform blocks and the fixed first list.
* Lists one through three miss $u_a$ on every $a\in S$. Those lists are independent of the alternative blocks conditional on the anchors and subset. Each relevant occurrence can name at most one of $N$ candidates, so failure probability is at most $K/N$ **in total**.
* Lists four and five miss $u_F$ on $F$. Even after the reference replies to list four on all other edits, the joint choice of these two lists does not depend on $u_F$ under the conditioning above. Failure probability is at most $K/N$.

Consequently $\pi=\Pr_*(G)\ge g$. The counting step in [Synchronized.coverage](Fourth.lean) permits an arbitrary list for a fixed set of alternatives. Neither the fourth nor the fifth list needs to be independent of the previous observations.

### How many noiseless answers can change?

On $G$, compare the reference with the alternative on the **same** history through list four. The seed and replies determine all lists in both comparisons. For each selected edit use the first three lists, appending list four only on $F$. Call this part of the history $P_a$. All other channel factors through four are common. Define

* $A_a$ as the number of reference noiseless answers in $P_a$ differing from idle at $i_a$,
* $\Delta_a$ as the number of outer reads in $P_a$ whose position changes between $i_a$ and $u_a$, counting repeats,
* $X=\sum_{a\in S}(A_a+\Delta_a)$.

These counts can also be formed off $G$. On $G$ the alternative answers for each part are idle at $u_a$ because the lists miss its block. Thus $X$ bounds the number of changed channel inputs. We claim

$$
\mathbb E_*[\mathbf 1_G X]\le U. \tag{2}
$$

For $A_a$, keep just the first anchor-miss condition when taking an upper bound. List one then contributes zero. Given these misses, the seed, anchor blocks and first replies, the positions $p_a$ are still uniform. List two is already fixed. A gated occurrence can differ from idle for at most one position. A probe can do so for at most one as well. For $d\ge8$, every anchor has $z_a\ge 2^{\lfloor d/2\rfloor}\ge d+2$, so on a miss even tag index $z_a-1$ exceeds the available indices $0,\ldots,d$ by the [released tag bound](../91-formal/Geometry.lean). Each nonglobal occurrence in list two therefore contributes at most $2/d$ in expectation. Global fields contribute zero. The remaining reference answers in $P_a$ are idle by construction.

For $\Delta_a$ in the first three lists, drop the indicator. Each outer read changes with probability $3/d$ under the full distance-three layer. No other read contributes to this count. Thus **disjoint types of occurrences** pay at most $3/d$ each in expectation for the two counts together. Selection has probability $r/m$ independently of the purchases through list three, giving the first term of $U$.

For list four, again drop the indicator. Given the committed list and the past in the reference experiment, the mark is uniform on $S$ and its alternative still uniform on its layer. A read can concern at most one selected edit. Summing over the possible marks and changed coordinates gives at most $3K/(rd)$. [Synchronized.fourth](Fourth.lean) proves the integer incidence inequality for an arbitrary common list, given the per-coordinate layer counts. Each bit changes on $\binom{d-1}2=3N/d$ alternatives. This proves (2) without making any independence assumption about the realized allocations.

### Transfer to the actual terminal bill

On any fixed path a changed noiseless answer reduces the observed answer's likelihood by at most a factor seven. Write $w_*$ and $w$ for the prefix likelihoods in the reference and alternative experiments with all auxiliary draws and the seed fixed. On $G$, through four lists,

$$
w_*\le 7^X w.
$$

This compares a product of answer probabilities along a **single** adaptive history. It never multiplies marginal probabilities of separate histories. In particular the reference uses actual alternative replies on the other selected edits in list four. They cancel on the same path even if they determine where list five spends almost everything. Since list five uses actual replies on every edit, the same inequality holds through that list.

On $G$, every prefix factor through list five is independent of the marked inner address and bit when evaluated at fixed answers and the other draws. The event $G$ itself does not select on either variable. They therefore remain uniform and fair on that history. Fix all outside answers in list six as well. Their law is independent of the marked row given the preceding history, other rows and marked block. Let $l$ denote the length of the marked projection of list six. If it probes $v$ distinct inner targets in the marked block, then at the other $n-v$ addresses the final answer law is identical for both bits. Even an arbitrary decision using all replies has conditional expected marked fees in list six plus marked regret at least

$$
l+n(1-v/n)\ge n.
$$

This also covers early stopping, an empty last list and policies with no address estimates. The [last-list proof](../127-formal/Transfer.lean) sums noise and both bits. [Synchronized.Cut.sixCut](Cuts.lean) combines it with the joint likelihood ratio and the unchanged fifth weight.

To make the averaging explicit, price just this marked final contribution on $G$ under the alternative mixture. It is bounded above by $B$ since the real total bill includes every other fee and error. For every integer $h\ge0$ the likelihood comparison implies

$$
(7+6h) w_*\le 7^{h+1} w+6X w_*.
$$

This is the [integer secant bound](../139-formal/Charge.lean) for powers of seven. Apply it with the terminal charge and sum, giving

$$
(7+6h)n\pi\le 7^{h+1} B+6nU.
$$

[Synchronized.sixLists](Cuts.lean) proves the finite weighted summation before replacing the two sums by their budget bounds. For each deterministic seed one may take one term for each good prefix, mixture choice except the marked inner address and bit, and outside last replies. Clear denominators globally. The term's coefficient absorbs common likelihood factors and auxiliary weights. For example, the nonmarked replies to list four are common once the earlier answers and the other alternative rows are fixed. Its reference floor includes one factor $n$ for the cost bound, another $n$ clearing the inner-address average and $2\cdot8^l$ clearing the bit and final noise averages. The actual side counts the final marked list and decision at both bits. Average over the original seed law afterwards. No input is chosen after seeing a path.

Taking $h=\lfloor U/\pi\rfloor$ gives at least $n\pi\,7^{-U/\pi}$ by linear interpolation of the convex function $7^{-x}$ at successive integers. Decreasing $\pi$ to $g$ weakens the bound and proves (1).

### Consequence at the critical pool size

Put $L=\ln 2/\ln 7$. Fix a constant $C\ge1$ and suppose $\limsup B/(md\ln d)\le C$. Then

$$
\liminf_{d\to\infty}\frac{K}{md^2}\ \ge\ \frac{L^2}{36 C}. \tag{3}
$$

It suffices to consider subsequences with bounded cap ratio. There $K=O(d^3/\ln d)$, hence $g=1-o(1)$. Taking logs in (1) forces $U\ge (L-o(1))d$ since $B$ is polynomially bounded. Choose

$$
r=\left\lfloor\frac{L d}{6 C\ln d}\right\rfloor.
$$

Eventually $1\le r\le m$. The first term of $U$ is at most $(L/2+o(1))d$. Thus $3K/(rd)\ge(L/2-o(1))d$, giving (3). In particular no sequence of six-list rules with $K=o(md^2)$ can attain the expected target. This argument only assumes the global cap. It also covers any separate caps, even with joint feedback.

## How far can pooling still help?

One can synchronize the [six lists for a single edit](../139-formal/README.md#six-lists-with-a-hard-deadline) across every edit, giving $K=O(md^2)$ and $B=O(md\ln d)$ even with equal reserves. The following variant prices a smaller pool explicitly.

Fix a fraction $0<\lambda\le1$. Let $\ell=\ln d$, $\alpha=\ln(4/\sqrt7)$ and $\beta=\max\{1,\ln 2/\lambda\}$. Take the least odd integers

$$
h\ge\frac{(1+\beta)\ell+2\ln\ell}{\alpha},
\qquad t\ge\frac{d\ln2}{\alpha}.
$$

First run three lists for every edit.

1. Buy $h$ reads per outer bit and take majorities.
2. Buy $h$ reads per inner bit gated to that estimated block and take majorities.
3. At the estimated pair buy $t$ copies of **each** tag-zero orientation. Take separate majorities. Accept their common bit on agreement.

For $s$ disagreements choose the first $\min(s,k)$ in index order with $k=\lfloor\lambda m\rfloor$. Retry all chosen edits in parallel with fresh noise. Lists four and five repeat the two address stages with $t$ copies per bit. List six buys $t$ copies of the first tag-zero orientation at the new pair and returns its majority. Keep all earlier agreements and guess independently and fairly on every excess disagreement. In particular when $s>k$ the chosen retries are still fully charged. No retry starts without its full reserve. The deterministic bound is

$$
Q=mP+\min(s,k)T\le K=mP+kT,\qquad
P=2dh+2t,\quad T=(2d+1)t.
$$

### Every rejection and error

Let $p_a$ be the majority error for $a$ odd reads. If $Z$ counts flips, $\mathbb E7^Z=(7/4)^a$, so $p_a\le \exp(-\alpha a)$. Let $e=p_t\le1/n$, $v=(1-p_h)^{2d}$ and $f=2e(1-e)$. The chance of rejection and the unconditional chance of wrong agreement on each edit are

$$
D=vf+(1-v)(1-f),\qquad W=ve^2+(1-v)e(1-e).
$$

The estimated pair hits with probability $v$. On a miss the orientation pair is $(0,1)$, so each common output has probability $e(1-e)$. This includes false acceptance. On a hit exactly one validation error causes false rejection. Consequently $W\le e$ and for large $d$

$$
D\le2d p_h+2e\le d^{-\beta}/\ell.
$$

For any **fixed** vector the first three lists use only the local flips for each local decision and the displayed probabilities are row independent. Thus $s$ is binomial with parameters $m,D$ on that vector. The selection after rejection can correlate retries. Conditional on the first three lists and their answers, fresh noise gives error at most $(2d+1)e$ on each purchased retry by considering the first erroneous majority. No independence of realized service counts is needed.

The probability of any forced guess satisfies

$$
\Pr(s>k)\le 2^m D^{k+1}
\le (2\ell^{-\lambda})^m \exp(-\lambda\beta m\ell)
\le 1/n
$$

eventually, using $\lambda\beta\ge\ln 2$ and $m\ell\ge d$. This bounds the contribution of simultaneous failures even if every remaining edit needs a guess. In full,

$$
B\le mP+mDT+2nmW+2nmD(2d+1)e+nm\Pr(s>k).
$$

Only $mP$ contributes to the leading expected order since $\beta\ge1$. Hence

$$
\limsup\frac{B}{md\ln d}\le\frac{2(1+\beta)}{\alpha},\qquad
\lim\frac{K}{md^2}=\lambda\frac{2\ln2}{\alpha}. \tag{4}
$$

For any fixed $C\ge4/\alpha$ choose $\lambda=2\ln 2/(\alpha C-2)$. The bill coefficient is at most $C$ and the cap coefficient is $4(\ln2)^2/[\alpha(\alpha C-2)]$. This and (3) bound the best cap coefficient at order $1/C$ as the permitted fixed bill coefficient increases. They leave a gap in the constants. In particular the implicit lower constant for the capacity depends on the allowed expected cost. Equal separate caps cannot shrink this way. The [individual reserve floor](../151-formal/README.md#paid-reads-themselves-add-across-edits) applied to each equal ceiling requires at least $(2\ln 2/((3/4)\ln7)-o(1))d^2$ per edit for every fixed $C$.

## Exact comparisons at short addresses

These [frozen tests](PROTOCOL.md) price restricted schedules. They check simultaneous and partial service at small depths, where the asymptotic choices of confidence can be expensive.

Set $(d,m,h)=(4,3,3)$ or $(8,4,7)$. For both initial validation orientations use $h$ copies as well, so $P=(2d+2)h$. After observing the rejection count $s$, assign retry sizes in descending order to the rejected edits in index order. A size $x$ from the positive odd integers through $R=2d+1$ buys two new address stages with $x$ copies per bit and a final first-orientation majority with $R$ copies. Size zero guesses. Prices and conditional errors on the worst bit are

$$
c(0)=0,\quad E(0)=1/2,\qquad
c(x)=2dx+R,\quad E(x)=p_R+(1-2p_R)\left[1-(1-p_x)^{2d}\right]\quad(x>0).
$$

Here $c(x)$ denotes price and $p_x$ is the majority error. The worst vector can have every bit one. For bit zero, even a missed retry gives noiseless zero, so its conditional error for $x>0$ is only $p_R$. The initial $D,W$ with $e=p_h$ do not depend on the bit, and assignment in this menu uses only the rejection pattern. Thus all worst errors can occur on the same fixed vector.

For a chosen multiset $M_s$ of size $s$, the exact bill is

$$
mP+2nmW+
\sum_{s=0}^m\binom ms D^s(1-D)^{m-s}
\sum_{x\in M_s} [c(x)+2nE(x)].
$$

The **fill** rule takes as many full retries as fit, then one at the largest smaller affordable size, then guesses. The **pool** rule enumerates all multisets with total retry price at most $K-mP$ and minimizes the inner sum. The **separate** rule imposes $c(x)\le K/m-P$ on each member. These optimizations allow unused capacity. The fixed equal sizes from [#142](../139-formal/README.md#finite-tests-at-matched-caps) are included where affordable. The **walk** uses the [unrestricted pool](../151-formal/README.md#exact-finite-checks) with lead and validation count $(1,1)$ at four and $(2,5)$ at eight. It pays for partial attempts, counts final-read agreements and guesses on all unfinished edits.

### Worst expected total bills

| Depth | Total cap | Fill | Pool | Separate | Walk | Guess |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 90 | 107.123641 | 107.123641 | 107.123641 | 86.800413 | **48** |
| 4 | 141 | 132.946515 | 107.123641 | 107.123641 | 90.254523 | **48** |
| 4 | 189 | 158.642720 | 107.123641 | 107.123641 | 90.740692 | **48** |
| 4 | 333 | 172.129012 | 107.123641 | 107.123641 | 90.788250 | **48** |
| 8 | 504 | 613.132053 | 613.132053 | 613.132053 | **304.374876** | 1024 |
| 8 | 636 | 585.041582 | 585.041582 | 613.132053 | **300.686654** | 1024 |
| 8 | 764 | 614.000603 | 580.539750 | 613.132053 | **300.391987** | 1024 |
| 8 | 1660 | 627.291279 | 580.193612 | 580.193612 | **300.364661** | 1024 |

* At four, the optimal retry menus always guess upon rejection. Buying more recovery can increase the bill. At 189 reads, 90 are committed initially. With all three edits rejected, fill buys a nine-copy retry for 81 reads, a one-copy retry for 17 and a fair guess, leaving one read unused. Over all outcomes the probability of any forced guess is 0.035864, expected fees 150.940955 and expected bill 158.642720. An independent calculation of the [public example](PROTOCOL.md#public-calculation-for-independent-checking) agrees on all three values to six decimals.
* At eight, the pool uses sizes seven or zero, with room for zero, one, two and four such retries respectively. Separate service buys none until the largest cap. At 764, fill spends 257 of the available 260 retry reads on the first rejection whenever present. Pooling two size-seven retries costs at most 258. The chance of any guess falls from 0.057579 to 0.004304 and mean fees fall from 596.335653 to 557.775201, despite more expected retry errors (0.039744 versus 0.000995).
* Pool and separate tie at every depth-four cap and the smallest and largest depth-eight caps. All optimal sorted menus are unique within the respective restrictions. The overall winners in the table are strict. No finite global optimum is claimed. A six-list rule could also use vote margins, other tags or different detection strategies.

[check.py](check.py) compares the formula with a separate recursion over raw answer counts, all ordered rejection and agreement patterns, and every bit vector. The address values drop out because field errors are symmetric and all misses use tag zero. It also rechecks the released fixed-size controls. [results.txt](results.txt) keeps exact fractions, fees, expected wrong acceptances, retry errors, expected guesses, exhaustion probabilities and ties. Table entries round to six decimals.

## Relation to prior work

[Braverman, Mao and Weinberg, Theorems 3–4](https://arxiv.org/pdf/1603.04941#page=9) bound weighted partition error with noisy pairwise comparisons in a single round. [Blanc, Koch, Strassle and Tan, Theorem 5](https://arxiv.org/pdf/2405.16340#page=17) give a direct sum bound for expected query depth with a threshold on the number of errors under product inputs. In this game an inner field reveals information only in its block, the replies have fresh noise, every wrong action is priced, and the hard cap applies to every path. Summing separate expected costs would only recover the smaller sequential order.

The [five-list argument](../127-formal/README.md#lower-bounds-without-assuming-reconstruction) changes one early history and counts untouched blocks. For six lists its fourth list could afford a complete recovery on one such edit. The new step is to change several histories through list three, then continue the comparison on one randomly marked edit while answering the others truthfully. A fourth list that is cheap per possible mark leaves too many alternatives for even an adaptive fifth list. This explains why the same fixed measurement menu can require far more capacity once decisions advance together. The result concerns information acquisition for specified edits. It makes no claim about training dynamics, other sensor widths or field performance.

## Reproduction and formal scope

Use Linux, Lean 4.34.1 with `leanchecker`, Python 3.10 or later, GNU `sha256sum` and a writable scratch `TMPDIR`. From the repository root run

```sh
bash research/adaptive_growth/163-formal/verify.sh
```

The [script](verify.sh) checks the [manifest](SHA256SUMS) and [released inputs](PREVIOUS.sha256), builds in a fresh directory with warnings fatal, checks each module in the kernel, and diffs [axiom reports](axioms.txt) and six result files. The Linux run on Python 3.12.3 passed twelve module replays and 39 axiom reports, eleven of them new. No proof placeholders were used.

* [Joint.lean](Joint.lean) proves the product inequality, unchanged fifth likelihood and exact terminal fee and error decomposition. [Cuts.lean](Cuts.lean) combines those with the last-list bound and sums over arbitrary weighted good histories. `Synchronized.sixLists` uses `propext`, `Classical.choice` and `Quot.sound`.
* [Fourth.lean](Fourth.lean) bounds coverage and the total number of changed outer reads summed over the possible marked edits and balanced alternatives. `Synchronized.fourth` uses `propext` and `Quot.sound`.
* The probability model, identification of transcript weights, auxiliary sampling, nonanticipation, high-anchor and layer counts, averaging over seeds, interpolation, asymptotic deductions and constructions are paper arguments. The computations are exact synthetic checks outside Lean.
