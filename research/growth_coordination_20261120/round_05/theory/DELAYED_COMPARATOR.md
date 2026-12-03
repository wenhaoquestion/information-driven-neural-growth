# Hourly loss bounds when feedback arrives by panel

The sealed forecasts admit a sharp bound for each panel. Carrying a bound across panels requires an explicit rule for updating weights from the labels of earlier **issued** panels. The feedback-chain calculation below describes a separate policy. The trial updates its production model by chronological replay and settles its sealed hourly probabilities. [Trial design](../BRIEF.md) · [Bank forecast and update](../../round_04/prototype/bank_growth.py)

## One sealed panel

For $m$ hours let $a_{hi}>0$ be expert $i$'s issued probability of hour $h$'s realized label, $\pi_i$ its fixed issue-time weight, and $L_i=-\sum_h\log a_{hi}$. With $q_h=\sum_i\pi_i a_{hi}$, the scored marginal loss is $L_{\rm issue}=-\sum_h\log q_h$. Generalized Hölder applied to the $m$ factors $(\pi_i a_{hi})^{1/m}$ gives

$$
\sum_i\pi_i\left(\prod_h a_{hi}\right)^{1/m}
  \le \prod_h\left(\sum_i\pi_i a_{hi}\right)^{1/m},
\qquad
L_{\rm issue}\le -m\log\sum_i\pi_i e^{-L_i/m}.
$$

The bound is sharp given only the component losses and weights. Set each of expert $i$'s observed-label probabilities to $e^{-L_i/m}$ to get equality. Keeping just one term gives $L_{\rm issue}-L_i\le m\log(1/\pi_i)$. For the issued global guard, use the actual global odds at issue. For the local guard, apply the inequality on the visits to each top-level post-cut gate with its own parent and served child forecasts. Sum over these disjoint routes. Hours with no post-cut gate tie the fixed bank exactly. The inequality is pathwise and allows dependence among the hourly labels.

## A feedback rule with a cumulative marginal-loss guarantee

Consider a different aggregator of issued expert forecasts. Choose an integer $M$ bounding every panel length in its sequence. Issue each panel with the current weights $\pi_{i,b}$. When all its eligible labels settle, compute each expert's loss $L_{i,b}$ **from its sealed probabilities** and set

$$
Z_b=\sum_i\pi_{i,b}e^{-L_{i,b}/M},\qquad
\pi_{i,b+1}=\pi_{i,b}e^{-L_{i,b}/M}/Z_b.
$$

For a panel shorter than $M$, append $M-m_b$ unit likelihood factors to Hölder's inequality. The panel bound becomes $L_{{\rm issue},b}\le -M\log Z_b$. If the preceding panel's settlement is available and permitted by the source cutoff when the next panel is issued, the product of the normalizers gives the cumulative bound below.

$$
\sum_b L_{{\rm issue},b}
\le -M\log\sum_i\pi_{i,1}\exp\!\left[-\frac1M\sum_bL_{i,b}\right]
\le \sum_b L_{i,b}+M\log(1/\pi_{i,1}) .
$$

The comparison uses the same expert throughout the sequence. The expert can change its forecasts as information arrives. With several panels outstanding, maintain one such sequence of weights per feedback chain. A panel can follow another on its chain only when the earlier panel's primary settlement is available and admissible before issue. With known length cap $M_c$ and starting prior $\pi_{i,c}$ on chain $c$, sum the bounds to get a total allowance $\sum_c M_c\log(1/\pi_{i,c})$. Using a different denominator $m_b$ at every update instead gives a bound for losses divided by their respective panel lengths.

### The three Jersey City panels

December 2026, January 2027 and February 2027 have 744, 744 and 672 New York hours, respectively. The cutoff permits information through October, November and December 2026 for the three issues. December's outcomes are ineligible for the January issue, and January's are ineligible for February. With equal starting weights on the fixed and hard arms, the release status at the February issue determines the alternative aggregator's full-window allowance.

| Settlement status at February issue | Admissible chains | Allowance against either issued arm |
|---|---|---:|
| December's eligible primary settlement is available through the validated contiguous cutoff | December → February, and January | $(744+744)\log2=1031.403005$ nats |
| December's settlement is unavailable or inadmissible | One chain per month | $(744+744+672)\log2=1497.197910$ nats |

These are worst-case cumulative allowances under complete issuance and scoring. They use the release dependency itself, without assuming a future archive arrival date. The production guard uses replay-trained odds and a different update rule.

## Full-likelihood updates under alternating labels

Take two fixed experts predicting $3/4$ and $1/4$ for label one, with initial weights $1/2$. Issue a panel of $m\ge2$ successes, then a panel of $m$ failures, and repeat. Settle each panel before issuing the next. If weights are updated with the ordinary full panel likelihood, the odds after a success panel are $3^m$ in favor of the first expert, and after the failure panel they return to one. The issued probability of a success in the first panel is $1/2$. The issued probability of a failure in the second is $(3^m+3)/[4(1+3^m)]$. Hence the excess marginal loss over either fixed expert per pair of panels is

$$
m\log\!\left[\frac32\frac{1+3^m}{3+3^m}\right]>0 .
$$

At $m=8$ this is **3.241283 nats every two panels**, accumulating linearly. Full-likelihood updates do telescope for the different score $-\log\sum_i\pi_i\prod_h a_{hi}$ assigned to the panel as a single joint outcome. The change of score is decisive even when every settlement arrives before the next issue.

Run the checker from the project root. It verifies a sharpness case, the alternating-panel loss, both calendar allowances, and telescoping with varying forecasts and unequal panel lengths. [Standard-library checker](check_chains.py)

~~~sh
python3 -B research/growth_coordination_20261120/round_05/theory/check_chains.py
~~~
