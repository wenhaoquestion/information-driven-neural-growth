# What the 10% observation schedule optimizes

An issue contains $H$ intended hours and exactly $K=\lfloor H/10\rfloor$ shifts. Each shift observes one direction in one hour. A hit means at least 25 bicycle passages in that direction-hour. **To maximize the expected number of hits, choose the larger directional probability in each hour and take the $K$ largest hourly maxima.** Arbitrary dependence within and across hours is allowed. [Allocation design](allocation_protocol.md)

Condition on the information available at issue. Let $p_i$ be the true marginal probability and $q_i$ its issued forecast for direction-hour $i$. Observation leaves the count unchanged. For a schedule $A$, linearity gives $E[\sum_{i\in A}Y_i]=\sum_{i\in A}p_i$. Switching an assigned direction to its hour's maximum cannot decrease this sum. Exchanging a selected hour with a higher unselected maximum increases it. This proves optimality, including ties and the zero-shift case. Applying the same argument to $q$ yields the model-optimal schedule. Dependence matters for other objectives, such as the chance of at least one hit, which cannot generally be recovered from marginals alone.

## A bound in marginal log loss

Let $A_*$ and $A_q$ be true- and forecast-optimal schedules. Their symmetric difference $D$ contains $2m$ direction-hours, where $m=|A_*\setminus A_q|\le K$. Let $M_q=\sum_{A_q}q_i-\sum_{A_*}q_i\ge0$. The oracle's expected advantage $R$ in hits satisfies

$$
0\le R\le \min\!\left\{m,\ \sqrt{m\sum_{i\in D}\mathrm{KL}(\operatorname{Ber}(p_i)\Vert\operatorname{Ber}(q_i))}-M_q\right\}
\le \sqrt{K\sum_{i=1}^{2H}\mathrm{KL}(\operatorname{Ber}(p_i)\Vert\operatorname{Ber}(q_i))}.
$$

Subtract the issued-probability advantage of $A_q$ from the corresponding signed sum of $p_i-q_i$. Common selections cancel, so $R+M_q\le\sum_{i\in D}|p_i-q_i|$. The Bernoulli divergence as a function of $p$ has minimum zero at $p=q$ and second derivative $1/[p(1-p)]\ge4$. Hence $2(p-q)^2\le\mathrm{KL}$. Cauchy–Schwarz gives the displayed square root. The cap $m$ follows because each exclusive oracle shift can contribute at most one hit. The leading constant in the square root can be approached with one shift and two tied forecasts at $1/2$ when the true direction probabilities are $1/2\pm\epsilon$.

With natural logs, the sum of marginal divergences equals the **expected excess summed directional log loss over the true marginals**, conditional on issue information. Linearity again suffices for dependent outcomes. If $e$ is this expected excess averaged over all $2H$ directions and $K>0$, regret per shift is at most $\min(1,\sqrt{2He/K})$. A difference between two models' realized log losses on settled observations does not supply $e$. [Finite checks](allocation_theory.py)

## Log loss and hit counts can rank models differently

Consider ten hours and one shift. The first two northbound directions have true probabilities 0.90 and 0.80. The other 18 probabilities are 0.05. Model A forecasts 0.84 and 0.85 on the first two and 0.05 elsewhere. Model B forecasts 0.99 and 0.90 on the first two and 0.45 elsewhere. On a panel with exactly one hit, at the first northbound hour, the rankings differ both in realization and expectation.

| Model | Selected northbound hour | Realized summed log loss | Realized hits | Expected summed log loss | Expected hits |
|---|---:|---:|---:|---:|---:|
| A | 2 | 2.995 | 0 | 4.423 | 0.80 |
| B | 1 | 13.074 | 1 | 11.956 | 0.90 |

The score uses all direction-hours. The schedule spends its budget only on the top predictions. A model can forecast most directions more accurately while reversing the order at the cutoff. [Example inputs and outputs](allocation_theory.json)

## Paired coverage with missing labels

Fix schedules $A,B$ and their observed hit difference $d_{obs}$, signed A minus B. Let $u_A$ and $u_B$ count missing direction-hours selected exclusively by A or B. With unrestricted binary completions, the sharp paired full-panel interval is $[d_{obs}-u_B,d_{obs}+u_A]$. A shared missing direction-hour has coefficient zero. Different directions at the same hour can have different labels even if both are missing. Each endpoint can be attained by setting exclusive missing labels by the sign of their coefficient. Dividing by the fixed $K>0$ gives hits per assigned shift.

The finite checks enumerated all 760 two-shift schedules under a dependent 20-hour joint law and confirmed the regret bound for 760 forecast panels, one selecting each schedule. The first two northbound targets were perfectly correlated. The best expected total was 7/4 hits. Separate examples enumerated all completions of shared missing labels. One had an exact paired interval [0,1] although subtracting separate ranges gave [−1,2]. Identical schedules had paired difference zero even when every chosen label was missing. No source observations enter these checks. [Verification code](allocation_theory.py) · [Calculated examples](allocation_theory.json)
