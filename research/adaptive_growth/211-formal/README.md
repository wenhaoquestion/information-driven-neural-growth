# One bit can improve detection and still leave the same reserve

[Issue #211](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/211) · [Frozen protocol](PROTOCOL.md) · [Finite inequality in Lean](Compression.lean) · [Exact checks](results.txt)

**The reserve order survives arbitrary Boolean compression.** Let $d\ge3$, $n=2^d$ and $m=\lceil d/\ln d\rceil$. With six synchronized lists, width one through list three and any one-bit summary of one freshly corrupted address field per late read, the least deterministic capacity supporting worst expected bill $O(md\ln d)$ has order

$$
\boxed{K=\Theta(md^2)=\Theta(d^3/\ln d)}.
$$

For the stated bill, even a full truth table chosen from all earlier replies cannot recover the quadratic cap. With $K=O(d^2)$ the worst expected bill is at least $2^{d-o(d)}$. The result allows decisions without estimating either address.

There is a real gain on a smaller task. With one outer read to distinguish a known base from a random address three bits away, the optimal Boolean rule has advantage over chance of order $1/\sqrt d$. The best parity has advantage of order $1/d$. A threshold also beats the parity bound on summed divergence by a constant factor for large $d$. What limits the full game is that **the sum still has the same order**.

| Shared service at the stated expected bill | Deterministic reserve order |
|---|---:|
| [Width one, six lists](../163-formal/README.md) | $md^2$ |
| [Late XOR of up to $s$ inputs, one error after aggregation](../187-formal/README.md) | $md^2/s$ |
| [Late XOR, independent errors on inputs](../199-formal/README.md) | $md^2$ |
| Any late Boolean map, independent errors on inputs | $md^2$ |
| [Width one with feedback after every read](../151-formal/README.md) | $d^2$ |

The proof gives no sharp coefficient for the adaptive reserve. All logs are natural unless a base is indicated.

## Structural decision and timing

Nature fixes all rows $(i_a,j_a,b_a)$ before private coins. Each edit has two integer addresses in $[0,n)$ and a bit. Keep the [original menu](../67-formal/PROTOCOL.md).

* An outer field reads one bit of $i_a$. An inner field gated to $u$ reads one bit of $j_a$ if $i_a=u$ and zero otherwise. Retain complements and duplicate singleton checks.
* A probe specifies block $u$, inner target $v$, tag $0\le t<2n$ and orientation $f\in\{0,1\}$. On the matching pair it returns $b_a$. Outside the block it returns $f$. Within the block on an inner miss it returns $f$ XOR bit $j_a-\mathbf 1_{\{j_a>v\}}$ of $t$, low bit first with zero padding. Thus the tag-zero pair returns $(b_a,b_a)$ on a hit and $(0,1)$ on a miss.

Each ordinary read flips independently with probability $1/8$. In lists four through six, a read may also choose distinct positions from a **single** outer address or one gated inner field of one edit. Independently flip each selected bit with probability $1/8$ after gating, fresh at every use. Return any Boolean function of this vector with no further noise. The selected positions and function are committed with the list. Each observation costs one, including constants and repeats. Full-width reads include smaller ones by ignoring positions.

Enabling the specified residual unit takes prediction zero to one and saves $y-1/2$ under half squared loss on binary label $y$. In the original game all label pairs sum to one except the $2n$ matching probe pairs summing to $2b_a$ each. Enabling therefore saves $(2b_a-1)2n$. Extra measurements leave those labels unchanged. A mistaken keep or enable decision costs $2n$.

Commit each of at most six lists across **all edits** before any of its replies. Allow arbitrary joint randomness, allocation using earlier replies, early stopping and empty lists. Every edit needs a final decision. For actual reads $Q$ and mistakes $H$ require

$$
Q\le K\text{ on every seed, row vector and reply path},\qquad
B=\max_{\text{row vectors}}\mathbb E[Q+2nH].
$$

Computation, storage, function choice and unused capacity are free. This isolates the cost of sensing for a specified structural intervention.

## The information in one compressed read

### The three-position layer

Fix a base address and a committed outer read. Translate the base to zero by XOR and absorb that translation into the function. Generate all $d$ noisy bits, even those the function ignores. Write $P$ for the law at the base and $P_T$ for the law when exactly the coordinates in triple $T$ differ. Let $N=\binom d3$ and $v=36/7$. For $Y\sim P$, the individual likelihood factors are independent with

$$
L_i(Y)=\begin{cases}7&Y_i=1,\\1/7&Y_i=0,\end{cases}
\qquad \mathbb E_P L_i=1,\qquad \mathbb E_P (L_i-1)^2=v.
$$

Put $V_T=\prod_{i\in T}L_i-1$. This is the centered density of $P_T$ relative to $P$. The matrix of inner products of these functions has entries

$$
G_{ST}=\mathbb E_P V_S V_T=(1+v)^{|S\cap T|}-1.
$$

Overlapping triples have positive inner product. Every entry is nonnegative and every row has the same sum $\Lambda$. For a fixed triple each subset of $k$ of its positions lies in $\binom{d-k}{3-k}$ triples. Expanding the product therefore gives

$$
\lambda_d=\frac{\Lambda}{N}
=\frac{9v}{d}+\frac{18v^2}{d(d-1)}+\frac{6v^3}{d(d-1)(d-2)}. \tag{1}
$$

### A bound uniform in the output bias

Let $F$ be the returned bit, $p=P(F=1)$, $q_T=P_T(F=1)$ and $\Delta_T=q_T-p$. Then

$$
\sum_T \Delta_T^2\le\Lambda p(1-p). \tag{2}
$$

Indeed, for any real coefficients $a_T$, symmetry, nonnegative entries and $2a_Sa_T\le a_S^2+a_T^2$ give

$$
\mathbb E_P\left(\sum_T a_T V_T\right)^2\le\Lambda\sum_T a_T^2.
$$

Take $a_T=\Delta_T=\mathbb E_P[(F-p)V_T]$. Apply Cauchy–Schwarz to the inner product of $F-p$ with that sum, cancelling the sum of squares only when positive. [`OneBit.boolean`](Compression.lean) proves (2) in integer form. The variance factor is essential when the output is extremely biased.

For $p=0$ or $1$ the function is constant on the full cube by positive support. Its divergence is zero for every alternative. Otherwise the two output likelihood ratios $q_T/p$ and $(1-q_T)/(1-p)$ lie in $[1/343,343]$, as conditional averages of the raw density. Write $D(p\Vert q)$ for relative entropy between Bernoulli laws. For $z\ge1/343$,

$$
z-1-\ln z\le 5(z-1)^2.
$$

To see this, Taylor's integral remainder gives the multiplier $\int_0^1 (1-t)/(1+t(z-1))^2\,dt$, decreasing in $z$. At $1/343$ it is below five using $\ln343<5.85$ (also checked by the bounded series in [check.py](check.py)). Average the scalar inequality over the two base outputs. The linear term vanishes. We obtain the **base-to-alternative** bound

$$
\sum_T D(p\Vert q_T)\le 5\sum_T\frac{\Delta_T^2}{p(1-p)}
\le 5\Lambda=O(N/d). \tag{3}
$$

A singleton changes on $3N/d$ triples and contributes $k_1=(3/4)\ln7$ on each, proving tightness in order. No bias cutoff or continuity approximation to a finite shift is needed.

### Which earlier inequalities apply?

[Acharya, Canonne, Sun and Tyagi, proof of Theorem 2, equation (11)](https://arxiv.org/pdf/2010.06562#page=14) project a centered output function onto orthogonal perturbations. Here even two distinct triples can share two coordinates. The row sum above replaces orthogonality and accounts for the correlations exactly.

[Barnes, Han and Özgür, Theorem 1](https://arxiv.org/pdf/1902.02890#page=3) give a Fisher information trace bound under quantization. A local embedding does work for the squared changes. Use density $1+\sum_T\theta_T V_T$ relative to $P$ in a small neighborhood of zero. It is positive there by finiteness. The score covariance at zero is $G$ and the one-bit Fisher trace is exactly $\sum_T\Delta_T^2/[p(1-p)]$ for nonconstant outputs. Their one-bit bound gives $2\Lambda$ at zero (or by shrinking the neighborhood). The direct argument gives $\Lambda$. Passing to finite directional relative entropy requires additional control, here the raw likelihood floor. The adaptive purchases and final action still need separate treatment.

## From a fixed read to the adaptive reserve

We use the [two prefix laws from the parity proof](../199-formal/README.md#lower-bound-for-arbitrary-six-list-rules) and replace its fourth-list calculation. For $d\ge8$, $1\le r\le m$, put

$$
\gamma=1-K/n-2K/N,\qquad
U=\frac{3k_1 r\min(B,K)}{md}+\frac{5\lambda_d K}{r}.
$$

If $\gamma>0$ we claim

$$
B\ge n\exp\left(-\frac{U+\ln2}{\gamma}\right). \tag{4}
$$

### Two legal input mixtures

Draw independent uniform outer addresses $i_a$ and positions $h_a$ uniform from $\lfloor d/2\rfloor$ through $d-1$. The anchors are $(i_a,2^{h_a},0)$. Choose an independent uniform subset $S$ of $r$ edits. For each selected edit draw $u_a$ uniformly at Hamming distance three from $i_a$, an independent uniform inner address $j_a$ and a fair bit $b_a$, independently across edits. The alternative input replaces the selected anchors by $(u_a,j_a,b_a)$. Mark one edit $M$ uniformly in $S$, independently given $S$. Disclose none of these draws. They are independent of the seed and measurement noise.

An idle edit at block $i$ keeps outer fields at $i$, makes all gates inactive and returns each probe's orientation before noise. Respect complements. For a compressed gate, flip the inactive zeros and apply the chosen function. Its law can be biased and is the same at all idle blocks.

Define a reference law $\mathcal P$ on draws, seed and answers through five lists, with the following signals.

| Lists | Outside $S$ | Selected peers | Mark $M$ |
|---|---|---|---|
| 1 and 2 | anchor | anchor | anchor |
| 3 | anchor | idle at $i_a$ | idle at $i_M$ |
| 4 | anchor | alternative | idle at $i_M$ |
| 5 | anchor | alternative | alternative |

**Support matters here.** At a fixed common history every nonconstant Boolean function has both answers in its support on every row, since its input noise has full support. A constant has the same sole answer everywhere. Induction over lists therefore transfers the pathwise cap to the reference experiment. Its purchases through list three have the legal anchor law because only replies to lists one and two guide those purchases. They are independent of the selection and their total expected cost is at most $\min(B,K)$.

### Keeping the mark hidden

Charge each probe and gated read to its named block and each global read to dummy block zero, always within its own edit. Even a full truth table names at most one block. Let $G$ consist of the following three sets of misses.

* List one misses all the corresponding anchor blocks. This event $A$ fails with probability at most $K/n$.
* Lists one through three miss each selected alternative block on its edit. Given the anchors and subset, the purchases do not use any alternative draw. Their total failure probability is at most $K/N$.
* The marked portions of lists four and five miss $u_M$. Given anchors, subset, mark and peer alternatives, the purchases through list five under $\mathcal P$ are independent of $u_M,j_M,b_M$. List four can fully inform the learner about peers without revealing the marked alternative. The last failure probability is at most $K/N$.

Thus $\pi=\mathcal P(G)\ge\gamma$. For a comparison law $\mathcal R$ use the same draws and seed. On $A^c$ follow $\mathcal P$ throughout. This branch is determined before the first reply. On $A$ replace selected signals through list three by idle at $u_a$, and the marked fourth signals by idle at $u_M$. Everything else follows the table. On $G$, each substituted law agrees with the real alternative on the same history. In particular $\mathcal R(G)$ equals the probability of $G$ for that legal mixture.

### Information paid before conditioning on success

Factor prefix likelihoods along the same histories. Given the draws, seed and past, both experiments commit identical lists on a common path. Fresh independent inputs imply conditional independence across reads even for overlapping positions. The expected log ratio under $\mathcal P$ is the sum of the expected conditional divergences. We bound it **before conditioning on $G$**.

On $A$, list one has no departures from idle at the anchor block and list three on selected edits is already idle there. Given $A$, seed, anchor blocks and first answers, the high positions $h_a$ remain uniform and list two is committed. A gated bit can differ from idle for at most one position. A probe can do so for at most one as well, since on any inner miss the tag index is at least $2^{\lfloor d/2\rfloor}-1\ge d+1$. Each such occurrence therefore has probability at most $2/d$ of a change. An outer occurrence changes with probability $3/d$ from the uniform alternative triple. The types are disjoint, selection has independent probability $r/m$ and a changed ordinary signal costs $k_1$. Weight by the indicator of $A$ and use the early purchase bound. This gives the first term of $U$.

At the fourth commitment under $\mathcal P$, condition on the anchors, subset, seed and preceding answers. The mark is uniform in the subset and its alternative block uniform on its layer. Each read belongs to at most one selected edit. Only its outer measurements can change between idle blocks. For **each committed function**, (3) bounds the average divergence at that edit by $5\lambda_d$. A mark on that edit has probability $1/r$. Sum over at most $K$ actual reads. This gives the second term, including any allocation guided by replies to list three. List five has identical conditional laws at fixed histories. Thus $D(\mathcal P\Vert\mathcal R)\le U$.

### Fees and actions at the last list

Group the divergence by $G$ and its complement. The log-sum inequality and binary entropy bound give

$$
U\ge \pi\ln(1/\mathcal R(G))-\ln2.
$$

In the legal alternative experiment, fix a good prefix, seed and every auxiliary draw except $j_M,b_M$. The likelihood on this prefix and membership in $G$ do not use the two remaining variables. They stay independent and uniform. The last list is fixed, and replies on other edits may be conditioned on as well. Suppose the marked part costs $\ell$ and probes $t$ distinct inner targets in its actual block. At every other inner address the distribution of **all** last replies is identical under either bit. A summary of the noisy inner address cannot direct another probe within the same list. The expected marked final fee plus action loss is at least

$$
\ell+n(1-t/n)\ge n.
$$

This includes stopping early, an empty list, a partially served edit and arbitrary decisions using the complete record. The worst bill dominates the alternative mixture, hence $B\ge n\mathcal R(G)$. This proves (4).

### Scale of the bound

Let $A_0=3k_1$ and $A_1=45v$, so $5\lambda_d=(A_1+o(1))/d$. Suppose $\limsup B/(md\ln d)\le C$ with $C\ge1$. On any subsequence with $K/(md^2)$ bounded, $\gamma\to1$ since $md^2=O(d^3/\ln d)$. Equation (4) implies $U\ge(\ln2-o(1))d$. Take $r=\lfloor d\ln2/(2A_0 C\ln d)\rfloor$, eventually in $[1,m]$. The first term in $U$ is at most $(\tfrac12\ln2+o(1))d$. Rearranging the second term yields

$$
\liminf\frac{K}{md^2}\ge\frac{(\ln2)^2}{4A_0 A_1 C}.
$$

The same inequality holds if the ratio diverges. Under $K=O(d^2)$ alone take $r=\lceil\sqrt m\rceil$. Using $\min(B,K)\le K$ gives $U=O(d/\sqrt m)=o(d)$ and the exponential lower bound in the introduction.

## Matching service on every path

The [width-one construction](../199-formal/README.md#a-width-one-policy-paying-for-all-rejections) remains legal. For odd $t$ let $e_t$ be majority error in $t$ copies. Then $e_t\le(\sqrt7/4)^t$ by applying Markov to $7^Z$ for the number of flips $Z$, since $\mathbb E7^Z=(7/4)^t$.

Take the least odd $h\ge4\log_2 d$, and $l=2d+1$. Estimate each outer bit in list one with $h$ copies and each inner bit gated to the estimated block likewise in list two. Take separate majorities of $l$ copies per tag-zero orientation in list three. Accept agreements. The initial fee is $P_0=2dh+2l$ per edit. Put $a=(1-e_h)^{2d}$, $e=e_l$ and $f=2e(1-e)$. The rejection and unconditional wrong agreement probabilities on each row are

$$
D_0=af+(1-a)(1-f),\qquad W=ae^2+(1-a)e(1-e).
$$

A miss has opposite orientations, so one wrong majority gives agreement. We have $D_0\le 2/d+2e$ and $W\le e<1/n$.

For a served rejection start fresh, buying $l$ copies per address bit in lists four and five, then $l$ copies of orientation zero at the estimated pair in list six. Pay $T=(2d+1)^2$ even on an address error. Bit one is worst, with error $E=e+(1-2e)(1-(1-e)^{2d})\le(2d+1)e$. Bit zero has error $e$.

If only $k$ complete retries fit, take them in index order and guess fairly on every excess rejection. With $J\sim\operatorname{Bin}(m,D_0)$, pay $mP_0+T\min(J,k)$ on the path. The worst expected bill is exactly

$$
mP_0+2nmW+(T+2nE)\mathbb E\min(J,k)+n\mathbb E[(J-k)_+].
$$

The rule starts no unusable partial retry. A discarded partial attempt of $z$ reads before guessing would add $z$ on that path. Take $k=m$ and combine the retries across all edits into the last three lists. All simultaneous failures fit $m(P_0+T)=O(md^2)$, and the bill is $O(md\ln d)$.

## Where a Boolean rule really helps

Consider a separate test with one late outer read. Nature chooses the known zero base or a uniformly random weight-three word with equal prior probabilities. The only observation is one function of the freshly corrupted outer field. The decision is which case holds. We use the same tariff of one plus $2n$ per mistake. This control has a restricted prior and objective. It does not give the decision bit of an unrestricted structural row.

### The best decision and the parity control

For an observed word of weight $k$, the likelihood ratio of the mixture to the base is

$$
R(k)=\frac1N\sum_{j=0}^3 \binom kj\binom{d-k}{3-j}7^{2j-3},
$$

taking impossible coefficients as zero. Changing one observed zero to one multiplies each density containing that position by 49 and leaves every other density unchanged. Thus $R$ increases strictly. The best full-observation decision reports the alternative precisely for $R(k)>1$, breaking ties toward the base. This decision itself fits in one bit. Let $p,q$ be the probabilities of reporting the alternative in the two cases. By symmetry $q$ is the same on every individual alternative. For $g=q-p$ the success and expected bill are $(1+g)/2$ and $1+n(1-g)$.

For parity on $w$ positions, the number of triples of odd overlap is

$$
H_w=w\binom{d-w}{2}+\binom w3.
$$

The bias after input noise is $x_w=(3/4)^w$. The best interpretation reports the alternative on odd parity, giving $g_w=x_w H_w/N$. Since $H_w/N\le3w/d$ and $w x_w$ is bounded, the best parity has gap $\Theta(1/d)$, using a singleton for the lower bound.

For the summed divergence, each parity contributes $H_w k_w$ where $k_w=x_w\ln((1+x_w)/(1-x_w))$. The [parity inequality](../199-formal/README.md#what-one-wide-read-buys) gives $w k_w<k_1$ for $w\ge2$. The first comparison follows from $25^3<7^5$. For $w=t+2$ convexity of $\ln((1+x)/(1-x))$ yields $k_w\le (9/16)^t k_2$ and $(t+2)(9/16)^t\le2$. Thus a singleton maximizes the parity divergence sum at $3Nk_1/d$ even though another parity can be better for deciding against the mixture.

### The Boolean gain persists

Under the base write $X_i=L_i-1$. Expanding the mixture density,

$$
R-1=\frac3d\sum_i X_i+\frac6{d(d-1)}\sum_{i<j}X_iX_j+
\frac1N\sum_{i<j<k}X_iX_jX_k.
$$

Distinct products on different sets are orthogonal by independence and centering. The last two terms have total variance given by the last two terms of (1), hence $O(d^{-2})$. By the central limit theorem for the bounded independent identically distributed $X_i$, $\sqrt d(R-1)$ converges in distribution to a centered normal with variance $9v$. Its second moments stay bounded by (1), so the first absolute moments converge as well. For the optimal decision the difference in reporting probabilities equals total variation, giving

$$
g=\tfrac12\mathbb E_P|R-1|\sim\frac{3\sqrt v}{\sqrt{2\pi d}}.
$$

This is the optimal one-bit gap even allowing randomized maps, since observing the full noisy word gives the upper bound. The best parity therefore achieves a vanishing fraction of the available advantage over chance. Also $p=P(R>1)\to1/2$ by the same limit. A Taylor expansion at $q=p$ now gives $D(p\Vert q)\sim2g^2$. Consequently this one threshold alone achieves a divergence sum asymptotic to $(9v/\pi)N/d$, above the parity maximum $(3k_1)N/d$. For example, at eight bits the decision threshold gives 75.017053 nats across the 56 alternatives, against 30.648085 for the best parity divergence sum. A direct extension of the old parity coefficient would be false. Equation (3) allows the improvement.

### Finite results

At $d=4$ [check.py](check.py) visits all 65,536 truth tables, including both constants. A set bit at integer position $y$ means output one on noisy word $y$. The maximizing maps differ by objective.

| Objective | Best count threshold | All maximizing tables | Value |
|---|---:|---|---:|
| Sum of $D(p\Vert q_T)$ | 1 | 1, 65534 | 12.230219 |
| Sum of $\Delta_T^2/[p(1-p)]$ | 3 | 6015, 59520 | $32764176/117943$ |
| Decision gap, output one for alternative | 2 | 65256 | $1809/2048$ |

The first two rows include output complements. The decision row counts the final action map, so reversing the encoding and decoder gives the same action. For threshold three the base probability is only $29/4096$ and each alternative probability is $2891/4096$. At every tested depth both rare endpoint tests have strictly positive divergence. For example the all-ones test has $p=8^{-d}$ and $q_T=343p$. Its sum rounds to zero at 16, 64 and 256. Both constants have exactly zero divergence.

Below, $k$ means decide for the alternative at observed weight **at least** $k$. The width column includes all best parity widths. The last three columns are divergence sums in nats. The last column maximizes over count thresholds only. Values are rounded to six decimals.

| $d$ | $k$ | Boolean success | Width | Parity success | Singleton | Decision threshold | Best threshold (cut) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 2 | 0.941650 | 1 | 0.781250 | 4.378298 | 10.972828 | 12.230219 (1) |
| 8 | 3 | 0.873703 | 2 | 0.650670 | 30.648085 | 75.017053 | 124.018438 (2) |
| 16 | 3 | 0.802147 | 2 | 0.591406 | 153.240424 | 654.900732 | 672.085187 (2) |
| 64 | 9 | 0.665436 | 3 | 0.527800 | 2850.271891 | 10083.892337 | 10485.727872 (8) |
| 256 | 33 | 0.584304 | 3 | 0.507300 | 47263.725133 | 160961.241575 | 162440.332541 (32) |

In the [public eight-bit example](PROTOCOL.md#public-calculation-for-independent-checking), the optimal threshold gives $p=1129899/16777216$ and $q=13669293/16777216$. Success is $14658305/16777216$ versus $583/896$ for the best parity. The corresponding bills are $2151679/32768$ and $1259/7$. An independent calculation matched both conditional probabilities, the exact successes, unique best parity width two and divergence sum 75.017053. The script reconstructs the result from both count distributions and all 256 words under the base and each of the 56 alternatives.

For the full game the [released parity comparisons](../199-formal/results.txt) still apply to their own menus. Replaying them recovers the five-read pair gain, exact validated ties with width one at all eight caps and the expanded direct improvement at 504 using unequal singleton counts alone. We make no claim about the global finite optimum over Boolean policies.

## Reproduction and proof boundary

On Linux use Lean 4.34.1 with `leanchecker`, GNU `sha256sum`, Python 3.10 or later and a writable scratch `TMPDIR`. From the repository root run

```sh
bash research/adaptive_growth/211-formal/verify.sh
```

[verify.sh](verify.sh) checks the [manifest](SHA256SUMS) and [39 pinned inputs](PREVIOUS.sha256), builds in a fresh directory with warnings fatal and replays each module in the kernel. The run with Python 3.12.3 matched 75 [axiom reports](axioms.txt) across 22 modules and checked nine earlier result files and the [new results](results.txt) byte for byte. No proof placeholders were used.

* [Gram.lean](Gram.lean) proves the row bound and projection inequality by a nonnegative sum of squares. [Compression.lean](Compression.lean) specializes to arbitrary Boolean functions and equal-mass input laws. All five new reports list `propext`, `Classical.choice` and `Quot.sound`.
* For `OneBit.boolean` take integer weights $w(y)=8^d P(y)$ and $u_T(y)=8^d P_T(y)$, common mass $Z=8^d$, scale $c=343$ and integer scores $cV_T$. The weighted Gram row bound is $B_*=Zc^2\Lambda$. With $S=Zp$ and $S_T=Zq_T$ the theorem gives $Zc^2\sum_T(S_T-S)^2\le B_*S(Z-S)$, exactly (2) after cancellation. Its hypotheses include the nonnegative Gram entries and row bound, computed in (1) on paper.
* [check.py](check.py) computes probabilities and bills as fractions. For natural logs it separates powers of two and bounds $2\operatorname{atanh}(z)$ on $0\le z\le1/3$ by 281 terms with directed integer rounding in units of $2^{-880}$. The omitted tail is below one unit. It certifies disjoint intervals for each reported divergence winner against all inequivalent rivals. At depth four permutation of the alternatives and output complementation preserve the sum exactly.
* The likelihood floor, relative entropy estimates, reference experiments, probability and limit arguments, terminal charge and service policy are paper proofs. Finite enumerations are synthetic checks outside Lean. The conclusions depend on one field per measurement, fresh independent errors and the stated synchronized timing. They establish no training or field benefit.
