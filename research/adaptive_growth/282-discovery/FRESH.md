# Test whether current information must be lost

For a program on the 27/32 leaf which meets the edit, normalize
the opening. Allow all decoders to refit within their own views.
Check if the mean of the two current A predecessors can be
reconstructed at every output on requests one and two. This
property holds for the sealed refits. Test both storage and
communication, at the two actual caps. A program could retain
the mean without recovering the two signs separately.

Use the [two-hop and detour bounds](../248-discovery/bit.tex)
with the restriction that at fixed other inputs, the second
partition must separate fresh values on those requests.
The third request stays unrestricted. Compare with the identity
obtained by transferring the same program to both high counts.
This can price the same discrepancies differently, by charging
a fraction to the necessary loss of sensitivity to order.
Report any exceptions by register class and capacity. This
restriction tests a necessary property of a possible rival.
It does not restrict the main decision to that family.

## Pricing the amount lost

Let e be the sum of minimum squared errors of recovering the
current A means on requests one and two, using the actual
output views. Allow all losses at their actual public posterior
to be minimized on the same views. Neither operation changes
a message or register write. The results below test even the
stronger relaxation that grants this optimization for free.

Relative to full storage and unlimited messages, price a
fraction of the discrepancy from each reference and add half
the discrepancy for the A target at the first two positive
requests. Fix all tapes and unrelated inputs. Disclose strict
prefixes, leaving descendants of varied signs unconditioned.
Vary the fresh sign X at the origin and V one request earlier
two sites before it. Their contributions in units of 1/256 are
20 X + 81 V at 27/32 and 128 X at order A. Add a known offset
for all other terms. A book carrying this information must
be common on these rows. The relay cannot know V before the
first word and the receiver is still too far. The first word
refines the second after disclosure. Price both by shortest
lengths for the second partition. Include the same partition
in both variances, allowing arbitrary mergers even of fresh
values. Use repeat and change masses 7 and 1 for fresh and
delayed signs, with equal masses for initial signs.

Use the [two path refinements](../200-discovery/SIDE.md) and
[detour](../200-discovery/DETOUR.md) as follows for partial masks.
Price the full discrepancy from the mixture. Pay 1/8 per set
bit. Grant depth three on both hops everywhere after paying
1/40 for a lease and drop movement fees. Use depth two otherwise.

* With storage at both origin and relay use the pair above.
  At an empty odd origin force the second partition to ignore V.
* At an equipped even origin with empty relay, also vary the
  preceding site's lag U. Charge 20 X + 81 (V + U). The relay
  cannot know U and its own first send cannot reveal U.
  The receiver cannot see U elsewhere. The added A term still
  uses only 128 X.
* At an empty even origin drop both fees and the extra A
  charge. Price the innovation of V in its even prediction,
  b² at one and 7 b²/16 thereafter with b = 81/256. That
  lag would have to wait exactly at this origin.
* At an equipped odd origin immediately before such a gap,
  also vary U, the lag one site before this odd origin.
  Price 20 X + 81 V for the odd output and the usual 128 X
  term on requests one and two. On those same requests
  additionally price the within-word variance of b(X + 3 U/4)
  after disclosing V. This belongs to the **next** even output
  three sites ahead of the odd origin. Its lag pair is X and
  the next sample after U. The innovation of the latter is
  already priced at the empty origin. U can travel through
  only the odd origin's register then the register two sites
  ahead of it, X through that second register. Both require
  this word. The empty relay and the recipient's pre-send
  view cannot distinguish U. A missing carrier can only
  restrict the actual program further.

Joint sign reversal preserves every variance. Fix the fresh
predecessor positive. At requests two and three independently
average over both signs of each lag predecessor. This includes
four contexts for each three-sign test.

For the full mask multiply the mixture terms at requests one
and two by 7/20 and keep the half A terms and fees. Use only
the pair test, granting depth three throughout. The paper
derives the extra price at the final request by orthogonality.

## Recheck notes

The first version at 172be280 fixed V's predecessor to the
same sign as the fresh predecessor in both implementations.
Running the two checks there agrees but omits the opposite
case. Including it changes the even three-sign entry on
request two at depth two from 1853764527/42236641280 to
1846223427/42236641280. Neither minimum nor the necessary
error changes. The current checks cover both signs.

While combining earlier ledgers an equality assertion between
the weakest combined mask floors before and after replacing
47 failed. The earlier value was strictly smaller. Both
exceed the agreement threshold. The comparison in bills.py
keeps both and tests the strict order.
