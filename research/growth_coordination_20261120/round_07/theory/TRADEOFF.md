# What a search schedule can buy

Use one fixed route, \(J\) candidates, \(K\) residents, \(B\) local visits per candidate window, and \(C=JB\). Both replacement policies also serve an incumbent. Only one candidate can be in shadow. Its forecast never enters the issued mixture. At the closing label it can replace one resident, taking effect on the next visit. A charged pair is one reached-side candidate forecast and one candidate label update. [Protocol and transitions](../prototype/API.md)

For any cutoff \(T\ge1\), let \(a=\lfloor\sqrt{(T-1)/C}\rfloor\). Before skipping residents, square search schedules exactly \(Ca+\min(C,T-Ca^2)\) visits. The first \(a\) sweeps are complete; the latest is truncated at the cutoff or its own end. Dense schedules every visit. For actual shadow counts \(Q_s,Q_d\) and signed loss difference \(L_s-L_d\), a caller-supplied price \(\lambda\) per pair gives the square-minus-dense difference \((L_s-L_d)-\lambda(Q_d-Q_s)\). Incumbent and fixed resident work cancel in these two arms. Review arithmetic, wall time and feature preparation retain their own units.

## A general lower bound on paid opportunities

Suppose a continuously dormant feature must receive an entire fresh \(B\)-visit block within the first \(D\) visits of **every** episode starting at \(t\in\{1,\ldots,T-D+1\}\), with \(B\le D\le T\). A tested window starting at \(a\) covers precisely those onsets in \([a-(D-B),a]\) after intersecting with the legal range. Thus each paid block covers at most \(D-B+1\) onsets. A guarantee requires at least

\[
  m \ \ge\ \left\lceil {T-D+1\over D-B+1}\right\rceil
\]

completed windows for that feature. On a path where \(M\) such features remain dormant, guaranteeing the opportunity for all of them costs at least \(MBm\) shadow forecast/update pairs. This is a covering argument on a no-admission path. It also applies to each realization of a randomized schedule claiming a pathwise guarantee. It prices a clean \(B\)-visit opportunity. A short overlap can provide some evidence, and requiring only a single query is a different covering problem.

The dense calendar spends order \(T\) shadow pairs for fixed \(J>K\), bounding the delay to a clean completed block by \(C+B-1\) visits inclusive of onset. The square calendar spends order \(\sqrt{CT}\) pairs with fixed \(J,B,K\) and has unbounded worst-case delay. For one fixed feature, successive square starts are \(C(2r+1)\) visits apart. An onset one visit after its window begins waits exactly \(C(2r+1)+B-1\) visits to the next clean close. Its completely unqueried gap has \(C(2r+1)-B\) visits. With fixed \(J,B\), a policy offering only \(O(\sqrt T)\) opportunities for this ID cannot give every onset a clean completed block in \(o(\sqrt T)\) visits. These statements use the feature's local route clock. Calendar-time guarantees require a bound on time between route visits. [Exact finite-horizon counts and censoring](SCHEDULE.md)

## From an opportunity to a served forecast

A fresh trial starting inside an episode helps only if enough likelihood evidence accrues before the closing label. Consider an independent fair bit, a base of \(1/2\), and \(Y\) matching that bit independently with probability \(p=\sigma(g)\), for \(g=1\) or 2. Each side has uniform prior on offsets \(-2,-1,0,1,2\). Write \(k\) for matches and \(Z_k=k\log(2p)+(B-k)\log(2(1-p))\). The correct offset pair has mass \(1/25\), so the cold candidate's likelihood divided by the fair likelihood is at least \(\exp(Z_k)/25\). If one resident predicts exactly \(1/2\) throughout the block, then \(Z_k\ge\log250\) suffices to displace the weakest resident. At \(B=64\) this requires \(k\ge46\) for \(g=1\) and \(k\ge49\) for \(g=2\), with probabilities 0.648595 and 0.997101. [Binomial calculation](../../round_06/checks/turnover_check.py)

Real trained residents need not forecast \(1/2\). If at least one resident uses only current nuisance coordinates independent of the signal bit and match indicators, condition on the pre-block history and the vector of matches. That resident's normalized block likelihood \(Q_j\) has \(\mathbb E[Q_j/2^{-B}]=1\) under these conditions, since the label remains fair conditional on those coordinates and past labels. Failing to beat the weakest implies \(Q_j/2^{-B}>\exp(Z_k)/250\). Markov's inequality gives the following bound uniform in the resident's past training:

\[
 b=\mathbb E_{k\sim{\rm Bin}(B,p)}\min(1,250e^{-Z_k}),\qquad
 \Pr(\hbox{admission at a clean trial}\mid\hbox{prior history})\ge1-b .
\]

At \(g=1,2\) the bounds are 0.571423 and 0.994056. With \(m\) clean trials while the same source persists, repeated conditional bounds give probability at most \(b^m\) of missing every admission. No independence between review decisions is required. A closing label at the episode's last visit yields zero served forecasts in that episode. An admitted state can subsequently be evicted. The registered logistic simulator also has a varying base and a warm anchor, so neither set of binomial probabilities is a calibrated power claim for its streams. [Original conditional likelihood argument](../../round_06/theory/DISCOVERY.md)

