# Executable rule for plan.json

Use the E-sum1 row. Follow [DESIGN.md](DESIGN.md) at zero
and its notation thereafter. Subscripts for times refer to
fixed sites, so U₀ and W₀ come from i−2 and i−1 at zero.
A pair of sites repeats every two positions. Lag coefficients
are 9, weak coefficients 4 and strong fresh coefficients 16,
in units of 1/32. Use signs in formulas and bits in keys and
registers. The default **bit** is 0. The default **prediction**
of a completely unknown sign is zero in sign units.

## One

Each origin sends 0 or 10 on a fresh repeat, respectively for
lag bit 0 or 1, and 11 on a change. Even relays copy. The odd
relay i+1 normally copies too. When its **own** first word
was 11, both it and i+2 instead use the two-bit book.
Send 11 for an incoming change and otherwise send the
two-bit binary sum of the incoming lag bit and W₀.
Recover fresh signs by toggling the prior bit on a change.
At i+2 in this exceptional book, 00,01,10 give signed lag
sums −2,0,2 and 11 gives estimate zero. Otherwise estimate
each lag separately with zero for omissions. Use the reference
formulas, always including both fresh terms.

Store own and the first and second upstream fresh bits in
fields 0,1,2. Then store three lag references in fields 3,4,5,
in order of the first reports at these origins. Use 0 on
omission. In the exceptional book the last field is 1 on
01 and 10, otherwise 0. Thus on a mixed sum the even recipient
uses 1 as proxy while the two earlier sites retain the actual bit.

## Two

Send 11 on a fresh change relative to field 0. On a repeat
send 0 or 10 according as field 2 equals field 3 or differs.
Call those three words in the order 0,10,11 indices 0,1,2.
Even relays copy. Odd outputs recover the two fresh bits
from the two change flags and fields 1,2. Estimate V₁ from
the second reception by toggling field 5 on index 1. On
index 2 use 3/4 if field 5 is one and −7/12 otherwise.

For the second word of i+1, choose the relay table by
concatenating X₁,Y₁, the reference for W₀, and the first
index from i+1. These three bits are fields 1,0,3 at i+1
and 2,1,4 at i+2. Look up send by field 4 of i+1, the first
index from i and field 2 of i+1. At i+2 use change on this
word to toggle field 2 for X₂. Recover Y₂ via the first
reception. In mean use fields 5,3 of i+2 followed by the
word. Add that value to four times the sum of the two fresh
signs and divide by 32.

For the next register at both i and i+1 use X₂,Z₂, the
first indices from i and i−1 and their respective field 3
references. Each index is known to both, the latter via the
even relay. The references are fields 3,4 at i and 4,5 at
i+1. At i+1 recover these fresh bits as above. At i take
own and first upstream bits. For indices 0,1 use the reference
bit or its complement, respectively, as the label. On 2 use
a question mark followed by the reference bit. Join the two
labels by a slash. In final[X₂].labels read the pair (k,d).
Store X₂,Z₂ in fields 0,1 and k as three bits in fields 2–4.
At i put the fresh bit two upstream (U₂) in field 5. At i+1
put d there. No other information persists.

## Three

At both sites use final[field 0].books[k]. At i send f
indexed by fresh local bit followed by field 5. At i+1 send
field 1 raw. At i send g selected by the first word sent,
indexed by fresh local bit and the raw first reception. At
i+1 relay raw the unique field 5 of i consistent with f.
All raw transmissions use the book 0,1.

Even outputs use 9 times the sum of received signs plus 3
times the sum of signs of fields 1 and 5. Odd outputs use
final[field 0].values[k][field 5] indexed successively by
the two received words, plus 3 times the sign of field 1.
Divide both results by 32. Clear all registers.
