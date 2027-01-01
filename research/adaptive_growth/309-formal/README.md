# When advice arrives too late to save a purchase

[Issue #309](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/309) · [Frozen protocol](PROTOCOL.md) · [Resampling](Resample.lean) · [Exposure](Deadline.lean) · [Exact checks](results.txt)

**The last working boundary is after list four.** With the same number of labels, balanced coordinate groups can wait until then, while balanced row groups need the message by the end of list one. Missing the fifth purchase raises the required number of labels from order $M$ to order $M^2$. Missing the sixth makes even exact disclosure of the exceptional cell too late.

## Model and theorem

Use the [seven-list decision](../297-formal/README.md#decision-and-result) with

$$
d\ge3,\quad \ell=\ln d,\quad n=2^d,\quad m=\lceil d/\ell\rceil,\quad
L=d^{3/4},\quad M=d^{1/8}\sqrt\ell,\quad j=L/\sqrt{d\ell}.
$$

Fix a deterministic partition of the $md$ cells. Nature chooses a common $d$-bit outer word $A$ copied to all $m$ rows, **exactly one** flipped cell, and arbitrary $d$-bit inner words and action bits. Nature moves before private coins. Only the class of the flip is supplied. The learner knows the partition from the start. At boundary $k$ the label arrives after all replies to list $k$ and before committing the next purchase. Zero is advance notice, seven is decision only. No common word is disclosed.

Use all [original columns](../67-formal/PROTOCOL.md). Each read names one row. With outer word $i$, inner word $v$ and action $y$, words viewed as integers in $[0,n)$, it buys

* one outer bit, an inner bit gated by block $u$ (zero unless $i=u$), or a global complement of either field, or
* a probe with block $u$, target $z$, orientation $f$ and tag in $[0,2n)$. The answer is $y$ at the pair, $f$ outside the block and, inside on a miss, $f$ XOR bit $v-\mathbf1_{\{v>z\}}$ of the tag, low bit first with zero padding.

Each occurrence costs one and flips independently with probability $1/8$. Commit each global list before its replies. Allow private mixtures, early inference, adaptive allocation from completed lists and arbitrary decisions. Empty lists count. Return all actions within seven lists, including on overrun. For reads $Q$ and mistakes $H$ require

$$
K=O(d^2j),\qquad \Pr_x(Q>K)\le e^{-L}\ \text{on each legal input},\qquad
B=\max_x\mathbb E_x[Q+2nH]=O(md\ell)=O(d^2).
$$

This reserve matches the [advance full-disclosure order](../284-formal/README.md). The action is whether to enable a proposed residual unit. A change from zero to one saves the binary label minus $1/2$ under half squared loss. Complementary pairs cancel and each of the $2n$ matching probe pairs saves $2y-1$. We price evidence for those specified structural decisions. The game does not measure training performance.

**Theorem.** The smallest achievable label counts and the results at exactly $\lceil M\rceil$ balanced groups are as follows. In a coordinate partition the message specifies a group of columns across every row. In a row partition it specifies a group of rows across all columns.

| Boundary $k$ | Fewest labels in order | Balanced coordinates | Balanced rows |
|---|---:|---:|---:|
| 0 or 1 | $\Theta(M)$ | Yes | Yes |
| 2, 3 or 4 | $\Theta(M)$ | Yes | No |
| 5 | $\Theta(M^2)$ | No | No |
| 6 or 7 | Impossible even with $md$ | No | No |

Earlier release can simulate later release by withholding the message internally. [The early lower bound](../297-formal/README.md) therefore requires $\Omega(M)$ labels throughout. With no message the [hidden reserve](../284-formal/README.md) is $\Theta(d^{37/16}/\ell^{1/4})$. The new lower bounds below allow **arbitrary** partitions at five and six. The earlier failure at two is specific to the balanced row comparison.

### The two purchases that use a coordinate label

Write $p=\sqrt{d\ell}$, $r=L/\ell$ and $s=d/p$. Think of three limits on numbers of rejected rows, of orders $r,s,j$. In list five a diagnostic narrows the outer search to order $s$ rows. In list six a separate retry leaves order $j$ unresolved rows. The gate of each such row still needs an inner estimate in case verification fails.

| Release | Factor narrowing search in five $a$ | Factor narrowing gates in six $b$ | Outer exponent $P=aL$ | Rough repetitions in six, in order |
|---|---:|---:|---:|---:|
| After four, $\lceil M\rceil$ coordinate groups | $M$ | $M$ | $ML$ | $M$ |
| After five, $\lceil M^2\rceil$ coordinate groups | $1$ | $M^2$ | $L$ | $M^2$ |

In both cases $ab=M^2=d\ell/L$. The fifth list determines how rare a large final search can be. That rarity determines how many inner words the last list can afford to try. A label arriving after five can still narrow the gates, but it cannot reduce the cost of the outer search already bought. The converse quantifies this loss without presuming that a policy tries to identify the flip.

## Constructions

### Row groups after one

The [early weighted schedule](../297-formal/README.md#sufficiency-for-irregular-classes) buys the same outer fields on every row in list one, independent of the label. At boundary one the learner can form its proposal from the stored replies and the now known class, then run the rest of that schedule unchanged. Each balanced row class has at most $\lceil m/\lceil M\rceil\rceil d=O(md/M)$ cells, as required by that proof. This simulation preserves the entire purchase and loss law. In particular, list **two** can still assign extra copies to the rows in that class.

### Coordinate groups after four or five

Use the table's $a,b,P$ and split the coordinates into $\lceil b\rceil$ groups as evenly as possible. Write $[x]$ for the least odd integer at least $64x/\ln(4/\sqrt7)$ and $t=[d]$. An independent majority on $[x]$ copies has error at most $e^{-64x}$ by Markov applied to $7^F$ for flip count $F$. Use fresh copies throughout.

To validate a pair take $t$ copies of each orientation with zero tag. Equal majorities settle the action and unequal votes reject. Correct votes agree exactly at hits. A final probe uses $t$ copies of orientation zero. Call the pooled word below the common gate.

1. Buy $[\ell]$ copies of every outer cell. Pool the cell majorities by coordinate across rows with fair ties. Propose a flip only if exactly one cell in the **whole table** disagrees with the pool.
2. On every row at the common gate buy $[\ell]$ copies per inner bit. If there is a proposal, simultaneously buy $t$ new copies of that outer cell. Confirm if its majority disagrees with the pool. Write $I$ for no confirmation.
3. Validate every pair from two and set $R$ to the rejections. On $I$ also buy $[j\ell]$ copies per inner bit on all rows at the common gate.
4. On $R$ buy $[p]$ copies per inner bit at the common gate. On $I$ also validate the extra estimates from three, calling their rejections $S$. These diagnostic validations settle no actions. Otherwise take $S$ empty.
5. Validate the attempts from four to get the rejections $U\subseteq R$. On $I$, simultaneously search on $S$ with $[P]$ copies per outer cell in the **disclosed group** for $k=4$, or in **all columns** for $k=5$. Propose only a unique disagreement with the pool among purchased cells. This search uses $S$ before $U$ is known.
6. With early confirmation buy $t$ copies per inner bit at the certified gates on $U$. On $I$ with a new proposal, verify the proposed cell as in two and buy the same dense estimates on $U$ at its predicted gates, all simultaneously. On **every** path in $I$ also buy, for each row of $U$, $t$ copies per outer bit and $[b]$ copies per inner bit in the common gate and each neighboring gate indexed by the disclosed group. The group is now known in both cases.
7. With either confirmation take a final probe per pair from the corresponding dense estimates on $U$. With neither confirmation (event $J$), use the new outer estimate for each such row to choose its rough inner estimate. Validate every target in the ball of radius $u=\lceil P/\ell\rceil$ about that estimate. Choose the first agreement in lexicographic order. Guess fairly if the gate was unavailable or no target passed.

Only the main validations in three and five settle earlier actions. Rows are served in increasing order, and all simultaneous attempts can use separate purchases. No attempt is dropped on overrun.

### Accounting on all paths

Exclude an incorrect pool or any incorrect $t$-vote. A pooled error needs at least $m/2-1\ge m/6$ erroneous votes in a column. Even if the final search tests every inner word, conditioning before fresh purchases and taking a union bound gives excluded probability at most

$$
\eta=d\,2^m e^{-64m\ell/6}+O(m(n+d)e^{-64d})=o(1/(nm)).
$$

Off this event a confirmation certifies all gates by uniqueness of the flip. The exceptional row always rejects at the common gate. Each ordinary rejection needs an error on an inner bit.

Reserve for $|R|,|S|,|U|$ at most $1+\lceil r\rceil,1+\lceil s\rceil,1+\lceil j\rceil$ respectively and $J$ absent. For each $(v,x)=(r,\ell),(s,j\ell),(j,p)$ the corresponding limit can fail off the exclusion only if at least $\lceil v\rceil$ ordinary rows have errors in the potential inner estimates on that attempt. Draw these independently in advance even for skipped purchases. The probability is at most $(md\,e^{-64x})^{\lceil v\rceil}=o(e^{-L})$ because $vx=L$. This requires no independence between the rejection sets. On $I$ off the exclusion $S$ contains the exception. The list-five search includes its column in either schedule. Correct search votes then give a unique correct proposal which passes, so

$$
\Pr(J)\le\eta+md\,e^{-64P}=o(e^{-L}).
$$

Up to fixed factors the non-ball purchases cost at most

$$
\begin{aligned}
&md\ell+mt+t+|R|(dp+t)+|U|dt\\
&+\mathbf1_I\big(md j\ell+mt+|S|(d/a)P
 + |U|(dt+d(1+d/b)b)\big).
\end{aligned}
$$

The terms include verification of proposals and full speculative work. Rounding changes only constants since $a,b=o(d)$. Use

$$
rdp=d^2j,\qquad s(d/a)P=d^2j,\qquad j d (1+d/b)b=O(d^2j).
$$

Choosing an integer $K$ to cover the count limits gives the required order. The three count failures, $J$ and the exclusion together cost below $e^{-L}$ for large $d$.

With perfect initial estimates there is a correct proposal, so $\Pr(I)\le md e^{-64\ell}+e^{-64d}$. Outside probability $\eta+md e^{-64\ell}$ there is at most one row each in $R,U$. Thus the non-ball charge has mean $O(d^2)$, since its unrestricted maximum is $O(d^5)$. On $J$ the extra charge is bounded by $2mt(u+1)d^u\le2mt e^{2P}$ eventually. Multiplying by the bound on $\Pr(J)$ gives $o(1)$ even counting every excess purchase, since $P=o(d)$. At the true gate the probability of more than $u$ erroneous rough bits is at most

$$
2^d e^{-64bu}\le2^d e^{-64d}
$$

by $bP=d\ell$. Use potential estimates without conditioning on $J$. Outside the exclusion and these failures, final searches include the true pair and accept only the correct action. The expected mistake charge is at most $2nm(\eta+m2^d e^{-64d})=o(1)$. For finitely many smaller dimensions guessing immediately is absorbed by the asymptotic constant.

## Converse

Suppose $B\le C d^2$ and $K\le C d^2j$ with fixed $C$. We give three contradictions. At five it suffices to exclude a subsequence with label count $h=o(M^2)$ to get the order lower bound. At six we may grant the entire cell. At boundary two we consider $\lceil M\rceil$ balanced groups of rows.

### Resampling inside a class

On any set of $N$ possible cells partitioned into $c$ nonempty classes, draw $G$ uniformly and then draw $F$ uniformly from its class, **including $G$**. For any fixed cell $f$ in a class of size $v$, there are $v$ choices of $G$ contributing $1/(Nv)$ each. Thus $F$ is marginally uniform. For a nonnegative cost $Z(g,f)$, if for every $g$ the sum over $f$ in its class is at most $W$, then

$$
\mathbb E Z(G,F)
=\frac1N\sum_{\mathcal B}\frac1{|\mathcal B|}
 \sum_{g\in\mathcal B}\sum_{f\in\mathcal B} Z(g,f)
\le \frac{cW}{N}.
$$

This allows purchases that depend arbitrarily on $G$. If the cost depends only on $F$ the exact average is the uniform one, with no class factor. These are [Delayed.informed and Delayed.before](Resample.lean), with probabilities cleared by a common multiple of the nonempty class sizes. Coincidences matter for singleton classes. The proof uses the uniform marginal through buying five and the class bound through buying six.

### The three information patterns

Choose a pool of rows and nested uniform subsets $R\supset S\supset U$ in it with sizes

$$
|R|=\lfloor\epsilon r\rfloor,\qquad
|S|=\lfloor\delta s/\rho\rfloor,\qquad
|U|=\lfloor\gamma j\rfloor.
$$

These are reference draws, independent of the learner. They do not describe the learner's rejection sets. Use small fixed positive constants, chosen below. The pool has size $\Theta(m/\rho)$ and $j=o(s/\rho)$, $s=o(r)$, $r=o(m/\rho)$ in each case. The resampling universe is the $N=|U|d$ cells of $U$. Use the following rules.

| Boundary under test | Pool | $\rho$ | Classes for resampling | Upper bound $c_*$ on their count |
|---|---|---:|---|---:|
| 2, balanced rows | Uniformly chosen row group | $M$ | One, all have that row label | 1 |
| 5, arbitrary partition | All rows | 1 | Restrict partition to $U$, discard empty classes | $h=o(M^2)$ |
| 6, exact cell | All rows | 1 | One, so $G,F$ are independent given $U$ | 1 |

In the reference give the label of $F$ at the specified boundary. At two and five it equals the label of $G$. At six they can differ. The crossing comparison with $G$ ends **before** that disclosure. The reference after six and the legal laws pricing the last purchase and mistake all disclose $F$ itself in that case.

Choose a further uniform cell $E$ in the whole table, independently of all selections. Its label may differ even at two, since it will only price purchases through two. All draws, including the common word $A$ chosen uniformly and independently, precede private randomization.

### Reply tables and legal comparisons

Use high inner words, integers at least $d+2$, so even tagged probe misses return the orientation since the tag index exceeds $d$. For $D_0=\lceil d/2\rceil$, a small word has four uniform ones among its highest $D_0$ bits. All are high eventually. At each row independently draw four independent small words $x,y,z,w$. A specified position is one with probability at most $4/D_0$, and a specified target occurs with probability at most $1/\binom{D_0}4$.

For a reference transcript use the following tables, always with action zero. Idle means the specified outer word with inactive inner gates and probe answers equal to orientation. Preserve field complements and the original noise. Unmentioned inner words remain as in the preceding table.

| List | Outer table | Inner replacements |
|---|---|---|
| 1 | $A$ with flip $E$ | $x$ everywhere |
| 2 | $A$ everywhere | None |
| 3 | $A$ everywhere | $y$ on $R$ |
| 4 | $A$ everywhere | $z$ on $S$ |
| 5 | $A$ with flip $G$ | $w$ on $U$ |
| 6 | $A$ with flip $F$ | Idle on the row of $F$ |

The row of $G$ uses $w$ in six unless it is the row of $F$, in which case it is idle. Only the reference uses changing inputs, temporary all-equal tables or idle answers. Every tail and bill comparison uses one fixed legal input with its own correctly timed message.

Stop the reference just before a first cumulative crossing of $K$ through **purchase six**. Pad early stopping by empty lists. For fixed draws and private seed compare on the same replies. If the disclosed labels up to commitment agree and $X$ noiseless bits already received differ, the reference probability of the prefix is at most $7^X$ times the legal probability. This follows occurrence by occurrence from the two channel probabilities. A crossing is determined before its list replies. For a specified legal law the reference probability of crossing with distance at most $L/(3\ln7)$ is thus at most $e^{-2L/3}$ by summing disjoint first crossings and averaging. We will also use the [paid prefix comparison](../284-formal/README.md#how-the-converses-transfer-a-purchase) for the full length of seven.

Discard paths on which a fitting first list names $A$ or any one-bit neighbor in a gate or probe. Before any message this costs at most $(d+1)K/n=o(1)$ since $A$ is uniform. On a first miss no inner word has affected the first replies. A first list already crossing is covered by the empty-prefix comparison.

### Paying for purchases through six

The law of the first two purchases is the legal list-one law. Even at boundary two only the first replies are available when buying two. Thus the combined expected length counted while fitting is at most $B$. For the crossing comparison use the legal list-five table with flip $G$ from the start. Pass through each intervening replacement up to that table, overcounting any cancellations. A change before list $i$ can charge only lists through $i-1$. Let $X$ be the total charges on fitting purchases through five, omitting discarded first touches. Up to absolute factors the means are bounded as follows.

| Change | Purchases charged | Mean bound |
|---|---|---:|
| Remove $E$ | 1 | $B/(md)$ |
| $x$ to $y$ on $R$ | 1–2 | $B\,\lvert R\rvert/(dm)$ |
| $y$ to $z$ on $S$ | 1–3 | $K\,\lvert S\rvert\rho/(dm)$ |
| $z$ to $w$ on $U$ | 1–4 | $K\,\lvert U\rvert/(d\lvert R\rvert)$ |
| Introduce $G$ | 1–4 | $K/(d\lvert R\rvert)$ |

For the first line only an outer field can change on the first miss, and $E$ was independent of the purchase. For the next three lines the probability of a changed inner field per selected row is $O(1/d)$ by the small-word incidences. A probe requires hitting one of the two small words, at most $2/\binom{D_0}4$ even dropping its block constraint. The selection rates use different histories.

* Through buying two the pool choice for the row case is hidden. The initial replies use the **independent** cell $E$. A row lies in $R$ with probability at most $O(|R|/m)$, since the chance of its group times the conditional sampling rate is $(1/\lceil M\rceil)|R|/|\mathrm{pool}|$. On the first miss neither $x$ nor $y$ has informed the purchases.
* Through buying three the pool can be exposed. $R$ has not entered replies, so $S$ is uniform in that pool. Neither $y$ nor $z$ has entered. The smaller pool raises this rate by a factor of order $\rho$, which is why we shrink $S$ by that factor.
* Through buying four $R$ can be exposed but $S$ has not entered. Thus $U$ is uniform within $R$ and $z,w$ are unused. The cell $G$ is marginally uniform on the $d|R|$ cells. An outer purchase can name one such cell. Other purchases can change upon introducing $G$ only on its row, with conditional probability $O(1/d)$ by the unused $w$.

All arguments apply to arbitrary repeated purchases fixed from the available history. Future restrictions can be dropped in these nonnegative bounds. The first and last lines cost $O(C\ell)$ and $O(Cp/\epsilon)$, both $o(L)$. The middle three cost at most constant multiples of $C\epsilon L,C\delta L,C\gamma L/\epsilon$, respectively, since $j\ell s=L$ and $dj^2/r=L$. Choose $\epsilon,\delta$ small and then $\gamma$ small enough that Markov loses at most $1/8$ mass at cutoff $L/(3\ln7)$ eventually. The crossing comparison leaves all but $1/8+o(1)$ mass fitting through six with the first miss and light $X$.

### How much does the label recover?

Change the list-five comparison table to the sixth reference table through five replies. Call this extra distance $Y$. Through **buying five**, $S$ can be exposed but $U$ has not informed any purchase. For $k=5,6$ the message has yet to arrive, and for $k=2$ the message gives only the already exposed pool. Conditional on $U$, each mark is marginally uniform in its $|U|d$ cells by resampling. Averaging over $U$ makes each uniform on $S$ times the coordinates. Remove the flip at $G$ first and then introduce the flip and idle row at $F$. Counting both changes works even at the same row or cell. On those rows $w$ is still unused, so the earlier outer, sparse-bit and high-miss counts give

$$
\mathbb E_*Y=O\!\left(\frac K{d|S|}\right)=O(\rho L).
$$

Here stars denote reference expectations. This bound charges purchases before seeing the replies to five. In particular the $h$ labels arriving at boundary five buy **no factor** in this estimate.

Now use a legal input with flip $F$, activating an independent fresh small word at the idle row in its true neighboring block. Other rows are as in six. Call the distance added from idle through six $Y_0$. Through **buying six** we may expose $U$, $G$, the words used through five, the seed and potential noise. The reference purchases then depend on $G$ but use no further information about $F$. For $k=5$ the message is a function of $G$. For $k=6$ it has not arrived. For $k=2$ it identifies the known pool. For each possible $G$ take the concatenation of the fitting purchases, ending before any crossing, to obtain a list of length at most $K$. We bound occurrences on fitting lists, without first restricting to low values of $X$ or $Y$.

For a fixed $G$, a gated purchase can activate at just one site (row and neighboring block), and then only on a one of the fresh word. A probe needs that site and the small target. Summed over sites in the class, the expected change is $O(1/d)$ per purchase. Apply the resampling bound with $N=|U|d$ and $W=O(K/d)$ to get

$$
\mathbb E_*Y_0=O\!\left(\frac{Kc_*}{|U|d^2}\right)=O(c_*)=o(L).
$$

Implicit constants here and below may depend on $C,\epsilon,\delta,\gamma$. For large fixed $A_0$ put $P_*=A_0\rho L$. By Markov we can further require $X+Y+Y_0\le P_*$ losing at most $1/4$ mass eventually. Denote all retained conditions by $\mathcal D$. Its mass is bounded away from zero.

The new legal input gives exactly the reference label at its release, including when seven is chosen with the full cell known. The distance through six on $\mathcal D$ is at most $P_*$. Multiplying the prefix likelihood comparison by the whole seventh purchase length $Q_7$ gives

$$
\mathbb E_*[\mathbf1_{\mathcal D} Q_7]\le 7^{\lceil P_*\rceil} B.
$$

The legal mean includes every purchase on every overrun. We have used no hard bound on $Q_7$, which can now be far larger than $K$.

### A decision that still needs a hit

For the final legal law keep the flip $F$ but activate an independent uniform word $V$ with $q=\lceil64P_*/\ell\rceil$ ones among its $D_0$ high positions. Give this row an independent fair action. There are $N_*=\binom{D_0}q$ such words. Since $P_*=O(d^{7/8}\sqrt\ell)$, eventually $\ln(D_0/q)\ge\ell/10$. Thus by the binomial product

$$
\ln N_*\ge q\ln(D_0/q)\ge6P_*.
$$

The reference, including $\mathcal D$ and the entire last purchase, has never used $V$. Hence the reference mass in $\mathcal D$ of **any** probe hitting this pair through seven is at most

$$
(K+7^{\lceil P_*\rceil} B)/N_*=o(1).
$$

This still holds if the whole last list concentrates on the correct row and gate.

For the first six replies, switching from idle to $V$ on a miss changes only gated fields. Let $Z$ count these gated changes without restricting to misses. Through buying six use the same resampling argument as for $Y_0$, with bit incidence at most $q/D_0$ in place of $4/D_0$. [Delayed.afterReply](Deadline.lean) checks this count for any list selected from $G$, including repeated purchases. We obtain

$$
\mathbb E_*Z\le\frac{Kc_*q}{|U|dD_0}
=O(c_*\rho L/\ell)=o(d).
$$

Indeed the product $c_*\rho$ is $M$ for rows after two, $o(M^2)$ for arbitrary labels after five, and one for exact revelation after six. In all cases $M^2 L/\ell=d$. Thus the possible gain from a message in time for six cannot offset the missed fifth purchase with $o(M^2)$ labels. An exact message in time only for seven has no influence on the count.

Discard $Z>d/10$ at cost $o(1)$. On the remaining constant mass there is no marked hit and the first six replies cost at most $X+Y+Z\le P_*+d/10$ changes to either final action law. For each such prefix the legal distribution of the last replies is identical for the two actions. Even an arbitrary decision has error one half under equal weights on the two values with this common continuation. Each legal prefix probability separately dominates the reference one times $7^{-P_*-d/10}$. Summing and averaging yields

$$
B\ge\Omega\!\left(n\,7^{-P_*-d/10}\right).
$$

This contradicts the polynomial bill since $P_*=o(d)$. All comparisons used legal inputs fixed before private coins. No step required the learner to locate either the flip or the marked word. The three contradictions and the constructions establish the table, including the decision-only endpoint.

## A finite timing check

In the [frozen example](PROTOCOL.md#standalone-arithmetic-check) the three class sizes are one, two and three. There are two names, repetitions allowed, and no observations from naming. Either count matches to $F$ with multiplicity or give unit credit for any match. The table counts tied deterministic rules as distinct if they differ at some observed $G$ or in a committed name.

| When $G$ is learned | Best count | Tied rules | Best coverage | Tied rules |
|---|---:|---:|---:|---:|
| Before both | 1 | 11,664 | 5/6 | 9,504 |
| Between names | 2/3 | 648 | 2/3 | 150 |
| After both | 1/3 | 36 | 1/3 | 30 |

Each fixed name contributes $1/6$ in expected count. An informed name can target one site per class, contributing $3/6$. With both names informed the coverage numerator is $1+2+2$. With just the second informed, all first names tie for count. For coverage, exactly **2 through 6** can add a fourth covered site, since the informed name can avoid duplicating the first within a nonsingleton class. An independent public arithmetic check agreed on both informed cases and their optimal first names.

[check.py](check.py) enumerates all 90 partitions into three nonempty classes, optimizing all 36 ordered pairs or all legal continuations by $G$. It independently calculates scores and numbers of ties by class size. For example, before both, each $G$ in a class of size $v$ allows $v^2$ count maximizers. For coverage there are $v(v-1)$ ordered distinct choices if $v>1$, and 11 pairs containing the singleton otherwise. Multiplying across $G$ gives the first row. The 15 partitions of sizes $(1,1,4)$ give early coverage $2/3$, the 60 of sizes $(1,2,3)$ give $5/6$, and the 15 of sizes $(2,2,2)$ give one. This checks exposure and the effect of timing in a small count. No finite seven-list optimum is inferred.

## Context and verification

[Braverman, Mao and Peres](https://arxiv.org/pdf/1906.05208#page=1) study the comparison cost of sorted top-$k$ with a bounded number of rounds. [Scarlett](https://arxiv.org/pdf/1803.05099#page=1) gives noisy adaptive group testing algorithms using two or three stages. Here the seven commitments remain fixed while an external partition label moves between them. The learner can choose actions directly without recovering the exceptional cell. The proof adapts the [intermediate-tail comparison](../284-formal/README.md) and the [early advice construction](../297-formal/README.md). Resampling within the surviving classes handles arbitrary label sizes at the late boundary.

From the repository root use Linux Lean 4.34.1 with `leanchecker` on PATH, Python 3.10 or newer, GNU `sha256sum` and writable scratch `TMPDIR`.

```bash
bash research/adaptive_growth/309-formal/verify.sh
```

The [verifier](verify.sh) checks [local hashes](SHA256SUMS) and [58 earlier inputs](PREVIOUS.sha256), builds 31 modules with warnings fatal, replays them in the kernel and compares [113 axiom reports](axioms.txt). It compares fourteen earlier outputs and the [new results](results.txt) byte for byte. Expect `Deadline checks match`.

* [Resample.lean](Resample.lean) proves the exact pre-disclosure marginal, total mass and the bound for costs depending on the first mark with common denominators cleared. [Deadline.lean](Deadline.lean) exchanges the order of counting, applies the [released occurrence bound](../284-formal/Layer.lean) and proves the class factor for sparse activations after seeing the first mark. The seven new reports use only subsets of `propext` and `Quot.sound`.
* The [released prefix lemmas](../284-formal/Prefix.lean) cover weighted comparisons and decisions on missed targets. The choice of reference laws, timing and conditioning arguments, their application to the legal inputs, tail and mean estimates, schedules and asymptotics are paper proofs. The result leaves sharp constants and a classification of every intermediate partition open.
