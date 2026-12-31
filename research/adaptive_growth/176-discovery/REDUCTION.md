# Request zero is without loss for the six-register problem

Condition on the specified calibration log and layout. Fix all legal
source-independent random tapes, including shared tapes, jointly across
histories. At zero each register is empty. The first send from a site
is a function of its own sign. The second can also use its predecessor's
sign through the first reception. Therefore everything available for a
prediction or boundary write at site j is a function of the three signs
at j, j−1, j−2 and the fixed public parameters. Common book selection
cannot add an observation.

Plain forwarding delivers that entire triple and pays zero extra bits.
The conditional mean at an even site is 4 times the sum of the two
upstream signs divided by 224. At an odd site the corresponding
coefficients are 112 and 4, nearest first. These follow from averaging
the two target orders and giving a missing independent sign mean zero.
The conditional mean minimizes squared error on the triple.

Store the triple in three of the six bits, with the rest fixed. At the
next request the site computes the old program's register from this
triple in temporary storage before its first send. The fixed tapes are
compiled into the local functions. Use the old state for every lookup,
including every book selector. Both endpoints thereby simulate their
old information, even if that information included the choice of a
lossy description. All subsequent observations, sends, estimates and
paid updates can be duplicated by induction. No site reads another
site's state. There is no extra paid memory or transmission.

This constructs, for each deterministic program, a legal plain-start
one with no greater bill. A randomized program averages deterministic
bills, so the same comparison of infima holds. Conversely every
plain-start program belongs to the original class. Thus the two
infima agree. Only the decision at zero has been removed. The result
does not prescribe a single bit at request one, and does not justify
fixing either of the two previously studied two-request prefixes.
It uses enough paid local capacity to keep each triple and the lack
of outcome feedback. It makes no assertion about a missing register.

## Additional necessary conditions to test

* A first word at two can merge the two fresh signs across distinct
  older signs even when each fixed older sign yields no collision.
  The next receiver cannot have the older sample yet. Keep those
  histories together for the second word.
* If a first word loses a fresh sign at two, only one second word can
  carry the relevant sum toward the last even estimate. At three both
  paid words along that route can be priced by the partition induced
  by the earlier word. Keep the original collision transfer at three.
* A reply at one can distinguish each input separately and lose both
  together. Examine histories differing in both an old and a fresh
  sign. Charge a joint ambiguity only when its effect survives the
  actual information of the next receivers.
