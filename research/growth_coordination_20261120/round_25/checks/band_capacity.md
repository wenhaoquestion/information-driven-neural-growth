# Population capacity on three feasible threshold regions

**At the specified two-stump bank, three residual leaves recover the generating probabilities exactly.** Their population Bernoulli loss is 0.475052 nats per hour, an improvement of **0.032877** over the best one-feature residual and **0.109048** over the uncorrected bank.

Let a = logistic(−1.5) = 0.182426 and h = 1 − a = 0.817574. The four equally weighted hour bands map to 00, 10, 10 and 11, so the three feasible regions have masses (1/4, 1/2, 1/4) and target probabilities (a, h, a). A saturated stump rising at X issues (a, h, h). A saturated stump falling at Z issues (h, h, a). Their equal probability mixture issues (0.5, h, 0.5). Each residual adds an original grid offset to this bank's logit.

| Correction on the fixed equal mixture | Optimal leaf offsets | Probability issued in 00, 10, 11 | Loss, nats/hour | Excess over Bayes |
|---|---|---|---:|---:|
| None | 0 | 0.500000, 0.817574, 0.500000 | 0.584099 | 0.109048 |
| Global | −0.5 or −1, tied | 0.377541, 0.731059, 0.377541 at −0.5 | 0.530488 | 0.055437 |
| X only | −1.5, −0.5 | 0.182426, 0.731059, 0.377541 | 0.507929 | 0.032877 |
| Z only | −0.5, −1.5 | 0.377541, 0.731059, 0.182426 | 0.507929 | 0.032877 |
| Certified three-region tree | −1.5, 0, −1.5 | 0.182426, 0.817574, 0.182426 | 0.475052 | 0.000000 |

The calculation enumerates 11 global offsets, 121 ordered tuples for each threshold and 1,331 tuples for the feasible three leaves. The global objective is symmetric around offset −0.75, which accounts for the tie. A residual split on an independent distractor cannot improve on the global population minimum because its branches have the same conditional target distribution and bank probabilities. These are unpenalized predictive losses at the population law. [Numerical results](band_capacity.json) · [Enumeration](band_capacity.py)

### Sharp variation bound for the bare bank

On the ordered feasible regions, a single threshold stump has probability variation |p₁₀ − p₀₀| + |p₁₁ − p₁₀| ≤ h − a = 0.635149. A distractor stump's conditional mean is constant across regions when the distractor is independent. The triangle inequality gives the same upper bound for any fixed convex mixture, regardless of its number of stumps. The specified equal mixture attains the bound. The target variation is 2(h − a) = 1.270298.

For every stump, a ≤ p₀₀ + p₁₁ − p₁₀ ≤ h. The middle probability equals one endpoint for a threshold stump, and all three region means coincide for an independent distractor. The bound is linear and hence survives mixing. Averaging predictions over independent distractors can only decrease log loss by convexity. By symmetry and convexity we can pool the endpoint predictions to e without increasing risk, while retaining middle probability m. The bound gives e ≥ (m + a)/2 ≥ a. Endpoint loss increases above its true probability a. Equality at e = (m + a)/2 is attainable for every m between a and h by mixing the specified two-stump predictor with the constant-low expert.

Minimizing the remaining one-dimensional strictly convex risk gives endpoints **0.445005**, middle **0.707584** and loss **0.568097**. This distribution assigns 82.6827% weight to the equal rising/falling mixture and 17.3173% to the constant-low expert. Thus even allowing arbitrary input-independent mixture weights leaves **0.093045 nats/hour** of excess bare-bank loss in this population. An online bank may choose different weights from its actual history.

The same residual equals −1.5 + 1.5X − 1.5Z on the feasible binary inputs. The missing 01 cell leaves the four-cell interaction contrast unidentified. The population gap measures the value of representing both thresholds on this support. How often a finite-sample search and gate recover the three leaves is a separate empirical question. [Reproducible source](band_capacity.py)
