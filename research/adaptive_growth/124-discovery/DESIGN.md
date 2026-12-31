# Joint design family before table synthesis

Use site numbers modulo six. For each even i at t = 2 write X,Y for
the signs at i,i+1 and U,W for the previous signs from i-2,i-1.
Write x for the previous X, r for the stored reference for U and
w for the stored reference for W. A bit denotes a sign with zero
meaning minus. A question mark denotes a newly omitted sample.

## Request two

Origin i sends X, including U on a fixed subset of the two fresh
events (repeat, change). Origin i+1 similarly sends Y, optionally
including W. Compare all sixteen combinations. Use one-bit words
for the two fresh signs alone, two-bit raw words for complete pairs,
and the three-word book 0, 10, 11 otherwise. When the older sample
is included only on repeats, give 0 to a repeat with the older
sample matching its stored reference, 10 to the other repeat and
11 to a fresh change. When included only on changes, give 0 to
the repeat, 10 and 11 to changes with older bit zero and one.

Even relays repeat the incoming word. Odd relays at i+1 recover
X from the first word f of i. Compare verbatim forwarding with
optimized joint descriptions J of (f,W) preserving X. Condition
on x,r,w, whether Y flipped and W if sent in the first word.
All are shared with i+2 before J. Enumerate partitions into at
most four cells. Minimize the sum of bit cost and the posterior
variance of the target at i+2 allowing the decoder's private stored
reference for site i at time zero. The odd output uses both fresh
signs and the retained reference on any omission. No service feedback.

## Boundary and request three

Both i and i+1 keep X, the fresh sign at i-1, and a common index
of the two older samples in the first words originating at i and
i-1 (unknown where omitted). At i also retain the fresh even sign
from i-2, guaranteed by J. Compress the up to nine pairs of ternary
references to eight labels per X by testing all single pair mergers
when necessary. The label uses three bits, fitting six in total.

First, i sends the stored even sign from i-2 and may include its
current local sign. Optimize over all partitions preserving the
stored sign. Odd sites send the stored odd sign from two back.
Second, i+1 sends the recovered older even sign in one bit. Site
i describes its own fresh sign and the received odd sign with a
partition conditioned on its first word and common state. Enumerate
all partitions into at most four cells. Optimize all terminal
reconstructions on the reached views and price by actual word lengths.

Minimize expected total cost over the two requests, then extra bits,
then enumeration order (binary masks in increasing order, repeat in
the low bit, and partitions by first occurrence). Assign a short word
to a largest cell, ties by first occurrence. Seal the selected tables
for each prefix and the candidate score ledger before independent
direct replay. A minimum within this family is an upper bound only.
