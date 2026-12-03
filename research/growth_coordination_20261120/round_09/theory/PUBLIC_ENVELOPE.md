# How often could a public-archive probe actually stop early?

Across the raw and filtered early-stop replays of five archives, **166,033 of 177,661 lower-threshold checks (93.45%)** could not have stopped their probe on the observed sequence of parent forecasts. Of these, 131,667 occurred after age 17, beyond the ten universally impossible checks at ages 8–17. Among the 2,758 probes that actually reached the final eligible check at age 63, **2,518 (91.30%)** still could not stop there or at any earlier check. The ten policy paths recorded 646 early stops. These totals count both policies' checks on the same public hours. [Four historical replay receipts](../evaluation/results.json) · [Seattle receipt](../evaluation/new_source/results.json)

| Archive | Early-stop dictionary | Certified checks / actual checks | Certified | Certified age 63 / actual age 63 | Certified at 63 | Actual early stops |
|---|---|---:|---:|---:|---:|---:|
| I-94 | Raw | 19,997 / 20,181 | 99.09% | 340 / 349 | 97.42% | 11 |
| I-94 | Filtered | 19,992 / 20,181 | 99.06% | 340 / 348 | 97.70% | 11 |
| Beijing | Raw | 31,226 / 34,335 | 90.95% | 458 / 500 | 91.60% | 196 |
| Beijing | Filtered | 31,165 / 34,351 | 90.73% | 455 / 504 | 90.28% | 191 |
| Jersey City | Raw | 14,450 / 15,242 | 94.80% | 222 / 246 | 90.24% | 38 |
| Jersey City | Filtered | 14,413 / 15,251 | 94.51% | 224 / 243 | 92.18% | 39 |
| Italian CO | Raw | 3,277 / 3,801 | 86.21% | 33 / 43 | 76.74% | 33 |
| Italian CO | Filtered | 3,235 / 3,808 | 84.95% | 33 / 50 | 66.00% | 24 |
| Seattle | Raw | 14,172 / 15,249 | 92.94% | 207 / 236 | 87.71% | 53 |
| Seattle | Filtered | 14,106 / 15,262 | 92.43% | 206 / 239 | 86.19% | 50 |
| **All policy paths** | | **166,033 / 177,661** | **93.45%** | **2,518 / 2,758** | **91.30%** | **646** |

## Calculation from the issued logits

For a single actual cold probe, let $\eta_t$ be its arm's pre-label parent logit on its $t$th local visit and $p_t=\sigma(\eta_t)$. For offsets $m=1,2$, the geometric mean of the positive- and negative-offset likelihood ratios is

$$
G_m(n)=\exp\!\left\{-\tfrac12\sum_{t=1}^n
\log[1+2p_t(1-p_t)(\cosh m-1)]\right\}.
$$

The label and product sign cancel within each geometric mean. The arithmetic-mean inequality guarantees $E_4(n)\ge F(n)=[G_1(n)+G_2(n)]/2$. A checked prefix is certified whenever $\log F(n)>\log(1/16)+10^{-12}$. This is sufficient. A smaller floor leaves the actual evidence to decide the outcome. The floor decreases with probe age, so certification at age 63 covers every preceding check of that same probe. A stopped probe's unobserved future parent path is outside the age-63 denominator. [Derivation of the floor](FOOTPRINT.md)

The checker reads each published deployment ledger once. It groups by route separately for each early arm, verifies consecutive local visit numbers and candidate ages, and starts the two log sums from zero at each new probe. It obtains $p_t(1-p_t)$ as $e^{-|\eta_t|}/(1+e^{-|\eta_t|})^2$ directly from the stored logit, avoiding rounding near zero or one. All observed ages 8–63 count, including an eligible final partial probe. An actual early exit must have a floor no greater than its logged $E_4$ and the negative threshold. For terminal reviews, the logged $E_5$ must dominate $(1+4F)/5$. All five compressed-ledger SHA-256 hashes and all ten arms' probe starts, charged rows, checks, drops, terminal rejections and admissions match the evaluation receipts. No floor lay within the stated numerical tolerance of the threshold.

The learner's earlier labels influenced its later parent logits. For any fixed numerical parent path the inequality holds for every choice of signs and labels. Changing the earlier labels can change that path. Across the remaining **11,628** checked prefixes the floor alone was inconclusive, and 646 ended in an actual early stop. Skipping a certified threshold reduction would still require evidence updates for possible later decisions, and computing a floor also costs work. Wall-clock savings would need a timed implementation. [Ledger-only checker](check_public_envelope.py)

~~~sh
python3 -B research/growth_coordination_20261120/round_09/theory/check_public_envelope.py
~~~
