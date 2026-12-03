# One withheld observation per physical hour

A switch can influence many future hours, and multiple switches can be credited at the same hour. The assessment has only one observed outcome at that hour. This matters both for missing-outcome bounds and for uncertainty about the known-law expected gain. [Registered assessment units](../BRIEF.md)

For the controlled experiment, fix the inputs, masks, actual released training labels, data-independent randomness used for learning, and hence all counterfactual forecasts. Consider a new draw of just the permanently withheld A bits at their known independent Bernoulli rates rᵢ. These conditions are valid here because the methods cannot use the original withheld outcomes. Keep assessor-only partner bits and any label-derived evaluation statistics outside the conditioning set. The fixed-seed original analysis still has its original observed labels. In the field the rᵢ are unknown, and the independence of different hours is an additional assumption.

At one held-out hour with A=y, let z_B=logit(p_B) for a forecast B. The gain of B over A₀ equals y(z_B−z_A₀) plus a term depending only on the two issued probabilities. Its difference from known-law expected gain is exactly (y−r)(z_B−z_A₀). This holds for any two frozen forecasts. Constants also cancel on centering any signed sum of gains. Thus once coefficients at a physical hour have been combined, **one copy of y−r prices every visit to that hour**.

For target s let z_H refer to the path with G before the most recent three issues and U during them. Let z_J refer to U before the recent window and G during it. The other two logits z_U and z_G belong to the pure policies. The target-wise grouping identity yields these coefficients for *later minus near*, the registered mechanism contrast:

$$
c^G_i=2z_H-z_U-z_G,\qquad c^U_i=z_G+z_U-2z_J.
$$

Indeed, later minus near is total minus twice near. The total coefficient is z_G−z_U in both orders. The near coefficients are z_G−z_H and z_J−z_U. For order C, the measured mechanism contrast minus its stored expected version must equal Σᵢ(yᵢ−rᵢ)cᶜᵢ. This residual identity is pathwise given the original rates and forecasts. Its proof requires no independence.

With independent resampled assessment bits, conditional variances and covariance follow immediately:

$$
\operatorname{Cov}(Q^a,Q^b\mid\text{inputs and training})
=\sum_i r_i(1-r_i)c_i^a c_i^b .
$$

Averaging 24 independent seed-level draws divides the sum of their conditional covariance matrices by 24². This quantifies assessment-label noise at fixed sampled training histories, rates and covariates. The registered interval varies the paired seed summaries and includes variation in those histories. If assessment hours are dependent, their off-diagonal covariance terms are also needed. Treating repeated visits as independent would omit cross-products even when the physical hours themselves are independent. Similarly, with a missing bit the sharp gain bounds choose its value after summing that hour's possible gains over all visits. The same missing bit cannot take different values for two credited decisions.

For example, take one missing hour where both endpoint forecasts are 1/2 and the G-prefix intermediate is 3/4. The possible G-prefix near gains are −ln(1.5) for a busy outcome and +ln(2) for quiet. Each corresponding later gain is its negative. Independent extrema for the two parts would give a total range from −ln(3) to +ln(3). The shared outcome gives the sharp total range [0,0].

The checker enumerates every binary label sequence for each of the three seven-issue fixtures at nonconstant rates. In the same-endpoint construction, G- and U-prefix contrasts have equal variance 3.325869 and covariance −3.325869 nats²; their sum is constant for every outcome. In the single persistent-change construction both variances and their covariance are +1.846994 nats². These two cases demonstrate why a standard error for a difference of the two orders must respect the shared assessments. [Complete exact enumeration](check_noise.py) · [Target-wise grouping proof](DECOMPOSITIONS.md)
