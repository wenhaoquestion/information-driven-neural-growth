# When a shared address reduces the hard reserve

[Issue #235](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/235) · [Frozen protocol](PROTOCOL.md) · [Counts in Lean](Shared.lean) · [Action charge in Lean](Hidden.lean) · [Exact bills](results.txt)

**One common outer address saves a factor of order $\sqrt m$. Even a very slowly growing number of balanced groups eventually loses that order gain.** Here $n=2^d$, $m=\lceil d/\ln d\rceil$ and the worst fixed-input expected bill must be $O(md\ln d)=O(d^2)$. All seven lists are synchronized across the pool.

| Known partition of the $m$ edits | Least order of the total pathwise read cap $K$ |
|---|---:|
| One outer address shared by all | $d^2\sqrt m$ |
| Any bounded number $g$ of groups | $d^2\sqrt m$ |
| $g\to\infty$, even if $g=o(m)$ | $md^2$ |
| $g=m$ | $md^2$, recovering [#227](../223-formal/README.md) |

The quantifiers matter. For any fixed bound on $g$, the expected-cost constant in the first construction can depend on that bound. Conversely, fixing an expected-cost constant $C$ gives a **uniform** full-reserve floor once $g$ exceeds an explicit constant depending on $C$. There is no claim of a universal transition at some fixed group count.

The mechanism has two parts. First, one can afford very accurate estimates of a bounded number of shared addresses. Even giving those addresses away leaves a cost for the individual inner searches. Second, with many groups a small fraction of groups can have misleading common histories together. They contain order $m$ individual decisions. The last three purchases may have to serve all of them before learning which one needs more attention.

## Paid structural decisions

Let $d\ge3$ be an integer. The $g$ known nonempty groups have sizes $\lfloor m/g\rfloor$ or $\lceil m/g\rceil$. Nature fixes an outer address $i$ per group, and an inner address $j$ and bit $b$ per edit, before private coins. Both addresses are in $[0,n)$. Different groups may have equal addresses. Every purchase names one edit and one [original column](../67-formal/PROTOCOL.md).

* An outer field gives one bit of $i$. A gated field gives one bit of $j$ in block $u=i$ and zero elsewhere. Global complements are available.
* A probe has block $u$, target $v$, tag $0\le t<2n$ and orientation $f\in\{0,1\}$. It returns $b$ at the pair and $f$ outside the block. On a miss within the block, XOR $f$ with bit $j-\mathbf 1_{\{j>v\}}$ of $t$, starting at zero with zero padding.

For a binary label $y$, the proposed residual unit changes prediction zero to one and saves $y-1/2$ under half squared loss. All label pairs sum to one except the $2n$ matching probe pairs which each sum to $2b$. The correct action keeps the unit off at zero and enables it at one. Each mistake costs $2n$.

Each read costs one and flips independently with probability $1/8$, even on repeats and across members of one group. Reuse evidence freely. Commit each entire list before receiving its replies. Permit joint randomization, arbitrary dependence on previous lists, empty lists and early stopping. Decide on every edit by list seven. With reads $Q$ and mistakes $H$, require

$$
Q\le K\quad\text{on every legal input, seed and reply path},\qquad
B=\max_{\text{legal inputs}}\mathbb E[Q+2nH].
$$

There is no group query. Computation and unused capacity are free.

## One group and boundedly many groups

### Spend once on the outer address

For odd $a$, majority error $e_a$ is at most $\exp(-\alpha a)$ with $\alpha=\ln(4/\sqrt7)$. Indeed for a flip count $Z$, $\mathbb E 7^Z=(7/4)^a$, and a majority error requires $Z>a/2$. Put $s=\lceil\sqrt m\rceil$. Choose $t,h,p$ by rounding each of these three thresholds up to an odd integer in the same order.

$$
\frac{d\ln2+5\ln d}{\alpha},\qquad
\frac{5\ln d}{\alpha},\qquad
\frac{3d}{\alpha s}.
$$

1. In list one buy $t$ copies per outer bit on one representative per group. Use the resulting majority words throughout.
2. In lists two and three buy $h$ copies per inner bit in the estimated block on every edit, then $t$ copies of **each** tag-zero orientation at the estimated pair. Use separate majorities. Accept agreement.
3. In four and five do the same for **all** disagreements, using $p$ copies per inner bit, still $t$ copies per orientation.
4. In six and seven take the first $s$ remaining disagreements in index order, or all if fewer. Buy $t$ copies per inner bit and then $t$ copies of orientation zero at the new pair, returning its majority. Guess fairly on each excess rejection.

All attempts have fresh flips. If $R_1,R_2$ are the two rejection counts, the exact fee is

$$
Q=gdt+m(dh+2t)+R_1(dp+2t)+\min(R_2,s)(d+1)t.
$$

Thus $K=O((g+\sqrt m)d^2)$ suffices on every path. This pays for the served part of an overflowing group of retries. No attempt starts without enough reserve to finish it.

The event of any wrong outer estimate has probability at most $gd e_t\le gd/(nd^5)$. Even charging $K+2nm$ there contributes $o(1)$ uniformly for $g\le m$. Conditional on correct outer estimates the subsequent noises remain independent. For any validation with pair hit probability $v$, put $e=e_t$ and $f=2e(1-e)$. Disagreement probability and unconditional wrong agreement probability are

$$
D=vf+(1-v)(1-f),\qquad W=ve^2+(1-v)e(1-e)\le e.
$$

This includes false acceptance of a missed pair. With $a$ copies per inner bit, $v=(1-e_a)^d$ and $D\le de_a+2e$. Write $D_1,D_2$ for $a=h,p$. Then $D_1=O(d^{-4})$ and eventually $D_2\le \exp(-2d/s)$. In particular, on any fixed row vector conditional on correct outer estimates, $R_2$ is binomial with parameters $m,D_1D_2$. One may draw independent second attempts for all edits and use only those needed. Hence

$$
\Pr(R_2>s)\le 2^m D_2^{s+1}\le 2^m\exp(-2d)\le 1/n
$$

eventually. The expected retry fees are bounded by $mD_1(dp+2t)+mD_1D_2(d+1)t$. The expected mistake bill is at most

$$
2nm\big(2e+(d+1)e\big)+nm\Pr(R_2>s).
$$

The last search pays for the first erroneous majority, conditional on all previous answers. Altogether $B=O((g+1)d^2)$, as required for bounded $g$. Below we show that a smaller cap order cannot be obtained even with perfect outer information.

## How the converses charge a missed decision

Use $d\ge16$, $N=\binom d3$ and $M=2^{d-10}$. A layer at a word is the list of all $N$ words obtained by flipping three distinct bits. Every coordinate changes on $\binom{d-1}2=3N/d$ of them. A high starting word is uniform among the $M$ words whose ten most significant bits are all one. After at most three layer changes at least one of these bits is still one. Thus the value is at least $2^{d-10}\ge d+2$. At any such word **every missed probe returns its orientation** because even the smaller possible tag index exceeds $d$.

At block $u$, *blank at $x$* means using the true outer and gated address fields for $(u,x)$ but giving every probe its orientation. This is a reference response rule, with the same fresh flips as usual. A blank word can change to another blank word at that block by changing only the active gated reads of changed coordinates. Count each purchase, including repeats. For coverage count a probe's inner target even in the wrong block, and assign fields the dummy target zero. Missing this enlarged set of targets suffices.

We compare a reference law to a real mixture drawn before the learner's seed. Write $G$ for an event determined by auxiliary choices, seed and the answer path, with $\pi=\Pr_*(G)\ge\rho>0$ under the reference. The same purchases occur along the same replies. Full noise support gives the pathwise cap even in the reference experiment. Suppose on $G$ that the marked edit's true pair was missed throughout and its fair bit appears nowhere else. The event and all other draws and reply factors must be independent of that bit on each such path. If $X$ counts enough noiseless changes to reach the real input, the likelihood ratio of reference to real is at most $7^X$. Intermediate changes may overcount cancellations.

Average both values of the marked bit on this full transcript. Its decision, whatever information it used, pays $n$ in mean mistake cost. The real total includes that cost on $G$. Thus for any $\mathbb E_*[\mathbf 1_G X]\le U$,

$$
B\ge n\mathbb E_*[\mathbf 1_G 7^{-X}]
  \ge n\pi\,7^{-U/\pi}\ge n\rho\,7^{-U/\rho}. \tag{1}
$$

This uses conditional Jensen and monotonicity in the retained mass. Other inputs, other action bits and outside noise are fixed in the path comparison and then averaged. No conditional independence of allocations across edits is needed. Unlike a last-list bound that averages an unknown inner word, this argument charges the **full** path after excluding hits even in list seven.

### Inner uncertainty alone

Give the policy every outer address before list one. Fix any legal choice of these addresses, even all equal. For $1\le s\le r\le m$ the following parameters work in (1),

$$
\rho_I=1-K/M-3K/N,\qquad
U_I=\frac3d\left(\frac{r\min(B,K)}m+\frac{sK}{r}+\frac K s\right). \tag{2}
$$

Here $r,s$ are free integers in the lower bound. Start with independent high inner words $x_a$ and action bits zero. Choose a uniform set $S$ of $r$ edits, then a uniform subset $T$ of $s$ of these, then a uniform mark $F$ in $T$. Independently for each edit draw successive uniform layer changes $x_a\to u_a\to v_a\to w_a$. Use the following real inputs and reference replies. The letters in this table are all **inner** words, with the edit subscript omitted.

| Edits | Real inner word | Reference 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| Outside $S$ | $x$ | real | real | real | real | real | real | real |
| $S$ outside $T$ | $u$ | anchor | blank $x$ | blank $u$ | real | real | real | real |
| $T$ except $F$ | $v$ | anchor | blank $x$ | blank $u$ | blank $u$ | blank $v$ | real | real |
| $F$ | $w$ | anchor | blank $x$ | blank $u$ | blank $u$ | blank $v$ | blank $v$ | real |

Anchor replies use $(x,0)$ in the given block. The real bit is fair on $F$, zero elsewhere. All auxiliary draws precede the seed. The table changes no outer address.

Require list one to miss all respective $x$ targets. Require all purchases through three to miss $u$ on $S$, through five to miss $v$ on $T$, and through seven to miss $w$ on $F$. Each requirement names targets separately per edit. The first fails with probability at most $K/M$. Each later requirement fails with probability at most $K/N$ **across the entire indicated set**, since the relevant layer draw is unused through buying the indicated list. This gives $\rho_I$ by a union bound.

On this event all anchor replies in one equal blank replies at $x$. Until each real row takes over, its real answers also have the blank form at its final word. To price the changes, count only active gated reads of changed coordinates, as follows.

| Inner change | Edits charged | Purchases charged | Why the expected charge is small |
|---|---|---|---|
| $x\to u$ | $S$ | 1–2 | Both purchases have the all-anchor law. |
| $u\to v$ | $T$ | 1–4 | Nothing distinguishes $T$ within $S$ before buying four. |
| $v\to w$ | $F$ | 1–6 | The mark is uniform in $T$ through buying six. |

For instance, on $F$ in the first two lists follow all three changes. In lists three and four start at $u$, and in five and six start at $v$. The last purchase can depend on the mark but still misses $w$ on the event. At that point the reference and real response laws coincide.

Drop the miss indicator for these nonnegative counts. Before each displayed purchase cutoff, the corresponding next word is still uniform on its layer conditional on the earlier words, and the indicated fraction of edits in the parent set is selected independently of those purchases. The fractions are $r/m,s/r,1/s$. The first two lists have expected length at most $\min(B,K)$ on the legal anchor input. Use $K$ for the other two prefixes. Multiplying each count by $3/d$ and the indicated fraction proves (2). The statements about uniformity precede conditioning on misses.

### A common outer error can hide many inner words

Now remove the free outer information. Let $l=\lfloor m/g\rfloor$. For $1\le r\le g$ we can also use

$$
\rho_G=1-K/n-K/M-2K/N,\qquad
U_G=\frac3d\left(\frac{r\min(B,K)}g+\frac{K}{rl}\right). \tag{3}
$$

Choose independent uniform anchor blocks $i_c$ per group $c$. Each edit $a$ has an independent sparse anchor inner word $2^{p_a}$ with $p_a$ uniform from $\lfloor d/2\rfloor$ through $d-1$, and anchor bit zero. Select a uniform set of $r$ groups. For each selected group draw one block $u_c$ uniformly three bits from $i_c$. **All** its members move to that block together. Let $R$ be the union of their edits, so $|R|\ge rl$. Draw independent high inner words $x_a$ on $R$. Select $F$ uniformly in $R$ and draw $z$ uniformly three bits from $x_F$. The real mixture has the following rows.

* Outside $R$, keep anchors.
* On $R$ use the changed block $u_c$ and inner word $x_a$, except use $z$ on $F$. Only $F$ has a fair bit. All other bits are zero.

These are legal rows even if blocks happen to coincide. Define *idle at block $i$* to give its outer fields but inactive gates and probe orientations, respecting complements. In contrast, blank at an inner word retains the active gates. Outside $R$ give real replies. On $R$ use

| Reference lists | All unmarked members | Mark |
|---|---|---|
| 1, 2 | anchor | anchor |
| 3 | idle at $i_c$ | idle at $i_c$ |
| 4 | idle at $u_c$ | idle at $u_c$ |
| 5 | blank at $x_a$ in $u_c$ | blank at $x_F$ in $u_c$ |
| 6 | real | blank at $x_F$ in $u_c$ |
| 7 | real | real |

Count a block touch by **any member** against its group. Gates and probes name their own block and outer fields get dummy block zero. Keep the following good paths.

1. List one misses every corresponding anchor block. Each purchase has a uniform block to miss, so failure costs at most $K/n$ even with common blocks.
2. Purchases through four miss $u_c$ on every selected group. Drawing one new block per group still costs only $K/N$ in total. Each occurrence belongs to one group and list four is committed before the first new block replies.
3. Purchases through five miss each edit's own $x_a$ on $R$. These are independent of those purchases conditional on the preceding block choices. Failure costs at most $K/M$.
4. Purchases through seven on $F$ miss $z$. Even if list six reveals which edit was marked, the seventh purchase does not use $z$ under the reference. Failure costs at most $K/N$.

The third requirement ensures the unmarked reference in five agrees with the real law. Up through four all real inputs on $R$ are idle at the changed blocks on good paths. The first three lists thus require the sparse anchor charge from [#227](../223-formal/README.md), now summed over selected groups. Here are the details.

* List one has no departure from idle at the anchor block on the first miss event. Conditional on that event, the seed, anchor blocks and first replies, all sparse positions remain uniform when list two is purchased. Each gated read can leave its inactive value for at most one position. The same holds for a probe because even on a miss the tag index is at least $2^{\lfloor d/2\rfloor}-1>d$. Thus each nonglobal read in two costs at most $2/d$ in expectation. List three is already idle.
* Every outer read in one through three changes with probability $3/d$ on selection of its group. The read types are disjoint. The joint purchases through three have the all-anchor law and group selection probability $r/g$. Keeping only the first miss for the departure count and dropping all misses for the outer count gives total expected charge at most $3r\min(B,K)/(gd)$. Reusing a read across members never multiplies the charge.

List four is common on good paths. In five and six the only remaining change is from blank at $x_F$ to blank at $z$ on the mark. Conditional on the group choices, $x$ words and purchases through six, $F$ is uniform among the **edits** of $R$ and $z$ is unused. Dropping the indicator again yields at most $3K/(d|R|)$. This proves (3). In particular dividing by the number of selected groups here would discard the main effect of the shared error.

### Uniformity and the price of sharing

Fix $C\ge1$ so that $B\le C d^2$ eventually. Put $c=\ln2/\ln7$ and $\eta=c/(12C)$. It suffices to consider $K\le md^2$ since larger caps already exceed both floors below. Then $K=O(d^3/\ln d)$, so both retained masses tend uniformly to one. Taking logs of (1) gives $U\ge(3c/4)d$ for all sufficiently large $d$ for either choice, uniformly over the integers in its range.

* In (2) take $r=\lfloor\eta m\rfloor$, $s=\lceil\sqrt r\rceil$. The early term is at most $cd/4$. Since $s/r+1/s\le3/\sqrt r$, we get $K\ge(c/18)d^2\sqrt r$. This holds for every partition, even with the outer addresses supplied.
* In (3) take $g\ge 2/\eta$ and $r=\lfloor\eta g\rfloor$. Again the early term is at most $cd/4$. Now $rl\ge(\eta g/2)(m/(2g))=\eta m/4$, so $K\ge(c\eta/24)md^2$.

For the matching uniform upper bound, ignoring all sharing is legal. Use the [six-list policy](../163-formal/README.md#how-far-can-pooling-still-help) with full retry capacity and empty seventh list. In brief, use $O(\ln d)$ copies per address bit for both addresses with error per bit at most $d^{-5}$, then $t$ copies per orientation to validate. Rejection probability per edit is at most $2d^{-4}+2e_t$, wrong agreement probability at most $e_t$. Budget fresh searches with $t$ copies per bit for both addresses and $t$ copies of one orientation for **every** rejection. Each costs $(2d+1)t$ with error at most $(2d+1)e_t$. No rejection goes unserved even if all fail at once. Thus $K=O(md^2)$ and $B=O(md\ln d)$ for all $g$.

This proves the table. For an oscillating sequence the same bounds apply along the corresponding subsequences. In particular $K=o(md^2)$ at the target rate is possible **if and only if $g$ stays bounded**. At fixed $g$, if $K=o(md^2)$ and $B=O(d^2)$, (3) with $r=1$ even gives $\liminf B/d^2\ge cg/3$ by using $U\ge(c-o(1))d$. The linear dependence on $g$ of the expected-cost constant in the accurate-outer construction therefore has a reason. We do not identify the sharp coefficient or transition for a prescribed numerical bill constant.

## Exact comparison at eight bits

With $d=8$ and $m=4$ we can integrate the common errors exactly. The [protocol](PROTOCOL.md) specifies all parameters and the tie rule. These small menus test how to spend the reserve. Their repetition choices differ from the asymptotic construction.

Both menus spend $8gh+40t$ in lists one through three. They buy $h$ copies per outer bit once per group, then $t$ copies per inner bit and per validation orientation on each edit. Agreeing majorities decide. Uniformly serve up to $a$ disagreements and guess fairly for the rest.

* **Keep** retains the shared estimate. For $s_1$ served edits repeat the inner search and validation at $p$ copies. Uniformly take up to $b$ of the new disagreements and guess for the rest. For each of these $s_2$ final attempts use $q$ copies per inner bit and $q$ copies of one uniform orientation. Extra cost is $10p s_1+9q s_2$, with peak $10pa+9qb$.
* **Refresh** makes a fresh outer estimate at $p$ copies per bit once per represented group, then reads each served inner word and one uniform orientation at $p$ copies. Extra cost is $8pJ+9p s_1$ for $J$ represented groups, with peak $8p\min(g,a)+9pa$.

The last uniform orientation returns a fair majority on a miss. Let $z_t=(1-e_t)^8$. Draw a correctness flag per group with success probability $z_h$. Conditional on flag $c\in\{0,1\}$, a validation at $t$ copies uses the earlier $D,W$ formulas with $v=cz_t$ and $e=e_t$. The conditional error for an edit, counting a guess on rejection, is $W+D/2$. Counts within each group are binomial **conditional** on its flag. Under a fixed input even equal outer addresses in different groups have independent flags from disjoint noise.

For rejection counts $r_i$ with sum $r$, the served set of size $s_1$ has the usual sampling-without-replacement law. The chance group $i$ is represented is $1-\binom{r-r_i}{s_1}/\binom{r}{s_1}$. On each served edit Refresh lowers the provisional error of one half by $z_p^2(1/2-e_p)$. Keep uses the same flag for its second validation and, on each final attempt, saves $cz_q(1/2-e_q)$ relative to guessing. These laws hold for all fixed rows. A separate calculation enumerates ordered disagreement masks and uniform subsets with vote probabilities built one flip at a time, checking both action bits and every winning peak.

**Separate** is the better new menu run with four independent estimates, valid under every promise. **Prior** is the [previous synchronized seven-list menu](../223-formal/README.md), **Walk** the [unrestricted pooled walk](../151-formal/README.md#exact-finite-checks) with lead two and validation count five. Both ignore sharing and have row-independent prices. The walk uses independent lead-two address votes and five copies per validation orientation. It pays for partial attempts and guesses on all unfinished edits. Values are worst expected bills rounded to six decimals.

| Groups | Cap | Keep | Refresh | Separate | Prior | Walk | Guess |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 504 | 325.918811 | 362.904305 | 528.465558 | 523.497240 | 304.374876 | 1024.000000 |
| 1 | 636 | 325.918811 | 356.343359 | 513.873011 | 505.649621 | 300.686654 | 1024.000000 |
| 1 | 764 | 325.918811 | 356.343359 | 511.711764 | 504.958814 | 300.391987 | 1024.000000 |
| 1 | 1660 | 325.918811 | 356.343359 | 511.314565 | 504.958814 | 300.364661 | 1024.000000 |
| 2 | 504 | 400.610406 | 426.678012 | 528.465558 | 523.497240 | 304.374876 | 1024.000000 |
| 2 | 636 | 398.788381 | 419.388011 | 513.873011 | 505.649621 | 300.686654 | 1024.000000 |
| 2 | 764 | 398.788381 | 416.481271 | 511.711764 | 504.958814 | 300.391987 | 1024.000000 |
| 2 | 1660 | 398.788381 | 416.481271 | 511.314565 | 504.958814 | 300.364661 | 1024.000000 |
| 3 | 504 | 458.943652 | 479.330390 | 528.465558 | 523.497240 | 304.374876 | 1024.000000 |
| 3 | 636 | 457.824622 | 469.410184 | 513.873011 | 505.649621 | 300.686654 | 1024.000000 |
| 3 | 764 | 457.824622 | 463.897918 | 511.711764 | 504.958814 | 300.391987 | 1024.000000 |
| 3 | 1660 | 457.824622 | 463.897918 | 511.314565 | 504.958814 | 300.364661 | 1024.000000 |
| 4 | 504 | 528.465558 | 544.843481 | 528.465558 | 523.497240 | 304.374876 | 1024.000000 |
| 4 | 636 | 513.873011 | 515.092468 | 513.873011 | 505.649621 | 300.686654 | 1024.000000 |
| 4 | 764 | 513.824622 | 511.711764 | 511.711764 | 504.958814 | 300.391987 | 1024.000000 |
| 4 | 1660 | 513.824622 | 511.314565 | 511.314565 | 504.958814 | 300.364661 | 1024.000000 |

All 32 new menu optima have unique tuples. For one group Keep chooses $(h,t,a,p,b,q)=(9,3,4,3,2,7)$ and ties across all caps. It beats Refresh whenever there is sharing in this table. With four singleton groups Refresh beats Keep at the two largest caps, and Prior beats both throughout that case. Separate coincides with the better new menu at four groups by definition. Walk wins every row. The [public arithmetic example](PROTOCOL.md#public-arithmetic-check) with two groups gives peak 403, expected reads 329.256906, mistakes 0.283505 and bill 474.411418. Both local computations agree. The separate public replication attempt returned no answer.

### Why leave a retry unused?

This is a **post hoc** explanation and refinement, separate from the frozen table. Keep the one-group winning parameters except vary the number $b$ of last attempts. A third fits even under cap 504. The bill nevertheless rises from 325.918811 to 326.188515. With four slots it reaches 326.788381 at peak 564.

All first disagreements get a second validation. Let $R$ count edits rejecting both times. Write $x,y$ for the double-rejection probabilities conditional on a correct or incorrect shared word, respectively. These are the products of the two corresponding $D$ values. Let $P_r(v)=\binom4r v^r(1-v)^{4-r}$. The conditional probability the outer word is correct given $R=r$ is

$$
u_r=\frac{z_9P_r(x)}{z_9P_r(x)+(1-z_9)P_r(y)}.
$$

A final attempt costs 63 and saves $512z_7(1/2-e_7)u_r$ in expected mistakes priced in bill units. The break-even probability is 0.261998. At $r=1,2,3,4$ the probabilities are 0.999139, 0.963646, 0.377218 and **0.013651**. The third attempt helps at three, but it also has to run at four under the fixed rule. At four it adds 59.717366 in conditional expected cost. For four independent outer estimates with the same repetitions the corresponding probability for a uniformly selected double rejection stays at 0.865403 regardless of the total. The evidence from other edits is what changes the decision.

A legal refinement uses only this count after list five. Skip all last attempts when all four reject twice. At two reserved slots this gives 324.719077 with peak 438. At three it gives **324.388914** with peak 501. Direct enumeration agrees with summing the conditional changes. This still loses to the unrestricted walk.

## Prior work and verification boundary

[Goyal and Saks, Theorem 1](https://www.cs.mcgill.ca/~navin/Papers/rounds.pdf#page=2) give a rounds versus queries bound for noisy parallel OR, including the obstruction to constant rounds with a linear number of queries. [Ben-David and Blais, Theorem 1](https://arxiv.org/pdf/2512.08268#page=4) bound randomized query cost for success on a product of Boolean tasks. Here sharing changes the legal joint inputs. We separately cap all paths and charge the expectation of individual errors. A direct multiplication of a one-edit query cost would miss both the shared purchase and the correlated loss of that purchase.

[Shared.lean](Shared.lean) adapts the [earlier purchase count](../223-formal/Fifth.lean). The outer count relabels each paid occurrence by its group, preserving length. The inner count relabels an active gate as a coordinate and a probe by its target, retaining the **edit** index. For $a$ possible marks, a common prefix, arbitrary mark-dependent last projections within the cap, $N$ distinct words per layer and the coordinate incidence bound, it proves

$$
aN\le aK+\sum_i |T_i|,\qquad
d\sum_i\sum_{w\in T_i}(A+\Delta_i(w))\le daNA+3KN.
$$

Here $T_i$ contains the missed words, $A$ is a common earlier charge and $\Delta_i$ counts changed active gates in the prefix. This applies to the final change in (2) with marks in $T$, and in (3) with marks in $R$ using lists five and six as the common prefix for the inner calculation. In (3) earlier purchases on the marked edit are outside the new block on the good event. The counting map supplies no new available column.

[Hidden.lean](Hidden.lean) proves that a high missed target gives blank replies, computes the exact blank distance and transfers likelihood along any list of intermediate inner words. `Grouped.chargeAction` prices both action bits on a fixed path split into intervals. In (2) take the mark's first two, next two, next two and final lists with successively shorter changes. In (3) use the inner intervals from five onward and factor out the bit-independent earlier weights. The factor two clears the fair-bit denominator. These statements do not require address estimates. Constructing the layers and reference distributions, verifying the event and independence hypotheses, combining outside weights, averaging, asymptotics and upper bounds are paper proofs.

Run the following from the repository root with writable scratch `TMPDIR`, Linux Lean 4.34.1 including `leanchecker`, GNU `sha256sum` and Python 3.10 or newer.

```sh
bash research/adaptive_growth/235-formal/verify.sh
```

[The verifier](verify.sh) checks the [current hashes](SHA256SUMS) and [released inputs](PREVIOUS.sha256), builds 16 modules with warnings fatal, replays them in the kernel and compares [55 axiom reports](axioms.txt). The ten new reports use only subsets of `propext`, `Classical.choice` and `Quot.sound`. It replays eight previous result files and compares [the new rational calculation](check.py) to [results.txt](results.txt). A sparse checkout needs the pinned base Git objects. Tested with Python 3.12.3.

The finite search optimizes only the stated families. The structural decision model assumes a known query menu, strong dependence, an exponential error penalty and free reuse. It establishes a constraint on buying evidence for given edits. It gives no training or field guarantee.
