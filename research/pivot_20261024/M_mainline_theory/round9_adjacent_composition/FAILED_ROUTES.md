# M9 failed methods and unclosed interfaces

This record distinguishes disproved restrictions, unrealized source
candidates, and a genuinely unresolved theorem. It does not claim that
failure of one construction gives a full-chain lower bound.

## 1. Unproved hierarchy contiguity

Flat contiguous optima do not by themselves justify restricting a
hierarchy to intervals. The successful replacement is narrower:
interval_witness.md proves that each ADJACENT problem admits a joint
interval witness within factor two, using a positive weighted sum and
ordered affine reports. It does not prove complete-chain intervalization
or that every minimax optimum is supported by a weighted sum.

## 2. Three nonempty adjacent edge sets do not give one path

A3(T) and B4(T) are nonempty, and tau34<=T provides a separate affordable
middle edge. Its endpoints need not be in the extension sets. The exact
criterion is an actual refinement edge from A3(C T) to B4(C T). This
existence remains unproved in general; choosing unrelated good partitions
at each capacity is not a construction.

## 3. Pigeonhole with intersections instead of whole-cell containment

Four cells and three cells do not force two whole fine cells inside one
coarse cell unless a refinement relation is already known. The example
P2=1234|56, P3=12|34|56, Q4=13|2|4|56 shows failure even when Q4 and P3
share the same two-cell ancestor. With interval witnesses the remaining
quartet pattern is P3|S=12|34 and Q4|S=1|23|4.

Entropy monotonicity bounds R(B1 union B2) by R(C) only when C contains
both entire cells. Mere intersection is insufficient. The proved 2t/3t
composition theorem states and preserves the correct containment condition.

## 4. Blind insertion of an affordable pair

An affordable original pair lying inside the three-cell ancestor can
usually be inserted into its four-cell refinement while retaining one
disjoint old pair. If the old four-cell partition has two pairs and the
new pair hits both, no such disjoint pair remains. This forces a 4+1+1
three-cell shape. The insertion proof alone stops there; composition.md
records further conditional repairs and the remaining ancestor conflict.
This is a limitation of the repair, not a realized counterexample.

## 5. One-buffer hiding of an intermediate risk scale

An attempted family made a coarse-aligned 2/3 witness pay for a buffer
against a heavy anchor, while another 3/4 witness retained a central pair
incompatible with that coarse layer. It sought to make every alternative
fine merge expensive while suppressing the buffer's original entropy.

Under the stated comparable-anchored-cost hypotheses, the two minority
label masses are comparable. The exact inequality
J(D,F)<=(m_D delta)/(m_F eta) H_F therefore creates a cheap alternative.
The explicit six-state replacement in counterexample_route.md preserves
the coarse ancestor and checks all four real denominators. Changing tail
scales within those hypotheses cannot rescue this mechanism.

## 6. A same-half three-cell guard with incompatible entropy scales

A second, unrealized guard candidate required original entropy O(w),
three-cell merged entropy O(rw), and every pair's merged entropy Omega(rw),
where r tends to infinity. The new tradeoff

    min_pair R(pair) <= (1+1/(2 log 2)) sqrt(H R(all three))

forces one pair to have entropy O(sqrt(r)w). The candidate's simultaneous
requirements are therefore impossible. It never became a legal six-state
source, and no numerical search was run to pursue it.

## 7. Earlier fixed-flat-layer obstructions

The accepted M8 exact-flat3 obstruction has an explicit alternative full
chain with bounded price. A new consequence of its accepted interfaces,
recorded in counterexample_route.md, bounds the full price by <3 eventually.
Its fixed-flat3 finest-refinement divergence does not lower-bound tau2345/T.
No old pair enumeration or certificate was rerun.

## Actual remaining gap

The universal C is neither proved nor disproved. The missing step is a
source-independent-threshold exchange aligning the coarse ancestors and
resolving the stated local crossings using the independent low-price
3/4 witness. The present conditional exchanges and entropy inequalities
are new results; they do not authorize declaring that missing step true.
No rejected numerical outputs exist: numerical/training runs were zero.
