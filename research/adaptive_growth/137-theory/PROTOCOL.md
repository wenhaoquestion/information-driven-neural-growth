# The value of a record after two probes

[Issue #137](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/137) · Round 010 · Writer theory · Independent checker review

Analytic design before outcome checks. Use public primary literature,
offline mathematics and the released [experiment](../125-theory/PROTOCOL.md),
[advance purchase](../125-theory/certificate.csv),
[installation rules](../113-theory/paper.tex),
[unaided coefficients](../101-theory/certificate.csv) and
[informed benchmark](../77-theory/README.md) at
`9d402dc4744f70216e13f68ecab038116e1a69e5`. No service traces, field inputs,
held outcomes, prediction panels or simulations. Integrate the laws.

## Order and cost

Nature fixes hidden p in {5/8, 7/8}, q in [0,1] within 1/4 of p and
retention r in [0,1] before any private coins. Each target device
draws its calibration source X with probability q and Z otherwise.
The service source retains it with probability r and otherwise redraws
once independently from q. Devices are independent given the parameters.
Every triple has fresh independent fair signs X,Z and copies the
selected sign with independent flip probability 1/8. Only observed
triples and their roles are visible.

Two ordered current probes share one calibration source and use
all eight recruitment units. After both, pay 1/100 once for a linked
pair from another target device (one calibration and one service
triple), or decline with no observation from that device. Allow
randomized selection by raw history. After this decision and any
record, freely fit and select one input before service signs or
install both for 1/2. Second reads cost 1/32 each. Check mandatory
and optional reads. Pay actual squared loss on 64 requests sharing
one service draw, with no outcome feedback. First reads, storage
and computation are free. Resolve single ties fairly. Decline payment,
installation or extra reads on ties except for stated lotteries.

At each r average excess over the realized-source oracle, including
fees, over probes, selection, records, policy coins and service before
maximizing over p,q to obtain W. Use W₀ separately for #107's
unaided policy at its exact lambda_prior and no_history_skip.
Constrain W ≤ W₀ + ε at every r. Measure the reduction from
max(W₀ − V) to the least feasible max(W − V), using #81's same
informed late V. Target its right slope at zero and an actual
small-allowance policy.

## Comparisons and falsifiers

* Compare to the certified advance-purchase slope in #129, including
  its tie with refitting under the two published installation rules.
* Fix every fit to its unaided working retention for each input
  choice, allowing unrestricted selection and installation. Conversely,
  refit freely with the #107 unpaid and #117 symmetric paid installation
  rules fixed, including their single choices and use of both installed
  inputs. As a stricter control also keep #107's same installation
  and reading policy on both branches. Optimize selection in each.
* A matching upper bound at the advance slope refutes strict leading
  improvement. Any violating retention refutes protection. A superior
  legal policy defeats a proposed sharp bound. Separate leading ties
  from positive-allowance equality. Report nulls and unresolved gaps.

## Method

Try a common prior on the fair population with fixed retention mean
at contact and mass at zero, one half and one. Price the record
conditional on each raw probe pair. Group by vote strength only
with a sufficiency or symmetry argument. Seek a matching rule,
checking populations, extrema and any tie randomization continuously.
Target a certified coefficient gap below 0.000001. Include zero,
small positive budgets and an adverse perturbation.

Use CPython 3.12 with standard library on one thread. Reconstruct
ordered likelihoods, conditional values and service costs. Check both
p values at feasible q endpoints and midpoint plus the feasible fair
mix. Include the two retention endpoints, one half, contact and
informed switches with neighbors. Verify the previous comparison
against its released interval. Grids alone cannot certify the slope.

## Public arithmetic example for independent checking

    Let S be a fair sign. Conditional on S, draw two independent votes
    taking values +1, -1, 0 with probabilities (7,1,8)/16 if S=+1
    and (1,7,8)/16 if S=-1. Find the probability of two like nonzero
    votes, E[S given both votes are +1], and the probability of
    exactly one zero vote.
