# Paying for unknown persistence

[Issue #89](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/89) · Round 006 · Writer theory · Independent checker review

This freeze follows analytic planning and precedes new numerical
tests. Use the [released #81 model and known-retention results](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/83756df678655f695bfa9cd8f2bff0d36073464f/research/adaptive_growth/77-theory/README.md),
public primary research and fresh offline mathematics. Integrate
the given laws. No empirical panel, simulation, forecasts, held
inputs or service feedback.

## Information and prices

Nature fixes retention ρ in [0,1], p in {5/8,7/8} and q in [0,1]
within 1/4 of p before any private coins. The learner knows none
of these three parameters. It chooses a pre-data lottery over
nonnegative integers (s,t,k). Every draw costs s + 4t + 4k at most
eight recruitment units. Pay one for each independent shifted
audit from p, four per independent target audit from q and four
per probe of the same calibration device. No adaptive count changes.

Observe the arm and each triple X,Z,Y. Each device copies X with its
population probability and otherwise Z. All probes share one source
drawn from q. With independent probability ρ this source persists
into service, otherwise draw the service source independently from
q once. All triples and service requests have fresh independent fair
signs and independent output flips of probability 1/8. Keep agreements.
No source labels or retention indicators. Service uses the same
source on all 64 requests without interim labels.

Keep one input selected before current signs, or pay 1/2 to install
a second and 1/32 per second read. Service cost includes actual fitted
squared error. Recruitment is separate. Storage, computation, first
reads and fitting have no additional fee. Allow arbitrary randomized
responses, including fitting after calibration for both timings.
Compare purchase after sampling with commitment to install or
decline jointly with counts. Evaluate both mandatory use after
installation and optional use at the same fees. Optional use may
depend on the first sign. Break ties toward one input or skipping,
and fairly between single inputs, except for explicit minimax
mixtures. Report tied alternatives and any necessary randomization.

## Target and falsifiers

Use the oracle that knows the realized service source. At fixed
ρ maximize the policy's expected excess over admissible (p,q),
then subtract V(ρ), the unrestricted known-ρ minimax value from
#81. Minimize the supremum of this difference over all ρ using
one policy independent of ρ. Use the same V for every timing.
Report separately the known-ρ timing penalty and, as diagnostics,
the ignorance cost relative to each timing's own known-ρ value.
Do not add separate worst-case penalties without checking.

A rule matching V at every retention refutes a positive late
ignorance cost. A feasible policy below a lower certificate or any
state exceeding a policy guarantee refutes that certificate. Test
whether the two indistinguishable endpoint laws at the fair mix
force incompatible responses and whether a single policy attains
their bound. Check if deterministic policies can attain the same
value when they may exploit all raw signs and order. A strict claim
must exclude all allowed count lotteries and fits. Preserve negative
findings, ties and unresolved cases.

## Checks

* Seek an analytic guarantee on the full continuous drift and
  retention sets. Test a common supporting slope against the chord
  of V and optimize at a working retention, mixing tied branches
  as necessary. Verify the worst case instead of assuming endpoint
  sufficiency. Aim for exact expressions and certified intervals
  narrower than 0.000001 in service units. Preserve wider gaps.
* Use CPython 3.12, one thread, standard library. Reconstruct the
  joint likelihood and conditional service losses independently
  from raw triples through two probes. Include every count design,
  p values with their feasible q endpoints and midpoints, the
  admissible fair mix and ρ = 0, 1/4, 1/2, 3/4, 1. Test both
  sides of any service switch used to construct the rules.
  Compare the known benchmark with the released coefficients.
  No data selection or stochastic fitting.
* Public arithmetic example for isolated replication and local verification

      Two probes share a fair source C in {X,Z}. Given C=X,
      votes +,-,0 have probabilities (7,1,8)/16 independently,
      with + and - exchanged for C=Z. At service C persists
      with probability r and otherwise redraws fairly. A request
      copies the service source among independent fair signs X,Z
      with flip probability 1/8. After ++ predict (3/5)X.
      Find P(++) and the conditional expected total squared error
      over 64 requests at r=0 and r=1. Give exact fractions.
