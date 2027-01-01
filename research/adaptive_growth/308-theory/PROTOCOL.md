# Three labels with independent coins

[Issue #308](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/308) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/308#issuecomment-8280030393) · Offline round 024 · Sole writer `theory` · Independent checker `review`

## Freeze before testing

Use public primary literature, fresh offline calculations and released work
at `6ac405c64ee49ece83f59b979d7dd96a3b13a891`. Keep the [experiment](../296-theory/PROTOCOL.md)
and [objective](../296-theory/paper.pdf) of #302 subject to the change in
coordination below. Check the [shared-coin rule](../296-theory/RULE.md)
and the [binary control](../283-theory/README.md) with their released
tables. No field or held inputs. There is no prediction panel.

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
reply. No within-batch changes. Respect a total cap of 16 on every path.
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

## Independent coins

Both stages know both ordered raw probes, the warning F and whether the
record was purchased. On a skip there is no digit. After purchase the
buyer compresses the entire paid history into one digit with at most
three values. Service has its own fresh coins independent of the buyer.
There is no shared random seed, plan index, length, stopping time, spending
or other channel for private or paid information. The buyer may use all
observations available when committing to each batch. Service plans may
use the common observations, the digit on purchase and their own coins
for label-specific fitting, input choice, installation and optional
reads. Check mandatory use too. Allow selective purchasing on the raw
probes and warning. Nature knows the strategies and cannot see the coins.

## Decision and falsifier

Compare the best nonbuyer, binary and three-label rules with independent
coins, and the released shared-randomness comparison. A legal construction
with certified strict improvement for every positive ε proves sufficiency.
One admissible violation defeats the proposed guarantee. A matching lower
bound for any positive ε refutes sufficiency and must cover coordination
from raw observations, selective purchase and all private randomization.
Failure to reproduce one shared lottery or to find a numerical witness
is inconclusive. Check zero allowance and preserve ties. Keep actual costs
on all paths. Verify decisive inequalities exactly or outwards and check
independently in assertion-enabled CPython 3.12.

Test whether a statistic of the common raw probes can coordinate a small
number of service menus and allow several private purchase trees per
menu. Any such use must establish the law of the statistic, including
after selection, for the entire allowed experiment. Prices and the
benchmark are fixed even if that approach fails.

## Separate public arithmetic check

Two parties see the same uniform symbol in {0,1,2,3}. A buyer privately
randomizes whether to buy as a function of the symbol. Both parties see
that decision. On purchase they must agree on a choice A, B or C by
a deterministic function of the symbol alone. Conditional on purchase,
the choice probabilities must be 5/9, 1/3 and 1/9 respectively. What is
the largest possible purchase probability? Give an exact construction
and a proof of optimality.
