# Sharing two hidden addresses works when both are frequent

[Issue #247](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/247) · [Protocol](PROTOCOL.md) · [Candidate proof](Candidates.lean) · [Neighbor proof](Neighbors.lean) · [Exact comparisons](results.txt)

**Balanced hidden membership retains the entire order saving. The promise of at most two words alone loses it.** Both statements hold even when the only possible separation between distinct words is one bit.

Let $n=2^d$, $m=\lceil d/\ln d\rceil$ and require worst expected bill $O(md\ln d)=O(d^2)$ with seven globally committed lists. The least order of the pathwise read cap is as follows.

| Information about outer addresses | Cap order |
|---|---:|
| [Two revealed groups](../235-formal/README.md), addresses unknown | $d^2\sqrt m$ |
| Two hidden balanced groups, addresses unknown | $d^2\sqrt m$ |
| One word, or two with each frequency at least a fixed $\delta m$ | $d^2\sqrt m$ |
| One word or two with arbitrary imbalance | $md^2$ |
| [Unrelated addresses](../223-formal/README.md) | $md^2$ |

The third row uses $0<\delta\le1/2$ and allows the expected bill coefficient to depend on $\delta$. If the guarantee weakens to $\delta_d\to0$ and all splits above that minimum remain possible along with one word, the fourth row applies. These are worst-case promises. The fourth row does **not** assign the full cost to every particular imbalance.

Two timing facts explain the result. First, a learner can buy the membership test and both possible inner searches together. Waiting for a membership answer before starting either inner search would waste a list. Second, if a rare word can go undetected, searching all $d$ one-bit neighbors in advance looks affordable. The obstruction is how little those reads can say about the individual inner words. We give a bound that allows touching every neighbor.

## Original paid game

For integer $d\ge3$, nature fixes all rows $(i,j,b)$ before private randomization. The outer and inner words $i,j$ are integers in $[0,n)$, and $b$ is a bit. Only outer words are restricted. All inner words and action bits are arbitrary. A read names one edit and one [original column](../67-formal/PROTOCOL.md).

* Read one bit of $i$, or one bit of $j$ gated by $i=u$ for a chosen block $u$ and zero otherwise. Global complements are available.
* A probe has block $u$, target $v$, tag $0\le t<2n$ and orientation $f\in\{0,1\}$. Both orientations return $b$ at the target pair. Outside the block return $f$. On a miss within the block return $f$ XOR bit $j-\mathbf 1_{\{j>v\}}$ of $t$, low bit first with zero padding.

For a binary label $y$, enabling the proposed residual unit instead of keeping prediction zero saves $y-1/2$ under half squared loss. All label pairs sum to one except the $2n$ matched probe pairs, each summing to $2b$. The correct decision is to keep at zero and enable at one. A wrong decision costs $2n$.

Each purchase costs one and flips independently with probability $1/8$, including repeats and reads on edits sharing a word. There is no membership query. Commit an entire list across all edits before seeing its replies. Permit joint randomness, arbitrary allocation based on completed lists, stopping and empty lists. Require an action on every edit by the end of list seven. With $Q$ reads and $H$ mistakes,

$$
Q\le K\quad\text{on every legal input, seed and reply path},\qquad
B=\max_{\text{legal inputs}}\mathbb E[Q+2nH].
$$

Evidence reuse, memory, computation and unused capacity are free.

## Frequent words with hidden membership

### The first two purchases

Assume each present outer word occurs at least $\delta m$ times. For the two balanced groups one may use $\delta=1/3$, allowing odd $m$. Write $e_a$ for majority error on $a$ odd repeats. With $\alpha=\ln(4/\sqrt7)$, $e_a\le\exp(-\alpha a)$ by applying Markov to $7^Z$ for the flip count $Z$, since $\mathbb E 7^Z=(7/4)^a$. Choose the least odd integers satisfying the following bounds.

$$
h\ge(1+8/\delta)\ln d/\alpha,\qquad
t\ge(d\ln2+5\ln d)/\alpha.
$$

1. Buy $h$ copies per outer bit **on every edit**. Form one majority word per edit. Retain two distinct candidates with the largest frequencies, including zero frequencies if needed. Break ties uniformly.
2. Pick the first coordinate at which the candidates differ. For each edit buy $t$ fresh copies there and $h$ copies per inner bit in **each** candidate block. Assign the candidate matching the new majority. Use the inner estimates from that block only.

Let $J$ be the number of incorrect first words. Each actual word of multiplicity $k$ has observed frequency at least $k-J$. Every absent word has frequency at most $J$. Consequently if $2J<\delta m$ both actual words, or the sole actual word, are covered for any tie choices. This argument never needs the two words to be far apart. [Membership.cover and Membership.assign](Candidates.lean) verify coverage and selection of the active gate given a correct distinguishing bit.

Every first estimate fails with probability at most $de_h$ and the initial noises are independent on a fixed input. By a union bound over subsets,

$$
\Pr(2J\ge\delta m)\le 2^m(de_h)^{\delta m/2}
\le 2^m\exp(-4m\ln d).
$$

Conditional on the first replies and coverage, any membership error costs probability at most $me_t$ in total. Thus the bad event of missing a word or assigning any edit incorrectly has probability at most the last display plus $me_t$. On its complement the inner reads in two are ordinary independent noisy reads of the correct gated fields. Conditioning here uses only outer replies and candidate coins.

### Simultaneous retries and exhaustion

Continue with the [revealed-group inner search](../235-formal/README.md#spend-once-on-the-outer-address). Put $s=\lceil\sqrt m\rceil$ and take $p$ the least odd integer at least $3d/(\alpha s)$.

* In three buy $t$ copies of each tag-zero orientation at the estimated pair. Use separate majorities and accept agreement.
* In four and five retry **all** $R_1$ disagreements at their assigned blocks with $p$ fresh copies per inner bit and then $t$ copies per orientation. Again accept agreement.
* In six and seven take up to $s$ of the $R_2$ new disagreements in index order. Use $t$ copies per inner bit then $t$ copies of orientation zero and return its majority. Guess fairly for all remaining disagreements.

The fee, including the unused inner estimate on each edit, is exactly

$$
Q=mdh+m(t+2dh)+2mt+R_1(dp+2t)+\min(R_2,s)(d+1)t.
$$

This gives $K=O(d^2\sqrt m)$ for each fixed $\delta$, even if every assignment is wrong. The served part of any overflow is fully charged. Each retry has its entire allocation before starting. Charging $K+2nm$ on the outer bad event contributes $o(1)$ to the expectation.

Given correct outer processing, a validation with $a$ copies per inner bit has pair hit probability $v=(1-e_a)^d$. Put $e=e_t$ and $f=2e(1-e)$. The rejection and unconditional wrong agreement probabilities are

$$
D_a=vf+(1-v)(1-f)\le de_a+2e,\qquad
W_a=ve^2+(1-v)e(1-e)\le e.
$$

A wrong pair gives opposite noiseless tag-zero orientations, so this includes false acceptance. We have $D_h=O(d^{-4})$ and eventually $D_p\le\exp(-2d/s)$. Draw independent second attempts in advance and consult them only on rejection. Then $R_2$ is binomial with parameters $m,D_h D_p$ on each fixed input conditional on good outer processing. Hence

$$
\Pr(R_2>s)\le 2^m D_p^{s+1}\le2^m\exp(-2d)\le1/n
$$

eventually. The expected retry fees are bounded by $mD_h(dp+2t)+mD_hD_p(d+1)t$. The expected mistake bill is at most $2nm(2e+(d+1)e)+nm\Pr(R_2>s)$, using the first wrong majority to bound final search errors. Thus $B=O(d^2/\delta)$ with a uniform implied constant for fixed $\delta$ and large $d$.

### Why the reserve cannot fall further

The [inner-only converse](../235-formal/README.md#inner-uncertainty-alone) holds for **any fixed outer vector supplied for free**. One may fix a balanced partition and two words one bit apart. For clarity, with $N=\binom d3$, $M=2^{d-10}$ and $1\le s'\le r\le m$, that result gives $B\ge n\rho\,7^{-U/\rho}$ when $\rho=1-K/M-3K/N>0$, with

$$
U=\frac3d\left(\frac{r\min(B,K)}m+\frac{s'K}{r}+\frac K{s'}\right).
$$

It hides three successive changes of inner words through purchases three, five and seven and charges a fair bit on a missed target. It covers arbitrary decisions. If $B\le Cd^2$ eventually and $K\le md^2$, then $\rho\to1$ and $U\ge(\ln2/\ln7-o(1))d$. Taking $r$ a sufficiently small fixed fraction of $m$ depending on $C$ and $s'=\lceil\sqrt r\rceil$ forces $K=\Omega(d^2\sqrt m)$. Larger caps already meet this floor. With revealed membership even arbitrarily unequal groups can use one highly reliable estimate per group in list one, as in [#238](../235-formal/README.md). Its two-group upper bound uses no lower bound on either group size.

## Arbitrary imbalance with at most two addresses

### A finite inequality for one-bit neighbors

Assume the class contains the single-word inputs and all splits of size $r$ versus $m-r$ at distance one, where $1\le r\le\lfloor m/2\rfloor$. For $d\ge16$ let $L=\lceil d/2\rceil$, $P=\binom L4$, $N=\binom d3$ and put

$$
\rho=1-\frac K n-\frac K P-\frac K N,\qquad
U=\frac{2r\min(B,K)}{md}+\frac{8K}{d^2}+\frac{3K}{rd}.
$$

Whenever $\rho>0$ we prove

$$
\boxed{B\ge n\rho\,7^{-U/\rho}.} \tag{1}
$$

The middle term replaces the [previous requirement](../235-formal/README.md#how-the-converses-charge-a-missed-decision) that the learner miss the new outer block. Here that requirement could fail with certainty. There are only $d$ neighboring blocks.

### Two legal mixtures and a comparison law

Choose the following variables independently of policy coins and noise, with the conditional distributions specified.

1. Draw a uniform outer word $i$ for all edits. Draw independent anchor inner words $y_a=2^{p_a}$ with $p_a$ uniform among the $L$ positions $\lfloor d/2\rfloor,\ldots,d-1$. Set all bits to zero. This is the legal **one-word anchor input**.
2. Select a uniform subset $S$ of $r$ edits. Draw $u$ by toggling one uniform coordinate of $i$ once for the **whole** subset. On each selected edit draw $x_a$ independently and uniformly from the $P$ words with exactly four ones, all in those $L$ high positions.
3. Mark $F$ uniformly in $S$ independently of the words given $S$. Draw $z$ uniformly among the $N$ words obtained by toggling three distinct positions of $x_F$. Use a fair bit for $F$.

The real alternative retains the anchors outside $S$ and uses $(u,x_a,0)$ inside it except for $(u,z,b_F)$ at the mark. These draws all precede play. The two blocks differ in exactly one bit. At least one high bit survives in $z$, so each inner word used here is at least $2^{\lfloor d/2\rfloor}\ge d+2$. For every original tag even the smaller possible miss index exceeds $d$. A missed probe on these words therefore gives simply its orientation.

Use a separate reference law. **Idle at $i$** gives the outer fields of $i$ and inactive gates. **Blank at $(u,x)$** gives the true outer and gated fields there. Both give probe orientations, with all field complements respected. Apply the usual fresh flips. Keep true anchors on unselected edits and use this table on the others.

| Reference list | Selected unmarked | Marked |
|---|---|---|
| 1 and 2 | anchor | anchor |
| 3 | idle at $i$ | idle at $i$ |
| 4 | idle at $u$ | idle at $u$ |
| 5 | blank at $(u,x_a)$ | blank at $(u,x_F)$ |
| 6 | real alternative | blank at $(u,x_F)$ |
| 7 | real alternative | real alternative |

The reference only prices changes along answer paths. Full channel support gives its purchases the same pathwise cap. The joint purchases through three have the all-anchor law, independent of selection. Through buying four the learner can have information about $S$ but has seen no information on the toggled coordinate given $i$, or on the new inner words. Through buying six the mark is uniform in $S$ given the earlier words and purchases. Through buying seven, even if the mark has become apparent, the three final toggles have not entered the replies. These timing statements are all **before conditioning on misses**.

### What must be missed

A block touch means any gate or probe in the block, with outer fields charged to block zero as an overcount. Count an inner target on its purchased edit even in a wrong block, giving fields dummy target zero. Let $G$ require three conditions.

* The first list misses the anchor block. Its purchases precede $i$ information, so failure costs at most $K/n$.
* Through list five each selected edit misses its own $x_a$ target. Buying five precedes the first reference replies using those words. Failure costs at most $K/P$ over the whole set since each read targets at most one word on one edit.
* Through seven the mark misses $z$. The mark-dependent last purchase is still independent of the final toggles under the reference given earlier draws. Failure costs at most $K/N$.

Thus $\pi=\Pr_*(G)\ge\rho$ under the reference. No restriction forbids gates at $u$.

### Pricing speculative reads

Fix the same answers and seed in both histories. Count repeats separately. On $G$ the following three counts suffice to transform the noiseless reference inputs into the real ones.

1. **Reach idle at $u$.** On selected edits in lists one to three count departures from idle at $i$, plus outer reads of the toggled coordinate. List four already uses idle at $u$.
2. **Activate the sparse gates.** Through four on selected edits count gated reads naming $u$ whose coordinate is one in $x_a$. This reaches blank at $(u,x_a)$. Through five the corresponding true probe targets on unmarked edits are missed. In six and seven unmarked replies are common.
3. **Change the mark.** Through six count gated reads at $u$ on $F$ whose coordinate changes from $x_F$ to $z$. This reaches the true marked replies on the event. List seven uses the real law.

Call the sum $X$. Intermediate steps can change the same bit twice. For the first term keep just the first miss condition for the departures. On it, list one has none. Given the seed, anchor block and first answers on this miss, the independent sparse positions $p_a$ are still uniform. Each nonglobal read in two can differ from idle for at most one position, by the high tag bound for probes and the one-hot anchor for gates. List three is idle at $i$. For outer reads drop the event indicator. Each outer read changes with probability $1/d$ upon selection of its edit. These disjoint types cost at most $2/d$ each in expectation. Each edit is selected with probability $r/m$ independently of the first three purchases, whose expected length is at most $\min(B,K)$ on the legal anchor mixture.

For the second count drop all miss constraints. Fix the purchases through four, $i$, the subset and the preceding anchor information. A gate can name at most one of the $d$ neighbors. Independently, the gated coordinate has probability at most $4/L\le8/d$ of being one in its edit's sparse word. This gives **at most $8/d^2$ per purchase**. In particular a learner may read the same field on many edits in every plausible block. The count uses linearity even though they share the same unknown block. [Membership.speculative](Neighbors.lean) proves the occurrence count given distinct neighbors and the sparse incidence bound. For a high position the incidence is $\binom{L-1}3=4P/L$ and for a low position it is zero.

For the last count, again drop the indicator. Conditional on the common six purchases and all the $x$ words and earlier block choices, any selected edit has probability $1/r$ of being marked. A given coordinate changes with probability $\binom{d-1}2/N=3/d$. Thus $\mathbb E_*[\mathbf 1_G X]\le U$.

### From a transcript to the real bill

On each good path the seed and answers fix identical purchases in the two evaluations. Every changed input reduces the observed reply's likelihood by at most a factor of seven. Therefore for the full likelihoods $w_*,w$ under the reference and alternative, $w_*\le 7^X w$. Multiplication is along one history. In particular the fifth and sixth replies may change later allocations arbitrarily.

Fix all inputs except the marked bit and fix the full path. The good event does not select on that bit, and on it neither likelihood uses the bit since no marked target was hit. One of the two bit values must lose $2n$ for any common action. This pays $n$ in mean even with no decoded partition or addresses, or after an early stop. The real total dominates that marked cost on good paths. Summing the likelihood comparison and then averaging over inputs and seed gives

$$
B\ge n\mathbb E_*[\mathbf 1_G 7^{-X}]
\ge n\pi\,7^{-U/\pi}\ge n\rho\,7^{-U/\rho}
$$

by conditional Jensen and monotonicity in the retained mass. This proves (1).

### Consequences and upper bound

Let $c=\ln 2/\ln 7$ and fix $C\ge1$ with $B\le Cd^2$ eventually. Along any subsequence with bounded $K/(md^2)$ we have $\rho\to1$ since $K=O(d^3/\ln d)$. Then (1) requires $U\ge(c-o(1))d$. Take $\eta=c/(8C)$ and $r=\lfloor\eta m\rfloor$. The first term is at most $cd/4$ and the second is $O(m)=o(d)$. Consequently

$$
\liminf_{d\to\infty}\frac{K}{md^2}\ \ge\ \frac{c\eta}{4}.
$$

It suffices that these splits and one-word inputs be allowed. Any vanishing lower frequency requirement allowing all larger splits qualifies. The argument needs the expected budget on the one-word input. It does not prove the same lower bound for a separately specified exact minority size excluding that input.

For the upper bound, ignore sharing as in [#227](../223-formal/README.md#matching-service-and-exhaustion). Buy $O(\ln d)$ copies per bit with error at most $d^{-5}$ for each outer word then its gated inner word, and validate with $t$ copies per orientation. The disagreement probability per edit is at most $2d^{-4}+2e_t$, wrong agreement probability at most $e_t$. On **every** disagreement start a fresh search with $t$ copies per outer and inner bit and $t$ copies of orientation zero. This takes three further lists, costs $(2d+1)t$ per retry and errs with probability at most $(2d+1)e_t$. Full reserve covers simultaneous failures. List seven is empty. Thus $K=O(md^2)$ and $B=O(md\ln d)$ uniformly.

Finally let the class permit one word and all splits with both counts at least a fixed $\delta m$, $0<\delta<1/2$. In (1) choose $r=\lceil\delta m\rceil$. If $K=o(md^2)$ and $B=O(d^2)$ then both later terms are $o(d)$, so $\liminf B/d^2\ge c/(2\delta)$. The reciprocal dependence on $\delta$ of the frequency strategy's expected-cost coefficient has the right order. The exact coefficient remains open.

## An exact finite challenge

At $d=8$, $m=4$ test the [frozen menus](PROTOCOL.md) on every Hamming distance from one to eight with both distinct splits, plus equality. Choose one tuple per cap and promise before nature chooses rows. Only the displayed controls with extra information get to use it.

**Frequency** uses the most frequent two estimated words as above. **Contrast** specializes to distance at most one. Use the raw votes of all four edits in list one. Pick the coordinate whose total number of ones is closest to half. Take both values there and use a pooled majority on every other coordinate. Ties everywhere are uniform. Contrast can use evidence that two words differ at just one coordinate, without being told where. A 3+1 split reduces that coordinate's expected contrast.

For both, buy $h$ copies per outer bit per edit, then $r$ fresh copies of the first differing candidate bit per edit and three copies per inner bit in each candidate block in parallel. Here $r$ is a repetition count. In three use three copies per orientation for validation. With retry flag zero guess fairly on all disagreements. With flag one retain the assignment and retry all disagreements in four and five with three copies per inner bit and three per orientation. Accept equal majorities each time. Uniformly serve up to $b$ of the remaining disagreements, taking $q$ copies per inner bit then $q$ copies of one uniform orientation. Guess fairly on the excess. For active policies the peak is

$$
32h+4r+216+120\,\mathbf 1_{\rm retry}+9bq.
$$

The first three lists always spend $32h+4r+216$. The remaining lists pay 30 per first retry and $9q$ per last attempt actually served. Counts of correct assignments can be highly dependent.

### Candidate and bill calculation

By bit flips, permutations of coordinates and symmetry across edits, take the first word to be zero and the second to have its first $w$ bits set. This reduction for membership uses that **any** distinguishing coordinate has the same fresh error on a covered edit. The tag-zero inner rules have the same price at every inner address and action bit. Conditional on the number $C$ of edits covered by the two candidates, the correct assignment count has distribution $\mathrm{Binomial}(C,1-e_r)$. Every uncovered edit is necessarily wrong.

* For Frequency, process possible words, retaining counts of still unassigned edits of each type and the multiplicities of all observed words other than the two truths. Each transition chooses a labelled subset of each type with its exact majority-word probabilities. Allocate remaining positions to the two distinguished words and integrate ties at the cutoff. For equality give the second distinguished word zero true members. An independent computation instead refines the equality partition of four observed words and the two truths one coordinate at a time. It checks every repetition and input. At three bits direct enumeration also compares every observed four-word tuple.
* For Contrast, in each column tabulate the sum of reported ones by convolving two binomials for true zeros and ones. Condition on the score of the chosen column, the absolute distance of the sum from half. Require all other scores to be at least that large and divide by one plus the number tying. If the special column wins, coverage requires every common majority to be right. If a common column wins, the pooled special majority determines which group is covered provided the remaining common columns are right. The checker also scans a random order retaining the earliest minimum, enumerating the position of the special column and tracking the edits still compatible with unselected majorities.
* Given a correct assignment, a validation using three copies has pair hit probability $(1-e_3)^8$. Under a wrong assignment it is zero throughout. Apply the earlier $D,W$ formulas with $e=e_3$. Compute expected fees, wrong agreements and guess charges by rejection counts of each assignment type. A last attempt on a correctly assigned edit saves $(1-e_q)^8(1/2-e_q)$ errors versus a guess. On a wrong assignment its random orientation gives a fair vote. The checker reprices all winners using ordered votes, disagreement masks and uniform subsets on every eligible input.

In the [public example](PROTOCOL.md#public-arithmetic-check) with balanced neighbors and $(h,r)=(3,5)$, Contrast gives probabilities 0.001985083, 0.068276784 and 0.929738133 of covering zero, two and four edits. All assignments succeed with probability 0.871462690. Expected wrong assignments are 0.206383432. The two local computations agree. The separate public replication attempt returned no answer.

### Results

The first table gives worst expected bills rounded to six decimals. **Balanced** covers all distinct 2+2 pairs. **Full** adds 3+1 and equality. **Near** restricts to balanced distinct neighbors. **Edge** includes equality and both splits at distance one. F and C denote Frequency and Contrast. The [exact output](results.txt) gives all worst inputs by distance and smaller group size, total fees and expected errors.

| Cap | Balanced F | Full F | Near F | Near C | Edge F | Edge C |
|---:|---:|---:|---:|---:|---:|---:|
| 504 | 786.528452 | 786.528452 | 768.806867 | 514.999644 | 768.806867 | 583.807003 |
| 636 | 653.900882 | 653.900882 | 647.553788 | 501.982942 | 647.553788 | 567.054176 |
| 764 | 644.823814 | 644.823814 | 638.174475 | 501.966383 | 638.174475 | 566.998293 |
| 1660 | 644.786748 | 644.786748 | 638.133758 | 501.966383 | 638.133758 | 566.998293 |

The [revealed two-group control and separate estimates](../235-formal/README.md#exact-comparison-at-eight-bits) use the better of the two earlier grouped menus. The revealed 2+2 bill applies to Balanced and Near. The separate control, [prior seven-list menu](../223-formal/README.md) and [unrestricted walk](../151-formal/README.md#exact-finite-checks) ignore sharing, with the same row-independent bills on all four domains. The walk has feedback after each read, pays for partial attempts and guesses on unfinished edits.

| Cap | Revealed 2+2 | Separate | Prior seven | Walk | Guess |
|---:|---:|---:|---:|---:|---:|
| 504 | 400.610406 | 528.465558 | 523.497240 | 304.374876 | 1024.000000 |
| 636 | 398.788381 | 513.873011 | 505.649621 | 300.686654 | 1024.000000 |
| 764 | 398.788381 | 511.711764 | 504.958814 | 300.391987 | 1024.000000 |
| 1660 | 398.788381 | 511.314565 | 504.958814 | 300.364661 | 1024.000000 |

* Each of the 24 optimizations has one best tuple. For Frequency the balanced and full values tie at each cap, as do Near and Edge. At cap 636 the worst balanced distance is five. Short-address prices alone would miss the asymptotic effect of imbalance.
* Contrast beats the prior seven-list menu at every cap on Near. At 504 it uses $(h,r,\mathrm{flag},b,q)=(3,5,1,1,5)$ with peak 497. The gain reverses on Edge, where its worst case is always 3+1. Its two largest caps tie in each domain.
* Frequency loses to the prior seven-list menu throughout. The unrestricted walk wins all displayed comparisons. No finite minimax claim over arbitrary policies follows.

## Related results and proof boundary

[Xu et al.](https://arxiv.org/abs/1310.0512) study joint recovery of row and column clusters from partially observed noisy binary matrices. Their [Theorem 1](https://arxiv.org/pdf/1310.0512#page=6) gives a high-erasure obstruction. [Black, Mazumdar and Saha, Theorems 1.1–1.2](https://arxiv.org/pdf/2505.05009#page=4) trade deterministic rounds against queries that directly test whether two elements share a set. Here the learner pays for repeated noisy singleton measurements, must still resolve the individual gated tasks and can act without producing a partition. The result prices evidence for specified structural edits. It gives no training or field guarantee.

Run from the repository root with writable scratch `TMPDIR`, Linux Lean 4.34.1 including `leanchecker`, GNU `sha256sum` and Python 3.10 or newer.

```sh
bash research/adaptive_growth/247-formal/verify.sh
```

[verify.sh](verify.sh) verifies [current hashes](SHA256SUMS) and [earlier inputs](PREVIOUS.sha256), builds and kernel-replays 18 modules with warnings fatal, compares all [64 axiom reports](axioms.txt), replays nine earlier results and compares [check.py](check.py) output with [results.txt](results.txt). A sparse checkout needs the base Git objects. Tested with Python 3.12.3.

* [Candidates.lean](Candidates.lean) proves the frequency deviation, exclusion of a third true word, coverage and correct gate selection from the distinguishing reply. [Neighbors.lean](Neighbors.lean) proves the distance from idle to blank, the per-read and total speculative charges, and the likelihood comparisons for lists one through three and list four separately. In these early comparisons take $z=x$ off the mark. The [earlier hidden-target lemmas](../235-formal/Hidden.lean) handle the blank inner changes and missed action.
* The nine new reports use only subsets of `propext`, `Classical.choice` and `Quot.sound`. The frequency tail, sparse incidences, reference experiments, verification of path hypotheses, joint likelihood averaging, service constructions and limits are paper arguments. The finite comparisons use exact rational arithmetic.
