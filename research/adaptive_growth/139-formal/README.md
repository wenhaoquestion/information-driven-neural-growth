# How many reads must be available for one noisy edit?

[Issue #139](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/139) · [Frozen protocol](PROTOCOL.md) · [Kernel bound](Cap.lean) · [Exact results](results.txt)

**A quadratic read cap is necessary and sufficient for an expected bill of order $d\log d$, both with six batches and with feedback after every read.** Reserving only order $d\log d$ reads forces exponentially large worst-row expected regret. The learner can afford to pay very rarely for reliable recovery, but it must be able to finish that recovery.

Let $\mu=3/4$ and define

$$
c_*=\frac{2\ln 2}{\mu\ln 7}\simeq0.94989,\qquad
c_6=\frac{2\ln 2}{\ln(4/\sqrt7)}\simeq3.35389.
$$

| Feedback | Necessary cap for the target expectation | Sufficient cap |
|---|---|---|
| After every read | $K\ge(c_*-o(1))d^2$ | $K=(c_*+o(1))d^2$ |
| At most six committed lists | Same lower bound | $K=(c_6+o(1))d^2$ |

These are asymptotic statements about sequences of policies. In particular any fixed coefficient below $c_*$ fails for both classes, and any above $c_6$ works for both under the same cap. Unrestricted feedback can also retain the [released leading expected bill](../115-formal/README.md) of $\frac83 d\log_7 d$ up to lower-order terms. The optimal six-list cap coefficient between $c_*$ and $c_6$ remains open. The table gives no separation in cap order.

## Model

Use [the released labels](../67-formal/PROTOCOL.md) with integer $d\ge3$ and $n=2^d$. Nature selects a row $(i,j,b)$, where $0\le i,j<n$ and $b$ is a bit, before private coins. The legal noiseless answers are as follows.

* An outer bit of $i$ or its complement.
* An inner bit of $j$ gated to block $u$, giving zero outside that block, or its global complement. Singleton address checks duplicate fields.
* A probe with block $u$, target $v$, tag $0\le t<2n$ and orientation $f$. Both orientations give $b$ at $(i,j)=(u,v)$. Outside block $u$ the answer is $f$. Inside it at $j\ne v$ the answer is bit $j-\mathbf 1_{\{j>v\}}$ of $t$ XOR $f$, low bit first with zero padding.

The sum $S$ over original labels has threshold $T=d+nd+2n^3$. All pairs sum to one except the $2n$ matching probe pairs, each summing to $2b$. Thus $S-T=(2b-1)2n$. Enabling one specified residual unit changes prediction zero to one and saves $y-1/2$ per binary label $y$ under half squared loss. Its total saving is $S-T$. Decide zero to keep or one to enable.

Each purchase costs one and returns the noiseless answer flipped independently with probability $1/8$, even on repeats. Commit a whole list before seeing any of its replies. A policy may stop freely between lists. In the sequential class a list can be a single read and the number of lists is unrestricted. With $Q$ reads and action $\hat b$, require

$$
Q\le K\quad\text{for every row, seed and reply path},\qquad
B=\max_{i,j,b}\mathbb E[Q+2n\mathbf 1_{\{\hat b\ne b\}}\mid i,j,b].
$$

The target is $B=O(d\log d)$. The [sequential lower bound](../115-formal/README.md) already implies the matching expected order without a cap. Here the cap limits the possible paths. Only reads actually made enter the bill. Storage, computation, the available query menu and unused reserve are free.

## Why even unrestricted feedback needs quadratic capacity

### Two sparse families sharing one reference

Analyze a reference experiment in which every address field is zero before complementation and every probe gives its orientation. Use the same noise channel and policy. The reference need not be a legal row. Every finite binary reply string has positive probability under every legal row for a fixed seed, so the cap applies throughout this experiment too.

Take the following $m=2d-\lceil\log_2(d+2)\rceil$ address pairs, called sites, with both values of $b$ at each.

1. All $d$ outer sites $(2^p,0)$ for $0\le p<d$.
2. The inner sites $(0,2^p)$ for $0\le p<d$ and $2^p\ge d+2$.

**Each legal read can differ from the reference at at most one site, even taking both bit values together.** An outer field selects at most one outer site. A gate or probe in a nonzero block can affect only that block's outer site. At block zero a gate selects at most one inner site. For a probe there, any missed inner site has tag index at least $j-1\ge d+1$, beyond all bits of $t<2^{d+1}$. This is the released [tailProbe](../91-formal/Geometry.lean) property. Thus only its exact target can differ. The restriction to high inner sites is essential for this argument with the full tag menu.

### A finite bound for every adaptive rule

Fix the private seed. Pad a stopped path to $K$ replies by ignoring answers to arbitrary legal queries, keeping its decision. The padding is only for probability accounting. A policy that commits lists is a special case of the resulting binary decision tree.

For a string $y$ of length $K$ let $w_*(y)$ and $w_{z,b}(y)$ be its probabilities under the reference and the row at site $z$ with bit $b$, multiplied by $8^K$. The same replies choose the same columns in all comparisons. For each read designate its only possible differing site as owner, allowing irrelevant owners. Let $r_z$ count occurrences owned by $z$ on this path. Then $\sum_z r_z\le K$, and for either $b$

$$
w_*(y)\le 7^{r_z} w_{z,b}(y).
$$

For each string use the bit $b_y=1-\hat b(y)$. Exactly this bit incurs the mistake at each site. For every integer $h\ge0$ the likelihood inequality gives

$$
(7+6h)w_*(y)\le 7^{h+1}w_{z,b_y}(y)+6r_z w_*(y).
$$

Indeed $7^{h+1-r}\ge7+6(h-r)$ for integer $r\ge0$, by geometric growth for $r\le h$, equality at $h+1$, and a negative right side thereafter. Sum over sites and then over all reply strings. Under the uniform mixture of these $2m$ legal rows the mean error probability is

$$
\bar e=\frac{\sum_y\sum_z w_{z,b_y}(y)}{2m\,8^K}.
$$

Since $\sum_y w_*(y)=8^K$, averaging over seeds gives the finite floor

$$
B\ge 2n\bar e\ge n\frac{(7+6h)m-6K}{m\,7^{h+1}}. \tag{1}
$$

The prior is independent of the seed. Using the opposite bit inside the sum simply evaluates its error. With $h=\lfloor K/m\rfloor$, the fraction is the linear interpolation of $7^{-x}$ between neighboring integers at $x=K/m$. Convexity gives $B\ge n\,7^{-K/m}$. In particular a subquadratic cap forces $B\ge2^{d-o(d)}$, even for a learner that guesses, stops early or never attempts address reconstruction.

[Star.lean](Star.lean) proves locality on every allowed site. [Charge.lean](Charge.lean) counts allocations and proves the integer leaf inequality. [Reserve.cap](Cap.lean) sums it over all strings for an arbitrary map from earlier replies to the next column and an arbitrary final action. Its conclusion, for any duplicate-free list of allowed sites, is the cross-multiplied numerator inequality in (1).

### Refining the coefficient using signed evidence

The finite bound charged every differing read as though the reference reply always arrived unflipped. For a sharper paper bound keep the signs. Work under the padded reference process. Let $X_t$ be $+1$ for an unflipped reply and $-1$ for a flip. For each fixed $b$, let $I_{t,b}$ indicate whether **any** site at that bit differs from the reference on the query chosen at step $t$. It is known before the new noise. With $S_{z,b}=\log_7(w_*/w_{z,b})$, locality gives

$$
S_b:=\sum_z S_{z,b}=\sum_{t=1}^K I_{t,b}X_t
\le \mu K+M_b,\qquad M_b=\sum_{t=1}^K I_{t,b}(X_t-\mu).
$$

The output may depend on all the noise, so substituting $b_y$ directly into a mean-zero calculation could be wrong. Instead $\mathbb E_*M_b=0$ separately for each fixed bit. Conditional centering kills cross terms and $(I_{t,0}-I_{t,1})^2\le1$, so $\mathbb E_*(M_0-M_1)^2\le(1-\mu^2)K$. Hence

$$
\mathbb E_*S_{b_y}\le\mu K+\mathbb E_*\max(M_0,M_1)
\le\mu K+\tfrac12\sqrt{(1-\mu^2)K}.
$$

Reweighting by the reference and applying Jensen over a uniform site, the reference history and the seed gives

$$
B\ge\frac{n}{m}\mathbb E_*\sum_z 7^{-S_{z,b_y}}
\ge n\,7^{-(\mu K+\sqrt{(1-\mu^2)K}/2)/m}. \tag{2}
$$

For $B=O(d\log d)$, taking logs forces $\mu K+O(\sqrt K)\ge m(d\ln2-O(\ln d))/\ln7$. Since $m=2d-O(\log d)$, this implies $K\ge c_*d^2-O(d\log d)$. This argument concerns **every** capped policy. A failure of one particular retry cutoff would be much weaker.

## Six lists with a hard deadline

Write $p_r$ for the majority error of an odd number $r$ of independent reads. If $Z$ counts the flips then $\mathbb E7^Z=(7/4)^r$. Markov gives $p_r\le(\sqrt7/4)^r<2^{-r/2}$. Set $R=2d+1$ and let $h$ be the least odd integer at least $4\log_2 d$.

Use the first three lists from the [released schedule](../127-formal/README.md).

1. Buy $h$ copies per outer bit and estimate each by majority.
2. In that block buy $h$ copies per gated bit and form the inner majorities.
3. At the estimated pair buy $R$ copies per orientation of tag zero. Stop with their common majority decision if the two majorities agree.

The price so far is $P=2dh+2R$. On a correct pair both probes read $b$ before noise. On a miss they read $(0,1)$. For general per-bit address error $p$ and validation majority error $e$, let $a=(1-p)^{2d}$ be pair success and $f=2e(1-e)$. The probabilities of rejection and of stopping with a wrong agreement are

$$
D=af+(1-a)(1-f),\qquad W=ae^2+(1-a)e(1-e).
$$

These include false rejections of a correct pair and false acceptance on a wrong pair. Here $p=p_h\le d^{-2}$, $e=p_R<1/n$, so $D\le2dp+2e=O(1/d)$ and $W\le e$.

On disagreement use three fresh lists. Let $t$ be the least odd integer at least $d\ln2/\ln(4/\sqrt7)$, so $p_t\le1/n$. Estimate the outer address with $t$ copies per bit, then the gated address in that new block with $t$ copies per bit. Finally use the majority of $t$ copies of the first tag-zero probe at the new pair. Output this bit even at the deadline. Considering the first erroneous majority, conditional fallback error is at most $(2d+1)/n$. Thus

$$
K=P+(2d+1)t=c_6d^2+O(d\log d),
$$

$$
B\le P+D(2d+1)t+2n\big(W+D(2d+1)/n\big)=O(d\log d).
$$

Using $t=R$ instead recovers the earlier sufficient cap $P+R^2$. **Guessing on rejection** would cut the cap to $P$, incurring regret $2nW+nD$. In fact $D\ge(1-a)/2\ge8^{-h}/2$, using the possibility that all copies of one outer bit flip. This change yields exponential regret. Equation (1) shows why a different truncation at that cap cannot rescue the target order.

## Unrestricted feedback at the sharp cap coefficient

Use a short series of economical attempts and reserve a separate reliable search for the rare paths where all attempts fail. This construction imposes a deterministic deadline on **both** phases.

### Economical attempts

Use the [sequential signed walk](../115-formal/README.md) on each outer bit and then each inner bit in the estimated block. Stop each bit at a lead of

$$
H_0=\left\lceil\log_7\big(2d(1+\lceil\log_7 d\rceil)\big)\right\rceil
$$

in either direction. Validate with $R$ copies of each orientation as above. For a true field value, orient a step as $+1$ if correct and $-1$ otherwise, including reads of a noiseless zero in an inactive block. A lead-$H$ walk has error $p=1/(1+7^H)$ and mean length $H(1-2p)/\mu$. Indeed the signed sum minus its drift and seven to the negative signed sum are martingales. Stop first at the hitting time truncated to a finite horizon. The stopped lead is bounded, and runs of $2H$ correct answers give a geometric tail, justifying passage to the limit.

For $H_0$ the expected cost of one complete attempt is

$$
C=2dH_0(1-2p)/\mu+2R
=\tfrac83 d\log_7 d+O(d\ln\ln d).
$$

The same $D,W$ formulas give $D=O(1/\ln d)$ and $W\le1/n$. Give each attempt at most $L=\lceil d(\log_2 d)^2\rceil$ reads. Honor an agreement completed exactly at the limit. Discard incomplete attempts, treating them like disagreements. Start afresh at most $u=\lceil2\log_2 d\rceil$ attempts in total.

By Markov the probability of continuing after an attempt is at most $\rho=D+C/L=O(1/\ln d)$, eventually below $1/2$. Wrong acceptance on a timed attempt is a subset of wrong acceptance without its deadline. Fresh noise and the geometric sum bound expected fees by $C/(1-\rho)$ and wrong-stop probability by $W/(1-\rho)$. Reaching the reliable phase has probability at most $2^{-u}\le d^{-2}$. Peak use in this first phase is $uL=O(d\log^3 d)=o(d^2)$.

### Reliable phase

Use fresh walks at lead $H=\lceil\log_7 n\rceil$ on all $2d$ address bits in sequence. Allow at most

$$
J=\left\lceil 2dH/\mu+d^{7/4}\right\rceil
$$

reads for these walks together. If any bit is unfinished at $J$, guess fairly and stop. Otherwise use $R$ further reads of the first tag-zero probe at the decoded pair and return its majority. The conditional error from any completed walk or the final majority being wrong is at most $(2d+1)/n$ by a union bound on the underlying untruncated experiment.

To price exhaustion, couple all address reads to one sequence of independent signs $X_t$ oriented toward the actual field value. If the walks have not finished by $J$, completed walks each contributed at most $H$, and the unfinished one is below $H$. Hence $\sum_{t=1}^J X_t<2dH$. The probability is at most

$$
\exp\left(-\frac{(\mu J-2dH)^2}{2J}\right)
=\exp(-\Omega(d^{3/2}))\le 1/n
$$

for large $d$. For this bound the log moment generating function of $\mu-X_t$ has value and derivative zero at zero and second derivative at most one, the variance of a tilted sign. Bound it by $\lambda^2/2$, multiply the moment bounds and optimize Markov's inequality. The extra regret of a fair guess on exhaustion is at most one conditional on reaching this phase.

The total pathwise cap and expected bill therefore satisfy

$$
K=uL+J+R=c_*d^2+o(d^2),
$$

$$
B\le\frac{C+2nW}{1-\rho}
+d^{-2}\big(J+R+2(2d+1)+1\big)
=\tfrac83d\log_7 d+O(d\ln\ln d).
$$

This matches (2) in cap coefficient and the released lower bound in leading expected bill. The expensive reserve addresses the high confidence needed for a decision with error price $2n$. Its cost is seldom collected.

## Finite tests at matched caps

These tests evaluate the [preregistered policies](PROTOCOL.md) at depths four and eight. They include direct truncation of the earlier walks and shorter fallbacks for the six-list policy. The sharp asymptotic sequential construction above has a separate reliable phase.

For the batched policy use $h$ copies per bit and $r$ copies per validation orientation in the initial lists, costing $P=2dh+2r$. On rejection, $t=0$ means guess fairly. Otherwise use $t$ fresh copies per address bit followed by $R$ copies of the first probe. Hence $K=P$ for $t=0$ and $K=P+2dt+R$ otherwise. Expected fees are $P+D(K-P)$. With $g=(1-p_t)^{2d}$ and $q=p_R$, fallback errors given rejection are $q$ at bit zero and $gq+(1-g)(1-q)$ at bit one. This asymmetry comes from the first probe's zero on every miss. For $t=0$ both errors are $1/2$. Multiply conditional error by $D$ and add $W$ before pricing mistakes.

The two sequential columns use lead and validation count $(2,3)$ or the best [released restart setting](../115-formal/results.txt), namely $(1,1)$ at four and $(2,5)$ at eight. Run until agreement or the common cap. At $K$ honor a completed agreement, otherwise pay for all $K$ reads and guess fairly. The [output](results.txt) keeps exact fractions, including fees, errors, forced guesses and agreement on the last read. The table shows worst-row bills rounded to five decimals.

| Depth | $h$ | $r$ | $t$ | Cap $K$ | Up to six lists | Walk (2,3) | Released best walk |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 3 | 3 | 0 | 30 | 35.70788 | 31.73222 | 27.36364 |
| 4 | 3 | 3 | 3 | 63 | 44.45123 | 33.43850 | 29.79743 |
| 4 | 3 | 3 | 9 | 111 | 57.37634 | 33.69402 | 30.22427 |
| 4 | 9 | 9 | 0 | 90 | 90.39285 | 33.65086 | 30.14299 |
| 4 | 9 | 9 | 3 | 123 | 91.04093 | 33.69776 | 30.24355 |
| 4 | 9 | 9 | 9 | 171 | 91.99897 | 33.70018 | 30.26119 |
| 8 | 7 | 7 | 0 | 126 | 153.28301 | 97.86588 | 92.42447 |
| 8 | 7 | 7 | 3 | 191 | 160.38548 | 81.33720 | 80.09295 |
| 8 | 7 | 7 | 17 | 415 | 156.82282 | 77.83291 | 75.10924 |
| 8 | 13 | 17 | 0 | 242 | 243.70935 | 78.71407 | 76.47856 |
| 8 | 13 | 17 | 3 | 307 | 244.15957 | 78.01409 | 75.35730 |
| 8 | 13 | 17 | 17 | 531 | 243.93374 | 77.81843 | 75.09222 |

* At four, immediate fair guessing at 16 wins every comparison. Unlimited retries cost 33.70040 and 30.26278 respectively. In this small example curtailing retries can save more in fees than it adds in errors.
* At eight, the reported (2,5) rule wins against the other displayed policies and guessing at 256 at every tested cap. Unlimited retries cost 77.81763 and 75.09117 respectively. At $K=126$, forced guessing occurs with probability about 0.08451 for (2,5). At $K=415$ that probability falls below 0.000086.
* The $t=R$ entries reproduce [the released six-list controls](../127-formal/results.txt). Simply dropping the fallback can help at these depths despite failing asymptotically. The reliable three-list policy alone costs 81.70628 and 289.60928 with peak reads 81 and 289. Comparisons at a given cap include only feasible policies in the table and immediate guessing. All displayed winners are unique. Increasing a cap cannot worsen the optimum, although spending the extra capacity can worsen a particular policy.

### Independent path accounting

For a lead of two, a two-read excursion either returns to zero (14 of 64 weighted outcomes) or completes the bit (50 of 64). Conditional on completion it is correct with probability $49/50$ regardless of previous returns. Thus one attempt has length $4d+2r+2f$ with probability

$$
{2d+f-1\choose f}(50/64)^{2d}(14/64)^f
$$

for $f\ge0$. A lead of one gives deterministic length $2d+2r$. In both cases pair correctness is independent of attempt length. Even in an incorrect block the gated zeros have the same duration law. [check.py](check.py) convolves rejection times with subsequent attempts, counting agreements through $K$ inclusive. It independently branches on every single flip with integer weights, merging states by bit position, lead, correctness and validation counts. Both calculations agree at **every time** for correct and wrong terminations, for both bit values. All remaining mass incurs the full cap and half an error.

For the [public example](PROTOCOL.md#public-calculation-for-independent-checking) at four and $K=30$, one attempt needs at least 22 reads. A retry can consume fees but cannot complete. The forced-guess probability is 0.28632844, with about 0.08316 probability of agreement exactly at 30. Expected fees are 26.92901345 and the bill is 31.73222469. A separate independent calculation agreed on the forced-guess probability, fees and bill to eight decimals.

The depth-four test visits every released row and all 256 address estimates, checking gated values and both validation orientations. It also tests all 16,520 columns against the five sparse sites and evaluates (1) on a padded adaptive tree with 4,096 leaves. At $K=12$ the tree's exact mixture error is $914977609/2147483648$ against floor $23/3430$. At depth eight the checks use address symmetry. These finite bills describe policies. The exact finite minimax curves remain open.

## Relation to earlier results

[Zhu et al., Section I and Table I](https://arxiv.org/pdf/2306.11951#page=3) distinguish fixed query counts from expected counts for noisy computation. [Dereniowski, Łukasiewicz and Uznański, Theorems 1.1 and 1.3](https://arxiv.org/pdf/2107.05753#page=2) analyze expected and worst-case counts for noisy ordered search. Here one policy must meet a hard deadline **and** keep a priced expectation small. There is no ordered comparison that splits arbitrary candidate blocks, and a single wrong edit costs exponentially more as depth increases.

The likelihood comparison is related to the adaptive change-of-measure argument of [Kaufmann, Cappé and Garivier, Lemma 1](https://arxiv.org/pdf/1407.4443#page=7). We compare to a process outside the promised support. Its behavior is constrained by the pathwise cap even though the learner owes it no correct action. The two sparse families ensure that the same cap has to cover evidence about both address levels. This is why free choice of the next field does not remove the need for reserve capacity in this model of a single structural change. No training outcome or cost of installing unused capacity is inferred.

## Reproduction and proof boundary

Use Lean 4.34.1 with `leanchecker`, Bash, GNU sha256sum and Python 3.10 or later. Set `TMPDIR` to writable scratch storage and run from the repository root.

```bash
bash research/adaptive_growth/139-formal/verify.sh
```

The [script](verify.sh) checks the [manifest](SHA256SUMS) and [released input hashes](PREVIOUS.sha256), using sibling directories or pinned base `9d402dc4744f70216e13f68ecab038116e1a69e5`. In fresh storage it builds eight modules with warnings fatal, replays each with `leanchecker` and compares all [26 axiom reports](axioms.txt), including eleven new ones. These use subsets of `propext`, `Classical.choice` and `Quot.sound`. It reruns three released checks and compares all four result files exactly. Tested on Linux with Python 3.12.3.

The kernel proves the integer bound for deterministic maps on length-$K$ paths, given distinct allowed sites. The enumeration of the site set, padding and seed interpretation, conversion to the expected bill, signed refinement (2), stopping-time and concentration arguments, constructions and asymptotic conclusions are on paper. The finite checks are exact executable arithmetic.
