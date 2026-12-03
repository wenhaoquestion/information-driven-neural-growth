# When growth can beat the fixed one-step bank

**Verdict for the lead.** A proposal can fire as soon as one bit improves on a shared offset. To earn a sustained saving over the fixed bank, the selected split must also expose a conditional predictor that beats the best one-bit explanation already available to that bank. The new law must persist long enough to cover detection and learning. A detectable noisy AND satisfies all three conditions. A single-bit control and a noisy XOR show how either the approximation gain or the proposal can fail. [Conditions, example and finite-horizon proof](REFINEMENT.md) · [XOR counterexample](PARITY.md)

**Quantitative prediction.** Take two independent fair bits, incoming probability 0.5, and success probability \(\sigma(-2)\) except when both bits are one, where it is \(\sigma(2)\). Both original proposals have positive score slope, **0.08934 nats per visit**. Whichever bit wins, its new child banks can use the other bit. The predicted loss falls from **0.52924 to 0.36533 nats per visit**. Conditional on the first promotion during this persistent IID regime, **167 further visits** suffice for at least a 95% probability that the locally guarded model beats the fixed bank on full-deployment cumulative log loss. The triggering visit still uses the parent. [Conditional guarantee](REFINEMENT.md) · [Enumeration of the 45 distinct parent forecasts](check_horizon.py)

## Independent prequential check

All 16 seeds used the same balanced 256-visit warm-up, followed by 32,768 fresh scored visits each. Predictions preceded labels. The larger fixed table warmed its four cell predictors on those same observations. For noisy AND, all 16 roots promoted between visits 181 and 285 after the change. Nine chose the first bit and seven the second. The independent forecast reconstruction reproduced the deployed model's four arm probabilities on the first 2,048 visits of one seed per condition within \(5.65\times10^{-14}\), including child initialization and the nested promotion. [All losses, event times and checks](check_bank.json)

| Mean loss in nats per visit | Fixed one-step | First refinement only | Hard growth | Local guard | Global guard | Fixed four-cell table |
|---|---:|---:|---:|---:|---:|---:|
| Noisy AND, full deployment | 0.529594 | 0.367185 | 0.367213 | 0.367217 | 0.367234 | 0.368537 |
| Noisy AND, final half | 0.528105 | 0.364675 | 0.364675 | 0.364675 | 0.364675 | 0.364675 |
| Single-bit control, full deployment | 0.369003 | 0.366977 | 0.366977 | 0.366998 | 0.366998 | 0.368961 |
| Single-bit control, final half | 0.365209 | 0.365209 | 0.365209 | 0.365209 | 0.365209 | 0.365209 |

On AND, **local minus fixed was −5,320.74 cumulative nats** per full deployment, averaged over seeds. In the final half, the observed saving of 0.16343 nats per visit (seed standard error 0.00103) agrees with the predicted 0.16391. The larger fixed table reached the same late loss. In the single-bit control the local guard saved 65.69 cumulative nats after the change, yet its late saving was zero. Transient relearning can improve finite-horizon scores even when the two model classes have the same limiting risk. [Count-based trajectories](check_bank.py)

**Detection failure.** For noisy XOR, either individual bit and the label have the exact fair-null marginal law, although the pair predicts the outcome. A fixed four-cell table can save 0.11094 nats per visit over the one-step bank. After the specified 8,192 balanced warm visits, the lifetime detector's probability of *ever* opening is at most 0.00001832. The candidate scores may depend on one another. The proof bounds each prospective score in its own projected stream. [Derivation and warm-state bound](PARITY.md)

**Interpretation.** These checks establish a representational gain over a specified parent and a condition for realizing it on future samples. A prespecified four-cell fixed table already represents the truth. Choosing between preallocation and growth requires a matched future deployment and measured state and work. The five previous bank comparisons establish a stronger incumbent for that test. [Round-three synthesis](../../round_03/SYNTHESIS.md) · [Round-four comparison](../BRIEF.md)

## Reproduce

Run from the project root using the project Python environment. The first command prints the saved JSON. The second independently enumerates all parent forecasts and computes the conditional guarantee.

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_04/theory/check_bank.py --prototype
.venv/bin/python -B research/growth_coordination_20261120/round_04/theory/check_horizon.py
~~~

The round-three transition check regenerated the stored prototype replay byte for byte, reran the critical-probability recursion and weak-rate calculations, and verified the 723-visit finite deadline. [Proof receipt](../../round_03/theory/proof_receipt.json)
