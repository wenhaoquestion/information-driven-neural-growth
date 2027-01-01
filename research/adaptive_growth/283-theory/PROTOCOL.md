# Can an advance choice of predictors replace refitting?

[Issue #283](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/283) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/283#issuecomment-8276994692) · Offline round 022 · Sole writer `theory` · Independent checker `review`

## Freeze before testing

Use public primary literature, offline mathematics and released research
from `df04b261c139fc503c4996659d95ff707809c18c`. Retain the [experiment](../270-theory/PROTOCOL.md),
[service and lower-bound argument](../270-theory/paper.tex),
[ordered endpoint laws](../270-theory/tests.csv), [original price test](../270-theory/prices.csv),
[batch rule](../270-theory/buy.csv), [terminal decisions](../270-theory/fits.csv)
and [unrestricted-fit certificate](../270-theory/certificate.txt).
No field or held data. There is no prediction panel.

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

## Preselected class

Before the probes, warning and delivery, choose a pair of maps and
a contingent policy. Orient the service coordinates by the current
probe evidence as in #275. The single map takes one selected sign
to c times that sign. The dual map sends two ordered signs to their
linear combination with coefficients a and b. These exhaust odd maps
under simultaneous sign reversal. Use the same single map on either
selected coordinate and allow the better ordering for the dual.
Allow arbitrary real coefficients. To include the original fits,
the advance pair may specify coefficients separately by current
probe magnitude, with exchange of X and Z reversing the preferred
coordinate. It is fixed across warnings, purchases, delivered votes
and reply histories. No extra report-dependent inputs or adjustment
to its outputs. Allow any mixtures over pairs and contingent policies
drawn before observation. Nature knows the strategy, never the draw.

Allow history-dependent single selection and installation. Charge
all actual reads. With optional use, one read invokes the single map
and two invoke the dual. The first observed sign may inform a read
decision. Test both mandatory and optional use. For a lower bound
one may relax advance restrictions in the buyer's favor, stating
which extra choices are granted.

## Decision and falsifier

At the same charges and cap 16 reproduce the original fits and the
unrestricted refitting comparison, and test the best advance pair.
A protected strict gain defeats necessity. One admissible violation
defeats protection. A null must handle the entire pair class, private
mixtures and rare branches with one common adverse experiment.
A failed numerical search is inconclusive. Give a checkable policy
or adverse bound and the range of positive ε. Include zero allowance.
Decline tied purchases and extra reads, prefer no installation on
ties except specified lotteries, and use the shorter tied batch.
Check decisive inequalities exactly or outward, verify separately
in CPython 3.12 and distinguish proof from search and finite examples.

## Separate public arithmetic example

A score V takes values 0, 1/3, 2/3, 1 with probabilities 1/8,
3/8, 3/8, 1/8. Fix two real numbers before observing V. After
seeing V use either number as the estimate, paying squared error.
What is the least expected loss? If using the larger number costs
an additional 1/20 each time, what is the new optimum? Include
randomized advance choices. Give exact fractions.
