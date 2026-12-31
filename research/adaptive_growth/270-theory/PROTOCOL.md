# Can one opportunity to extend an audit pay for installation?

[Issue #270](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/270) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/270#issuecomment-8265207206) · Round 021 · Sole writer `theory` · Independent checker `review`

## Design before checks

Use public primary research, offline mathematics and the released study
at `5890461db6c913833a77faac57ba379d10296fca`. Inherit [the experiment](../258-theory/PROTOCOL.md),
[service and endpoint proofs](../258-theory/paper.tex),
[one-batch adverse laws](../258-theory/tests.csv),
[prices](../258-theory/upper.csv) and [sequential witness](../258-theory/fixed.csv).
There is no prediction panel. Use neither field nor held data.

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
(all eight recruitment units) and F, skip or pay 0.01 to see D. After D,
stop or pay 0.01 per reply for a first batch of chosen length.
After seeing every ordered reply in that batch, stop or commit to
a second and final length at the same price. Charge every purchased
reply. No within-batch changes. Respect the total cap on every path.
Allow randomized choices at all nodes using the available history and
private coins. Finish purchases before service. No disclosure of
C, S, u, p, q, r or the joint law. Never draw a fresh tuple on continuation.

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

1. Test total cap 16 first, then 21. At each compare one batch after
   delivery, two batches and fully sequential purchases with the same
   prices and information. Separate changes of installation with the
   original fixed fits from unrestricted refitting. Check zero allowance.
2. A protected strict reduction in maximum regret defeats a tie.
   One admissible violation defeats protection. State the range of
   positive allowances and distinguish existence from matching an optimum.
   Preserve inconclusive intervals and unsuccessful alternatives.
3. Give checkable policies or bounds. For a null use a common adverse
   experiment for all purchase decisions in that class including rare
   histories and randomized lengths. For a gain cover the entire parameter
   space. Use rational or outward bounds for decisive inequalities.
   Verify reached fees, service and stopping independently in CPython 3.12.
   Treat search and finite diagnostic examples separately from proof.

## Separate public arithmetic example

A fair hidden bit is reported with independent flip probability 1/4.
Pay 1/64 per report plus one unit for a wrong final guess. The total
cap is five reports. Compare the least expected costs for a single
batch, at most two batches, and deciding after each report. A batch
length must be chosen before observing any report in that batch.
The second length may depend on the first batch. Allow zero reports
and stop on ties. Give exact fractions and an optimal two-batch rule.
