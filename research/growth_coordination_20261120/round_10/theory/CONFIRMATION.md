# What fresh confirmation establishes after adaptive nomination

The learner may inspect the entire nomination history, select its highest-ranked eligible product, and start one conditional test at unit wealth on the next label. If the parent logit used for evidence gives the true conditional label probability, the threshold of 10 bounds the probability of a false admission by **4/49 per fresh probe** in exact arithmetic. Reusing the nomination labels can break that bound. Even valid fresh probes can eventually fill all four slots under a fair null.

## The conditioning boundary

Let $\tau$ be the nomination time and $J_\tau$ the selected pair. Condition on all information through $\tau$, including the closing label, geometry, fixed sketch, previous probes, and the winner. On each subsequent observed route visit, the signed product $v_t$ and the parent logit $\eta_t$ are known before $Y_t$. The parent may continue learning from prior rows. Write $\pi_t=\sigma(\eta_t)$ for the parent probability in real arithmetic. Assume $\Pr(Y_t=1\mid\text{past, current inputs})=\pi_t$. Each offset $d$ predicts $q_{td}=\sigma(\eta_t+dv_t)$. Its realized likelihood ratio has conditional mean one because

$$
\pi_t\,q_{td}/\pi_t+(1-\pi_t)(1-q_{td})/(1-\pi_t)=1.
$$

Starting at one, the product $R_d$ is therefore a nonnegative martingale conditional on nomination. The four nonzero offsets give $E_4=\sum_{d\ne0}R_d/4$ and the zero offset gives $E_5=(1+4E_4)/5$. Admission at $E_5\ge10$ requires $E_4\ge49/4$. Conditional Markov at visit 64, or Ville for any crossing, gives the 4/49 bound. The early arm may abandon a probe before visit 64. Its admission event still requires the crossing. A partial terminal window has no admission. Predictable routing and fresh confirmation suffice even when the nomination score depends on earlier outcomes.

All five growing arms (`compressed`, `exact`, `permutation`, `lex64` and `early`) compute log likelihoods directly from the ticket’s pre-update `eta` and `alternative_logits` with `logaddexp`. The issued `probability` comes from a binary64 sigmoid with no explicit clipping. It can round to an endpoint. The learner uses that issued value for the training residual. Conditional calibration to this rounded value alone does not establish the exact martingale identity. [Forecast and likelihood arithmetic](../../round_08/prototype/pair_head.py) · [Sigmoid](../../round_07/checks/all_bits_model.py) · [Inherited probe update](../../round_09/prototype/stop_head.py) · [Nomination-arm update](../prototype/nomination_head.py)

For a public API check, commission each arm with three inputs, route zero and one warm row with base 0.5, bits (0,0,0), and label one. On the next row use the same bits and the largest binary64 base below one, $1-2^{-53}$. All five arms issued 1.0 at $\eta=37.09457144607707$. The likelihood denominator for a zero label was $\sigma(-\eta)\approx7.76305\times10^{-17}$. Feeding zero produced the finite log-ratio vector $(2,1,0,-1,-2)$ in offset order $(-2,-1,0,1,2)$. Reconstructing the parent logit from the issued 1.0 would give infinity. [Locked implementation hashes](../evaluation/implementation_lock.json)

The bounded test applies at one nomination. For at most $M$ such opportunities a union bound gives $\min(1,4M/49)$ for any false admission under the conditional null at those probes. A four-slot cap limits the number of admissions. It gives no four-test bound on the number of attempts.

## How often a nominated edge clears confirmation

With the true warm logit held fixed, the registered 64-row gate admits a nominated strong edge on **99.9654%** of fresh blocks. For the weak edge it admits **44.6792%**. These are probabilities conditional on opening the stated probe with 64 IID rows remaining under the same law. They apply to the terminal rule used by the new schedules. The inherited early policy can abandon before the terminal decision. In the scored study each arm also trains its own parent throughout the block. [Controlled laws and gate](../prototype/PROTOCOL.md)

| Generating change | Nominated product | Probability of admission at visit 64 |
|---|---|---:|
| Strong, $+1.8 AB$ | $AB$ | 0.999654 |
| Weak, $+0.75 AB$ | $AB$ | 0.446792 |
| Two edges, $+1.2 AB-1.2 CD$ | $AB$ | 0.718435 |
| Same two edges | $CD$ | 0.718435 |
| Quiet, warm law continues | Any registered pair | 0.004019 |

The two-edge entries are individual probe probabilities while both edges are absent from the parent. To obtain them, let $U$ be the nominated product, $L=\pm0.4$ the supplied baseline logit, $a$ the fair warm anchor and $T=\mathbf{1}\{(2Y-1)U=1\}$. For a generating edge, $h=(L+0.65a)U$ takes four equiprobable values $-1.05,-0.25,0.25,1.05$. An edge of size $g$ gives $\Pr(T=1\mid h)=\sigma(h+g)$. In the two-edge case average $\sigma(h+g+1.2)$ and $\sigma(h+g-1.2)$ over the independent disjoint product. Under the quiet law the match probability is $\sigma(h)$ for any pair, including an anchor-containing pair, because its other fair sign makes the product independent of the anchor.

Given the counts $n_h$ and total matches $K$, offset $d$ has log likelihood ratio $dK-\sum_h n_h[\log(1+e^{h+d})-\log(1+e^h)]$. The checker convolves the four conditional binomials for $K$ and sums the probability that the five-component mean reaches 10 across all 47,905 count vectors. At four rows it also enumerates all 65,536 ordered paths of baseline, anchor, product and label directly. The maximum probability discrepancy was $8.7\times10^{-19}$. [Finite enumeration](check_frozen_power.py)

