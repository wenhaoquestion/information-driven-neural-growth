# The same fresh validation can favor either search on the next issue

A correctly commissioned pair can produce a child whose original forecasts and validation gains match a different triple selected by flat search. On the constructed history below, the served-parent rule saves **11.460008 nats** on the next independent 64-row block under the shared-child law and costs **11.460008 nats** under the disjoint law. Both laws give the observed history the same positive probability. These are conditional next-issue risks for fixed states. The examples use the registered 12-sign law, the ordinary four-release search and the original gate. [Protocol](../BRIEF.md) · [Native head](../prototype/generator_head.py) · [Executable witnesses](check_counterexamples.py)

## Correct warm pair, two different explanations

Take independent fair signs \(z_0,\ldots,z_{11},e\) and base logit \(h=0.4e+0.65z_3\). Set the hidden pair and signed triples to
\[
 U=z_4z_5,\qquad V=-z_2z_4z_5,\qquad F=-z_0z_1z_2 .
\]
This assigns the protocol's five distinct interaction coordinates to \((4,5,2,0,1)\). The shared law adds \(V\) to \(U\) and the disjoint law adds \(F\). The order is a relabeling of the registered coordinate construction.

Every block has 64 valid rows. Issues 0–47 repeat 32 specified sign vectors and their negatives, take \(e=-z_3\), and have label \(1\{U>0\}\). Both clocks commission \(+z_4z_5\). A signed triple changes sign between mirrored rows while their labels and \(U\) agree. Their summed loss around \(U\) increases with the absolute odd logit contribution. The initial magnitude is 0.25. Adding any allowed signed coefficient leaves its magnitude at least 0.25. Thus no triple has a strictly better historical score on those panels.

From issue 48 onward, copy coordinates \(z_4,z_5\) into \(z_0,z_1\) on each row. Keep the original labels through issue 55 and use \(1\{V>0\}\) from issue 56, the registered change. On every changed row \(V=F\). The two hidden laws therefore give identical probabilities even for the particular validation labels. Each prescribed input vector and each prescribed label has positive probability under the original independent draws. No eligibility or test uses the hidden names. Flat search breaks its rounded historical ties toward the earlier physical tuple \((0,1,2)\). Served-parent search chooses \((2,4,5)\), and ranked-generator agrees because the commissioned pair is nonempty.

| Release delay | First nomination → first service | Observed gain, empty → half | Next nomination → first service | Observed gain, half → full |
|---:|---|---:|---|---:|
| 2 | 58 → 60 | 14.539548 | 60 → 62 | 11.495085 |
| 1 | 57 → 58 | 14.539548 | 58 → 59 | 11.495085 |

Both columns of gains are the same for the three heads. The next table draws a fresh independent input block at first service, conditional only on the already fixed history and state. It sums Bernoulli cross-entropy exactly over the 8,192 exogenous-and-feature cells and reports expected total nats for 64 rows. The enumerated population uses the unconditioned input cube at that issue, so the two original feature columns can disagree there.

| Continuing law | Anchor only | Parent, half | Flat, half | Parent, full | Flat, full | Parent minus flat, full |
|---|---:|---:|---:|---:|---:|---:|
| \(U+V\), shared | 37.831781 | 33.578980 | 39.308984 | 32.203295 | 43.663303 | −11.460008 |
| \(U+F\), disjoint | 37.831781 | 39.308984 | 33.578980 | 43.663303 | 32.203295 | +11.460008 |
| \(U\), stationary | 35.288494 | 36.765697 | 36.765697 | 41.120015 | 41.120015 | 0 |

The stationary law also assigns positive mass to this same particular history. Its correct incumbent at the first review was \(U\). Both heads then approved an unnecessary half child and behaved identically on validation. Serving the full child on a new stationary block costs 5.831522 nats relative to the correct pair alone.

## Empty warm anchor, nonempty ranked generator

In a second possible history, take 32 rows at each sign \(s\in\{-1,1\}\). Set every coordinate to \(s\), \(e=-s\), and \(Y=1\{s<0\}\) on each issue. Every pair is the constant +1. The balanced labels and opposite base logits make zero the unique best constant shift by convexity. Among nonzero shifts the two half magnitudes tie, so the first ranked signed pair is \((0,1,-0.5)\). The served-parent head has no legal child. The ranked-generator and flat heads both choose \(F\), gain **28.100378** nats on the issue-24 review and first serve \(F\) at issue 26 or 25 under the two respective clocks.

In the original stable phase the ranked predictor's population loss on a fresh block is 48.567354 nats versus 41.745572 for the empty served-parent predictor. If the patterned history persists through the disjoint change, the same two frozen states have losses 37.831781 and 42.470007 on fresh disjoint-law inputs. Thus the cost of allowing the nonserving generator changes sign with the phase. Both states still omit \(U\).

## Repeated false approvals are possible under stationary labels

Condition on the correct commissioned anchor \(U\). Use the fully specified 64-row input panel from issues 0–47 above. On one forcing block set every label to agree with \(-z_2z_4z_5\), and on a second block agree with \(+z_2z_4z_5\). Enumerating empty and all 880 signed flat residuals gives a unique best residual of the indicated sign. It beats even the runner-up by **11.495085** or **11.309847** nats per block, respectively. Each margin exceeds \(\log 10\) and also holds within the served-parent library. Under stationary IID \(U\) truth, the base-10 logarithms of the exact probabilities of these particular ordered input-and-label blocks are −273.449202 and −273.014908. Each includes all 13 independent sign draws per row.

To force either signed residual from any previous state, start repeating its block at issue \(j\). At \(j+L+3\) the entire four-release history consists of forcing panels. A review already pending just before that issue must release by \(j+2L+2\). As soon as the head can rank, it either already serves the winner or nominates it. The latter review passes with the margin above by \(j+3L+2\). Once installed, the winner stays throughout the run. Thus \(3L+3\) consecutive copies suffice. The checker also drives each native head through four alternating runs at each delay.

For an indefinitely continued IID stationary stream, take disjoint windows consisting of one such run of each sign. Each prescribed window has the same strictly positive probability, independently across windows. Almost surely infinitely many occur. Each contains a change between two false signed residuals. The finite-horizon statement is only positive probability, and these particular forcing windows are extremely rare. The usual conditional false-approval bound on one fresh test with the true incumbent remains compatible with eventual departures over repeated opportunities.

The checker directly recomputes discounted warm rankings, all historical candidate losses and held-forward gains, then checks the released native forecasts, nominees, gains and effective issues for 16 paths. It reads no registered seed or public records.

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_16/theory/check_counterexamples.py
~~~
