# Protecting the bill at every retention rate

[Issue #113](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/113) · Round 008 · Writer theory · Sole independent checker review

This protocol follows analytic planning and precedes new numerical checks.
Use only the released [experiment](../101-theory/PROTOCOL.md),
[proof and displayed rule](../101-theory/paper.tex),
[exact coefficients](../101-theory/certificate.csv) and
[informed benchmark](../77-theory/README.md) on main at
`b31c9af28552bddd8eb5c548d4a6815eb05e7a96`, public primary
literature and offline mathematics. No prediction panel, sampling,
held inputs, field data or service feedback.

## Frozen decision

Nature fixes p in {5/8, 7/8}, q in [0,1] within 1/4 of p and
retention ρ in [0,1] before private coins. The learner knows none.
Observe one free historical calibration and service pair from another
target device. Current and historical devices are independent given
the parameters. Each draws a calibration source, X with probability
q and Z otherwise. Service keeps the draw with probability ρ and
otherwise redraws once from q. Every triple consists of fresh
independent fair signs X and Z, and the selected copy Y flipped
independently with probability 1/8. Only triples and roles are
observed. No source labels or retention indicators.

Before any observations choose a lottery over nonnegative integer
counts (s,t,k) with s + 4t + 4k at most eight recruitment units.
The s fresh shifted audits use p, the t independent target audits
use q and the k probes share the current calibration draw. After
data, allow arbitrary randomized installation and fitting. Select
one input before signs or pay 1/2 to install both and 1/32 per
second read. Compare mandatory and optional reads after installation.
Pay actual squared losses over 64 requests sharing the service
draw. No intermediate outcomes. First reads, storage, fitting and
computation are free. Break single-input ties fairly. Decline
purchase or skip the read at ties except for specified mixtures.
Report allocation ties and any necessary randomization.

Let W(π,ρ) be maximum expected cost above the realized-source
oracle over p,q at fixed ρ. For each ρ require W(π,ρ) no larger
than W(π₀,ρ), taking maxima separately. Minimize the maximum of
W(π,ρ) minus the same unrestricted informed late V(ρ) from #81.
The fixed π₀ is the displayed unaided rule in #107. It takes two
probes, fits using the exact working retention lambda_prior and
declines on two like nonzero votes with probability no_history_skip
from the cited CSV. Otherwise it installs and reads both. Keep the
unrestricted linked optimum of #107 as a control. Also test
ignoring history, replacing the pair with independent target
triples, and permitting history only after installation is decided.

## Falsifier and checks

One retention with a larger worst-population bill defeats feasibility.
A feasible strict minimax improvement defeats impossibility. A legal
rule beating a proposed lower bound or a state exceeding its matching
guarantee refutes optimality. Preserve nulls, ties and any residual
interval. A stronger guarantee comparing bills at each population
must be checked separately.

* At the fair mix test equality with V at the exact working
  retention. Determine what can still depend on raw observations
  and private coins. Test whether a randomized test of the linked
  record on the purchase tie is necessary or sufficient.
* Certify the complete parameter domain, checking both sides of
  contact, the endpoints, service switches and interior extrema.
  Seek exact witnesses or a gap below 0.000001 service units.
* CPython 3.12, standard library, one thread. Independently
  reconstruct raw likelihoods, purchases and service costs for all
  affordable designs at contact. Recheck the released coefficients.
  Test both p values with admissible q endpoints and midpoints, the
  feasible fair mix, and interior contact if present. Include
  retention 0, 1/4, 1/2, 3/4, 1 and both informed switch points
  with neighboring values. Challenge the rule by perturbing the
  tie decision. A grid cannot prove safety.
* One public arithmetic check after publication, also verified locally

      A hidden source is X with probability (1 + 24r/25)/2,
      otherwise Z, with 0 <= r <= 1. On 64 requests X and Z are
      fresh independent fair signs and the chosen sign is flipped
      with probability 1/8 to produce Y. Put v = 1 - sqrt(10)/6.
      Compare the fixed predictions A = 3(1+v)X/8 and
      B = A + 3(1-v)Z/8. Only B pays a total fee of 5/2.
      Find the expected total cost of B minus that of A as a
      function of r, including squared error. Where is it zero?
