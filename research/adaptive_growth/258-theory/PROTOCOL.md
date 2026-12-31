# Buying audit replies one at a time

[Issue #258](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/258) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/258#issuecomment-8263818055) · Round 020 · Sole writer `theory` · Independent checker `review`

## Design before checks

Use public primary literature, offline mathematics and released evidence on
`b4dadaab28d9b277d663129d884df8109a066fd1`. Keep the [single-record experiment](../246-theory/PROTOCOL.md),
[service derivation](../246-theory/paper.tex), [advance test](../246-theory/prices.csv),
[free control](../246-theory/scores.txt), [ordered laws](../246-theory/endpoints.csv),
[mixture](../246-theory/mixture.csv), [truthful selective control](../198-theory/certificate.csv),
[unaided baseline](../101-theory/certificate.csv) and [informed value](../77-theory/README.md).
No held inputs, field data, forecasts or settlement. Integrate laws or
certify bounds. There is no prediction panel.

Nature chooses p in {5/8,7/8}, q in [0,1] within 1/4 of p and retention
r in [0,1]. Two devices are independent. Each draws a calibration source
X with probability q and Z otherwise, retains it for service with probability
r or redraws once from q. Each triple has fresh independent fair signs X,Z,
and Y copies the selected sign with independent flip probability 1/8.
Vote 0 on X = Z, otherwise +1 on X match and −1 on Z match.

The historical device supplies one clean ordered pair C of calibration and
service votes. Draw one delivered pair D and one binary warning F. Keep
both delivered marginals including zeros. Write S = 1{C ≠ D}. At each law
require P(S = 1) = 1/16, P(F = 1 | S = 1) = 3/4 and P(F = 1 | S = 0) = 1/8.
Fix a function u(C,D,F) in [0,1/4] with conditional mean 1/10 in **each**
true status. Given this exact tuple, replies independently flip S with
this same probability. No fresh hidden variable for choosing u inside a
tuple. One law and function apply to every count, before current probes
and private coins. No dependence on the current device.

After the two ordered raw current calibration triples sharing a source
(all eight recruitment units) and F, skip or pay 0.01 to see D. Decide
after observing D whether to pay 0.01 for one reply. After each reply
stop or pay 0.01 for the next. All fees accrue on the paths reaching
them. Permit private randomization, all raw histories and unbounded
stopping times with finite expected spend under each admissible law.
No direct disclosure of C, S, u, historical raw signs, p, q, r or the
law. Finish purchases before service. No new tuple on continuation.

Before seeing service signs choose a single input or install both for 1/2.
Charge 1/32 per second read. Check optional and mandatory use. Include
actual squared losses over 64 requests sharing one service source with no
outcome feedback. First reads, computation, storage and fitting are free.
Break single ties fairly and decline purchases, extra reads and installation
on ties except for specified lotteries. Average selection, fees, service
and coins above the realized-source oracle before maximizing over populations
and laws at each r. Require this worst bill at each r to be within ε above
the separately maximized unaided bill. Compare maximum regret against the
same informed late benchmark.

## Decision and falsifiers

- At the stated prices compare unrestricted stopping and a cap of four
  replies with the optimal nonbuyer having the same warning. Compare the
  released advance count lottery class and free disclosure. Test whether
  choosing a count once after seeing D suffices. Distinguish changing
  installation with fixed fits from refitting with the original
  installation and both reads on installation. Check zero allowance.
- A feasible protected strict gain defeats a null. One violating law
  defeats a protection claim. State the range of positive ε and prove
  beyond a grid. Use one common experiment across all purchase choices
  in a lower bound. Account for rare histories and justify any finite
  reduction for unrestricted stopping. Report any gap.
- With CPython 3.12 check ordered laws, all error and warning budgets,
  reached fees, stop and continue values, both endpoints and the link
  to interior protection. Use exact or outward bounds for decisive
  inequalities. Separate exploratory searches from proofs.

## Public arithmetic check

    A fair hidden bit is observed through independent flips of probability
    1/4. Pay 1/32 per reply and loss 1 for an incorrect terminal guess.
    At most three replies are available. Find the minimum expected total
    cost if stopping is allowed after every reply, including before the
    first. Compare the best count chosen before any replies. This is a
    separate finite example.
