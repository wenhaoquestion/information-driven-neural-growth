# Six batches recover the sequential order for a width-one edit

[Issue #127](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/127) · [Frozen protocol](PROTOCOL.md) · [Kernel proof of the fourth-batch alternative](Fork.lean) · [Exact costs](results.txt)

**Six is the smallest constant batch limit that attains order $d\log d$.** The fifth batch changes the optimal rate, but leaves a factor of order $\sqrt{d/\log d}$ over the fully sequential benchmark.

| Maximum batches on any path | Optimal worst-row expected bill | Reason |
|---|---|---|
| 3 | $\Theta(d^2)$ | [Released width-one bound](../103-formal/README.md) |
| 4 | $\Theta(d^2)$ | A final list can still face a completely unknown inner address |
| 5 | $\Theta(d\sqrt{d\log d})$ | On rejection, search nearby outer addresses in parallel |
| 6 or more | $\Theta(d\log d)$ | On rejection, restart with three reliable lists |
| Feedback after every read | $\frac83 d\log_7 d+O(d\ln\ln d)$ | [Released sequential bound](../115-formal/README.md) |

The sixth list lets the learner see its corrected outer address **before** buying inner measurements there. With only five lists the learner can hedge by buying inner measurements in many possible blocks at once. This can be exponentially expensive in the search radius. The upper bound prices that expense on rare branches. The lower bound shows why even policies that never produce an address estimate pay for the uncertainty.

## One structural decision

Use the [original columns](../67-formal/PROTOCOL.md). For integer $d\ge3$ let $n=2^d$, $M=2n$. Nature selects $(i,j,b)$ with $0\le i,j<n$ and $b$ a bit, before any private randomization.

* Address queries read a bit of $i$ or a bit of $j$ gated to one block $u$, zero when $i\ne u$. Complements are available. Width one allows singleton checks, duplicating fields.
* Each target $(u,v)$ and tag $0\le t<M$ has a pair of probes. Both read $b$ on target. Elsewhere they are complementary. The first reads zero outside block $u$. In that block at $j\ne v$ it reads bit $j-\mathbf 1_{\{j>v\}}$ of $t$, low bit first with zero padding. Tag zero thus gives $(0,1)$ on every miss.

The $2T$ original binary labels have sum $S$ and threshold $T=d+nd+n^2M$. Each pair contributes one except the $M$ matching pairs, each contributing $2b$. Enabling a specified residual unit changes prediction zero to one and saves $y-1/2$ per label $y$ under half squared loss. Total saving is $S-T=(2b-1)M$. Decide zero to keep, one to enable.

Each list is committed before any of its replies arrive. Each copy costs one and flips independently with probability $1/8$. A private seed can jointly randomize lists, stopping and the decision. Stop freely between lists. For a policy buying $Q$ copies and outputting $\hat b$, write

$$
B=\max_{i,j,b}\mathbb E[Q+2n\mathbf 1_{\{\hat b\ne b\}}\mid i,j,b].
$$

Let $B_m(d)$ be the infimum over policies with at most $m$ batches on **every** path. Empty lists can pad stopped histories. The table concerns orders as $d$ grows, with no claim that six attains the sequential leading constant. It prices observations for one decision with free computation, storage and sensor availability. Training effects and physical costs of wiring the menu remain outside this model.

## Constructive bounds

Write $p_\ell$ for the error of a majority of $\ell$ independent reads, for odd $\ell$. If $Z$ is the flip count then $\mathbb E 7^Z=(7/4)^\ell$, so

$$
p_\ell=\sum_{v>\ell/2}^{\ell}{\ell\choose v}7^{\ell-v}8^{-\ell}
\le (\sqrt7/4)^\ell < 2^{-\ell/2}.
$$

Set $R=2d+1$ and $q=p_R<1/n$. A reliable three-list policy uses $R$ copies per outer bit, then $R$ per gated inner bit in the decoded block, then $R$ copies of the first tag-zero probe at the decoded pair. Take majorities throughout. It pays $R^2$ reads and errs with probability at most $(2d+1)q$ by considering the first mistake. This already gives the four-batch upper bound.

### Initial test for both longer schedules

1. Buy $h$ copies per outer bit and form a majority estimate $c$ of the block.
2. Buy $h$ copies per inner bit in block $c$ and estimate the inner address.
3. At the resulting pair buy $r$ copies of **each** tag-zero orientation. Take separate majorities. On agreement stop with that decision. On disagreement enter the specified fallback.

Take $h,r$ odd. Put $p=p_h$, $e=p_r$, $a=(1-p)^d$ and $f=2e(1-e)$. The estimated pair is correct with probability $a^2$. On the correct pair disagreement has probability $f$. On a wrong pair agreement has probability $f$, split equally between the two decisions. The unconditional probabilities of rejection and wrong agreement are

$$
D=a^2 f+(1-a^2)(1-f),\qquad W=a^2e^2+(1-a^2)e(1-e).
$$

Thus $D\le 2dp+2e$ and $W\le e$. A wrong agreement is a paid mistake. Disagreement reveals neither which estimate failed nor even whether there was an address error. The first three lists always cost $2dh+2r$.

### Six batches

On rejection run the reliable three-list policy from scratch with fresh noise. This branch costs another $R^2$ and has at most $(2d+1)q$ conditional error. Use $r=R$ and the least odd $h\ge4\log_2 d$. Then $p\le d^{-2}$, $D=O(1/d)$ and

$$
B\le 2dh+2R + D R^2 + 2n\big(W+D(2d+1)q\big)=O(d\log d).
$$

This uses at most six lists even after a false rejection. The [fully sequential lower bound](../115-formal/README.md) applies to every batched policy because a sequential learner can execute each committed list while ignoring intermediate feedback.

### Five batches

Let $s=\sqrt{d\log_2 d}$ and $k=\lceil d/s\rceil$. Keep $r=R$ and take the least odd $h\ge8s$. On rejection use the original center $c$.

4. In **one** list buy $R$ fresh copies per outer bit and $R$ copies of every gated inner bit in every block within Hamming distance $k$ of $c$. This list depends only on the earlier transcript. Use the fresh outer estimate if inside that ball, otherwise use $c$. Decode the inner estimate already bought in the selected block.
5. Buy $R$ copies of the first tag-zero probe at that pair and return its majority.

The ball has size $V_k=\sum_{t=0}^k {d\choose t}\le 2d^k\le2^{1+2s}$. Here $k\log_2 d\le s+\log_2 d\le2s$. The extra fee is $F_k=R(d(1+V_k)+1)$, paid even when the fresh estimate lies outside. Since $p\le2^{-4s}$, the expected addition $DF_k\le(2d\,2^{-4s}+2^{1-d})F_k$ tends to zero.

If $T_c$ counts the initial outer errors, independence and a union bound over sets of $k+1$ errors give

$$
\Pr(T_c>k)\le(dp)^{k+1}\le2^{-3s(k+1)}\le2^{-3d}.
$$

Charge this probability in full, without assuming independence from rejection. When $i$ lies in the ball, correct fresh outer bits, correct inner bits at $i$ and a correct final majority suffice. Thus

$$
B\le 2dh+2R+DF_k+2n\big(W+2^{-3d}+D(2d+1)q\big)=O(ds).
$$

The fourth list can be very long. Its small expectation relies on the price being assessed **on the same path** as the rejection.

## Lower bounds without assuming reconstruction

The obstruction is a history that looks cheap on a sparse inner address. We use its real replies for two batches and change the third batch's reply law. This lets us compare one history with many untouched blocks **before** the learner sees batch four. The changed experiment is an analysis device. The prices below are charged only on legal rows.

### What one list can still do

Suppose the true block $u$ was untouched by all gated queries and probes so far. Conditional on this block and the history, an initially uniform inner address and independent fair bit retain their prior law. Indeed all earlier replies are independent of them. For a final list of length $l$ let $h'$ count distinct inner targets probed in this block. At all other targets the two values of $b$ have the same final reply law. Even using every final answer, the expected remaining bill is at least

$$
l+n(1-h'/n)\ge n.
$$

This includes an empty final list. [Feedback.lastList](Transfer.lean) proves this inequality with all noisy final answers and an arbitrary decision rule, using $2\cdot8^l$ to clear the bit and noise denominators. If the penultimate list also misses $u$, the same statement holds after **each** of its possible reply strings.

### A reference law that keeps the first three lists short

It suffices to consider finite $B$ and sufficiently large $d$. Freeze the private seed when comparing histories, then integrate it with its original law. Assign each query its block, assigning global bits dummy owner zero as in the [released owner map](../67-formal/Nested.lean). Avoiding this enlarged owner set suffices for the preceding argument.

Draw $i$ uniformly. Independently choose a position $p_0$ uniformly from $\lfloor d/2\rfloor,\ldots,d-1$. Use the anchor row $(i,2^{p_0},0)$ in batches one and two. In batch three use the following **idle** answers before noise. Keep the outer bits of $i$ and their complements. Set every gated field to inactive, and every probe to its orientation (zero for the first, one for the second). Flip all replies independently as usual. Denote the resulting law by $P_*$. Choices and stopping always follow the policy.

Let $Q_3$ be total fees through three batches and let $A$ count noiseless disagreements of this reference transcript with using the idle rule at $i$ throughout. On a realized history use the same lists in the comparison. Put

$$
X=\max\{1,\lceil8B/d\rceil\}.
$$

With probability at least $1/2$ under $P_*$, the following three conditions hold together, provided $B\le n/4$.

* **Batch one misses owner $i$.** Failure probability is at most $B/n$ since the first list depends only on the seed and is independent of the uniform anchor block.
* **$Q_3\le dX$.** The third list is committed before its replies. Its length and all earlier fees therefore have the same joint law as on the actual anchor mixture. Markov bounds failure by $B/(dX)\le1/8$.
* **$A\le2X$.** On the first miss, batch one contributes zero disagreements and batch three always contributes zero. Given the seed, $i$ and first transcript on that miss, batch two is fixed and $p_0$ still uniform. Each gated occurrence can differ from idle for at most one position $p_0$. The same holds for each probe. Indeed $2^{p_0}\ge d+2$ eventually, so every off-target tag index is beyond the tag's available bits, by [tailProbe](../91-formal/Geometry.lean). Only a matching target could differ. Thus the expected damage multiplied by the first-miss indicator is at most $2B/d$, counting repeats. The chance of a first miss with $A>2X$ is at most $B/(dX)$.

Call this intersection good. Its conditions are known for the analysis once the third list is chosen. The learner receives no such flag.

### Transfer to a layer of alternative blocks

At a fixed good history concatenate the first three lists into $P$ and their replies into $y$. Conditional on the seed and anchor choices let $w_*$ be the reference likelihood of $y$ times $8^{|P|}$. Each match contributes 7 and each flip 1. For each possible row the same $y$ forces the same lists and stopping, so the comparison uses exactly this denominator despite adaptivity.

For $1\le t\le d$ take the complete Hamming layer of $N_t={d\choose t}$ blocks $u$ at distance $t$ from $i$. Optionally append a further list $E$ **for excluding owners only**, without including any replies from it. Suppose $4(|P|+|E|)\le N_t$. Let $w_u$ be zero if either list names $u$, and otherwise the scaled likelihood of $y$ at block $u$. On untouched blocks that likelihood is identical for every inner address and decision bit.

Count outer reads in $P$ whose positions differ between $i$ and $u$, with repetitions, as $\Delta_u$. Each position differs on fraction $t/d$ of the complete layer. Thus $\sum_u\Delta_u\le N_t tX$. At most one fourth of the layer has $\Delta_u>4tX$, and at most one fourth is named by the lists. For at least half the layer the true noiseless replies at $u$ are idle there, and differ from the reference on at most $2X+4tX$ occurrences. A change of one binary channel input can reduce likelihood by a factor at most seven. Therefore

$$
\frac{1}{N_t}\sum_u w_u \ \ge\ \frac{w_*}{2\,7^{(2+4t)X}}. \tag{1}
$$

[Feedback.transfer](Transfer.lean) checks the likelihood comparison for the original columns. [Feedback.incidence](Fork.lean) sums the per-coordinate incidence bound. [Feedback.layerMass](Layer.lean) proves (1) by integer arithmetic.

**Why this pays on actual rows.** For each fixed $t$, draw the same independent anchor indices as auxiliary variables, then choose $u$ uniformly from that layer and the real inner address and bit uniformly and independently. This is a valid row mixture before private coins. Its expected bill is at most $B$. At each history (1) lower-bounds the mixture's probability mass on untouched blocks relative to the reference. Divide by $8^{|P|}$ and sum over the chosen histories, then average over the seed and anchor indices. The owner exclusions may depend on the history because they only discard nonnegative contributions. The layer distribution itself stays fixed. We will use separate inequalities under two such mixtures, without selecting nature's row after seeing a transcript.

### Four batches

For $t=2$, write $N={d\choose2}$. If $4dX\le N$, use (1) with $E$ empty and apply the last-list bound. Good histories have reference probability at least $1/2$, so

$$
B\ge \frac{n}{4\,7^{10X}}.
$$

For large $d$, if $X\le d/128$ the size and $B\le n/4$ conditions hold, and this floor grows exponentially since $7<2^3$. Yet $B\le dX/8$ would be polynomial. Hence $X>d/128$ eventually and $B=\Omega(d^2)$.

### Five batches

Keep the distance-two layer and add the layer of **exact** distance $k=\lceil d/s\rceil$, of size $V={d\choose k}$. This $V$ counts just the boundary, whereas $V_k$ in the construction counts the whole ball. Suppose $4dX\le N$, $8dX\le V$ and $B\le n/4$. At a good history let $l$ be the length of the committed fourth list.

* For $l\ge V/8$, use the near layer with $E$ empty. Charge the fourth list itself. Its fee on the transferred mass is at least $V/8$ irrespective of replies or subsequent decisions.
* For $l<V/8$, use the distance-$k$ layer, taking the entire fourth list as $E$. Now $4(|P|+l)\le V$. The surviving blocks have been missed through four lists. Every fourth reply string there leaves a uniform inner address and fair bit, so the last-list bound pays at least $n$ in expectation.

[Feedback.fork](Fork.lean) proves the resulting alternative between a fourth fee weighted by near-layer likelihood and surviving likelihood on the larger layer. At least one of these two classes of good histories has reference probability at least $1/4$. Summing (1) on that class gives

$$
B\ge\min\left\{\frac{V}{64\,7^{10X}},\quad
                 \frac{n}{8\,7^{(2+4k)X}}\right\}. \tag{2}
$$

For large $d$, $k\le\sqrt d$ and $k\le2d/s$. The binomial product gives $V\ge(d/k)^k\ge 2^{s/2}$. If $X\le s/256$, all size conditions hold eventually. The first denominator's power of seven is at most $2^{30s/256}$, and the second at most $2^{(6s+24d)/256}$. Both terms in (2) exceed every polynomial eventually, contradicting $B\le dX/8$. Hence $X>s/256$ eventually. Since $X\le1+8B/d$, we obtain $B=\Omega(ds)$ uniformly over policies.

The two layers serve different purposes. A nearby block makes paying for a huge search consequential even after rejection. A farther layer supplies enough alternatives that a short search leaves many blocks with no inner information. This argument covers randomized stopping, unequal list lengths and guesses without reconstruction.

## Exact policy bills

The fallback need not behave like an independent restart at five batches. Its center is correlated with the fact of rejection. The following joint calculation retains that dependence.

Let $g=(1-q)^d$ and $C_k(x)=\Pr(\operatorname{Bin}(d,x)\le k)$. Write $J$ for the joint probability of rejection and a correct fallback address pair. In six batches $J=Dg^2$. For five, split rejection at distance zero from rejection at distances one through $k$.

$$
D_0=a^2 f+a(1-a)(1-f),\qquad
D_+=(C_k(p)-a)(1-f).
$$

If the center is right, an out-of-ball fresh estimate also selects the correct block. For a wrong center inside radius $k$ only the exact fresh block works. Outside the radius the policy cannot reach the true block. The fresh inner estimate at the right block succeeds with probability $g$. Thus

$$
J=g\big[g(D_0+D_+)+(1-C_k(q))D_0\big].
$$

Let $F=R^2$ or $F_k$ as appropriate. Expected reads are $L=2dh+2r+DF$. The fallback's final first probe is noiselessly zero on any missed target. The two bills by true bit are therefore

$$
L_0=L+2n(W+Dq),\qquad
L_1=L+2n\big(W+Jq+(D-J)(1-q)\big)\ge L_0.
$$

The larger value is the worst bill because the probabilities are independent of the particular addresses.

### Finite results

The [exact fractions](results.txt) include fees, wrong agreements, false rejections and both bit values. Below, “order” uses the analytic parameters above. “Best” minimizes over the [frozen](PROTOCOL.md) grid of odd $h,r\le R$ and, at five batches, all $1\le k\le d$. All bills in the tables are rounded to five decimals.

| Depth | Batches | Setting | $(h,r,k)$ | Extra reads if rejected | Worst bill |
|---:|---:|---|---|---:|---:|
| 4 | 6 | Fixed and best | (3,3,–) | 81 | 57.37634 |
| 4 | 6 | Order | (9,9,–) | 81 | 91.99897 |
| 4 | 5 | Fixed | (3,3,2) | 441 | 176.10507 |
| 4 | 5 | Order | (23,9,2) | 441 | 204.20561 |
| 4 | 5 | Best | (5,5,1) | 225 | 82.92011 |
| 8 | 6 | Fixed | (3,3,–) | 289 | 211.05149 |
| 8 | 6 | Order | (13,17,–) | 289 | 243.93374 |
| 8 | 6 | Best | (7,7,–) | 289 | 156.82282 |
| 8 | 5 | Fixed | (3,3,2) | 5185 | 2680.28409 |
| 8 | 5 | Order | (41,17,2) | 5185 | 690.72658 |
| 8 | 5 | Best | (9,9,1) | 1377 | 222.13657 |

| Depth | Guess | Reliable three-list fallback alone | Released three, width one | Released three, paired width two | Released sequential restart |
|---:|---:|---:|---:|---:|---:|
| 4 | 16 | 81.70628 | 42.51286 | 44.01032 | 30.26278 |
| 8 | 256 | 289.60928 | 229.81436 | 177.05978 | 75.09117 |

The [three-batch controls](../103-formal/results.txt) pay 33 and 113 reads respectively, with the earlier randomized decoding ties preserved. The paired control uses wider measurements. The [sequential restart](../115-formal/results.txt) uses its best reported family settings and allows unbounded rounds. The other released depth-four controls, including overlapping checks, even masks and full width, are retained in the exact output.

All four grid minima are unique, across 25 and 100 settings at depth four and 81 and 648 at depth eight for six and five batches respectively. The finite minimax values remain open. At depth four even guessing beats all tested schedules. At eight the best five-batch grid entry beats the released narrow control but loses to paired measurements. The best six-batch entry beats both. The five-batch order construction is costly at both depths. At eight the fixed five-batch setting pays 5185 extra reads with probability about 0.504, pushing its bill above ten times the cost of guessing.

For a direct payment check, at depth four with $h=r=3$ and six batches, $p=e=11/256$, $q=333166/8^9$. The disagreement probability is about 0.329778. The first three lists cost 30 and the fallback adds 81 on rejection. Thus expected reads are about 56.711985, with worst bill 57.376337. An independent calculation of the [public question](PROTOCOL.md#public-calculation-for-independent-checking) agreed on all three values to six decimals.

[check.py](check.py) checks these formulas using the released depth-four matrix, including inactive gates. It visits all 512 rows and 256 initial address estimates per row. It sums the fresh outer outcomes and their selected gated outcomes from the row bytes, including returns to the original center. It groups equivalent histories and verifies the resulting signatures within each bit value before summing all four validation-majority outcomes. The 126 distinct settings include one analytic setting outside the grid. Depth eight uses the symmetric formulas. A separate ten-bit example enumerates 128 reply histories on layers of 45 and 210 blocks and checks incidence, retained counts and likelihoods.

## Prior work and interpretation

[Goyal and Saks](https://toc.cs.uchicago.edu/articles/v006a006/) show that linear-query noisy OR needs at least order $\log^* n$ parallel rounds. Here the inputs lie on a promised set and a wrong action carries an explicit price. The hard histories involve gated addresses and a final action. A bound for OR does not price these histories.

[Scarlett, Algorithm 1](https://arxiv.org/pdf/1803.05099#page=6) refines partial recovery by addressing two kinds of errors in one jointly chosen stage of noisy group tests. The timing issue also arises here. Buying fresh outer bits and then choosing a gated block from their replies would consume **two** lists before the final probe. The ball construction pays for every candidate block in advance instead. It needs no pooled tests, no correct-address signal and no information about which error caused rejection.

For the structural adaptation question, even the same fixed measurement menu can give different orders of cost depending on when a learner is allowed to change its next purchase. Wide sensing still supports linear cost in the [three-batch comparison](../103-formal/README.md). The six-batch result recovers what width one can achieve with unrestricted feedback. It leaves open how much flexibility is worthwhile under a price for elapsed rounds or a hard cap on purchases per path.

## What the kernel checks and how to replay it

[Transfer.lean](Transfer.lean), [Layer.lean](Layer.lean) and [Fork.lean](Fork.lean) prove the final-list price and the finite likelihood bounds for any lists meeting the stated damage, size and incidence hypotheses. `Feedback.fork` is a statement at a fixed three-batch history. It permits the next list to depend on that history. The construction of the sparse reference distribution, symmetry of complete Hamming layers, passage from scaled weights to policy expectations, averaging over histories and seeds, the order estimates and the upper bounds are paper arguments. The finite replays are exact synthetic calculations.

Use Lean 4.34.1 with `leanchecker`, Bash, GNU sha256sum and Python 3.10 or later. Set `TMPDIR` to writable scratch storage and run from the repository root.

```bash
bash research/adaptive_growth/127-formal/verify.sh
```

The [script](verify.sh) checks the [manifest](SHA256SUMS) and [released input hashes](PREVIOUS.sha256), using sibling directories or the pinned base `87e24aac527287f7ee4707f750c0465cb282feca` for a sparse checkout. In fresh storage it builds nine modules with warnings fatal, replays each through `leanchecker`, compares the [27 axiom reports](axioms.txt) including nine new ones, reruns both released controls and compares all three result files exactly. The reports use subsets of `propext`, `Classical.choice` and `Quot.sound`. Tested on Linux with Python 3.12.3.
