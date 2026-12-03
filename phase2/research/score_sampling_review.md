# Independent finite-score sampling review

Reviewed `phase2/code/score_sampling.py`, the raw `score_sampling.json`, the relevant text and captions in `phase2/manuscript/main.tex`, and the plotting code. **No blocking implementation or mathematical defect found.** This is a bounded review of the score experiment, not a review of the entire manuscript.

## Sampling law and observation budget

Let the first signed coordinate be `Z1=orientation*X1`, leaving all other coordinates unchanged. This is a bijection of the uniform hypercube. With J the number of positive Z coordinates, `J~Binomial(d,1/2)`, `V=(2J-d)/sqrt(d)`, and the original parity equals `orientation*(-1)^(d-J)`. Thus the script's seven groups preserve both the neuron feature and the target posterior exactly. The flattened two-label ordering agrees with the repeated feature values and tiled `[0,1]` labels. Multinomial counts therefore have precisely the same joint sufficient-statistic distribution as n ordinary iid input-label observations.

Raw and supplied-parity scores use the same counts within each repetition. The sampler uses the known posterior to generate observations, but neither sample mean uses posterior probabilities or eta. The population means/variances serve only as diagnostic references and normal-approximation curves. No neural optimization is performed in this experiment.

The comparator is privileged: it receives the true parity feature. The raw experiment also starts with the theorem's fixed activation direction; it does not discover an unknown interaction support. Current text correctly frames this as estimation of a specified score rather than a complete autonomous controller.

## Independent checks actually executed

Command: `.venv/bin/python phase2/research/score_sampling_checks.py`.

Raw check outputs: `phase2/research/score_sampling_checks.json`. The checker enumerates all 64 hypercube vertices at 100 decimal digits, obtains derivatives through the independent integer-polynomial recurrence, and recomputes the raw score mean and variance. The maximum relative difference from the script's binary64 mean is 2.71e-11 (t=0.1); variance differences are at most 2.00e-15. These differences are immaterial to the stated results. Every saved count matches its full raw score array, and all 20 arrays have exactly 1,000 repetitions.

The manuscript's 507/1,000 nonpositive scores at t=0.1 and n=1,048,576, and 18/1,000 at t=0.4 and the same n, match the saved arrays. The sample proxies are respectively 1.3844134148e10 and 249279.3197. All supplied-parity error counts are zero; the plotted Wilson reference band correctly remains nonzero. Wilson error bars and the normal-reference computation match their captions. The normal curves are approximations, not confidence guarantees; this is disclosed.

The score proposition uses `Var((Y-.5)H)=E H^2/4-m^2` because `(Y-.5)^2=1/4`. The script uses that exact expression. Its variance-over-mean-squared proxy is therefore consistent with the proposition's asymptotic `t^(-2d+4)` law, while the reported numerical proxies use exact finite-radius moments.

## High-order grid and finite-radius qualification

The independent checker additionally enumerated all 1,024 vertices at d=10 for t=0.3 and t=0.01. Their direct log-loss changes match the grouped code to relative error at most 1.05e-60. At t=0.3 the vanishing-weight path **increases** risk by 3.4627911e-12 nats; at t=0.01 it decreases risk by 6.4558121e-36 nats. The latter normalized coefficient is 0.995354. The plotting code restricts the asymptotic panel to t<=0.02, and its caption explicitly says so. The finite-radius failure is retained in the raw grid; adding it explicitly to the text was recommended to the parent.

The common target-information gap independently evaluates to 0.0457005415253128512 nats, consistent with the manuscript's 0.04570. This fixed information gap and the extremely small split gain are distinct quantities, as stated in the manuscript.
