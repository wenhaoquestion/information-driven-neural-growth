# How much of the grown forecast’s gain reaches the protected forecast?

Use the actual marginal q issued by the neutral bank and g issued by its learner at the same hour. These paths can change with delayed feedback. Round 26 holds both learning trajectories fixed while changing issuance. Write fₚ(y)=pʸ(1−p)¹⁻ʸ, pᵤ=(1−u)q+ug, and l=log(fɡ(y)/fᵩ(y)), the raw gain against the bank. All comparisons below use the original probability of the *same* outcome. [Round 26 registration](../BRIEF.md)

## Retained movement and gain are different quantities

For a single realized label the protected gain over the bank is exactly
$$
h(u,l)=\log(1-u+u e^l)=u l + J(u,l).
$$
Here J≥0 by concavity of log. For 0<u<1 set v=u exp(l)/(1−u+u exp(l)). Substituting in the two-term Bernoulli relative entropy gives J=D(Ber(u)∥Ber(v)). It vanishes exactly at l=0 or the endpoints u=0,1. This is a decomposition of the issued log score on that row. No independence, calibration or true outcome law is required. It holds in expectation by averaging both possible labels with the true conditional probabilities. For a single common u over a cohort it implies total protected gain ≥u times the total raw gain. In exact arithmetic, the uniform transform therefore retains at least 1/21 of a positive raw gain on any fixed or outcome-selected set. In binary64 an ideal movement can disappear. For example, set q=1−4·2⁻⁵³ and g=1−2·2⁻⁵³. Uniform rounds back to q while the strictly positive raw gain on outcome 1 remains. For recorded outputs the identity uses the effective weight; the controlled checker separately measures agreement with the nominal inequality to its stated tolerance. This guarantee does not carry a variable coefficient uᵢ outside the sum. A common weight that varies *between* issues has the same complication over the full deployment. [Earlier work on delay and history-dependent expert weights](../../round_18/theory/MIXTURE.md)

On a set E of hours of genuine disagreement between q and g, write bars for unweighted means on that set, and use population covariance with denominator |E|. The realized primary gain of casewise over uniform is
$$
(\bar u-a)\sum_{i\in E}l_i
+ |E|\operatorname{Cov}_E(u_i,l_i)
+ \sum_{i\in E}[J(u_i,l_i)-J(a,l_i)] .
$$
This is just Σ(uᵢ−a)lᵢ plus the difference of the two concavity terms. It separates mean exposure, the dependence of exposure on the raw advantage, and the curvature of the log score. Rows where q=g have zero effect and can be counted separately. If E is empty all three terms are defined as zero; an average weight or gain ratio on E has no denominator. When the raw gain is zero or near zero, report gains in nats directly. Dividing by it can give an undefined or unstable percentage.

A four-row example shows why more retained movement need not improve the score even when the raw forecast wins overall. Set q=(.5,.25,.25,.25), use the native logit offsets (+1.5,+.125,+.125,+.125), and observe outcomes (1,0,0,0). The raw forecast gains **.393499 nats** over the bank. The uniform mixture gains **.025191**, whereas casewise loses **.051715**. It heavily clips the large useful correction and accepts the three small adverse corrections in full. All labels have positive probability under interior Bernoulli laws. Repetition scales the differences. Conversely if g is the true conditional A law, moving further toward g improves expected log loss on each row of strict movement because dR(p)/dp=(p−g)/[p(1−p)]. If q is the true law the preference reverses. Neither condition is assumed of an actual fitted growing predictor. [Decision counterexamples](DECISIONS.md)

## A sharp exact-arithmetic envelope for the registered primary itself

