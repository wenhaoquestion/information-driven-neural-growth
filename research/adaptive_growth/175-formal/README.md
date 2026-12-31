# What staggering six lists saves

[Issue #175](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/175) · [Frozen comparison](PROTOCOL.md) · [Allocation bound](Exposure.lean) · [Exact costs](results.txt)

**Both restrictions matter.** At $m=\lceil d/\ln d\rceil$ edits, the least deterministic read capacity for six lists per edit without a global barrier has order

$$
\boxed{\Theta(d^2\sqrt m)}=\Theta\left(d^{5/2}/\sqrt{\ln d}\right)
$$

for worst-row expected bill $O(md\ln d)$. Staggering saves a factor of order $\sqrt m$ over synchronized service. Feedback after every read saves a further factor of order $\sqrt m$. All logarithms are natural.

| Shared reserve at the same expected rate | Necessary and sufficient order |
|---|---:|
| Six lists for the whole pool [#165](../163-formal/README.md) | $md^2$ |
| Six lists per edit in arbitrary order | $d^2\sqrt m$ |
| Feedback after every read [#154](../151-formal/README.md) | $d^2$ |

A fixed order of edits suffices for the new upper bound. After a rejection the learner can increase confidence on edits it has yet to start. A synchronized learner has already bought the first three lists for all of them. For the lower bound we allow any interleaving and hide a randomly marked edit until its fourth local list has been priced. The amount spent on its first four lists can then be bounded without a common fourth purchase.

## Model

For integer $d\ge3$ let $n=2^d$. Nature fixes $m$ rows $(i_a,j_a,b_a)$ before the learner's private coins, with both addresses in $[0,n)$ and a bit $b_a$. Each read names one edit and one [original width-one column](../67-formal/PROTOCOL.md).

* An outer field reads one bit of $i_a$. An inner field gated to block $u$ reads one bit of $j_a$ if $i_a=u$ and zero otherwise. Global complements are available. Singleton checks duplicate fields.
* A probe names a block $u$, target $v$, tag $0\le t<2n$ and orientation $f$. It reads $b_a$ on the target pair and $f$ outside the block. Within the block on a miss it reads $f$ XOR bit $j_a-\mathbf 1_{\{j_a>v\}}$ of $t$, low bit first with zero padding. In particular, the tag-zero pair gives $(0,1)$ on every miss.

Enabling the specified residual unit changes a zero prediction to one and saves $y-1/2$ on binary label $y$ under half squared loss. In the original game all label pairs sum to one except the $2n$ matching probe pairs, each summing to $2b_a$. Total saving is $(2b_a-1)2n$. The correct action therefore keeps the unit off at zero and enables it at one.

A read costs one and flips independently with probability $1/8$, including repeats. Choose a whole list on one edit before any answers to it. Every completed list may guide the next choice of edit, length and contents. Allow joint randomness, arbitrary interleaving, stopping and up to six lists per edit. Decisions can wait for all outputs. Counting reads $Q$ and incorrect actions $H$, require

$$
Q\le K\ \text{on every row vector, seed and answer path},\qquad
B=\max_{\text{row vectors}}\mathbb E[Q+2nH].
$$

Memory, computation, the menu and unused capacity are free. For a lower bound we can make all purchased answers immediately available and pad unused local stages with empty lists. A learner can ignore answers until needed. No policy is required to recover either address. The [sequential expected lower bound](../151-formal/README.md#paid-reads-themselves-add-across-edits) applies to these rules too, since feedback at every read can simulate any committed local list.

## Staggered service with a deterministic reserve

Let $\alpha=\ln(4/\sqrt7)$, $s=\lceil\sqrt m\rceil$, and choose the least odd integers satisfying

$$
t\ge d\ln2/\alpha,\qquad
h_0\ge \frac{5\ln d}{2\alpha},\qquad
h_1\ge\frac{2\ln d+(d\ln2)/s}{\alpha}.
$$

Serve edits in index order. Start with $h=h_0$ and switch permanently to $h_1$ for **later** edits upon the first rejection. For each new edit buy three lists.

1. Read $h$ copies of every outer bit and take majorities.
2. Read $h$ copies of every inner bit gated to the estimated block and take majorities.
3. At the estimated pair buy $t$ copies of each tag-zero orientation. Take separate majorities and accept the common bit on agreement.

On disagreement buy a fresh recovery if available. Use $t$ copies per address bit in lists four and five, then return the majority of $t$ copies of the first tag-zero probe at the new pair in list six. Pay for this entire recovery even if it ends at the cap. Allow the first rejection and up to $s$ subsequent rejections a recovery each. On a further rejection keep all finished decisions and guess independently and fairly on the rejected edit and every remaining edit.

Each initial price is $P_i=2dh_i+2t$ for mode $i=0,1$. Each recovery costs $T=(2d+1)t$. The cap

$$
K=m\max(P_0,P_1)+(1+s)T
  =\left(\frac{4\ln 2}{\alpha}+o(1)\right)d^2\sqrt m \tag{1}
$$

holds on every path. Every started list finishes within the reserve. No edit needs a seventh list. The two leading contributions are raising the later address confidence on up to $m$ edits and fully recovering up to $s+1$ edits.

### Overflow, wrong acceptances and paid work

For odd $r$, the majority error $p_r$ satisfies $p_r\le\exp(-\alpha r)$. Indeed the flip count $Z$ has $\mathbb E 7^Z=(7/4)^r$, so apply Markov at $7^{r/2}$. Write $e=p_t\le1/n$, $v_i=(1-p_{h_i})^{2d}$ and $f=2e(1-e)$. The rejection probability $D_i$ and unconditional wrong-agreement probability $W_i$ in mode $i$ are

$$
D_i=v_i f+(1-v_i)(1-f),\qquad
W_i=v_i e^2+(1-v_i)e(1-e).
$$

Both addresses are right with probability $v_i$. On a hit one validation error rejects and two give a wrong agreement. On a miss each possible agreement needs one specific validation error. Hence $W_i\le e$, and for large $d$,

$$
D_0\le 2dp_{h_0}+2e\le3d^{-3/2},\qquad
D_1\le(3/d)\exp(-d\ln2/s).
$$

These probabilities hold for every fixed row vector conditional on the history before the edit starts. Each recovery uses fresh noise after selection, so its conditional error is at most $(2d+1)e$ by the first incorrect majority. The purchases themselves can be strongly dependent.

Let $A$ denote any initial-mode rejection. Then $\Pr(A)\le mD_0$. Given the switch history, the remaining tests use the same new mode on fresh edits with independent noise. Extend to $m$ tests by dummy draws if needed, for analysis only. Overflow implies at least $s$ later rejections even though the rule can pay for $s$. Thus

$$
\Pr(\text{overflow}\mid\text{switch history})
 \le \binom ms D_1^s
 \le (3m/d)^s\exp(-d\ln 2)\le 1/n
$$

eventually since $m/d\to0$. This charges simultaneous rejections even when all unfinished decisions are guesses.

For a simple expected bound, charge the first mode up to $mP_0$ and all additional reads up to $K$ on $A$. There can be at most $1+s$ recoveries, including any with a wrong decision. Consequently

$$
B\le mP_0 + mD_0 K + 2nme + 2n(1+s)(2d+1)e + mn\Pr(\text{overflow}).
$$

Here $mD_0\sqrt m=O((\ln d)^{-3/2})$, so the extra fees are $o(md\ln d)$ despite the large reserve. This proves $B\le(5/\alpha+o(1))md\ln d$.

One can reduce that coefficient to $4/\alpha$ with the same leading cap. Start at the least odd $h_0\ge 2\ln d/\alpha$, allow $a=\lceil\ln d\rceil$ initial recoveries and switch upon the $a$th rejection. This replaces $1+s$ by $a+s$ in (1), with $a=o(s)$. Initial rejection probability is at most $3/d$. Expected initial recovery fees are at most $3mT/d$. Switching has probability at most $(3m/d)^a$, smaller than every inverse power of $d$ by the same extension argument. Charge $K$ times this probability for the remaining fees. The earlier overflow bound and error accounting apply with the new recovery count.

## Lower bound for arbitrary interleaving

For $d\ge8$, write $N=\binom d3$. For any positive integer $s$ put

$$
g=1-K/n-K/N,\qquad U=\frac{3K}{d}\left(\frac1s+\frac{s}{m}\right).
$$

We will prove, whenever $g>0$,

$$
B\ge ng\,7^{-U/g}. \tag{2}
$$

There is no synchronized fourth list to average over. Instead, select edits independently and compare the purchases through each edit's own third or fourth stage. The hard cap controls those purchases even after some other edit has used all six lists.

### Real inputs and the reference experiment

Use auxiliary random draws independent of the learner and the flip streams. Index the streams by edit and local list. This gives the same answer law because choices precede each new list of independent flips. Independently on each edit $i$, draw a uniform block $x_i$ and an anchor inner address $z_i=2^{p_i}$ with $p_i$ uniform from $\lfloor d/2\rfloor$ through $d-1$. The anchor row is $(x_i,z_i,0)$. Draw a block $u_i$ uniformly at Hamming distance three from $x_i$, then a fresh uniform inner address $j_i$ and fair bit $b_i$. The alternative row is $(u_i,j_i,b_i)$.

Independently draw a uniform mark $F$ among all $m$ edits and bits $A_i$ independently equal to one with probability $1/s$. Set $S=\{i:A_i=1\}\cup\{F\}$. The **real input mixture** uses the alternative on $S$ and the anchor elsewhere. This is a distribution over fixed legal vectors chosen before private coins. No mark or membership bit is disclosed.

For analysis, an idle answer at $x_i$ uses that block's outer fields, inactive gates and each probe's orientation, respecting complements. The **marked reference** supplies the following noiseless answers, always followed by the usual independent flips. The list numbers are local to the edit.

| Local stage | Outside $S$ | Selected peer $i\ne F$ | Marked edit $F$ |
|---|---|---|---|
| 1, 2 | anchor | anchor | anchor |
| 3 | anchor | idle at $x_i$ | idle at $x_F$ |
| 4 | anchor | alternative | idle at $x_F$ |
| 5, 6 | anchor | alternative | alternative |

Also use an **unmarked reference** with just $\{i:A_i=1\}$ selected, every selected edit following the peer column. Each reference path satisfies the same cap because every binary reply string on a purchased list has positive probability on any fixed legal input. Neither reference is a claim about the true row distribution.

### The allocation bound that replaces the common barrier

Let $Q_{i,k}$ count purchases for edit $i$ through its $k$th list in a full marked reference run, including that list. Write $Q^0_{i,k}$ for the corresponding unmarked quantities. Pad every edit to six stages at zero cost. We claim

$$
\mathbb E_*\left[\sum_{i\in S\setminus\{F\}} Q_{i,3}+Q_{F,4}\right]
\le K/s+sK/m. \tag{3}
$$

**Peers.** Fix the mark, the seed, all row draws and independent flip streams indexed by edit and local stage. Hold the other selector bits fixed. Changing $A_i$ for a peer cannot affect the history up to and including the choice of its third list. Earlier local replies are anchor replies under either choice, so every intervening purchase on other edits is unchanged by induction. Even stopping before that list is the same. Thus $\mathbb E_*[A_i Q_{i,3}\mid F]=\mathbb E_*[Q_{i,3}\mid F]/s$. Summing over peers costs at most $K/s$. This step would generally fail for a fourth purchase.

**Mark.** With $F=i$, force $A_i$ to one in the unmarked experiment. The two runs coincide through the choice of the fourth list on $i$. Only the fourth replies on $i$ can first reveal the mark. Consequently

$$
\mathbb E_* Q_{F,4}
=\frac1m\sum_i\mathbb E[Q^0_{i,4}\mid A_i=1]
=\frac{s}{m}\mathbb E\sum_i A_i Q^0_{i,4}\le sK/m.
$$

All terms in the last sum use the **same** unmarked law. Conditioning separately and then adding $m$ pathwise caps would give no useful dilution. Together these arguments prove (3). They allow later local lists to depend on every previous answer in the pool.

[Posting.lean](Posting.lean) models the deterministic tree remaining after freezing the other draws. At each node its edit, local stage and price are fixed before the child can depend on the current selector and mark flags. The first two stages hide both, and stage three hides the mark. On a hypothetical unselected marked edit the reference can simply use anchor answers throughout. The cap still holds by full support. Any observed answers and their induced next choices for each flag combination can be compiled into that child. [Draw.lean](Draw.lean) sums independent selectors with integer weights one for true and $s-1$ for false. [Stagger.localBudget](Exposure.lean) proves (3) after multiplying by $sm s^m$. Its early sum also includes the marked edit if originally selected, a harmless overcount. It assumes a cap on every such tree path and distinct edit indices. The correspondence to the game uses the local order, the reference table and full support.

### Missed blocks and the price of changing answers

Cut the global transcript just after the marked edit's fifth list, even if other edits are at different stages. Assign each gate and probe to its named block and every global field to block zero, overcounting touches. A block can be touched only by a read for its own edit.

In this prefix take the changed parts to be the first **up to** three lists on each selected peer and the first four on the mark. All other reply factors are common between the marked reference and the real input on the same path. Require the following good event $G$.

1. Every first local list present in the prefix misses its own anchor block.
2. Every changed part misses its alternative block. The marked fifth list also misses its alternative block.

The probability of violating the first condition is at most $K/n$. Before the first local list an edit has supplied no information about its block. For the second condition each selected peer's alternative block is still uniform on its $N$ candidates through the choice of its third list. The mark's alternative stays uniform through the choice of its fifth. These statements hold fixing the anchor blocks and other auxiliary variables except the alternative being tested. To see the bound, charge each eligible list at most its length divided by $N$ in probability. Whether the list is reached before the cut is decided before its answers. Alternatively, overcount with every selected peer through three and the mark through five in the full reference run. These disjoint purchases total at most $K$. Thus $\pi=\Pr_*(G)\ge g$. No conditioning on the full set of realized lists is used.

For each changed part count the noiseless differences to idle at $x_i$ and add the number of outer reads on positions where $x_i$ and $u_i$ differ, counting repeats. Let $X$ be the sum. On $G$ this bounds the number of changed answers because the real replies on these parts are idle at $u_i$. We have

$$
\mathbb E_*[\mathbf 1_G X]\le U. \tag{4}
$$

For the differences to idle, the first local list contributes zero on $G$, and later reference lists in the changed part are idle from stage three on. To bound the second list, retain only the **own** first miss and drop the remaining restrictions. On that miss $p_i$ is still uniform when the second list is committed. Even interposed replies on other edits cannot depend on it, since the first miss made every first answer independent of $p_i$. A gate can differ from idle at at most one position. A probe also differs at at most one. On any off-target anchor, $z_i-1\ge d+1$ for $d\ge8$, beyond the bits in the tag by the [released tag bound](../91-formal/Geometry.lean). The contribution is at most $2/d$ per nonglobal occurrence in list two.

For outer reads drop the good-event restriction. Each chosen position changes on $\binom{d-1}2=3N/d$ of the alternatives. The relevant purchases precede the first possible dependence on the alternative block. Thus they cost at most $3/d$ per occurrence in expectation. These two charges use disjoint read types. Overcount with the full-run purchases in (3) to obtain (4). In particular, the price argument never assumes that all first local lists were chosen before any replies in the pool.

### The final decision can use every outside answer

Fix auxiliary choices and the seed. Compare prefix probabilities $w_*$ and $w$ in the marked reference and real input experiments on each good path. The same replies force the same ordered lists, stopping choices and cut. A changed channel input can reduce likelihood by a factor at most seven. Therefore

$$
w_*\le 7^X w.
$$

The product is over channel factors on one path. A peer that has already finished may have answered lists four through six truthfully under both laws. Those factors cancel even if they dictated where the next list went.

On $G$, the marked inner address and bit remain uniform and fair at the cut. For fixed answers the event imposes no test on either variable and every marked purchase so far misses its alternative block. Now draw all remaining outside noise in advance, independently of those hidden values. Simulate the policy until the marked sixth list is fixed. Given its replies, simulate the rest of the policy with those same outside streams. The final marked action is thus an arbitrary function of the marked sixth replies. This reasoning permits later outside purchases to depend on those replies. Conditioning on the resulting outside answers in advance could instead leak information.

If that last local list has length $l$ and probes $v$ distinct inner targets in the marked block, then at the remaining $n-v$ targets its replies have the same law for both bits. Its fees plus expected marked regret are at least $l+n(1-v/n)\ge n$. Empty lists and decisions that skip decoding are covered.

The [joint transfer from #165](../163-formal/Joint.lean) applies to the changed parts, including peers with fewer than three lists. The marked fifth factor is common and independent of the marked inner address and bit. [Synchronized.sixLists](../163-formal/Cuts.lean) sums the resulting terminal charge over good paths. The theorem needs a finite collection of weighted parts and one final list per term. It imposes no synchronization between parts. In detail, for each integer $h\ge0$ the [integer likelihood inequality](../139-formal/Charge.lean) gives

$$
(7+6h)w_*\le 7^{h+1}w+6Xw_*.
$$

Multiply by $n$, charge only the marked terminal contribution on the real side, then sum and average. The marked decision is one of the required outputs and the real mixture is legal, so by (4)

$$
(7+6h)n\pi\le 7^{h+1}B+6nU.
$$

For fixed seed the sums can clear finite denominators, including those of the outside streams needed after the cut. The cap bounds the number of flips required. Average the inequality over the original seed distribution afterwards. Taking $h=\lfloor U/\pi\rfloor$ gives $B\ge n\pi\,7^{-U/\pi}$ by convex interpolation at consecutive integers. Replacing $\pi$ by $g$ weakens this bound and proves (2).

### Separation

Take $s=\lceil\sqrt m\rceil$. On any subsequence with bounded $K/(d^2\sqrt m)$ we have $K=o(N)$, so $g=1-o(1)$. If $B=O(md\ln d)$, taking logs of (2) forces $U\ge(\ln2/\ln7-o(1))d$. Since $1/s+s/m=(2+o(1))/\sqrt m$,

$$
\liminf\frac{K}{d^2\sqrt m}\ge \frac{\ln2}{6\ln7}.
$$

Together with (1) this fixes the order. The coefficients remain far apart. In particular at $K=O(d^2)$ the exponent loss in (2) is $o(d)$ and the bill is at least $2^{d-o(d)}$ on some fixed row vector.

## Finite check at the earlier matched caps

The [frozen menus](PROTOCOL.md) test whether the ability to change later initial sizes is valuable at two short depths. Both sides may spend nothing and guess on any edit. Otherwise the three initial lists use the same odd size $h\le R=2d+1$ for each address bit **and** each validation orientation. Their price is $P(h)=(2d+2)h$. A retry uses odd $t\le R$ per field and $R$ copies of the first probe, with price $c(t)=2dt+R$. Zero retry size means a fair guess with $c(0)=0$.

Write $D_h,W_h$ for the earlier test probabilities with $e=p_h$. For $t>0$ put

$$
E_t=p_R+(1-2p_R)\left[1-(1-p_t)^{2d}\right],\qquad E_0=1/2.
$$

On bit one, a missed retry target gives error $1-p_R$. On bit zero even a miss has error $p_R$. The first-stage rejection and wrong-agreement probabilities are row independent. Since only the rejection pattern and read balance guide allocation in these menus, every retry's worst case is attained on the single vector with all bits one. Initial wrong acceptances are priced unconditionally.

### Two optimizations

Let $V(l,k)$ be the index-order value for $l$ remaining edits and balance $k$, with $V(0,k)=0$. Immediate guessing on one edit costs $n+V(l-1,k)$. For each positive $h$ with $u=k-P(h)\ge0$, minimize

$$
P(h)+2nW_h+(1-D_h)V(l-1,u)
 +D_h\min_{t:\ c(t)\le u}\{c(t)+2nE_t+V(l-1,u-c(t))\}.
$$

The inner choice follows the rejection and pays the opportunity cost for all later edits. The dynamic program keeps all tied choices and uses the lexicographically first for path reconstruction.

For synchronized service enumerate all feasible sorted initial size vectors, including unequal and zero entries. Symmetry makes permutations equivalent. Charge initial guesses, fees and wrong agreements, then compute the rejection-count law by convolving the separate Bernoulli probabilities for the positive entries. Given any rejection pattern, every unresolved edit has the same retry options and the same worst error function. Thus it suffices to minimize the sum of $c(t)+2nE_t$ over feasible multisets of the observed count. This also gives the restricted control with initial size fixed at three for depth four and seven for depth eight, as in [#165](../163-formal/README.md#exact-comparisons-at-short-addresses).

### Worst expected bills

The walk is the [unrestricted pooled control](../151-formal/README.md#exact-finite-checks) with lead and validation count $(1,1)$ at four and $(2,5)$ at eight. It counts agreement on the last read, pays for partial attempts and guesses for every unfinished edit. The table rounds to six decimals.

| Depth | Cap | Index order | Synchronized | Earlier fixed initial size | Walk | Guess |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 90 | **48** | **48** | 107.123641 | 86.800413 | **48** |
| 4 | 141 | **48** | **48** | 107.123641 | 90.254523 | **48** |
| 4 | 189 | **48** | **48** | 107.123641 | 90.740692 | **48** |
| 4 | 333 | **48** | **48** | 107.123641 | 90.788250 | **48** |
| 8 | 504 | 566.145766 | 566.145766 | 613.132053 | **304.374876** | 1024 |
| 8 | 636 | 546.302462 | 546.302462 | 585.041582 | **300.686654** | 1024 |
| 8 | 764 | 542.535940 | 542.535940 | 580.539750 | **300.391987** | 1024 |
| 8 | 1660 | 542.252893 | 542.252893 | 580.193612 | **300.364661** | 1024 |

**Both optimized menus tie exactly at all eight caps.** At four, both guess immediately on all three edits. At eight, both choose five initial copies on each of four edits. They retry at size seven on up to one, two, three and four rejections at the respective caps, guessing on any excess. For example, at 504 the staggered rule uses at most 489 reads. Mean fees are 447.149075 and the probability of at least one forced guess is 0.253800. At 764 those figures are 747, 486.103766 and 0.003620. The ability to raise later confidence is unused by these finite optima. No global finite optimum follows. Vote margins, other probes, different scheduling and other size choices could matter.

For an explicit exercise of staggered confidence the [public calculation](PROTOCOL.md#public-calculation-for-independent-checking) starts at size three and moves to five after the first rejection at depth four. At cap 189 reserve 50 reads per later edit on rejection, then buy the largest affordable retry from three, one and zero. Three successive rejections spend $30+33+50+17+50=180$ reads and force a final guess. Only that path forces a guess, with probability $D_3D_5^2=0.006967$ to six decimals. The expected fees are 133.247923 and the worst bill is 143.153760. An independent calculation agreed on all three values to six decimals. This switch loses to immediate guessing here.

[check.py](check.py) reconstructs the index-order policies from raw majority probabilities, enumerating all ordered initial outcomes and every bit vector and charging each reached retry. It also checks the synchronized winners by ordered rejection sets and reproduces the earlier initial-size controls. [results.txt](results.txt) records exact fractions, ties, reachable actions, expected guesses, acceptance and retry errors, and peak prices.

## What carries over

[Drucker, Section 1.3](https://arxiv.org/pdf/1005.0644#page=7) tracks progress separately on multiple query instances even when a rule allocates effort adaptively. [Jin, Zhang and Zhou, Theorem 3.1](https://arxiv.org/pdf/2501.17370#page=5) give instance-sensitive batch and sample guarantees for best-arm identification. Here feedback is limited separately for each edit, the cap must hold on every path and each wrong output incurs its own loss.

The synchronized proof's sparse anchors, block alternatives, channel likelihood comparison and last-list price all survive. Its cheap common prefix and common fourth purchase need replacing. Early rejections can drive later edits' initial costs up on the reference paths. Inequality (3) controls the affected purchases directly by the hard cap. This also explains the construction's advantage. The same measurement menu and eventual structural actions can require very different reserves depending on when the learner can redirect measurements. This is a result about evidence acquisition for specified edits. It establishes no training or field improvement and attaches no time price to delaying other edits.

## Reproduction and proof boundary

Use Linux, Lean 4.34.1 with `leanchecker`, Python 3.10 or later, GNU `sha256sum` and a writable scratch `TMPDIR`. From the repository root run

```sh
bash research/adaptive_growth/175-formal/verify.sh
```

[verify.sh](verify.sh) checks the [manifest](SHA256SUMS) and [earlier inputs](PREVIOUS.sha256), builds in a fresh directory with warnings fatal, replays each module in the kernel and compares [axiom reports](axioms.txt) and seven result files byte for byte. The Linux run with Python 3.12.3 passed all 15 module replays and 51 reports, including 12 new reports. No proof placeholders were used.

* [Posting.lean](Posting.lean) proves the two invariances at commitment and charges the local prefixes against total fees. [Draw.lean](Draw.lean) proves the selector conditioning identity. [Exposure.lean](Exposure.lean) combines them for any adaptive tree with the stated information and cap constraints. `Stagger.localBudget` uses `propext` and `Quot.sound`. The reused `Synchronized.sixLists` also uses `Classical.choice`.
* Mapping the noise model into the tree, identifying the likelihood factors, averaging over auxiliary draws, the layer and anchor arguments, the asymptotic bounds and the constructive overflow calculation are paper arguments. The small-instance computations are exact synthetic checks outside Lean.
