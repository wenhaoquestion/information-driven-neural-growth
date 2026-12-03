# Fresh evidence for adding an interaction or replacing the anchor

On the additive controlled change with the correct \(+AB\) anchor, a prescribed fresh test of the true residual \(-CD\) passes on **84.478%–84.490%** of 64-row blocks. A one-slot test that discards \(+AB\) to serve \(-CD\) instead still passes on **33.199%**, although its expected log gain is exactly zero. Both arms can confirm the same named pair while comparing different forecasts. The calculations concern freshly prescribed candidates, independently of future rows. They do not require study outcomes. [Frozen comparison](../prototype/API.md) · [Finite convolution and native check](check_gate.py)

## Which two forecasts enter the test?

Let \(h=\pm0.4+0.65z_{\rm anchor}\), \(U=z_Az_B\) and \(W=-z_Cz_D\). Both pair signs are independent fair signs, independent of \(h\). At the beginning of a changed regime, suppose \(U\) is the commissioned term, both models still serve it, the protected residual is empty, and no earlier review is pending. The proposed residual has logit contribution \(W\).

| Mechanism | Incumbent logit | Challenger logit | What a pass installs |
| --- | --- | --- | --- |
| Protected growth | \(h+U\) | \(h+U+W\) | A second term, with \(U\) retained |
| Single-slot repair | \(h+U\) | \(h+W\) | The new term \(W\), replacing \(U\) |

If the selected anchor is empty the two families start with the same forecast, candidate dictionary and score definition. An incorrectly occupied protected anchor changes both prospects for growing a residual and eligibility: all four offsets on that anchor's unordered pair are excluded. The powers below apply conditional on the stipulated instance, not averaged over the probability of commissioning a correct anchor. Under independent rows, this conditioning permits arbitrary past choices that fix the same current forecasts and nominee. It does not condition on a particular future feature panel.

## Power and per-block population loss

For true logit \(t\), write \(B(v)=\log(1+e^v)\). One observed label contributes \(X=Y(\eta_1-\eta_0)-B(\eta_1)+B(\eta_0)\) to the test. Its expected value is the incumbent's excess risk over truth minus the challenger's. The table reports \(K_0\) and \(K_1\), the respective KL losses **per 64-row block**, and \(\Pr(\sum X\ge\log 10)\). All 64 rows are valid, with independent features and labels across visits.

| True changed logit | Proposed action | \(K_0\) | \(K_1\) | 64-row pass probability |
| --- | --- | ---: | ---: | ---: |
| \(h+U+W\) | Add \(W\) | 5.628487 | 0 | [0.844784, 0.844897] |
| \(h+U+W\) | Swap \(U\) for \(W\) | 5.628487 | 5.628487 | 0.331987692 |
| \(h+W\) | Add \(W\), retaining obsolete \(U\) | 13.278861 | 5.831522 | [0.9103340, 0.9103984] |
| \(h+W\) | Swap \(U\) for \(W\) | 13.278861 | 0 | 0.983381237 |
| \(h+U\) unchanged | Add \(W\) | 0 | 5.831522 | [0.0090141, 0.0090254] |
| \(h+U\) unchanged | Swap \(U\) for \(W\) | 0 | 13.278861 | 0.001253109 |

For additive truth, exchangeability of \(U,W\) gives the same risk for either single term. Each omits one real interaction and can win decisively on a sampled block. A parent that omits \(W\) does not give the full conditional label law required for a 10% likelihood-ratio guarantee. Under destructive replacement, adding \(W\) often wins its review because it improves the old parent; the obsolete \(U\) continues adding logit error after that pass. [Round 12 one-slot risk floor](../../round_12/theory/CAPACITY.md) · [Calibration assumptions](../../round_12/theory/BLOCK_TEST.md)

The checker forms all 32 feature/label atoms (the four signs for offset, anchor, \(U,W\), and the binary label). For growth it rounds each row gain to the nearest multiple of \(1/32768\), convolves 64 times on integer indices, then places **all** ambiguous threshold mass in the upper endpoint and **none** in the lower. The accumulated error bound uses the largest rounding displacement among the atoms. Interval arithmetic verifies atom probabilities and gains, and the positive-sum roundoff allowance is \(10^{-11}\) in absolute probability. Three-row panels are also enumerated directly. For one-slot swaps, half the rows have \(U=W\) and gain zero. On the others the old and new logits, oriented toward \(W\), are \(x-1\) and \(x+1\), with \(x=Wh\). The oriented truth is \(x\) under addition, \(x+1\) under replacement, and \(x-1\) when unchanged. The exact three-integer score support from round 12 therefore serves all three laws with different atom probabilities. [Exact-support swap calculation](../../round_12/theory/DELAY.md)

