# Independent alternative investigation: structural action horizon

This investigation began from the original question rather than a preferred entropy or splitting mechanism. Both Phase III instruction files and the actual Phase II manuscript Sections 7–8 were read. The most consequential inherited finding is the disappearance of the designed split advantage under longer training, together with the absence of a reliable information-selector advantage at ordinary starts. This motivates examining the *decision problem*, rather than selecting another scalar information estimator.

## Recommendation and novelty boundary

The appropriate object is the achievable change in predictive risk under an explicit action and training budget. Repeated residual fitting and no-grow decisions are already present in AdaNet. Projecting a functional residual onto realizable neural directions is already explicit in Growing Tiny Networks. Details and inspected source locations appear in `independent_prior_art.md`. Neither repeated addition, residual correlation, nor a complexity penalty should be presented as a new general mechanism.

A potentially consequential distinction for the main study is between **declining the available proposal** and **establishing that more structure is unnecessary**. The latter requires an assumption connecting the current proposal family to useful multi-step changes. More reliable estimation alone cannot provide that assumption. The small investigation below gives a quantitative example with convex refitting, complete observations, and an exactly calculable population risk. It does not establish a new general impossibility theorem: its mathematics is a specialization of existing weak-submodularity theory. It is a deliberately constructed auxiliary diagnostic, not a substitute for the main ordinary-neural-training experiments.

## An exact information/decoding decomposition

For binary labels, let a current representation be H, a candidate additional observation Z, a predictor q(H), and a fitted candidate q'(H,Z), with probabilities strictly between zero and one. Define the two decoder approximation errors

\[
A=E\,D_{KL}(P(Y\mid H)\Vert q(H)),\quad
A'=E\,D_{KL}(P(Y\mid H,Z)\Vert q'(H,Z)).
\]

Direct substitution in the conditional cross-entropy identity gives

