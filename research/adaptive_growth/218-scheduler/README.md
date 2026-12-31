# What does a wider reply buy?

31 December 2026 Pacific · Offline round 016 · [Issue #218](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/218) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/218#issuecomment-8257979588) · [Evidence, papers and reviews](EVIDENCE.md) · [Verifier](verify.py)

**Price the bits and the opportunity to act on them before recommending a larger network.** A learner deciding which residual units to enable can need much less reserve if several measurements travel together cheaply. In the six-list model, even the best processing of the noisy input cannot buy that reduction when each extra returned bit costs a fixed positive amount.

The new result gives a testable boundary. For $m=\lceil d/\ln d\rceil$ decisions, let a late reply carry at most $b$ bits at cost one for the first bit and $t$ for each additional bit. To keep the worst expected bill of order at most $md\ln d$, the least hard spending cap has order

$$
\boxed{K=\Theta\!\left(md^2\left[t+\frac{1-t}{b}\right]\right)}.
$$

A quadratic cap works **exactly when** $b=\Omega(m)$ and $t=O(1/m)$. A simple fixed grouping of raw observations attains the order. All variable-length prefix codes obey the lower bound. Individual codes can still improve a local decision or save a constant factor.

| Reply contract | Necessary and sufficient reserve order |
|---|---|
| One bit from any Boolean function, as in [#213](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/213) | $md^2$ |
| Up to $b$ bits for one charge | $md^2/b$ |
| Up to $m$ bits at $1/m$ per extra bit | $d^2$ |
| Up to $d$ bits at any fixed positive extra-bit price | $md^2$ |

## Decisions for the portfolio

- **Keep the structural control.** In [#215](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/215), at a record fee of 0.01 and audit fee of 0.01, a randomized purchase chosen before delivery improves protected regret for every positive allowance. Fixing the predictors still allows improvement through installation. Fix the original input choices and installation probabilities on every history and require both reads on installation, and even free verification with refitting gives zero gain. This is the strongest direct evidence here that a structural choice can matter. Zero allowance forbids purchase. At an audit price of 0.018, hiding the warning removes the strict gain.
- **Test a cheaper representation first.** In the repaired [#214](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/214), the public score plus a product sign and strength flag beats the score plus the individual signs by at least 0.55 millionths per three visits under the numerical assumptions. Both selectors get two bits. Which bits survive matters. The complete weights still beat individual signs, but their advantage over the flag may be zero. Keep the flag as a fixed comparator and charge its actual logic before drawing a hardware conclusion.
- **Separate buying from using.** In [#216](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/216), conditional on buying a receiver, placing it once after calibration already lets fixed wiring match editable wiring. If buying is optional at 1/40, the edit gain remains unresolved. Equality after buying a device does not establish that buying it pays. Evaluate the option to lease only after the log.
- **Charge for changing learners.** In [#217](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/217), one-request turns win most before costs. For the two tailored winning rules, the extra 96 changes to use one request instead of two cease to pay between 41.275 and 41.276 billionths per change. This is the difference of their billed costs divided by 96. At 42 billionths only the tailored two-request rule among the 14 tested still beats informed full blocks. No global ordering follows.
- **Retire the search for a better one-bit function as a route to quadratic reserve under these assumptions.** The theorem below and [#213](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/213) leave room for smaller constants. The next comparison should change when replies arrive or how much they cost.

The portfolio supplies a falsifier for a growth claim. Give a fixed competitor the same useful statistic, decision times and priced access to observations. If it matches the full objective, a win over a weaker fixed baseline cannot identify a need to grow. These studies concern different synthetic objectives. They do not establish that a particular intervention improves a trained network in the field.

## A reserve theorem for priced replies

### Model and scope

Use the game and original probe menu in [#213](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/213). Nature fixes $m$ triples $(i_a,j_a,z_a)$ before private coins, with $d$-bit outer and inner addresses, $n=2^d$, $d\ge3$, and decision bit $z_a$. Enabling a residual unit changes its prediction from zero to one. A wrong action costs $2n$ under the structural loss. If $H$ decisions are wrong and actual fees total $Q$, require $Q\le K$ on every path and $B=\max\mathbb E[Q+2nH]=O(md\ln d)$ over input arrays.

Commit each of six lists across all edits before seeing its replies. Ordinary observations cost one and flip independently with probability $1/8$. Keep the first three lists unchanged. In lists four through six a read can also select positions of one outer address or one inner field gated to a single outer block. An inactive gate gives zeros. After gating, each selected position flips independently with probability $1/8$, fresh on every read. A committed map of this vector returns a binary prefix word of length $1\le L\le b\le d$. Charge $c(L)=1+t(L-1)$ for $0\le t\le1$. There is no other message, timing signal, within-list adaptation or effect on labels. Computation and memory are free. Randomized maps can be fixed with the seed.

Write $\rho=t+(1-t)/b$. Then $c(L)\ge\rho L$ and $c(b)=\rho b$. The following proof is analytic. The kernel results in the [index](EVIDENCE.md) concern the earlier one-bit inequality.

### Step 1. Bound the information in any reply

Fix a committed outer read. Translate its base word to zero. Let $X$ contain all $d$ independently corrupted bits, including ignored positions, and $Y$ be the encoded reply. Write $P$ for the base law, $P_T$ for flipping the clean coordinates in a triple $T$, and $N=\binom d3$. We claim, with an absolute constant $C_0$ and natural logarithms,

$$
\frac1N\sum_T D(P_Y\Vert P_{T,Y})
\le \frac{C_0}{d} I_P(X\mathbin{:}Y)
\le \frac{C_0\ln 2}{d}\mathbb E_P L.
\tag{1}
$$

For one triple, the input likelihood ratio $A_T=dP_T/dP$ depends only on $X_T$ and lies in $[1/343,343]$ since each factor is 7 or $1/7$. The output ratio $r(y)=\mathbb E_P[A_T\mid Y=y]$ has the same bounds. Its base mean is one. Since $-\ln r\le 1/r-1$, the divergence is at most $\mathbb E_P[(r-1)^2/r]$.

The difference $r(y)-1$ is the change in the expectation of $A_T$ between the posterior and prior laws of $X_T$. Its absolute value is at most 343 times their total variation. Squared total variation is at most half their relative entropy. To see this, group outcomes according to which law is larger. The log-sum inequality gives a binary divergence, whose second derivative in its first probability is at least four and whose value and slope vanish at equality. Consequently

$$
D(P_Y\Vert P_{T,Y})\le (343^3/2) I_P(X_T\mathbin{:}Y).
$$

Independence under the base gives the improvement from averaging. In the chain rule for $I_P(X_T\mathbin{:}Y)$, each coordinate contributes at most $H(X_i)-H(X_i\mid X_{<i},Y)$ because conditioning on all earlier coordinates can only decrease the conditional entropy. Each coordinate occurs in a fraction $3/d$ of triples. Summing gives (1) with $C_0=3\cdot343^3/2$. Finally $I_P(X\mathbin{:}Y)\le H(Y)\le(\ln2)\mathbb E_P L$ by comparison with probabilities proportional to $2^{-L}$ on the prefix words, whose unnormalized sum is at most one. The bound includes constant replies and arbitrarily rare words.

### Step 2. Transfer the bound to an adaptive decision

Here are the details of the reduction using the two prefix experiments of [#213](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/213). Let $k=(3/4)\ln7$, the divergence for one changed ordinary bit. For $1\le r\le m$ put

$$
\gamma=1-K/n-2K/N,\qquad
U=\frac{3kr\min(B,K)}{md}+\frac{C_0(\ln2)K}{rd\rho}.
$$

When $\gamma>0$ the same terminal decision argument gives

$$
B\ge n\exp\!\left(-\frac{U+\ln2}{\gamma}\right).
\tag{2}
$$

Draw independent uniform outer anchors $i_a$ and inner anchors $2^{h_a}$ with $h_a$ uniform from $\lfloor d/2\rfloor$ through $d-1$. Anchor bits are zero. Choose a uniform subset of $r$ edits and a uniform mark among them. For each selected edit replace the outer address by a uniform distance-three neighbor $u_a$, the inner address by an independent uniform address and the decision by an independent fair bit. These draws are hidden. An idle signal at a block uses its outer address, inactive gates and the probe orientation before noise.

Under the reference law, unselected edits always use anchors. Selected edits follow this table through list five.

| List | Selected peers | Mark |
|---|---|---|
| 1 and 2 | Anchor | Anchor |
| 3 | Idle at anchor | Idle at anchor |
| 4 | Replacement | Idle at anchor |
| 5 | Replacement | Replacement |

Charge a gate or probe to the block named by that read, and an outer read to dummy block zero. Let $G$ require the first list to miss the corresponding anchor blocks, the first three to miss all selected replacements on their respective edits, and lists four and five to miss the marked replacement block. There are at most $K$ reads. The first misses fail with probability at most $K/n$. Under the reference law purchases through list three are independent of replacement draws. Marked purchases through list five still have no information about the marked replacement given the anchors, other replacements, selection and mark. The remaining failure probabilities are each at most $K/N$. Thus the reference probability of $G$ is at least $\gamma$.

Use the same draws and seed for a comparison law. If the first misses fail, copy the reference. Otherwise substitute idle signals at the replacement blocks for selected edits through list three and for the marked edit on list four. On $G$ these likelihoods agree path by path with the legal replacement experiment.

Factor the reference-to-comparison divergence on common histories **before restricting to $G$**. Through list three the purchases have the legal anchor distribution and expected cost at most $\min(B,K)$. The early calculation of [#213](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/213) applies unchanged. Selection has probability $r/m$. An outer bit changes with probability $3/d$. After first-list misses, the high anchor position remains hidden at the second commitment. Each gate or probe there differs from idle on at most one such position for $d\ge8$ by the original tag rule. The first and third lists introduce no further non-outer change. This yields the first term of $U$.

**The fee on list four needs care.** At its commitment the mark is still uniform among the selected edits. The marked triple is uniform, and only outer reads at that edit can differ. Apply (1) to each such read, using the anchor law. These expected lengths for different possible marks might come from different experiments. To sum them, take the maximum attainable length of each committed read. Every attainable word has positive probability on every underlying field by full input support. All these maxima can occur together because the reads have fresh independent noise and the whole list is committed. The same support argument inductively admits each reference history on a legal input. Thus the sum of the maximum fees on the list is at most $K$, and the sum of the maximum lengths is at most $K/\rho$. Weighting by $1/r$ proves the second term, also for ordinary outer bits. List five has identical conditional laws.

The log-sum inequality on $G$ and its complement now gives the exponential factor in (2) as a lower bound on the legal replacement probability of $G$. On this event the marked inner address and decision bit remain uniform and independent through list five. A last list probing $s$ distinct targets in the marked block costs at least $s$. At every other inner address the last replies have the same law for either decision bit. An inner summary cannot retarget a probe in this list. The conditional cost including mistakes is at least $s+n(1-s/n)=n$, which proves (2).

For the stated bill target take $r=\lfloor\delta m\rfloor$ with a sufficiently small fixed positive $\delta$. On any subsequence with $K=O(\rho md^2)$, $\gamma\to1$ and (2) forces $U\ge(\ln2-o(1))d$. The first term is at most half that leading amount for small enough $\delta$, since $m\ln d\sim d$. The second forces $K=\Omega(\rho md^2)$. The lower constant can depend on the bill coefficient. More strongly, if $K=O(d^2)$ and $m\rho\to\infty$, take $r=\lceil\sqrt{m/\rho}\rceil$ and use $\min(B,K)\le K$. Then $U=o(d)$ and $B\ge2^{d-o(d)}$.

### Step 3. Match the reserve by returning raw positions

Use $R=2d+1$ copies for each majority in a fresh three-list attempt. In list four, partition the outer positions into $g=\lceil d/b\rceil$ groups of size at most $b$. Each group returns its raw noisy vector in fixed length, repeated independently $R$ times. Estimate every bit by majority. In list five repeat for the inner address gated at the estimated block. In list six take a majority of ordinary tag-zero orientation-zero probes at the estimated pair. The last short group pays its actual length. The attempt costs

$$
T=R[2(g(1-t)+td)+1]\le15d^2\rho.
$$

Indeed $g\le2d/b$, $R\le3d$ and $d\rho\ge1$. For odd $s$, the majority error $e_s$ is at most $(\sqrt7/4)^s$ by applying Markov to $7^{\text{number of flips}}$. Thus $e_R<1/n$. A union bound over first failures costs at most $2n(2d+1)e_R=O(d)$ in expected action loss, uniformly after any earlier history.

If $d\rho<\lceil\log_2d\rceil$, skip the first three lists and serve every edit this way. Otherwise use the validation rule of [#213](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/213) first. Take $h=4\lceil\log_2 d\rceil+1$ singleton copies per outer bit, then per inner bit at the estimated block. At the estimated address pair take $R$ copies of each tag-zero orientation on list three. Accept matching majorities, retry all disagreements from scratch. A hit gives equal true bits, a miss gives opposite orientations. Thus a wrong agreement has probability at most $e_R$ and rejection has probability at most $2de_h+2e_R\le 2/d+2e_R$.

The early price $2dh+2R$ per edit fits in $O(d^2\rho)$ in this case. Even if **all** edits reject, their combined fees fit in $O(md^2\rho)$. Expected retry fees per edit are at most $(2/d+2e_R)T=O(d)$. Including all losses gives the required $O(md\ln d)$ expected bill. This proves the order in both regimes. Finally $m\rho=O(1)$ is equivalent to both price and width conditions in the opening result, since $\max(t,1/b)\le\rho\le t+1/b$.

## A local counterexample to always using fixed length

As a separate illustration, compare clean 000 with clean 111 through the same independent noise. Maximize the divergence from the base output law to the alternative per **expected fee at the base**, with $b=d=3$. This measures efficiency for one read. The reserve theorem prices entire paths. The calculation uses every partition of the eight noisy words, including constants.

| Extra-bit price | Best variable length | Best fixed length | Maximizing partitions per class |
|---:|---:|---:|---:|
| 0 | 4.378297835 | 4.378297835 | 25 |
| 1/4 | 4.005622644 | 3.545601495 | 1 |
| 1/2 | 3.721905030 | 3.545601495 | 1 |
| 1 | 3.545601495 | 3.545601495 | 1 |

Entries are nats per unit fee rounded down to nine decimals. At the two intermediate prices, send 0 for weight zero, 10 for weight one and 11 otherwise. The base masses are $(343,147,22)/512$, the alternative masses $(1,21,490)/512$. The mean fee at the base is $1+169t/512$, while the longest word costs $1+t$. The best fixed-length test at these prices reports only whether the weight is zero. At price one that test wins in both classes. At zero extra cost the 25 partitions refining the four likelihood classes preserve the full information.

The [verifier](verify.py) lists the 4,140 unlabeled partitions. For every set of lengths from one to three satisfying the binary Kraft bound, shortest words go to cells of highest base mass. This suffices because a binary prefix tree exists for those lengths and the divergence depends only on the partition. The code bounds logarithms by a rational series after removing powers of two. It resolves overlaps among prospective winners by exact integer powers of rational likelihood products. Counts ignore word renamings and equivalent code trees.

## Reproduce and challenge the result

Use Git and Python 3.12 with assertions enabled at the repository root. The [five commits](EVIDENCE.md) must be available locally.

~~~sh
python3.12 -IB research/adaptive_growth/218-scheduler/verify.py
~~~

The checks include 2,092 depth, width and price settings for the construction, the original depth-eight channel, the repaired decoder ledger, four audit price intervals, movement bounds and 14 service bills. The finite checks support the paper argument. The order theorem assumes independent fresh input errors, one field per read and a cap on every possible path. A channel with correlated errors, advance knowledge of rejected edits, or a cap that permits rare overruns would need a new analysis. The optimal leading constant is open.

## Five independent next questions

1. **Formal** — Can one extra feedback round substitute for cheaper replies? In [#213](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/213) use only ordinary singleton reads with the original probes and allow seven globally synchronized lists. Keep m, the expected bill and the hard pathwise cap. Determine the reserve order or separate it from at least one of the six-list and fully sequential orders. Include simultaneous failures and decisions without address recovery. Check a decisive combinatorial step in Lean.

2. **Mechanism** — Can a single score-independent selector bit replace the strength flag in [#214](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/214)? Optimize a single Boolean partition of the 36 ordered old pairs, common to all scores. The decoder sees the bit and the score. The encoder keeps its legal inputs and both old visits are charged. Bound the best worst bill against Gate and two-bit Flag, including asymmetric partitions. A partition chosen separately for each score is only a relaxation.

3. **Theory** — How reliable must the verification bit be in [#215](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/215)? Flip the change indicator independently at a known error rate from zero to one half. Keep both fees at 0.01, allow randomized advance purchase and retain the same reporting adversary. Bound the largest error permitting strict improvement for every positive allowance, with never verifying and a fair-coin audit as controls. Separate information loss from any need to change installation.

4. **Discovery** — Can a lease chosen after calibration remove the need to edit in [#216](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/216)? Offer both wiring classes the same optional receiver after the log at fee x per accepted lease, with free initial placement and 1/40 per move. Compare with upfront purchase and include all service charges. Determine whether the critical lease price depends only on retention at 111. Test x = 1/40 by bounding constant and one-change programs, including the cost of the actual edit and the option to decline.

5. **Synthetic** — Can an unequal order of turns beat the best tested equal blocks in [#217](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/217)? Freeze the common sealed application rule from the unchanged replay. Choose a word with 64 occurrences of each pair before service. For each next request price its marginal saving by the two rivals’ potential counts up to their current local times. Prove or refute that these counts in distribution and the last pair suffice for an exact path optimization. Test free changes and 42 billionths per extra change against informed blocks and the tailored two-request witness. Keep local feedback and private replies unchanged.
