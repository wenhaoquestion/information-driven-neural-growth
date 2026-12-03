# What waiting buys against an immediately fitted pair

Both learners have room for four offsets. The immediate pair searches again from every feature at every opening and serves its new fit on the same issue. Direct growth searches from its current topology, validates a single proposed edit, retains the incumbent through pending feedback and then keeps any installed feature set. On the same input the shared bank can move between issues under either policy. A win over the bare bank therefore answers a different question from whether prospective admission pays for its delay or reduces error from fitting short histories. [Registered comparisons](../BRIEF.md) · [Finite adverse paths](ORDER.md)

## The empirical and generating-law gains have an exact relationship

Fix a controlled stratum. Condition on the covariates, prescribed masks, warm labels and the complete stream of learning-visible labels. This fixes every model forecast without revealing an A label withheld throughout scoring. Under the registered independent-uniform model the remaining individual held labels are Bernoulli with their stated rates, conditionally independent across rows and seeds. The computation uses the usual stochastic interpretation of the seeded simulation. Conditioning on the entire pseudorandom state or the stored hidden uniforms would fix the labels too. The balance constraint on X and Z causes no problem once the design is conditioned on. This conditioning would fail if fitting, masks, future covariates or other released measurements leaked information about an earlier hidden outcome.

For a comparator C and direct policy D, write η for an actually issued logit and δᵢ=ηᴰᵢ−ηᶜᵢ. Using ℓ(y,η)=log(1+exp η)−yη gives, exactly for every realized label,

$$
G_Y-G_r=\sum_i(Y_i-r_i)\delta_i,
\qquad
\operatorname{Var}(G_Y-G_r\mid\text{learning tape and design})
=\sum_i r_i(1-r_i)\delta_i^2.
$$

Here G is comparator loss minus direct loss. Gᵣ uses the same original probabilities and actual held rows, replacing each hidden bit by its generating rate. For residual-vs-residual comparisons the common bank cancels in δ, leaving the difference between the two applied offsets. The conditional variance is zero exactly when forecasts coincide everywhere with interior r. Equal aggregate expected risks can have appreciable label noise when the individual probabilities differ. This calculation requires independence of the hidden labels conditional on the tape for its variance formula. The loss identity itself requires no independence.

A finite conditional interval for the mean across 24 seeds has half-width √[log(40) Σᵢδᵢ²/2]/24 centered at the observed gain. To see this, the log moment generating function for a centered Bernoulli term (Yᵢ−rᵢ)δᵢ has value and derivative zero at zero and second derivative δᵢ²pₜ(1−pₜ)≤δᵢ²/4 under exponential tilting. Sum the quadratic bounds for independent rows and apply the exponential Markov inequality to both tails. This interval concerns only auxiliary variation of the permanently masked labels on these tapes. Between-seed variability additionally reflects different learning histories, covariates and nominations. The registered intervals use the ordinary paired seed standard error. No conditional-label interval of this form is justified by the historical meter data here.

## Which part of the immediate comparison can the served partition explain?

For each actual issue and served partition P, choose the grid offset in each leaf which minimizes Bernoulli loss with r on that issue's **actual** selected design. Call the resulting total K(P). The empty leaf contributes zero. For policy C define E(C)=R(C)−K(Pᶜ)≥0, using the same held rows and actual common b. Then the expected gain of the direct policy D over the immediate C is

$$
R(C)-R(D)=K(P^C)-K(P^D)+E(C)-E(D).
$$

The first term prices the two committed partitions on the same evolving bank. The second prices how each deployed set of offsets falls short of its own per-issue conditional minimum. E(C) combines fitting noise, grid choice relative to that issue's optimum, recent distribution changes and use of stale coefficients. For a single fixed topology at a single issue grid approximation to an unrestricted real-valued fit is common to the two paths. K is an assessor-side diagnostic with oracle access to the rates and current case mix. It measures neither the cost of guessing the correct feature pair nor the gain from a different deployed selection rule. After a shift, a method can for example discover the right pair sooner and still lose overall from excessively variable offsets. The same identity prices all 64 intended hours; on learning-visible hours it remains an algebraic known-law comparison, without the full-tape hidden-label variance interpretation.

The checker reconstructs grid losses for each original served state, confirms every forecast's known-law loss against the issued probabilities, checks each seed against the scored archive and counts the designated pair {0,1} only when actually in service. On the main and stationary controls this pair labels coordinates and does not denote a true interaction. Across all reported policies, laws and windows it also verifies the conditional label-noise identity from original probabilities and held labels. The lead's separate registered test concerns staged versus direct. [Checker](check_service.py) · [Lead's staged comparison protocol](../checks/topology_regret_protocol.md)

## The immediate policy found the designated features sooner and still lost

All figures below are nats per seed on the original withheld rows, with positive gain favoring direct growth. The last two columns add to the known-law gain. Absolute issues start at zero. The windows [24,56), [56,72) and [72,216) partition the full 192 scored issues.

| Clock and window, interaction law | Observed fixed pair minus direct | Known-law gain | Immediate partition minimum minus direct minimum | Immediate offset excess minus direct excess |
|---|---:|---:|---:|---:|
| Delayed, full | 24.613 | 24.295 | −11.166 | 35.462 |
| Delayed, stable | 14.466 | 13.620 | −.043 | 13.663 |
| Delayed, first 16 changed issues | −7.439 | −5.675 | −11.124 | 5.448 |
| Delayed, remaining 144 | 17.585 | 16.350 | 0 | 16.350 |
| Prompt, full | 2.196 | 3.787 | −25.558 | 29.346 |
| Prompt, all 160 changed issues | −11.094 | −9.787 | −25.494 | 15.706 |

By absolute issue 72, all 24 delayed direct paths and all 24 immediate paths served XZ. They retained those axes for all remaining 144 issues, yielding identical partition minima there. Direct saved **16.350 expected nats** over that interval entirely through the offsets actually in service. During the first 16 changed issues the immediate path served XZ for 10.5 panels per seed, compared with 5.5 for direct. The early advantage is consistent with bypassing the wait, while the complete 24.613-nat comparison also includes repeated fitting, nomination and permanent topology. With prompt feedback, only 22 direct paths ever served XZ after the change, versus all 24 immediate paths. Direct's full-window margin narrowed and its post-change comparison reversed. [Detailed held and all-hour decomposition](service_results.json)

On the delayed interaction primary, replacing the hidden labels by their conditional rates changed staged-minus-direct from 84.815 to 87.411. The observed minus expected difference of −2.596 nats has conditional standard deviation **2.378** for the mean across these 24 frozen tapes. The corresponding conditional 95% Hoeffding half-width is 7.834. For immediate-minus-direct the difference was +.318 with conditional SD 2.167 and half-width 6.579. The ordinary across-seed intervals are [61.353,108.278] for staged-minus-direct and [20.032,29.193] for immediate-minus-direct. The large difference in widths reflects the variability across entire learned paths. The checker summed the hourwise logit identity and reconciled every seed and window with the issued score totals for every comparator on all four controlled strata. [Paired seed and field scores](prediction_results.json)
