# How to challenge the certificate

[allocation.py](allocation.py) uses label partitions, weighted
moments of both endpoint references and their difference, and
sorted legal length profiles. It tries first partitions and joins
their classes to obtain the second partition. The scale for raw
within-cell errors is 10¹² and that for local costs and transfer
parameters is 10⁹. All divisions before averaging round down.

[audit.py](audit.py) works directly at the pooled posterior
with pair distances. It generates partitions by recursive subset
selection and computes best lengths by binary tree splits. In
the new joint tests it starts with the second partition and
splits each cell to enumerate possible first words. It rebuilds
all 777 request totals and evaluates 46,656 reduced paths for
each of seven masks at the actual movement fee. The final
moving bound allows even more choices after charging one move.
Only the numerical tables are being independently checked here.
Both checks use the same mathematical disclosures.

[specialize.py](specialize.py) extracts the local menus from
the two earlier methods into new files. The general schedule
and terminal price routines from the old study are unused.
The 15 four-input partitions and the 4,140 unrestricted
eight-input partitions include singletons and constant words.
A length-one constant is free.

## Development checks

- The initial local specialization left a dangling decorator
  at a removed function. Import failed before any calculation.
  The cuts now precede the decorators.
- Exploratory vector arithmetic for a common book could exceed
  signed 64-bit range when multiplying an unnormalized variance
  by a reserve price. The published calculation uses Python
  integers. The check splits products by quotient and remainder
  before multiplying at fixed width. No exploratory score
  supplies a floor.
- The first subset audit gave 38117607/100000000 on unleased
  mask 30 at request one. The first calculation gave
  1526039423/4000000000. The audit disclosed a lag at an empty
  even site before any earlier joint relay had paid for it.
  In the even routine the disclosure requires both an empty
  site and a positive-request predecessor (u nonzero). Replacing
  that test by just empty reproduces the failed equality.
  After correction all entries agree. The primary table did
  not change.

## Choosing and checking prices

The rows were proposed with a cutting-plane search on the
earlier grouped calculation followed by coordinate trials on
the new bounds. A trial selects nonnegative prices for collision
events and a fraction in [0,1] for each reserve. There is no
optimality assumption on those prices, and none is fitted to
held observations. The certificate is sufficient by substitution.
The earlier paired accounts alone in the first exploratory fit
did not exclude any of the seven representatives on decline.

A changed choice can be tested by copying prices.json in the
reproduction directory and replacing a row. Run allocation.py
and audit.py again. A change can invalidate the final decision
assertions. The assertions on prices check the time-one
restrictions, the absent-register zeros and the reserve bound.
For charging out of a first-word collision on the even path
the missing-relay routine rounds the innovation downward, then
multiplies by the reserve fraction and rounds down again.
In contrast.py dropping a nonnegative residual also drops any
claim to price that part of the delayed discrepancy elsewhere.

## Boundary checks

The two earlier endpoint programs are used as published feasible
bounds. decision.py mixes their sealed order-specific costs and
checks the exact quadratic identity on each fixed program. It
also computes the full tree difference from all eight logs on
both orientations at each fee. The remaining difference lower
bound concerns the optimum over the screened choices together
with the prior strictly losing cases. It is not an assertion
that every arbitrary service program on every mask has the
same absolute floor at the pooled posterior.
