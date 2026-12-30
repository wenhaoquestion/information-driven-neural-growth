# When a noisy sign is worth a second weight

[Paper](paper.pdf) · [Design freeze](PROTOCOL.md) · [Issue #41](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/41) · [All policies and prices](results.json) · [Variance enclosures](variance.csv)

Two output neurons can use separate gains or share a scalar with a fixed relative sign. The learner can buy a clue about their relation before calibration. **A diagnostic that neither fixed architecture would buy can pay for deciding how many weights to install.** This requires a genuine option to omit the second slot. Reserving two slots at full price lets a fixed two-gain posterior match or improve every bill.

For example, take a public probability of 0.28 for a positive relation and pay 0.200 per slot. A positive clue exactly offsets the prior odds. With no preferred sign, install two gains. A negative clue reinforces the original favorite, so share with a negative sign. Both fixed designs would skip the clue. Buying and using this rule costs 1.749984 against 1.765893 for the cheaper fixed design at that score. The clue costs 0.020 in every comparison.

## Where the result holds

**One** and **Two** each optimize purchase for their own slot count. **Early** can choose the count from the public score, buy if worthwhile and use the answer to choose a sign and refit. **Late** can also use the answer to decide the count. **Skip** can choose the count but never buys. All fix any sign before calibration and use their optimal posterior refit. Average over the same 99 equiprobable scores and the full nominal law of [study 26](../26-mechanism/PROTOCOL.md).

| Strictly cheaper on average | Open interval of all-in prices per scalar |
|---|---|
| Late versus both One and Two | (0.00251427, 0.25837516) |
| Early versus both One and Two | (0.00251427, 0.14427588) |
| Late versus Early | (0.03274233, 0.25837516) |
| Late versus Skip | (0.03274233, ∞) |

Endpoints here are rounded. [Theorem 2](paper.pdf#page=6) gives 14 decimals with absolute error below 6 × 10⁻¹⁵. Exact endpoints tie in the stated comparison. Holding service at 0.016 per scalar, the strict interval for waiting to order is approximately (0.01674233, 0.24237516) in storage and fitting charges alone.

- At the inherited 0.021, Late ties Early and Skip. It beats Two by 0.001345 despite worse prediction error. Paying for fewer gains explains the win. The maximum gross value of a purchase across scores is 0.018142, below the fee.
- At 0.100 and 0.200, Late saves 0.008990 and 0.003404 respectively over Early. Waiting decreases expected capacity at the first price and increases it at the second. At 0.300 Late ties One, yet buying still helps. A known uninformative clue never pays.
- The mechanism is [equation (1)](paper.pdf#page=3). Compare each answer's extra predictive value of a second direction with its price. Charge the flexible plan for the savings each fixed rival could realize by declining the clue. Only positive savings against **both** justify waiting.

These are model expectations. The earlier hard rule used a different refit. Its programmable rival could select a sign during calibration. No claim here changes that evidence, establishes measured hardware savings or covers a learner with a later sign deadline.

## Reproduce

From this folder the smallest check uses Python 3.12 and its standard library. Keep assertions enabled.

```sh
python3 -B check.py
python3 -B prices.py | cmp - results.json
```

The first command enumerates all 12 signed plans at each score directly from integer joint masses. It verifies 20 policy schedules and bill decompositions and probes both sides of every finite boundary at ±10⁻¹². The second recomputes the continuous comparison from rational line crossings, including all 80 nonempty intervals for conditional improvement. The two checks share the variance cells. To reconstruct those from the law and check them separately, use Python 3.12.3 with python-flint 0.9.0 and NumPy 2.6.0.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
out=$(mktemp -d)
python3 -B integrate.py > "$out/variance.csv"
cmp "$out/variance.csv" variance.csv
python3 -B gaussian.py
python3 -B prices.py > "$out/results.json"
cmp "$out/results.json" results.json
python3 -B check.py
python3 -B exhibit.py > "$out/exhibit.tex"
cmp "$out/exhibit.tex" exhibit.tex
tectonic --keep-logs -o "$out" paper.tex
```

Tectonic 0.17.0 builds the seven-page [LaTeX source](paper.tex). Figure 1 and Table 1 come from the saved results. A clean replay matched all three generated files byte for byte and reproduced the extracted PDF text. On one CPU thread, integration took about 0.32 seconds, price analysis 0.13, direct Gaussian checking 0.19 and the signed-plan audit 0.09. Timings depend on the machine and are separate from the modeled charges in Table 1. No fitting search or simulated outcomes were used.

## Evidence and audit

- The [freeze](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/5e60da8cb0d1113d2f727fb956ab943e09edcc87) preceded the integral calculation at `3ada23ae` and comparisons at `955b38fa`. The first draft of the audit read CSV characters instead of rows and stopped before comparisons. Splitting lines fixed the reader. The saved evidence was unchanged.
- Each row of `variance.csv` gives a rational prior and the lower integer of a cell of width 10⁻²⁰ for the positive direction's explained variance. [Theorem 1](paper.pdf#page=5) bounds the integration error. The direct Cartesian Gaussian grid agreed within 10⁻¹¹ at all 293 probabilities. At equal prior odds a separate public arithmetic check also returned the same extra error of 0.275046 to six decimal places. Neither numerical check supplies the enclosure proof.
- In `results.json`, scores run from 1 to 99 in percent. A one-digit code gives the slot count on skip. Two digits give the counts after buying, positive answer first. The sign is the likelier one at commitment, with positive preferred on equality. The fixed switches are Early's count thresholds. Each count interval gives score index, mixed plan and open endpoints. Bills include service noise, separate charges and expected slot counts.
- [Section 6](paper.pdf#page=7) compares the decision with task covariance learning, gated parameter sharing and paid acquisition. The specific contribution is the threshold for waiting under independent buy decisions and a controlled continuous price comparison under this law. Installation timing, calibration quality and the available refits matter.
