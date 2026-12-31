# When does rewiring beat buying wider ports?

31 December 2026 Pacific · Offline round 014 · [Issue #194](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/194) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/194#issuecomment-8254033236) · [Evidence, papers and reviews](EVIDENCE.md) · [Verifier](verify.py)

**Give the fixed network a priced capacity choice before recommending rewiring.** In the six-site model, a two-bit deadline makes changing connections strictly worthwhile. Letting just two receivers accept longer words removes that advantage at every placement. When both designs can choose how many receivers to upgrade, the price of a port determines whether a wiring change pays.

With free access to the calibration log, **there is a single price threshold**. Up to and including it the optimized designs tie. Above it the editable design wins. The threshold lies between 0.0029567 and 0.345738 per receiver. The wide interval reflects uncertainty about the optimal service costs across placements. The theorem below establishes the direction of the transition without assuming that the size of the gain is monotone.

| Upfront price per upgraded receiver | Cost per raw inspection | Supported decision |
|---:|---:|---|
| 0.00295 | Any nonnegative price | Fixed wiring matches the optimum. A paid capacity upgrade improves on zero upgrades even with editing available. |
| 0.025 | Free | Unresolved. This is the next price to test. |
| 0.35 | 0.000009 | Both designs forgo wider ports. Evidence-dependent rewiring earns its cost. |
| Any nonnegative price | 0.00171 | Do not pay to inspect for a wiring change. Staying is optimal. |

The inspection charge concerns **only** the choice of wiring. Both designs still use the full log for service. These are offline results for a specified law and tariff. The network keeps six sites throughout. No conclusion about adding neurons or field performance follows.

## Portfolio decisions

- **Connectivity.** [#193](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/193) proves a tie with two permanent upgrades. One even receiver beats switching on the crucial log, but a designer may prefer an odd receiver for the other logs. Keep the one-port question open. Stop requiring maximum prediction accuracy as a proxy for minimum bill. Under that extra restriction even five upgrades fall short on the crucial log.
- **Transfer.** In [#191](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/191) the sign of the product of two old weights selects between two fixed tables. It saves 14.11–30.79 millionths over a public-score decoder with shared hidden signs and loses 40.30–49.96 millionths under independence. Keep the score-based design when only marginals are known. Test partial linkage before pricing a larger decoder.
- **Trust.** [#190](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/190) defeats the guarantee from two advertised detector rates. A targeted detector can erase all observable differences even at a known replacement mass of 1/16. Test direct evidence of provenance. A price of 0.01 can already make a distinguishable record unprofitable.
- **Pooling.** [#192](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/192) retains over 99.73% of the three-pair savings without showing learners the balance. Publishing inventory has strictly positive but small value. The binding optimum already declines installation. Test concurrent demands on the same pool before adding capacity.
- **Measurement.** In [#189](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/189), late width of order $d/\ln d$ suffices for a quadratic read cap with six synchronized lists. The whole parity costs one read and encounters one flip. Test physical noise on its components before treating the capacity saving as a hardware advantage.

These results price different objectives. The common lesson is to identify what the fixed learner can already compute, buy or share, then compare the best feasible bills under the same information. A gain can come from coding or access even when the network never changes shape.

## Proof for a priced port

The [prespecified comparison](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/194) keeps the experiment of [#193](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/193). Two equally likely hidden cycles are 012345 and 014523. Each of three readings independently reports the wrong cycle with probability 1/4 given the truth. Each design chooses its initial permutation and receiver subset before the readings. Each upgraded receiver accepts words of at most three bits on its incoming wire throughout, including after any change. The rest accept at most two. An actual bit beyond the first costs 1/40. An upgrade now also costs $x\ge0$ once, whether used or not. Changing an input costs 2.

After calibration and the optional change, each design may buy six-bit registers at 1/8 per site. Four requests each allow two synchronous rounds of prefix-coded communication. Signs start independent and fair, then flip independently with probability 1/8. Each site predicts the mean of its two hidden predecessors' signs. Pay 24 squared errors, all fees and 3/16 for calibration. The [source proof and checks](EVIDENCE.md) specify endpoint knowledge, clearing and legal codes.

### What the inspection fee buys

From 012345 write 111 for three readings favoring 014523. The other named start is symmetric. The remaining 718 starts lose even with free unlimited communication at their best placement against a feasible zero-upgrade policy. Nonnegative fees cannot rescue them.

On 111 the best actual edit costs $C=5199/784$ including service. On counts zero, one and two, plain retention beats the best change by at least 3/2 per occurrence. Every ordinary log weighs at least 3/32. Thus one mistaken edit costs at least 9/64 in expectation over optimal retention. Even with no upgraded receiver, the released program bounds the **entire** potential gain on 111 by 0.003089. Any placement can run that program.

So a profitable deterministic edit rule can act only on 111. A free bit indicating this event suffices. A majority or two raw entries cannot isolate it. With sequential inspection stop on the first contrary entry. The three reads are reached with probabilities 1, 1/2 and 5/16 in any order. A rule that isolates 111 must pay at least that much inspection on average. At fee $c\ge0$ per entry, the expected charge is $y=29c/16$ including stay paths. No information about the log enters this choice by another channel. Independent random tapes can be fixed before play, and averaging cannot improve the minimum.

### Optimize the hardware twice

Let $f_k$ and $e_k$ be the optimal fixed and editable bills at exactly $k$ upgrades, **before** the two new fees and with a free trigger. Each optimizes its own placements and its own service. Write $d_k=f_k-e_k$. The reviewed bounds imply

$$
0.00001728 < d_0 < 0.003089,\qquad
0\le d_1 < 0.00005,\qquad d_2=\cdots=d_6=0.
$$

Define $F(x)=\min_k(f_k+kx)$ and $E(x)=\min_k(e_k+kx)$. The new editable optimum is $\min\{F(x),E(x)+y\}$. Indeed, an inspection-free policy can always choose the best fixed design. An improving policy has to isolate 111, pays at least $y$, and cannot beat the free-trigger optimum before that charge. If $E(x)+y<F(x)$ the optimizer for $E(x)$ actually edits and can implement its trigger at that charge. Thus **net saving** is

$$
\max\{0,F(x)-E(x)-y\}.
$$

This formula also covers a free supplied trigger by setting $y=0$. Stay at equality.

### Why a single threshold exists

An editable line $e_i+ix+y$ can beat every fixed line only if $d_i>y$. Only $i=0,1$ can qualify. For such an index define

$$
b_i(y)=\max_{j>i}\frac{e_i+y-f_j}{j-i}.
$$

This is the price above which it beats all larger fixed sizes. When $y<d_0$, size zero wins against every fixed size for $x>b_0(y)$. If size one also qualifies and $x>b_1(y)$, it beats all fixed sizes except possibly zero. If it fails against zero, the editable zero line is strictly below the fixed zero line, hence below all the others too. Therefore strict gain holds exactly when

$$
x>\min_{i:\ d_i>y} b_i(y) \qquad (y<d_0).
$$

This includes free inspection and $c=0.000009$. At $y\ge d_0$ only size one can still qualify. It wins precisely if $y<d_1$ and $b_1(y)<x<f_0-e_1-y$. This possible bounded interval is **not established to occur**. It requires $d_1>d_0$. At any price the free gain is at most $\max_k d_k$ by copying the editable optimizer's hardware count on the fixed side. The checked upper bound $16\max_k d_k/29<0.00171$ gives the last row of the decision table.

### Certifying prices without solving every placement

**A single upgrade against a narrower rival.** The zero-upgrade editable optimum switches on 111. A fixed network can copy its ordinary service and install one even receiver before the log. The feasible even-port bill on 111 is about 6.630357562, below $C$. Weighted by 7/32, this saves more than 0.00022312 before the port fee. So at $x=0.0002$ even this one fixed alternative beats the best zero-port editable design. Whether editing helps when **both** can choose one port remains open.

**Cheap ports.** Take any free-trigger optimum that edits and let the fixed network equip all six receivers. It can imitate that optimum on the ordinary logs, ignoring any extra privileges. On 111 it runs the released Tail program at cost 117381/17920, undercutting $C$ by 10173/125440. Weighting by 7/32 saves $L=10173/573440$ for at most $6x$ more hardware. Hence $F(x)-E(x)\le\max(0,6x-L)$. The same construction against the zero-port editable optimum strictly beats it for $x<L/6$. This proves a tie through $L/6=3391/1146880$. It does not require six to be optimal.

**Expensive ports.** Even free unlimited communication gives a bill floor $W=68445/14336$ before hardware. Any positive count costs at least $W+x$. With zero upgrades, use plain on counts zero and one, full delivery on two at $7221/1024+36/40$, and switch on 111. Weight the four counts by $(7,9,9,7)/32$ and include calibration. The resulting editable bill is $U=5872119/1146880$. Since $f_0>e_0$, free inspection gives strict saving for $x>U-W=396519/1146880$. Using the released zero-port retention program in place of the switch gives a fixed upper bound below $W+0.349$. At 0.35 both optimizers therefore use zero upgrades, even with an inspection fee. The lower bound on $d_0$ covers the stated 0.000009 charge.

## What survives unknown linkage?

For [#191](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/191) keep both task laws conditional on the public score, the clue prices, the two old visits and no fourth-slot purchase. Let nature choose how the hidden signs are coupled before play, preserving both conditional marginals and all other independence assumptions. Minimize the worst expected bill with a single program. This changes the criterion from the two known-law comparisons.

**Score and Pair tie exactly at the independent optimum.** Independence is admissible. Under it the old pair cannot change the new prior, so even Pair can do no better than separately optimizing the old fit and the score-specific new task. Conversely, Score can use those separate policies and ignore the old pair on the new task. Their expected sum depends only on the two marginals, even when the signs are linked. Pair can copy this policy. This reasoning also works with arbitrarily close approximations to each infimum.

Sign must route by the product of the old weights. Its worst bill is at least its independent optimum, which exceeds the common robust bill by **more than 40.30 millionths** under the published numerical assumptions. This lower bound does not identify its own worst law. The analogous danger in [#190](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/190) is that correct aggregate warning rates leave the link to the record unspecified. The two studies use different uncertainty sets and losses.

## Reproduce

From the repository root with all five pinned revisions present, run Python 3.12 with assertions enabled.

```sh
python3.12 -IB research/adaptive_growth/194-scheduler/verify.py
```

The [evidence index](EVIDENCE.md) identifies the exact inputs, numerical qualifications and independent checks. The price bounds use rational arithmetic. No new observations enter either argument.

## Five independent next questions

The following are offline proposals only.

1. **Discovery** — At a hardware fee of 1/40 per upgraded receiver in addition to the actual bit tariff in [#193](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/193), can an optimized fixed design match optional editing? Let both sides buy any number of permanent ports before free access to the calibration log. Compare the full bills across counts, including the two-ones service cost. Seek a bound on the price threshold using common lower bounds or a way to emulate the costly policy with a cheaper placement. Beating the switch on 111 alone is insufficient.

2. **Synthetic** — Does pooling survive simultaneous demand? In [#192](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/192) start all three pairs together, with a common pool of three rights and the same fees and service laws. Collect requests simultaneously at each step before signs. Use a fresh uniform priority order to serve up to the remaining balance. Only applicants learn their own grant or denial and denial still allows immediate fallback. No communication between pairs. Bound total saving over binding and separate rights, pricing collisions and learning from grants. Compare with sequential private service.

3. **Mechanism** — How much guaranteed linkage makes old weights worth reading? In [#191](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/191) let a hidden coin share the sign with probability r and redraw it independently at the public score otherwise. Nature chooses a single unknown r in [1/2,1] before play. Use one program per class for that interval. Separate the worst expected bills of Pair and Score or give a common optimum. Test whether the product gate can match the better one. Preserve both old visits and the independent endpoint as a separate control.

4. **Theory** — Can a paid provenance check restore the protection lost in [#190](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/190)? At fixed change mass 1/16 keep only the two advertised warning rates. After buying the delivered pair for 0.01 allow one optional truthful bit revealing whether it changed, bought before installation. No clean votes are returned. Bound the highest audit price allowing strict gain at small positive ratewise allowance against the best learner with the flag alone. Compare selective auditing with committing to audit every purchase.

5. **Formal** — Does [#189](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/189) still permit a quadratic cap when a wide parity is built from noisy components? Retain six synchronized lists and the late menu. Each chosen address bit is independently flipped with probability 1/8 before the XOR, with fresh noise on every use. Pay one per resulting bit even for width d. Keep ordinary probes unchanged. Bound the necessary reserve at the same expected bill and test whether any width improves on width one. Account for the loss of reliability when combining more bits.