\[
R(q)-R(q')=I(Y;Z\mid H)+A-A'.
\]

Proof: conditioning the logarithmic loss first on H gives `R(q)=H(Y|H)+A`; conditioning the other predictor on (H,Z) gives `R(q')=H(Y|H,Z)+A'`. Subtraction and the entropy definition of CMI yield the result. No parametric realizability or successful optimization is implicit in the identity.

Consequently CMI equals realized benefit only if both decoders are Bayes-optimal. Even an upper bound by CMI requires the old decoder to be Bayes-optimal; otherwise continued fitting can improve an imperfect old decoder without any added information. When old parameters change, the experiment must compare against equally trained continuation. When representations are not nested, summing conditional informations from different checkpoints need not equal one information increase. These are standard log-loss facts, rederived here as interpretation checks, not new proofs claimed for Phase III.

## Complete proof of the complementarity diagnostic

Let U,V,E be independent standard normal variables, let Y=V+sigma E, sigma>0, and offer two fixed observable features `h_+=U+epsilon V` and `h_-=U-epsilon V`, where `0<epsilon<1`. The action adds selected features to an affine least-squares decoder and exactly refits its coefficients. The initial intercept-only population optimum is zero. All covariances and all action outcomes may be known; no information restriction is needed.

Write F(S) for reduction in population mean squared error relative to the initial predictor after fitting feature subset S. Then

\[
F(\{+\})=F(\{-\})=\frac{\epsilon^2}{1+\epsilon^2},\qquad
F(\{+,-\})=1.
\]

Indeed, E[Y h_+]=epsilon, E[Y h_-]=-epsilon, and E[h_+^2]=E[h_-^2]=1+epsilon^2. Minimizing the quadratic `E[(Y-bh)^2]` gives `b=E[Yh]/E[h^2]` and improvement `E[Yh]^2/E[h^2]`. For the pair, `(h_+-h_-)/(2epsilon)=V`; this predictor has risk sigma squared, which is the Bayes risk because the independent noise cannot be predicted. The initial risk is `1+sigma squared`, proving the pair gain.

Suppose each added feature is charged lambda, where

\[
\frac{\epsilon^2}{1+\epsilon^2}<\lambda<\frac12.
\]

Any rule permitting only one addition at a time and requiring each accepted action to decrease `risk + lambda * width` rejects both features at the empty model, irrespective of repeated opportunities. Yet the two-feature action decreases that objective by `1-2lambda>0`. Thus local no-grow is not global structural optimality, even with exact estimation and exact training. This is a cost-threshold result. It does **not** claim that an exact zero-threshold risk gate must reject the positive singleton gain.

The correlation matrix of the standardized pair has off-diagonal `(1-epsilon squared)/(1+epsilon squared)`, hence smallest eigenvalue `2epsilon squared/(1+epsilon squared)`. The ratio of the sum of singleton gains to joint gain equals that eigenvalue. This makes the connection to Das–Kempe's submodularity ratio exact in this two-feature case. In general, a positive lower bound gamma on that ratio implies that if every singleton marginal is at most tau, a block of at most k missing features has gain at most `k*tau/gamma`: sum the singleton bounds and use the definition. Without such a bound the implication degenerates. This corollary is immediate from the established definition, not a new approximation guarantee.

Information itself has the same complementarity here. Joint Gaussianity gives

\[
I(Y;h_\pm)=-\tfrac12\log\!\left(1-
\frac{\epsilon^2}{(1+\epsilon^2)(1+\sigma^2)}\right),\qquad
I(Y;h_+,h_-)=\tfrac12\log(1+1/\sigma^2).
\]

These follow from the Gaussian conditional variance formula; the pair is an invertible linear transform of (U,V). The marginals vanish with epsilon while joint information stays fixed. This is not special to a lossy information estimator.

**Non-free resources.** The pair decoder requires coefficients `(+1/(2epsilon),-1/(2epsilon))`, so outgoing L1 norm is `1/epsilon` and squared L2 norm is `1/(2epsilon squared)`. Large cancellation is a resource and conditioning cost. The regression calculation does not hide it as free fixed capacity. The experiment logs coefficient norms. Under a squared-coefficient regularizer rho, the optimized pair reduction in `MSE + rho ||b||^2` is `2epsilon squared/(2epsilon squared+rho)`, which vanishes at fixed rho as epsilon tends to zero. To derive this, write the antisymmetric coefficients as (a,-a), minimize `(1-2epsilon a)^2 + 2rho a^2`, and substitute `a=epsilon/(2epsilon squared+rho)`. The unregularized limiting example cannot justify a uniform fixed-norm practical benefit.

## Executed finite-sample diagnostic

`code/complementarity_diagnostic.py` runs 256 configurations: 32 paired seeds (93000–93031), epsilon in {0.1,0.25}, signal or null response, and action size at most one or two features. Twelve offered features comprise four independent complementary pairs and four independent nuisances. Signal targets combine the four V components with coefficients (1,.8,.6,.4); independent observation-noise standard deviation is .5. Every run has 1,024 training labels and ten opportunities, each with 512 fresh validation labels. Both policies receive the same samples. All offered actions are fitted on the same persistent training set by least squares, then the maximal positive validation improvement after a .03 charge per added feature is selected. All older selected coefficients and the intercept are refitted.

The gate is explicitly **heuristic**, because it maximizes uncorrected empirical scores over candidates and squared Gaussian losses are unbounded. It is not covered by a bounded-loss gate theorem. Population risk is evaluated exactly from the saved fitted linear map, solely for reporting. The method does not receive latent V values, candidate pairing identifiers, population covariances, or evaluation risk. Pair enumeration pays to try all remaining pairs plus singletons. This is trainable readout/feature-set adaptation with frozen features, not training hidden neural parameters.

At epsilon .1, signal singleton and pair policies finish at mean MSE 1.691573 and .251966, with mean widths 1.8125 and 8. At epsilon .25 the respective MSEs are .440511 and .251966, with widths 5.90625 and 8. Bayes MSE is .25. Both policies remain width zero on all 64 null runs. These are exploratory, deliberately favorable-to-complementarity examples, not evidence of general pair superiority.

Pair fitting costs materially more. For epsilon .1 signal, mean candidate/readout fits are 251 versus 111.09375, and the documented `n*(width+1)^2` least-squares proxy is 12,229,632 versus 1,059,424. On null data it uses 781 versus 121 fits, all rejected. These proxies omit constants, feature generation, factorization choices, and validation scoring. Local measured wall times are saved per run, but they are not a hardware-efficiency claim.

An informative discrepancy is that the exact-population singleton cost gate would reject every first step at epsilon .1, yet the empirical policy grows in 27/32 signal runs. Sampling fluctuations sometimes allow a first step whose true cost-adjusted gain is too small, and a later complementary step then helps substantially. This does not certify the empirical rule or recommend false acceptance. It exposes the tension between per-event certification and an action family that excludes useful bundles. Permitting broader actions is one response, but its trial, fitting, coefficient, and data costs must be counted.

## Artifacts and resumption

- `results/complementarity_runs.json`: all fitted final coefficients, supports, ten-event histories, risk, width, norms, and resource records.
- `results/complementarity_candidates.jsonl`: every proposed singleton/pair, score, and evaluator-only risk (about 17 MB).
- `results/complementarity_summary.json`, `complementarity_paired.json`, `complementarity_analytic_checks.json`: generated summaries and exact-formula numerical checks.
- `figures/complementarity_diagnostic.png`: measured repeated-risk and capacity histories, alongside a separately labelled analytic one-component panel.
- `code/plot_complementarity.py`: regenerates the figure and checks. Bands/intervals are descriptive paired or pointwise 95% Student-t summaries over the 32 runs, without a simultaneous claim.

Executed commands: the initial `python3` attempt failed because system Python lacks NumPy; the completed run used `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python phase3/code/complementarity_diagnostic.py`. Figure regeneration used `MPLCONFIGDIR=phase3/tmp/matplotlib .venv/bin/python phase3/code/plot_complementarity.py`. Earlier phases were not modified. Next useful work, if this boundary is pursued, is to test small multi-unit proposals generated and trained without the deliberately provided complementary dictionary; neither discovery nor resulting benefits are established here.
