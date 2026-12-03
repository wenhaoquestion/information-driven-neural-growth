# Repricing the last three decisions on each target issue

A target issue needs only four issued functions to identify the registered near and later gains. Let U and G be the two original native forecasts. At absolute issue s, set k=max(23,s−3). H(k) follows G through k and U thereafter. J(k) follows U through k and G thereafter. A loss in the table refers to the same held A readings on s.

| Prefix | Near gain on s | Later gain on s |
|---|---|---|
| G | L(H(k)) − L(G) | L(U) − L(H(k)) |
| U | L(U) − L(J(k)) | L(J(k)) − L(G) |

The switches at s−2, s−1 and s are the last three that can affect s. Their adjacent loss differences telescope to the near column. For the first three scored issues, k=23, H(23)=U and J(23)=G, so the later contribution is exactly zero. Every target’s two pieces add to its original U-minus-G loss, separately for busy and quiet hours and for generating-law expected losses. [Registered issue chronology](../prototype/PROTOCOL.md)

The checker selects the latest changed cut through k for each order, reconstructs its served tree on the original feature bits, and checks its issue digest against the saved hybrid commitment. When a cut leaves the operating state equal, the previous hybrid supplies the forecast. It checks the two native probabilities against the original Round 22 binary64 values. No switch-gain or horizon table enters the calculation. The reference comparisons use the released seed totals and the eight target-issue windows. [Repricing checker](check_recent_window.py) · [Archive contract](../prototype/STUDY_API.md)

## Delayed common-then-subgroup results

Both prefix orders placed most of the guarded policy’s gain after the third issue. Across 24 seeds, the near gain was less than one nat in magnitude under either order. The later gain exceeded 13 nats per seed in both. The last column uses the registered paired mean ±1.96 seed standard errors.

| Prefix | Pricing on the same held hours | Mean near gain | Mean later gain | Later minus near, nats per seed (95% interval) |
|---|---|---:|---:|---:|
| G | Observed A | 0.322 | 13.935 | 13.613 (4.990, 22.237) |
| U | Observed A | −0.506 | 14.762 | 15.268 (6.221, 24.314) |
| G | Expected under generating law | 0.342 | 14.421 | 14.079 (5.659, 22.498) |
| U | Expected under generating law | −0.157 | 14.920 | 15.078 (6.713, 23.442) |

There were 73,573 held readings on 4,608 physical target issues. Near plus later reproduced the original gain on all 9,216 order-target pairs with zero numerical discrepancy. The largest discrepancy in the six observed/expected, busy/quiet/combined price components against the released seed and target-window totals was 9.95×10⁻¹⁴ nats. The checker also compares the values for every seed and order with the separate switch-by-switch calculation. [Original controlled issue archive](../prototype/results/controlled.json) · [Independent switch-sum receipt](../checks/primary_switches.json)

## Conditional variability from withheld labels

With released training feedback, masks, covariates and generating rates held fixed, resampling the never-released A outcomes leaves all four paths fixed. On a held hour of rate r, write z for a forecast’s log odds. The coefficients of the observed label in the two later-minus-near contrasts are cG=2zH−zU−zG and cU=zG+zU−2zJ. The centered contrasts equal the sums of cG(Y−r) and cU(Y−r) over the held hours. On this generator the held labels are conditionally independent, so the conditional covariance for each seed equals the sum of r(1−r) times the outer product of (cG,cU). The covariance of the 24-seed mean divides the sum of the seed matrices by 24². The paired seed interval also reflects variation in released histories, reached paths, masks and covariates across realized simulation seeds. [Original controlled generator](../../round_22/prototype/study.py)

The conditional standard errors of the two mean contrasts were **1.562 nats for G and 1.521 for U**. The observed paired standard errors across seeds were 4.400 and 4.616. Shared labels gave a covariance of 2.1107 nats² and correlation of 0.889 between the two mean contrasts, giving a conditional standard error of 0.728 for their difference. The observed mean contrasts differed from their conditional expectations by −0.465 and +0.190 nats, respectively.

Run the checker from the project root. Its output includes both orders’ observed and expected near/later scores and both conditional variances and their covariance for each seed.

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_23/theory/check_recent_window.py
~~~
