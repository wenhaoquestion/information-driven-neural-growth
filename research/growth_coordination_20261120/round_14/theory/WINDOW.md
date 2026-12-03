# How four released blocks nominate a half step at a regime change

On the registered cube, consider a model already serving the true \(U=+AB\) term. Once two of its four released blocks come from the new additive law, the lowest **expected** retrospective loss among all 525 mutable-two neighbors belongs to \(U+\tfrac12 V\), where \(V=-CD\). All four blocks must come from the additive law before \(U+V\) wins. When the full two-term model later loses one true term, one changed receipt favors halving that term and three favor deleting it. A fresh block can confirm the half step more readily than the remaining half step. These calculations hold the starting state fixed and distinguish the minimizer of the mean loss from the winner of a sampled 256-row ranking. [Issue and ranking contract](../BRIEF.md) · [Executable enumeration](check_window.py)

## The actual window and the mean-loss ranking

Before issue \(t\), release block \(t-L\) if it exists. The four latest original block IDs then end at \(t-L\), including blocks with zero valid rows and including still-relevant warm blocks. The retrospective total for state \(T\) is

\[
 \sum_{j=\max(0,t-L-3)}^{t-L}\ \sum_{i\in{\cal V}_j}
 \ell\!\left(Y_{ji},\,\sigma\!\left(\operatorname{logit}q_{ji}
             +\sum_{e\in T}d_e z_{ji,e}\right)\right).
\]

The cut uses EW gains for the **warm anchor**, then this equally weighted four-block window for the first deployed edit. A zero-valid block pushes an older block out and contributes zero to every total. For example, set \(q=1/2\) and a single pair product to \(+1\) throughout. A 64-success block followed by three blocks with one valid failure each favors the \(+1\) offset. Replacing that first block with a zero-valid receipt leaves three failures and favors \(-1\), even though the latest receipt supplies no label. Four empty blocks tie every state and the strict improvement rule skips the review.

Suppose all blocks have 64 independent valid rows. Let \(R_0,R_1\) be the population row loss for the old and new laws, and let \(m\) of the four latest receipts be new. The expected retrospective total for \(T\) is \(64[(4-m)R_0(T)+mR_1(T)]\). The checker enumerates every canonical one-edit neighbor, rounds this expected total to ten decimals, and applies the size, ID and strict-incumbent rules. It uses the exact risk reduction over all \(2^{12}\) sign inputs and both exogenous offsets. For unequal numbers of valid rows independent of their outcomes and input law, their counts weight the corresponding risks. Input- or label-dependent validity can also change the per-valid-row risk. [Full-cube reduction](../../round_13/theory/CAPACITY.md)

For any legal edit \(S\to T\), define \(\Delta_j=R_j(S)-R_j(T)\). Its unrounded mean historical gain is positive exactly when \((4-m)\Delta_0+m\Delta_1>0\). For the direct full addition \(U\to UV\), this first holds at \(m=3\), although the half addition still ranks above it then. At retirement the direct full deletion \(UV\to V\) first has positive historical gain at \(m=2\), and first outranks the half-strength incumbent replacement at \(m=3\). The prospective gain on the new law is \(64\Delta_1\) in both cases, regardless of the window's composition.

Use \(u=\tfrac12U,\ v=\tfrac12V\). Juxtaposition denotes serving both terms. A cell showing the current state means no strictly improving mean-score nominee. The canonical example uses feature IDs 1,2 for \(U\) and 3,4 for \(V\); the tied terms below retain their native IDs under other permutations.

| Transition, initial served state | Editable model | Neighbors incl. current | \(m=0\) | 1 | 2 | 3 | 4 |
| --- | --- | ---: | --- | --- | --- | --- | --- |
| \(U\to UV\), state \(U\) | Mutable two | 525 | \(U\) | \(U\) | \(Uv\) | \(Uv\) | \(UV\) |
| Same | Protected two | 261 | \(U\) | \(U\) | \(Uv\) | \(Uv\) | \(UV\) |
| Same | Mutable one | 265 | \(U\) | \(U\) | \(U\) | \(U\) | \(U\) |
| \(UV\to V\), state \(UV\) | Mutable two | 521 | \(UV\) | \(uV\) | \(uV\) | \(V\) | \(V\) |
| Same | Protected two | 261 | \(UV\) | \(UV\) | \(UV\) | \(UV\) | \(UV\) |
| \(UV\to U\), state \(UV\) | Mutable / protected two | 521 / 261 | \(UV\) | \(Uv\) | \(Uv\) | \(U\) | \(U\) |
| \(U\to V\), state \(U\) | Mutable two | 525 | \(U\) | \(Uv\) | \(Uv\) | \(v\) | \(V\) |
| Same | Protected two | 261 | \(U\) | \(Uv\) | \(Uv\) | \(UV\) | \(UV\) |
| Same | Mutable one | 265 | \(U\) | \(u\) | \(u\) or \(v\) | \(v\) | \(V\) |

On additive truth with four changed receipts the one-term states \(U,V\) tie for minimum expected risk. Strict improvement therefore keeps incumbent \(U\). On the direct-replacement law with two changed receipts the two distinct half-term states tie *below* incumbent \(U\); the smaller full-dictionary ID wins. After any installed edit the neighborhood must be recomputed around the new state. For example from \(Uv\) on the additive transition the five mean winners are \(U,U,Uv,Uv,UV\). In a pure stationary regime already at its exact true state there is no strictly better expected loss; a finite realized window can still nominate another state.

