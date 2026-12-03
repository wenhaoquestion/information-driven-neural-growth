# M11 invalid carryovers and scope limits

The frozen L=2b^4 candidate succeeded without a parameter change or a
numerical search. The entries below record assumptions that would have
invalidated the new proof, not fabricated failed numerical experiments.

## 1. State 6 can no longer be forced to remain singleton

The previous scale made every merge involving state 6 much more expensive
than all relevant coarse candidates. At L=2b^4 this is false:
d56~2wb, on the same scale as d12,d34,d45. The actual flat-three optimum
contains 56, and the actual flat-two optimum contains 3456. A proof that
continued to isolate 6 would miss the true denominators and competitors.

Successful replacement: use the complete five-edge cheap-pair path to
classify exact-three partitions, and exhaust the possible cell containing
state 1 for exact two. Both arguments cover noncontiguous cells.

## 2. The pair-16 coefficient is halved relative to m1 L

Now m1=e^-b^4 and L=2b^4, so log(1/m1)=b^4=L/2. Consequently
d16~m1 b^4=m1 L/2. The other four pair-with-6 logarithms remain
asymptotic to L. The corrected table was recalculated on the fixed new
source and checked independently.

## 3. Old U2, U3, and V3(23) are not valid at this scale

The new values are U2~2wb³, U3~4wb, and V3(23)~wb². The old
values with a singleton-6 coarse partition or retained-23 cost wb³
cannot be copied into the full-chain ratio. The actual retained-23
minimizer is 1|234|56. All seven bipartitions of {23,4,5,6} were
calculated; competitors merging 6 were included rather than discarded.

## 4. A fixed-cheapest-pair obstruction alone would not suffice

The lower proof includes both possibilities at exact five. Retaining
23 is charged against the actual third-level denominator. Retaining
any other pair is charged against the actual fifth-level denominator.
Thus changing the fine pair or any ancestor does not escape the lower
bound. A matching-order chain retaining 34 is explicitly supplied.

## 5. Shared ancestry is not required or silently retained

The task returned to the general M9 model. The new unique flat-four
partition keeps 23 together, while the unique flat-two partition
12|3456 separates that pair. They do not share the old optimal ancestor.
This does not invalidate the general-model construction, and no claim
about all possible approximate shared-ancestor witnesses is made.

## 6. A family-specific Theta bound is not a sharp global envelope

The displayed source has tau2345/T=Theta(b), with
b=[log(1/gamma)/2]^(1/4). It gives a lower bound for the source supremum
G6. Its explicit upper chain does not upper-bound G6 over other sources.
The only general upper bound invoked is the already accepted M8
O(sqrt(log(1/gamma))) bound together with T>=1.

The backup L=b^5 was not needed or attempted. The old direct
superexponential strengthening was not substituted for the new result.
Numerical/training runs and rejected numerical outputs: zero. Historical
costs and all old results remain unchanged in their original locations.
