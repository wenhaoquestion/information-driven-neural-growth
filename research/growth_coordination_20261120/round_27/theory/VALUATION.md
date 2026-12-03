# How much accuracy does the grower's valuation need?

All quantities below condition on one issue, its input forecasts, and the proposed comparison. Write the success logit as z, s(z)=log(1+exp z), and the expected binary log loss at success rate r as s(z)−rz. We assume the bank and grown probabilities are strictly interior. They may coincide. The proofs allow any contemporaneous joint law for the hours.

## A convex feasible set in logits

If growth raises the success probability from q, the adverse outcome is failure and its excess loss is s(z)−s(logit q). If growth lowers the success probability, the adverse excess is s(−z)−s(−logit q). Both are convex over the corresponding allowed segment. The top-K cost is the maximum, over subsets of size K, of the sum of these convex costs. Its sublevel set intersected with the componentwise segment box is compact and convex. The bank belongs to it. Since s is strictly convex at finite logits, the all-intended objective has one minimizing logit vector for any rates r∈[0,1], including deterministic r. This gives uniqueness of served probabilities even when the dual labels, top-K maximizing subset or threshold are ambiguous. It also gives a second derivation of uniqueness for the assessor's oracle.

Let A minimize the all-intended objective under g and M be any feasible competitor. On the whole issue the difference in risks has the exact expansion

    R_g(M)−R_g(A) = Σ KL(Ber(p_A) || Ber(p_M)) + Σ (p_A−g)(z_M−z_A).

To obtain it, add and subtract the tangent to s at each z_A. The segment from A to M lies in the feasible logit set. The one-sided derivative at A is nonnegative by optimality. Thus the KL sum is a lower bound for the exact self-valued advantage. It is strictly positive whenever any probability changes. This compares the two feasible policies. The lead's numerical upper bound on a solver's remaining optimization error answers a different question. For a feasible numerical answer with certified suboptimality δ there can be a negative first-order term; evaluating the exact identity retains it. The simple guaranteed objective comparison is R_g(M)−R_g(A_num)≥−δ.

There is also a check on the first-order term for a numerical answer. Along the logit segment toward M the second derivative is bounded by L=Σ(z_M−z_A)²/4 since s″≤1/4. Let J=Σ(p_A−g)(z_M−z_A). At every fraction t∈(0,1] the feasible path has objective at least R_g(A)−δ, while its Taylor upper bound is R_g(A)+tJ+t²L/2. Thus J≥−min(δ/t+tL/2). For Lδ>0 take t=min(1,√(2δ/L)). If δ=0 let t approach zero. If L=0 the forecasts coincide. This gives a solver-sensitive check on the KL lower bound using the issued coordinates.

## Loss from an erroneous valuation

Let O be the optimum on the same feasible segments under the actual rates r, and κ_i=min(q_i(1−q_i),g_i(1−g_i)). This is a positive lower bound on s'' over each segment, since Bernoulli variance reaches its maximum at p=1/2 and its minimum on a closed interval is at an endpoint. For h=z_O−z_A the variational inequality at A and the second-order integral remainder give

    0 ≤ R_r(A)−R_r(O) ≤ Σ [(r−g)h − κ h²/2]
                       ≤ Σ (r−g)²/(2κ).

Dropping the quadratic first, and using the segment lengths, gives the alternative bound Σ |r−g| |logit(g)−logit(q)|. Taking the smaller bound can help near 0 or 1. Both apply on the original all-intended denominator. An assessor optimum on that denominator can lose on a selected held set. For a feasible numerical answer Aδ whose all-intended proxy suboptimality is at most δ, put S=Σ(r−g)²/κ. Strong convexity and stationarity at the exact A imply Σκ(z_Aδ−z_A)²≤2δ. Subtracting the two true risks at Aδ and A, and using weighted Cauchy–Schwarz on their valuation adjustment, gives an extra cost of at most δ+√(2δS). Hence

    R_r(Aδ)−R_r(O) ≤ (√δ + √(S/2))².

The two terms have distinct evidence requirements. The solver supplies δ from the issued input. S needs information about the actual conditional rates.

For each row define D=z_A−z_M and h=CE(g,p_M)−CE(g,p_A). On any fixed set H the true expected and realized gains obey

    G_r(H) = Σ_H h + Σ_H (r−g)D
    G_Y(H) = G_r(H) + Σ_H (Y−r)D.

These are algebraic identities for every binary completion. Expectation replaces Y by its conditional mean given the issue information and any selection information used to define H. A mask that depends on the hidden outcome may change this mean. Independence of hours is unnecessary for either identity or for the conditional expectation of a sum. Correlation matters for uncertainty estimates. Switching to a held subset changes the self-valued term itself. With issue weights μ and evaluation weights ν, the complete adjustment to G_g(μ) is Σ(ν−μ)h + Σν(r−g)D. An oracle guarantee or proxy ordering cannot be transported to a changed mask merely by retaining the same forecasts.

## What transfers to the joint event and a staffing decision