## First-release timing and one fresh test

Let \(s\) be the first changed issue. With a long preceding regime the number of changed receipts available at \(t\) is \(m(t)=\min(4,\max(0,t-s-L+1))\). If the slot is idle, the \(m\)-th changed receipt can open a review at \(s+m-1+L\); its earliest effective installation is \(s+m-1+2L\). Under the mean ranking, if each needed review passes on its first try, the earliest complete additive model via the half step is \(s+5\) for \(L=1\) and \(s+7\) for \(L=2\). Starting full at retirement, the corresponding first exact one-term model can serve at \(s+4\) or \(s+6\). A pending different review or a sampled earlier nominee changes these dates. A review already issued in the previous regime is scored on that **original** block's forecasts and labels, even if its release arrives after the change.

For a prescribed candidate, a fresh row with true logit \(t\), old logit \(a\) and proposed logit \(b\) contributes \(Y(b-a)-\log(1+e^b)+\log(1+e^a)\) to log gain. The table gives the probability that the independent 64-row total reaches \(\log 10\), and the expected loss of the old state minus the new state in nats per block. It conditions on issued identities and integrates over fresh inputs and labels. Probabilities are finite-convolution enclosures rounded outward. Half-steps at retirement are symmetric in the two independent true edges. [Finite convolution method](../../round_13/theory/GATE.md)

| New law | Fresh comparison | Expected gain | Pass probability |
| --- | --- | ---: | ---: |
| \(UV\) | \(U\to UV\) | 5.62849 | [0.84465, 0.84489] |
| \(UV\) | \(U\to Uv\) | 4.25280 | [0.88132, 0.88180] |
| \(UV\) | \(Uv\to UV\) | 1.37569 | [0.28741, 0.28824] |
| \(V\) | \(UV\to V\) | 5.83152 | [0.84626, 0.84649] |
| \(V\) | \(UV\to uV\) | 4.35432 | [0.88171, 0.88217] |
| \(V\) | \(uV\to V\) | 1.47720 | [0.31579, 0.31660] |
| \(U\) | \(UV\to U\) | 5.83152 | [0.84626, 0.84649] |
| \(V\) | \(U\to V\), direct swap | 13.27886 | 0.98338124 |

If the full direct correction can be queried immediately and retried unchanged, let \(\pi\) be its pass probability, \(K\) the per-block cost of retaining the incumbent relative to that correction, and \(H\) the number of issues remaining. Expected excess is \(K\sum_{j=0}^{H-1}(1-\pi)^{\lfloor j/L\rfloor}\). For adding the full term over 64 fresh blocks this is 6.66–6.67 nats at lag one and 13.32–13.33 at lag two. For dropping either obsolete term over 96 blocks it is 6.88–6.90 or 13.77–13.79 nats. This schedule presupposes the right nominee from the first issue. When a qualifying closure falls after the last issue, it can be recorded at settlement and has zero subsequent service. [Finite-horizon and pending formula](../../round_12/theory/DELAY.md)

## A benchmark with the four-block mean ranks and random validation

To price the intervening half steps, replace each retrospective neighbor loss by its exact expectation for the four **released** regimes, keep the single pending slot and ten-decimal ordering, and draw every fresh review under its original issue law. This benchmark uses the true regime labels for expected historical scores. The deployed learner uses its finite observed labels, which can change both the nominated state and its future opportunities.

At an idle issue \(t\) with state \(S\), let \(J(t,S)\) be the expected remaining excess over serving the truth. If the mean ranking produces no nominee, charge the current block's true excess and advance one issue. Otherwise hold \(S\) for the next \(\min(L,H-t)\) issues, charging each under the truth at its own date. When \(t+L<H\), append \((1-\pi)J(t+L,S)+\pi J(t+L,T)\) for the chosen challenger \(T\), using \(\pi\) from the law at \(t\). At the horizon the continuation is zero. This backward recursion prices rejections, delayed availability, changed neighborhoods after a pass, time in intermediate states and reviews whose release crosses a regime boundary. Probability brackets are propagated through both continuation outcomes.

| Mean-ranking benchmark, idle at the first listed shift | Lag 1 excess nats | Lag 2 excess nats |
| --- | ---: | ---: |
| 64 additive issues, mutable two starts \(U\) | [23.562, 23.579] | [38.134, 38.161] |
| 96 issues after either retirement, mutable two starts \(UV\) | [18.350, 18.365] | [33.181, 33.206] |
| 64 additive then 96 original-retired, mutable two starts \(U\) | [41.913, 41.943] | [71.316, 71.367] |
| Same two phases, protected two starts \(U\) | [583.389, 583.405] | [597.960, 597.987] |
| Same two phases, mutable one starts \(U\) | [387.005, 387.006] | [413.787, 413.788] |

The two-phase calculation carries the state and any in-flight review across retirement. The local 96-block row instead conditions on having reached the exact \(UV\) state with an idle slot. The checker also exercises a native one-pair fixture in which expiry upon a zero-valid receipt opens a reversal test. It verifies the first shadow issue, the intervening incumbent service and the distinction between a qualifying terminal receipt and a live installation on both clocks.

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_14/theory/check_window.py --native
~~~
