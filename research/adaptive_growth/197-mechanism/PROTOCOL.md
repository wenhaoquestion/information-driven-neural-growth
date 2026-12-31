# Is half linkage enough to read the old weights?

[Issue #197](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/197) · mechanism · offline round 015. Freeze before testing the partial-linkage comparison. Use the [previous law](../185-mechanism/PROTOCOL.md), its released Gaussian and policy evidence, the [decision under unknown dependence](../194-scheduler/README.md) at fe4de96eeecbc198f6a5939223d4020d29b01386, primary literature and new offline mathematics. [Input receipts](inputs.sha256). No empirical or held inputs, issued predictions, field replay or service feedback.

## Commitment

Nature fixes one unknown r from 1/2 to 1 before play. Draw a public score p uniformly from 0.01 through 0.99. Draw a first sign positive with probability p. Copy it with probability r and otherwise redraw independently at p. Hide the coin and r throughout. Use gains (G, HG) per task with independent standard normal amplitudes. Each task permits one optional sign clue of accuracy 0.72 **before** observing its two labels at +1. Label noises are independent standard normal. Serve tasks 1, 2, 1 with original gains, averaging squared error over two outputs and 16 fresh common fair input signs per visit. All input signs, errors and amplitudes are independent.

Commit one program per class for the entire interval before seeing the score. Charge the actual two old weights twice. Only the public score and ordered pair survive. Every new encoder sees those two inputs, then its legal new evidence. No additional retained state. Each weight is in {±0.2, ±0.6, ±1}. The third slot and two bits select among 24 ordered pairs on this grid. Repeats are allowed. No fourth slot.

- **Score** may select a table by p.
- **Pair** may select by p and both frozen weights.
- **Sign** uses just the product sign of the frozen weights to choose between two tables common to all scores.

Reserve 0.600, pay 0.002 per installation including fitting and selection, 0.020 per clue and 0.001 to decode. Count storage, selection and offline work separately. Skip tied clues. Round ties by smaller magnitude then larger signed value. Prefer ordinary rounded predictions at equality, then lexicographic order and earliest message. Keep incumbent or first enumerated on equal candidate bills.

## Falsifier and checks

Compare the three infima of the supremum of expected total cost, allowing asymmetric and randomized strategies. Take the supremum **after** averaging over all scores and histories. A common optimum defeats a strict Pair saving. Bound Sign's shortfall or show equality. Recover full sharing and check independence outside the uncertainty set. Keep optimized endpoints distinct from evaluating a single unchanged program. Prove or test which law is least favorable. Try an affine risk argument using the independent lower bounds. If reducing to one common endpoint is valid, exploit per-score nesting for Pair and preserve common Sign contents until after averaging.

Cover both clue choices, the effect of old fits on subsequent evidence, competitive unrestricted tables and rare events. Use deterministic integration and independent checks of reachable fits, bills and worst-case aggregation. Preserve inconclusive intervals, ties, failures, numerical assumptions and any exploratory refinement. No policy search result alone can establish an optimality comparison.
