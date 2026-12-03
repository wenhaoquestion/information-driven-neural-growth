# Controlled growth after a change in a branch's predictive value

## Protocol specified before running the experiment

Run the shared-offset model with incoming probability 0.5, one fair binary gate, its standard five calibration offsets and 33-point common-offset null grid, \(\alpha=0.05\), and the standard 32-leaf cap. With one binary gate a split produces two terminal contexts. Fix 40 simulation seeds, 49900 through 49939. Each seed gets 256 warm-up observations and 2,400 subsequent scored observations. Generate a fair bit and an independent uniform draw per observation. Use the same draws for the change and no-change conditions.

Warm-up outcomes have probability 0.5. In the change condition, the subsequent outcome has log-odds \(+1\) for gate 1 and \(-1\) for gate 0. In the no-change condition the probability stays 0.5. Each arm sees one chronological stream. After warm-up, make a complete copy of the model and freeze its routing at its existing width. Both arms continue to update the calibration of their served leaves after scoring each prediction.

The primary contrast is the growing minus frozen mean natural log loss per post-change observation, paired within each seed. Report an approximate 95% interval from seed-level differences, width, and median/range of post-change split delays. Keep any warm-up promotions and report them separately. Also report promotions over the entire no-change stream. Inspect the first new child forecasts against an independent reconstruction from **all** the parent shadow's pre-split observations, and record their alignment with the new signal immediately, after 128 further observations, and at the end. Summarize the first 256 and last 512 scored visits to show the time course. The deliberate signal is exactly representable by the model's offset grid.

## Observed results

The growing arm split in all 40 changed streams and in none of the 40 no-change controls. All warm-ups finished with one leaf. The changed streams finished with two leaves, and their frozen copies finished with one. Mean loss fell by **0.09528 nats per scored observation** when routing could grow. The paired 95% normal approximation over the 40 seed-level differences was \([-0.09779,-0.09277]\) in growing-minus-frozen units.

| Condition | Growing log loss | Frozen log loss | Growing minus frozen |
|---|---:|---:|---:|
| Change, all 2,400 scored visits | 0.59787 | 0.69315 | −0.09528 |
| No change, all 2,400 scored visits | 0.69315 | 0.69315 | 0.00000 |

The changed streams show a small initial benefit. Growing minus frozen was −0.00647 in the first 256 scored visits and −0.10664 in the last 512.

The signal changes only the conditional risk. Its two true positive probabilities are 0.26894 and 0.73106. Their equally weighted mean stays at 0.5, so even the best common calibration intercept has expected log loss \(\ln2\). A predictor that knows the new branch rates saves \(\ln2-h(\operatorname{logistic}(1))=0.11094\) nats per observation in expectation. The growing arm had to accumulate evidence before it could use the gate. The median count from the change through the triggering observation was **292**, with a range of **82 to 587**. The next prediction was the first to use the new routing.

The mean warm-up posterior weight on the zero offset was 0.99999997. To follow the new children, we measured \([1-\widehat p(0)+\widehat p(1)]/2\), whose population target after the change is 0.73106. The seed mean was **0.66645 immediately after promotion**, **0.71513 after 128 more visits**, and **0.73106 at the end**. At every promotion, a separate calculation reconstructed both served child forecasts from the pre-split counts, including the warm-up. The maximum absolute difference was \(4.83\times10^{-15}\). A second check reconstructed each frozen arm's terminal forecast using the entire sequence, confirming that its calibration continued to update.

Zero promotions in 40 no-change trials gives a one-sided 95% binomial upper confidence limit of 7.22% for promotion by the end of this particular experiment. The lifetime mathematical guarantee spends 2.5% at the root and 5% over all binary addresses. The experiment illustrates a known, representable interaction and the delay in acting on it. Generalization to observed demand requires chronological city evaluations. [False-split theorem](THEORY.md)

## Reproduce

Run from the project root. The script imports the same calibrated tree used by the application and uses deterministic seeded streams. Add the optional flag for every seed's paired values. [Simulation](shift.py) · [Model implementation](branch.py)

~~~sh
.venv/bin/python research/continuation_20261120/application/shared_offset/shift.py --per-seed
~~~
