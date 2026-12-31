# The branch with posterior 9/10

If the first bit announces whether the two readings agree,
the high service leaf after agreement is {110,111}. Let
t = R(3/4), h = R(27/28), v = R(9/10) with retention optimized
on A, and C = 5199/784 the cost of switching on 111. Relative to
an edit with free holding and the same refinement cost, the
retained agreement tree costs

    L(1) − L(3) + (10v − 3t − 7C)/32.

With the released upper witness on t this can be nonpositive only
if v < 6.971154. Our lower certificate gives **v ≥ 6.965818015375**.
Consequently matching the edit requires t > 7.493054.
Only declining the lease and leaving exactly one even register
empty can still work on this high leaf. Those are necessary
conditions. No code attaining the floor is known.

## Two relaxations

[The scalar calculation](prices.json) uses the paid two-hop
[proof](../248-discovery/bit.pdf#page=6) at 9/10. All word caps
may reach three with no lease fee in that relaxation. For every
mask use the strongest whole bound before minimizing. A separate
subset check prices all collisions. The scalar floor 6.883947880701
alone leaves the sign unresolved. Only masks 23, 31, 47, 63 and
their rotations by two need further tests at 6.971154.

For those masks [the grouped calculation](service.json) reuses
[the paired-output argument](../224-discovery/lease.pdf#page=4)
with new coefficients and transfer prices. At even i write X,Y
for current signs at i and i+1 and U,W for signs one request
earlier at i−2 and i−1. Z,V are the corresponding pair one site
before X,U. At positive requests the full reachable conditional
means at i+1 and i+2 are

    (40X + 4Z + 27V)/80          (4(X+Y) + 27(U+W))/80.

Drop lag terms at zero. Subtract their squared norms from 12 to
obtain 5.83453125 across all requests. Add 1/8 per register,
actual word charges and the squared discrepancies from these
means. This decomposition uses independent site chains and the
3/4 regression coefficient at one step. Missing registers restrict
the actual program, never the reference. Plain opening can reproduce
every legal initial write. Repeat location three in the first two
slots and remove the opening from the path calculation.

For each even i pair the output at i+2 with the odd one at i+3.
Both use the same partition sent first by i+1. Disclose the strict
prefixes of the varied signs and unrelated inputs, leaving descendants
of lag samples unconditioned. The fresh and lag signs have weights
7,1 about their disclosed predecessors or 1,1 initially. Keep the
same first partition at i for both values of Y at fixed W.
A common second book must cover each first cell seen by that
receiver. Use the group relaxation of [pages 5–7](../224-discovery/lease.tex).
It splits cells into disjoint pairs or singletons, enumerates
partitions of four or eight rows and prices the shortest legal
binary books. The two sums of squares above replace the earlier
coefficients throughout, including the charge for a future
collision. The conditional variance identity and the communication
paths are unchanged.

[service.py](service.py) gives the five proof parameters M,A,B,c,D
per block. Here c is a fraction of a discrepancy reserved for the
previous block, unrelated to the refinement price. M charges losing
X on the first hop and deducts it in the adjacent account on the
same event. A and B charge a lost two-hop path against a forced
erasure next request. When the adjacent first partition merges
both Y values at fixed W, only the second reception can carry
the pair X,Y to the next even output via storage. Charge c times
the remaining variance of 27(X+Y)/80 less D. Deduct that fraction
of the next squared discrepancy and add D there on the same
history. Without that storage use the [empty-site argument](../224-discovery/EMPTY.md).
The advance 0.02 is below 7(27/80)²/16. Prices are nonnegative
with the same zero and unit restrictions as in the published proof.
Round individual lower terms down. No transfer changes the service
bill or gives a learner the hidden order.

## Checks and limits

[specialize.py](specialize.py) writes local copies of the pinned
moment and pair-distance routines with square denominator 80²,
and the corresponding partition checks with the three coefficients
above. It omits the separate terminal replacement. The first check
uses label partitions, moments and sorted prefix lengths. The
second generates subsets, pair distances and binary trees. Both
retain the published integer scales, 10¹² for raw errors and 10⁹
for the grouped accounts, with downward division.

| Mask | Decline floor | Lease floor even with free movement after paying 1/40 |
| --- | ---: | ---: |
| 23 | 6.981700 | 6.991205 |
| 31 | 6.974432 | 6.983937 |
| 47 | 6.965818 | 6.974712 |
| 63 | 6.977367 | 6.990300 |

The first calculation also separates stationary from moving routes.
[audit.py](audit.py) checks all 4 × 3 × (1 + 36) block sums,
rotations and every paid route via a six-state shortest path.
The table rounds down. The released [count-three witness](../212-discovery/policies.json)
is feasible at 9/10 with its original estimators and costs below
7.067163. Exploring the same grouped prices at 27/32 did not
close the larger gap there. No positive claim rests on a price
search, an unattained floor or a timing measurement.

## No paid answer

With only one early bit, the first two readings give three
prefix types 00, disagreements and 11. Their masses are 5/16,
6/16, 5/16. For normalized start A, isolate 11. The two pooled
posteriors are 7/22 and 9/10. Plain service is exact at 7/22.
The v bounds above put the resulting optimum between 5.675397
and 5.707068 including calibration. Isolating 00 instead gives
1/10 and 15/22. For the latter posterior the scalar proof with a
common denominator of 70400 gives a lower bill of 7.2544646
before calibration. This puts the alternative above 5.709319,
a gap exceeding 0.002251. Its unpriced floor alone was inconclusive.

Isolating disagreement or sending a constant yields the prior
posterior. The other starts lose by the [map table](../248-discovery/maps.json)
restricted to the 16 masks constant on each prefix. All relevant
named edit floors exceed the witnesses. Copying either disagreement
prefix to the other preserves the average bill before refitting,
so splitting them cannot tie. Thus only the 11 indicator or
its complement wins on A, with the reflected choice on B.
