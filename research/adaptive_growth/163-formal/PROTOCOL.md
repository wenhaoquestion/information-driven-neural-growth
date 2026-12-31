# Shared capacity with six synchronized lists

[Issue #163](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/163) · [Menu](../67-formal/PROTOCOL.md) · [Batch bounds](../127-formal/README.md) · [Single reserve](../139-formal/README.md) · [Sequential pool](../151-formal/README.md)

## Decision

Fix d ≥ 3, n = 2^d and m = ceil(d / ln d) with natural logarithms. Use all original width-one columns, including complements and tags. Every row is fixed before private randomness. Each read chooses one edit and one column, costs one and flips independently with probability 1/8. Commit a list across the pool before receiving any of its answers. Allow arbitrary joint seeds, full feedback between lists and early stopping within a limit of six lists. Return all m decisions. Bound total reads Q by K on every path, separately from the maximum over row vectors of E[Q + 2n H] for H mistakes.

Determine the least order of K supporting bill O(md ln d). Compare unrestricted pooling and separate six-list reserves. Test whether the simultaneous need for recovery forces a larger cap than in the sequential pool. Try transferring histories of several edits together to untouched blocks and delaying the selection of a single difficult coordinate until the fourth list is fixed. Test the opposing strategy of a smaller recovery pool paid for by higher initial confidence. Account for all rare events. One overlong path or a vector exceeding the promised bill refutes an allocation. A cheaper legal synchronized strategy defeats a proposed floor. A lower bound must allow policies that skip decoding.

Use public primary literature, released project proofs and controls, new offline proofs and exact synthetic arithmetic. No field outcomes or prediction panel. Check a decisive finite bound with Lean 4.34.1, report kernel replay and axioms, and identify all additional paper arguments.

## Matched finite checks

At depth 4 use three edits, with three copies per address bit and per validation orientation. At depth 8 use four edits and seven copies each. The first three lists estimate outer bits by majority, then gated inner bits in the estimated block, then both tag-zero orientations at that pair by separate majorities. Accept agreements. For d in {4,8} put R = 2d+1 and P equal to the initial price per edit. Set the total cap to m times P plus m times one of {0, 2d+R, 6d+R, R²}.

Each retry uses odd t ≤ R copies per address bit, then R of the first tag-zero probe, with fresh noise in the same three stages. Its cost is 2dt+R. For t = 0 guess fairly at zero further cost. Choose all retry sizes before any retries answer. Use the following comparisons.

* In index order serve as many full retries as fit, then one shorter retry at the largest affordable odd size if possible. Guess for the rest. Count every last read, partial retry, wrong agreement, retry error and guess.
* Minimize the conditional worst bill over the same retry menu given the number rejected, pooled or with equal separate reserves. Allow unused capacity. Retain tied optimal sorted size multisets. Assign larger sizes to earlier rejections. Include the fixed equal-size controls of the single-reserve paper where feasible.
* Include immediate guessing and the released unrestricted pooled walk with lead 1 and one copy per validation orientation at four, lead 2 and five copies at eight. Honor agreement at exhaustion and guess on all unfinished edits. Compare worst bills and retain all winning ties. No global finite optimality claim.
* Verify the synchronized allocation by an independent enumeration of rejection patterns, covering both bit values and simultaneous failures. Reproduce the prior controls. Report exact fractions.

## Public calculation for independent checking

Public arithmetic problem. There are three independent noisy edits, each with two four-bit addresses and a bit b. Every read costs one and flips independently with probability 1/8. A wrong decision costs 32. In three synchronized batches, estimate each outer bit by majority of three, then each inner bit in the estimated block by majority of three (inactive fields are zero), then read three copies of each of two probes at that pair. Before noise the pair gives (b,b) on a hit and (0,1) otherwise. Take the two majorities separately and accept their common bit on agreement. Among disagreements in index order, retry the first with nine fresh reads per address bit, the second with one per address bit, and guess fairly on the third if present. In both retries use the same two address stages with the new copy counts and then nine copies of the first probe at the new pair. Return its majority even on the final read. These retries share three more synchronized batches. What are the exact probability of at least one forced guess, expected total read fees and worst expected total bill over fixed rows? Give a formula and six decimals.
