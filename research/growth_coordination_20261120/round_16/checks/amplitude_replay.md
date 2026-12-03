# Smaller triple coefficients changed nominations on every 2025 issue

The registered four-coefficient flat library ranked the empty residual first on all 12 Burke–Gilman issues under each clock. Allowing each triple a coefficient in [−1, 1] produced 24 nonempty nominations with magnitudes between **0.0305 and 0.1973**, all below the registered minimum nonzero magnitude of 0.5. On the subsequent monthly panels, the continuously fitted nominees incurred **9.395 more nats of known-target loss on the delayed clock and 2.071 more on the prompt clock** than the empty residual. [Sealed R16 forecast receipt](../evaluation/execution_receipt.json) · [Issue results and costs](amplitude_replay.json)

| Release clock | Empty loss | Nominee loss | Nominee minus empty | Sharp full-panel difference | Positive confirmation gains | Gains ≥ ln 10 |
|---|---:|---:|---:|---:|---:|---:|
| Delayed, t−2 | 3,693.428 | 3,702.823 | +9.395 | [−80.863, +99.355] | 5/12 | 0/12 |
| Prompt, t−1 | 3,688.783 | 3,690.853 | +2.071 | [−81.334, +82.607] | 7/12 | 2/12 |

Each clock issued 17,516 direction-hours and settled 14,580. The frozen prompt nominees cleared ln 10 on July (+3.155 nats) and August (+2.366). July had outstanding labels, while August was fully settled. Every comparison used the archived empty incumbent. A deployed gate installing the July prompt nominee could have had a different August incumbent, nomination and gain. These exploratory counts measure confirmation evidence on the original R16 history. The R17 study has its own registration.

## Every original flat opportunity

Each triple below multiplies the hour-cut sign, the listed day-type sign and the northbound sign. The hour entry is its inclusive threshold. Both gain columns use **empty loss minus nominee loss** in nats. History gain is computed on the four released blocks. Confirmation gain uses only settled labels from the newly issued month. An asterisk marks a confirmation gain at least ln 10.

| 2025 issue | Delayed cut/day | β | History gain | Confirmation gain | Prompt cut/day | β | History gain | Confirmation gain |
|---|---|---:|---:|---:|---|---:|---:|---:|
| Jan | 10/Sun | −0.128 | +5.23 | −0.64 | 11/Sat | −0.137 | +4.40 | −1.14 |
| Feb | 11/Sat | −0.137 | +4.40 | −1.32 | 13/weekday | +0.112 | +2.74 | −0.78 |
| Mar | 13/weekday | +0.112 | +2.74 | −1.61 | 11/weekday | +0.053 | +0.55 | −0.58 |
| Apr | 11/weekday | +0.053 | +0.55 | −0.18 | 16/Sun | +0.032 | +0.19 | +0.02 |
| May | 16/Sun | +0.032 | +0.19 | +0.04 | 16/Sun | +0.031 | +0.21 | +0.04 |
| Jun | 16/Sun | +0.031 | +0.21 | +0.01 | 1/Sun | −0.042 | +0.41 | +0.76 |
| Jul | 1/Sun | −0.042 | +0.41 | +1.49 | 1/Sat | −0.093 | +1.89 | +3.15* |
| Aug | 1/Sat | −0.093 | +1.89 | +1.86 | 1/Sat | −0.177 | +6.96 | +2.37* |
| Sep | 1/Sat | −0.177 | +6.96 | −3.79 | 1/Sat | −0.197 | +10.10 | −4.57 |
| Oct | 1/Sat | −0.197 | +10.10 | −4.72 | 1/Sat | −0.152 | +6.30 | −3.09 |
| Nov | 1/Sat | −0.152 | +6.30 | −1.51 | 10/Sun | −0.121 | +4.50 | +0.82 |
| Dec | 10/Sun | −0.121 | +4.50 | +0.97 | 10/Sun | −0.108 | +3.68 | +0.93 |

The best nonempty coarse-grid historical choice was 13.686–50.284 nats behind empty on delayed issues and 13.621–50.257 behind on prompt issues. Empty therefore has zero held-forward difference from the archived flat forecast on every possible label completion. The continuous ranking had five nominees tied at its ten-decimal minimum on five months per clock. The table uses the earliest physical triple in registered dictionary order. The JSON includes history month IDs, valid counts, original coarse scores for the best nonempty alternative, rounded tie counts, nominated coefficients, monthly bounds and terminal flags. [Issue ledger](amplitude_replay.json) · [Independent coarse-grid audit](common_history_public_results.md)

## Convex fit, bounds and computational cost

The script hashes the original panel, issue, dictionary and historical competition ledgers against the execution receipt. It checks that the archived flat arm had an empty anchor and incumbent, a ranking opportunity, and the expected four released block IDs. Within each month, original base logits are constant within each of the 144 calendar cells. The calculation groups only identical month/cell cases and retains their positive and negative counts. For cell sign $x$, logit $h$, count $n$ and successes $s$, the score derivative is $\sum x[n\sigma(h+\beta x)-s]$. Its derivative is strictly positive on a nonempty history. Boundary derivative signs certify a constrained endpoint optimum. Otherwise 44 bisections bracket the unique optimum within $1.14\times10^{-13}$. A history without valid labels gives zero for every coefficient and selects empty.

The ranking uses total natural-log loss rounded to ten decimals, then empty first and lexicographic triple order. It rechecks historical candidates within $10^{-7}$ nats of the minimum using 48-digit decimal arithmetic from the original binary64 base probabilities. All 1,656 fitted physical triples had interior optima. The largest absolute score derivative there was $3.55\times10^{-11}$. Every one of the 6,648 archived coarse-grid objectives agreed with the independent calculation within $4.33\times10^{-11}$ nats. The bounds add the smaller or larger nominee-minus-empty loss difference for each missing binary label. Choosing labels independently at those extremes attains either endpoint on these fixed panels. [Scorer and numerical checks](amplitude_replay.py)

The calculation reread 48 block contributions per clock, comprising 70,064 historical direction-hour appearances per clock because the windows overlap. Counting only valid appearances gives 53,576 delayed and 53,704 prompt. Each clock processed 6,320 valid month/cell groups, performed 828 coefficient fits and used 20,495,760 group-by-triple derivative terms. A largest dense floating-point group-by-triple temporary array occupied 317,952 bytes. Several arrays, grouped inputs, and Python objects coexist, so this figure describes a single array. On the recorded Python 3.12.14 / NumPy 2.3.5 arm64 run, both clocks shared 1.32 seconds of archive verification and loading. Bisection and objective evaluation took 0.22 seconds per clock, decimal ranking checks 0.73 seconds per clock, and independent coarse-grid scoring and comparison 0.05 seconds per clock. These are single-run retrospective computation timings. Run `amplitude_replay.py` using the project virtual environment to reproduce the numerical report. [Timing and work counters](amplitude_replay.json)
