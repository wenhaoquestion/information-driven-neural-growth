# An intermediate tail separates hidden and disclosed edits

[Issue #284](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/284) · [Protocol](PROTOCOL.md) · [Layer count](Layer.lean) · [Prefix transfer](Prefix.lean) · [Exact check](results.txt)

**At overrun probability $\exp(-d^{3/4})$, both budgets exceed quadratic order. Hiding the exceptional cell costs an additional unbounded factor.** Put $n=2^d$, $\ell=\ln d$, $m=\lceil d/\ell\rceil$ and $L=d^{3/4}$. With seven global lists and worst expected bill $O(md\ell)$, the least orders of the announced read budget are

| Per-input overrun limit | Row and coordinate given | Both hidden |
|---|---:|---:|
| $\exp(-\sqrt d)$, [#274](../271-formal/README.md) | $\Theta(d^2)$ | $\Theta(d^2)$ |
| $\exp(-L)$, this paper | $\Theta(d^{9/4}/\sqrt\ell)$ | $\Theta(d^{37/16}/\ell^{1/4})$ |
| $2^{-d}$ or hard cap, [#274](../271-formal/README.md) | $\Theta(d^2\sqrt m)$ | $\Theta(d^2\sqrt m)$ |

The hidden-to-given ratio in the middle row is of order $d^{1/16}\ell^{1/4}$. Disclosure always leaves the common outer word unknown. The two endpoint comparisons alone miss this separation.

The last purchase matters. A learner that discovers a wrong gate after list six can still buy an enormous list of targets. It pays for all of them. The hidden lower bound uses a legal input to price that purchase and a different legal input to force an error on uncovered targets. The matching construction buys rough inner estimates at every neighboring gate so that even an unusually large final search can be paid for in expectation.

## Paid game

For integer $d\ge3$, nature fixes an outer word $A$ and flips **exactly one** of its $md$ cells after copying it to all $m$ rows. Each row also has an arbitrary inner word and action bit. Nature moves before private coins. The disclosure gives just the exceptional row and coordinate. All-equal outer tables are outside both guarantees.

Use the [original columns](../67-formal/PROTOCOL.md). A purchase on a single row with words $i,j\in[0,n)$ and action bit $b$ can read

* an outer bit of $i$, a bit of $j$ gated by a chosen block $u$ (zero unless $i=u$), or a global complement of either field,
* a probe naming $(u,v)$, a tag in $[0,2n)$ and orientation $f\in\{0,1\}$. The noiseless answer is $b$ at the pair, $f$ outside block $u$, and within that block on a miss it is $f$ XOR bit $j-\mathbf 1_{\{j>v\}}$ of the tag, low bit first with zero padding.

Every read costs one and flips independently with probability $1/8$, including repeats. Commit each entire list before seeing its replies. Permit shared randomness, allocation using completed lists, arbitrary reuse, stopping and empty lists. Finish every action within seven lists even if the read budget is exceeded. Computation and unused reserve are free.

For a binary label $y$, enabling the proposed residual unit changes prediction zero to one and saves $y-1/2$ under half squared loss. Complementary pairs cancel except at the $2n$ matching probe pairs, each contributing $2b-1$. Thus enable iff $b=1$. With total reads $Q$ and mistakes $H$, require

$$
\Pr_x(Q>K)\le e^{-L}\quad\text{on each legal input }x,\qquad
B=\max_x\mathbb E_x[Q+2nH]=O(d^2).
$$

All excess reads and mistakes enter $B$. This prices evidence for specified structural decisions. The result does not compare training rules or prove a benefit from creating units.

## Common estimates and controls

Use independent fresh majorities, rounding each repeat count up to an odd integer. With $\alpha=\ln(4/\sqrt7)$ the error on $a$ copies satisfies $e_a\le e^{-\alpha a}$ by applying Markov to $7^F$ for the flip count $F$. Write $[v]$ for the least odd integer at least $64v/\alpha$. Use $h=[\ell]$ and $t=[d]$.

List one always buys $h$ copies per outer cell. Pool the cell estimates in each column by majority, breaking ties fairly. With disclosure undo the flip before pooling, then restore it in the assignments. A wrong common bit requires at least $m/2-1\ge m/6$ errors in that column. Thus the probability of any wrong pooled bit is bounded by

$$
\beta=d\,2^m e_h^{m/6}\le d\,2^m\exp(-(64/6)m\ell).
$$

Throughout the constructions use $t$ copies of each tag-zero orientation to validate a pair. Equal majorities settle the action, unequal ones reject. A miss gives opposite noiseless answers. When both votes are right validation accepts exactly the hits. Single final probes use $t$ copies of orientation zero. Exclude a wrong pooled word or **any** wrong $t$-majority. Even if the final list tests all $n$ inner targets per row, we use $O(m(n+d))$ such majorities. A union bound conditional before each purchase gives total excluded probability

$$
\eta\le\beta+O(m(n+d)e_t)=o(1/(nm)).
$$

We charge this probability for errors and overruns. In calculating other probabilities below we do not condition on future validation success. A rejection at a correct gate on the retained event requires an inner bit error. Fresh potential estimates for all rows can be sampled independently in advance and consulted only if bought.

For context, [clipping](../271-formal/Truncate.lean) before the first unaffordable list and guessing all bits fairly gives a hard cap with bill at most $B+nm e^{-L}$. This allowance is exponential. The earlier hard lower bound at polynomial bill cannot be applied directly. And [restarting every first rejection](../271-formal/README.md#disclosure-and-a-simpler-restart-control) from scratch with $\Theta(d)$ copies per bit spends too much on the tail. With $\Theta(\ell)$ first copies per bit, independent row rejections have probability $\exp(-\Theta(\ell))$ for the indicated full restart rule with sufficiently large initial constant. The upper bound follows from a union over bits, the lower from flipping all copies of one outer field followed by probe disagreement. For rejection probability $D$ the chance of at least $j$ failures lies between $D^j$ and $(mD)^j$. Thus the restart rule needs $\Theta(L/\ell)$ full retries in budget here, costing $\Theta(d^2 L/\ell)$.

## Upper bounds

We describe the schedules for sufficiently large $d$. Integer rounding of positive counts changes only constants. For finitely many smaller dimensions one may guess immediately, absorbing the finite bills in the asymptotic constant.

### Both indices given

Set $r=L/\ell$, $p=\sqrt{d\ell}$ and $j=L/p$. List two buys $h$ copies per inner bit on the assigned gates and list three validates all pairs. On every rejection buy $[p]$ copies per inner bit in four and validate in five. On every remaining rejection buy $t$ copies per inner bit in six and a final probe in seven.

Outside the excluded event, the chance of more than $\lceil r\rceil$ first rejections is at most $(md e_h)^{\lceil r\rceil}$, and of more than $\lceil j\rceil$ second rejections at most $(md e_{[p]})^{\lceil j\rceil}$. These bounds use subsets of distinct rows with erroneous potential estimates. Each is $o(e^{-L})$. Include the actual initial and validation fees and reserve for those two counts. The resulting order is

$$
O(d^2+r d p+j d^2)=O(d^2j),\qquad j=d^{1/4}/\sqrt\ell.
$$

The maximum is polynomial. The expected first retry fee is bounded by $md e_h(d[p]+2t)$ off the excluded event, and the final one by $md e_{[p]}(d+1)t$. All errors on retained paths are avoided. Hence the full bill is $O(d^2)$.

### Hidden indices

There are two parallel ways to narrow the work after a first check fails. One starts a fresh inner estimate on every row, to tell us where to spend on the outer fields in five. The other retries only the rows rejected in three, to tell us where to spend on speculative gates in six. Starting the first of these only after the rejection answers would lose a list.

The following scales balance the three retries and the preparation for a failed outer check. Here $k$ is a budget factor, and $r,s,u$ count rows up to rounding.

$$
\begin{aligned}
k&=(L^3/(d\ell))^{1/4}, & r&=L/\ell,\\
p_0&=k\ell, & s&=L/p_0,\\
p_1&=kd/r, & u&=L/p_1,\\
p_2&=kd/s, & b_*&=d\ell/p_2 .
\end{aligned}
$$

Then $mp_0\asymp rp_1=sp_2=kd$, $u b_*=k$, and $p_1\ll L\ll p_2\ll d$ where $\ll$ here denotes smaller order. In particular $p_2=d^{7/8}\sqrt\ell$. All estimates of the common word below refer to the pooled word from one.

To see why the fourth root occurs, start with budget $d^2 k$. A pass over $v$ rows can afford about $kd/v$ copies per bit. With $p$ copies, the tail permits order $L/p$ ordinary failures. Applying these two rules gives $p_0,p_1,p_2$ and the three counts above. The last precaution buys $b_*$ copies in all neighboring gates on $u$ rows. Its cost matches the budget when $u b_*=k$, or $k^4=L^3/(d\ell)$. These balances motivate the schedule. The converse below applies to arbitrary allocations.

1. **Initial proposal.** From list one propose a flipped cell only if exactly one cell estimate disagrees with the pooled word. In list two buy $h$ copies per inner bit on **every row at the common gate**, regardless of the proposal. If there is a proposal, also buy $t$ fresh copies of that outer cell. Confirm if the fresh majority disagrees with the pooled bit. A correct pool and correct fresh vote certify every assigned gate on confirmation by [uniqueness](../259-formal/Certificate.lean).
2. **List three.** Validate every pair from two. Call the rejections $R$. If confirmation was absent, also buy $[p_0]$ copies per inner bit on all rows at the common gate.
3. **List four.** Buy $[p_1]$ copies per inner bit on every row of $R$ at the common gate. If the extra estimates in three were bought, validate all of those estimates now and call their rejections $S$.
4. **List five.** Validate all the list-four inner attempts and call the rejections $U$. If the cell remains unconfirmed, simultaneously read every outer field on $S$ with $[p_2]$ copies. Propose a cell if exactly one of these outer estimates disagrees with the pooled word. $S$ and $U$ need not be nested. The search uses $S$, known before five.
5. **List six.** Serve every row of $U$. If list two confirmed the cell, buy $t$ copies per inner bit at the certified gates. Otherwise, on a new proposal buy a $t$-copy verification of that cell and $t$ copies per inner bit at the provisionally assigned gates on $U$. On this initially unconfirmed branch, **whether or not list five proposed a cell**, also buy $t$ copies per outer field on $U$ and $[b_*]$ copies per inner bit in each of the $d+1$ blocks at distance at most one from the pooled word, per row in $U$.
6. **List seven.** With either confirmation, probe the resulting pairs on $U$. With neither, take each new outer estimate and the corresponding rough inner estimate from six. Validate every target in its Hamming ball of radius $a=\lceil p_2/\ell\rceil$ inside that gate. If no such gate was bought or there is no agreement, guess fairly. Use the first agreeing target in lexicographic order in a tie.

Only the list-three and list-five agreements settle earlier actions. The list-four validation producing $S$ is diagnostic only. Any duplicate data needed by parallel attempts can be purchased separately.

### Cost of every branch

Let $I$ indicate no confirmation in two and $J$ no confirmation by the end of six. Take $S$ empty when $I=0$. Reserve for $|R|\le1+\lceil r\rceil$, $|S|\le1+\lceil s\rceil$, $|U|\le1+\lceil u\rceil$ and $J=0$. More explicitly, before charging the extra ball probes a path costs at most

$$
\begin{aligned}
&2mdh+2mt+2t\\
&+I m(d[p_0]+2t)+|R|(d[p_1]+2t)+|S|d[p_2]\\
&+|U|\big((d+1)t+I(dt+d(d+1)[b_*])\big).
\end{aligned}
$$

This even reserves a single final probe per unresolved row if it will be replaced by a ball search. Substituting the three count limits and $I=1$ gives an integer budget $K=O(d^2 k)$. No attempts are dropped if a count exceeds its limit.

On the retained event the exception always rejects at the common gate. Thus each count can exceed its limit only with at least $\lceil v\rceil$ ordinary rows making errors, for $(v,w)=(r,\ell),(s,p_0),(u,p_1)$ respectively. By fresh potential estimates, the corresponding probabilities are bounded by $(md\exp(-64w))^{\lceil v\rceil}=o(e^{-L})$. This covers dependent membership in the three sets without multiplying conditional success rates. If $I=1$, then $S$ contains the exception on the retained event. Correct list-five outer estimates therefore give a unique correct proposal, which passes. Hence

$$
\Pr(J=1)\le\eta+md\exp(-64p_2)=o(e^{-L}).
$$

The four exceptional probabilities and $\eta$ together are below $e^{-L}$ eventually.

For the expectation, $\Pr(I=1)\le md e_h+e_t$ because perfect initial cell estimates yield one correct proposal. Conditional only on list one and a correct pool, $\mathbb E|R|\le 1+m(de_h+2e_t)$, and $U\subseteq R$. Without the extra ball probes the maximum fee is polynomial. The part proportional to $I$ (including the $S$ term) therefore contributes $o(1)$, as does the bad pool. The other terms cost $O(d^2)$ in expectation.

The extra charge is at most $2mt\sum_{i=0}^a\binom di$ on $J=1$. The sum is at most $(a+1)d^a\le\exp(2p_2)$ eventually. Multiplying by the bound on $\Pr(J=1)$ gives $o(1)$, including every excess read. In the true gate the chance of more than $a$ rough inner bit errors is at most

$$
2^d\exp(-64b_* a)\le 2^d\exp(-64d).
$$

Use this bound unconditionally on the corresponding potential reads. Outside the excluded event and these ball failures every final search includes the true pair and accepts only its answer. Multiplication of $\eta+m2^d\exp(-64d)$ by $2nm$ gives $o(1)$. This proves the hidden upper bound.

## How the converses transfer a purchase

Assume $B\le C d^2$ and suppose that along a subsequence the ratio of $K$ to the claimed order tends to zero. Both proposed orders are $o(d^3)$. All input and auxiliary choices precede the private seed. The **reference** is a device for assigning probabilities to transcripts. Its replies can change source between lists. Every actual input used for a bill or tail inequality has exactly one exception, fixed throughout.

Stop a reference simulation just before the first purchase that would exceed $K$ cumulatively, up to a specified list. This only tests affordability of an entire list. On this stopping event the purchase itself is already determined. For fixed draws and seed, compare a prefix to a legal input on the same replies. If $D$ noiseless bits differ among the answers **already received**, the reference likelihood is at most $7^D$ times the legal likelihood, including repeats. Thus the reference probability of stopping with $D\le L/(3\ln7)$ is at most

$$
7^{L/(3\ln7)} e^{-L}=e^{-2L/3}. \tag{1}
$$

Sum over disjoint first crossings, then average the draws. The legal policy is the original policy. We never infer its bill after throwing away the overrun paths. A partial retry allocation chosen before any list is covered by the same argument.

We also use a second transfer. If the first six lists fit and their received answers have distance at most $b$ to a legal input, then on that event the **reference mean length of list seven with the event indicator** is at most $7^b B$. Indeed the length is fixed by that prefix, and under the legal law even the excess reads must be paid. This statement uses no bound on list seven itself.

Use high inner words $j\ge d+2$ throughout the lower bounds. A probe miss has noiseless answer equal to its orientation for every tag, since even the smaller tag index exceeds $d$. A *blank* row keeps the true fields but returns the orientation on every probe. An *idle* row keeps the outer fields, makes every inner gate inactive and returns the orientation on every probe. Both use the usual noise and field complements. For coverage, count each probe's target on its row even in a wrong block, assigning fields the dummy target zero.

In both arguments take the common outer word uniform. Discard first lists touching that word or any one-bit neighbor with a gate or probe. Among fitting first lists this loses at most $(d+1)K/n=o(1)$ because the list precedes all replies. On a miss, no inner choice has influenced the first replies. For the counting estimates we sum over fitting lists only. Prefixes stopped earlier contribute no later purchases. Any restrictions on future replies or misses may be dropped when bounding nonnegative charges. The first-list miss is retained when needed to keep initial inner words hidden.

Finally, suppose that on a reference event of mass bounded away from zero a fair action bit on a distinguished row has no matching probe through seven, and the first six replies cost at most $D$ changes to its legal input. If the reference is independent of this bit, both real values have the same conditional distribution of last replies on each such prefix. The final decision is arbitrary. Averaging the two bit values costs $n$ on that row. Transferring the prefix gives

$$
B\ \ge\ n\,7^{-D}\Pr_*(\text{retained event}). \tag{2}
$$

This requires only missed targets and the likelihood bound on the event. The learner may act successfully on other rows without identifying any address.

## Lower bound with both indices given

Fix and reveal the location of the unique flip. Keep the common word random as above. Use $r=L/\ell$, $j=L/\sqrt{d\ell}$ and assume $K=o(d^2j)$. Choose nested uniform subsets $R\supset S$ of sizes $\lfloor\epsilon r\rfloor,\lfloor j\rfloor$, then a uniform mark $F$ in $S$. Here $\epsilon>0$ is a small fixed constant chosen using $C$. Draw independent initial inner words $x$ per row uniformly with their ten highest bits one. Independently at each step make three successive uniform changes of three distinct bit positions, $x\to y\to z\to w$, also independently across rows. All words remain high since at most nine high ones can be lost.

Use the following reference through six replies. The outer gates always correspond to the true table. All real actions in this reference are zero. A star denotes blank probes at the indicated word.

| Rows | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Outside $R$ | $x$ | $x$ | $x$ | $x$ | $x$ | $x$ |
| $R$ outside $S$ | $x$ | $x$ | $x^*$ | $y^*$ | $y$ | $y$ |
| $S$ | $x$ | $x$ | $x^*$ | $y^*$ | $y^*$ | $z^*$ |

Stop before a crossing through purchase seven. On the prefixes bought require misses of $x$ through two, $y$ on $R$ through four and $z$ on $S$ through six. The first-block miss leaves $x$ uniform through buying two. The draws of $y,z$ have yet to affect purchases through four and six respectively. With $N=\binom d3$ this loses at most $K/2^{d-10}+2K/N=o(1)$ by counting occurrences across all rows.

For (1) use the legal input taking $x$ outside $R$, $y$ on $R$ outside $S$ and $z$ on $S$. On the misses the reference can be changed to this law through the relevant prefix by charging active gated differences for $x\to y$ through three on $R$, then $y\to z$ through five on $S$. Later reference replies on rows already using the legal law cost nothing. Each coordinate changes with probability $3/d$. The expected charge with the miss indicator is bounded by

$$
\frac3d\left(\frac{|R|}{m} B+\frac{|S|}{|R|} K\right)=O(C\epsilon L)+o(L).
$$

Purchases through three have the legal all-$x$ inner law. Selection of $R$ is hidden through buying three, and $S$ within $R$ through buying five. The subset fraction is $|S|/|R|$, and $K j/(d r)=o(L)$. These are purchase cutoffs, one later than the corresponding reply cutoffs. By choosing $\epsilon$ small enough and applying Markov, the heavy prefixes in (1) cost less than $1/8$ in mass eventually. Thus a positive constant of reference paths fits through the final purchase with the stated misses and light charge.

Now change $z$ to $w$ on $F$ and give it a fair action bit. Losing another $K/N$ suffices to miss $w$ through seven. The mark is uniform in $S$ through buying six and $w$ unused. The mean additional gated charge through six is bounded by $3K/(d|S|)=o(d)$. Exclude charge above $d/10$ at cost $o(1)$ in mass. On the rest (2) with $D\le L/(3\ln7)+d/10$ contradicts the polynomial bill. The hidden case needs an additional argument because a single such inner-word chain cannot price the uncertainty about the row and block.

## Lower bound with hidden indices

Use $r,s,u,k,p_0,p_1,p_2$ from the hidden construction and suppose $K=o(d^2k)$. Three different legal inputs will price the initial purchases, crossing through six, and final coverage. A fourth supplies the terminal mistake. The distinction is important because the law used for the tail need not make the last list cheap.

### Draws and timing

Let $D_0=\lceil d/2\rceil$. A small word has exactly four ones uniformly placed among the highest $D_0$ positions. All such words are high for large $d$. A specified bit is one with probability at most $4/D_0$, and a specified word has mass at most $1/\binom{D_0}4$. Draw independent small words $x,y,z,w$ for each row.

Choose nested uniform sets $R\supset S\supset U$ of sizes $\lfloor\epsilon r\rfloor,\lfloor s\rfloor,\lfloor u\rfloor$. Choose a uniform row $G$ from $U$ and $F$ uniformly from $U$ except $G$. Choose independent uniform bit positions $g,f$. Also choose an independent uniform initial cell $E$ in the entire table. The common word $A$ is fixed across these stages and uniform before play. All other choices are independent except as specified. Write $A^v$ for $A$ with bit $v$ toggled.

Use the following succession of response tables. A replacement of a word affects that row only. The new table is used for the whole indicated list. Take action bits zero until the final comparison.

| List | Outer table | Inner replacements, cumulative |
|---|---|---|
| 1 | $A$ with flip $E$ | $x$ everywhere |
| 2 | $A$ everywhere | unchanged |
| 3 | $A$ everywhere | replace $x$ by $y$ on $R$ |
| 4 | $A$ everywhere | replace $y$ by $z$ on $S$ |
| 5 | $A$ with flip $(G,g)$ | replace $z$ by $w$ on $U$ |
| 6 | $A$ with flip $(F,f)$ | keep list-five inner words except use idle at $A^f$ on $F$ |

At six, $G$ has returned to $A$ with its list-five inner word. The learner commits list seven from this transcript. Earlier stops can be padded with empty lists. The temporary all-equal tables are **only** reference replies. No guarantee is invoked on them.

### Reaching list six

Stop the reference just before a crossing through purchase six. The first two purchases have the legal list-one law because only answers to one can precede buying two. Their mean fitting charge is at most $B$. For (1) use the input of list five, with its single flip on $G$, fixed from the start.

For any received answer before the sixth list, pass from its reference table through each later replacement up to table five, counting changes even if they cancel. A replacement immediately before list $a$ can charge only lists through $a-1$. Write $X$ for the total over fitting purchases through five, ignoring the prefix on the discarded first-list touches. The following bounds on means have absolute constant factors.

| Replacement | Purchases charged | Bound |
|---|---|---:|
| Remove initial flip $E$ | 1 | $B/(md)$ |
| $x\to y$ on $R$ | 1–2 | $B\,\lvert R\rvert/(md)$ |
| $y\to z$ on $S$ | 1–3 | $K\,\lvert S\rvert/(dm)$ |
| $z\to w$ on $U$, introducing $(G,g)$ | 1–4 | $K\,\lvert U\rvert/(d\lvert R\rvert)$ |

Here are details of the incidences.

* On the first miss only an outer field can change when removing $E$. Count such occurrences before conditioning on the miss. Each has probability $1/(md)$ of naming $E$.
* Through buying two, $R$ is still uniform and neither $x$ nor $y$ has affected the purchases on the first miss. Through buying three even $R$ has not been used, so $S$ is marginally uniform among **all rows** and the new words $y,z$ for this comparison have not entered the replies. Through buying four $R$ may be known but $S$ has not been used, so $U$ is marginally uniform within **$R$** and $z,w$ are unused. These statements condition on the earlier sets and words as needed, without conditioning on later selection or future misses.
* For each selected purchase the expected field change is $O(1/d)$ since either small word can supply a one only at that rate. A newly toggled outer coordinate also costs at most $1/d$ per outer field on its row. A probe can change only by hitting one of the two small words because misses are high. Even dropping the block constraint costs at most $2/\binom{D_0}4$. Complements preserve changes. This establishes each row of the count, including purchases targeted to a few edits or repeated many times.

Thus $\mathbb E_* X=O(C\epsilon L)+o(L)$. In particular $K|S|/(dm)=o(p_0 s)=o(L)$ and $K|U|/(d|R|)=o(p_1 u)=o(L)$. Charging these two transitions only within their immediate parent sets would lose the bound. Choose $\epsilon$ sufficiently small as before. Markov and (1) leave all but at most $1/8+o(1)$ of the reference mass fitting through six, with the first miss and $X\le L/(3\ln7)$.

### Paying for a possibly enormous seventh list

For comparison with the first five replies, change the table-five flip from $(G,g)$ to $(F,f)$ and make row $F$ idle at $A^f$. Leave all others as in six. Call the additional change count through five $Y$. Conditional on the set $S$ and earlier draws, both $G$ and $F$ are marginally uniform in $S$ through **buying five**. The set $U$ is still hidden. The words $w$ and the two coordinates are unused. For these two rows the same sparse field and high miss counts apply, including moving to inactivity. Therefore, counting only fitting purchases,

$$
\mathbb E_* Y=O\left(\frac K{d|S|}\right)=o(p_2).
$$

The smaller set $U$ would give a weaker bound here. The fact that only two rows change, each hidden in the larger parent set until the fifth purchase, is essential.

Now fix a legal input with outer flip $(F,f)$ and give $F$ a fresh independent small inner word $w_0$. All other rows are as in list six. To compare the reference through six to this legal input, add the cost $Y_0$ of activating $w_0$ from idle through six. When buying six, $G$ and $U$ may already be known. But $F$ is still uniform among the other $|U|-1$ rows, and $f$ remains uniform. A gated read can name just one of their $(|U|-1)d$ possible row-block pairs, then costs a change only when its bit is one. A probe requires the same site and the correct small target. Thus

$$
\mathbb E_* Y_0=O\left(\frac K{(|U|-1)dD_0}\right)=o(p_2).
$$

Apply these estimates before restricting to small changes. On the previous fitting event discard paths where $X+Y+Y_0>p_2$. This loses $o(1)$ by Markov and $L=o(p_2)$. Denote the retained event by $D$. With $Q_7$ the entire seventh purchase length, the legal mean transfer gives

$$
\mathbb E_*[\mathbf 1_D Q_7]\le 7^{\lceil p_2\rceil} B. \tag{4}
$$

We do not transfer a tail at exponent $L$ across $p_2$ changes. The right side of (4) can be far above $K$. [Intermediate.paidCoverage](Prefix.lean) verifies the corresponding weighted coverage bound for a fixed prefix.

### A layer that survives that purchase

Give $F$ instead a uniform word $V$ with exactly

$$
q=\lceil 64p_2/\ell\rceil
$$

ones in those $D_0$ high positions and an independent fair action bit. This is the final legal input, with the same single flipped cell $(F,f)$. Write $N_*=\binom{D_0}q$. Since $p_2=d^{7/8}\sqrt\ell$, $\ln(D_0/q)\ge\ell/10$ eventually. Hence

$$
\ln N_*\ge q\ln(D_0/q)\ge6p_2
$$

by bounding each factor of the binomial product below by $D_0/q$. No reference reply or selection of $D$ has used $V$. By (4) the probability mass in $D$ hitting $V$ through all seven purchases is at most

$$
\frac{K+7^{\lceil p_2\rceil}B}{N_*}=o(1).
$$

This includes the case that the entire last list concentrates on $F$ and knows the correct block.

It remains to price earlier inner fields. Through buying six the row and coordinate of the final exception were hidden as above. On a miss, going from idle to $V$ changes only gated reads on that row in that block. For the gated count $Z$ drop the miss condition, still counting purchases only through six and only while fitting. A fixed position belongs to the new word with probability at most $q/D_0$. Therefore

$$
\mathbb E_* Z\le \frac{K q}{(|U|-1)dD_0}=o(d),
$$

since $K=o(d^2 k)$ and $k q/u=O(d)$. [Intermediate.speculative and projected](Layer.lean) check this occurrence count and its interpretation as the channel distance to the blank word. The independence is required through **buying** six only. The responses to six may reveal the marked row. Summing later purchases at the same rate would be invalid.

Drop $Z>d/10$ at cost $o(1)$ in mass. On the remaining constant mass the distance of the first six replies to the final input is at most $X+Y+Z\le p_2+d/10$. No true marked probe is purchased. Equation (2) gives $B\ge\Omega(n7^{-p_2-d/10})$, contradicting $B=O(d^2)$. [Intermediate.terminal](Prefix.lean) verifies the missed-pair action charge on the marked row including all possible final replies. This proves the hidden floor and completes both matching orders.

## Exact coverage check and proof boundary

In the [frozen arithmetic example](PROTOCOL.md#standalone-arithmetic-check) each of 24 possible sites has a separate list of gated purchases. A repeated position counts twice. The sparse word has two ones among four positions. For a site with prefix length $h$, first condition on whether position zero belongs to the word. With indicator $i$, its contribution is $i(1+\mathbf 1_{\{h>0\}})$. With $a=\max(h-1,0)$ further single-copy positions, the remaining contribution $j$ occurs with multiplicity $\binom aj\binom{3-a}{2-i-j}$. This gives 70 purchases and the following counts.

| Gated changes $X$ | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
| All 144 cases | 35 | 35 | 47 | 27 |
| Uncovered after removing two targets per site | 10 | 20 | 39 | 27 |

The mean change count is $35/24$ and the mean of $7^{-X}$ is $391/1372$. The best two removals take the largest weights at each site, giving minimum unconditional remaining weight **$785/8232$** with the denominator still 144. There are 153,055,008 tied rules across the sites. [check.py](check.py) independently enumerates the purchases and all 15 target pairs at each site, compares with the overlap count including cutoff ties and checks the power identities in the proof. An independent public calculation agreed on the histogram, means and weighted minimum. This small count illustrates how covering the cheapest changes first affects a likelihood comparison. It is not a finite optimum for the full game.

[Gu, Li and Xu, Theorem 1](https://arxiv.org/pdf/2606.11448#page=2) lower-bound expected noisy Boolean query complexity by a constant times total influence times its logarithm. [Malloy and Nowak](https://arxiv.org/pdf/1212.1801#page=6) study sequential sparse support recovery and discarding components using accumulated evidence. The issue here is which rows can already be distinguished **before** committing a global list. The small words in the proof are legal inputs to a vector decision problem. The learner never has to recover their support. The proof uses the [inner changes](../235-formal/README.md#inner-uncertainty-alone), [speculative gate count](../247-formal/README.md#pricing-speculative-reads) and [hard clipping comparison](../271-formal/README.md#what-stopping-at-the-budget-would-cost) from earlier work.

### Reproduce

Use Linux Lean 4.34.1 with `leanchecker` on PATH, Python 3.10 or newer, GNU `sha256sum` and writable scratch `TMPDIR`. From the repository root run

```bash
bash research/adaptive_growth/284-formal/verify.sh
```

The [verifier](verify.sh) checks [local hashes](SHA256SUMS) and [50 released inputs](PREVIOUS.sha256), builds 27 modules with warnings fatal, replays each in the kernel and checks [100 axiom reports](axioms.txt). It reproduces twelve previous outputs and the [current results](results.txt) byte for byte. The final line should read `Intermediate tail checks match`.

* [Layer.lean](Layer.lean) proves the occurrence bound for any list of distinct row-block sites and any sparse layer with the stated bit incidence bound, with arbitrary repetitions of the paid columns. It connects projected activation to original noisy-channel input distances.
* [Prefix.lean](Prefix.lean) transfers the weighted count of covered targets through a bounded prefix distance to the actual legal length charge, with no upper bound on the final length. It also changes idle to a real high word on a miss and checks the two-action loss for arbitrary decisions after final replies. The eight new public reports use only subsets of `propext`, `Classical.choice` and `Quot.sound`.
* Timing and independence in the joint reference laws, multiplying the marked-row comparison by outside likelihoods, probabilistic averaging, the stopping argument, scale estimates and matching schedules are paper proofs. The conclusion addresses the specified tail. Sharp constants and the full dependence on the overrun exponent remain open here.
