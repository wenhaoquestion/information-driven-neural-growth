# What the controlled trees actually served

On the stationary law the correct directional correction was zero in every hour. With two-block feedback and observed-north selection, the complete-only tree nevertheless served a **+1.492 mean log-odds correction**, close to its +1.5 population fitting target. It overpredicted the north share among discordances by **31.36 percentage points**. Using singleton evidence for both fitting and confirmation reduced this bias to **0.13 points**. When hidden south drove selection, the observed-reading tree itself served a mean correction of **−.932**, close to its −1 target. It then underpredicted the north share by **20.34 points**. [Population projections](PROJECTION.md) · [Final controlled manifest](../prototype/results/controlled.json)

## What is being compared

For each of 24 seeds, each clock and all four masks, this audit reads the actual served trees in absolute issues 56–215, their original four-state forecasts and the true conditional probabilities at the 64 issued feature rows. Each law/mask/clock therefore has 245,760 physical hours. Conditioning on the generator law averages out outcome noise but retains the finite histories, nominees, installs, lags and topology choices of the archived learners. The same exogenous draws recur across masks, clocks, policies and laws. No hidden assessment value was supplied to a learner. [Study archive contract](../prototype/STUDY_API.md)

For each served leaf, the **population fitting target** minimizes the arm’s fitting objective over the eleven legal offsets. We enumerate the registered balanced H, A and exogenous V signs conditional on the leaf’s actual path, integrate the intervention’s observation probabilities, and marginalize all independent nuisance predicates. The sign A is restricted only when the actual path tests it. For the two endogenous interventions this is a population average over the stochastic mask rule; each registered analytic projection is compared with a path served under its fixed hash draws. The displayed mean target weights those leaf targets by the actual issued hours. An exact match counts equality to the grid target. Finite four-block fits, confirmation, the warm start and turnover can keep the served value away from it.

For the **latent loss comparator**, keep each actual issue’s topology, fix its original 64 covariate rows and independently minimize expected joint log loss in each leaf over the eleven offsets using the known unmasked generator. This is a per-issue oracle refit. Its use of the generator is confined to this audit. For a true discordance probability d*, true direction share s* and issued share s, the loss above the rowwise correct-direction forecast with the same aggregate masses is d* times the Bernoulli KL divergence from s* to s. Splitting that excess at the oracle’s loss gives two nonnegative terms. **Fit** prices the coefficients actually served above the best coefficients on this topology. **Capacity** prices the best attainable tree on this topology above the rowwise correct-direction forecast. These terms sum exactly on the issued rows. The checker separately integrates each issued tree on an independent, balanced population and repeats that decomposition using population-optimal coefficients, removing the fixed panel’s compositional advantage.

For stationary and volume every served topology can set all offsets to zero, which attains the true direction on every row. Capacity is therefore exactly zero and the reported directional excess is entirely avoidable coefficient error. The volume law additionally changes the aggregate state probabilities beyond the tree family. This costs **5.971 nats/64** on the original rows even at correct directional calibration, common to all masks and arms. Add this amount to the directional excess to obtain total joint excess above the true law. On stationary and heterogeneous the aggregate contribution is zero.

## Where direction was distorted

The following table covers the two-block clock. CC uses complete cases for fitting and confirmation. OO uses observed readings for both. Within every paired cell the order is CC / OO. Nonzero corrections are all spurious on these two laws. “Wrong preference” counts strict reversals of the true more likely exclusive direction, with exact forecast ties reported separately by the checker. A small nonzero correction can preserve that preference. Bias gives the mean forecast north share minus its true share among discordances. MAE gives its mean absolute error. Each seed’s calibration averages are weighted by its true discordance probabilities before averaging over the 24 seeds.

