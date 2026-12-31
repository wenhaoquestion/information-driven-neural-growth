# What feedback after every noisy read buys

[Issue #115](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/115) · [Frozen protocol](PROTOCOL.md) · [Lean tree bound](Tree.lean) · [Exact results](results.txt)

**At width one the optimal worst-row expected bill satisfies**

$$
B_{\rm seq}(d) = \frac{8}{3}\,d\log_7 d + O(d\ln\ln d).
$$

The [three-batch result](../103-formal/README.md) gives order $d^2$ at width one and order $d$ at width $d$. Feedback after each payment removes most of the quadratic cost. A logarithmic factor over the wide three-batch benchmark remains even with unlimited feedback.

The learner can check an estimated address without knowing the answer. Two probes there should agree if the address is right and disagree otherwise. This lets the learner tolerate occasional address errors and spend high confidence on only two tests per attempt. Conversely, even a policy that never outputs an address must usually **buy** a matching probe. We bound the chance of reaching it by guessing early, charging the outer and inner address reads separately on the same paths.

## Decision, observations and costs

Use the [original binary matrix](../67-formal/PROTOCOL.md) with integers $d\ge3$, $n=2^d$, $M=2n$. Nature selects $(i,j,b)$ before private coins, with $0\le i,j<n$ and $b$ a bit. The learner knows this support.

* Address fields are the bits of $i$ and the bits of $j$ gated to each block $u$. A gated bit reads zero if $i\ne u$. Each field also has its global complement. Singleton width-one checks duplicate fields.
* For each target $(u,v)$ and integer tag $0\le t<M$, two probes both read $b$ there. Elsewhere they are complementary. The first reads zero outside block $u$. Inside, for $j\ne v$, it reads bit $j-\mathbf 1_{\{j>v\}}$ of $t$ with zero padding, low bit first. In particular tag zero gives $(0,1)$ everywhere off target.

There are $2T$ original labels with $T=d+nd+n^2M$. Every pair contributes one to their sum $S$ except the $M$ target pairs, which each contribute $2b$. Thus $S-T=(2b-1)M$. Enabling the specified residual unit changes a zero prediction to one, saving $y-1/2$ per binary label $y$ under half squared loss. The saving totals $S-T$. Keeping corresponds to decision zero, enabling to one. Error costs $M$.

Every purchase costs one and independently flips the answer with probability $1/8$, including repeats. A policy may stop freely or choose any next purchase after any history. With $Q$ purchases and decision $\hat b$, its bill is

$$
B=\max_{i,j,b}\mathbb E[Q+2n\,\mathbf 1_{\{\hat b\ne b\}}\mid i,j,b].
$$

An infinite run costs infinity. Take the infimum over all randomized policies. Computation, memory, the query menu and elapsed time between reads are free. This prices information for one structural action. Effects on subsequent training or the cost of constructing the sensors lie outside the model.

## Upper bound by validation and fresh attempts

Let $\mu=3/4$. Start each attempt with $d$ separate signed walks for the outer bits. For a bit, repeat until ones minus zeros reaches $h$ or $-h$ and take the leader. Next use the same rule for all $d$ gated bits in that estimated block. At the estimated pair buy $r$ copies of each orientation at tag zero, with $r$ odd. Take separate majorities. On agreement stop and use that bit. On disagreement discard the attempt and start again. All thresholds are positive integers.

Orient a walk toward its true field value so a correct reply adds one and a flip subtracts one. It stops at time $\tau$ with signed lead $Z_\tau=\pm h$. Even in a wrong block the true field value is well defined. From any interior state a run of $2h$ correct answers ensures absorption, giving a geometric tail in blocks of $2h$. For the unrestricted walk, $Z_m-\mu m$ and $7^{-Z_m}$ are martingales. Stop at $\min(m,\tau)$ and pass to the limit using bounded stopped leads and integrable $\tau$. The equations for the bit error $p$ and mean length $L$ are

$$
1=(1-p)7^{-h}+p7^h,\qquad \mu L=h(1-2p),
\qquad p=\frac1{1+7^h}.
$$

Fresh noise gives pair success $a=(1-p)^{2d}$, since the inner estimate matters for success only after a correct outer estimate. Define the majority error and expected purchases per attempt by

$$
e=\sum_{m>r/2}^{r}{r\choose m}\frac{7^{r-m}}{8^r},
\qquad C=2dL+2r.
$$

On the correct pair, disagreement has probability $2e(1-e)$ and a wrong agreement has probability $e^2$. On a wrong pair the majorities agree with probability $2e(1-e)$, split equally between the two outputs. The per-attempt probabilities of acceptance and wrong acceptance are therefore

$$
A=a((1-e)^2+e^2)+(1-a)2e(1-e),\qquad
W=ae^2+(1-a)e(1-e).
$$

Every row has the same $A>0$. The chance of reaching attempt $m+1$ is $(1-A)^m$. Its fresh costs are independent of reaching it. Summing nonnegative contributions gives almost sure termination, expected reads $C/A$, final error $W/A$ and **bill $(C+2nW)/A$**. This includes every rejection and allows dependence between duration and acceptance within an attempt. Stopping instead after one attempt with a fair guess on disagreement costs $C+2n(W+(1-A)/2)$.

Use the [frozen](PROTOCOL.md) thresholds

$$
h=\left\lceil\log_7\big(2d(1+\lceil\log_7 d\rceil)\big)\right\rceil,
\qquad r=2d+1.
$$

Here $1-a\le 2dp=O(1/\ln d)$. For a flip count $X$ in $r$ reads, $\mathbb E7^X=(7/4)^r$. Markov gives $e\le(\sqrt7/4)^r<1/n$. Hence $A=1-O(1/\ln d)$, $2nW=O(1)$ and

$$
B_{\rm seq}(d)\le \frac{2d}{\mu}\big(\log_7 d+\log_7\ln d+O(1)\big).
$$

## Lower bound for arbitrary policies

Take a finite-bill policy. For the lower bound use **one distribution** throughout. For $d\ge4$ let $i$ be uniform, $j$ uniform in the high half $[2^{d-1},2^d)$ and $b$ fair, independently. The leading bit of $j$ is fixed and all remaining address bits are independent and fair. This loses only one bit. Since $j\ge d+2$, even the smallest possible off-target tag index $j-1$ lies beyond the $d+1$ available tag bits. Every missed probe therefore reads its orientation before noise, for every tag. This uses [tailProbe](../91-formal/Geometry.lean).

### Two necessary contacts

Call the first purchase of any gate or probe owned by block $i$ the **block contact**, and the first probe targeting $(i,j)$ the **pair contact**. They can coincide. Couple the two possible $b$ values with the same private seed and flips. On paths with no pair contact both runs stop identically almost surely, so their mean regret is $n$ there. Thus the probability of no pair contact is at most $B/n$. Also $\Pr(Q>H)\le B/H$ for $H=d^2$. Each contact occurs among the first $H$ purchases with probability at least

$$
1-B/n-B/H.
$$

The horizon is for analysis only. Even a strategy with unbounded read counts pays for the tail.

Fix the private seed and truncate the decision tree at $H$. For each level, change the replies in a separate auxiliary experiment while running exactly the same policy with the same flips.

1. **Outer word, $k=d$.** Make every gate inactive and return each probe's orientation before noise. Only the individual bits of $i$ and their complements carry information about the word. Every gated purchase or probe proposes its block as a candidate.
2. **Inner word, $k=d-1$.** Condition on $i$ for analysis. Keep all address fields and return each probe's orientation before noise. Only active gated reads of the low bits of $j$ or their complements carry information about this word. A probe with block $i$ and high-half target $v$ proposes the low bits of $v$.

In each experiment the real and changed histories coincide up through the **choice**, preceding the answer, at first contact. [Shadow.lean](Shadow.lean) proves these prefix equalities for the released columns and every finite flip sequence. A real first contact with low evidence thus implies a correct low-evidence proposal somewhere in the corresponding auxiliary tree. We can count **all** such proposals under the auxiliary law, without conditioning the posterior on previous misses. Conditioning on misses would suppress some words and could destroy the factorization below.

### How many early proposals can hit?

At a node of either auxiliary tree consider its proposed word $x$. For nodes without a proposal allow any dummy word to overcount. Undo complement flags. For bit $a$ let $r_a,w_a$ count earlier informative replies agreeing and disagreeing with $x_a$, respectively. Write $Z(x)=\sum_a(r_a-w_a)$. For a fixed history, the indices chosen along it are determined by the seed and replies. Its likelihood under $x$ has a factor $7^{r_a}$ for each bit, with all denominators and constant-read factors common across words. Summing over the uniform product prior gives

$$
\pi(x)=\Pr(\text{word}=x\mid\text{history})
=\frac{\prod_a 7^{r_a}}{\prod_a(7^{r_a}+7^{w_a})}.
$$

Suppose $\pi(x)\le1/c_k$ whenever $Z(x)\le z_k$. Each step then contributes at most $1/c_k$ to the expected number of correct proposals with that little evidence, counting zero after stopping. The first-contact probability with such evidence through $H$ is at most $H/c_k$. The bound survives averaging over all seeds and conditioned blocks.

Here are integer parameters sufficient for the leading term. The same inequalities are used by the kernel. For nonnegative integers $t,\ell,v,z,c$ with $c>0$, require

$$
z+v+\ell t\le kt,\qquad c\le7^v,\qquad c(7^t)^\ell\le(7^t+1)^\ell.
$$

When $Z(x)\le z$ and $D=\sum_a(w_a-r_a)_+\ge v$, the product for $\pi(x)$ is at most $7^{-D}$. Otherwise let $m$ count positions with $r_a-w_a\le t$. Then
$(k-m)t\le\sum_a(r_a-w_a)_+=Z(x)+D\le z+v$.
For $t>0$ this gives $m\ge\ell$ and
$\pi(x)\le(7^t/(7^t+1))^\ell\le1/c$. When $t=0$ the budget forces $v=0$, already covered.

[Odds.lean](Odds.lean) proves this bound by cross multiplication. [Tree.lean](Tree.lean) proves its adaptive sum for all finite binary trees including stops, constant reads, arbitrary repeated indices and a candidate chosen at each purchase. A node at depth $s$ with low evidence contributes its candidate numerator times $8^{H-s}$ times the constant-reply likelihood numerators along its prefix. The latter are propagated by branching weights 7 and 1, swapping children where necessary. A coordinate read updates one count, and the two child denominator products sum to eight times the parent product. Thus `Contact.uniformBound` proves that $c$ times the resulting sum is at most $H\,8^H2^k$. Division by $8^H2^k$ gives the asserted bound on the expected count.

For sufficiently large $k$ take

$$
c_k=k^5,\quad v=k,\quad \ell=\lceil k/\ln k\rceil,\quad
t=\left\lfloor\log_7\frac{k}{12(\ln k)^2}\right\rfloor,\quad
z_k=(k-\ell)t-k.
$$

Eventually $t>0$, $z_k\ge0$, $k^5\le7^k$, and $\ell\ln(1+7^{-t})\ge\ell\,7^{-t}/2\ge6\ln k$. These give the required inequalities with $z_k=k(\log_7 k-O(\ln\ln k))$.

A shorter real-variable version gives a slightly larger threshold. By convexity of $u\mapsto\ln(1+7^{-u})$,

$$
\pi(x)\le(1+7^{-Z(x)/k})^{-k}.
$$

With $z_k=k\log_7(k/(12\ln k))$, the right side is at most $k^{-6}$ when $Z(x)\le z_k$, using $\ln(1+y)\ge y/2$ for $0\le y\le1$. Keep $c_k=k^5$. This refinement is a paper argument.

### Converting evidence to fees without discarding bad paths

Return to the real policy and the common distribution. At each level count informative reads strictly before its contact, up to stopping or $H$ purchases if earlier. Call this count $N_k$ and the corresponding signed evidence at the **true** word $Z_k$. A paid read contributes to at most one level. Hence $N_d+N_{d-1}\le Q$ pathwise, even though the two cutoff times can differ.

Fix the true row and seed. Inclusion of each read is determined before its noise arrives. An included increment is $+1$ with probability $7/8$ and $-1$ otherwise. Its mean is $\mu$ and the mean factor for $7^{-Z_k}$ is one. Excluded reads contribute zero increment. Iterating conditional expectations over the bounded horizon, then averaging, yields

$$
\mathbb E Z_k=\mu\mathbb E N_k,\qquad \mathbb E7^{-Z_k}=1.
$$

In particular $\mathbb E(-Z_k)_+\le1/6$, since $7^m\ge6m$ on nonnegative integers. This controls negative evidence even on failed searches. On contact by $H$ outside the low-evidence event we have $Z_k>z_k$. Consequently

$$
\mu\mathbb E N_k\ge z_k(1-B/n-B/H-H/c_k)-1/6.
$$

Write $R=z_d+z_{d-1}$. Summing the two inequalities and using $\mathbb E Q\le B$ gives

$$
B\ \ge\
\frac{R-H\sum_{k\in\{d-1,d\}} z_k/c_k-1/3}
{\mu+R(1/n+1/H)}.
$$

Both threshold choices give the claimed leading term. With the real-variable thresholds, the numerator is $2d(\log_7 d-\log_7\ln d-O(1))$ and the denominator is $\mu+O(\ln d/d)$. Thus the lower bound matches the upper to within $O(d\ln\ln d)$. No requirement to decode, announce or retain either word was imposed.

## Finite checks and counterexamples

These are worst-row expected bills of specified policies. Values are rounded for display only. The [exact fractions](results.txt) include acceptance, false rejection, false acceptance, fees and error. The first two rows at each depth use the fixed comparison and the asymptotic rule. The third minimizes the fresh-restart family at that depth. The last column uses those same thresholds for one attempt with a fair fallback.

| Depth | Lead $h$ | Copies per orientation $r$ | Retry | One attempt |
|---:|---:|---:|---:|---:|
| 4 | 2 | 3 | 33.70040 | 30.03759 |
| 4 | 2 | 9 | 45.42960 | 40.93537 |
| 4 | 1 | 1 | 30.26278 | 21.87669 |
| 8 | 2 | 3 | 77.81763 | 133.59133 |
| 8 | 2 | 17 | 103.58751 | 145.69374 |
| 8 | 2 | 5 | 75.09117 | 127.61650 |

| Depth | Fair guess | Three batches, width 1 | Three batches, paired width 2 |
|---:|---:|---:|---:|
| 4 | 16 | 42.51286 | 44.01032 |
| 8 | 256 | 229.81436 | 177.05978 |

The other [released controls](../103-formal/results.txt) at depth four cost 39.68623 with overlapping checks, 57.89187 with even checks and 39.62912 at full width. The replay retains the original randomized decoding ties. The controls pay 33 reads at depth four and 113 at depth eight. All comparisons use the same adverse-row criterion, unit fee and error price. The wider controls have access to additional measurements.

* **Depth four.** Every member of the retry family loses to immediate guessing. At all three displayed settings a single attempt also beats restarting. The best restart setting pays about 24.27 reads and errs about 18.73% of the time.
* **Depth eight.** Every displayed restart beats both released controls and its own one-attempt fallback. At $(2,5)$, about 1.409 attempts cost 71.809 reads, with a final mistake probability near 0.00641. A more conservative final check can waste fees.
* **Extent of optimization.** Every first attempt costs at least $2dh+2r$ pathwise. Using the $(2,3)$ bill as a ceiling leaves 12 and 36 eligible settings respectively. Both minima are unique. We leave the exact finite minimax values and the best use of retained evidence after disagreement open.

[check.py](check.py) solves the two absorbing-walk recurrences by rational elimination and verifies the formulas. At depth four it reads all 512 released rows of 16,520 columns each and enumerates all 256 address estimates per row. It groups by observed noiseless probe pair and number of bit mistakes, checks equality within each decision class and sums all four majority outcomes. This covers 13 settings including the asymptotic rule outside the optimization cutoff. Depth eight uses symmetry and the same solved recurrences. A separate adaptive tree check enumerates all 256 hidden eight-bit words at 83 purchase nodes, 36 with low evidence, and checks the mass bound on every subtree.

An independent calculation of the [public example](PROTOCOL.md#public-calculation-for-independent-checking) gave 33.7004 against 16. We verified it by summing all 64 ordered validation flip patterns and using the two-read excursion back to zero or absorption. With pair success $(49/50)^8$ and expected attempt fee $662/25$ the exact retry bill is $17105054993710776208/507562305317268089$.

## Relation to previous methods

[Teo and Scarlett, Section IV](https://arxiv.org/pdf/2106.12193#page=10) combine an initial noisy search with more reliable certification by repeated testing. Here only the given columns can be purchased. The two tag-zero orientations let the learner check the address and make the final decision with the same purchases. This uses the complement structure and requires no pooled OR measurements.

[Malloy and Nowak, Theorems 1 and 3](https://arxiv.org/pdf/1212.1801#page=4) study coordinate-wise sequential testing for sparse support recovery and analyze sequential probability ratio tests. Multiplying the signed lead by $\ln 7$ gives a log likelihood ratio. The inverse drift in log units explains the constant $1/(\mu\ln7)$ per address level. A recovery lower bound would require an extra step here because the learner owes just one priced bit and can probe guessed targets directly.

[Gu, Li and Xu, Theorems 1 and 2](https://arxiv.org/pdf/2606.11448#page=2) bound noisy Boolean query complexity using total influence and sensitivity-graph structure. The full-cube influence bound concerns a function defined on every input. In our column representation valid inputs form a promise set. Opposite decisions have sums differing by $2M$, so no edge of the cube joins two valid inputs with opposite decisions. Extending to other rows would impose new obligations. In the address representation direct access to the bit $b$ would itself change the game. The contact argument uses the actual query menu, the promise and the exponentially growing price of error.

## Formal scope and reproduction

The new kernel proofs establish the signed-count inequality (`Contact.lowPoint`), the weighted adaptive bound (`Contact.uniformBound`), and agreement of the pre-contact histories (`Contact.beforeBlock` and `Contact.beforePair`). The two finite tree types describe the released columns and the normalized bit experiments separately. The mapping between them, the interpretation of weights as probabilities, seed averaging, the stopping and drift arguments, threshold asymptotics and the upper bound are mathematical arguments above. The exact finite checks are executable arithmetic.

Use Lean 4.34.1 with `leanchecker`, GNU sha256sum, Bash and Python 3.10 or newer. Set `TMPDIR` to writable scratch storage. From the repository root run

```bash
cd research/adaptive_growth/115-formal
bash verify.sh
```

The [script](verify.sh) verifies the [manifest](SHA256SUMS) and [released input hashes](PREVIOUS.sha256). It copies inputs from sibling directories or, in a sparse checkout, from base `b31c9af28552bddd8eb5c548d4a6815eb05e7a96`. It builds eight modules in fresh storage with warnings fatal, replays each with `leanchecker`, compares the [28 axiom reports](axioms.txt), reruns the earlier controls and compares both result files exactly. The 13 new reports use subsets of `propext` and `Quot.sound`. Earlier modules also use `Classical.choice`. Tested on Linux with Python 3.12.3.
