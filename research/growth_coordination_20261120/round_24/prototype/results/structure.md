# Which interactions reached service?

A growth decision is counted at the opening that produced its four frozen forward issues. Service starts only after the final due release. The 24 seeds in each row all contribute to the counts. A learner that never reaches a topology contributes zero served issues and a censored acquisition time.

## Prospective decisions

| Law | Delay | Policy | Reviews | Growth proposed | Direct pair proposed | Growth served | Refit served | Chose incumbent | Terminal reviews | Wrong-feature growth served |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| interaction | 2 | staged | 936 | 453 | 0 | 46 | 30 | 836 | 24 | 0 |
| interaction | 2 | direct | 936 | 204 | 204 | 24 | 43 | 845 | 24 | 0 |
| interaction | 1 | staged | 1152 | 511 | 0 | 48 | 34 | 1069 | 24 | 2 |
| interaction | 1 | direct | 1152 | 235 | 235 | 24 | 42 | 1084 | 24 | 2 |
| main_effect | 2 | staged | 936 | 897 | 0 | 25 | 15 | 872 | 24 | 5 |
| main_effect | 2 | direct | 936 | 880 | 880 | 5 | 3 | 904 | 24 | 5 |
| stationary | 2 | staged | 936 | 935 | 0 | 3 | 3 | 906 | 24 | 3 |
| stationary | 2 | direct | 936 | 916 | 916 | 1 | 2 | 909 | 24 | 1 |

Wrong-feature growth counts an installed expansion containing a feature outside the generating law at its first service. All features are extraneous before issue 56 and under stationarity. Terminal choices have no next service.

## Which comparisons vetoed direct proposals?

| Law | Delay | Completed direct pair trials | Failed served incumbent | Failed current refit | Failed first stump | Failed second stump | Veto after passing incumbent | Veto confined to component stumps |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| interaction | 2 | 204 | 179 | 176 | 176 | 177 | 1 | 1 |
| interaction | 1 | 235 | 210 | 209 | 207 | 210 | 1 | 1 |
| main_effect | 2 | 861 | 837 | 813 | 824 | 801 | 19 | 19 |
| stationary | 2 | 893 | 892 | 882 | 865 | 869 | 0 | 0 |

Threshold failures can overlap. The complete review table contains every subset of failures, signed same-panel gains on released readings, withheld readings and probability-weighted withheld risk.

## Time to the nominal and functional interaction

| Law | Delay | Policy | Post-change issues | Nominal {0,1} | Function uses exactly {0,1} | Nonzero X×Z offset | Wrong pair | Entire probability correct | Ever served X×Z | Mean delay if served |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| interaction | 2 | staged | 3840 | 2346 | 2346 | 2346 | 0 | 0 | 23/24 | 58.00 |
| interaction | 2 | direct | 3840 | 3588 | 3588 | 3588 | 0 | 0 | 24/24 | 10.50 |
| interaction | 2 | fixed_pair | 3840 | 3708 | 3708 | 3708 | 132 | 0 | 24/24 | 5.50 |
| interaction | 1 | staged | 3840 | 2436 | 2436 | 2436 | 128 | 0 | 23/24 | 54.09 |
| interaction | 1 | direct | 3840 | 3344 | 3344 | 3344 | 316 | 0 | 22/24 | 8.00 |
| interaction | 1 | fixed_pair | 3840 | 3736 | 3736 | 3736 | 104 | 0 | 24/24 | 4.00 |
| main_effect | 2 | staged | 3840 | 0 | 0 | 0 | 183 | 0 | 0/24 | — |
| main_effect | 2 | direct | 3840 | 0 | 0 | 0 | 265 | 0 | 0/24 | — |
| main_effect | 2 | fixed_pair | 3840 | 134 | 134 | 134 | 3840 | 0 | 18/24 | 61.33 |
| stationary | 2 | staged | 3840 | 0 | 0 | 0 | 2 | 0 | 0/24 | — |
| stationary | 2 | direct | 3840 | 0 | 0 | 0 | 97 | 0 | 0/24 | — |
| stationary | 2 | fixed_pair | 3840 | 79 | 79 | 79 | 3840 | 0 | 14/24 | 88.00 |

The nominal pair lists the selected feature IDs. Functional dependence requires different fitted offsets when each feature is flipped, holding all other bits fixed. The mixed offset contrast is d00−d01−d10+d11. For the crossed residual this is nonzero precisely when its offsets are nonadditive on X and Z. Delay zero includes a state already served at issue 56. Conditional mean delay uses only acquiring seeds; the previous column gives its denominator.

## Whole-function error on the delayed interaction

Each scored issue is evaluated at all 4,096 possible binary feature vectors, keeping that issue’s actually updated bank weights. The full-cube equality tolerance is 10⁻¹² in A probability; the error columns average first over each original issue and then its 24 seeds.

| Policy | Correct entire probability / 3,840 issues | Mean absolute error | Mean worst-cell error |
| --- | --- | --- | --- |
| truth | 3840 | 0.00000 | 0.00000 |
| base | 0 | 0.22002 | 0.31757 |
| rolling | 0 | 0.22002 | 0.34429 |
| pooled | 0 | 0.22002 | 0.32237 |
| root | 0 | 0.22002 | 0.33328 |
| immediate | 106 | 0.18458 | 0.32062 |
| guarded | 835 | 0.06330 | 0.11722 |
| unguarded | 818 | 0.06256 | 0.11588 |
| bank | 0 | 0.22003 | 0.31214 |
| global | 0 | 0.22003 | 0.31214 |
| staged | 0 | 0.11431 | 0.18665 |
| direct | 0 | 0.06365 | 0.12108 |
| fixed_stump | 0 | 0.22088 | 0.35521 |
| fixed_pair | 0 | 0.07231 | 0.14580 |

The full-cube calculation integrates the original bank weights into an intercept and twelve one-feature differences in probability space. The served residual tilt is then applied on each binary vector. The bank can retain probability differences on distractor features even when the residual selects exactly the planted pair.

## Released-history search and support

| Policy | Openings | Candidate topologies examined | Eligible | Unsupported | Smallest proposed child in gated trials | Actual next or immediate services |
| --- | --- | --- | --- | --- | --- | --- |
| global | 936 | 0 | 0 | 0 | — | 912 |
| staged | 936 | 5413 | 5413 | 0 | 39 | 912 |
| direct | 936 | 15912 | 15912 | 0 | 32 | 912 |
| fixed_stump | 936 | 11232 | 11232 | 0 | — | 936 |
| fixed_pair | 936 | 61776 | 61776 | 0 | — | 936 |

A fixed-capacity policy selects on each opening. Each gated ordinary closure supplies the next actually served state, including a keep decision. The candidate archive contains every attempted child support and penalized score.

[Cohort and phase occupancy](structure_service.csv) · [Decision denominators](structure_actions.csv) · [All openings](structure_openings.csv.gz) · [All candidate fits](structure_candidates.csv.gz) · [All prospective hurdles](structure_reviews.csv.gz) · [Actual first services](structure_first_service.csv.gz)
