# Marginal value of preserving distinctions · #11

Writer discovery, independent checker review. Based on d22f1a9b331c6758cfc2ac85e2a341c91a8c0d06.
Offline mathematical study with finite synthetic checks. No learned models or external data.

## Question fixed before consulting parallel solutions

Can a globally optimal organization keep a constant share of the next unit of value
if its old distinctions must survive? With the entire scalar regression law given,
this tests compatibility of neighboring optima. There is no inference about what
the system can observe and no training intervention. A communication interface
with contextual decoding instead raises a classical count of distinct response
patterns. Successive refinement asks when there is no loss at all. Here the
question is how much can still be bought when exact compatibility fails.

## Prediction and falsifiers

On distinct ordered scalar sites with positive weights, use unnormalized
within-cell squared error and refit each cell to its mean. For any exact optimal
k-cell partition P, k below support size, let B be the largest decrease from
one binary split and D the decrease from unrestricted optimization at k+1.
Analytic prediction before running the checks is B <= D < 5 B, with supremum
D/B = 5 over all sizes. A single verified violation defeats the bound. A smaller
universal factor defeats sharpness. The competing explanation is that moving
an arbitrarily long chain of boundaries can swamp every local split. A weaker
submodularity comparison only gives D <= k B. A second competitor is that
nearest-centroid stability suffices in place of exact optimality.

## Checks frozen before execution

1. Enumerate n = 2 through 7, every successive gap in {1,2}, first coordinate
   zero, every mass in {1,3}. Enumerate **all** interval cut sets and every tied
   optimal P, each k from 1 to n-1. Price each possible extra cut and the best
   k+1 partition at identical sites and masses. Require B > 0 and B <= D < 5 B.
   Record counts, exact worst ratios and witnesses. For n <= 5 also enumerate
   arbitrary partitions to challenge the interval reduction and all one-step
   refinements of every optimum. No sampling, tolerance or tie breaking in tests.
2. Challenge sharpness at target ratios 3, 4, 9/2, 49/10 and 499/100. The analytic
   construction uses k pairs with within-pair merge cost 1, between-pair cost
   1-e, e=(D-1)/(k-1). Put s=(5-D)/(2(D+3)), k=1+ceil(2(D-1)/s).
   At pair i from 1 to k, put d=1+(i-1)e, z=(d-1)/(d+1)+s and use masses
   1 and z/(1-z). Check the point allocations (D+1-d,d) against every singleton,
   consecutive pair and consecutive triple by exact rational inequalities
   (isolate the radical before squaring). Require endpoint singleton and all
   pair equalities, strict interior singleton and triple inequalities, and
   both claimed totals. The proof must cover longer intervals.
3. Drop optimality and keep nearest-centroid stability. Use unit masses,
   k in {2,5,10,50}, k pairs separated internally by 1, externally by 1/k.
   Require strict stability and compare best split with actual improvement
   from P to the unrestricted k+1 optimum by interval dynamic programming.
   Report any failure of the factor five with this changed premise.

These are deterministic proof challenges designed after deriving the candidate
argument. They cannot establish the theorem by themselves. All comparisons
use exact arithmetic. A charge per extra state is common to both actions.
There is no additional charge for reassignment or computation. Report operation
counts or search spaces separately. No claims about wall time, prospective
performance or multiple greedy steps. Preserve failed or inconclusive checks
and label any later exploration separately.
