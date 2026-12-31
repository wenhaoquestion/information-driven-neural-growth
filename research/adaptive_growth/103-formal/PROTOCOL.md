# How wide must a noisy address measurement be?

[Issue #103](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/103) · [Prior noise model](../91-formal/PROTOCOL.md) · [Matrix](../67-formal/PROTOCOL.md)

## Costs, inputs and decision

Use d ≥ 3, n = 2^d, 1 ≤ s ≤ d. Nature fixes (i,j,b) before the learner's private coins. Keep every original bit, complement and tagged probe. The original row sum and T = d + nd + 2n³ determine the correct action. A wrong keep/edit decision costs 2n. Add every nonzero mask of weight at most s on i and separately on j gated to each outer block, zero on inactive blocks before noise. No mask reads b or crosses blocks. Extra checks leave scoring unchanged.

Allow at most three batches with unrestricted choices fixed before their own replies, free stopping and common private randomness. Every read costs one and flips independently with probability 1/8, including every repeat. Minimize the maximum over rows of the expected sum of purchases and terminal regret. No access, placement, decoding or storage charge. Use the released project inputs, public primary literature and fresh offline mathematics or exact synthetic checks. No prediction panel or held data.

Test order d²/s with absolute constants. Seek sufficiency by grouping disjoint sets of at most s bits within each address and buying a fixed code per group. Seek necessity by counting the individual input positions of each second measurement while retaining the likelihood and fee of one noisy bit. Include arbitrary adaptive queries, direct probes, random guesses and expensive paths. A legal policy of smaller order on any sequence defeats the uniform floor. Any row violating a proposed upper bound refutes it. Failure to decode an address alone is insufficient. Recover both endpoints, kernel-check a decisive bound in Lean 4.34.1 and separate any paper steps.

## Exact finite controls

Use fresh uniform tie breaking among nearest addresses in the finite experiments. In analytical upper bounds choose the smaller index on ties. Prefer stopping then keeping on other deterministic ties. A declared fair coin may randomize actions. Compare maximum expected bills exactly.

At d = 4 spend 12 reads on each address and 9 on the final first tag-zero probe at the estimated pair. Always read the inner address gated to the estimated outer block. Majority decides the edit. Test all rows, active and inactive gates, repeated purchases, ties and the unchanged score. Include the fair immediate guess and the following fixed lists, using integer masks with low bit first.

* Width one repeats each individual bit three times.
* Paired width two uses masks 1, 2, 3, 4, 8, 12 twice each.
* Overlapping width two uses every singleton and pair once plus 3 and 12 again.
* Even-only width two uses all six pairs twice each, to test a complement ambiguity.
* Full width uses masks 4 through 15 once each.

Also test d = 8 for the individual and paired designs, doubling each repetition count on each four-bit group and using 17 final copies. Use exact group enumeration and translation symmetry there. Preserve losses against the guess and ties. These are fixed comparators, without a claim of finite optimality. Check the input-position argument on finite masks and the analytical constants independently.

## Public calculation for a separate check

Public arithmetic check. A two-bit address group (x,y) is encoded as (x,x,y,y,x XOR y,x XOR y). Each reply flips independently with probability 1/8. Decode by nearest Hamming distance, choosing uniformly among ties. Find the exact probability of correct group recovery and justify it. Two independent four-bit addresses are each measured as two such groups, for 24 paid reads. The second address is active only when the first estimate is correct, otherwise its noiseless replies are all zero. Then pay for nine independent noisy copies of a probe whose true bit is b if both addresses were estimated correctly and zero otherwise. Decide b by majority. Each read costs one. A mistake costs 32. Give the worst expected total over addresses and b, exactly or by a formula, and compare with a fair immediate guess.