## Waiting cost and persistent post-installation cost

Let \(s\) be the first changed issue, \(H\) the number of changed issues and \(L=1\) or \(2\) the release lag. For a fixed comparison, suppose its first test is at \(s+\delta\), it is immediately re-proposed on every rejection, and a qualifying installation persists for the rest of the horizon. With independent fresh blocks, the number \(N\) of tests to the first pass is geometric with the corresponding power \(\pi\). Only one test can be pending. The first effective installation is \(s+\delta+LN\) if that issue exists. Define the number of stale issues \(M=\min(H,\delta+LN)\). Then

\[
E[M]=\min(H,\delta)+\sum_{j=0}^{(H-\delta)_+-1}(1-\pi)^{\lfloor j/L\rfloor},\qquad
E[\text{excess over truth}]=HK_1+(K_0-K_1)E[M].
\]

The full-window term \(HK_1\) is the cost of immediately installing the proposed predictor. The remaining term prices its delayed use and can be negative for a harmful challenger. Incumbent selection for each issued block is determined before its independent fresh labels; conditioning on rejection would change that block's mean gain. The expected difference formula also allows comparison of the two schedules on shared rows by subtracting their expected totals.

| \(H=160\), first true candidate prescribed at change | \(L=1\), total excess nats | \(L=2\), total excess nats |
| --- | ---: | ---: |
| Additive law, protected addition | [6.6617, 6.6627] | [13.3234, 13.3253] |
| Additive law, one-slot swap | 900.557842 | 900.557842 |
| Replacement law, protected addition | [941.2237, 941.2244] | [949.4041, 949.4053] |
| Replacement law, one-slot swap | 13.503268 | 27.006536 |

On additive truth the one-slot class pays for a missing term before and after its review, independently of how quickly it switches between these two terms. For protected growth, each extra whole block spent waiting before the first eligible review costs about 5.62849 nats if the horizon has ample time left. A query which first needs the initial changed outcome cannot open before \(s+L\) and cannot affect service before \(s+2L\). A pre-existing nominee or a correct guess can open without that first receipt.

For \(H>\delta\) only \(m=\lfloor(H-1-\delta)/L\rfloor\) attempts can install into an issued block. The chance of zero effective installations is \((1-\pi)^m\), even when the final pending comparison qualifies at terminal settlement. For \(H\le\delta\) there are no attempts. At \(H=2,L=2,\delta=0\) there is a query and zero opportunity to serve a new term. On unchanged truth, repeatedly prescribing the same unnecessary addition through \(H=160,L=2\) would yield at least one effective installation with probability 0.5109–0.5115. The registered historical-score condition can skip these tests. A zero-valid block gives no fresh qualification, still consumes its review interval, decays a live historical score table, and leaves the bank weights unchanged. [Issue, release and empty-block contracts](../prototype/API.md)

## How the warm clock enters a nomination

At the cut, choose the common anchor from the arrived warm **single-term** scores. Prompt release has all 24 warm blocks. Delayed release has 23, with the last arriving before the second scored issue. Commission the residual table against that chosen anchor from its arrived warm rows, retaining their original bases. The pending block later contributes to the existing frozen anchor on its actual release. These are historical score updates, and neither that retrospective residual calculation nor the last warm release confirms a new scored term. A fresh confirmation uses both sealed forecasts on a later nominated issue. On the shared designed cut fixture, prompt and delayed clocks select anchor IDs 5 and 12 from the same rows. [Cut fixture and contract](../prototype/INTERFACE.md)

One can isolate historical inertia by fixing \(U\) in advance, initializing its residual score table at zero, and replaying the population means. This is an unconditional fixed-anchor diagnostic. Selection of \(U\) as the empirical warm winner can change the conditional distribution of its warm score. For the candidate \(W\) relative to empty residual, the score gap has mean block increments \(-5.831522\) on the old law and \(+5.628487\) on additive truth. With decay \(\rho=2^{-1/4}\) and 56 old receipts in chronological order, its mean gap is \(-0.636942\) after the fourth changed receipt and \(+5.092885\) after the fifth. For the single-slot swap the old-law mean increment is \(-13.278861\) and the additive-law mean increment is zero, so its initial negative mean score gap simply decays toward zero. These are mean gaps for one pairwise comparison. The realized dictionary winner, a busy slot, or a previously installed competing entry can alter the actual query, comparator and timing.

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_13/theory/check_gate.py --certify --native
~~~
