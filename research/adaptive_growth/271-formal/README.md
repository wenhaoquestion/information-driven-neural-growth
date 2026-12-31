# How much capacity do seven lists need on ordinary runs?

[Issue #271](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/271) · [Frozen comparison](PROTOCOL.md) · [Truncation](Truncate.lean) · [Contact accounting](Contacts.lean) · [Exact prices](results.txt)

**A quadratic budget suffices even if the probability of exceeding it must be at most $\exp(-\sqrt d)$ on every input.** At $2^{-d}$ the full hard reserve is necessary. Giving away the exceptional cell changes none of the four orders.

Let $d\ge3$, $n=2^d$ and $m=\lceil d/\ln d\rceil$. The table gives the least order of the announced budget $K$ under the same maximum expected bill $O(md\ln d)=O(d^2)$ in every column.

| Overrun limit | Both indices hidden | Both indices given |
|---|---:|---:|
| $d^{-3}$ | $\Theta(d^2)$ | $\Theta(d^2)$ |
| $\exp(-\sqrt d)$ | $\Theta(d^2)$ | $\Theta(d^2)$ |
| $2^{-d}$ | $\Theta(d^2\sqrt m)$ | $\Theta(d^2\sqrt m)$ |
| Hard cap | $\Theta(d^2\sqrt m)$ | $\Theta(d^2\sqrt m)$ |

The middle tail leaves room to finish a costly search on rare failures. The difficulty is that the **first** rejection of a row can be much more likely than this tail allows. We use a cheaper second attempt on all rejected rows, including an outer search that overlaps the inner retry. If the outer check fails, the learner can still resolve a missing coordinate with only two lists left. Every read in that recovery is charged.

## Decision and channel

Nature fixes the following before private coins. The outer words of the $m$ rows are copies of a common $d$-bit word except for **exactly one flipped cell**. Each row has its own arbitrary $d$-bit inner word and action bit. In the disclosure comparison give just the flipped row and coordinate, keeping the common word unknown. All-equal outer tables are excluded from both guarantees.

Use the [original column menu](../67-formal/PROTOCOL.md). On one row with outer and inner addresses $i,j\in[0,n)$ and action bit $b$ a read can buy

* a bit of $i$, a bit of $j$ gated by $i=u$ for a chosen $u$ (zero elsewhere), or a global complement of either field,
* a probe with pair $(u,v)$, tag in $[0,2n)$ and orientation $f\in\{0,1\}$. It returns $b$ at the pair and $f$ outside the block. On a wrong target within the block, XOR $f$ with bit $j-\mathbf 1_{\{j>v\}}$ of the tag, low bit first with zero padding.

Every purchase costs one and flips independently with probability $1/8$, even on repeats. Commit each entire list across all rows before receiving its answers. Permit joint randomness, evidence reuse, adaptive allocations from completed lists, empty lists and early stopping. The learner has at most seven lists on **every** path. It must return an action per row. Computation and unused capacity are free.

For each binary label $y$, enabling the proposed residual unit changes prediction zero to one and saves $y-1/2$ under half squared loss. Only the $2n$ matched probe pairs fail to cancel, each contributing $2b-1$. Thus enable iff $b=1$ and price each mistake at $2n$. With $Q$ reads and $H$ mistakes the requirements are

$$
\Pr_x(Q>K)\le\delta\quad\text{for every legal input }x,\qquad
B=\max_x\mathbb E_x[Q+2nH]=O(md\ln d).
$$

This includes reads beyond $K$ and all mistakes on those paths. A hard cap additionally binds every seed and reply path. We price evidence for specified structural edits, leaving training and the choice of edits outside the model.

## What stopping at the budget would cost

Construct a different policy for analysis. Follow the original until just before it would commit a list costing more than the remaining budget. At that point stop, discarding the proposed list, and use one independent fair coin for all actions. There is no extra feedback step. Fix the seed and couple by identical reply tapes. If $Q\le K$, including equality, nothing changes. Otherwise the clipped policy spends at most $K<Q$ and has $m/2$ expected mistakes over the extra coin. Its worst bill satisfies

$$
B_{\rm clip}\le B+nm\delta. \tag{1}
$$

[Ordinary.coupled and Ordinary.transfer](Truncate.lean) prove these statements pathwise before averaging over the original randomness. The two coin values have exactly $m$ mistakes in sum on an overrun, regardless of the true action vector.

At $\delta=1/n$ the addition is at most $m$. The clipped policy now satisfies the hard-cap hypotheses of [#263](../259-formal/README.md#a-legal-lower-bound-for-all-three-settings). That lower bound fixes **any legal** outer table, even supplies it for free, and changes only inner words. It therefore applies with either disclosure here. Its first expected prefix is charged under a legal anchor. All other auxiliary prefixes only use the hard cap. The result is $K=\Omega(d^2\sqrt m)$. The [hidden hard-cap policy](../259-formal/README.md#certify-one-cell-or-recover-from-scratch) supplies the matching upper bound also when both indices are given. This settles the last two rows of the table.

For the other tails the allowance in (1) is exponentially large. What remains small is $B_{\rm clip}/(nm)$. This is sufficient for the next bound.

## Why a subquadratic ordinary budget fails

Even supply the whole outer table for free. Fix it legally, for example all zeros except the first cell. Draw all inner words independently and uniformly from the upper half of the range, and the bits independently fair. Let $k=d-1$ be the number of free inner bits. For large $d$, $j\ge 2^{d-1}\ge d+2$, so any missed probe on these inputs returns its orientation whatever the tag. This is the high-word restriction from [the single-row contact argument](../115-formal/README.md#two-necessary-contacts).

Run the clipped policy. A contact means buying a probe at the true pair on its own row. Let $U$ count rows without contact. Couple both action bits of a given row with all other randomness fixed. Until contact the replies coincide, hence either both runs miss or neither does. On a miss, the same decision errs in one of the two runs. Summing gives $n\mathbb E U\le B_{\rm clip}$.

Let $V$ count rows with contact that receive **at most** $z$ purchases in total. Every other contacted row consumes at least $z+1$ distinct purchase occurrences. Thus even with shared coins and joint allocations,

$$
m(z+1)\le K+(z+1)(U+V). \tag{2}
$$

[Ordinary.contacts](Contacts.lean) checks this inequality on the actual projected lists. Repeats count separately. A field read naming the right block does not by itself contact the action bit.

### Bounding a cheap contact

Fix one row. In an auxiliary experiment replace only its probes by their orientations, leaving the same fresh noise. Couple using the same flips. Through **choosing** its first correct pair everything is identical. Consequently a cheap real contact implies a proposal of the true inner word in the auxiliary experiment with at most $z$ earlier informative purchases. Enumerate up to $K$ purchases in global order, expanding committed lists in a fixed order. The learner may ignore replies until the list ends.

Condition on the seed and other rows' inputs. Along an auxiliary prefix the only noiseless responses depending on the free bits are individual active gated fields on the chosen row, possibly complemented. Even choices on other rows are fixed by that prefix. The likelihood factors over free bits with all remaining factors common. Do **not** condition this posterior on previous misses. At any candidate word in the upper half, write $r_a,w_a$ for earlier informative votes agreeing and disagreeing with its bit $a$, undoing complements. Its posterior mass is

$$
\prod_{a=1}^k(1+7^{w_a-r_a})^{-1}.
$$

Use $z=\lfloor k\log_7(k)/2\rfloor$. On the prefixes of interest $\sum_a(r_a-w_a)\le z$. Convexity of $\ln(1+7^{-u})$ bounds the product by $(1+k^{-1/2})^{-k}\le k^{-5}$ eventually. A lower-half candidate has zero mass. This is also covered by the [integer evidence bound](../115-formal/README.md#how-many-early-proposals-can-hit) with its larger eventual threshold. Sum over all $K$ opportunities in the auxiliary tree, then over rows. This proves $\mathbb E V\le mK/k^5$ under the real prior. No tail probability on a modified input law was used.

Combining (1) and (2),

$$
1\le \frac{K}{m(z+1)}+\frac{B}{nm}+\delta+\frac{K}{k^5}. \tag{3}
$$

It suffices to consider $K\le d^2$. All terms after the first are then $o(1)$ for the stated tails. Thus $K=\Omega(md\ln d)=\Omega(d^2)$ even for decisions made without identifying the exceptional cell.

## A quadratic budget at the middle tail

Write $e_a$ for the error of a majority of $a$ odd copies and $\alpha=\ln(4/\sqrt7)$. For the flip count $F$, $\mathbb E[7^F]=(7/4)^a$. Markov gives $e_a\le\exp(-\alpha a)$. Round each of these thresholds up to the least odd integer meeting it,

$$
h\ge 32\ln d/\alpha,\qquad
p\ge 4\sqrt d/\alpha,\qquad
t\ge(d\ln2+5\ln d)/\alpha.
$$

In particular $e=e_t\le1/(nd^5)$. Use fresh votes throughout. Validate a proposed pair by buying $t$ copies of each tag-zero orientation, accepting the common majority if the two majorities agree. At a hit both noiseless probes return $b$. At every miss they return $(0,1)$. With $a$ repeats per inner bit at the correct gate, put $v=(1-e_a)^d$ and $f=2e(1-e)$. Then rejection and wrong agreement have probabilities

$$
D_a=vf+(1-v)(1-f)\le de_a+2e,\qquad
W_a=ve^2+(1-v)e(1-e)\le e.
$$

On a wrong gate set $v=0$. In particular, a wrong gate can be accepted with probability $f\le 2e$.

### Schedule when both indices are hidden

1. Buy $h$ copies per outer cell. In each column take the majority of the $m$ cell estimates, breaking ties fairly. Call the resulting common word $A$.
2. On every row buy $h$ copies per inner bit at **the same gate** $A$. Deliberately leave the exception unresolved.
3. Validate all pairs. Let $R$ be the set of rejections.
4. On **every** row of $R$ buy $p$ copies of every outer bit and $p$ copies of every inner bit at $A$, simultaneously.
5. Validate the new inner estimates at $A$ on $R$. Call the new rejections $Z$. In this same list, if exactly one outer cell in the list-four estimates differed from $A$, buy $t$ copies of that cell. Confirm if its fresh majority disagrees with $A$. Otherwise, including no proposal, take the unconfirmed branch. The check is chosen before the new validation replies.
6. Serve all of $Z$. On confirmation assign $A$ with just the proposed flip and buy $t$ copies per inner bit at each assigned gate. Without confirmation buy $t$ copies of each outer bit and also $t$ copies of every inner bit in **each of the $d+1$ blocks** consisting of $A$ and its one-bit neighbors, all in this list. Use the inner estimate in the block chosen by the new outer vote. If that vote falls outside the menu use the pair from $A$.
7. Take $t$ copies of the tag-zero, orientation-zero probe at each selected pair and return its majority. Earlier agreements remain final.

Write $r=|R|$, $z'=|Z|$, let $I$ indicate that the check was bought, and let $J$ indicate lack of confirmation. The exact charge, allowing empty lists, is

$$
Q=Q_0+r(2dp+2t)+It+z'(d+1)t+Jz'(d^2+d)t,\qquad
Q_0=2mdh+2mt.
$$

In particular the unconfirmed branch pays the extra outer fields and every extra gate, even on a row for which the original gate was right. No threshold drops an unresolved action.

### Capacity and full bill

Take $s=\lceil\sqrt d\rceil$ and announce

$$
K=Q_0+(s+1)(2dp+2t)+t+(d+1)t=O(d^2).
$$

The pooled word fails with probability at most $\beta=d\,2^m e_h^{m/6}$. Indeed, at most one row per column can oppose the true common bit without an error. A lost majority needs at least $m/2-1\ge m/6$ independent errors in a column. Thus $\beta\le d\,2^m\exp(-(16/3)m\ln d)$, using $m\ln d\ge d$ and $m=o(d)$.

Condition only on the first list and ties giving the right $A$. On this event the exception is outside the shared block. The following bounds hold on every fixed legal input.

* For $r>s+1$ there must be at least $s$ ordinary first rejections. Each has probability at most $D_h\le d^{-31}+2e$ and they are independent. The probability is at most $(mD_h)^s$ by counting subsets.
* For $z'>1$ at least one ordinary row rejected again. Conditional on the first rejections, the fresh retry on any such row has probability $D_p\le d\exp(-4\sqrt d)+2e$ of rejection. The union bound is $mD_p$.
* If the exception rejected in three and all list-four outer estimates are correct, there is a unique proposal, precisely the exceptional cell. It passes unless the fresh vote fails. Therefore lack of confirmation costs probability at most $2e+md e_p+e$. This also covers the case in which no row rejects.

Off these events $Q\le K$. Consequently

$$
\Pr_x(Q>K)\le\beta+(mD_h)^s+mD_p+md e_p+3e
=o(\exp(-\sqrt d)).
$$

This meets both looser tail limits eventually. For the finitely many smaller $d$ one can announce the actual maximum, changing only the constant. Even with all failures together $Q\le Q_0+m(2dp+2t)+t+m(d+1)^2t=O(md^3)$. Thus **the reads on overrun paths contribute $o(1)$** by multiplying the maximum by the tail bound.

That same reasoning would be insufficient for the exponentially priced mistakes. Charge $2nm(\beta+e)$ for a bad common estimate or an incorrect fresh verification vote. With a correct common word and accurate verification, confirmation identifies the unique exception even if individual preliminary estimates were wrong. Without confirmation the true gate is in the speculative menu on every row. Thus the remaining final error per served row is at most $(2d+1)e$ by bounding the first failed majority in the outer, correct inner and final probe searches. Each earlier validation has unconditional wrong agreement probability at most $e$ given the proposed pair and history. Summing, without conditioning the validation errors on passing the check,

$$
2n\mathbb E_x H\le 2nm\big(\beta+e+2e+(2d+1)e\big)=o(1).
$$

This proves the required expected bill. The construction uses a larger maximum than the optimum hard cap. It does not assert a simultaneous optimum for both the quantile and the peak.

### Disclosure and a simpler restart control

With both indices given, undo the flip on the outer votes before pooling and restore it in the assignments. Use these gates throughout. Skip the list-four outer reads, the check and the menu of neighbors. The pooled failure bound still holds. All rows now obey the ordinary-row rejection bounds, and the same budget suffices.

For comparison, the [full restart](../223-formal/README.md#matching-service-and-exhaustion) can ignore sharing. Buy $h$ copies per outer bit and then per inner bit at the estimated block. Validate, then give **every** rejection its own fresh three-list search with $t$ copies per outer bit, inner bit and final probe. It spends $Q_0+R'(2d+1)t$ for $R'$ rejections. The validation and final error bounds give $B=O(d^2)$. Rejections are independent with common probability $D$ satisfying, eventually,

$$
\tfrac12\,8^{-h}\le D\le 2d e_h+2e.
$$

Flipping every copy of one fixed outer bit forces a wrong gate, followed by rejection with probability at least $1/2$. Thus $D=\exp(-\Theta(\ln d))$. For $1\le j\le m$, $D^j\le\Pr(R'\ge j)\le(mD)^j$. This already achieves a quadratic budget at $d^{-3}$ with no retries in the budget. At $\exp(-\sqrt d)$ its required rejection allowance is $\Theta(\sqrt d/\ln d)$, by testing sufficiently small and large constant multiples in these two bounds. Its budget there is $\Theta(d^2\sqrt d/\ln d)$. Spending the full price on each first rejection loses an unbounded factor even though the expected rate is right.

## Finite budgets and negative results

The [frozen eight-bit comparison](PROTOCOL.md#finite-test) prices policies separately from the asymptotic construction. Take $m=4$, $n=256$. Fit **one** tuple for each disclosure, expected bill ceiling and tail. First minimize $K$, then the bill among minimizers. No mixture over tuples is optimized. Immediate fair guessing costs 1024 and never fits.

* Hidden uses all [#263 Unique and Uniform schedules](../259-formal/PROTOCOL.md#finite-comparison) with and without a check. Each pays $32h$ to estimate the outer table. A proposal triggers $96+r$ reads for simultaneous inner estimates and a check, including $r=0$ for automatic confirmation. Failed checks still pay that fee. No proposal skips list two.
* Given both indices, allow every hidden schedule and also pool all $4h$ raw votes per column after undoing the known flip. Restore that flip for the assigned gates. With fair ties the probability that every assigned gate is right is $(1-e_{4h-1})^8$. Otherwise every gate is wrong. Pay $32h+96$ through two and continue on the confirmed schedule.

In this finite section use $(h,r,p,a,b)$ for initial copies, check copies, fallback copies and the two slot counts. Conditional on the number of correct gates, a row with a correct gate has independent inner bit errors and one with a wrong gate always misses. On confirmation, let $R,Z$ count first and second rejections with three copies per field and validation orientation. The remaining fee is $24+30R+45\min(Z,b)$. On fallback the first inner and validation votes have $p$ copies and the fee after two is $40p+85\min(R,a)$. A paid final search uses five copies per field and five copies of one uniformly chosen final orientation. On a miss this gives a fair action. Unserved disagreements are guessed fairly. The distributions are invariant to row and coordinate permutations, common bit flips and the arbitrary inner words and action bits. The [released outer counts](../259-formal/README.md#how-to-reproduce-the-count) thus suffice for worst-input pricing.

### Minimum budget and number of ties

Each entry gives **budget (number of minimizing tuples)** before breaking the tie on bill. All 24 comparisons have a unique final choice. There are 3,001 hidden options including guessing and 25 additional pooled plans. At eight bits $1/512$ is stricter than $1/256$, reversing their eventual ordering.

| Information | Bill ceiling | Feasible | $1/512$ | $\exp(-\sqrt8)$ | $1/256$ | Hard |
|---|---:|---:|---:|---:|---:|---:|
| Hidden | 480 | 21 | 615 (2) | 530 (5) | 615 (2) | 615 (2) |
| Hidden | 500 | 253 | 530 (4) | 524 (6) | 530 (4) | 530 (2) |
| Hidden | 525 | 825 | 445 (1) | 415 (5) | 445 (4) | 445 (1) |
| Given | 480 | 35 | 336 (1) | 306 (1) | 336 (1) | 336 (1) |
| Given | 500 | 267 | 336 (1) | 306 (1) | 336 (1) | 336 (1) |
| Given | 525 | 842 | 336 (1) | 306 (1) | 336 (1) | 336 (1) |

The table below collapses identical winners at the same budget. **Tight** combines $1/512$ and $1/256$. **Root** denotes $\exp(-\sqrt8)$. Given uses the same pooled plan at all three bill limits. The overrun probability is $P=\Pr(Q>K)$, excess is $\mathbb E[(Q-K)_+]$, and allowance is the extra $nmP$ in (1) if we chose to cut the policy off. Values are rounded to six places after exact comparisons.

| Information and ceiling | Tail | K | Peak | Bill | Mean reads | P | Excess | Allowance |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Hidden 480 | Tight, hard | 615 | 615 | 479.846296 | 399.162644 | 0 | 0 | 0 |
| Hidden 480 | Root | 530 | 700 | 478.906358 | 399.914533 | 0.048103 | 4.769410 | 49.257865 |
| Hidden 500 | Tight | 530 | 580 | 484.855802 | 395.155365 | 0.000959 | 0.010242 | 0.981937 |
| Hidden 500 | Root | 524 | 684 | 497.986378 | 422.862019 | 0.055707 | 4.691550 | 57.044003 |
| Hidden 500 | Hard | 530 | 530 | 485.381747 | 394.993024 | 0 | 0 | 0 |
| Hidden 525 | Tight, hard | 445 | 445 | 509.018726 | 379.271490 | 0 | 0 | 0 |
| Hidden 525 | Root | 415 | 700 | 524.629965 | 351.068562 | 0.037840 | 1.486104 | 38.748071 |
| Given any | Tight, hard | 336 | 336 | 411.223227 | 256.137533 | 0 | 0 | 0 |
| Given any | Root | 306 | 336 | 411.223227 | 256.137533 | 0.017406 | 0.522172 | 17.823466 |

* Both tight budgets tie the hard minimum throughout. Yet at ceiling 500 the hidden optimum at either tight tail buys up to four final slots instead of two. It keeps $K=530$ and lowers the bill from 485.381747 to 484.855802 by allowing a small positive overrun probability.
* Root reduces all six budgets. At 480 hidden, the winning bill is 478.906358 with 4.769410 expected excess reads already paid. The generic clipping bound rises to 528.164223. This upper bound alone cannot certify feasibility after clipping.
* Every hidden winner skips the cell check. Uniform wins at 525 with Root. Unique wins all other hidden comparisons. With disclosure, pooling wins throughout at $h=3,b=0$. These finite choices give no optimality guarantee beyond the menus.

[check.py](check.py) groups rows by gate correctness, uses binomial counts for rejections and separates paid failed proposals from no proposal. It integrates every read, including those above the cutoff, and checks the mean against the full released price. For each optimal tuple a separate count handles any proposed cells by fixing their positions in advance, uses ordered rejection masks and uniform subsets, and checks the whole read distribution and bill. The cutoff must pass at $K$ and fail at $K-1$. For the irrational threshold we bound $\sqrt8$ by integer squaring, enclose its exponential by a degree-40 series with geometric tail and invert. Every comparison is decided outside the rational uncertainty interval. [Results](results.txt) retain exact tails, prices, optimal settings and tie counts.

An independent calculation of the [standalone conditional test](PROTOCOL.md#standalone-arithmetic-check) agreed with both local methods. For four correct gates and $b=3$ slots the remaining mean is **83.142601962**, and $\Pr(Q>159)=0.065790266$ for that remaining fee alone. The four cutoffs in table order are **249, 174, 249, 279**.

## Related work and limits

[Balagopalan et al., Theorem 3.2](https://arxiv.org/pdf/2411.01808#page=5) give a fixed-confidence best-arm algorithm with an exponential stopping tail. Here error is priced separately from overrun probability, and even rare recoveries must fit the same seven lists. [Blais and Brody, Theorem 2](https://arxiv.org/pdf/1908.01020#page=3) prove a strong direct sum for average randomized query complexity. Our reduction fixes the shared outer table and counts actual contacts under a legal inner product prior. It uses the column geometry and fresh binary noise. The prior theorem is context for the additive argument.

The four requested orders are matched. There is no sharp leading constant here or full curve between the two exponential scales. The paper does not establish a field result or a general advantage for adding units.

## Reproduction and proof boundary

With Linux Lean 4.34.1 and `leanchecker` on PATH, Python 3.10 or newer, GNU `sha256sum` and a writable scratch `TMPDIR`, run from the repository root

```bash
bash research/adaptive_growth/271-formal/verify.sh
```

The [verifier](verify.sh) checks [local hashes](SHA256SUMS) and [46 released files](PREVIOUS.sha256), compiles 25 modules with warnings fatal, runs kernel replay and compares all [92 axiom reports](axioms.txt). It reproduces eleven earlier outputs and the new exact results byte for byte. Expect `Ordinary budget checks match`.

* [Truncate.lean](Truncate.lean) formalizes lists of original columns, arbitrary response-dependent continuations, stopping, truncation with no extra list, and the two-coin-value charge in (1).
* [Contacts.lean](Contacts.lean) proves disjoint row accounting, the equal replies on a missed action and (2). The seven new public reports together use only `propext`, `Classical.choice` and `Quot.sound`. The replay includes [the earlier shadow coupling](../115-formal/Shadow.lean) and [adaptive integer posterior bound](../115-formal/Tree.lean).
* The stochastic embedding, conditioning and averaging over inputs and tapes, use of the earlier hard converse, real-variable estimates, upper policies and asymptotic conclusions are paper proofs. The finite enumeration is an exact synthetic calculation.
