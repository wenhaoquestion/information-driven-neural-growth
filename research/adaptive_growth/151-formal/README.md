# How many edits can share a read reserve?

[Issue #151](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/151) · [Frozen protocol](PROTOCOL.md) · [Interleaving proof](Marginal.lean) · [Rejection bound](Overflow.lean) · [Exact costs](results.txt)

**A shared cap can keep both capacity and worst-row expected bill at order $md\log d$ exactly when $m=\Omega(d/\log d)$.** Here $m$ is the number of edits and $d$ the depth of each of their two addresses. The result allows arbitrary growth of $m$ with $d$.

| Allocation | Total deterministic reads needed for expected bill $O(md\log d)$ |
|---|---|
| One common cap | $\Theta(d^2+md\log d)$ |
| Equal caps per edit | $\Theta(md^2)$ |

At the threshold, a common reserve pays the quadratic capacity cost once. A fixed order of service suffices. The adversary can give every edit a difficult row. What concentrates is the number of failed attempts under fresh noise, even on that fixed vector. There is no assumed frequency of easy rows.

The sequential [single-edit result](../139-formal/README.md) is recovered at $m=1$. Below we first prove the order statements and then give sharper coefficients. The leading coefficient for the pooled cap remains bounded within a factor of four at the transition and is sharp on either side when $m\log d/d$ tends to zero or infinity.

## Game and costs

For integer $d\ge3$ put $n=2^d$. Nature fixes $m\ge1$ rows $(i_a,j_a,b_a)$ before any private coins. Each address is in $[0,n)$ and $b_a$ is a bit. Each read names a single edit and one [original column](../67-formal/PROTOCOL.md).

* Address fields are outer bits and the bits of the inner address gated to one block $u$. The gated bit is zero outside its block. Global complements are available. Singleton checks duplicate fields.
* A probe names a target $(u,v)$, a tag $0\le t<2n$ and an orientation. Both orientations give $b_a$ at the target and are complementary elsewhere. The first is zero outside block $u$. Inside that block at $j_a\ne v$ it is bit $j_a-\mathbf 1_{\{j_a>v\}}$ of $t$, low bit first with zero padding. Tag zero gives $(0,1)$ on all misses.

For each edit the original labels have threshold $T=d+nd+2n^3$. All pairs sum to one except the $2n$ matching probe pairs, which sum to $2b_a$ each. Moving a zero prediction to one by enabling the specified residual unit saves $y-1/2$ on label $y$ under half squared loss. Thus the total saving is $(2b_a-1)2n$. Action zero keeps the unit off and action one enables it.

Each copy costs one read and flips independently with probability $1/8$. Policies may choose after every answer, interleave edits, randomize jointly and stop freely. All edits need final actions. Write $Q$ for total reads and $H$ for the number of incorrect actions. Require $Q\le K$ on every row vector, seed and answer path. The bill is

$$
B=\max_{\text{row vectors}}\mathbb E[Q+2nH].
$$

Equal caps reserve $k$ per edit with $K=mk$ and prohibit borrowing. We allow those policies to use other edits' histories too. Unused capacity, memory, computation and access to the menu are free. This isolates how much measurement capacity must be available for several structural decisions.

## A construction with a common deadline

Work in index order. In each fresh attempt buy the following reads, taking all majorities separately.

1. Estimate each outer bit with $h$ copies.
2. In the resulting block estimate each inner bit with $h$ copies.
3. Buy $R=2d+1$ copies of each orientation at the estimated pair with tag zero. Upon agreement of these two majorities, record that bit and move to the next edit. Upon disagreement retry the same edit.

Take the least odd $h\ge8\log_2 d$. An odd majority of $r$ copies has error $p_r\le(\sqrt7/4)^r<2^{-r/2}$ by Markov applied to seven to the power of the flip count. Put $e=p_R<1/n$, $v=(1-p_h)^{2d}$ and $f=2e(1-e)$. Every attempt costs $P=2dh+2R$. The probabilities of disagreement and of a wrong agreement are

$$
D=vf+(1-v)(1-f),\qquad W=ve^2+(1-v)e(1-e).
$$

The correct pair is reached exactly when both addresses succeed. On that pair disagreement means exactly one validation error. On a wrong pair an agreement requires exactly one error, and each common output is equally likely. These formulas include false rejections, wrong blocks and wrong acceptances. They give $D\le2dp_h+2e\le1/(4d)$ for large $d$ and $W\le e$.

Set

$$
t=\max\{m,\lceil d/\log_2 d\rceil\},\qquad K=2tP.
$$

Run at most $2t$ attempts. Count a final agreement before checking for exhaustion. If decisions remain, keep completed ones and guess independently and fairly for **every** unfinished edit. This covers even paths on which no attempt ever succeeded. There are no partial attempts in this schedule.

Fix any row vector. Conditional on all previous observations, the selected edit is known. Fresh flips have their original law and the probabilities $D,W$ above are the same for every row. Thus the rejection indicators may be extended to $2t$ independent Bernoulli draws by continuing with dummy attempts after completion, without buying them. This argument uses a fixed fresh-attempt rule. Adaptive scheduling alone would not justify treating random per-edit read counts as independent.

To leave work unfinished at least $t$ rejections are needed. Hence

$$
\Pr(\text{unfinished})\le {2t\choose t}D^t\le (4D)^t\le d^{-t}\le1/n.
$$

[Sharing.overflow](Overflow.lean) verifies this last rejection estimate in integer form for weighted binary sequences. If $N$ attempts were actually bought, the expected number accepted is $(1-D)\mathbb E N\le m$ since reaching each attempt precedes its fresh noise. The expected number of wrong agreements is $W\mathbb E N$ by the same reasoning. Charging all failed attempts and as many as $m$ guesses gives

$$
B\le (P+2nW)\frac{m}{1-D}+mn\Pr(\text{unfinished})=O(md\log d).
$$

The cap is $O(d^2+md\log d)$ uniformly. The possibility of simultaneous failures is already in this tail probability. The argument needs no union bound over the edits.

## Why smaller pools cannot do this

### An individual edit can still demand a quadratic reserve

Use the sparse site family of the [single-edit proof](../139-formal/README.md). It consists of $(2^p,0)$ for $0\le p<d$ and $(0,2^p)$ for the same positions with $2^p\ge d+2$. Its size is $s=2d-\lceil\log_2(d+2)\rceil$. At each site allow both bit values. Under a reference law every uncomplemented address field is zero and each probe gives its orientation before noise. Each legal column differs from this law on at most one site, even across both bits. A gate at block zero can differ only on the inner site selected by its bit index. Any gate or probe at a nonzero block can differ only on that block's outer site. At block zero a missed high inner site gives tag index at least $d+1$, so only the exact target can differ.

Use independent uniform site-bit pairs **only as a lower-bound mixture**. Fix one edit, all other rows and the private seed. In comparing candidate rows for this edit, a common transcript selects the same actions, including the same interleaving. Its likelihood is a product of the local likelihood and a factor from all other answers. The latter is common to the candidates, even if each outside purchase depended on preceding local answers. Pad early stopping with ignored flips of zero to a common length $K$.

Let $L$ be a deterministic upper bound on local reads. Use $L=K$ for pooling and $L=k$ for equal caps. For a path let $r_z$ be the number of local occurrences assigned to site $z$ by the single-column property. Then $\sum_z r_z\le L$. If $w_*$ is the path likelihood under the reference for this edit, its likelihood at site $z$ with the bit opposite the final action is at least $7^{-r_z}w_*$. This choice counts the wrong row at each site under a fixed prior. For integer $h\ge0$ use $7^{h+1-r}\ge7+6(h-r)$ at integer $r$. Summing over sites and all replies gives the marginal error floor

$$
\Pr(\text{error on the chosen edit})\ge
\frac{(7+6h)s-6L}{2s\,7^{h+1}}.
$$

[Sharing.interleaved](Marginal.lean) proves the cross-multiplied bound for a full adaptive schedule, using [Sharing.factor](View.lean) for the common factor. Setting $h=\lfloor L/s\rfloor$ gives half the linear interpolation of $7^{-x}$ at $L/s$, at least half the function by convexity. Averaging over seeds and other rows, then adding all $m$ error costs under the **same** product mixture, yields

$$
B\ge mn\,7^{-L/s}. \tag{1}
$$

No address recovery is required. At any target $B\le C md\ln d$, (1) already forces $L\ge s\log_7(n/(C d\ln d))$. If $L=o(d^2)$ then expected regret alone is at least $m\,2^{d-o(d)}$ on some row vector. With pooling, $K=O(md\log d)$ can meet the bill target only for $m=\Omega(d/\log d)$. With equal caps the target requires $k=\Omega(d^2)$ regardless of $m$. The individual capped policy of [#142](../139-formal/README.md) independently applied to each edit suffices with $k=O(d^2)$. When the total reserve is $O(md\log d)$, equal caps therefore fail even in the large-pool regime.

### Paid reads themselves add across edits

For a sharper result write $\ell=\ln d$, $b_*=\ln n=d\ln 2$, $\mu=3/4$ and $c=2/(\mu\ln 7)$. For any sequence of rules achieving $B=O(md\ell)$ we will show

$$
\begin{aligned}
B &\ge (1-o(1))c\,md\ell,\\
K &\ge (1-o(1))c\,d\max\{m\ell,b_*\}.
\end{aligned} \tag{2}
$$

Here and below $d\to\infty$. Use the following simulation under either of two product mixtures. Choose one uniformly random edit. For all other edits sample their rows from the mixture and private flip streams in advance. Draw the policy seed too. Simulate every purchase outside the chosen edit, advancing that edit's stream on each use. Only local requests go to a real single-edit channel. The seed of this derived policy is independent of its real row and flips. The simulated history has the desired joint law by induction on purchases. Local costs and errors have exactly the averaged marginal distribution, with the same local ceiling $L$ on every path. In particular, no conditioning on the eventual allocation is necessary.

First use the sparse mixture above. The [signed refinement of (1)](../139-formal/README.md#refining-the-coefficient-using-signed-evidence) applied to the derived policy gives

$$
B\ge mn\,7^{-(\mu L+\sqrt{(1-\mu^2)L}/2)/s}.
$$

Indeed, under the reference, for each fixed bit the sum over sites of the log likelihood ratios (reference over candidate, base seven) is a sum of signs with predictable inclusion and mean drift at most $\mu L$. The centered sums have mean zero and their difference has variance at most $(1-\mu^2)L$ by conditional centering. Their expected maximum is at most half the standard deviation of that difference. This covers selecting the opposite bit **after** the transcript. Apply convexity of $7^{-x}$ across sites and reference paths to get the displayed bound. Taking logs gives $L\ge (1-o(1))c\,d b_*$. In particular $c\ln 2\simeq0.94989$ is necessary per separate cap, and [#142](../139-formal/README.md#unrestricted-feedback-at-the-sharp-cap-coefficient) attains that coefficient.

Now take the other mixture. For each edit choose a uniform outer address, an independent uniform inner address in the high half and a fair bit. The derived policy has mean fees $q=\mathbb E Q/m$ and mean bill $\beta=\mathbb E[Q+2nH]/m\le B/m$ under this law. For sufficiently large $d$ put $z_u=u\log_7(u/(12\ln u))$. The [sequential evidence bound](../115-formal/README.md#converting-evidence-to-fees-without-discarding-bad-paths) gives

$$
\mu q\ \ge\
\sum_{u\in\{d-1,d\}} z_u
\left(1-\beta/n-\beta/d^2-d^2/u^5\right)-1/3.
$$

It is important that the right side can use the **mixture mean**. With no probe of the true pair, coupling the two bits gives mean regret $n$ on that event. The probability of exceeding $d^2$ local reads is at most $\beta/d^2$. These are the only two bill inputs to that proof. Briefly, up to the first choice of the right block or pair, respectively, the word of length $u$ can be tested against proposals using a history with inactive gates and default probes for the outer search, or default probes for the inner search. High inner addresses make every missed tag harmless. At signed evidence $Z\le z_u$ for a proposed word, its posterior in the corresponding auxiliary history is at most $(1+7^{-Z/u})^{-u}\le u^{-5}$ by the product likelihood and convexity. Count all $d^2$ proposals there to bound a low-evidence first contact. Informative reads up to the two contacts are disjoint. Their signed sums have drift $\mu$ per included read and expected negative parts at most $1/6$ each, since seven to the negative sum has mean one. This gives the inequality even for policies that never output addresses.

Since $\beta=O(d\ell)$, we obtain $\min\{B,K\}\ge mq\ge(1-o(1))c\,md\ell$. Together the two mixtures prove (2). We take a maximum of the two necessary reserves. They need not be spent on the same paths.

## A tighter pooled construction

The simple majority construction suffices for the growth threshold. The following policy also attains the leading expected fee in (2) while requiring at most

$$
K\le (1+o(1))c\,d\left(\sqrt{m\ell}+\sqrt{b_*}\right)^2. \tag{3}
$$

Keep the order and validation rule, including $R=2d+1$. For each address field read until the lead of either answer reaches $h$, and take the leader. For the true field value, even an inactive gate, a correct response gives a step $+1$ and a flip gives $-1$. The [lead walk](../139-formal/README.md#economical-attempts) has error $p=1/(1+7^h)$ and mean reads $h(1-2p)/\mu$. These follow by stopping seven to the negative signed sum and the sum minus drift, respectively. The stopped position is bounded, and runs of $2h$ correct answers give a geometric tail. The formulas for $D,W$ above hold for full attempts with $p$ replacing $p_h$.

### Increase confidence only after repeated failures

For large $d$ choose

$$
\begin{aligned}
g&=\max\{\sqrt{\ell},\sqrt{b_*\ell/m}\}, &\eta&=\ell^{-1/4},\\
h_0&=\lceil(\ell+2\ln\ell)/\ln7\rceil, &
h_1&=\lceil(\ell+g)/\ln7\rceil,\\
a&=\lceil(m+b_*/\ell)/\ell\rceil, &
F&=\lceil(1+\eta)b_*/g+m/\ell\rceil.
\end{aligned}
$$

Start at lead $h_0$. At the $a$th rejection across all edits, switch permanently to $h_1$. At the $F$th further rejection stop. Each agreement finishes its edit immediately. At most $m+a+F$ attempts can start. Independently of these counters set a **total address deadline** and a validation reserve

$$
S=2d\big(a h_0+(m+F)h_1\big),\qquad
J=\lceil(1+\eta)S/\mu\rceil,\qquad
K=J+2R(m+a+F).
$$

If another address read is needed after $J$, stop. Always allow validation of an address completed at the deadline. Pay every read, keep completed decisions and guess fairly on all remaining edits whenever stopped. This enforces the cap even on infinite underlying walks.

### Two ways to exhaust the reserve

For a fixed vector, analyze each mode using fresh full attempts, continuing past stopping only for analysis. Within a mode their rejection draws have common probabilities $D_0=O(\ell^{-2})$ and $D_1\le4\exp(-g)$, respectively, since $g\le\sqrt{b_*\ell}=o(d)$ for large $d$. A deadline can remove opportunities for these rejections. Bound the chance of switching by

$$
\binom{m+a}{a}D_0^a\le
\big[\exp(1)(1+m/a)D_0\big]^a
\le [O(1/\ell)]^a.
$$

This decays faster than every power of $d$, uniformly in $m$, since $a\ge b_*/\ell^2$. Conditional on entering the second mode, at most $m$ successes are still needed. The chance of exhausting its rejection allowance is at most

$$
\binom{m+F}{F}D_1^F
\le [4\exp(1)(1+\ell)\exp(-g)]^F\le1/n.
$$

For the last inequality, $\ln(4\exp(1)(1+\ell))/g=o(\eta)$ and $Fg\ge(1+\eta)b_*$.

For the address exhaustion event, use a fresh stream of signs for address reads and a separate stream for validation. This generates the prescribed joint law because each purchase is chosen before its noise. If another address read is needed after $J$, the first $J$ signs sum to at most $S$. Completed fields contribute their signed stopping leads and the single possible unfinished field contributes at most its lead. Successes use lead at most $h_1$ since eventually $h_0\le h_1$. The rejections fit their respective allowances, with room for an unfinished attempt since otherwise the rule would have stopped. The [sign tail bound](../139-formal/README.md#reliable-phase) yields

$$
\Pr(\text{address timeout})\le
\exp\left(-\frac{(\mu J-S)^2}{2J}\right)\le 1/n.
$$

Indeed $S=\Omega(d b_*)$ by $F h_1\ge b_*/\ln7$, and the exponent magnitude is at least a constant times $\eta^2 S$. This calculation counts already incurred costs even when all unresolved edits must be guessed.

### Total cost and gap

For the cap, $a h_0=o(m\ell+b_*)$, and rounding and validation together cost $O(d(m+a+F))=o(d(m\ell+b_*))$. Expanding the larger term gives

$$
(m+F)(\ell+g)=m\ell+b_*+mg+b_*\ell/g+o(m\ell+b_*).
$$

For $g=\sqrt{b_*\ell/m}$ the two cross terms sum to $2\sqrt{m\ell b_*}$. Otherwise $m\ge b_*$ and both are $o(m\ell)$. This proves (3).

In the first mode bound fees by charging every started attempt its full uncensored cost, including one cut short. Entry precedes its fresh noise, and at most $m$ of these full attempts can be agreements, including a hypothetical last one if cut short. Hence their expected fees are at most

$$
\frac{m}{1-D_0}\left(2d h_0/\mu+2R\right).
$$

Further fees are at most $K$ times the switch probability in expectation, negligible even for $m=1$. For either mode each started attempt has probability at most $e\le1/n$ of a wrong full agreement. Thus wrong agreements cost at most $2(m+a+F)=o(md\ell)$ in expectation. Guesses cost at most $2m$ by the two exhaustion bounds. Together with (2) this gives $B=(1+o(1))c\,md\ell$. The ratio of the cap bounds is at most four asymptotically since $(\sqrt{x}+\sqrt{y})^2\le4\max\{x,y\}$ for nonnegative $x,y$. Their leading terms coincide for $m\ell/b_*\to0$ or $\infty$, including the single-edit limit. The optimal coefficient for a positive finite limiting ratio remains open.

## Exact finite checks

The [frozen comparisons](PROTOCOL.md) use one fixed lead $h$ and $r$ copies per validation orientation throughout, under a single inclusive deadline for all reads. These test fee and error accounting at small depths. They do not estimate the limiting coefficient of the two-mode construction.

At $h=1$ a full attempt takes $2d+2r$ reads. At $h=2$ a bit takes two-read excursions until two answers match. A match has probability $50/64$ with correct leader probability $49/50$ given a match, independent of the number of excursions. Thus the duration $T_t$ of $t$ full attempts is $t(4d+2r)+2f$, where $f$ counts failures before $2dt$ successes with success probability $50/64$. Durations are independent of acceptance and error types for these policies on every row vector.

Use $A=1-D$ with the lead error above and $e=p_r$ for validation. The probability of the $s$th completion on attempt $t$ without a deadline is $w_{st}=\binom{t-1}{s-1} A^s D^{t-s}$. Thus

$$
U_s=\sum_{t\ge s}w_{st}\Pr(T_t\le K),\qquad
C=\sum_{s=1}^m U_s,\qquad
\mathbb E Q=K-\sum_{t\ge m}w_{mt}\mathbb E[(K-T_t)_+].
$$

The probability of leaving any unfinished is $1-U_m$. The expected number unfinished is $m-C$, and the expected number of wrong agreements is $CW/A$. The bill is $\mathbb E Q+2n(CW/A+(m-C)/2)$. Subtracting unused reads only when **all** edits finish charges every partial attempt. For equal caps repeat the single-edit calculation $m$ times independently, with probability $1-U_1^m$ of leaving any unfinished where $U_1$ uses $K=k$. The `boundary` field counts all edits finished with exactly the entire reserve spent.

[check.py](check.py) computes these fractions and checks them against convolution of the [single-edit flip recursion](../139-formal/check.py) for both bit values. The recursion counts raw paths ending at each purchase, including wrong agreements, so it does not need the excursion argument. All $32$ matched settings passed. The [full output](results.txt) keeps exact fractions and ties. Selected values below are rounded to six decimals.

| $d,h,r$ | $m,k$ | Rule | Any unfinished | Fees | Unfinished count | Wrong agreements | Bill |
|---|---|---|---:|---:|---:|---:|---:|
| 4,2,3 | 2,30 | pool | 0.408945 | 55.420449 | 0.461655 | 0.014951 | 63.285364 |
| | | separate | 0.490673 | 53.858027 | 0.572657 | 0.013872 | 63.464449 |
| 4,2,3 | 4,30 | pool | 0.596408 | 114.367799 | 0.820757 | 0.030899 | 128.488675 |
| | | separate | 0.740586 | 107.716054 | 1.145314 | 0.027745 | 126.928899 |
| 8,2,5 | 8,126 | pool | 0.001770 | 574.364469 | 0.002209 | 0.051267 | 601.178694 |
| | | separate | 0.506574 | 542.278843 | 0.676094 | 0.046947 | 739.395773 |

* An independent calculation of the [public two-edit question](PROTOCOL.md#public-calculation-for-independent-checking) agreed on fees, unfinished counts and bills to six decimals. With four edits at the same individual cap, fewer unfinished edits no longer pay for the extra reads and wrong agreements. Pooling this way loses to separate service in eight of twelve multiple-edit comparisons at depth four. Immediate guessing at $mn$ wins every depth-four comparison.
* At depth eight, pooling wins all twelve multiple-edit comparisons against both controls. With $(h,r)=(2,5)$ and $k=42$, the probability of leaving any unfinished **ties** because the shortest attempt takes 42 reads. Finishing all requires immediate success at minimum length on every edit under either allocation. For $m=4$ the expected unfinished counts are nevertheless 1.895903 versus 3.945330, with bills 660.256737 versus 1178.183879 and guessing at 1024.
* At $m=1$ both service rules coincide and reproduce the released controls. At depth eight guessing wins at 42 and both service rules tie for first at 126 for each walk. No finite optimality claim follows. A pooled optimizer can always emulate separate caps.
* An adaptive two-edit rule at depth four also passes the marginal inequality on all 1,024 length-ten paths with local ceilings 5 and 10, checking total mass, fees and both marginal error bounds. Integer arithmetic confirms the simple construction's rejection and validation bounds and its deadline threshold at every depth from 3 to 128.

## Relation to other work

[Blais and Brody, Theorem 2](https://arxiv.org/pdf/1908.01020#page=3) relate the average query complexity of recovering a whole vector with error at most $\epsilon$ to the cost of individual copies at error $\epsilon/m$. [Blanc et al., Theorem 5](https://arxiv.org/pdf/2405.16340#page=17) study a threshold on the number of mistakes under a product distribution with expected query depth. Here each mistake has its own price, observations are independently noisy on repeats and the cap holds pathwise for every row vector. The bill controls mean error per edit without requiring error of order $1/m$ on each one. The product mixtures enter only as proof devices.

The practical distinction in this game is between reserving capacity separately for each proposed edit and making unused capacity available to the next decision. Pooling can remove the gap in **orders** between capacity and paid reads. This concerns the specified structural tests with no cost for delaying a later edit. It establishes no training improvement, throughput guarantee in wall time, or field result.

## Reproduction and proof boundary

Use Linux with Lean 4.34.1 including `leanchecker`, Python 3.10 or later, GNU `sha256sum` and a writable scratch `TMPDIR`. From the repository root run

```sh
bash research/adaptive_growth/151-formal/verify.sh
```

[verify.sh](verify.sh) checks [new artifacts](SHA256SUMS) and [released inputs](PREVIOUS.sha256), builds in a fresh directory with warnings fatal, replays each module through the kernel, and compares [axiom reports](axioms.txt) and all five result files byte for byte. The Linux run with Python 3.12.3 passed all eleven module replays and 35 axiom reports, including nine new reports. No proof placeholders were used.

* [View.lean](View.lean) factors mass along a fixed transcript with adaptive interleaving. [Marginal.lean](Marginal.lean) lifts the earlier sparse-site argument to every deterministic schedule and output function given an allowed duplicate-free site list and a local cap. `Sharing.interleaved` uses `propext`, `Classical.choice` and `Quot.sound`.
* [Overflow.lean](Overflow.lean) proves the weighted rejection tail by induction. For integer acceptance and rejection weights $G,B'$ with $4dB'\le G+B'$, `Sharing.overflow` bounds $d^t$ times the weight of sequences with at least $t$ rejections among $2t$ trials by $(G+B')^{2t}$. It uses `propext` and `Quot.sound`.
* The interpretation of likelihoods, padding, site enumeration, averaging over seeds and mixtures, convex interpolation, reductions to previous paper bounds, fresh-attempt laws, deadline policies, concentration and asymptotics are paper arguments. The finite computations are exact synthetic checks outside Lean.
