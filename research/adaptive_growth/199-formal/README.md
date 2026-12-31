# Noise before XOR removes the reserve saving

[Issue #199](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/199) · [Frozen protocol](PROTOCOL.md) · [Channel](Component.lean) · [Mixed widths](Budget.lean) · [Exact bills](results.txt)

**No allowed width gives a smaller reserve order than width one.** Let $d\ge3$, $n=2^d$ and $m=\lceil d/\ln d\rceil$. With independent input flips and six synchronized lists, the least deterministic capacity supporting worst expected bill $O(md\ln d)$ has order

$$
\boxed{K=\Theta(md^2)=\Theta(d^3/\ln d)}\qquad(1\le s\le d).
$$

This holds even if the learner can mix widths within each late list and act without recovering the addresses. With this input noise a quadratic cap forces worst expected bill at least $2^{d-o(d)}$. The position of the noise matters for a structural edit evaluated from one-bit measurements.

| Measurement and feedback rule | Reserve order at that bill |
|---|---:|
| [Width one, six synchronized lists](../163-formal/README.md) | $md^2$ |
| [Late width up to $s$, one flip after XOR](../187-formal/README.md) | $md^2/s$ |
| Late width up to $s$, one flip per input before XOR | $md^2$ |
| [Width one, feedback after each read](../151-formal/README.md) | $d^2$ |

There are two qualifications about constants. For a separate fixed-list address task we obtain a sharp leading coefficient achieved by singletons. For the full adaptive game the best reserve coefficient at a given expected-bill coefficient remains open. At some small fixed fees a parity can strictly improve a pair estimate, even though the optimized validated policies in our eight finite comparisons tie width one.

## Experiment and cost

Nature fixes one row $(i_a,j_a,b_a)$ per edit before the learner draws private coins. Both addresses are integers in $[0,n)$ and $b_a$ is a bit. Keep the [original width-one columns](../67-formal/PROTOCOL.md).

* An outer field reads one bit of $i_a$. An inner field gated to block $u$ reads one bit of $j_a$ when $i_a=u$ and zero otherwise. Keep complements and duplicate singleton checks.
* A probe names a block $u$, target $v$, tag $0\le t<2n$ and orientation $f\in\{0,1\}$. It returns $b_a$ on the matching pair and $f$ outside the block. Within the block on a miss it returns $f$ XOR bit $j_a-\mathbf 1_{\{j_a>v\}}$ of $t$, low bit first with zero padding. The tag-zero orientations therefore give $(b_a,b_a)$ on a hit and $(0,1)$ on a miss.

Enabling the specified residual unit changes prediction zero to one, saving $y-1/2$ under half squared loss on binary label $y$. The original label pairs each sum to one except the $2n$ matching probe pairs, which each sum to $2b_a$. Thus enabling saves $(2b_a-1)2n$. A wrong keep or enable decision costs $2n$. Extra measurements leave these labels unchanged.

Commit up to six lists across all edits, each before seeing any of its replies. Allow empty lists, joint randomization, stopping, arbitrary allocation after each completed list and final decisions using the whole transcript. Ordinary reads flip independently with probability $1/8$. In lists four through six a read can also select $w$ distinct positions, $1\le w\le s$, of a single outer address or one gated inner field of one edit. Flip each selected bit independently with probability $1/8$ **after gating and before XOR**, fresh on every use. Return only the parity with no extra noise. Each resulting bit costs one. Storage, computation and unused capacity are free. For actual reads $Q$ and wrong decisions $H$, require

$$
Q\le K\text{ on every seed, row vector and reply path},\qquad
B=\max_{\text{row vectors}}\mathbb E[Q+2nH].
$$

Every edit needs an action even at exhaustion. All logs below are natural unless marked otherwise.

## What one wide read buys

Set $x_w=(3/4)^w$. The product of the independent flip signs has mean $x_w$, so the returned bit disagrees with the noiseless parity with probability $p_w=(1-x_w)/2$. For example $p_1=1/8$, $p_2=7/32$, $p_4=175/512$ and $p_8=58975/131072$. This law applies even to inactive gates. [`Component.channel`](Component.lean) counts the even and odd error masses exactly.

For the same width and different noiseless answers, the relative entropy between the two reply laws in either direction is

$$
k_w=x_w\ln\frac{1+x_w}{1-x_w},\qquad k_1=\tfrac34\ln 7.
$$

If they agree the divergence is zero. The useful inequality is

$$
w k_w < k_1 \quad(w\ge2). \tag{1}
$$

Indeed $2k_2/k_1=(3/2)\ln(25/7)/\ln 7=0.981262\ldots<1$ since $25^3<7^5$. The function $\ln((1+x)/(1-x))$ is convex on $[0,1)$ and vanishes at zero. Thus for $w=t+2$,

$$
k_w\le (9/16)^t k_2,\qquad (t+2)(9/16)^t\le 2.
$$

The latter sequence decreases because $9(t+3)\le16(t+2)$. This yields the rational envelope

$$
a_0=0,\qquad a_1=1,\qquad a_{t+2}=\tfrac12(9/16)^t.
$$

For $w\ge1$, $k_w\le k_1 a_w$ and $w a_w\le1$. We use index zero only when a read has no outer inputs and cannot distinguish two idle blocks. Under one flip after XOR all widths instead have divergence $k_1$ on a changed signal. Counting inputs without adjusting reliability would retain a spurious factor of $s$ here.

## Lower bound for arbitrary six-list rules

Let $d\ge8$, $N=\binom d3$ and $1\le r\le m$. Put

$$
\gamma=1-K/n-2K/N,\qquad
U=3k_1\left(\frac{r\min(B,K)}{md}+\frac{K}{rd}\right).
$$

For $\gamma>0$ we show

$$
B\ge n\exp\left(-\frac{U+\ln 2}{\gamma}\right). \tag{2}
$$

We adapt the [synchronized anchor comparison](../187-formal/README.md#block-coverage). The new step compares **whole prefix laws** before imposing the misses. This avoids conditioning a fourth-list likelihood increment on the fifth purchases it helped select.

### The reference law and misses

Make the following draws independently of the seed and channel noise.

1. Draw independent uniform outer addresses $i_a$ and independent positions $h_a$ uniform from $\lfloor d/2\rfloor$ through $d-1$. The anchor rows are $(i_a,2^{h_a},0)$.
2. Choose a uniform size-$r$ subset $S$ of edits independently of the anchors. For each selected edit independently draw $u_a$ uniformly from the $N$ blocks at Hamming distance three from $i_a$, a uniform inner address $j_a$ and a fair bit $b_a$. The legal alternative input replaces the selected anchors by $(u_a,j_a,b_a)$.
3. Choose an auxiliary mark $F$ uniformly from $S$ independently of the other draws given $S$. Disclose none of these variables.

An idle edit at $i$ keeps the outer fields of $i$, makes every inner gate inactive and returns every probe's orientation. Respect complements and evaluate the ordinary or parity channel on these signals. Define law $P$ on the draws, seed and replies through list five by the following reference signals.

| Lists | Outside $S$ | Selected peers | Mark $F$ |
|---|---|---|---|
| 1 and 2 | anchor | anchor | anchor |
| 3 | anchor | idle at $i_a$ | idle at $i_F$ |
| 4 | anchor | alternative | idle at $i_F$ |
| 5 | anchor | alternative | alternative |

Every finite reply string has positive probability under the physical channels at fixed seed. The cap therefore applies to these histories. Under $P$ the first three **purchases** have the legal anchor law, are independent of the subset, and together cost at most $\min(B,K)$ in expectation.

Assign each gate and probe to its named block and every outer read to dummy block zero within its edit. A parity still names just one block. Let $G$ require all of the following.

* List one misses the corresponding anchor blocks on all edits. Call this first event $A$. It fails with probability at most $K/n$.
* Lists one through three miss each selected edit's alternative block. Given the anchors and subset, these purchases are independent of the alternative blocks. The failure probability is at most $K/N$ over the entire pool.
* Lists four and five on the mark miss its alternative block. Conditional on anchors, subset, mark and peer alternatives, the reference history through the fifth purchase is independent of $u_F,j_F,b_F$. Again the failure probability is at most $K/N$.

Each estimate uses one possible block per actual read, including repetitions. Hence $\pi=P(G)\ge\gamma$.

### A second law with bounded relative entropy

Define $R$ with the **same** auxiliary draws and seed. If $A$ fails, use $P$ throughout. This choice is available before the first reply because $A$ depends only on the first commitment and the anchors. On $A$ make just two changes to $P$.

* In lists one through three, all selected edits use idle at $u_a$.
* In list four the mark uses idle at $u_F$.

On $G$ the prefix density under $R$ equals that under the legal alternative input. Indeed, every substituted signal is the actual one on the specified misses. All other signals are already the correct ones, including the peer replies in list four and every reply in list five. This is equality along the same answer path. In particular $R(G)$ equals the probability of $G$ in the alternative experiment.

To bound $D(P\Vert R)$, fix the draws and seed and factor each prefix likelihood into its conditional reply probabilities. On the same past, purchases coincide. Take the expected log ratio under $P$ successively for each committed list, then average over the draws and seed. Independent errors within a list give a sum of divergences, one for each read with a changed noiseless signal. An ordinary change costs $k_1$. The fifth list has zero conditional divergence even though its allocation can be highly informative.

**Early lists.** On $A$, list one has no departures from idle at $i_a$ and list three is idle on selected edits. Conditional on $A$, seed, anchor blocks and first replies, the positions $h_a$ remain uniform because the first list missed every corresponding block. List two is already chosen. A gated bit can depart from idle for at most one position. A probe has the same property since every inner miss uses a tag index at least $2^{\lfloor d/2\rfloor}-1\ge d+1$. Thus each nonglobal occurrence contributes at most $2/d$ in expected changes. For an outer occurrence the positions differing between $i_a$ and $u_a$ have probability $3/d$ per coordinate, by the uniform distance-three layer. These charges concern disjoint read types. Selection has probability $r/m$ independently of the early purchases and $A$. These bounds also apply after weighting by the indicator of $A$, because it is fixed before the first reply and only nonnegative expected changes are counted. The first three lists therefore contribute at most $3k_1 r\min(B,K)/(md)$.

**List four.** Given the anchors, subset and reference history at commitment, the mark is uniform on the $r$ choices and its alternative is uniform on its layer. For a paid observation $q$, let $w(q)$ count its outer inputs and let $H(q)$ count the (mark, alternative block) choices on which its idle signal changes on the mark. A gate or probe has $H(q)=0$. Each outer position belongs to one edit and changes on $\binom{d-1}2=3N/d$ alternatives. A changed output needs at least one changed position. Cancellations can only decrease the count. Thus

$$
d\sum_{q\text{ in list four}}H(q)a_{w(q)}
\le 3N\sum_q w(q)a_{w(q)}\le 3NK. \tag{3}
$$

[`Component.fourthBudget`](Budget.lean) proves this for any such list after multiplying by $2\cdot16^d$. Dividing (3) by $drN$ and multiplying by $k_1$ bounds the fourth-list divergence by $3k_1K/(rd)$. The estimate uses the unconditioned mark at commitment, before learning whether list five will hit it. Thus $D(P\Vert R)\le U$.

### Charging the terminal choice

Group the log likelihood ratio by $G$ and its complement. The log-sum inequality gives

$$
U\ge D(P\Vert R)\ge
\pi\ln\frac{\pi}{R(G)}+(1-\pi)\ln\frac{1-\pi}{1-R(G)}
\ge \pi\ln\frac{1}{R(G)}-\ln 2
$$

with the continuous convention at endpoints. Hence $R(G)\ge\exp(-(U+\ln2)/\gamma)$.

In the legal alternative experiment, fix a good prefix, the seed and every draw except $j_F,b_F$. Membership in $G$ and the prefix likelihood do not depend on these two variables. They remain uniform and independent. The final list is now fixed. Other edits' final replies can also be fixed since they do not use the marked row. If the marked final list has length $\ell$ and probes $v$ distinct inner targets in the marked block, then for all other $n-v$ inner addresses every reply has the same law on both bits. Even a full-width inner parity can tell the learner about the address only after the final probes are committed. Averaging the final reads and action loss on the mark gives at least

$$
\ell+n(1-v/n)\ge n.
$$

This includes an empty list and previously chosen actions. The full bill dominates this contribution on $G$, and its expectation under the alternative mixture is at most $B$. Thus $B\ge nR(G)$, proving (2).

### Taking the limit

Suppose $\limsup B/(md\ln d)\le C$ with fixed $C\ge1$ and let $L=\ln2/k_1$. Along any subsequence with $K/(md^2)$ bounded, $\gamma\to1$ since $md^2=O(d^3/\ln d)$. Equation (2) implies $U/k_1\ge (L-o(1))d$. Take $r=\lfloor Ld/(6C\ln d)\rfloor$, eventually in $[1,m]$. The early term divided by $k_1$ is at most $(L/2+o(1))d$, leaving $3K/(rd)\ge(L/2-o(1))d$. Since $r/m\to L/(6C)$,

$$
\liminf \frac{K}{md^2}\ge \frac{L^2}{36C}.
$$

This also holds if the ratio diverges. For $K=O(d^2)$ alone, take $r=\lceil\sqrt m\rceil$ and use $\min(B,K)\le K$. Then $U=O(d/\sqrt m)=o(d)$, giving the claimed exponential bill.

## A width-one policy paying for all rejections

Specialize the [validated construction](../187-formal/README.md#validate-first-when-the-width-is-small) to singleton readings. Write $e_t$ for odd majority error in $t$ copies. For $\alpha=\sqrt7/4$, $e_t\le\alpha^t$ by applying Markov to $7^Z$ for the number of flips $Z$, since $\mathbb E7^Z=(7/4)^t$.

Take the least odd $h\ge4\log_2 d$ and $l=2d+1$. In lists one and two estimate each outer bit and then each inner bit gated to the estimated block using $h$ copies per bit. In list three take separate majorities of $l$ copies per tag-zero orientation. Accept agreements. Each edit pays $P_0=2dh+2l$. For hit probability $v=(1-e_h)^{2d}$, $e=e_l$ and $f=2e(1-e)$, the rejection and unconditional wrong agreement probabilities are

$$
D_0=v f+(1-v)(1-f),\qquad W=v e^2+(1-v)e(1-e).
$$

A miss produces an agreement precisely when one majority is wrong. Thus $D_0\le 2/d+2e$, $W\le e$ since $e_h\le d^{-2}$. Also $e<1/n$.

For each served rejection start fresh, using $l$ copies per address bit in lists four and five and $l$ copies of the first tag-zero orientation at the new pair in list six. Pay $T=(2d+1)^2$ even if an address estimate fails. On the worst bit, one, the error is $E=e+(1-2e)(1-(1-e)^{2d})\le (2d+1)e$. Zero has error $e$. Fresh errors are independent of the initial outcomes.

If only $k$ full retries fit, serve in index order. With $J$ rejections the fee is $mP_0+T\min(J,k)$ and every remaining decision is a fair guess. The rule buys no unusable partial attempt. Spending an extra $z$ reads and discarding them before guessing would add $z$ to that path's bill. With $J\sim\operatorname{Bin}(m,D_0)$ the worst expected bill is exactly

$$
mP_0+2nmW+(T+2nE)\mathbb E\min(J,k)+n\mathbb E[(J-k)_+].
$$

Take **$k=m$**. Even simultaneous rejection on every edit fits $m(P_0+T)=O(md^2)$ and the bill is $O(md\ln d)$. The lower bound already allows a learner to use every partial observation before acting.

## A sharp constant for a narrower question

Suppose one list of at most $q$ parity measurements must recover **one unrestricted $d$-bit address** with error at most $2^{-d}$ at each word. There is no preceding information, gating or probe. Private randomization is allowed. Then the smallest cap satisfies

$$
q=\left(\frac{\ln 2}{c_1}+o(1)\right)d^2,\qquad
c_w=-\tfrac12\ln(1-x_w^2),\qquad c_1=\ln(4/\sqrt7).
$$

A singleton majority of odd length at least $(d\ln2+\ln d)/c_1$ per bit suffices by the previous tail estimate and a union bound, using the least such odd length.

For necessity, $w c_w\le c_1$, strictly for $w>1$. For two inputs this follows from $(175/256)^2>7/16$. For larger widths use convexity of $-\ln(1-z)$ at $z=x_w^2$, and the same geometric decay as in (1).

Fix a list and two words differing in coordinate $i$. Only reads containing $i$ distinguish them. Write $T_i$ for the sum of $c_w$ over those reads and $P_0',P_1'$ for the two reply laws. Their geometric mean has total mass $\exp(-T_i)$ by independence. Normalize it to a probability measure. Under this measure the distinguishing replies are independent fair bits. The log likelihood ratio $Z$ is centered with variance at most $128T_i$, since each such term has magnitude $\ln((1+x_w)/(1-x_w))\le8x_w$ and $c_w\ge x_w^2/2$.

The best equal-prior binary error equals half the sum of the pointwise minima. Writing each minimum as the geometric mean times $\exp(-|Z|/2)$ and applying Jensen and Cauchy–Schwarz gives a lower bound

$$
\tfrac12\exp(-T_i-\sqrt{32T_i}).
$$

Average over the seed and a uniform coordinate, using the all-zero word and the corresponding neighbor. For the test between these two words, report zero precisely when the word decoder reports the all-zero word. Its average error is at most $2^{-d}$. The displayed function is convex and decreasing in $T_i$ and $\sum_i T_i=\sum_{j=1}^{q'} w_j c_{w_j}\le q c_1$ for each list, where $q'\le q$ is its length. Thus $q c_1/d+\sqrt{32q c_1/d}\ge(d-1)\ln2$. This proves the coefficient. The six-list game can avoid accurate address recovery, so this coefficient has no automatic extension to its optimal bill.

## Exact comparisons

Use the [frozen menus](PROTOCOL.md#matched-finite-comparisons). At depths four and eight the pools have three and four edits respectively. In the validated family choose a vector of initial odd sizes through $l$, allowing zero for an immediate guess. Each positive size replaces both $h$ and the initial orientation count by that size. Direct service skips validation. Each recovery makes fresh address estimates in lists four and five and buys $l$ copies of orientation zero at the new pair in list six.

### Decoding under heterogeneous reliability

For each group use maximum likelihood with uniform ties. For a mask repeated $t$ times with $j$ observed ones, its likelihood given noiseless zero is proportional to $(1-p_w)^{t-j}p_w^j$. Interchange $p_w,1-p_w$ for noiseless one. Multiply over masks and count multiplicities $\binom tj$ when summing histories. The [script](check.py) uses only integers and fractions. It computes success on transmission of zero. Translation by any word preserves the conditional error including on ties, even when several words have the same noiseless answers. For pair designs the script separately sums the maximum likelihood over histories divided by four, the uniform-prior success. It checks every winning pair design against the first method.

The original menus include bit repetitions, both bits and their XOR equally often per pair, and the released four-bit designs. We reprice all of them, checking the post-aggregation channel against the earlier group probabilities. We then allow every pair design $(a,b,c)$ buying $a,b$ copies of the two respective bits and $c$ of their XOR, $0\le a\le b$, $c\ge0$, $1\le a+b+c\le2l$. Use one design across all pairs in a recovery. The expanded width-one control has the same flexibility with $c=0$.

**A finite exception to singleton dominance.** At five reads $(2,2,1)$ succeeds with probability $56791/65536$, above the best plain $1715/2048$ from $(1,4,0)$ or $(2,3,0)$. At three and seven reads the best designs with and without parity tie. Over one through 34 reads the best design using a parity strictly wins at five and at each odd fee from nine through 33. It loses at every even fee. These are pair success probabilities at matched fees. The pooling objective also prices the possibility of buying fewer reads and the displaced recovery of another edit.

### From pair success to a bill

For group length $g$, $b'$ purchases per group and success probability $p$, a retry costs and errs at worst as follows.

$$
T'=2(d/g)b'+l,\qquad E'=e_l+(1-2e_l)(1-p^{2d/g}).
$$

All bits one attain the worst case simultaneously. On every earlier path, multiply outer group success probabilities and then inner group probabilities given a correct outer block. A final miss returns noiseless zero. Rejections and wrong agreements have the row-independent probabilities above. Guessing uses zero reads and incurs expected loss $n$.

Enumerate sorted initial vectors, convolve the independent rejection indicators and pay every initial read, immediate guess and wrong agreement. Given the count of rejections, minimize the sum of $T'+2nE'$ under the remaining cap by enumerating the first recovery choice recursively. The full balance and all edits are available in the direct case. A choice can be discarded if another costs no more and has **strictly** smaller bill. Keep tied multisets. The script reconstructs the winning validated prices by ordered agreement and rejection patterns, with every peak checked against the cap. [Exact results](results.txt) include ties, guesses and error components.

The table gives worst expected bills to six decimals. V and D mean validated and direct. Post 2 and Post 4 use the earlier single-flip channel at those maximum widths. Input uses component noise. Walk is the [pooled width-one control](../151-formal/README.md#exact-finite-checks) with stopping lead and orientation count $(1,1)$ at four and $(2,5)$ at eight. It pays partial attempts, accepts a finish on the last read and guesses for all unfinished edits.

| Depth | Cap | Guess | Walk | V Post 2 | V Post 4 | V Input | D Post 4 | D Input | D Input expanded |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 90 | **48** | 86.800413 | **48** | **48** | **48** | **48** | **48** | **48** |
| 4 | 141 | **48** | 90.254523 | **48** | **48** | **48** | **48** | **48** | **48** |
| 4 | 189 | **48** | 90.740692 | **48** | **48** | **48** | **48** | **48** | **48** |
| 4 | 333 | **48** | 90.788250 | **48** | **48** | **48** | **48** | **48** | **48** |
| 8 | 504 | 1024 | **304.374876** | 545.406079 | 535.608012 | 566.145766 | 530.449866 | 747.259754 | 730.609076 |
| 8 | 636 | 1024 | **300.686654** | 517.771288 | 504.292281 | 546.302462 | 530.449866 | 711.260519 | 711.260519 |
| 8 | 764 | 1024 | **300.391987** | 512.523805 | 498.340833 | 542.535940 | 530.449866 | 711.260519 | 711.260519 |
| 8 | 1660 | 1024 | **300.364661** | 512.131654 | 497.901451 | 542.252893 | 530.449866 | 711.260519 | 711.260519 |

* Under input noise **V ties width one exactly** at every cap, including both expansions. D also ties width one within each menu. At depth four all optimized menus guess immediately. At eight the walk wins throughout.
* At eight the validated winners use five initial copies. They retry with seven per bit on up to one, two, three and four rejections respectively and guess on excess. For example at 764, four rejections spend $360+3(129)=747$ and force a guess. The two names `bit7` and `P7.7.0` in the expanded menus describe equivalent readings.
* At 504 expanded direct service improves by using $(5,7,0)$ on one edit and seven copies per bit on the others. This costs $113+3(129)=500$. The gain survives removal of every parity. Unequal allocation explains it. There is no global finite optimum claim.

### Partial service at 764

The [public calculation](PROTOCOL.md#public-calculation-for-independent-checking) uses seven initial copies instead. For the first two rejections the group $(4,4,4)$ has success $66621197671/68719476736$, down from $2111917199/2147483648$ under one flip after XOR. The third gets one ordinary read per address bit. Guess on the fourth. Write $r_0$ for the rejection probability at seven initial copies per bit and orientation, and use the corresponding $W$.

The expected counts at 113 and 33 reads from the binomial law are $A=4r_0-4r_0^3+2r_0^4$ and $C_3=4r_0^3-3r_0^4$. With the respective errors $E_2,E_1$ from the retry formula, the peak is 763 and the three quantities are

$$
\Pr(\text{guess})=r_0^4,\quad M=504+113A+33C_3,\quad
B=M+512(4W+A E_2+C_3 E_1+r_0^4/2).
$$

The ordered outcomes give **0.000123**, **551.247445** and **601.404394**. An independent calculation of the public example matched the exact pair success and all three prices to six decimals. The post-aggregation bill was 581.208460. Only retry error changes in this comparison.

## Prior work and scope

[Li and Médard, equation (4)](https://arxiv.org/pdf/1801.04462#page=3) give the attenuation of each Boolean Fourier component under independent input flips. A parity of width $w$ is a single degree-$w$ character. [Kim and Chung, Theorem 1 and Remark 2](https://arxiv.org/pdf/2001.11775#page=5) analyze exact recovery under random independent XOR queries with degree-dependent errors. Their homogeneous-worker degree score here is $w(1-\sqrt{1-x_w^2})$. It actually ranks two above one, since $2(1-\sqrt{175}/16)>1-\sqrt7/4$. Their random coverage criterion and the deterministic list exponent above price different recovery experiments. Neither of those comparisons by itself bounds the adaptive bill for gated keep or enable decisions.

The result isolates the noise placement in this stylized sensor model. It rules out an order saving even with one unit charged per aggregate. Shared component errors, observations of the constituent bits or other combining functions would require a new analysis. The calculation makes no training or field claim.

## Reproduction and proof boundary

On Linux use Lean 4.34.1 with `leanchecker`, GNU `sha256sum`, Python 3.10 or later and a writable scratch `TMPDIR`. From the repository root run

```sh
bash research/adaptive_growth/199-formal/verify.sh
```

[verify.sh](verify.sh) checks the [manifest](SHA256SUMS) and [35 pinned inputs](PREVIOUS.sha256), builds with warnings fatal and runs each kernel replay in a fresh directory. The run with Python 3.12.3 matched all 70 [axiom reports](axioms.txt) across 20 modules and compared eight released result files and the current one byte for byte. No proof placeholders were used.

* [Component.lean](Component.lean) proves the channel counts, the arithmetic at width two and the scaled envelope bound. `Component.two` uses no axioms. `Component.channel` uses `propext`, `Classical.choice` and `Quot.sound`. The remaining new reports use `propext` and `Quot.sound`.
* [Budget.lean](Budget.lean) proves (3) for an arbitrary common list with the stated coordinate incidence hypothesis and input length bound. `Component.fourthBudget` uses the actual changes between idle signals and an integer toll per change.
* The analytic comparison of divergences, mapping of legal inputs to the reference laws, entropy chain and event bounds, last-list price under varying noise, constructions, asymptotics and fixed-list coefficient are paper arguments. Earlier uniform-noise terminal likelihood lemmas are replayed only as controls. The finite optimizations are exact synthetic calculations outside Lean.
