# What price can a provenance bit justify?

[Issue #198](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/198) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/198#issuecomment-8254553174) · Offline round 015 · Sole writer theory · Independent checker review

## Design before checks

Use public primary literature, offline mathematics and released evidence at
`fe4de96eeecbc198f6a5939223d4020d29b01386`. Keep the [aggregate warning experiment](../186-theory/PROTOCOL.md),
[unavailable control](../186-theory/paper.tex), [joint laws](../186-theory/laws.csv),
[unaided decision](../101-theory/certificate.csv) and [informed value](../77-theory/README.md).
No forecasts, field observations, service feedback or held data. Integrate the laws.

## Timing and prices

Nature fixes p in {5/8,7/8}, q in [0,1] within 1/4 of p and retention
r in [0,1] before probes and policy coins. On each of two conditionally
independent devices draw calibration source X with probability q and Z
otherwise. The service source retains that draw with probability r or
redraws once from q. A triple uses independent fresh fair signs X,Z and
copies the selected sign to Y with independent flip probability 1/8.
Vote zero when X = Z. Otherwise vote +1 for an X match and −1 for a Z match.

At each parameter setting fix a joint law on the historical device's
clean ordered calibration and service votes C, delivered ordered votes D,
and free binary warning F. Keep the prescribed clean law, both delivered
vote marginals including zero and independence from the current device.
For actual change probability a = Pr(C ≠ D) = 1/16 require

- Pr(F = 1, C ≠ D) = 3a/4,
- Pr(F = 1, C = D) = (1−a)/8.

Allow the warning to depend on both pairs within these constraints.
They apply to each law separately, with this fixed change frequency.

Everyone sees two raw current calibration triples sharing one source
(all eight recruitment units) and F before acting. A buyer may then
pay f = 0.01 once for D. Only after seeing D can the selective buyer
pay c ≥ 0 to learn A = 1{C ≠ D} truthfully. The committed buyer
must pay c and receive A on every purchase. Both may choose whether
to buy D using the two probes and F. All classes retain those free
observations. Reoptimize each class, including all randomization.
No learner sees C, raw historical signs, parameters, the kernel or
other reports. Include both fees whenever incurred.

Before service signs choose one input or install both for 1/2. Charge
1/32 per second read. Check optional and mandatory use. Count actual
squared loss over 64 requests sharing one service source. First reads,
storage, computation and fitting are free. Break single ties fairly
and decline payment, installation or extra reads on ties except for
specified lotteries.

At each r average the entire bill above the realized-source oracle
including selection, fees, coins and service before maximizing over
populations and laws. Protect this bill within ε of the separately
maximized original unaided bill at every r. Measure the reduction in
maximum regret versus the optimal flag-only learner using the same
informed late benchmark.

## Decision and falsifier

Bound the supremum audit fee permitting strict reduction in maximum
regret at fixed prices for all sufficiently small positive ε in each
class. Test equality, zero allowance, free audit and unavailable audit.
One feasible strict improvement defeats a proposed null. A matching
lower bound for arbitrary selective decisions defeats a proposed gain.
One feasible law violating ratewise protection defeats a policy.
Differences in report distributions alone do not establish gain.

Start from fair endpoint tests. Account for the full warning and
ordered votes, both change states and the option to stop. Separate the
contributions of fitting and installation where possible. Seek matching
adverse laws and explicit strategies. Prove extension beyond the
endpoints to all populations and rates or report the gap. Preserve
negative cases. Use CPython 3.12 and exact or outward-rounded
certificates. Check candidate laws, costed policies, probes, switch
neighbors, endpoints and control bills from released sign primitives.

## Public arithmetic check

    A clean ordered pair has negative vote product with probability
    1/8 in state zero and 7/128 in state one. Exactly 1/16 of pairs
    are changed at each state. At zero remove that mass only from
    negative products and at one only from positive products.
    With equal prior weights, find the probability that the pair
    is unchanged and has negative product, and the posterior
    probability of state one given this event and its complement.
    What is the total variation distance between the two Bernoulli
    experiments recording this event?
