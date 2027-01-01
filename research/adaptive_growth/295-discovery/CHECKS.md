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
