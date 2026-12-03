# How much of the served-parent versus flat contrast came from the realized labels?

On the **shared synthetic law under the two-block delay**, served-parent saved **12.204 nats per seed** against flat. The known success probabilities assign **11.879 nats of savings** to the forecasts the two arms actually issued. The realized labels contributed the remaining **0.325 nat**. On the prompt clock, label noise went the other way, reducing predictable savings of 6.226 nats to realized savings of 5.562. The two delayed paths issued different probabilities on only 15,584 of their 294,912 scored comparisons. [Original forecasts and truth schema](../prototype/STUDY_API.md) · [Independent checker](check_label_noise.py)

## Full scored window

The sign convention is served-parent loss minus flat loss. Each number is cumulative nats over 192 scored blocks of 64 rows, averaged over the 24 seeds. “Predictable” sums the Bernoulli expected losses using the true probability and both original forecasts on each row. “Noise” is realized minus predictable. The 95% bounds cover this noise simultaneously across the ten law/clock rows under the registered sampling law, allowing arbitrary dependence between rows of the table. Bound endpoints are rounded outward.

| Law | Release delay | Realized | Predictable | Noise | Simultaneous 95% noise bounds |
|---|---:|---:|---:|---:|---:|
| Shared | 2 | −12.204 | −11.879 | −0.325 | [−4.61, 4.61] |
| Shared | 1 | −5.562 | −6.226 | +0.664 | [−3.83, 3.83] |
| One overlap | 2 | +858.342 | +866.914 | −8.572 | [−34.51, 34.46] |
| One overlap | 1 | +890.362 | +899.073 | −8.712 | [−35.13, 35.07] |
| Disjoint | 2 | +876.806 | +881.102 | −4.295 | [−34.67, 34.61] |
| Disjoint | 1 | +902.319 | +910.069 | −7.750 | [−35.39, 35.34] |
| Pair | 2 | −113.013 | −118.313 | +5.301 | [−14.10, 14.10] |
| Pair | 1 | −156.604 | −155.607 | −0.997 | [−16.50, 16.50] |
| Stationary | 2 | −103.306 | −105.812 | +2.506 | [−14.99, 14.99] |
| Stationary | 1 | −159.228 | −162.185 | +2.957 | [−17.31, 17.31] |

The larger one-overlap and disjoint costs remain under the known row probabilities. On the shared delayed law, the study's paired seed-level 95% interval for the **mean realized loss contrast across streams** is [−17.95, −6.46]. Its target differs from the noise band [−4.61, 4.61]. Repeating the experiment changes the inputs, commissioning, rankings, service paths and labels. The predictable contrast in the table uses the service states reached in these streams. [Released seed intervals](../prototype/results/paired_intervals.csv)

## Conditional cumulants along adaptive paths

For one law and clock, order seeds increasingly and rows by original issue and case. Condition on the inputs and hidden coordinates, which the generative law draws independently of the label uniforms. At each row the two actual forecasts $p_s,p_f$ are fixed by information available before its own label, including each arm's own released history. Exposing earlier latent outcomes to the mathematical filtration is also safe here because the next label uniform is independent. The model still only uses released information. This argument uses the ideal independent sampling law represented by the seeded simulator.

Let $\theta$ be the row's true probability and $d=\operatorname{logit}(p_f)-\operatorname{logit}(p_s)$. The loss contrast on that row is $Y\log(p_f/p_s)+(1-Y)\log[(1-p_f)/(1-p_s)]$. Subtracting its pre-label expectation leaves $d(Y-\theta)$. Let $M_t$ sum these differences over rows. For any fixed $\lambda$, the exact predictable log moment-generating function is

$$
k_i(\lambda)=\log[1+\theta_i(\exp(\lambda d_i)-1)]-\lambda\theta_i d_i,\qquad
K_t(\lambda)=\sum_{i\le t}k_i(\lambda).
$$

Thus $\exp(\lambda M_t-K_t(\lambda))$ has conditional expectation equal to its value one row earlier. This remains true as trajectories change in response to earlier labels. Conditioning instead on the *complete* realized sequence of choices can reveal those labels. For an exact two-row check, take independent fair labels, $d_1=1$ and $d_2=Y_1$. The exponential process has mean one, but $E[M_2\mid d_2=1]=1/2$.

For each sign $\epsilon\in\{-1,1\}$, mix the exponential processes equally over the 11 fixed values $\lambda_j=2^{-j}$ for $j=0,\ldots,10$. This gives a nonnegative mean-one martingale. Ville's inequality and a union bound over ten laws/clocks and two signs control any crossing of $20/.05=400$ with probability at most .05. On the realized path, solve for the positive root $b_\epsilon$ of

$$
\frac{1}{11}\sum_{j=0}^{10}
  \exp\{\lambda_j b_\epsilon-K_t(\epsilon\lambda_j)\}=400.
$$

The simultaneous bounds on $M_t$ are $[-b_-,b_+]$, intersected with the deterministic sum of the smallest and largest feasible centered row increments. This last step gives zero width if all issued forecasts coincide. The calculation uses the path-dependent cumulants inside the martingales, so it does not require freezing the future fitted states or selecting a best tilt after seeing the labels. The guarantee holds over every prefix for each law/clock stream in the fixed ordering. The table takes the last prefix and divides by 24. The script also reports $\sqrt{\sum_i \theta_i(1-\theta_i)d_i^2}/24$, a predictable variation scale. It is not generally a standard error conditional on the final histories.

Both arms use the *same* outcome on each row. The two clocks and five laws also share the label uniform on matched rows. At a common row in two paths $a,b$, the conditional covariance of their noise increments given the common inputs and earlier uniforms is $d_a d_b[\min(\theta_a,\theta_b)-\theta_a\theta_b]$. The simultaneous union bound does not need this covariance. Treating the ten contrasts as independent replicates, or using another law's already-exposed current label in the per-row likelihood calculation, would change the inference.

The checker verifies the runtime receipt's SHA-256 for the manifest and its SHA-256 for each of the five NPZ archives. It reconstructs all 240 law/clock/seed contrasts directly from issued probabilities, truth and labels, cross-checks stored expected losses and the released score CSV, and verifies the labels against the stored common uniforms. Run `.venv/bin/python -B research/growth_coordination_20261120/round_16/theory/check_label_noise.py`. [Runtime receipt](../prototype/results/runtime.json) · [Archive manifest](../prototype/results/controlled.json) · [Released per-seed scores](../prototype/results/seed_contrasts.csv)