| Law | Mask | Mean served offset | Mean population fitting target | Matches target, % | Nonzero, % | Wrong preference, % | Bias, pp | MAE, pp |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| stationary | complete | 0.021 / 0.021 | 0.000 / 0.000 | 36.1 / 36.1 | 63.9 / 63.9 | 5.6 / 5.6 | 0.52 / 0.52 | 3.61 / 3.61 |
| stationary | independent outage | -0.024 / -0.000 | 0.000 / 0.000 | 19.9 / 27.2 | 80.1 / 72.8 | 14.6 / 10.1 | -0.51 / 0.01 | 7.89 / 4.98 |
| stationary | observed north | 1.492 / 0.004 | 1.500 / 0.000 | 98.4 / 29.1 | 100.0 / 70.9 | 50.1 / 13.4 | 31.36 / 0.13 | 31.36 / 5.34 |
| stationary | hidden south | -1.450 / -0.932 | -1.500 / -1.000 | 90.5 / 50.8 | 100.0 / 98.8 | 49.9 / 45.6 | -29.95 / -20.34 | 29.95 / 20.41 |
| volume | complete | 0.019 / 0.019 | 0.000 / 0.000 | 35.4 / 35.4 | 64.6 / 64.6 | 7.9 / 7.9 | 0.48 / 0.48 | 4.05 / 4.05 |
| volume | independent outage | -0.037 / 0.013 | 0.000 / 0.000 | 16.0 / 34.1 | 84.0 / 65.9 | 24.5 / 10.5 | -0.83 / 0.35 | 10.50 / 4.74 |
| volume | observed north | 1.473 / 0.040 | 1.500 / 0.125 | 94.7 / 15.4 | 100.0 / 60.2 | 50.1 / 9.2 | 31.17 / 0.97 | 31.17 / 4.16 |
| volume | hidden south | -1.418 / -0.742 | -1.500 / -0.500 | 84.0 / 28.2 | 100.0 / 98.1 | 49.9 / 39.0 | -29.29 / -16.22 | 29.29 / 16.65 |

Volume gives a different lesson about calibration. With observed-north selection the population OO offset on the served partitions was +.125, even though true direction was unchanged. OO served +.040 on average, matched that target on only 15.4% of hours, and paid .236 excess directional nats/64. With hidden-south selection it served −.742 against a −.500 target and paid 2.049 directional nats/64. The corresponding independent-population costs of these actual served trees were .238 and 2.045. On stationary hidden-south they were 3.612, compared with 3.621 on the issued rows. The direction errors therefore persist after integrating away the particular mix of each issue’s 64 covariate rows.

## Recovery when direction really changes

Here the true offset is −1 or +1 according to the original A sign. “Correct sign” requires a nonzero correction with the true sign. “Exact” also requires the correct magnitude. Fit and capacity are nats per original 64-hour issue. “Gain over base” compares the served tree’s latent expected loss to leaving the directional offset at zero. Figures below are for the two-block clock.

| Mask | Correct sign, % CC / OO | Exact offset, % CC / OO | Wrong preference, % CC / OO | Fit CC / OO | Capacity CC / OO | Gain over base CC / OO |
|---|---:|---:|---:|---:|---:|---:|
| complete | 94.7 / 94.7 | 54.2 / 54.2 | 4.3 / 4.3 | 0.352 / 0.352 | 0.223 / 0.223 | 2.785 / 2.785 |
| independent outage | 87.8 / 93.0 | 36.0 / 47.8 | 10.3 / 6.4 | 0.788 / 0.456 | 0.458 / 0.325 | 2.114 / 2.579 |
| observed north | 51.1 / 94.2 | 1.7 / 55.9 | 47.5 / 4.8 | 6.981 / 0.394 | 1.344 / 0.194 | -4.965 / 2.772 |
| hidden south | 50.6 / 80.9 | 3.6 / 3.1 | 47.1 / 22.3 | 6.451 / 2.082 | 1.614 / 0.453 | -4.705 / 0.825 |

Under independent outages, observed-reading growth recovered more of the heterogeneous signal while serving smaller spurious errors on stationary data. On independent balanced covariates, the same issued OO topologies and coefficients cost .442 nats/64 in fitting and .339 in capacity, close to .456 and .325 on the original panels. Under observed-north selection, the delayed heterogeneous CC tree was worse than the unedited base by 4.965 nats/64. OO improved on the base by 2.772. Under hidden-south selection, OO recovered enough direction signal to improve on base by .825 even though its stationary correction was substantially biased. A positive heterogeneous gain can coexist with that null distortion.

