# A returning feature that the square schedule misses twice

On the following one-route stream, the square-sweep bank and warm-fixed bank begin with the **same three trained residents**. Through 6,144 scored visits the square bank incurs at least **598.2795 more expected nats** than the fixed-three bank with sharing, while paying for **2,496 additional challenger forecast/update pairs**. The loss comparison uses the actual five-offset Bayesian side predictors throughout. The schedule, roster transitions and priors follow the [model interface](../prototype/API.md). This is a constructed counterexample separate from the [registered simulation](../prototype/PROTOCOL.md).

## Stream and forced eviction

Use \(J=16,\ B=64,\ C=1{,}024\), a single route, and feature IDs \(0,\ldots,15\). During 384 warm rows let the labels alternate, set \(X_0=X_1=X_2=Y\), use base \(1/2\), and set the other features to zero. The highly predictive features 0, 1 and 2 fill both initial rosters. One can generate the correlated columns and labels from the same alternating exogenous bit, with all columns available before each prediction.

| Deployment visits (inclusive) | Base | Features and labels |
|---|---:|---|
| 1–192 | \(1/2\) | Continue the warm sequence. |
| 193–256 | \(1/2\) | \(X_0=0\), \(X_1=X_2=X_3=Y\) alternate. Remaining features are zero. |
| 257–2048 | \(10^{-6}\) | All features and labels are zero. |
| 2049–3072 | \(1/2\) | Draw \(X_0\) independently fair on each visit. Independently set \(Y=X_0\) with probability \(r=\sigma(2)\), otherwise \(Y=1-X_0\). Remaining features are zero. |
| 3073–5120 | \(10^{-6}\) | All features and labels are zero. |
| 5121–6144 | \(1/2\) | Repeat the independent pulse law above. |

The first three windows skip resident IDs. In window 193–256, feature 0 gives the same side on every visit. The product of its Bayesian predictive probabilities on 32 successes and 32 failures is a mixture of fixed-probability likelihoods, each at most \(2^{-64}\). Features 1 and 2 continue to give the correct side every visit. Their previously trained sign-aligned posteriors give each matching label probability strictly greater than \(1/2\). Thus 0 is the unique weakest resident. The cold shadow for feature 3 puts \(1/25\) prior mass on its signed pair \((-2,+2)\), so its log-likelihood advantage over 0 is at least \(64\log(2r)-2\log5=33.01915>\log10\). The square policy must replace 0 with 3 after visit 256. The fixed policy retains 0 and keeps updating its side tables.

Every subsequent square probe lies in a quiet interval. With \(b=10^{-6}\) and \(Y=0\), every possible five-offset forecast has loss between zero and \(\delta=\log[1+e^2b/(1-b)]=0.00000738904\), including mixtures. A whole window offers at most \(64\delta<0.000473\) nats of advantage. Even the probes of ID 0 at 1025–1088 and 4097–4160 cannot meet the threshold. The two pulses occupy separate gaps between sweeps. Feature 0 is absent on every one of their 2,048 forecasts.

## Price of the retained Bayesian head

Use as a common reference the signed-offset expert for feature 0, predicting \(\sigma(\operatorname{logit}b+2(2X_0-1))\) on **every** row. On visits 1–192 it assigns probability \(r\) to each label, the largest possible for any bank at base \(1/2\). On 193–256 the square bank can gain at most 64 nats against it, since the reference gives probabilities \(r,1-r\) to 32 labels each and every bank gives at most \(r\) to each label. The remaining 3,840 quiet visits offer at most \(3{,}840\delta\) nats of gain. On each pulse the label is conditionally fair given the past and the square policy's currently inspected features. Its expected loss is at least \(\log2\), whereas the reference incurs \(h(r)\), with saving \(I=\log2-h(r)=0.3278133255\).

