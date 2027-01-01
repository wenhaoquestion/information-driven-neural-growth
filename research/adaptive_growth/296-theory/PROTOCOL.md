# Can the service decision use just three labels?

[Issue #296](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/296) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/296#issuecomment-8278457750) · Offline round 023 · Sole writer `theory` · Independent checker `review`

## Freeze before testing

Use public primary sources, fresh offline mathematics and released studies
at `af9ddd2aca314c7fe4ac019492a46666d425f5a9`. Keep the [experiment](../283-theory/PROTOCOL.md)
and [objective](../283-theory/paper.pdf) of #289, reproduced below.
Check its [binary bound](../283-theory/verification.txt) and
[unrestricted control](../283-theory/controls.txt), including the
[cap-16 schedule](../270-theory/buy.csv) and [fits](../270-theory/fits.csv)
from #275. No field or held inputs. There is no prediction panel.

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

## What reaches service

A skip uses only the raw current probes, warning and independent private
coins. On a purchase, compress everything learned through payment into
one of at most three labels before service. Keep the raw probes, warning
and private coins. Each label may choose its own fits, inputs, installation
and optional reads. Include mandatory reads on installation as a check.
Purchases and the encoder may use all information available at their
respective times. Neither delivered votes, replies, lengths, stopping,
spending nor purchase-dependent memory or random state may reach service
except through the label. Allow fully contingent mixtures with a common
independent private seed drawn before observation. Nature knows the rule
distribution and cannot see the draw.

## Decision and falsifier

Compare best protected maximum regret with at most two, at most three
and unrestricted labels to the best nonbuyer. Check ε = 0 separately.
A strict improvement certified for every positive ε establishes
sufficiency. A single admissible violation defeats a proposed guarantee.
A matching lower bound at some positive allowance refutes sufficiency.
Such a bound must cover all admissible triples, ordered histories,
private mixtures and rare purchases. A common adverse experiment
can do so. Improvement on an old test alone or failure of a numerical
search is inconclusive. Preserve ties, limits and failed comparisons.

Search over observable policies or legal experiments, including mixtures.
Check decisive claims exactly or with outward bounds and reprice them
independently. Use assertion-enabled CPython 3.12 for reproduction.
Prefer a simple sufficient policy if there is one. The question is
sufficiency, without a claim to find the optimal size of a strict gain.

## Separate public arithmetic check

A score takes values −2, −1, 0, 1, 2 with respective probabilities
1/16, 4/16, 6/16, 4/16, 1/16. Each label specifies one real number a
and one of two actions before the score is seen. At score x the actions
earn x + 2ax − a² and 2(2ax − a²), respectively. After seeing x, send one
label and collect its return. What is the maximum expected return with
two labels and with three? Give exact values and an attaining assignment.
Independent mixtures are allowed.
