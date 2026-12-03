# The price of confirming a true replacement on delayed labels

On the registered replacement law, an old \(+1\,AB\) correction costs **13.27886052 expected nats per 64-row block** relative to the true \(-1\,CD\) correction. A fresh head-to-head test of these two fixed terms passes with probability **0.983381237474**. Even at this power, a test issued at the shift cannot change the model served until its block arrives. If its nomination first needs a changed block's labels, the clock runs once to enable a nomination and again to confirm it. [Round contract](../BRIEF.md) · [Numerical and timing checks](check_delay.py)

## Earliest query and first corrected issue

Let \(s\) be the first changed issue and \(L\) the receipt lag in whole blocks. Before issuing \(t\), the engine receives \(t-L\), settles a due review, updates the score table, and may open one new review. The test block itself is served entirely by its incumbent. Under \(L=2\), the intervening issue is also served by the incumbent while the test remains pending. The next nomination may use the same issue on which a preceding review closes. [Release and issue interface](../prototype/INTERFACE.md)

| When the true nominee first becomes available | Lag | First true query | Earliest corrected issue if it passes | Stale issues after change |
| --- | ---: | --- | --- | ---: |
| Known or guessed at \(s\), idle slot | 1 | \(s\) | \(s+1\) | 1 |
| Known or guessed at \(s\), idle slot | 2 | \(s\) | \(s+2\) | 2 |
| Needs first changed receipt, idle at that receipt | 1 | \(s+1\) | \(s+2\) | 2 |
| Needs first changed receipt, idle at that receipt | 2 | \(s+2\) | \(s+4\) | 4 |

Before \(s+L\), the old and changed experiments supply identical distributions of received labels, and their available covariates have identical laws. A policy can guess the right pair then, or even have it pending from before \(s\). Such a pre-change probe can install earlier on its own pre-change evidence. The table conditions on an unchanged incumbent and no earlier qualifying pending probe. Only a nomination based on a *changed outcome* must wait for \(s+L\). Directly serving a known replacement bypasses confirmation and is the oracle used to price these stale issues.

## Power of the prescribed swap

Write \(h=\pm0.4+0.65z_{\rm anchor}\), \(U=z_Az_B\), and \(V=z_Cz_D\). The two disjoint parities are independent fair signs, independent of \(h\). The old and true logits are \(h+U\) and \(h-V\). On half of rows the two probabilities agree and the log likelihood ratio is zero. Otherwise set \(a=-V\), orient the binary label toward \(a\) (use \(Y\) if \(a=1\), \(1-Y\) otherwise), and put \(x=ah\). Conditional on disagreement, \(x\) is uniform on \(\{\pm0.25,\pm1.05\}\). The oriented label \(W\) has probability \(\sigma(x+1)\) under truth and \(\sigma(x-1)\) under the incumbent. Its log likelihood ratio is

\[
 X=(2W-1)-\operatorname{sign}(x)\,d_{|x|},\qquad
 d_t=\log(1+e^{t+1})-\log(1+e^{t-1})-1 .
\]

This gives nine one-row atoms including the common forecast. Convolve their masses 64 times on three integer coordinates. Every total has the form \(A-Bd_{0.25}-Cd_{1.05}\), so no binning of the log likelihood ratio is needed. Adding the masses whose value is at least \(\log 10\) gives \(\pi=0.983381237474\). The mean \(E[X]=0.207482195647\) nats is the rowwise Bernoulli KL divergence averaged over covariates. Write \(K=64E[X]=13.278860521377\). The checker also enumerates three rows directly in the original signs and labels. A 40-decimal interval check on the nine atom weights and a positive-sum roundoff bound give absolute error below \(10^{-12}\) for the computed power. The nearest occupied lattice value is \(0.00012244\) nats from the threshold.

These are unconditional fresh-block quantities beneath the specified independent-row law. Conditioning on a particular future feature panel, changing the pair, dropping rows, or retaining a different incumbent generally changes both numbers. The expected difference of the two **issued marginal log losses** is \(K\) by linearity. The power calculation also uses independence between rows to obtain the 64-fold convolution. [Earlier panel scoring distinction](../../round_05/theory/MARGINALS.md)

## Rejections, occupancy and a finite horizon

Prescribe the same true challenger at its first issue \(s+\delta\). Assume that after each rejection it is immediately nominated again, that only one review can be pending, and that the old term remains served until the true term qualifies. Independent future blocks make the number \(N\) of tests to first pass geometric with success probability \(\pi\). Test \(j\) is issued at \(s+\delta+(j-1)L\). Its whole block and the intervening \(L-1\) blocks were already issued when its result arrives. The first corrected issue is \(s+\delta+LN\). For instance, reject once and then pass from \(s\). Under lag two the tests open at \(s,s+2\) and the first corrected issue is \(s+4\). Intervening observations cannot open an overlapping review.

