# A past sign and a current sign share a relay

Normalize the missing even register to site 4 on A. Use the
[paired accounts](../224-discovery/lease.tex) at posterior 9/10
with the [prices of #276](../269-discovery/service.py). The
reference means on the full storage and unlimited message graph
give total reference loss 5.83453125. Actual bills add squared
discrepancies from these means, actual fees and five registers.
An account (t,i) normally prices the outputs i+2 and i+3 and
the first words from i and i+1 plus the words
from i+1 and i+2 in round two. The indices wrap modulo six.

Replace (1,2) and (2,4) together. Keep every transfer between
these and other accounts. Cancel all transfers between the two
removed accounts. In particular, drop the B payment and refund
from relay 4 into first sender 5 at the next request and abandon
the earlier split of the lost innovation through the empty site.
Do not add the new charges to the old lower bound.

## The common word

Denote a sign by its (site, request). Let D = (2,0), Y = (3,1),
W = (1,0) and U = (2,1). Give away all other relevant initial
signs and fix (3,0) positive by reflection. Leave descendants of
the varied signs unconditioned. The current odd prediction at
(5,1) has a known offset after granting (4,1), and its remaining
reference is (4Y+27W)/80.

The first word from 3 on request one may depend on D,Y,W. Its
recipient 4 starts empty. At fixed (4,1), its second word g
is a function of this first word. Neither (5,1) nor its retained
history sees D,Y,W on another path. In particular (5,0) has
predecessors 4 and 3. Both books are common across the varied
rows since each receiver has the same pre-send view throughout.
The first partition refines g. For each g label take a shortest
representative in the first book. These representatives are
prefix-free, so each word costs at least the minimum fee for g.

At (0,2) give away the fresh signs at 4 and 5. The remaining
reference is 27(U+Y)/80. The last possible register carriers
before request two are 4, 5, 0. Site 4 is empty. Site 0 was
too far from D,W by request one and from Y within that request.
Site 5 can store information about these three signs only from g.
No path brings U to 5 or 0 by the end of request one. In
particular a later sample from 2 can no longer cross the empty
register. The future estimate therefore also factors through g
after the disclosures. All other relevant variables can be fixed
independently of D,Y,W and the transition to U. The new loss is
at least the sum of the two within-g variances of

    (4Y+27W)/80             and             27(3D+4Y)/320

plus the independent innovation 7(27/80)²/16. Enumerate the
2,795 partitions of eight rows into at most four groups, with
fair D,W and repeat weights 7,1 for Y. Including both words gives
2197/28800 before the innovation. A partition minimizing this
relaxation need not be implementable.

## Remaining charges

* At (4,1) disclose the other inputs except (2,1) and (0,0).
  The second word from 3 coarsens the first from 2 since its
  sender could not see (0,0) at request zero. Use weights 7,1
  for the fresh sign given D and 1,1 for the initial lag.
  Charge the two word fees, variance of their weighted sum
  with coefficients 4/80 and 27/80, and M = 0.022 when the
  first word merges the two fresh signs at fixed lag.
  This gives 739/32000. The deduction at the odd neighbor stays.
* At (1,2) use the original odd test for the first word from
  5 and second word from 0. Vary X = (0,2), Z = (5,2),
  V = (3,1), fixing predecessors. The mean is (40X+4Z+27V)/80.
  If the first word from 0 merges X, deduct M = 0.014 and
  use one common second book. Otherwise disclose X. Price both
  words and charge B = 0.042 when flipping Z cannot change the
  second word. Only it could bring Z to site 1 for its next
  first word. Its matching deduction remains in (3,0).
  Minimize over reference signs and both modes. For each second
  partition the first must distinguish all different vectors
  of second labels over X. The minimum is 81921/5120000.
* Discard nonnegative fees from 4 and 5 on the even path at
  request two. There is no incoming A or reserve at the empty
  site and its M is zero. Keep a conservative debit 0.0019,
  the most negative possible outgoing transfer to (3,0).
  In the ordinary case the charge is nonnegative. In the
  reserved case it is nonnegative variance times the reserve
  fraction minus D, here 0.0019.

These separate disclosures bound different parts of the same
bill. The sum replaces 0.134367245 by more than 0.16331265.
[The calculation](bridge.py) checks agreement with all three
inherited request totals before removing those two entries.
The [result](bridge.json) gives at least 6.99476342 for unleased
mask 47 and its two rotations. All other cases keep their
published bounds.

## What was already sufficient?

[The earlier stopping problem](../236-discovery/PAIR.md) already
traces this relay. It discloses W for the later residual, retains
the first tables separately at each D, and keeps more other
charges. Its [ledger](../236-discovery/relay.json) gives
6.97441927 or more for decline on 47. Combined with the other
mask exclusions in #276, **the prior certificates alone suffice**
for the sign against agreement. The minimum over masks in that
earlier stopping paper by itself would miss the sign. The new
bound removes the disclosure of W and prices the first book
across D as well. It raises this particular decline bound by
more than 0.02034. The minimum over all masks improves much less.
Treat each as a separate proof of a lower bound on the entire
service bill. Never add two bounds on the same discrepancy.
