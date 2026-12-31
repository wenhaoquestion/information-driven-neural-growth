# A finite search for upper bounds

Reuse the [released three-mode interface](../188-discovery/DESIGN.md)
on both difficult counts. Sites are cyclic. All six sites store six
bits. Keep A. Use plain without storage for the easy counts. Compare
against decline with optional switching on 111. Include all schedules,
even those that later fail the comparison. Within this family test
all 27 opening triples and all 64 complete-report masks at request
two. The resulting joint search has 1728 candidates per schedule.
Use bits 0 and 1 for signs minus and plus. At the two counts take
(a,b) = (28,63) and (4,81) respectively in sign units of 1/224.

## Local rules

At zero use plain, keeping the three fresh bits padded with zeros.
Use the published opening L,E,R at even origins 0,2,4 at request
one. Odd origins always use L. A complete report sends fresh and
lag in two bits on a short link. On a wide one use 0,10,110,111 for
the two change flags in binary order (lag reference zero at one).
The relay decodes and uses its actual next receiver's cap. Partial
reports and substitutions stay as released. Keep three fresh bits
then three reported lags with substitutions. Use the published
mean formulas with weak coefficient a, strong lag coefficient b,
and zero lag estimate on an omission at one.

At two each origin independently uses a full report, or the
published priority report on changes. Each recovers the fresh sign.
Index a first report by twice the fresh change plus lag change for
full, or 0,1,2 for priority. A priority index 2 omits the lag.
Even relays forward the preceding odd report, recoding at the
second cap. The odd output uses 112X+aZ+bV with an omitted V
substituted by 3/4 of its stored reference sign.

As in [the table description](../188-discovery/TABLES.md), for even
i optimize the second word from i+1 into i+2 on (first report from
i, W) preserving X. Both endpoints share the prior bits at i,i+1,
the two lag references and the first report from i+1. Estimate
b(U+W) with the receiver's extra private bit and add a(X+Y).
Optimize all partitions within this context at the actual cap.

At the boundary keep the same bit layout and shared three-bit
book label as in the release. There is one decoder variant bit,
used only at the odd site. Drop unreachable omission symbols for
full reports. Fit the two terminal books from each even site at
the two caps separately, preserving the even lag in the first
word. Use the released posterior summaries and target 112X+bV.
Include 3a/4 times the previous sign for each missing weak term.
Use the released first-fit packing. If it needs over eight labels
for either previous fresh bit, also try reducing either or both
caps. Keep the best fitting candidate. Reject an infeasible rule.
Keep the released deterministic order for local optimization.

## Selection

Use exact local projection costs for design. For every reduced
six-round schedule minimize the count-conditional bill, breaking
ties by expected extra length, opening triple, then integer mask.
Retain the counts of equal-cost winners before those tie breaks.
Test both stationary parities and record best bills by exact number
of moves, including zero. Choose fewest paid bits then smallest
schedule in each group. The first placement is repeated in the
two unused slots. Preserve all movement-price intersections and
ties. Seal the resulting maps and schedules before scoring all
selected programs from actual local states against both orders.

These optima concern a restricted set of programs. The unrestricted
comparison uses independent lower bounds. The earlier feasible
bills remain available as external controls.
