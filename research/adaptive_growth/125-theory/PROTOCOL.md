# Paying for history under an additive protection allowance

[Issue #125](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/125) · Round 009 · Writer theory · Sole independent checker review

Analytic planning precedes this freeze. No new outcome tests yet.
Use the released [experiment](../113-theory/PROTOCOL.md),
[protected policy](../113-theory/paper.tex) and [coefficients](../113-theory/certificate.csv),
[unaided coefficients](../101-theory/certificate.csv) and
[informed benchmark](../77-theory/README.md) at
`87e24aac527287f7ee4707f750c0465cb282feca`, public primary
research and offline mathematics. Integrate known laws. No prediction
panels, held data, service feedback, field inputs or simulations.

## Decision

Before private randomization nature fixes hidden p in {5/8, 7/8},
q in [0,1] within 1/4 of p and retention r in [0,1]. Each target
device draws a calibration source X with probability q and Z otherwise.
With probability r the service source retains that draw, otherwise it
redraws once independently from q. Devices are independent given the
parameters. Each observed triple has fresh independent fair signs X,Z
and the selected sign flipped independently with probability 1/8.
Only triples and roles are visible. No source or retention indicators.

Before data choose a joint lottery over whether to pay 1/100 for one
linked calibration and service pair from another target device and
over counts (s,t,k) with s + 4t + 4k at most eight recruitment units.
Unpaid branches cannot use the record. The s independent shifted
audits use source probability p, the t fresh target audits use q, and
the k current probes share one calibration draw. Keep all nonnegative
integer counts. Randomize installation and refit freely after data.
Choose one input before current signs or pay 1/2 to install both,
then 1/32 per second read. Compare mandatory and optional use after
installation. Pay actual squared loss on 64 requests sharing the
current service draw without interim outcomes. Computation, fitting,
storage and first reads have no extra price. Break single ties fairly.
Decline purchase or skip the second read on ties except for specified
mixtures. Report count and offer ties.

Let W be worst expected service cost above the realized-source oracle
at fixed r over admissible p,q. Include record fees when bought and
average over the full lottery before maximization. Require W at every
r to be at most W₀(r) + ε for ε ≥ 0. W₀ belongs to the displayed
unaided rule of #107, using its exact lambda_prior and no_history_skip.
Use the same known-r late V(r) of #81. Measure the reduction from the
unaided maximum of W₀ − V to the smallest feasible maximum of W − V.
Maximize over populations separately in W and W₀.

## Comparators and falsifier

* Optimize take-up in the explicit lottery between the unaided rule
  and the symmetric protected rule in #117, charging the fee on the
  latter. Keep the unrestricted #107 optimum as a check without
  binding protection.
* Isolate changing the installation decision with fits fixed at
  the unaided working retention on each probe history. Also test
  refitting with both branches' published installation rules held
  fixed. Distinguish the scope of each control from the full class.
* One retention above the allowance refutes feasibility. A feasible
  larger gain refutes mixture optimality. A legal rule beating a
  claimed converse or a state breaking a guarantee defeats sharpness.
  Preserve ties, failed alternatives and any remaining interval.

## Proof and computation

Seek constructive and converse bounds on the leading order and
coefficient at zero. Try a common fair-population prior over both
endpoints and an interior protection constraint. Vary the prior
variance while fixing the mean at contact. Check actual population
dependence and continuous extrema for any proposed policies. Retain
a finite-allowance result if certified. No grid-only claim.

Use CPython 3.12 and the standard library on one thread. Check ordered
raw likelihoods, allocations, service costs, the released comparator
and both purchase branches. Include ε = 0, small positive allowances,
both retention endpoints, contact with neighboring values, one half
and informed switches. Exercise both p values with admissible q ends
and midpoint plus the feasible fair mix. Challenge protection with
a perturbation. Compare upper and lower coefficients, targeting a gap
below 0.000001 and reporting any larger gap.

### Public arithmetic check after publication

    Let R take values 0, 1/2, 1 with probabilities 1/8, 3/4, 1/8.
    Conditional on R, two historical source signs start fair, with
    the second keeping the first with probability R and otherwise
    redrawing fairly. Each votes zero with probability 1/2, or else
    votes its own sign with probability 7/8 and the opposite with
    probability 1/8. Vote noise is independent. Let E be two like
    nonzero votes. Find P(E), E[R given E] and E[R given E] - E[R].