The fixed-three bank initially assigns mass \(1/6\) to feature 0. On each warm side, the correct extremal offset maximizes likelihood and has posterior mass at least \(1/5\). Thus the continuously updated Bayesian side head gives at least \(1/25\) times the reference likelihood, over the *whole* deployment. To lift this to the fixed shared mixture, take the path remaining in feature 0 at all 95 transitions affecting later predictions. Its stay probability at each transition is \(0.95+0.05/6\). Its full comparator penalty is at most \(K_3=\log150-95\log(0.95+0.05/6)=9.053799\) nats. This argument includes all labels on which the retained head continued learning between pulses. It neither freezes the head's predictions nor restarts it at recurrence. Combining the full-horizon inequalities gives

\[
 \mathbb E[L_{\rm square}-L_{\rm fixed3,share}]
 \ \ge\ 2048 I-64-3840\delta-K_3=598.279518\ldots .
\]

## Work and an append-once comparison

Both three-resident arms pay \(3\times6144=18{,}432\) resident forecast/update pairs. Each of the square policy's three sweeps probes 13 nonresident IDs for 64 visits, adding \(2{,}496\) pairs and 39 reviews. The fixed bank has zero challenger pairs. It shares the warm ranking and has no privileged feature selection in this example.

The registered square append-once policy also admits 3 after visit 256 but keeps feature 0, then ceases search. Its actual candidate work is \(3(256)+4(5888)+64=24{,}384\) pairs, 3,456 above the replacement policy. It incurs just one share transition affecting the retained head, with stay probability \(0.95+0.05/8\). Substituting \(K_4=\log150-\log(0.95+0.05/8)\) in the display gives a **602.277945-nat** lower bound on the expected advantage of append-once over square replacement. With an externally chosen linear price \(\lambda\) nats per extra pair, \(\lambda<602.277945/3456=0.1742702\) suffices for this append to pay. This bound excludes storage, feature construction and wall time. The fixed-three arm wins on both expected loss and pair count here.

Materializing all 16 bits centrally leaves the loss proof intact for the specified learner, whose predictor uses the three residents and whose reviews are idle on both pulses. An unrestricted baseline or separate screen that reads \(X_0\) could use the association. Its feature accesses, state and scoring work belong to that comparison. A returning feature which stayed resident would also escape this obstruction. [Proposal and access assumptions](../../round_06/checks/turnover.md)

## Finite replay

From the project root, run the two commands below to check the theorem arithmetic and the four production arms. The replay checks cumulative loss, both sides of each forecast/update pair count, reviews and every admission. [Executable check](check_fixed_pulse.py)

```sh
python3 -B research/growth_coordination_20261120/round_07/theory/check_fixed_pulse.py
.venv/bin/python -B research/growth_coordination_20261120/round_07/theory/check_fixed_pulse.py --replay
```

For a numerical check, use the chronological rows above in \(\texttt{warm_root}\) and \(\texttt{SearchBank}\). In each alternating phase use the one-based visit number modulo two for the label. On pulse rows only, draw \(X_0\) by \(\texttt{getrandbits(1)}\) from Python \(\texttt{random.Random(20261121)}\), followed by one \(\texttt{random()}\) draw for the match event. Call forecast before update once per row and sum binary log loss. The sequential production implementation gave the following totals. [Model code](../prototype/search_bank.py)

| Arm | Cumulative loss (nats) | Candidate pairs | Challenger reviews |
|---|---:|---:|---:|
| Square, three residents, share | 1,454.336691 | 20,928 | 39 |
| Fixed warm three, share | 752.081552 | 18,432 | 0 |
| Square, append once | 752.616443 | 24,384 | 1 |
| Dense, three residents, share | 781.834614 | 23,552 | 80 |

Both square search arms admitted 3 at visit 256. Replacement evicted 0; append kept it. Dense replacement also evicted 0 at 256, recovered it at 2112 after a fresh block, and retained it through the second pulse. Its observed saving over square replacement was 672.502077 nats at 2,624 extra pairs, or 0.256289 nats per extra pair on this path. This seed checks the accounting and gives a finite same-width schedule comparison; the expected-loss bounds above use the specified random pulse law.