## Both clocks and the four fitting/confirmation combinations

Each entry is latent directional excess in nats/64 averaged over all seed and issue paths. The first letter selects fitting, the second selects confirmation. Lower is better. The final column counts seeds with lower / equal / higher OO excess than CC on the identical hours (tolerance 10⁻⁸ nat per 64-hour issue). These counts describe paired histories. They do not multiply the amount of independent evidence across scenarios or clocks.

| Law | Mask | Delay | CC | CO | OC | OO | OO lower / equal / higher |
|---|---|---:|---:|---:|---:|---:|---|
| stationary | complete | 2 | 0.197 | 0.197 | 0.197 | 0.197 | 0/24/0 |
| stationary | complete | 1 | 0.312 | 0.312 | 0.312 | 0.312 | 0/24/0 |
| stationary | independent outage | 2 | 1.059 | 1.024 | 0.099 | 0.358 | 19/2/3 |
| stationary | independent outage | 1 | 0.908 | 0.981 | 0.334 | 0.404 | 18/2/4 |
| stationary | observed north | 2 | 7.792 | 1.705 | 1.671 | 0.367 | 24/0/0 |
| stationary | observed north | 1 | 7.790 | 2.822 | 1.788 | 0.376 | 24/0/0 |
| stationary | hidden south | 2 | 7.336 | 5.714 | 5.441 | 3.621 | 24/0/0 |
| stationary | hidden south | 1 | 7.510 | 5.649 | 4.843 | 3.615 | 24/0/0 |
| volume | complete | 2 | 0.201 | 0.201 | 0.201 | 0.201 | 0/24/0 |
| volume | complete | 1 | 0.238 | 0.238 | 0.238 | 0.238 | 0/24/0 |
| volume | independent outage | 2 | 1.210 | 0.866 | 0.231 | 0.279 | 21/2/1 |
| volume | independent outage | 1 | 0.612 | 0.799 | 0.209 | 0.275 | 17/0/7 |
| volume | observed north | 2 | 5.811 | 2.426 | 1.503 | 0.236 | 24/0/0 |
| volume | observed north | 1 | 5.843 | 3.269 | 1.437 | 0.389 | 24/0/0 |
| volume | hidden south | 2 | 5.351 | 4.059 | 3.835 | 2.049 | 24/0/0 |
| volume | hidden south | 1 | 5.533 | 4.122 | 3.401 | 1.757 | 24/0/0 |
| hetero | complete | 2 | 0.575 | 0.575 | 0.575 | 0.575 | 0/24/0 |
| hetero | complete | 1 | 0.581 | 0.581 | 0.581 | 0.581 | 0/24/0 |
| hetero | independent outage | 2 | 1.246 | 1.135 | 0.724 | 0.781 | 17/0/7 |
| hetero | independent outage | 1 | 1.011 | 1.043 | 0.821 | 0.556 | 18/0/6 |
| hetero | observed north | 2 | 8.325 | 3.409 | 1.927 | 0.588 | 24/0/0 |
| hetero | observed north | 1 | 7.677 | 3.284 | 2.029 | 0.530 | 24/0/0 |
| hetero | hidden south | 2 | 8.065 | 4.924 | 5.134 | 2.535 | 24/0/0 |
| hetero | hidden south | 1 | 8.292 | 4.644 | 4.652 | 2.282 | 24/0/0 |

The checker verifies the runtime-linked manifest and freeze, and the SHA-256 of all twelve paired NPZ/event archives. On every post-onset issue it checks the selected leaf against the original forecast, verifies the emitted aggregate masses, reproduces the archived expected joint loss, and checks the loss decomposition against the true joint law. It prices all ten tree-valued policies, including the root and immediate controls. The last two output risk fields give the same-topology population decomposition. Run `.venv/bin/python -B research/growth_coordination_20261120/round_20/theory/check_served.py` from the workspace root. [Runnable audit](check_served.py) · [Runtime receipt](../prototype/results/runtime.json)
