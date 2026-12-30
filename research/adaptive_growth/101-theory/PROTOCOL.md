# A price for linking two historical observations

[Issue #101](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/101) · Round 007 · Writer theory · Sole independent checker review

This freeze follows analytic planning and precedes new finite tests.
Use the released [hidden-retention game](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/361036c38043250cf9819783d4a91144fa58cf5f/research/adaptive_growth/89-theory/PROTOCOL.md)
and [informed benchmark](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/361036c38043250cf9819783d4a91144fa58cf5f/research/adaptive_growth/77-theory/README.md),
public primary research and fresh offline mathematics. Integrate
specified laws. No predictions issued, simulations, panels, held
inputs or field data.

## Offers, information and prices

Nature fixes p in {5/8,7/8}, q in [0,1] within 1/4 of p, and ρ in
[0,1] before private randomization. The learner sees none of them.
Compare three commitments before any sampling.

* No historical record, free.
* One historical calibration triple and one service triple of the
  same device. Its calibration source is drawn from q. It persists
  into service with probability ρ and otherwise is drawn anew from q.
* Two unrelated triples from independent target devices at q.

Both paid offers charge the same flat fee once in service units.
Observe only the triples and their arm or phase. Historical and
current devices are independent given the fixed parameters. The
linked pair shares no source or retention draw with the current one.

Commit the current count lottery before data as well. Each draw
(s,t,k) of nonnegative integers costs s + 4t + 4k at most eight
separate recruitment units. Buy s independent shifted audits at
one each, t independent target audits at four each and k probes
of the same calibration device at four each. All its probes share
one source drawn from q. The current service source retains it
independently with probability ρ and otherwise redraws once from q.
No count adaptation or source labels. No retention indicators.

Every triple has independent fair signs X,Z and the device's copy
of one of them flipped with probability 1/8. The probability of
choosing X is p on shifted devices and q on target draws. Use
fresh signs and independent flips. Keep agreements. Service uses
one fixed source on 64 requests with no interim outcomes. After
sampling, purchase and fit using only observations and private
coins. Select one input before current signs or pay 1/2 to install
and 1/32 per second read. Compare mandatory use after installation
with optional reads at the same fee. Charge actual squared losses.
First reads, computation, fitting and storage have no extra price.
Allow arbitrary randomized responses. Break purchase ties toward
one input and optional-use ties toward skipping, except for stated
minimax mixtures. Break equal single-input ties fairly. Report
allocation ties. At an offer tie one may decline the record.

## Benchmark and falsifier

At fixed ρ take worst expected excess over the realized-source
oracle across admissible p,q. Subtract the same unrestricted
known-ρ late minimax value V(ρ) in #81 for every offer and then
maximize over ρ. Minimize this increase using one parameter-blind
policy per experiment. Expectations include all latent draws,
records, service and private coins. Measure each fixed offer's
break-even fee by the reduction relative to optimized no history
before fees. Also check if ex ante lotteries over whether to buy
alter the largest worthwhile price, keeping the fee per purchase.

An unrelated rule matching the linked value refutes strict
linkage benefit. To price linkage alone require strict improvement
against the entire unrelated class. A feasible policy below a lower
bound or an admissible state exceeding a guarantee refutes it.
Retain negative results, ties and any unresolved intervals.

## Proof and computation

* Reproduce no history. At the feasible fair mix test a prior on
  the two retention endpoints. Reoptimize conditional on each
  record, including every current allocation, purchase and fit.
  Test whether the historical product of disagreement votes suffices
  for a matching upper bound. Check the possible confounding of
  high retention with an imbalanced population.
* A joint historical and current law can produce quadratic dependence
  on retention. Certify the full continuous parameter set analytically
  or by rigorous enclosures, adding interior support if needed. Seek
  a gap below 0.000001 service units and preserve wider gaps.
* CPython 3.12, standard library, one thread. Independently enumerate
  ordered raw historical triples and current probe histories through
  length two, compute actual service losses, and check all affordable
  counts. Exercise each p with both q endpoints and the midpoint,
  plus the admissible fair mix. Test ρ = 0, 1/4, 1/2, 3/4, 1 and
  both sides of the informed service switches. Compare against
  released #81 and #94 certificates. No grid-only guarantee.
* Public arithmetic replication and local check

      A historical device chooses source X or Z fairly. Conditional
      on X a triple votes +,-,0 with probabilities (7,1,8)/16.
      Swap + and - for Z. The service source keeps the calibration
      source with probability r, otherwise redraws fairly. Votes
      are independent given sources. Let E be ++ or -- across
      calibration and service. Find P(E) for r=0 and r=1. Under
      equal prior odds on those endpoints find P(r=1 given E).