Orient one row so g>q predicts the favorable label 1, complementing both probabilities and the label if necessary. Set s=(g−q)/(1−q). Uniform raises q to q+(1−q)as, while casewise raises it to q+(1−q)min(s,a). On an adverse label the cost of casewise over uniform is
$$
C(s)=\log\frac{1-as}{1-\min(s,a)}.
$$
For s≤a the ratio increases (its derivative is (1−a)/(1−s)²). For s≥a it decreases. Its unique maximum occurs at s=a and equals **log(1+a)**, strictly smaller than the per-hour bank allowance. It is attained by taking any interior q, choosing g=q+(1−q)a and observing the adverse label. On a favorable label casewise can only help. Since its movement is at most the whole candidate change and the uniform weight is a, its probability of the favorable label is at most 1/a times the uniform probability. The ratio approaches 1/a when q tends to zero and s=a. Thus for any one row, in exact arithmetic,
$$
-\log(1+a)\le L_{\rm uniform}-L_{\rm casewise}<\log(1/a).
$$
The upper endpoint is a supremum for interior probabilities, the lower is an attained minimum. With a=1/21 these are −.0465200 and +3.0445224 nats. For a known issue the sharper attainable interval sums the actual favorable and adverse log ratios, holding known labels fixed. This joint completion of a *paired* score accounts for a missing label once. The global constants do not imply the sign of the primary. [Sharp subset and realized-loss bounds](ENVELOPES.md)

### A sharper exact-arithmetic upper limit for the growth grid

The native candidate adds a logit offset of at most D=1.5 in absolute value. After orienting toward its move, g/q=exp(d)/[1+q(exp(d)−1)]<exp(D). The ratio of favorable-label probabilities for casewise over uniform is at most g/[(1−a)q+a g], increasing in g/q. Its sharp supremum given interior q and |d|≤D is therefore exp(D)/[1+a(exp(D)−1)]. Choose d=D and q→0. Then s→0, casewise can issue g, and the ratio approaches that upper limit. The supremum given the native offset range and an otherwise unrestricted interior bank is therefore **1.346597 nats**, rounded, for the actual offset grid. The adverse lower endpoint −log(1+a) is still attainable by choosing q=a/[(1−a)(exp(D)−1)], d=D and the unfavorable outcome. The uniform transform's worst excess over q has supremum −log[1−a(1−exp(−D))]=.0376954 nats, since s≤1−exp(−D). The controlled bank additionally lies in [b,1−b] for b=σ(−1.5). For fixed d>0 the favorable ratio decreases as the oriented q increases. Below the clipping threshold this follows from decreasing g/q. Above it the ratio is (1+aw)/(1+aws), with w=(1−q)/q decreasing, s increasing, and the ratio increasing in w at fixed s and decreasing in s at fixed w. Evaluating the five positive grid offsets at b gives the largest log ratio **.182980 nats** at d=.25. This is sharp over the closed bank hull and native grid. A realized online bank need not reach the hull edge. The uniform harm ceiling similarly tightens to .0358753 nats on this design. [Numerical sharpness checks](check_exposure.py)

### What the serialized primary can guarantee

The narrower primary interval uses *exact* interpolation for both policies. In the emitted binary64 scheme the casewise endpoint is the furthest representable feasible point between q and g, and the emitted uniform is feasible on that same segment. Thus its unfavorable-label loss is at least the bank's and at most the casewise loss. Casewise can lose at most **e** relative to uniform on that label. The wider bound is attained: set U=2⁻⁵³, q=1−21U and use an on-grid +.125 correction, which issues g=1−19U. Uniform rounds to q and casewise to 1−20U, so outcome 0 gives primary gain log(20/21)=−e. This respects the certified bank allowance while exceeding the magnitude of the ideal primary lower endpoint. On the favorable side, let q be the smallest positive binary64 subnormal, g=4q as issued at +1.5, and observe outcome 1. Uniform emits q and casewise emits g, allowing a gain of log 4 above the ideal offset-specific supremum. Neither boundary fixture lies in the controlled bank range. The archive check prices the recorded binary outcome costs and independently checks agreement with the sharper formulas on the actual controlled issues.

## Partitioning exposure without changing the learner

For each original controlled seed the archive check prices all held rows, known-law risk on those rows and native score totals. It groups actual protection work by the original issue and uses the supplied probabilities for empirical scoring. It reconciles the covariance and concavity identity with (i) primary gain and (ii) each arm’s acquired fraction of raw gain. In floating-point arithmetic an inward-adjusted protected probability need not have movement exactly equal to the nominal coefficient. The identity is applied to its effective movement when q and g differ. A final directly priced normalizer check detects numerical disagreement. Scheduling decisions, raw hit rates and any held score from an unmeasured hour have separate denominators.

