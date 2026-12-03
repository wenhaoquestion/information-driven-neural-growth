# Adding a pair coefficient to an adaptive linear predictor

The growing head found the new interaction on all 24 parity seeds and saved **1,891.85 nats** on average against four interactions selected during warm-up. The full 66-pair head already had the required coefficient and finished **261.49 nats ahead of growth** on average. With a linear change or a stationary law, fitting just the main effects gave the lowest mean loss. [Frozen protocol](PROTOCOL.md) · [Deployable API](API.md) · [All seed-level results](results.json)

## Forecast comparison

The 24 paired seeds in each condition had 384 warm visits and 12,288 scored visits. Until visit 2,049 the warm relationship persisted. The added term was then either a product of two signed features, a single signed feature, or zero. Every policy continued updating the original intercept and all twelve main effects. Each cell below is mean cumulative binary log loss in nats. Smaller is better.

| Change | Growing | Warm fixed four | Full 66 pairs | Main effects only | Bare base |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pair interaction | 6,211.45 | 8,103.30 | 5,949.96 | 8,302.89 | 8,480.96 |
| Linear | 5,678.69 | 5,696.64 | 5,950.09 | 5,677.89 | 8,477.83 |
| Stationary | 7,783.02 | 7,804.12 | 8,123.72 | 7,780.99 | 8,320.28 |

| Change | Growing minus fixed four, nats | Approx. 95% paired interval | Growing minus linear | Growing minus full |
| --- | ---: | ---: | ---: | ---: |
| Pair interaction | −1,891.85 | [−2,197.71, −1,585.98] | −2,091.44 | +261.49 |
| Linear | −17.95 | [−19.33, −16.58] | +0.80 | −271.40 |
| Stationary | −21.10 | [−22.85, −19.35] | +2.03 | −340.70 |

The fixed four already contained the true parity pair on two seeds and won both, by 387.89 nats on average. Growth won all 22 runs where warm selection omitted the pair, by 2,099.10 nats on average. The intervals describe variation across simulated seeds. All four learned models used the same post-label optimizer. Fixed four selected on warm labels and replayed those rows to fit its chosen pairs. The full head trained all 66 pairs throughout warm-up. [Warm selection and initialization](API.md) · [Paired contrasts and warm-membership subgroups](results.json)

## How long discovery took

Each route swept 66 pairs in lexicographic order, giving each a 64-visit slot. The genuinely new pair passed on its first complete post-change test on all 24 seeds. The median wait from onset to the start of that test was 1,792 visits. By the closing label, the model had consumed a median of 1,856 post-onset labels. The next forecast used a coefficient of zero. Its label trained the new coefficient, which could first affect a prediction a median of **1,857 visits after onset** (range 513–4,161). All seeds exposed all 66 pairs to at least one complete review.

![Cumulative admissions of the true pair and paired loss paths on the parity streams](parity_discovery.png)

Across the 24 runs per condition, growth also admitted 14 spurious pairs on parity, 19 on linear change and 21 on stationary streams. Mean unused capacity was 2.42, 3.21 and 3.13 of four slots, respectively. No run filled all four slots. The ln(10) block threshold was tested repeatedly; these counts give its observed behavior under the registered laws. [Parity ledger](parity_ledger.npz) · [Linear-change ledger](linear_ledger.npz) · [Stationary ledger](stationary_ledger.npz)

## What changes at admission

Admission appends a zero coefficient after updating the old model on the closing label. For any baseline and inputs, appending zero leaves the current logit and probability exactly unchanged. For the new product v, the derivative of log loss with respect to that coefficient is (p−y)v. On the first subsequent label, both the expanded and unexpanded copies take the same update on all shared parameters. The expanded head also adds Δv to its new coefficient, with Δ=0.2(y−p)/√G and G evaluated after the squared-residual update. The next forecast can therefore differ by Δ times the training and test signs' products in logit space.