Lift every issued A marginal with the same bank conditional B given A. On a jointly scored hour the ratio of the two joint probabilities at (A,B) equals their A-marginal ratio at A because the common conditional cancels. This holds pointwise for two protected forecasts or for one versus the bare bank. Taking the expectation under any joint law leaves only its true A marginal in the paired gain. A B-only score instead sums over hidden A. Its probability ratio is a weighted average of the A-marginal ratios (using the comparator's conditional distribution of A given the observed B as weights), so its log gain lies between the two binary gain endpoints. It need not equal either endpoint.

For a fixed set S of staffed hours the largest possible extra loss of a protected rule against the bank is exactly Σ_S cᵢ, attained by taking the adverse label on every selected row. With m=|S| and ordered costs c₍₁₎≥…≥c₍N₎, the sharp bound over all sets of this size is Σ₁ᵐ c₍ⱼ₎. It is at most Ke for 1≤m<K. For m≥K the average of the largest m cannot exceed the average of the largest K, so it is at most me. The empty set costs zero. These hold for arbitrary selection under the all-completions guarantee. For two different schedules, their hit difference is instead a signed sum of event indicators on the symmetric difference. Comparisons of loss on one schedule and hits across two schedules can therefore give different answers. [Sharp subset and decision checks from Round 26](../../round_26/theory/ENVELOPES.md)

## Sharp identification intervals

If independent coordinate bounds l_i ≤ r_i ≤ u_i are the only substantive restrictions, extrema of G_r choose l_i on D_i>0 and u_i on D_i<0 for the lower endpoint, and the opposite for the upper endpoint. Here “independent coordinate bounds” means that the parameter space contains the whole rectangle. The observed outcomes can be dependent. Both extremes are attained, for example by Bernoulli laws with the chosen marginals. A sign is identified when that interval stays on its side of zero. With an unconstrained missing binary reading both possible per-row gains are endpoints; summing their extrema over the missing physical rows yields the sharp completion interval given the measured subtotal.

Under |r_i−g_i|≤η, substitute l_i=max(0,g_i−η) and u_i=min(1,g_i+η). The sharp lower gain equals

    G_g(H) − Σ_{H,D>0} D min(η,g) − Σ_{H,D<0} |D| min(η,1−g).

The smallest valuation error that can erase a strict advantage is the first zero, if one exists, of this continuous piecewise linear function. Before any active coordinate hits 0 or 1 it is G_g(H)/Σ_H|D|. The slope and the domain restriction are both important for small probabilities. When D=0 everywhere all rankings tie identically. These bounds use known per-row error restrictions; recalibration on previously seen labels or a bank-to-growth loss allowance supplies no such restriction.

Calibration in a bin only fixes the sum of its rates. For fixed bin total and rates in [0,1], set the lowest-D rows to 1 first for the lower endpoint (largest-D rows first for the upper endpoint), filling any final fractional row to the required total. Exchanging a little probability mass from a higher to a lower unfilled coefficient proves optimality. This argument also covers repeated coefficients and multiple bins. Forecast inputs and exact bin calibration can therefore fail to identify even the *sign* of a constrained allocator's value. With full repeated outcome information richer than the forecast bin, individual rates can of course become distinguishable.

## A calibrated finite example

There are 64 rows, K=6, ε=log(1.05) and g=.6 everywhere. The bank subtracts 1.5 from the success logit on one row, and .125 on 63 rows. The unique optimum is symmetric across the 63 equal rows. If their common cost is t, feasibility is equivalent to 0≤t≤min(ε,d_weak) and 0≤c_strong≤min(d_strong,6ε−5t). This remains valid when the strong row ends up below the tied weak group. The checker minimizes the single strong-row risk by clipping its unconstrained optimum for each t, then brackets the derivative on each smooth scalar piece and checks its boundaries. It separately solves the subset-common weight by a monotone scalar root. These are synthetic probability calculations.

| Quantity | Strong row | Each of 63 weak rows |
|---|---:|---:|
| Bank | .250765291 | .569660248 |
| Menu (subset-common) | .369077840 | .579938646 |
| Allocator | .395437667 | .576337849 |
| Expected gain under g | +.024320274 | −.000322753 |

On the whole issue the allocator gains **.003986840 nat** under g, with a KL lower bound of .003153398. Choosing just the weak group for assessment gives **−.020333433 nat** even under the exact same truth g. The smallest unrestricted uniform rate error that erases the whole-issue advantage is .003826934 in absolute probability, about 0.38 percentage points. This radius allows errors to vary across hours. If exact .6 bin calibration is additionally required, set the strong-row rate to x and the common weak rate to (38.4−x)/63. The total remains 38.4 for every x∈[0,1]. At x=.01 the gain is −.070605174 nat, at x=.6 it is +.003986840, and at x=.99 it is +.053293426. Across all exactly calibrated laws the sharp interval is [−.071869445,+.054557697], achieved at the two endpoints of x. The 63 weak rows share a coefficient, so their summed contribution needs only their total rate.

Even with g exactly true, either ordering can be observed. Enumerating the strong label and the 64 possible weak success counts gives a realized interval [−.435059586,+.606724821]. Every such configuration has positive probability under independent Bernoulli(.6) generation. The protected budget still binds the same-row excess against the bank on every completion. [Executable example](check_valuation.py)
