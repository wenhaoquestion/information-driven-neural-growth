# A pathwise budget for a noisy width-one edit

[Issue #139](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/139) · [Released columns](../67-formal/PROTOCOL.md) · [Six lists](../127-formal/README.md) · [Sequential control](../115-formal/README.md)

## Decision and falsifiers

Use d ≥ 3, n = 2^d and every original field, complement and tagged probe. Only width-one address reads. Keep the original label sum and threshold. Nature fixes (i,j,b) before private coins. Charge one per read and 2n for an incorrect final bit (zero keeps, one enables). Every reply flips independently with probability 1/8. Maximize the expected sum of fees and regret over rows. Minimize that worst bill subject to a deterministic cap K on total reads on **every** path. Compare at most six committed lists with feedback after every reply. Stopping is free between lists. No feedback within a list.

Bound the smallest cap order permitting expected bill O(d log d). Test for a quadratic requirement even under unlimited feedback. Seek leading constants where possible. Use an all-inactive reference channel and two families of sparse address changes, and test whether each legal column can distinguish more than one candidate from the reference. Cover policies that never reconstruct both addresses. A cheaper legal capped policy refutes a proposed floor. One path exceeding K or one row exceeding a guarantee defeats a construction. Include incomplete attempts, rejections, false agreements and the final action at exhaustion.

Use only released project results, public primary literature and new offline proofs and synthetic checks. No field data or prediction panel. Kernel-check a decisive bound with Lean 4.34.1 and report its axiom set and mathematical scope.

## Policies and finite checks

* Price the released six-list restart and test changing the fallback repetition count. Test simply guessing on rejection. For sequential feedback consider a limited number of timed attempts followed by a reliable fallback with an explicit read deadline. Keep the cost of deadline failures.
* At depths four and eight test the released finite six-list choices (three copies per bit and orientation at depth four, seven at eight) and the order construction (least odd count ≥ 4 log₂ d per address bit and R = 2d+1 per orientation). Let P be the price of the first three lists. Use common caps P, P+6d+R and P+R². Accept agreement of separate tag-zero majorities. At cap P guess fairly on disagreement. At the middle cap use three fresh copies per outer bit then per inner bit in the re-estimated block, then R copies of the first tag-zero probe. At the full cap use R throughout this fallback.
* At each same cap run the released sequential retry family with lead two and three validation copies, and the best reported family choice at each depth. Run through agreement or K reads, paying for incomplete work and guessing fairly if still undecided. An agreement on read K counts. Ties among equal bills remain explicit. Compare with fair immediate guessing, the uncapped policies and the released controls. No claim of global finite optimality.
* Use rational arithmetic. Check the depth-four bills and possible lengths independently, including the full released rows and the budget boundary. Check the reference construction on original columns and a small adaptive tree. Use symmetry at depth eight.

## Public calculation for independent checking

Public arithmetic question. Each read costs one and flips independently with probability 1/8. There are two four-bit addresses i,j and a bit b. Estimate the bits of i one at a time, reading each until ones minus zeros reaches +2 or -2 and taking the leader. Then do the same for j in the estimated block (noiseless zeros in a wrong block). At the estimated pair buy three copies each of two probes. These are (b,b) before noise on a correct pair and (0,1) otherwise. Take separate majorities. On agreement output their common bit, on disagreement restart from scratch. Stop after at most 30 reads total, including partial attempts. Count agreement on the last read. If still undecided after 30 reads, guess fairly. An error costs 32. What are the probability of a forced guess, expected read fees and expected total bill? Give a formula and decimals. Compare with guessing fairly at the start.
