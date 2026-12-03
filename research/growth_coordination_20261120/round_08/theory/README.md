# What the hidden interaction costs to miss, find and learn

On the registered parity source, the best predictor using all twelve main effects pays **0.678522 expected nats per changed visit**. A predictor with the true signed pair and its correct coefficients pays **0.414582**. Even giving the first predictor all **65 other pair products** leaves its optimum unchanged. The difference, **0.263940 nats per visit**, accumulates to **2,702.75 expected nats** over the 10,240 changed visits of a retained linear head. This finite population result allows its coefficients to adapt after every label. Both predictors see every raw bit. [Proof and 8,192-state enumeration](LINEAR.md)

| Question | Finite answer |
|---|---|
| How quickly can the growing head use the right product? | Its fixed 66-pair calendar, 64-visit trials and four permanent slots force at least **1,920.07 expected forecasts** with the true coefficient missing or zero after onset. Including early learning gives **at least 507.45 expected excess nats** against the generating predictor. This allows lucky pre-onset admissions and immediate success at every eligible true-pair review. [Schedule and training proof](DISCOVERY.md) |
| What does a successful review establish? | A mixture likelihood ratio of at least 10 favors a signed offset over the probabilities issued by this parent on this block. Under conditional calibration, one fresh block has false-admission probability at most **4/49**. For a parent held at exactly \(1/2\) with fresh fair labels, the exact probability is **0.3690% per eligible block**. Across the registered 192 calendar blocks there is a **50.82%** chance of at least one false fill and a **0.557%** chance of filling all four slots in that reference model. [Evidence assumptions and exact occupancy](EVIDENCE.md) |
| When does admission change a forecast? | An admission after label \(t\) creates a zero coefficient. Forecast \(t+1\) agrees with the continuing parent, its label supplies the first update, and the coefficient can first affect forecast \(t+2\). Large accumulated gradients slow subsequent learning. [Optimizer bound](DISCOVERY.md) · [Production trace](CHECK.md) |
| What does search spend? | A successful block alone uses **64 shadow pair products, 320 offset forecasts and 320 evidence updates**. Failed trials incur the same work. A fixed four-pair learner skips deployment search but pays to screen all 66 warm pairs and refit its chosen four. [Costs of all four policies](DISCOVERY.md) |

Under the population permutation, conditional on the warm anchor, only 55 pairs could be the hidden pair. A warm-selected fixed-four roster contains it with probability at most \(4/55\), giving a **2,506.18-nat** lower bound on this control's expected post-change excess against the oracle. The growing and fixed-four numbers are both lower bounds against that oracle. Their difference cannot establish which trained policy wins. The stationary and main-effect-change controls have zero population approximation cost for a correctly fitted linear head. [Comparator assumptions](LINEAR.md)

Two counterexamples delimit the interpretation. A purely additive source can admit a nongenerating pair **97.95%** of the time in one block when the parent gets the overall event rate right but underfits the main effects. A separate positive-probability trace makes the implemented learner admit four wrong pairs by visit 256. Its permanent capacity then excludes the true pair for every continuation. The independent replay reproduced all four block decisions and their scores within \(1.43\times10^{-14}\) nats. [Additive counterexample](EVIDENCE.md) · [Permanent false fills](CHECK.md)

## What the registered learner actually admitted

An independent reconstruction of all **884,736** growing-head forecasts across the 72 deployments found the following terminal occupancies. A false fill here means an admission of a pair absent from the generating logit at the time of the review. Each condition had 24 routes with four slots apiece. The 64-row fair-parent calibration is a separate reference law. [Reconstructed inputs, visits and gates](CONTROL_FILLS.md)

| Source | True admissions | False admissions, before / after onset | Occupied / unused slots |
|---|---:|---:|---:|
| Hidden parity | 24 | 4 / 10 | 38 / 58 |
| Main-effect change | 0 | 4 / 15 | 19 / 77 |
| Stationary | 0 | 4 / 17 | 21 / 75 |

The true product passed its first complete post-change trial in every parity run. Its first possible trained contribution was a median **1,857 visits after onset**. Across those seeds growth saved **1,891.85 nats** per deployment against the warm-fixed four and incurred **261.49 more** than fitting all 66 pairs. Warm selection already included the true pair on two seeds, and fixed four won both. [Registered loss comparisons](../prototype/README.md)

## Reproduce

Run these commands from the project root. The first two use the Python standard library. The remaining checks compare independent calculations against the implementation and the registered deployment ledgers.

~~~sh
python3 -B research/growth_coordination_20261120/round_08/theory/check_linear_projection.py
python3 -B research/growth_coordination_20261120/round_08/theory/check_discovery_cost.py
.venv/bin/python -B research/growth_coordination_20261120/round_08/theory/check_evidence.py --prototype
.venv/bin/python -B research/growth_coordination_20261120/round_08/theory/check_interactions.py --prototype
.venv/bin/python -B research/growth_coordination_20261120/round_08/theory/check_control_fills.py
~~~