## Reusing the 64 selection labels

Take independent fair labels and independent fair feature signs on every row. Hold the served parent at $1/2$. Restrict the eligible pool to $m$ pair products on disjoint feature coordinates. The $m$ signed agreement variables are independent, even with a common label on the row: conditional on either label they are independent uniform signs with the same distribution. Each of the 64-row agreement counts is therefore an independent $\mathrm{Binomial}(64,1/2)$. A fresh confirmation passes precisely for count $k\le20$ or $k\ge44$, with probability $a=0.0036899643$. This is the exact reference probability, below the general 4/49 bound.

For an unweighted residual ranking, maximizing the absolute residual sum is equivalent to maximizing $|k-32|$, hence also the five-component evidence on those rows. If the winner is credited with that same evidence, its pass probability is $1-(1-a)^m$. The executable also bounds reuse for the registered 256-visit half-life weighting, initialized at zero. The upper bound allows any winner whenever some candidate passes. For the lower bound, fix the largest passing imbalance $h=|k-32|$. The smallest weighted magnitude for this imbalance is at least twice the sum of the $32+h$ smallest weights minus the sum of all weights. Count nonpassing candidates whose *largest* possible magnitude is smaller, obtained by assigning their majority signs to the largest weights. If every nonpassing candidate meets this condition, a passing candidate must win. Summing the disjoint counts across $h$ gives the bound for the exact residual selector. The API rounds exact and compressed nomination magnitudes to 12 decimal places and takes the first maximum in lexicographic order. Every strict separation used in the bound exceeds 0.0013 in the API’s residual-score units, so rounding preserves it. The admission comparison uses the computed log evidence at full precision. [Nomination and admission rules](../prototype/API.md)

| Disjoint eligible pairs | Mean reused $E_5$, unweighted winner | Same-block pass, unweighted winner | Same-block pass bounds, EW winner | Fresh-block pass, either winner |
|---:|---:|---:|---:|---:|
| 1 | 1 | 0.003690 | 0.003690–0.003690 | 0.003690 |
| 6 | 4.93931 | 0.021937 | 0.021002–0.021937 | 0.003690 |
| 32 | 24.67595 | 0.111568 | 0.086592–0.111568 | 0.003690 |

Six disjoint candidates fit in twelve input coordinates. The 32-pair example uses 64 coordinates and illustrates failure of the fresh 4/49 bound under reuse. These probabilities describe the specified eligible pool. They do not assume independence of every pair in the registered 66-pair dictionary. With fresh future labels the selected pair’s mean $E_5$ is one for each pool size.

## Repeated opportunities and an underfit parent

In the same IID fair experiment, suppose there are enough eligible pairs to fill four slots, the served parent stays fair, and the learner tests one unserved nominee on each fresh 64-row block until capacity. Each live test has pass probability $a$ conditional on all history, since even the adaptively chosen pair has independent fair future agreements. After 12,288 visits the occupied count has law $\min(4,\mathrm{Binomial}(192,a))$. The probability of at least one false admission is **50.8249%**; the probability all four slots fill is **0.5874%**; expected occupancy is **0.70758**. With indefinitely many opportunities and no other stopping rule, eventual saturation has probability one. A trained, changing and imperfectly calibrated parent in the controlled study has a different law.

For a structural counterexample, use the purely additive true logit $-5+5z_1+5z_2$ with independent fair signs. A constant parent issuing its exact overall mean $0.25167329$ has success probabilities $0.49665373$ and $0.00669285$ conditional on the positive and negative product. On a genuinely fresh 64-label block the product passes with probability **97.9513%**, by finite summation over the four product/label cells. Nomination data can be completely independent of that block. This is a valid correction of a deficient forecast on those cases, although the true logit contains no interaction. [Underfit-parent derivation](../../round_09/theory/MISSPECIFICATION.md)

## One nomination, two confirmations, and the first changed loss

Start from a fresh one-route, three-input head with baseline $1/2$. On zero-based row $i$, input $j$ is bit $j$ of $i$. For the first 64 labels, use the positive sign of product (1,2). The mandatory probe (0,1) finishes with log $E_5=-1.60848$. The exponentially weighted exact residual selector nominates (1,2) after that label in both continuations.

* If the same signal persists for the next 64 visits, log $E_5=35.60147$ on the fresh block. Admission at visit 128 initializes the new coefficient to zero. Both growing and continuing main-only heads predict 0.49929651 on visit 129. After this label, their forecasts on visit 130 are 0.51193239 and 0.50771443. A possible label of zero costs the growing head **0.00860503 additional nats** on the first forecast it changes.
* If those next 64 labels instead alternate between eight zeros and eight ones in repeated groups, the same nominee scores log $E_5=-1.60851$ and stays out.

The fixture uses a scalar implementation of the exact-residual scoring, fresh likelihood and shared AdaGrad update. The two continuations show that the nomination does not guarantee confirmation, and a confirmed, trained term need not save loss on its next case. [Round-ten contract](../BRIEF.md)

## Reproduce

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_10/theory/check_confirmation.py --prototype
.venv/bin/python -B research/growth_coordination_20261120/round_10/theory/check_frozen_power.py
~~~

Both 130-visit replays matched the production exact head on every candidate ID and nomination. The largest absolute discrepancy across issued probabilities and closing log evidence was $2.23\times10^{-16}$. Omitting the prototype flag runs the standard-library enumeration and scalar fixtures alone. [Executable check](check_confirmation.py) · [Numerical interface](../prototype/API.md)
