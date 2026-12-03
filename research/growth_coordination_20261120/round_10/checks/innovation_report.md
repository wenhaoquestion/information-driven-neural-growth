# Conditional forecast quality and realized label noise

The observed log-loss difference on each seed is the sum of the conditional difference and the realized label residual. The conditional difference averages over the two outcomes of just this forecast under the registered generator. Both learners keep the histories they actually experienced.

Entries are means in nats per 12,288-forecast stream across 24 seeds. Negative values favor compressed nomination. The seed SE measures variation in conditional differences across seed histories. The outcome-noise column is the square root of summed predictable residual variance divided by 24. [Protocol](innovation_protocol.md)

| Law | Comparator | Observed | Conditional | Label residual | Conditional seed SE | Outcome-noise scale | Conditional wins / ties / losses |
|---|---|---:|---:|---:|---:|---:|---:|
| One pair +1.8 | lex64 | -560.504 | -565.405 | +4.901 | 68.718 | 4.710 | 24 / 0 / 0 |
| One pair +1.8 | permutation | -530.216 | -530.121 | -0.095 | 86.272 | 4.680 | 23 / 0 / 1 |
| One pair +1.8 | exact | +11.226 | +11.241 | -0.015 | 2.105 | 0.451 | 4 / 0 / 20 |
| One pair +1.8 | factor | -125.666 | -121.981 | -3.686 | 14.986 | 2.159 | 23 / 0 / 1 |
| One pair +0.75 | lex64 | -305.228 | -302.208 | -3.020 | 36.927 | 4.612 | 24 / 0 / 0 |
| One pair +0.75 | permutation | -351.471 | -353.882 | +2.411 | 43.127 | 5.041 | 22 / 0 / 2 |
| One pair +0.75 | exact | +8.872 | +9.046 | -0.175 | 2.246 | 0.636 | 4 / 1 / 19 |
| One pair +0.75 | factor | -79.768 | -79.539 | -0.229 | 8.910 | 2.167 | 23 / 0 / 1 |
| Two pairs +1.2, −1.2 | lex64 | -762.597 | -765.823 | +3.226 | 71.117 | 5.776 | 24 / 0 / 0 |
| Two pairs +1.2, −1.2 | permutation | -626.143 | -625.614 | -0.529 | 89.502 | 5.228 | 23 / 0 / 1 |
| Two pairs +1.2, −1.2 | exact | +12.333 | +11.711 | +0.621 | 4.473 | 0.533 | 5 / 1 / 18 |
| Two pairs +1.2, −1.2 | factor | -1143.437 | -1141.257 | -2.180 | 10.482 | 7.965 | 24 / 0 / 0 |
| Linear +1.8 | lex64 | +0.643 | -0.407 | +1.050 | 0.417 | 0.431 | 13 / 2 / 9 |
| Linear +1.8 | permutation | +0.798 | +0.027 | +0.772 | 0.457 | 0.397 | 13 / 2 / 9 |
| Linear +1.8 | exact | +0.594 | -0.107 | +0.701 | 0.451 | 0.396 | 9 / 5 / 10 |
| Linear +1.8 | factor | -2.971 | -2.843 | -0.128 | 0.513 | 0.617 | 23 / 0 / 1 |
| Stationary | lex64 | +0.469 | +0.492 | -0.023 | 0.715 | 0.547 | 9 / 3 / 12 |
| Stationary | permutation | +0.605 | +0.695 | -0.090 | 0.598 | 0.531 | 9 / 3 / 12 |
| Stationary | exact | +0.608 | +0.496 | +0.112 | 0.674 | 0.496 | 6 / 6 / 12 |
| Stationary | factor | -3.415 | -2.266 | -1.149 | 0.650 | 0.726 | 18 / 0 / 6 |

The probability and input checks covered 1,474,560 deployment visits and 5,898,240 paired forecasts. The largest per-visit discrepancy in the decomposition was 8.9e-16 nat. The largest discrepancy against a published seed-period loss contrast was 1.7e-12 nat. The compared forecasts contained 0 rounded endpoints. Pre- and post-onset totals, individual seed residuals and variances are included in the [numerical results](innovation_results.json).

Earlier labels influenced subsequent forecasts and decisions, so part of their effect enters the conditional differences on later visits. The residual describes only the new outcome at the time it was observed. [Independent calculation](innovation_score.py)
