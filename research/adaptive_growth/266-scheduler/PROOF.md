# What is a later wiring decision worth?

December 31, 2026 · [Decision](README.md) · [Evidence](EVIDENCE.md) · [Arithmetic](verify.py)

This is a new comparison for [#266](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/266). The service bounds come from [#262](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/262) at [c0cd0c77](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/c0cd0c775c7f0ba5665872488323400c36127622) ([paper, pp. 2–6](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/c0cd0c775c7f0ba5665872488323400c36127622/research/adaptive_growth/257-discovery/refine.pdf) · [source](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/c0cd0c775c7f0ba5665872488323400c36127622/research/adaptive_growth/257-discovery/refine.tex) · [rational bounds](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/c0cd0c775c7f0ba5665872488323400c36127622/research/adaptive_growth/257-discovery/envelope.json) · [independent check](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/262#pullrequestreview-6578299514)). Its original wiring deadline is a control.

## One change to the clock

A fair hidden order is $A=012345$ or $B=014523$. Choose a starting permutation and message policy before three mandatory independent readings conditional on the order. Each reports the wrong order with probability $1/4$. The readings cost $3/16$ together. The sender sees all three before the first public bit. On each first-bit branch the learner may

1. bind the wiring and skip refinement,
2. bind and buy a second public bit for $c$, or
3. buy the bit and hold the wiring decision open for an additional $d$.

Both fees are nonnegative. Decide and pay on reaching the branch, **before** the second answer, including if the answer is constant or the wiring stays unchanged. Both bits may encode the same log. Only the public transcript informs service. Silence, fees, timing and policy identifiers carry no additional signal. Fixed wiring retains the start. Editable wiring may change once at its binding time for 2 per changed input. Either class has the same message and delay options.

Keep the [service protocol](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/c0cd0c775c7f0ba5665872488323400c36127622/research/adaptive_growth/257-discovery/PROTOCOL.md) including four requests, two synchronous sends per request, initially empty paid registers, optional mobile lease, priced extra bits, 24 squared errors and no feedback. No service is lost during the delay in this comparison. A physical deadline that removes a send would change the problem.

## Units and bounds

Start at $A$. Write $k$ for the count of ones (reports of $B$). The two likelihoods of a specific log are $3^{3-k}/64$ and $3^k/64$. In count order the probabilities and posteriors for $B$ are

$$
w=(7,9,9,7)/32,\qquad p=(1,7,21,27)/28.
$$

For retained wiring let $R(p)$ be optimized conditional service cost, including every service charge. Define

$$
F=3/16+\sum_k w_k R(p_k),\qquad
G=\frac7{32}\left(R(27/28)-\frac{5199}{784}\right).
$$

Thus $F$ is the full-count retention bill before message fees. Switching to $B$ on count 3 costs 6 plus $495/784$ in service, attaining the edit floor. **$G$ already includes the branch probability and the edit charge.** It is the entire attainable editing gain with free disclosure. No lower count gains from an edit.

For $L=\{0,1\}$ and $H=\{2,3\}$, let $\ell$ and $U$ be the *conditional* extra retention costs of pooling each pair instead of separating its counts. Each pair has mass $1/2$. The released bounds give

$$
\ell=\frac{729}{7168},\quad
\frac{729}{28672}\le U<0.370001,\quad
0.00001728<G<0.003089.
$$

For example, $\ell=2655/1024-(7\cdot495/784+9\cdot63/16)/16$. On $H$ the posterior for $B$ is $27/32$, yet changing costs at least $8799/1024$ against a retention witness below 7.36780. The posterior alone does not justify switching. The formulas below hold for the actual joint values of $F,U,G$. No independence or simultaneous attainment of their bounds is assumed.

## Exact minimum for every pair of prices

The fixed optimum and the editable optimum with the original deadline both equal

$$
D(c)=F+\frac{\min(\ell,c)+\min(U,c)}2.
$$

With the option to hold, the editable minimum is the least bill in this table.

| Policy | Buy probability | Hold probability | Bill |
|---|---:|---:|---|
| Retain and refine each majority branch if worthwhile | 0, 1/2 or 1 | 0 | $D(c)$ |
| Ask first whether unanimous, then separate both pairs of answers | 1 | 7/16 | $F-G+c+7d/16$ |
| Ask majority first and separate only the high counts | 1/2 | 1/2 | $F-G+(\ell+c+d)/2$ |

In the second row the first bit groups 0 with 3, and 1 with 2. Hold only on the first group. In the third row hold only on $H$. In each case edit on 3 alone. Requiring majority first changes just the second row's hold probability to $1/2$ and term to $d/2$. Every row is feasible with the specified information.

### Why the list is exhaustive

1. **Whole counts suffice.** Fix independent random tapes. For each count choose one of its ordered logs uniformly and route the entire count through that log's transcript, retaining the original public actions and service programs. The nine representative choices average to the original bill. Exchangeability within each count preserves conditional losses, and fees depend only on the route. Some choice does at least as well. This argument uses access to all readings at the first bit.
2. **Eliminate starts and terminal leaves.** Complementing the log and exchanging the two site blocks gives the same optimum from $B$. Even with free disclosure at both deadlines the other 718 starts cost at least $607077/114688$, above the no-purchase majority bill $M=F+(\ell+U)/2$. If a terminal leaf crosses $L,H$, grant a crossing pair a separate choice of wiring and service, then grant the rest full disclosure. The four released pair penalties above their separate retention witnesses are each greater than 0.36526 in unconditional units. Thus the bill exceeds $F+0.36526-G>M$. A first branch may cross if its children separate the pair.
3. **Eliminate edits that touch lower counts.** On leaves $0,1,2,L,H$ each mass-weighted change floor exceeds its retention witness by more than 0.6124. Replacing all edits by retention on the same tree loses at most $G$ on a singleton 3. Keeping the purchase and hold flags makes this replacement legal even if the original edit applied to both children. Removing unused holds can only help.
4. **Retention.** With neither pair split the minimum purchase mass is zero. Splitting one pair needs three leaves, with at most one short leaf of mass at most $1/2$. Splitting both needs four leaves and purchase everywhere. Majority first achieves all four minima, giving $D(c)$.
5. **Early isolation.** If count 3 is alone on its first branch, bind there without paying for delay. To avoid crossing on the other branch the learner must separate $L$ from 2. Its bill is at least $F-G+\ell/2+25c/32$. Subtracting $F+\min(c,(\ell+c)/2)$, attainable by retention, gives a minimum at $c=\ell$ of $9\ell/32-G>0.025514$. Redundant purchases or delays cannot improve this.
6. **Late isolation.** Otherwise, to edit only on 3 the learner must hold its branch and separate 3 from its sibling. If all four counts are distinct terminal leaves, the sibling costs at least $7/32$ in probability, attained by 0. The minimum hold mass is therefore $14/32$, or $16/32$ with majority first. If $L$ is pooled, the three leaves are $L,2,3$. The sibling of 3 is either 2 or $L$. Buying and holding together costs at least half of each fee, attained with sibling 2. This exhausts all remaining edits, including trees with unused labels.

## What could reverse a decision?

The difference between the second and third bills is $(c-\ell)/2-d/16$. The full split is cheaper than the high-only split when $c<\ell+d/8$. A positive delay fee can favor buying the second bit on **more** cases in order to delay on **fewer**. The cheaper editing bill must still beat retention. With free holding the cheaper edit costs $F-G+(\min(\ell,c)+c)/2$. Subtracting this from $D(c)$ gives $G-\max(0,c-U)/2$, so editing wins exactly for $c<U+2G$. The high threshold is unresolved. This does not locate that crossing to a single absolute price.

At $c=0$ or $1/40$, both thresholds exceed the price. The saving relative to retention simplifies to

$$
\max(0,G-7d/16)\qquad\text{or, with majority first,}\qquad \max(0,G-d/2).
$$

The cutoff rises from $2G$ to $16G/7$. At equality with a cutoff the corresponding edit ties retention, and above it the optimal saving remains zero. For $2G\le d<16G/7$ the optimized first message gives a strict gain while majority first ties. At $d=15G/7$ that gain is $G/16$. This comparison is relative to the unknown $G$. The bounds alone do not certify a single absolute fee in this reversal interval.

Using the exact released endpoints, the unrestricted cutoff lies between 0.00003949 and 0.007060. At $d=1/32768$ both designs strictly improve, with the unrestricted one ahead by $d/16$. At $d=1/128$ both retain. Charging only on actual edits would instead multiply $d$ by $7/32$ and would underprice a decision made before the answer.