## A finite recurring pulse that separates the actual three-resident rules

Use \(J=16,K=3,B=64,T=16{,}384\), the registered 0.05 survivor-share transition and threshold \(\log10\). Set the incoming base to \(1/2\) throughout. Use 384 warm rows with all bits zero and equal label counts. Warm ties put IDs 0, 1 and 2 in service. Every deployment block of 64 has 32 labels of each class in any order. All nuisance bits are zero. ID 3 equals the label on visits 2,049–4,096 and 5,121–9,216; elsewhere it is zero. One causal data generator samples a balanced word at block start, emits its bit before the forecast, then reveals its label. There is no outcome access by a policy before issuance. The relation appears twice, once initially and once on return. The registered five-regime simulator uses a separate source.

Both intervals fall wholly between square sweeps. On every square-accessible block all served and queried streams have the same sufficient statistics as a source with all bits zero. For a balanced block with a constant bit, the challenger marginal is at most the fair-coin likelihood and a resident's predictive likelihood is at least its posterior mass on offset zero times that likelihood. That mass exceeds \(1/5\) after balanced warm and subsequent blocks. The possible advantage is at most \(\log5<\log10\), ruling out replacement. The resulting transcript is identical to the all-zero-bit transcript for the same labels. This covers every one of the \(\binom{64}{32}^{256}\) allowed label orderings.

For the calculation, a side with \(n_0,n_1\) outcomes has log marginal relative to a fair coin

\[
 F(n_0,n_1)=\log\!\left[\tfrac15\sum_{d=-2}^2
  \exp\{(n_1-n_0)d/2-(n_0+n_1)\log\cosh(d/2)\}\right].
\]

Subtract its prefix value from its endpoint value and add the two sides to obtain a candidate's exact block log likelihood ratio. With pre-block mixture weights \(w_i\) and increments \(\Delta_i\), the issued block loss is \(B\log2-\log\sum_i w_i e^{\Delta_i}\). Normalize \(w_i e^{\Delta_i}\), transfer the losing slot's weight to its successor if replaced, then share at completed actual reviews. Products of sequential forecast probabilities telescope to these expressions even when predictions vary inside a block. Thus the calculation covers every ordering above. It requires neither row-level bank counters nor a Monte Carlo estimate. [Executable block recurrence](check_pulse_bank.py)

| Full deployment | Dense replacement | Square replacement |
|---|---:|---:|
| Total issued loss, nats | 8,181.298717 | 11,356.523406 |
| Candidate forecast/update pairs | 62,592 | 52,480 |
| Shadow pairs included above | 13,440 | 3,328 |
| Completed challenger reviews | 210 | 52 |
| Closing labels admitting ID 3 | 2,304 and 5,376 | None |
| Closing labels evicting ID 3 | 4,160 and 9,280 | None |

Dense learns the returning feature again from a fresh trial. Its first served forecasts are 2,305 and 5,377, 256 visits after each onset. Square saves 10,112 pairs and incurs 3,175.224690 extra nats, or **0.314006 nats per saved pair**. If a deployment charges only \(\lambda\) nats per candidate pair, dense wins for \(\lambda<0.314005606\) and square wins above the unrounded crossover. The bank implementation reproduced all admissions, reviews, costs and losses on both alternating and shuffled balanced blocks, with maximum absolute loss discrepancy \(9.1\times10^{-13}\) nats. [Prototype replay option](check_pulse_bank.py) · [Matched fixed-width construction](PULSES.md)

For a stationary control within this same construction, set bit 3 to zero on every visit. The no-admission argument now applies to both schedules. The incumbent and every resident always make identical component forecasts, so the two served losses are equal even though the shared-weight clocks differ. Dense executes \(16(16-3)64=13{,}312\) shadow pairs and square executes \(4(16-3)64=3{,}328\), saving 9,984 pairs at zero loss cost. With heterogeneous expert forecasts, changing the frequency of fixed-share transitions can itself move loss even while memberships remain unchanged. [Fixed-membership clock control](../checks/share_clock.md)

## What the impossibility assumes

During an independent noisy pulse, let the fair hidden bit \(X\) match \(Y\) with probability \(p>1/2\). Given the past and all allowed current inputs omitting \(X\), \(Y\) is fair. On each predictably blind active visit the least expected log loss is \(\log2\), compared with \(h(p)\) if the bit and its conditional law are known. For \(n\) such visits, the expected penalty against this informed predictor is at least \(n[\log2-h(p)]\). A complete dormant pulse disjoint from every query induces exactly the null distribution for the policy's observable history. In contrast, an inspected shadow may help later, even though its value cannot improve the current issued forecast. A feature already resident at recurrence is directly observable. The deterministic balanced-block construction above uses its own block calculation.

When all sixteen raw bits are materialized by the common input pipeline, this theorem still applies to a bank whose forecast, state updates and router consume only the stated coordinates. It then certifies saved **candidate evaluations and updates**, and only any avoided downstream accesses actually measured. It gives no physical saving on upstream feature creation. If a base learner or auxiliary scanner reads the missing coordinate or its proxy, include its information, work and state in the comparison. Equal served width alone cannot make a four-input additive learner or a full-vector learner subject to this access lower bound.
