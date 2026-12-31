# A finite design family for one port

Use A = 012345 on 111 and equip all six sites. Site indices wrap.
For one receiver use 1 or 2. For two odd receivers use 1 and 3,
covering their rotations by two. Count every bit beyond the first
on each transmission. The same public rules apply to both orders.
Sign bits are 0 for minus and 1 for plus.

## Requests zero and one

Start plain. At zero keep own and both incoming signs and pad by
zeros. At one every odd origin reports its sign and the initial
sign two positions behind it. Even origins independently choose

* L, the same complete report,
* E, omit the older sign on a fresh flip and write a zero reference,
* R, omit on the same event and write the complement of the initial
  sign one step behind the origin.

Relay the information in each report. With complete reports use raw
two bits on narrow wires. At a wide port encode the fresh flip flag
and the older bit by 0,10,110,111 in binary pair order. Partial rules
use 0,10 for a repeat with older bit 0,1 and 11 for a flip. A relay
knows the initial fresh sign. At the second receiver the odd report
from the first round supplies the reference needed by R.

Store three fresh bits from own and the two upstream sites, then the
three older bits from these reports, including substitutions. The
substitution is only for storage. For the actual prediction impute
zero in sign units on omission. At every request through two use
the mean formulas of [the prior paper](../176-discovery/plain.tex),
with only the fresh terms at zero.

## Request two

An origin sends 0 or 10 on a fresh repeat, according as the older
sample two sites back matches its reference or differs. Send 11 on
a flip. Even sites forward the incoming word unchanged. At odd
outputs multiply an omitted older reference sign by 3/4.

For even i write X,Y for current signs at i,i+1 and U,W for prior
signs at i−2,i−1. The odd relay at i+1 knows W and the word from
i. At each shared context, partition these inputs, preserving X.
Use every partition with a legal prefix tree at the incoming cap
of i+2. Minimize the current cost including extra length and
squared error on 81(U+W) in units of 1/224. Endpoints share the
previous X,Y and the stored references for U,W as well as the
first word from i+1. The decoder has an additional private reference
for the initial sign at i, stored under i+2's rule. Price its
actual conditional law, including any correlation with previous Y.
The book cannot use that private bit.

## Terminal

Use the [released state interface](../164-discovery/TABLES.md).
Optimize the two messages from i preserving the even lag in the
first, with the actual cap of i+1. When the report from i at two
omitted U, use its stored reference alone to derive the distribution
of the even lag at three. Do likewise with the preceding odd report.
Use exact conditional means given those summaries and messages.
When the common and private labels do not fit, discard the proposed
table and use a two-bit terminal table if it fits. This search
restriction can leave a gap.

Compare all 27 triples in lexicographic E,L,R order. Use the cheaper
length assignment for a given partition. Break objective ties by
paid bits and then first canonical table (partition blocks numbered
by first use on sorted inputs, shorter words to heavier cells, cell
order on ties). Include an ordinary two-bit control. Seal the
selected predictions, maps and controls before direct replay.
