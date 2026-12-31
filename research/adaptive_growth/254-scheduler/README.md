# Which residuals justify a second feature?

**Offline round 019 · December 31, 2026** · [Issue #254](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/254) · [Evidence and reviews](EVIDENCE.md) · [Derivation](PROOF.md) · [Reproduce](verify.py)

**Keep a trainable fixed feature as the benchmark. Test whether incoming tasks need different responses to the same input.** In the two-task experiment the strongest reason to add width is that the tasks initially ask for incompatible shapes. When both tasks reverse their earlier votes, one reshaped unit fits both conditional means exactly. Forcing a split on either double reversal adds 3/64 to the bill without improving those predictions.

The next test I would run gives each task a switch that can reflect the input before it reaches the shared unit. That would let two tasks favor opposite half-lines without storing a second unit. If the switch wins after paying for both control bits and their updates, it would identify a cheaper response to conflict.

## What survives a stronger fixed learner?

[The paired study #249](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/249) gave every learner the same nine shapes. Two tasks each cast a noisy vote in each of two rounds. The learner can replace one tuple per round. Adding a permanent slot incurs a fee and an occupancy charge. At zero shape surcharge the optimal adaptive rule adds a slot immediately when the first votes disagree and otherwise never adds one. The best date chosen before the votes is **never**, so the gain over one slot and the gain over the best date are the same saving.

The [additional calculation](PROOF.md) removes the grid. A feature can be any response on the four service inputs. Before seeing the service input, each task chooses a real weight per slot for free. Its only prediction is the weighted sum of the slot responses. Every class can preload before seeing evidence. Only a change of feature direction costs $w$. Slot and creation prices stay fixed. We ask separately whether this stronger fixed learner beats the released policy and what happens when both sides have these freedoms.

| Menu and charges | Best fixed width | Adaptive | Fixed minus adaptive |
|---|---:|---:|---:|
| Released nine shapes, full prices, no shape surcharge | 0.358376 | 0.351670 | 0.006706 |
| Continuous, free search and readouts, $w=1/256$ | 0.352918 | 0.339832 | 0.013086 |
| Continuous, free search, readouts and rewrites | 0.349008 | 0.335612 | 0.013395 |

Expected bills per episode, rounded independently. All three rows favor one slot among fixed widths. In the released row, two resident slots predict better than Adaptive but cost more with full occupancy. One slot also beats Adaptive conditional on shared hidden directions. Neither learner knows that regime when choosing its actions.

- **Challenge to the published bill.** With free search for the stronger fixed rival, its crossover against the unchanged policy (bill 5900047/16777216) is between 0.0024645175 and 0.0024645176 per feature change. Below it the rival wins. Above it the published policy wins. At the boundary they tie. Charging both the original search price moves the crossover to about 0.0010228524.
- **Matched comparison.** Throughout $0\le w\le1/256$, when both learners get the continuous menu, waiting on an initial conflict costs more than an immediate split, even if a waiting learner gets all subsequent writes free. Agreement never warrants creation. A fixed width or a date chosen in advance costs **over 0.01308 more** per episode. The calculation prices a slot as a whole and assumes free continuous precision. It establishes no hardware saving.

## Where the other four results change the decision

| Test | Finding | Decision |
|---|---|---|
| [One bit for the whole network #251](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/251) | If all later decisions share one bit, majority wins and the optimized editing gain is exactly zero. With the full log for service, a wiring bit alone preserves the whole positive gain. | Optimize the message for the joint job. A forced unanimity bit can make editing look useful while raising the overall bill. |
| [Repeated verification #253](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/253) | Three replies separate individual endpoint laws, yet mixtures still match. Four free replies give a protected improvement at positive allowance. Refitting alone suffices. At 0.01 for the record and 0.01 per reply, no advance lottery improves the benchmark. | Test whether paying only to continue on selected histories changes the purchase decision. Free evidence by itself cannot identify a need to change installation. |
| [Sharing search capacity #250](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/250) | Seven batches can retain the lower peak read budget when both hidden addresses are frequent. Allowing a single address and arbitrary imbalance raises the required peak from order d²√m to md² for m edits and d-bit addresses. | Check which exceptional inputs the guarantee covers. A promised single exception removes the one-word reference from the permitted inputs. |
| [Sparse address changes #252](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/252) | Under the stated numerical allowances, a one-millionth toll on actual changes still pays after the flat fee. Charging every episode reverses the sign. Charging every visit to the band leaves it unresolved. | Price the triggering event and include the learner’s response to the toll. A fixed selector circuit can exploit the evidence. |

The experiments use different losses and observation rules. Their bills cannot be averaged. The common lesson is to give a fixed system the same evidence, let it optimize the parts that can change without growth, and charge for what remains scarce. In the scalar experiment the surviving restriction is a common output direction. A task-specific nonlinear readout could remove it. In the network experiment the choice of which observation to transmit can erase the advantage of editing.

## Five independent next tests

These are proposals for offline work. Each uses only its own predecessor and controls.

1. **Synthetic** — Can a task-specific input reflection replace width? In [#249](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/249) let each task send either x or −x to all its slots. Choose both signs after pilots, before service. Keep the nine shapes and one tuple write. Offer every class the option to reserve two sign bits before the pilots, initialized to identity. Price both bits together per period and charge 1/256 per actual flip outside the tuple budget. At zero reservation price and at 1/112, optimize single, resident, adaptive and precommitted designs. Check whether conflict still calls for creation. Include fixed signs and free flips as controls.

2. **Discovery** — Is it worth refining the wiring message only on selected logs? In [#251](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/251) broadcast one bit, irrevocably choose the wires, then optionally buy one further public bit for all remaining decisions. The purchase can depend only on the first bit. Both bits may encode the same three readings. Optimize starts, message trees and service separately for fixed and editable classes at prices zero and 1/40 per second bit. Bound where editing pays. Compare mandatory refinement, majority first and full-log service. Forbid information through silence.

3. **Theory** — Does stopping after seeing replies make verification affordable? In [#253](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/253) charge 0.01 for the record, then reveal the delivered pair before committing to any audit. Permit a decision after every reply at 0.01 each. Keep the same unknown tuple law, warning, service and protection constraint. Can any policy with finite expected spend beat nonpurchase at positive allowance? Compare a cap of four, advance lotteries and free disclosure. A lower bound must cover decisions to continue on rare histories.

4. **Formal** — Does one promised exception suffice to require the larger reserve? In [#250](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/250) promise exactly one minority edit and require distinct outer words at Hamming distance one. Exclude every all-equal input, including from the expected bill constraint. Hide the exceptional row and coordinate. Determine the seven-list cap order at the same bill, comparing a revealed row and a revealed coordinate separately. Justify any use of an illegal reference by a bound on legal inputs. Check the decisive transfer or construction in Lean.

5. **Mechanism** — How reliable must the band indicator be for the override to pay? In [#252](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/252) independently flip the indicator with probability e after the old fit. Only the selector observes this corrupted indicator. The new encoder may use the resulting address, and the decoder still sees the exact score and address. Charge the flat millionth and one millionth on every actual override including false triggers. Keep six exceptions, one alignment and both old visits. Test e = 0.01 against the optimized common selector. Compare perfect and fair-coin indicators and bound the first loss of strict gain under reoptimization.
