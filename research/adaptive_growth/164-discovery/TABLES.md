# Sealed maps for all predictions

Select Early or Late before service. Use [the original program](../100-discovery/DESIGN.md)
for all of requests zero and one. Use [the Joint prescription](../124-discovery/TABLES.md)
at two up to and including predictions. The new relay field is identical
to that program. Every origin sends 0 on both matches, 10 on an older
mismatch alone, 11 on a fresh change. Odd outputs use the stored older
reference times 3/4 when omitted. Even outputs add the conditional mean
from the sealed relay table to the two fresh signs times 4, in units
of 1/224. No prediction in this program depends on a future observation.

The following maps extend [the design](DESIGN.md). In programs.json
the selected terminal variant is 3. Also seal controls 0, 1, 2. Bit
zero of this variant enables using the even stored reference on
omission. Bit one enables the odd one. Only the state label lookup
and its terminal tables vary between controls. In all variants
a sign bit of 0 means minus and a sign bit of 1 means plus.

## Boundary after request two

At each even i and the next odd site both know X,Z from i,i−1 at two.
Both have f,h from these origins and know the stored references r,v
for the older samples they describe. At i use the sent f and received
h. At i+1 use the received f and the verbatim second reception h.
A report is the reference bit on 0, its complement on 10 and ? on 11.
Use terminal[variant][X].label with the four-character key consisting
of the report from f, r, the report from h, v, in order.

The returned pair is a common book index k and a decoder selector d.
Each site stores X,Z,k in bits 0,1,2–4, least significant bit first.
At i store the sign at i−2 from two (decoded from its incoming relay)
in bit 5. At i+1 store d in bit 5. Clear everything else. The odd
site cannot use d for any book choice.

## Request three

Use books[k] in terminal[variant][X]. At i send first on the two-bit
lookup key consisting of the new local sign and bit 5. At i+1 send
bit 1. All raw bits use the fixed book {0,1}. For its second word i
uses second indexed by its own first word, with lookup key consisting
of its new local sign and the first reception. At i+1 find the unique
second character of all first keys producing the first reception
and send just that character. This is the older even sign.

Every estimate below is divided by 224. At each even site use 81
times the sum of the two received signs plus 3 times the sum of the
signs in bits 1 and 5. At each odd site take means[k][d] indexed by
the two received words in order. Add 3 times the sign in bit 1.
All means are exact fractions. Clear the state. This fixes all 24
predictions on each history without needing either hidden order.