## When giving risk to a subset changes the common weight

Let M be maximum severity and m the mean of the K largest severities. If M=0 both common weights are one. Otherwise set ρ=m/M. For c(x)=−log(1−x), convexity gives
$$
c(um) \le K^{-1}\sum_{j\le K} c(us_{(j)})
\le \rho c(uM).
$$
The left bound follows from averaging; the right uses c(us)≤(s/M)c(uM) on the interval [0,M]. Inverting them brackets the largest feasible common weight in exact arithmetic:
$$
\min(1,(1-e^{-e/\rho})/M)\le u_K \le \min(1,(1-e^{-e})/m).
$$
The left price bound is attained when all top K severities agree. The right price bound is attained for a top-K list with support at 0 and M. The bracket only needs maximum and top-K mean. When the hourly common constraint already permits full growth, both weights are one. Otherwise its worst-row price is exactly e. Its K-row average is then exactly e if and only if all top K severities equal M. With fewer than K rows at maximum, the subset weight is strictly larger by continuity. When moving rows are sparse, this can substantially change both exposure and permitted single-hour harm. Actual emitted binary64 prices and near ties have their own numerical tolerance. [Binary64 and exact size checks](ENVELOPES.md)


For a sharp bracket given *only* K, M and m, retain the fact that at least one of the top K values equals M. For K>1 and T=Km, the least possible top-K total is c(uM)+(K−1)c(u(T−M)/(K−1)), achieved by making all the other entries equal. The largest is j c(uM)+c(uv), where j=⌊T/M⌋ and v=T−jM. To see the latter, shift mass from a smaller intermediate entry to a larger one until one reaches 0 or M. Convexity makes the summed price weakly increase at each shift. Each extremal list can be padded with zeros beyond K. Inverting these two increasing price curves at Ke, capping at one, gives the exact information-based bracket on u_K. K=1 reduces to the hourly root. The checker exercises these extrema on all 624 nonzero four-row fixtures.

## How much gain reached the issued controlled forecasts?

The delayed band used the same 24 prior learning trajectories and 73,853 held rows for every transform. Raw growth saved **246.085 nats per seed** over the neutral bank. Uniform, common hourly, common subset and casewise saved **21.594**, **34.182**, **34.191** and **45.468**, respectively. Casewise retained **18.48%** of the raw observed gain. The earlier guarded tree on the same hours saved 310.053 nats over bank and the informed immediate band saved 230.582. Protection constrained a correction that had already entered service; it did not discover any additional branches. [Original prices and per-seed results](path_results.json)

| Delayed band, nats per seed | Additional mean exposure | Covariance with raw advantage | Difference in log-score curvature | Uniform minus casewise |
|---|---:|---:|---:|---:|
| Observed labels | 14.885 | .953 | 8.035 | **23.874** |
| Generating rates, same held hours | 15.023 | .787 | 8.039 | **23.849** |

These are means of within-seed decompositions on nonneutral held rows. The native correction moved on 58,031 held hours. Of those, casewise retained the full correction on 269. Thus the additional 23.874 nats comprise more than the average movement times the raw advantage. On the stationary control the same terms were −.511, +.206 and +.165, yielding −.139 observed nats per seed. The forecast was neutral on most held rows there. [Executable decomposition](check_paths.py)

With K=6 the subset arm had a larger common coefficient than hourly by more than 10⁻¹² on 3,581 of the 4,608 delayed band issues. Its largest individual attainable excess was .078897 nats, above e=.048790. Every held issue had at least six readings and its actual same-set adverse excess respected n·e. Across all seeds the exact attainable excess on those 73,853 rows summed to 2,233.662 nats. Their realized excess was **−820.581**. Despite the extra exposure, the paired known-law improvement from subset over hourly was **−.003881 nats per seed** [−.011557,.003796]. Twenty-three seeds had a positive increment and seed 92500 had −.093960. The +.009077 observed increment and the worst-case envelope answer separate questions. [All windows, signed outcomes, known-law risks and costs used](path_results.json)