At four actual successive admissions, all 384 tested input/baseline combinations gave bit-identical opening probabilities. Adding the four distinct products raised the full-domain design rank from 6 to 10, one at each admission. All 768 finite-difference derivative checks agreed within 5.01 × 10⁻¹¹. After the next label the common parameters agreed exactly, and the following logit difference matched the predicted change within 1.31 × 10⁻¹⁵. [Equivalence and derivative checks](verification.json)

## What the additional capacity cost

On a mean parity run, growth computed 12,792 served pair products and 12,144 shadow products. The shadow made **60,720 component forecasts and 60,720 evidence updates** across 189.75 reviews. Fixed four computed 49,152 served products, full computed 811,008, and linear computed zero. Each policy still read all twelve main-effect inputs at forecast and update validation. Over this horizon, growth averaged 1.04 served pairs and 190 bytes of peak retained numerical state per single-route seed.

Warm fixed-four selection consumed 25,344 pair products and 126,720 pair-offset evidence additions. Since the two possible product signs reverse the same five offsets, the implementation evaluated only 1,920 distinct offset likelihoods over 384 warm rows. It then fit the four selected coefficients on a second pass. Full trained 25,344 warm pair contributions. Growing and linear shared the same main-only warm initialization. [Warm and deployment operation counts](results.json)

Matched timing used five rotated serial passes with identical tuples and the same public calls on separate two-route fixtures. Entries below are median microseconds per visit.

| Policy | 12-input forecast | 12-input update | 45-input forecast | 45-input update |
| --- | ---: | ---: | ---: | ---: |
| Growing | 13.94 | 11.73 | 15.18 | 12.91 |
| Warm fixed four | 9.75 | 9.42 | 10.58 | 10.27 |
| Full pairs | 10.08 | 9.56 | 16.53 | 11.39 |
| Linear | 8.62 | 8.51 | 9.42 | 9.31 |

On the 12-input fixture, the vectorized full head served 66 products and took less elapsed time than the growing head. Peak retained numerical state on those two routes was 400 bytes for growing, 416 for fixed four, 3,392 for full and 224 for linear. With 45 inputs the full head served 990 products. These timings include validation, tickets and counters. Commissioning time, warm-selection workspace, native round-seven linear timings and reachable Python-object sizes are reported separately. [Resource audit and all timing samples](resources.json)

## Using and reproducing the result

`commission(width, routes, warm_rows, mode)` accepts ordered warm tuples of (route, pre-label base probability, bits, label). Call `forecast(route, base, bits)` before the label and `update(route, base, bits, y, ticket)` after it. The ticket exposes the served probability and its finite pre-sigmoid logit `eta`, the current candidate and the shadow forecast. The learned pairs and their weights before the update are available as `head.states[route].ids` and `head.states[route].pair_weights`. The implementation is local and uses the final warm route supplied by the caller. [API example and transition rules](API.md) · [Implementation](pair_head.py)

The source freeze preceded scoring. Seven technical tests cover the ordinary entry points, first forecasts, gradient changes, warm selection, evidence, route clocks, skipped slots and the four-admission limit. An independent audit regenerated all 72 input streams, checked all 4,423,680 issued forecasts by hash and all 878,144 shadow forecasts numerically, and reconstructed all 13,721 reviews and 78 admissions. Independent loss sums differed by at most 1.82 × 10⁻¹² nat. [Source freeze](freeze.json) · [Independent ledger verification](ledger_verification.json)

From the project root, run the following in order. The study checks its frozen sources and validates the deterministic ledgers against earlier outputs. The resource audit takes new timing measurements.

```sh
d=research/growth_coordination_20261120/round_08/prototype
.venv/bin/python -B "$d/test_pair_head.py"
.venv/bin/python -B "$d/study.py"
.venv/bin/python -B "$d/check_ledgers.py"
.venv/bin/python -B "$d/resource_audit.py"
.venv/bin/python -B "$d/plot_discovery.py"
```