With \(H\) changed issues indexed \(0,\ldots,H-1\), put \(r=1-\pi\). The mean count of stale issues, including all stale test blocks, is

\[
 E[\min(H,\delta+LN)]=\min(\delta,H)+
 \sum_{u=0}^{(H-\delta)_+-1}r^{\lfloor u/L\rfloor}.
\]

Multiply this count by \(K\) to obtain expected excess loss over serving the true term from the change. Whether the incumbent serves a block is known before that independent block arrives, so its expected contribution is \(K\) times its probability of being stale. A rejected test block conditioned on rejection need not itself have mean \(K\).

For \(H>\delta\), only \(m=\lfloor(H-1-\delta)/L\rfloor\) test results could affect a scored issue. The probability of never serving the true term inside the horizon is \(r^m\). On those paths one final probe is pending after the last issue. Its terminal qualification has probability \(r^m\pi\), counting paths from the change. It installs nothing for that completed horizon. If \(H\le\delta\), no test opens. When \(H\) tends to infinity the mean stale count tends to \(\delta+L/\pi\).

| Prescribed schedule over the registered \(H=160\) changed issues | Mean stale blocks | Expected excess nats |
| --- | ---: | ---: |
| \(L=1,\ \delta=0\) | 1.016899613 | 13.503268128 |
| \(L=2,\ \delta=0\) | 2.033799226 | 27.006536255 |
| \(L=1,\ \delta=L\) | 2.016899613 | 26.782128649 |
| \(L=2,\ \delta=L\) | 4.033799226 | 53.564257298 |

## Why the registered search can take a different time

Let \(\Delta=S_{\rm new}-S_{\rm old}\) and \(\rho=2^{-1/4}\). When a released block has stored-forecast advantage \(D_j=L_{\rm old}-L_{\rm new}\), the common base cancels and \(\Delta_n=\rho^n\Delta_0+\sum_{j=1}^n\rho^{n-j}D_j\). For the controlled law \(E[D_j]=-K\) before the change and \(+K\) after it, by exchangeability of the old and new logits. For the continuing score table, after all 24 warm and 32 old scored blocks have arrived, the unconditional mean gap following \(n\) changed receipts is

\[
 E[\Delta_n]= K\,\frac{1-(2-\rho^{56})\rho^n}{1-\rho}.
\]

It is \(-15.78828649\) at three changed receipts and \(+0.00254701\) at four. With an infinitely long old mean history it would tie at four and first become positive at five. These are signs of a **mean pairwise gap**. A realized ranking can cross sooner, cross later, or select any of the other dictionary entries. The checker constructs actual binary blocks with deterministic gains \(-16\) then \(+16\) to show that a true replacement can win every new head-to-head block yet remain below the incumbent's historical score through three changed receipts.

If the first eligible changed receipt is number \(n\) and the slot is idle, the earliest query using it is \(s+n-1+L\), and the earliest installation is \(s+n-1+2L\). A pending wrong probe can occupy the slot even after the true entry reaches the top. Given an already pending issue \(v<t\) at prospective query time \(t\), its release at \(v+L\) can add up to \(L-1\) further issues of waiting on that occasion. If it installs, the next review has a different incumbent. Repeated alternate nominations, gaps below the rounded strict score threshold and a failed fresh review can all extend the wait. The prescribed-swap table holds the candidate and incumbent fixed precisely so these effects are excluded from its price. The actual policy's downstream effects require its issuance and release ledger. [Registered nomination conditions](../BRIEF.md)

A designed native example makes the occupied slot visible. Use one pair with its four offsets, base \(1/2\), product \(+1\) on every row, 24 warm and 32 scored blocks of 64 successes, then failures from issue \(s\). The incumbent at \(s\) is \(+1\). With \(L=1\) the engine tests \(+0.5\), empty, \(-0.5\), and \(-1\) at offsets \(3,4,5,7\) from \(s\), then first serves \(-1\) at \(s+8\). With \(L=2\) it tests \(+0.5,-0.5,-1\) at offsets \(4,6,8\), then first serves \(-1\) at \(s+10\). At \(s+5\) under \(L=2\), empty has the best historical score, but the \(+0.5\) review still occupies the slot. A second native fixture forces a rejection, an immediate retry on closure and either an installation or a terminal qualification depending on the horizon. Both fixtures use the production release/issue interface and synthetic cases separate from the study. [Native checks](check_delay.py)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_12/theory/check_delay.py --certify --native
~~~
