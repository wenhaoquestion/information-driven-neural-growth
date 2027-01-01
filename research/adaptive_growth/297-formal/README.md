# How many bits about one exception replace the extra reserve?

[Issue #297](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/297) · [Protocol](PROTOCOL.md) · [Packing](Packing.lean) · [Exposure](Advice.lean) · [Exact checks](results.txt)

**The largest class of possible cells determines whether a message is good enough.** A row number suffices, but one can send much less. To attain the read budget order for full disclosure, the required number of bits is

$$
\boxed{\tfrac18\log_2 d+\tfrac12\log_2\ln d+O(1).}
$$

This statement concerns the information given **before** any purchases. It holds for arbitrary deterministic partitions, even when different messages leave very different numbers of candidates in a row. All policies still have to make every structural decision, and every read on an overrun is charged.

## Decision and result

Let $d\ge3$ be integral. Set $n=2^d$, $\ell=\ln d$, $m=\lceil d/\ell\rceil$ and

$$
L=d^{3/4},\qquad j=\frac{L}{\sqrt{d\ell}},\qquad M=d^{1/8}\sqrt\ell.
$$

Each of $m$ rows has a $d$-bit outer word, a $d$-bit inner word and an action bit. The outer words copy an unknown word $A$ with **exactly one** flipped cell. Fix a partition of the $md$ cells in advance. Nature chooses the entire table and actions before private randomization. The learner receives just the class containing the flipped cell. There are at most $2^b$ distinguishable messages including any informative length. Let $T$ be the **maximum** class size.

Use the [original menu](../67-formal/PROTOCOL.md) and [paid decision](../284-formal/README.md#paid-game). For a row with words $(i,z)$ viewed as integers in $[0,n)$ and action $y$, one read buys

* an outer bit, an inner bit gated by a named outer block (zero outside), or a complement of either field, or
* a probe naming block $u$, target $v$, tag in $[0,2n)$ and orientation $f$. It returns $y$ at the pair, $f$ outside the block, and on a miss in the block returns $f$ XOR bit $z-\mathbf 1_{\{z>v\}}$ of the tag, low bit first with zero padding.

Each reply flips independently with probability $1/8$. All occurrences cost one. Commit each global list before seeing its answers. Allocate from completed lists and finish within seven lists, including on overrun. With total reads $Q$ and wrong actions $H$, require

$$
\Pr_x(Q>K)\le e^{-L}\quad\text{for every legal }x,\qquad
B=\max_x \mathbb E_x[Q+2nH]=O(md\ell)=O(d^2).
$$

The action selects whether to enable a proposed residual unit. Under half squared loss a change from zero to one saves the binary label minus $1/2$. Complementary pairs cancel and each of the $2n$ matching probe pairs saves $2y-1$. We price access to evidence for these specified edits. The result gives no performance comparison between training a growing network and refitting a fixed one.

**Theorem.** For a sequence of encodings, $K=O(d^2j)$ is attainable under these guarantees **if and only if**

$$
T=O(md/M).
$$

Consequently the fewest labels have order $M$. Necessity follows from $T\ge md/2^b$. For sufficiency distribute the cells equally up to one across $\lceil M\rceil$ labels in row then coordinate order. Equivalently a bit allowance works for some encoding exactly when $2^b=\Omega(M)$. The additive constant in the bit statement allows for the unspecified constants in the costs.

| Message | Number of labels | Largest class | Reaches the full-disclosure order? |
|---|---:|---:|---|
| None | $1$ | $md$ | No |
| Balanced groups | $\lceil M\rceil$ | $\lceil md/\lceil M\rceil\rceil$ | Yes |
| Row only | $m$ | $d$ | Yes |
| Balanced cells at the row budget | $m$ | $d$ | Yes |
| Both indices | $md$ | $1$ | Yes |

One can also group **rows** nearly evenly among $\lceil M\rceil$ labels or distribute each row's **coordinates** nearly evenly among the same labels. Both attain the bound. Conversely even $m$ labels fail if $m-1$ are singletons and all remaining cells share one message. Merely counting labels can miss the obstruction.

The [released endpoints](../284-formal/README.md) are $\Theta(d^{37/16}/\ell^{1/4})$ with no message and $\Theta(d^2j)=\Theta(d^{9/4}/\sqrt\ell)$ with both indices. A learner given both indices can compute any partition label. Hence the disclosed floor applies to all these encodings. The new issue is which partitions allow the matching upper bound.

## Why the square of the label count appears

Set $p=\sqrt{d\ell}$, $r=L/\ell$, $s=d/p$ and $P=ML=d^{7/8}\sqrt\ell$. At the threshold a search over the candidates left after a diagnostic on $s$ rows can pay $P$ repeats per outer cell. This sets the scale of the rare event on which a large seventh list can be afforded. A Hamming ball of radius about $P/\ell$ costs at most exponential in $P$. To make failure of that ball exponentially small in $d$, the sixth list spends order $d\ell/P$ repeats per inner bit in each possible gate. It can spread these over about $jd/M$ gates. The two uses of the advice meet at

$$
M^2L=d\ell,\qquad d\ell/P=M.
$$

The proof must make both savings hold on the **same** paths. A bound on the average number of candidates per row would leave open the possibility that all expensive retries occur on the heaviest rows.

## Sufficiency for irregular classes

Suppose $T=O(md/M)$. After the message let $v_i$ be the number of candidates on row $i$ and give it weight

$$
\lambda_i=1+\lceil M\rceil v_i/d,\qquad W(D)=\sum_{i\in D}\lambda_i.
$$

The sum of the weights is $O(m)$, the maximum is $O(M)=o(j)$, and $\sum_{i\in D} v_i\le d W(D)/M$. [Advice.weights](Advice.lean) checks the integer identity after multiplying by $d$.

Write $[x]$ for the least odd integer at least $64x/\ln(4/\sqrt7)$ and $t=[d]$. A majority on $[x]$ copies is wrong with probability at most $e^{-64x}$ by applying Markov to $7^F$ for flip count $F$. Use fresh independent copies. To validate a pair, take $t$ copies of each orientation with zero tag. Accept the common vote if they agree and reject otherwise. Correct votes agree exactly at hits. A final single-orientation read uses orientation zero and $t$ copies.

### Schedule

1. Buy $[\ell]$ copies of every outer bit. Take cell majorities and pool these by coordinate across rows, breaking ties fairly. Call the pooled word $\widehat A$. Propose a flip only if exactly one candidate cell disagrees with its pooled bit.
2. At the common gate $\widehat A$ on **every** row buy $[\lambda_i\ell]$ copies per inner bit, even on a proposal. If proposed, independently check the outer cell with $t$ copies. Confirm if it disagrees with the pooled bit. Write $I$ for absence of confirmation.
3. Validate all list-two pairs and call the rejections $R$. On $I$ also buy independent inner estimates at the common gate on every row with $[\lambda_i j\ell]$ copies per bit.
4. At the common gate buy $[\lambda_i p]$ copies per inner bit on $R$. On $I$ also validate the extra estimates from three and call their rejections $S$. Otherwise $S$ is empty. This diagnostic settles no actions.
5. Validate the attempts from four, leaving rejections $U\subseteq R$. On $I$ simultaneously buy $[P]$ copies of **every candidate outer cell on $S$**. Propose a flip if exactly one of these disagrees with the pooled bit. This purchase uses $S$ before knowing $U$.
6. On $U$ with earlier confirmation buy $t$ copies per inner bit at the certified gates. On $I$ with a new proposal check it using $t$ copies as in two and simultaneously buy $t$ copies per inner bit on $U$ at the gates it predicts. On **all** of $I$, proposal or none, buy on each row of $U$ a $t$-copy estimate of every outer bit and $[M]$ copies per inner bit in the common gate and each of the $v_i$ possible neighboring gates.
7. With either confirmation, take one final single-orientation read per pair obtained from the corresponding dense estimates on $U$. With neither confirmation (event $J$), use each new outer estimate on $U$ to choose the corresponding rough inner estimate. Validate every target in its ball of radius $a=\lceil P/\ell\rceil$. Take the first agreement in lexicographic order, guessing fairly if the gate was unavailable or nothing agrees.

List-three and list-five agreements on the main attempts settle the other actions. A confirmation concerns an exceptional **cell**, with all other gates determined by the common word. All simultaneous work is bought separately. No row is dropped on overrun.

### Uniform tail, expectation and errors

Exclude an incorrect pool or any incorrect $t$-vote. A pooled error requires at least $m/2-1\ge m/6$ cell errors in one column. Even checking every inner target costs at most $O(m(n+d))$ dense votes. Conditioning just before each fresh vote gives total excluded probability at most

$$
\eta=d\,2^m e^{-64m\ell/6}+O(m(n+d)e^{-64d})=o(1/(nm)).
$$

Outside that event a confirmation certifies the true flip. At the common gate the exceptional row always rejects. Each ordinary rejection requires an erroneous inner estimate on the corresponding attempt.

Reserve for $W(R)\le2r$, $W(S)\le2s$, $W(U)\le2j$ and $J$ absent. For the three attempts the per-weight exponents are respectively $x=\ell,j\ell,p$, with $L/x=r,s,j$. The exceptional row contributes less than $L/x$ in each case eventually. For ordinary rows, pre-sample fresh potential estimates at the correct gate even for attempts never bought. A given set of $k$ ordinary rows of weight $w$ has probability at most $d^k e^{-64xw}$ of an inner error on each. A union over sets with $w\ge L/x$ costs at most

$$
e^{-32L}\sum_{k=1}^m (md e^{-32x})^k=o(e^{-L}),
$$

since $w\ge k$. This argument does not condition on earlier selection or future accuracy. On $I$ outside the exclusion $S$ contains the exception. Correct candidate estimates in five then give a unique correct proposal that passes. Thus $\Pr(J)\le\eta+md\,e^{-64P}=o(e^{-L})$.

For an explicit accounting the non-ball purchases are bounded, up to fixed factors, by

$$
\begin{aligned}
&md\ell + d\ell W(\text{all}) + mt+t\\
&+ \mathbf1_I\left(dj\ell W(\text{all})+mt+P\sum_{i\in S}v_i\right)\\
&+ dp W(R)+t|R|+dt|U|\\
&+ \mathbf1_I\left(dt|U|+dM\sum_{i\in U}(1+v_i)\right).
\end{aligned}
$$

Use $rdp=d^2j$, $Pds/M=d^2j$ and $M=o(d)$. Under the three weight limits this fits $K=O(d^2j)$ even with all the speculative purchases. Choose an integer budget covering those bounds. The four tail events and exclusion together have probability below $e^{-L}$ for large $d$.

All non-ball work is polynomial even on excess paths. The probability of $I$ is at most $md e^{-64\ell}+e^{-64d}$, since perfect cell estimates propose the true flip. With probability at least $1-\eta-md e^{-64\ell}$ the only possible member of $R$ and hence of $U$ is the exceptional row. Its fourth-list work costs $O(dp M)=O(d^2)$ and its dense retry costs $O(d^2)$. These bounds, with the initial $O(d^2)$ terms, give expected non-ball charge $O(d^2)$ (the displayed polynomial is $O(d^5)$).

The **additional** charge on $J$ is at most $2mt(a+1)d^a\le 2mt\,e^{2P}$ eventually. Its expectation is $o(1)$ by the bound on $J$, since $L\ll P\ll d$ in smaller-order notation. At the true gate more than $a$ rough errors have probability at most $2^d e^{-64Ma}\le 2^d e^{-64d}$. Again use potential estimates and union bound without conditioning on $J$. Every retained ball contains the true pair unless this failure occurs. Hence the expected mistake fee is at most $2nm(\eta+m2^d e^{-64d})=o(1)$. The construction works for sufficiently large $d$. For finitely many smaller dimensions guessing immediately is absorbed by the asymptotic constant.

## Necessity for arbitrary partitions

Suppose $B\le C d^2$ and $K\le C d^2j$ for a fixed $C$, yet along a subsequence $T/(md/M)\to\infty$. Work in a largest class $\mathcal C$ and put $D=md/T=o(M)$. The label is fixed throughout. The prices below always use legal inputs whose flip belongs to $\mathcal C$. The scale $P$ stays at $ML$ even when $D$ is much smaller.

### Packing rows before drawing the reference

Take large fixed constants $A_1,A_2,A_3$ and let

$$
a_1=\lceil A_1m/r\rceil,\quad
a_2=\lceil A_2 r/s\rceil,\quad
a_3=\lceil A_3 s/j\rceil,\quad h=a_1a_2a_3,\quad
N=\lfloor T/(4h)\rfloor .
$$

Here $h=\Theta(m/j)$ and $T/(hd)=\Theta(j/D)\to\infty$. Split the rows into $2h$ disjoint groups with at least $N$ cells of $\mathcal C$ each, leaving any unused rows aside. Indeed take the shortest prefix reaching $N$ from the remaining rows, with surplus at most $d-1$. It suffices that $T\ge 2hN+(2h-1)(d-1)$, true eventually. [Advice.pack](Packing.lean) proves this for arbitrary nonnegative row loads bounded by $d$. Keep exactly $N$ class cells in each group, using order within the group. No row belongs to two groups.

Pair the groups and index the $h$ pairs by triples in $[a_1]\times[a_2]\times[a_3]$. Draw a uniform triple. Let $R,S,U$ consist of all rows in pairs agreeing with its first one, two or three indices, respectively. Draw a cell $G$ uniformly from the first group's kept cells in the chosen pair and $F$ independently from the second group's kept cells. Their rows differ. Also draw an independent uniform cell $E$ from $\mathcal C$.

Two counts drive the proof.

* Before any index is used a row lies in $R$ with probability at most $1/a_1$, and in $S$ with probability at most $1/(a_1a_2)$. Given only the first index a row lies in $U$ with probability at most $1/(a_2a_3)$.
* Given the first zero, one, two or three indices put $z=1,a_1,a_1a_2,h$, respectively. Each of $G,F$ is then uniform on $hN/z$ distinct cells, so a specified cell has probability at most $8z/T$, and a specified row at most $8dz/T$. This uses $T\le8hN$. Even after exposing $G$ and the entire triple, $F$ stays uniform on its $N$ cells.

These bounds need no regularity of the original partition, no balance in the number of rows per group, and no independence of the actual purchases across rows. In particular the counts remain valid for an arbitrary purchase fixed from a history that has used only the stated indices and independent variables. A cell determines a distinct row and neighboring block once the common word is fixed. [Advice.exposure](Advice.lean) combines the equal group count with the released occurrence bound for repeated gated reads on any such list of distinct sites.

### Comparing prefixes

We recall the [prefix argument](../284-formal/README.md#how-the-converses-transfer-a-purchase). All auxiliary draws precede private coins. The reference may use different inputs for replies in different lists. All genuine comparisons keep their inputs fixed from the start. Compare at fixed draws and seed on the same sequence of answers. For $X$ changed noiseless bits the ratio of reference to legal likelihood is at most $7^X$.

Stop the reference immediately **before** a whole purchase first takes the cumulative length above $K$, through purchase six. Its length is known from earlier answers. The probability of stopping with distance of received answers to a specified legal input at most $L/(3\ln7)$ is therefore at most $e^{-2L/3}$ by summing disjoint first crossings and then averaging. In a separate comparison, on any event with six lists fitting and distance through six at most $P$ to another legal input, the reference expectation of the length of seven times the event indicator is at most $7^{\lceil P\rceil}B$. This follows by multiplying prefix probabilities by the actual length bought. No truncation of list seven is justified by this second comparison.

Use high inner words, integers at least $d+2$. On misses all probe answers before noise equal the orientation, since the tag index exceeds $d$. Set $D_0=\lceil d/2\rceil$ and draw independent small words $x,y,z',w$ on every row, each with exactly four uniform ones among its highest $D_0$ positions. These are high for large $d$. Each position is one with probability at most $4/D_0$ and each target has probability at most $1/\binom{D_0}4$. An idle row has the specified outer bits, all inner gates inactive and probe answers equal to their orientation. Use field complements and the original noise throughout.

Draw the common word $A$ uniformly and independently. Among fitting first lists discard the entire path if a gated purchase or probe touches $A$ or any one-bit neighbor. This costs at most $(d+1)K/n=o(1)$ in probability. The label says nothing about $A$. On this miss no choice of inner words has affected the first replies. All action bits used in the reference are zero.

| List | Outer table | Changes to inner words, cumulative |
|---|---|---|
| 1 | $A$ with flip $E$ | $x$ on all rows |
| 2 | $A$ everywhere | None |
| 3 | $A$ everywhere | Replace $x$ by $y$ on $R$ |
| 4 | $A$ everywhere | Replace $y$ by $z'$ on $S$ |
| 5 | $A$ with flip $G$ | Replace $z'$ by $w$ on $U$ |
| 6 | $A$ with flip $F$ | Make the row of $F$ idle, keep $w$ on the row of $G$ |

The temporary all-equal tables and idle responses are used only in the reference. The learner buys seven after the sixth replies. Pad earlier stops with empty lists.

### Affording the first six purchases

The first two purchases have legal list-one law and hence mean combined length at most $B$ (also when counted only if fitting). For the stopping comparison use the legal list-five table throughout. Charge discrepancies by passing through each intervening replacement up to table five. A change before list $i$ can charge received answers only through list $i-1$. Let $X$ count these charges through five on fitting prefixes, setting charges to zero on the discarded first-list touches.

| Replacement | Purchases charged | Upper bound on mean up to absolute factors |
|---|---|---:|
| Remove $E$ | 1 | $B/T$ |
| Change $x$ to $y$ on $R$ | 1–2 | $B/(da_1)$ |
| Change $y$ to $z'$ on $S$ | 1–3 | $K/(da_1a_2)$ |
| Change $z'$ to $w$ on $U$ | 1–4 | $K/(da_2a_3)$ |
| Introduce the flip $G$ | 1–4 | $Ka_1/T$ |

On the first miss removing $E$ can affect only the addressed outer field. The first purchase is independent of $E$. Through buying two, neither $x$ nor $y$ has informed the purchases on this miss. Through buying three even the first index is unused and the new words $y,z'$ have not affected replies. Through buying four only the first index may have been used and $z',w$ are unused. Each selected field change costs $O(1/d)$ in expectation by the two small-word bit incidences. A probe change needs a target hit with probability at most $2/\binom{D_0}4$, even dropping the block restriction.

For the last line separately introduce $G$ after changing to $w$. An outer purchase names one possible cell. A gated purchase can change on its row only if the corresponding bit of $w$ is one, and a probe only if it hits $w$. Multiplying the row probability $8da_1/T$ by the sparse incidence gives the stated order even for a common-gate purchase. Complements preserve changes. The bounds sum over occurrences fixed from histories through the indicated purchase. Future restrictions can be dropped when upper bounding nonnegative charges.

Now $B/T=O(D\ell)=o(L)$ and $Ka_1/T=O(Dp)=o(L)$ since $D=o(M)$ and $M=o(j)$. The three intervening terms are bounded up to absolute factors by

$$
CL/A_1,\qquad CL/(A_1A_2),\qquad CL/(A_2A_3)
$$

using $j\ell s=L$ and $dj^2/r=L$. Take the constants large enough that Markov loses at most $1/8$ in mass eventually at cutoff $L/(3\ln7)$. Thus, up to $1/8+o(1)$ mass, the first miss holds, all six purchases fit and $X$ meets the cutoff. No affordability of the seventh purchase has yet been used.

### Pricing the last list and forcing an error

Change the list-five table to the list-six reference table through the first five replies. Denote this additional distance by $Y$. Through **buying five** only the first two indices can have entered the history. Neither affected row has used its word $w$ yet. Removing the flip on $G$, introducing the flip on $F$ and making its row idle cost, on fitting purchases,

$$
\mathbb E_* Y=O(Ka_1a_2/T)=O(DL)=o(P).
$$

Indeed for outer fields use the two cell probabilities and for other fields or probes use row probabilities times the same sparse incidences. Stars on expectations denote the reference law. These bounds use only the first two indices. The next answers may disclose $U$.

For the legal law pricing seven, activate a fresh independent small word on the row of $F$ at its true neighboring gate, keeping all other inputs as in six. Its exceptional cell is $F$. Count the additional distance $Y_0$ from idle through six. By **buying six** the triple and $G$ can be exposed. Still $F$ is uniform over $N$ distinct sites in its separate group. A gated read must name the site and a one. A probe needs the site and the fresh small target. Hence

$$
\mathbb E_*Y_0=O(K/(Nd))=O(D)=o(P),
$$

where $N=\Theta(jd/D)$. The bounds on $Y,Y_0$ count fitting purchases before imposing small-distance conditions. Since $L=o(P)$, discarding $X+Y+Y_0>P$ loses $o(1)$ further mass. Let $\mathcal D$ be the event retained so far. It has mass bounded away from zero. With $Q_7$ the full length of seven we obtain

$$
\mathbb E_*[\mathbf1_{\mathcal D}Q_7]\le 7^{\lceil P\rceil}B.
$$

Finally use a different legal input. At the same $F$ replace the idle row's inner word by an independent uniform word $V$ with $q=\lceil64P/\ell\rceil$ ones among the highest $D_0$ positions. Give this row a fair independent action. There are $N_*=\binom{D_0}q$ choices. Eventually $\ln(D_0/q)\ge\ell/10$, so $\ln N_*\ge q\ln(D_0/q)\ge6P$ by the binomial product. The reference, selection of $\mathcal D$ and all seven purchases are independent of $V$. Thus the mass in $\mathcal D$ buying **any** probe hitting the marked pair is at most

$$
(K+7^{\lceil P\rceil}B)/N_*=o(1).
$$

This allows seven to concentrate entirely on the right gate. For the earlier replies count changes $Z$ on gated fields through six from idle to $V$, dropping the miss restriction. The row and block are still hidden through buying six, so the occurrence bound gives

$$
\mathbb E_*Z\le \frac{Kq}{ND_0}=O(Dq)=o(d),
$$

using $D=o(M)$ and $Mq=\Theta(d)$. This is where the lower bound needs the full number of surviving **cells**. Exclude $Z>d/10$ at cost $o(1)$. On the remaining constant mass there is no marked hit, and the distance through six to either final action law is at most $X+Y+Z\le P+d/10$.

For either action the legal distribution of final replies on each such prefix is identical, because the last list misses the marked pair. The arbitrary decision errs with probability one half averaged over these actions under equal weights. Each legal prefix probability separately dominates the reference probability times $7^{-P-d/10}$. Summing and averaging over draws therefore gives

$$
B\ge\Omega\!\left(n\,7^{-P-d/10}\right),
$$

contradicting the assumed polynomial bill since $P=o(d)$. No decoding requirement was imposed. This proves necessity.

## What the finite checks show

[check.py](check.py) enumerates all $4^6=4096$ ordered six-row loads with entries from zero through three. For two groups of four, the prefix guarantee gives $2\cdot4+3-1=10$. This threshold ties the unrestricted guarantee. At total nine the loads $(0,0,0,3,3,3)$ fail even with unrestricted disjoint rows. Yet the prefix rule fails on 120 loads at nine versus 20 for unrestricted choice, and on 288 versus 60 at eight. These **328 strict losses** show why the proof uses a sufficient packing bound without assuming instance-wise optimality.

The [public example](PROTOCOL.md#standalone-arithmetic-check) charges **59 purchases**, including those at the discarded cell. Each of the four groups has 24 equiprobable cell and subset choices. Direct enumeration gives

| Group | $X=0$ | $X=1$ | $X=2$ | $X=3$ | Mean |
|---|---:|---:|---:|---:|---:|
| 1 | 1 | 6 | 9 | 8 | 2 |
| 2 | 7 | 5 | 8 | 4 | 11/8 |
| 3 | 5 | 6 | 9 | 4 | 3/2 |
| 4 | 3 | 5 | 8 | 8 | 15/8 |

The mean is **27/16** overall and the largest conditional mean is **2**, attained only in group one. Independently, for prefix length $h'$ let $k=\max(h'-1,0)$. If the subset contains position zero with indicator $i$, and contains $u$ of the $k$ other paid positions, the count is $i(1+\mathbf1_{\{h'>0\}})+u$ with multiplicity $\binom ku\binom{3-k}{2-i-u}$. This reproduces every entry. Each purchase at a kept cell contributes with probability $1/8$ conditional on its group. These are finite checks of counts only.

## Relation to prior work and proof boundary

[Miller and Pelc](https://arxiv.org/pdf/1506.07952#page=1) study advice size at a prescribed traversal cost for graph search. [Braverman, Mao and Weinberg](https://arxiv.org/pdf/1603.04941#page=1) study the number of interactive rounds and comparisons for selection and partition with noisy comparisons. Here advice concerns a location while loss concerns a vector of decisions. The same seven-list policy must satisfy a per-input tail and an expectation including mistakes. We adapt the [two parallel retries and legal prefix comparisons](../284-formal/README.md) to weighted row costs and a packing of cells within one advice class.

From the repository root use Linux Lean 4.34.1 with `leanchecker` on PATH, Python 3.10 or newer, GNU `sha256sum` and writable scratch `TMPDIR`.

```bash
bash research/adaptive_growth/297-formal/verify.sh
```

The [verifier](verify.sh) checks [local hashes](SHA256SUMS) and [54 released inputs](PREVIOUS.sha256), builds 29 modules with warnings fatal, replays them in the kernel and compares [106 axiom reports](axioms.txt). It compares thirteen earlier results and the [new output](results.txt) byte for byte. Expect `Advice checks match`.

* [Packing.lean](Packing.lean) proves the prefix surplus and existence of the required number of whole-row groups as a decomposition of the original list. Distinct input rows therefore remain separate. [Advice.lean](Advice.lean) proves the weight identity, the count of sites below a prefix and the scaled exposure bound given distinct sites, coverage and bit frequencies. The six new reports use only subsets of `propext`, `Classical.choice` and `Quot.sound`.
* The [released layer](../284-formal/Layer.lean) connects activation to channel distance. The [released prefix lemmas](../284-formal/Prefix.lean) check likelihood and paid coverage inequalities and the action comparison on a miss. Applying them to the random histories, the group and word draws, the tail and expectation estimates, the schedule and the asymptotic theorem are paper arguments.
* The criterion is asymptotic. It leaves sharp constants, other overrun limits and alternative message timing open. It gives no finite optimum for the game or empirical claim about neural training.
