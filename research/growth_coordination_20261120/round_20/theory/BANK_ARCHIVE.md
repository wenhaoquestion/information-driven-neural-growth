# Did one-meter readings help a fixed bank of stumps?

**Yes on the delayed, heterogeneous random-outage benchmark.** Using the singleton readings to weight a fixed bank raised its mean from **562.96 to 594.79 exclusive hits per seed**, a paired gain of **31.83** (95% interval **25.38 to 38.29**). The observed-reading bank also covered **14.67 more hits than the observed-reading growing tree**, even though the tree had **12.65 nats lower joint loss**. The complete-only bank covered **12.21 fewer hits than its growing tree**. All four arms served the same 192 panels and 1,152 assigned shifts per seed. [Registered design](../BRIEF.md) · [Original controlled manifest](../prototype/results/controlled.json)

## Original weights and forecasts

For seed **92000**, the first registered seed, the checker reconstructs the 1,331 distinct experts from the issued base, the twelve original feature bits and the frozen eleven-offset grid. It first scores every expert on each original block. Complete-only uses the complete rows. Observed-reading also sums each expert's compatible cell probabilities on each singleton row. Computing gains relative to the unedited base removes constants shared by all experts, including the common aggregate-state contribution. At issue $t$ and lag $L$, only blocks $t-L-3$ through $t-L$ enter. Their gains are added to log prior weights with probability $1/2$ on the base and $1/(2\cdot1330)$ on each other function. The checker normalizes these weights, then independently mixes all experts on each original issue. It reads the released-label buffer for this calculation. The separate performance calculation uses the assessment labels and generating probabilities. [Bank and release contract](../prototype/STUDY_API.md)

Across the two banks, two clocks and two telemetry conditions, the biggest difference among **2,044,416 archived weights** was $1.84\times10^{-14}$. Across **393,216 issued joint probabilities**, the largest difference was $2.23\times10^{-15}$. Both maxima are rounded upward. The maximum distance in total variation between the two weight vectors was **0.959092** under random outages, while the base's own weight differed by up to **0.662722**. The weights were identical under complete telemetry. [Independent archive checker](check_bank_archive.py)

## Bank versus growing tree

Each row subtracts the corresponding growing tree's original result from the bank's on identical latent outcomes and 24 paired seeds. Positive hit differences favor the bank. Positive loss differences favor the tree. The final two columns distinguish realized joint log loss from its expectation under each seed's known outcome law. Hit intervals use the registered mean difference ±1.96 paired standard errors.

| Telemetry | Lag | Scoring rule | Realized hit difference [95% interval] | Expected hit difference | Realized joint loss difference, nats | Expected joint loss difference, nats |
|---|---:|---|---:|---:|---:|---:|
| Random outage | 2 | Complete only | −12.21 [−22.90, −1.51] | −8.78 | +175.96 | +175.76 |
| Random outage | 2 | Observed readings | +14.67 [+5.16, +24.18] | +8.75 | +12.65 | +9.35 |
| Random outage | 1 | Complete only | −22.88 [−31.58, −14.17] | −15.32 | +218.90 | +213.85 |
| Random outage | 1 | Observed readings | +5.71 [−3.03, +14.45] | +3.43 | +44.09 | +45.60 |
| Complete | 2 | Either | +9.79 [+3.01, +16.57] | +8.20 | −24.46 | −24.86 |
| Complete | 1 | Either | +3.38 [−5.62, +12.37] | +6.57 | −29.50 | −29.13 |

Under complete telemetry the two scoring rules gave identical forecasts within each architecture for all 24 seeds. The complete-telemetry rows describe separate policy histories with access to all labels. Under random outages, the observed bank's extra hits persist in true probability on both clocks, while its mean expected joint loss exceeds the observed tree's.

## Work paid on the delayed clock

Each bank issued **16,355,328 dense-equivalent expert–hour forecasts per seed** using 1,622,016 grouped prediction cells. With random outages the observed bank additionally scored an average **12,251,023 dense-equivalent expert–singleton pairs** per seed. The corresponding count is zero for the complete-only bank and under complete telemetry. The growing trees instead search eligible local edits and issue prospective comparisons.

| Telemetry | Arm | Scored candidate evaluations per seed | Peak tracked state bytes | Mean issue / release time, ms per seed |
|---|---|---:|---:|---:|
| Random outage | Complete-only tree | 86,100 | 74,496 | 36.89 / 26.83 |
| Random outage | Observed-reading tree | 67,003 | 74,496 | 48.74 / 26.93 |
| Random outage | Complete-only bank | 0 | 62,968 | 25.48 / 30.81 |
| Random outage | Observed-reading bank | 0 | 62,968 | 24.31 / 44.00 |
| Complete | Complete-only tree | 63,113 | 74,496 | 40.11 / 26.76 |
| Complete | Observed-reading tree | 63,113 | 74,496 | 36.88 / 26.67 |
| Complete | Complete-only bank | 0 | 62,968 | 25.16 / 33.46 |
| Complete | Observed-reading bank | 0 | 62,968 | 26.85 / 32.18 |

The issue column includes the first scored commissioning call. The release column includes ordinary scored-period and terminal releases. These are measurements from the original run and vary with machine load. The byte counts cover retained native arrays; the bank also stores its function catalog, and both architectures use temporary workspace. The checker prints prompt costs as well. [Registered runtime](../prototype/results/runtime.json)

~~~sh
OPENBLAS_NUM_THREADS=1 .venv/bin/python -B research/growth_coordination_20261120/round_20/theory/check_bank_archive.py
~~~
