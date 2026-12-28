# When does a second input earn its keep?

[Issue #28](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/28) · Writer `synthetic` · Independent checker `review` · Base `d22f1a9b331c6758cfc2ac85e2a341c91a8c0d06`

## Claim to challenge

A linear predictor can add a second simultaneous input and refit both coefficients. With orthogonal predictors this is the second step of forward regression. Under a coarse observation clock, the two signals may both be useful for the next prediction. A tempting purchase rule multiplies that initial reduction in squared error by the deployment length. **Hypothesis under test:** if that calculation covers the full bill, a permanent second input strictly beats an adaptive single read even as service feedback arrives faster. This extrapolation is ours. Standard regression guarantees concern fit at a given distribution.

A zero or negative expected saving against the single read in that regime defeats strict superiority. Test whether a fixed network that can decline an extra read removes any apparent advantage. Keep the installed intervention unchanged across release clocks. This is a new finite synthetic process. No previous panels, original study results, auxiliary tasks, observations or fitted models enter it.

## Order and information

1. A deployment has one fixed hidden world W. The assessor draws I with probability π and S otherwise. Both policies and controls know the model family, π, signal strength ρ, horizon T, prices and release clock. They never see W. Initially π = 1/2.
2. A physical tick acts on two signs, each initially independent and uniform in {−1,+1}. I copies both coordinates and S swaps them. After that operation multiply each by an independent sign of mean ρ, fresh each tick. The training log contains the initial pair and 64 successive pairs at **two-tick** intervals. No intermediate observations. Verify equality of the two squared transition matrices and test the one-tick matrices as a control. If the coarse laws differ, stop and report the discrepancy.
3. Choose the architecture once after this log and before any service request. Price both actions on the same deployment. Each service request starts from fresh independent uniform signs X and Z. The target Y is the first sign after **one tick** in the same W. These are independent restarts conditional on W. The shift is in the observable time scale.
4. At the start of each batch, only complete earlier batches are released. Choose the read set without viewing either current sign, read those signs and predict in [−1,1]. The external logger releases every triple (X,Z,Y) to every arm only after all predictions in that batch, including a final partial batch. No early correctness signal or observation of a skipped sign. Logging and the data-generating law are independent of the actions. Update for the next batch only.
5. Pair the entire deployment, including W, log, starts, flips and release times. No missing requests, exclusions or tuning. Integrate the finite law exactly, with no Monte Carlo sample, seeds, sampling error bars or held empirical outcomes. Seal the complete mapping from reachable released-history summaries to read sets and linear coefficients, with a versioned digest and source hashes, **before** applying world probabilities and scoring. Commit and push the seal. The scorer must reproduce it or stop.

## Fixed policies and budget

Let p be the posterior probability of I based on released information. Start at π after verifying the coarse law. For each released triple with X ≠ Z, add 1 to d if Y = X and subtract 1 otherwise. Ignore agreements. Start d at zero. Posterior odds are prior odds times ((1+ρ)/(1−ρ))^d. At ρ = 1 the first disagreement identifies the world, and only consistent histories have positive mass. At ρ = 0 retain the prior.

| Policy | Current information and predictor | Incremental bill |
|---|---|---|
| One | Fixed one-port multiplexer. Select X when p ≥ 1/2, else Z. Multiply that sign by ρ max(p,1−p). | 0 |
| Add | Install a second simultaneous input once and read both on every request, even at zero coefficient. Predict ρ[pX + (1−p)Z]. | F + cT |
| Skip | Prewired two-port control. Read both and use Add's prediction only if ρ² min(p,1−p)² > c. Otherwise use One. | c per second read |
| Skip with fee | Same decisions as Skip, charging the same initial capacity fee as Add. | F plus Skip's bill |

Each arm gets one current read per request, the same released triples and free routing between existing sources. Charge only additional reads and the stated capacity fee. Record total reads, release updates used for future requests, actual installs and fees separately. All arithmetic, storage, routing and shared logging are unpriced. No hardware interpretation. There are at most two reads per request and one installation. Use F = 1/2 and c = 1/32 in squared-error units. Score the sum of squared errors plus charges over **all T = 64** requests. Report absolute expected errors, bills and One minus Add, so positive favors adding. Also price Skip against Add with and without the capacity fee. All decisions use exact comparisons. Ties keep the cheaper structure or fewer reads.

## Planned contrasts and checks

- Primary ρ = 3/4, π = 1/2. Compare release after every request (b = 1) with release after all requests (b = 64). Report both conditional worlds and the prior average. Evaluate the first-request extrapolation against both.
- For ρ in {0, 1/2, 3/4, 1} and π = 1/2, check **all integer b from 1 to 64**. Report sign ranges without assuming monotonicity, including any ties, adjacent scores at crossings and the break-even installation fee at each b. The null and deterministic extremes test the limits of learning.
- Distinguish source ambiguity from purchase ambiguity. At ρ = 3/4 and b = 64 also compare two population laws with π = 5/8 and 7/8. Give each law its own optimal policies for computing the target values. For the identification question withhold π and observe only the coarse log. Require equal observable distributions and different strict optimal purchases for a claim about nonidentifiability of the purchase between One and Add. Separately test which one-port source an informed predictor would choose under I and S. Do not infer ambiguity of the Bayes action when π is supplied.
- Score each arm directly on the same triples using the sealed decisions. Check mass conservation, input access, partial batches, policy ties and every average against a second calculation of the paired benefit. Check tiny deployments by exhaustive enumeration of raw triples. Derive or reject a finite upper bound on the total gross benefit as T grows for fixed b and ρ > 0. Retain all failed checks and limitations.

## Public starting points

- Das and Kempe, [Submodular meets Spectral](https://icml.cc/2011/papers/542_icmlpaper.pdf#page=4), Definition 3.1 and Theorem 3.2. Forward regression adds the variable giving the best fit. We stress the value of keeping that input while the learner updates.
- Higham and Lin, [On pth roots of stochastic matrices](https://www.maths.manchester.ac.uk/~higham/papers/hili11.pdf#page=10), Fact 4.8, pp. 457–458. Hyttinen et al., [Causal Discovery from Subsampled Time Series Data](https://proceedings.mlr.press/v52/hyttinen16.pdf#page=3), Eqs. (1)–(2), Task 1. Both motivate the coarse-clock check. We require equality of path laws.
- Trapeznikov, Saligrama and Castañón, [Multi-Stage Classifier Design](https://proceedings.mlr.press/v25/trapeznikov12/trapeznikov12.pdf#page=6), §2.1, Eqs. (4)–(8). The option to decline a costly measurement is an established control.
- Zhao et al., [Efficient Methods for Non-stationary Online Learning](https://www.jmlr.org/papers/volume26/23-1188/23-1188.pdf#page=18), Assumptions 1–3 and Theorem 5. Compare their feedback and projection costs with this observation constraint.
- Nielsen, [Generalized Bhattacharyya and Chernoff upper bounds on Bayes error](https://arxiv.org/pdf/1401.4788#page=9), Eqs. (55)–(57). Use the geometric mean bound as background for the lifetime calculation.
