# How many final query sets must a learner store?

[Issue #79](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/79) · [Released game](../67-formal/PROTOCOL.md) · [Two-batch control](../67-formal/README.md)

## Timing, choice and falsifiers

Use the released family at d ≥ 3, n = 2^d, N = n² target pairs (i,j), bit b and margin M = 2n. Keep all 2N rows and every column, including signed address bits, block-gated inner bits and all tag probes. The integer threshold is T = d + nd + n²M. Every wrong keep/edit action costs M. A probe hits one target if it distinguishes that target's two bit values.

Nature fixes the row before the private seed. Each seed commits to at most K distinct final sets of columns before any answers. Either stop freely or buy up to two unrestricted batches and at most one menu entry as a third batch. Each chosen batch consists of unread columns and is fixed before its own replies. Pay one per selected column in full. Entries may overlap each other. An entry overlapping any earlier purchase on a path is ineligible on that path. No deletion, rewriting, union or partial purchase. No charge for unselected entries. The same seed may govern the menu, queries, stopping and terminal action. Minimize the maximum over rows of expected fees plus terminal regret on that row.

Let K_C(d) be the least budget permitting a bill at most C d, or infinity if impossible. Seek order n²/d for fixed C > 2, with a sharper leading constant if possible. Test whether C ≤ 2 is achievable. A smaller legal menu attaining the target defeats any necessity bound it violates. Any excess on one row defeats the proposed guarantee. A lower bound must use the same row distribution across seeds. Include ties and negative results. Prefer stopping and then keeping on deterministic ties, then smaller and lexicographically earlier sets. A declared mixture may use either tied action.

## Proposed checks

1. For nonnegative integers u with 2u ≤ n, test the lower certificate B ≥ 2u − K u²/N. Charge early coverage using the two levels of the released game. Bound how much each stored set can save below the cap 2u. Verify the decisive bound in Lean 4.34.1 with kernel replay and axiom reports. Examine separately how many paid reply bits are needed to select a useful final set.
2. Read both addresses in two d-bit batches. Partition the N targets in lexicographic order into groups of at most g, storing one unflipped tag-zero probe per target in its group's entry. Predict at most 2d+g with ceil(N/g) sets. Compare grouping by the unobserved low inner bits, skipping their read and taking the OR of all purchased representatives. Recover two-batch value n by guessing and unrestricted three-batch guarantee 2d+1. Include the two-batch scan of n probes after the outer bits.
3. Independently expand actual binary matrices for d = 3, 4. Check all rows, sums, fees, menu sizes and eligibility for g = 1, 2, 3, 4, d and for skipped-bit groups of sizes 1, 2, 4. Check an equal mixture of two cyclic offsets and a deliberately overlapping entry that must be rejected. Test the inequality for all allowed u on these policies. At d = 4 test the public C = 3 target of 12 with K = 64 using g = 4, and the proposed exclusion of K < 16 using u = 8. Request one separate arithmetic check of this public case if available.

## Inputs and scope

Use the released #69 results and code from the round baseline, public primary literature and fresh synthetic mathematics only. No prediction panel, held data or training claims. Compare [Canonne and Gur, section 4.3](https://arxiv.org/pdf/1702.05678#page=10) and [Kurtz, Theorem 2](https://arxiv.org/pdf/2409.12630#page=5) with the timing, stored objects and assumptions here. Report where the general argument goes beyond the formalization.
