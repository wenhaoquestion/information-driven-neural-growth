# Sealed continuation interface

Use the exact prefix in [the released design](../100-discovery/DESIGN.md).
For each prefix take the minimum of the joint and repeat families
separately. The four selected tables in [programs.json](programs.json)
all use masks a = b = 1. In [search.json](search.json) the 32 design
rows per prefix include both families. Only the selected programs
are witnesses for direct replay. The two new requests use these rules.

## t = 2

Use [the priority table](DESIGN.md) with the fresh sign first everywhere.
Word 0 means both components repeat their stored references, 10 means
the older component alone changed, and 11 means the fresh sign changed
and the older component is omitted. Keep the prefix replacement bit as
a real reference for this operation.

Index the relay at i+1 by the five characters x,r,w,d,o where d indicates
a change in Y and o is the older sign W or ? as reported by the first
word from i+1. Both i+1 and i+2 have these fields before the second
send. In that book the sender appends its stored W bit to the word f
from i to look up encode. These are input keys only. It transmits
just the value of encode. The receiver reads fresh to recover X.
It prepends its own stored reference for the older sample sent
from i+2 at t = 1 to the received word to look up mean. This private
bit is never used to choose a book. The mean is in signed units of
1/224 and represents 81 times the estimated sum U+W. Add 4 times
each of X,Y in signed units, then divide by 224.

At i+1 combine the exact X and the fresh odd sign from i-1 with
weights 112 and 4, and the estimated older odd sign from that pair
with weight 81. Use its received value if present and 3/4 times the
stored reference otherwise. Divide by 224.

## Boundary

At i,i+1 retain X and the fresh sign Z from i-1. For the two first
words from i,i-1 in that order take the two older samples they report,
using ? on omission. Use terminal[X].label to encode the pair
in three bits. At i alone keep the fresh sign from i-2 decoded
from the second reception. Clear everything else.

## t = 3

Use terminal[X].cells at the shared label. The first table key is
the fresh sign of i followed by its stored sign from i-2. The first
word uniquely identifies the latter sign. At i+1 send Z first and
relay the decoded sign from i-2 as a raw bit second. At i use second
indexed by its own first word. Apply encode to the fresh sign at i
and the first received bit in that order. At i+1 the mean on the
second received word estimates the combination with weights 112
for the fresh even sign and 81 for the received older odd component.
Add 4 times 3/4 times the signed stored Z, then divide by 224.

At each even receiver both received words are raw older signs.
Use their sum with weight 81 and the two stored upstream fresh signs
from t = 2 with weight 3 each. Divide by 224. No further state.
All means are fractions. Bit zero represents minus, bit one plus.
