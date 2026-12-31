# A single promised exception can be checked in time

[Issue #259](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/259) · [Frozen comparison](PROTOCOL.md) · [Gate proof](Certificate.lean) · [Fallback proof](Rescue.lean) · [Exact prices](results.txt)

**The least pathwise read cap is $\Theta(d^2\sqrt m)$ in all three information settings.** Here $d\ge3$, $n=2^d$, $m=\lceil d/\ln d\rceil$ and the required worst expected bill is $O(md\ln d)=O(d^2)$. Exactly one row differs from the common outer address, in exactly one bit. The common word itself is unknown.

| Free information | How the upper bound handles outer uncertainty | Least cap order |
|---|---|---:|
| Neither index | Verify one proposed cell while starting the inner searches | $d^2\sqrt m$ |
| Exceptional row alone | Read two representatives accurately | $d^2\sqrt m$ |
| Differing coordinate alone | Read that column accurately and pool the others | $d^2\sqrt m$ |

The hidden case has two different reliability requirements. We need an extremely reliable estimate of the **common** word. We can tolerate much more frequent failures to **find** the exceptional cell, provided we detect those failures soon enough to retry. After a failed check the learner spends heavily on *every* row at the common address. At most one row is outside that block. Enough time remains to search from scratch on the few unresolved rows, without ever deciding which row was exceptional.

## What is being priced

Each row represents one proposed structural change. Nature fixes two addresses $i,j\in[0,n)$ and an action bit $b$ per row before private randomization. Only the outer words $i$ are constrained as above. All inner words $j$ and bits $b$ are arbitrary. Use the [original columns](../67-formal/PROTOCOL.md).

* Read any bit of $i$, or a bit of $j$ gated by a chosen block $u$ (zero when $u\ne i$). The global complements of these fields are also available.
* A probe names $u,v$, a tag in $[0,2n)$ and orientation $f\in\{0,1\}$. At $(i,j)=(u,v)$ it returns $b$. Outside the block it returns $f$. Within the block at a wrong target it XORs $f$ with bit $j-\mathbf 1_{\{j>v\}}$ of the tag, starting at bit zero and padding with zeros.

On a binary label $y$, enabling the proposed residual unit changes prediction zero to one and saves $y-1/2$ under half squared loss. Complementary pairs cancel. The $2n$ matching probe pairs each contribute $2b-1$. The correct action enables the unit iff $b=1$, with regret $2n$ for either mistake.

Buy one column on one row for one unit. Every reply flips independently with probability $1/8$, including repeats. Commit each global list before seeing any of its replies. Allow joint randomization, allocation from completed lists, evidence reuse, empty lists and stopping. Return all actions by list seven. Computation and unused reserve are free. Writing $Q$ for reads and $H$ for mistakes, require

$$
Q\le K\quad\text{on every legal input, seed and reply path},\qquad
B=\max_{\text{legal inputs}}\mathbb E[Q+2nH]=O(md\ln d).
$$

Both conditions exclude all-equal outer words. The bound concerns the price of evidence for specified edits. It says nothing about how to train or propose the units.

## Certify one cell or recover from scratch

Write $e_a$ for majority error with $a$ odd copies. For the flip count $Z$, $\mathbb E[7^Z]=(7/4)^a$, so $e_a\le\exp(-\alpha a)$ with $\alpha=\ln(4/\sqrt7)$. Put $s=\lceil\sqrt m\rceil$. Take $h,t,p$ to be the least odd integers at least the respective thresholds

$$
h\ge 32\ln d/\alpha,\qquad t\ge(d\ln2+5\ln d)/\alpha,\qquad
p\ge 3d/(\alpha s).
$$

Thus $e_h\le d^{-32}$ and $e=e_t\le1/(nd^5)$. All estimates below use fresh majorities. Validation buys both tag-zero orientations at a proposed pair with $t$ copies each. Accept the common answer if the majorities agree, otherwise reject. A final probe uses $t$ copies of orientation zero. Process limited slots in row order and guess fairly on all excess rejections.

### Two purchases common to both branches

1. Buy $h$ copies of every outer cell. For each coordinate pool the $m$ **cell estimates** by majority with a fair tie. Call the result $A$. If exactly one estimate differs from the corresponding bit of $A$, propose that cell.
2. On a proposal, form the table with $A$ on every row except for the proposed flip. Buy $h$ copies of every inner bit at these assigned gates **together with** $t$ fresh outer copies of the proposed cell. Confirm if the latter majority differs from the corresponding bit of $A$. With no proposal leave list two empty and take the fallback.

Suppose $A$ is right. If the fresh vote is correct and the proposal passes, the proposed cell must be the unique exception. This certifies the entire table, even if the initial cell estimates were unreliable. Conversely, if every initial cell estimate is correct, $m\ge3$ ensures a correct pooled word and exactly one proposal. It passes whenever its fresh vote is correct.

A wrong pooled bit requires at least $m/2-1\ge m/6$ cell errors in that column. The one exceptional row can contribute at most one vote against the truth without error. By independence across cells, a union bound over subsets, and conditioning on the proposal for its fresh vote, the event $E$ of any wrong pooled bit or any wrong fresh outer vote satisfies

$$
\Pr(E)\le d\,2^m(e_h)^{m/6}+e
\le d\,2^m\exp(-(16/3)m\ln d)+e.
$$

Moreover $\Pr(\text{fallback})\le md e_h+e$ on every legal input. These bounds serve different purposes. On $E$ we can pay $K+2nm$ even if every action fails. On fallback with $E$ absent we can afford up to $K$ reads, but we still have to control the mistakes.

### The last five lists

| List | Confirmed | Fallback |
|---|---|---|
| 3 | Validate all pairs from two | Discard any inner estimates. Buy $p$ copies per inner bit at $A$ on **every** row |
| 4 | For every rejection buy $p$ copies per inner bit at its assigned gate | Validate every pair from three |
| 5 | Validate each retry | For up to $s$ rejections buy $t$ copies per **outer** bit |
| 6 | For up to $s$ new rejections buy $t$ copies per inner bit at the assigned gate | Buy $t$ copies per inner bit at the fresh outer gates |
| 7 | Final probes for the rows served in six | Final probes for the rows served in six |

Let $I$ indicate that a proposal was made. The fee through list two is $mdh+I(t+mdh)$. With $R$ first rejections on confirmation and $Z$ rejections entering the limited stage on either branch, the remaining fee is

$$
\begin{cases}
2mt+R(dp+2t)+\min(Z,s)(d+1)t & \text{confirmed},\\
m(dp+2t)+\min(Z,s)(2d+1)t & \text{fallback}.
\end{cases}
$$

This pays even for discarded inner reads, all simultaneous first retries and the served part of any overflow. The following cap covers every path, including bad outer votes,

$$
K=2mdh+t+2mt+m(dp+2t)+s(2d+1)t=O(d^2\sqrt m).
$$

Indeed $m/s\le\sqrt m$, $h=O(\ln d)$, $p=O(d/s)$ and $t=O(d)$. Thus $(K+2nm)\Pr(E)=o(1)$ since $m\ln d\ge d$ and $m=o(d)$. Also $K(md e_h+e)=o(1)$.

### Accuracy conditional on outer processing

Fix the input and condition just on the outer processing through two, including tie coins. Work off $E$. The simultaneous inner reads are still independent fresh trials at their specified gates. The two tag-zero orientations noiselessly agree on $b$ at a hit and give $(0,1)$ on any miss. For $a$ copies per inner bit at a correct gate, put $v=(1-e_a)^d$ and $f=2e(1-e)$. Rejection and unconditional wrong agreement probabilities per attempt are

$$
D_a=vf+(1-v)(1-f)\le d e_a+2e,\qquad
W_a=ve^2+(1-v)e(1-e)\le e.
$$

At an incorrect gate take $v=0$, so even the exceptional row on fallback has wrong agreement probability at most $e$. We have $D_h\le d^{-31}+2e$ and eventually $D_p\le\exp(-2d/s)$ since $d/s$ grows faster than $\ln d$ and $s\to\infty$.

* **Confirmed.** All gates are correct. The mean first retry count is $mD_h$. Independent fresh second attempts, sampled in advance and consulted only after a rejection, give $\mathbb E Z=mD_hD_p$. The mean extra fees beyond validation are at most $mD_h(dp+2t)+mD_hD_p(d+1)t$. The initial purchases and validation cost $O(d^2)$.
* **Fallback.** The $m-1$ ordinary rows all have the right gate. Allow the single outsider to reject with certainty. Overflow $Z>s$ requires at least $s$ ordinary rejections. We use the rare branch probability above to pay its read fees.

In either branch, overflow needs at least $s$ independent failed attempts at correct gates with $p$ copies per bit, allowing unused attempts in the confirmed branch. Its probability is at most

$$
2^m D_p^s\le 2^m\exp(-2d)\le 1/n
$$

eventually. No independence between the decision to take fallback and initial vote accuracy is assumed. Each served final attempt errs with probability at most $(2d+1)e$ by a union bound on the first incorrect majority, including the fresh outer search when needed. Total expected regret conditional on these outer replies is bounded by $2nm(2e+(2d+1)e)+nm/n$. This includes wrong agreements and fair guesses on overflow. Together with the outer event charges it proves $B=O(d^2)$. Finite small $d$ affect only constants.

### Either index alone

Both disclosures can simply ignore the extra information. They also allow a direct implementation without the fallback.

* With the row known, buy $t$ copies of every outer bit on that row and one ordinary representative in list one. Cost $2dt$, probability of any wrong assignment at most $2de$.
* With the coordinate known, buy $t$ copies of that column on every row and $h$ per cell elsewhere. Keep the individual votes on the given coordinate and pool each remaining column. Cost $mt+m(d-1)h$, failure probability at most $me+d\,2^m(e_h)^{m/2}$.

Both spend $O(d^2)$ initially. Take list two for the assigned inner gates and continue on the confirmed schedule. The outer failure bounds again absorb the full possible charge. Neither disclosure removes the remaining inner uncertainty.

## A legal lower bound for all three settings

Fix any legal outer vector, for example all zero except the first cell of the first row. Supply the **entire** vector for free. This also determines either disclosed index. Apply the [inner-only inequality of #238](../235-formal/README.md#inner-uncertainty-alone) to the policy on this fixed vector. Its inputs still allow every inner word and action bit. With $d\ge16$, $M=2^{d-10}$, $N=\binom d3$, integers $1\le l\le r\le m$ and $\rho=1-K/M-3K/N>0$, it gives

$$
B\ge n\rho\,7^{-U/\rho},\qquad
U=\frac3d\left(\frac{r\min(B,K)}m+\frac{lK}{r}+\frac K l\right).
$$

Here is why its transfer remains valid.

1. Anchor at independent inner words with the ten high bits set, all action bits zero. Keep the outer vector fixed throughout. Choose a uniform $r$-set, a uniform $l$-subset and one uniform mark in the subset. Make successive independent three-bit changes of inner words on those nested sets. Give the mark a fair action bit. All anchor and terminal inputs are legal. At least one high bit survives, so even with arbitrary tags a missed probe there returns its orientation.
2. Use the [reference reply table](../235-formal/README.md#inner-uncertainty-alone) with blank probes returning their orientation. The purchases through two have the legal anchor law, as only the first replies are needed. This is the sole prefix for which we use the expected read bound $\min(B,K)$. The channel gives every finite binary reply path positive probability at each fixed seed on a legal input, so the path cap covers all other reference purchases.
3. Exclude hits on the initial targets in list one and on the three successive layers through purchases three, five and seven respectively. The corresponding target draw is still unused through each purchase cutoff. Each read targets at most one inner word on one edit. Counting even wrong blocks, a union bound loses at most $K/M+3K/N$. Before conditioning on misses, the three change counts on prefixes through two, four and six are charged in fractions $r/m,l/r,1/l$. Each gated coordinate changes with probability $3/d$ per layer. Dropping the miss indicator gives the displayed $U$ as an upper bound on the expected number of charged changes on retained paths.
4. On retained paths no probe sees the marked bit and the last list already uses the terminal law. Every changed binary reply factor costs at most seven in likelihood ratio. For $X$ charged changes, averaging both marked bits on a fixed path thus contributes at least $n7^{-X}$ times its reference mass. Conditional Jensen on mass at least $\rho$ gives the inequality. This prices **any** action produced from the transcript.

Suppose $B\le Cd^2$ eventually, $C\ge1$. It suffices to consider $K\le md^2$, hence $\rho\to1$ and $U\ge(c-o(1))d$ with $c=\ln2/\ln7$. Take $r=\lfloor cm/(12C)\rfloor$ and $l=\lceil\sqrt r\rceil$ for large $d$. The first term in $U$ is at most $cd/4$ and the rest sum to at most $9K/(d\sqrt r)$. Hence $K=\Omega(d^2\sqrt m)$. The hidden construction matches this lower bound on order.

## Why the larger reserve argument stops

The [one-bit-neighbor calculation of #250](../247-formal/README.md#a-finite-inequality-for-one-bit-neighbors) compares a single common word to an $r$-row change. For hidden indices, setting $r=1$ still allows the **terminal** mixture. Full path support, the miss counts, the $8K/d^2$ bound for speculative reads, and the fair-bit likelihood comparison still work. Two steps cannot give the old conclusion.

* Its first three purchases have the all-equal anchor law. One can replace their expected cost by $K$ in the calculation. The legal bound $B$ does not give the earlier substitution. Run our hidden rule unchanged on an all-equal input. With probability at least $1-md e_h$ all initial estimates are correct. There is no proposal, so list three alone costs $mdp=\Theta(d^2\sqrt m)$. This is an explicit failure of the expected-prefix transfer despite full support.
* The old last charge is $3K/(rd)$. Taking $r$ a small fixed fraction of $m$ produced the large floor. Such terminal groups are now illegal. Even granting a cheap anchor, $r=1$ loses that dilution. The single-row version of that term already reaches order $d$ at a quadratic cap.

In the other direction, the earlier independent [full-retry construction](../223-formal/README.md#matching-service-and-exhaustion) remains legal at $O(md^2)$ reserve. The [frequent-word construction](../247-formal/README.md#the-first-two-purchases) cannot use its fixed positive lower frequency for the singleton. The new rule uses uniqueness to verify a whole table and a separate branch to recover when verification fails.

### Related problems

[Prabhu et al.](https://arxiv.org/pdf/1712.03682#page=1) study sequential detection of an odd arm in an exponential family with switching costs. Here the odd location itself carries no terminal penalty. [Goyal and Saks, Theorem 1.1](https://theoryofcomputing.org/articles/v006a006/v006a006.pdf#page=2) bound parallel noisy queries for OR. The OR of the true deviations from the common word is already fixed in our domain. [Kaufmann, Cappé and Garivier, Lemma 1](https://arxiv.org/pdf/1407.4443#page=7) relate distinguishability to adaptive draw counts weighted by relative entropy under a specified law. The choice of law matters here because the expected read guarantee applies only on the promised inputs.

## Checking the proposal can lose at eight bits

For $d=8,m=4$ we optimized each [frozen menu](PROTOCOL.md#finite-comparison) separately by exact rational arithmetic. In **Unique** propose only if exactly one eligible cell disagrees with the pooled estimate. In **Uniform** choose uniformly among all eligible disagreements when possible. The two disclosures restrict eligibility to the given row or column. **Trust** always accepts a proposal without further outer reads. **Check** buys a fresh vote. Both use the fallback if there is no proposal.

The five settings in [the output](results.txt) are $(h,r,p,a,b)$, giving initial repetitions, check repetitions (zero for Trust), fallback repetitions, full-search slots on fallback and final slots on confirmation. The speculative inner estimates, first validation and confirmed retry use three copies per field or orientation. The fallback validation uses $p$ per orientation. Final attempts use five per field and five of one uniformly random orientation. Choose served subsets uniformly. All unserved rows get fair guesses. This tuning tests finite costs independently of the asymptotic repetition choices.

| Information | Proposal | Second list | 504 | 636 | 764 | 1660 |
|---|---|---|---:|---:|---:|---:|
| Hidden | Unique | Trust | 502.161066 | 479.846296 | 478.906358 | 478.906358 |
| Hidden | Unique | Check | 536.383040 | 489.028411 | 483.967740 | 483.025024 |
| Hidden | Uniform | Trust | 519.519823 | 508.530888 | 508.446845 | 508.446845 |
| Hidden | Uniform | Check | 506.373541 | 480.414960 | 478.786458 | 478.624034 |
| Row | Unique | Trust | 440.281510 | 431.993433 | 431.390481 | 431.390481 |
| Row | Unique | Check | 458.372653 | 441.468834 | 438.140689 | 437.500395 |
| Row | Uniform | Trust | 432.241339 | 428.775251 | 428.775251 | 428.775251 |
| Row | Uniform | Check | 449.479388 | 438.253940 | 435.768590 | 435.383783 |
| Coordinate | Unique | Trust | 417.467821 | 414.909778 | 414.909778 | 414.909778 |
| Coordinate | Unique | Check | 431.507264 | 423.480646 | 420.627869 | 420.627869 |
| Coordinate | Uniform | Trust | 423.946110 | 422.519799 | 422.507302 | 422.507302 |
| Coordinate | Uniform | Check | 432.252258 | 427.635398 | 427.405639 | 427.376266 |

| Control | 504 | 636 | 764 | 1660 |
|---|---:|---:|---:|---:|
| Frequency | 705.137159 | 612.934712 | 612.191055 | 612.191055 |
| Contrast | 583.807003 | 567.054176 | 566.998293 | 566.998293 |
| Independent seven-list menu | 523.497240 | 505.649621 | 504.958814 | 504.958814 |
| Unrestricted walk | 304.374876 | 300.686654 | 300.391987 | 300.364661 |
| Immediate guess | 1024 | 1024 | 1024 | 1024 |

Entries are maximum expected bills rounded to six places. We reoptimized [Frequency and Contrast](../247-formal/README.md#an-exact-finite-challenge) on the 3+1 split at distance one. They buy inner reads at two candidate gates on every row. The [independent seven-list menu](../223-formal/README.md) and [walk](../151-formal/README.md#exact-finite-checks) ignore sharing and have input-independent bills. The walk can react after each read, pays even for unfinished attempts and wins throughout with that additional feedback.

* Hidden Unique with Trust wins among these seven-list menus at 504 and 636. Uniform with Check overtakes it by just 0.119900 at 764, then by 0.282324 at 1660. Its winning settings there are $(5,7,5,3,3)$ and $(5,7,5,4,3)$, with peaks 718 and 803.
* Unique loses from checking at every tested cap and disclosure. Uniform gains from checking when both indices are hidden. With either index given, Trust beats Check for both proposal rules. Among the displayed schedules the coordinate helps more than the row.
* Each of the 56 optimizations has a unique minimizing tuple, including the two reoptimized controls. Several caps tie exactly. For example the coordinate-only Unique Trust plan $(3,0,5,4,2)$ reaches its best bill at peak 636 and retains it for the two larger caps. The tables compare restricted policies. Global finite optima, sharp asymptotic constants and any general ordering of the two disclosures by finite value remain open here.

### How to reproduce the count

By symmetry take common word zero and flip the first row in the first column. Permute rows or columns and XOR any fixed common word back in to obtain every other case. The estimators respect these operations in law, including ties and uniform service. Conditional on an outer assignment, a wrong gate never hits and a correct gate has the same inner hit probability for every inner word. A random final orientation gives a fair vote on a miss. Thus no averaging over a favorable inner input or action bit is needed.

[The program](check.py) counts four cell votes per column and a fair tie coin. It intersects row masks for agreement with the common estimate and, separately, agreement after one marked deviation is flipped. Every possible proposed cell gets one marked path. At final count $k>0$ divide marked mass by $k$ for Uniform. For Unique use it only at $k=1$. The independent count fixes a candidate cell in advance, splits the four votes in order, tracks correct rows explicitly and sums the row and column symmetry classes. Both agree on all 30 initial distributions, including the truth value needed for the fresh vote.

Propagate each possible check result. On confirmation use the [earlier conditional inner prices](../247-formal/README.md#candidate-and-bill-calculation). On fallback use the validation formulas above with $e=e_p$. Conditional on the number of rows correctly assigned the common gate, sum the two independent binomial counts of rejections on correct and incorrect gates. Each full search served costs 85 and saves $(1-e_5)^{16}(1/2-e_5)$ errors relative to guessing. Reprice winners by ordered votes, rejection masks and uniform subsets, checking both peaks and bills. The peak calculation includes the paid speculative list on rejection. Trust can reach fallback only with list two empty.

For the [standalone check](PROTOCOL.md#standalone-arithmetic-check) the proposal probability is **0.601200731**, confirmation **0.592594202**, joint confirmation and incorrect table **0.000504900**, and expected outer reads **164.208405117**. One independent public calculation agrees to nine places. A quick check on the joint event uses the fact that a Unique proposal reconstructs exactly the 32 initial cell majorities. Correct confirmation has probability $(1-e_5)^{32}(1-e_7)$.

## Verification boundary

* [Certificate.lean](Certificate.lean) proves the pooled error threshold, the fallback implication and certification with a correct common word and fresh vote. `ExceptionGate.gates` proves that all speculative inner reads use the correct gates upon confirmation under those conditions, using the original gated read definition.
* [Rescue.lean](Rescue.lean) proves the tag-zero rule, extracts distinct ordinary rows with actual inner or probe vote errors on fallback overflow, and bounds the seven list sizes in total for both branches, including a paid failed proposal. The count of first rejections is assumed at most $m$ as it is a subset of rows.
* [Axiom reports](axioms.txt) include the eight new theorems, each using a subset of `propext`, `Classical.choice` and `Quot.sound`. Policy timing, interpreting these deterministic statements under independent noise, the probability and expectation bounds, application of the earlier converse and all asymptotics are paper arguments. Exact rational enumeration is a separate synthetic check.

Use Linux Lean 4.34.1 with `leanchecker` on PATH, Python 3.10 or later, GNU `sha256sum` and a writable scratch `TMPDIR`. From the repository root run

```bash
bash research/adaptive_growth/259-formal/verify.sh
```

The [verifier](verify.sh) checks the [local manifest](SHA256SUMS) and [39 released inputs](PREVIOUS.sha256), builds 20 Lean modules with warnings fatal, replays each in the kernel and compares 72 axiom reports. It then reproduces ten earlier outputs and the new [results](results.txt) byte for byte. The last line should read `Single exception checks match`.
