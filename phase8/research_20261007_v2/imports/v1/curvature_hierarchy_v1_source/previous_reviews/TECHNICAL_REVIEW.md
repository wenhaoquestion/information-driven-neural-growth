Historical v0 record, 7 October 2026. Preserved here for the unchanged regularity and lower-construction checks. Its statements about an unresolved logarithmic degree gap are superseded by v1, Theorem 10.1, and the two v1 technical reviews. This file is not the current v1 assembly or QA report.

# Independent mathematical review

Date: 7 October 2026

## Review role and overall verdict

This is an independent mathematical check of the proposed statements and proofs, distinct from manuscript authorship. The review checks assumptions, quantifiers, constants, reductions, and primary-source statements. It does not establish historical priority or sharpness.

All results recorded as **approved** below have passed this review. The finite-order curvature theorem, the monotone-curvature comparison, the endpoint compactness theorem, and the polynomial upper/lower constructions are mathematically sound with the qualifications stated below. The strongest approved polynomial lower bound is the Chebyshev construction, of order r/log r. The final approved sharpening in Section 9 is an O(r) upper bound for four equally weighted states at arbitrary distinct posterior locations; Section 10 records a smaller constant for equal spacing.

Throughout, B_phi(x,y)=phi(x)-phi(y)-phi'(y)(x-y). Source probabilities are positive real numbers summing to one. Partition distortion is the sum of the weighted Jensen gaps of its cells. A hierarchy means compatible partitions, with all decoder-accessible output information counted. Price ratios are used only when their flat denominators are positive; the underlying multiplicative inequalities also make sense at zero cost.

## 1. Finite-order curvature comparison — approved

### Assumptions and statement

Let phi be strictly convex and C^2 on [0,1], and let g=phi'' be nonnegative, positive except at finitely many zeros. At each zero z, assume that on a relative neighborhood there are constants 0<a_z<=b_z<infinity and a finite exponent m_z such that

    a_z |t-z|^{m_z} <= g(t) <= b_z |t-z|^{m_z}.

For actual zeros of continuous curvature, m_z must be positive. Allowing m_z=0 in the formal hypothesis is harmless but unnecessary. Set h(x)=integral_0^x sqrt(g(t)) dt. Then constants 0<c_phi<=C_phi<infinity exist such that, for every x,y in [0,1],

    c_phi |h(x)-h(y)|^2 <= B_phi(x,y) <= C_phi |h(x)-h(y)|^2.

The constants may depend on the fixed generator. This is not a uniform assertion over all analytic generators.

### Checked proof

For x<y, the two orientations are

    B_phi(y,x)=integral_x^y (y-t)g(t) dt,
    B_phi(x,y)=integral_x^y (t-x)g(t) dt.

Near a zero z, rescale t=x+s(y-x) and put a=(z-x)/(y-x). The first ratio to [h(y)-h(x)]^2 is bounded above and below by the corresponding comparison factors times

    R_m(a) = integral_0^1 (1-s)|s-a|^m ds
             / [integral_0^1 |s-a|^{m/2} ds]^2.

For m>=0 this function is positive and continuous for every real a and tends to 1/2 at both infinities. Its infimum is positive and its supremum finite. The reverse orientation follows by s -> 1-s. At diagonal points with positive curvature the ratio tends to 1/2. Compactness away from the diagonal completes the global comparison, including endpoints.

If phi is real analytic on an open neighborhood of the closed interval and strictly convex on [0,1], its curvature is not identically zero, has finitely many zeros on the interval, and has finite-order local factorizations. The theorem therefore applies. The open-neighborhood qualification is essential: analyticity only on (0,1) does not control infinite-order endpoint flatness.

## 2. Weighted partition comparison and the hierarchy constant — approved

For a cell with total weight W and ordinary weighted mean m, the exact centroid identity is

    sum_i w_i B_phi(x_i,q)
      = sum_i w_i B_phi(x_i,m) + W B_phi(m,q).

Thus its Jensen distortion is the minimum over q of the left side. Minimizing the pointwise comparison in Section 1 gives, for every weighted partition P,

    c_phi V_h(P) <= D_phi(P) <= C_phi V_h(P),

where V_h is ordinary weighted squared variance of the transformed points. This argument does not assume the generally false identity h(mean x)=mean h(x).

The classical hierarchy framework yields a conservative all-capacity factor 32 C_phi/c_phi. Its provenance is [Großwendt's thesis](https://d-nb.info/121830152X/34): Theorem 2.11 is on printed p.29, Lemma 2.13 on pp.30–31, and the explicit 32-factor k-means statement, Theorem 1.2, on p.32. The framework is attributed there to Lin et al. The thesis initially defines integer weights; the following direct argument supplies the required positive-real-weight extension.

For a weighted cluster M, centroid m, variance V, total weight W, and target centers c_j, let a(i) be a closest target center to x_i. Then

    W min_j ||m-c_j||^2
      <= sum_i w_i ||m-c_{a(i)}||^2
      <= 2V + 2 sum_i w_i ||x_i-c_{a(i)}||^2.

Adding V gives a 3V+2 target-cost bound, hence the weaker 4V+2 target-cost bound needed for the conservative 32 constant. Summation gives the augmentation for arbitrary positive real weights; no replication argument is needed. The framework takes an augmentation with current-cost coefficient gamma and target-optimum coefficient delta to factor 4 gamma delta. State coefficients explicitly rather than relying on the thesis's inconsistent pair-order notation.

If assignment produces fewer than k coarsened cells, split them along their constituent current cells until exactly k remain; this preserves compatibility and cannot increase cost. Intermediate capacities can be filled with compatible merges. Coincident transformed points are handled at zero-cost levels. Finite Hilbert-space point sets reduce to finite-dimensional affine subspaces, so the argument also applies to the Hilbert embeddings used below.

This is an existence guarantee, not a guarantee for an arbitrary greedy algorithm. Deterministic hierarchies are admissible stochastic chains. Flat stochastic and deterministic minima agree because distortion is concave as a function of the finite channel, so a minimum is attained at a deterministic channel.

## 3. Adjacent curvature masses — approved

Suppose adjacent equal-length intervals have curvature masses within a factor A>=1. Write mu(I)=integral_I g and S(u,v)=|u-v|mu([u,v]). The appropriate half-interval gives, in both orientations,

    S(u,v)/[2(A+1)] <= B_phi(u,v) <= S(u,v).

For an anchor x outside [u,v], containment controls S(u,v) by one anchor interval. For x inside, let I be the longer side and J the shorter. Comparing J to an equal-length adjacent subinterval of I gives mu(J)<=A mu(I). Consequently,

    S(u,v) <= 2(A+1)[S(x,u)+S(x,v)],
    B_phi(u,v) <= Q[B_phi(x,u)+B_phi(x,v)],
    Q=4(A+1)^2.

The centroid identity and averaging over cell points give coarsening cost at most (1+Q) times current cost plus Q times target optimum. The all-capacity factor 4Q(1+Q) is therefore valid. This condition is sufficient, not necessary for the fixed-mass hierarchy question; Section 4 supplies a counterexample to necessity.

## 4. Monotone curvature and non-doubling example — approved

For continuous, nonnegative, nondecreasing curvature g, let nu=dg on (0,1]. Up to an affine term,

    phi(x)=g(0)x^2/2 + (1/2) integral (x-s)_+^2 dnu(s).

The feature h(x)=(sqrt(g(0))x, [(x-s)_+]_s) belongs to R direct-sum L^2(nu). The measure is finite, the endpoint s=1 contributes zero, and g(0) is handled by the baseline.

Let every source atom have mass at least alpha>0. For a normalized cell distribution and Y=(X-s)_+, write

    J_s=(1/2)[E Y^2-(E X-s)_+^2].

Jensen's inequality gives J_s>=Var(Y)/2. If all X>=s, equality holds. Otherwise Y has a zero atom of conditional mass at least alpha/W>=alpha, where W<=1 is the cell mass. Cauchy–Schwarz gives (E Y)^2<=(1-alpha)E Y^2. Hence Var(Y)>=alpha E Y^2 and J_s<=Var(Y)/(2alpha). Multiplying by cell masses and integrating proves

    (1/2)V_h(P) <= D_phi(P) <= V_h(P)/(2alpha).

Thus the hierarchy price is at most 32/alpha; for four equal source masses it is at most 128. Reflection gives the nonincreasing case. Explicit sums of nonnegative increasing/decreasing curvature components can be handled by direct-sum embeddings; arbitrary curvature is not implicitly covered.

For g(x)=exp(-1/x), extended by zero at 0, g is smooth and increasing but its curvature measure fails adjacent comparability. Indeed,

    mu([0,r]) <= r exp(-1/r),
    mu([r,2r]) >= (r/2) exp(-2/(3r)).

The ratio is at least (1/2)exp(1/(3r)) and diverges. Nevertheless, its fixed-four-equal-mass hierarchy price is at most 128. This disproves doubling necessity for that fixed-mass question, not for a bound independent of alpha. Symmetrizing this specific example by adding its reflection creates a positive curvature lower bound and is not needed.

## 5. Eventual endpoint monotonicity — approved

Fix phi in C^2[0,1], with g>0 on (0,1). Assume that g is monotone, in either direction, on some one-sided neighborhood of each endpoint. Then its deterministic two/three-cell hierarchy price over four equally weighted, distinct interior posteriors is uniformly finite. The constant may depend on phi and its neighborhoods. The stochastic upper bound follows as well.

Suppose instead that prices diverge. Choosing a flat-optimal three-cell partition and any two-cell coarsening gives bounded absolute cost; thus divergence forces OPT_2 -> 0. Pass to a convergent sorted posterior tuple. Continuity of the finitely many partition costs and strict convexity imply at most two distinct limiting values.

If there are two, the partition into their two limiting value-groups is the unique zero-cost two-cell partition at the limit, and hence uniquely optimal eventually. Cross-group pair costs have positive limits, while some within-group pair cost tends to zero. Every flat-optimal three-cell partition therefore merges within a group and refines the optimal two-cell split. The price is exactly one eventually.

If there is one interior limiting value, positive local curvature gives a uniform quadratic comparison. If the one limiting value is an endpoint, eventual monotonicity supplies the 128 bound on that neighborhood. All possibilities contradict divergence.

A stronger necessary condition is therefore available: unbounded fixed-generator price under positive interior curvature requires an endpoint e with g(e)=0 where g is nonmonotone on every one-sided neighborhood. Positive endpoint curvature would give a local quadratic comparison. For C-infinity generators, this endpoint must also be infinitely flat in g, because any nonzero finite leading Taylor term forces eventual monotonicity of g. These conditions are necessary, not sufficient.

An explicit approved example establishes that the two endpoint conditions are jointly insufficient. Set g(x)=exp(-1/x)[2+sin(x^{-3})] for x>0, and g(0)=0. It is positive in the interior, C-infinity, and infinitely flat at zero: every derivative is exp(-1/x) times a finite sum of polynomial inverse powers and bounded trigonometric terms. Its derivative is

    g'(x)=exp(-1/x)[(2+sin(x^{-3}))/x^2 - 3cos(x^{-3})/x^4].

It is negative along x=(2pi n)^{-1/3} for large n and positive along x=((2n+1)pi)^{-1/3}. Thus g is nonmonotone on every neighborhood of zero. Nevertheless, the increasing reference curvature g_0=exp(-1/x) satisfies g_0<=g<=3g_0. Nonnegative Jensen kernels give D_{g_0}(P)<=D_g(P)<=3D_{g_0}(P) for every partition. The reference hierarchy factor 128 transfers to a factor 384 for four equal source masses. Positive normalization of the generator does not change these price ratios.

## 6. Polynomial-curvature degree upper bounds — approved

Let g be a nonnegative, nonzero polynomial of degree at most r>=1 on [0,1]. On I=[u,v], let L=v-u, M=max_I g, and mu=integral_I g. The scaled [Markov inequality, Theorem 1.1](https://link.springer.com/article/10.1007/s00208-015-1294-9), gives ||g'||_infinity<=2r^2M/L. A one-sided interval of length L/(4r^2) at a maximizer has g>=M/2. Therefore

    M <= 8r^2 mu/L.

For an anchor x in I, the radius L/(32r^2) neighborhood has mass at most mu/2. It follows that

    integral_I |t-x|g(t) dt >= L mu/(64r^2).

The integral equals B_phi(x,u)+B_phi(x,v), while either orientation between u and v is at most L mu. Thus the relaxed three-point inequality holds with Q=64r^2. For exterior x, projecting inward decreases both anchor divergences because derivative_x B_phi(x,c)=phi'(x)-phi'(c).

Coarsening a flat-optimal fine partition gives cost <=(1+Q)OPT_fine+Q OPT_coarse <=(1+2Q)OPT_coarse. Thus any two prescribed capacities have hierarchy factor at most 1+128r^2, with arbitrary positive real weights and arbitrary finite source size. All capacities simultaneously have factor 4Q(1+Q)=O(r^4). Constant curvature is handled separately.

## 7. Beta-kernel polynomial lower construction — approved, superseded quantitatively

For integer m, normalize (1-s^2/16)^m on [-4,4] with

    c_m=Gamma(m+3/2)/(4 sqrt(pi) Gamma(m+1)).

The resulting even kernel has mean zero. For the hinge convolution H_m and |t|>=epsilon,

    0 <= H_m(t)-t_+ <= delta_m,
    delta_m = [8c_m/(m+1)](1-epsilon^2/16)^{m+1}.

This follows by integrating the one-tail first moment. With epsilon=8 sqrt(log(m)/m), delta_m=O(m^{-9/2})=o(epsilon^3). Define

    F_m(z)=H_m(-z-epsilon)+H_m(z-1-epsilon)
           +4 epsilon^2(z-1/2)^2.

On [-3/2,5/2], both convolution arguments are strictly inside (-4,4). Thus F_m is polynomial of degree exactly 2m+2, with positive polynomial curvature of degree exactly 2m. At the four data points (-1,0,1,2), all deterministic subset means and the explicit stochastic channel means remain epsilon-separated from the hinge kinks. Partition costs differ from the ideal Phase7 hinge gadget by O(delta_m). The ratio perturbations are O(delta_m/epsilon^3)=o(1).

The deterministic price is asymptotic to 1/(2epsilon), and the stochastic price to 1/(4epsilon). At curvature degree r=2m, these are asymptotic respectively to [1/(16 sqrt(2))]sqrt(r/log r) and [1/(32 sqrt(2))]sqrt(r/log r). Section 8 supplies the stronger approved construction.

## 8. Chebyshev-filter polynomial lower construction — approved

Let n be sufficiently large, epsilon=16 log(n)/n<=1/16, and define

    p(s)=T_n(1+(epsilon^2-s^2)/16)^2,
    Z=integral_{-4}^4 p(s) ds,
    kappa(s)=p(s)/Z on [-4,4], and zero outside.

This is an even probability density with mean zero. On epsilon<=|s|<=4, the Chebyshev argument lies in [epsilon^2/16,1], so p(s)<=1. On |s|<=epsilon/2 it is at least 1+3epsilon^2/64. The [standard Chebyshev representation](https://dlmf.nist.gov/18.5.E1), together with arcosh(1+u)>=sqrt(u) for 0<=u<=1, gives

    Z >= (epsilon/4) exp((sqrt(3)/4)n epsilon).

For H(t)=integral (t-s)_+ kappa(s) ds and |t|>=epsilon, evenness and the one-tail first moment give

    0 <= H(t)-t_+ <= delta,
    delta <= 8/Z <= 32 epsilon^{-1} exp(-(sqrt(3)/4)n epsilon)
          = 2 n^{1-4sqrt(3)}/log(n) = o(epsilon^3).

Set

    F(z)=H(-z-epsilon)+H(z-1-epsilon)
         +4 epsilon^2(z-1/2)^2.

On [-3/2,5/2], the arguments stay strictly inside (-4,4); H is polynomial there. Thus F has degree exactly 4n+2, and F'' has degree exactly 4n. The positive baseline 8epsilon^2 gives strict positive curvature. A possible cutoff discontinuity of kappa at +/-4 does not affect the final polynomial on this interval. Reflection z -> 1-z swaps the two hinge terms, so F is symmetric about 1/2.

### Deterministic and stochastic perturbation check

All deterministic nonempty subset means of (-1,0,1,2) lie in

    {-1,-1/2,0,1/3,1/2,2/3,1,3/2,2}.

They stay at least epsilon from both ideal hinge locations -epsilon and 1+epsilon. Their function-value errors are at most 2delta, and all normalized partition-cost errors are at most 4delta. The strict inequalities identifying the flat optima and the two deterministic Pareto vectors therefore survive.

The fine flat cost r_epsilon is asymptotic to epsilon^2/2, the near-pair cost a_epsilon to epsilon/4, and the one-outer triple cost t_epsilon to 1/4. Consequently alpha=a_epsilon/r_epsilon and beta=t_epsilon/(2a_epsilon) are both asymptotic to 1/(2epsilon). In fact the ratio perturbations are O(delta/epsilon^3)=o(1), so the ideal constant-sized Pareto gap also survives.

For the stochastic lower bound, represent the fine encoder and its coarsener by independent random function tables, independent of the source. Conditioning on those tables gives deterministic nested partitions. Revealing the tables decreases each Jensen distortion. Refining any underfilled budgets to exactly three and two cells preserves nesting and decreases distortion. Thus a distribution on exact deterministic hierarchies has coordinate costs no larger than the stochastic chain. Its minimax ratio is at least

    1 + (alpha-1)(beta-1)/(alpha+beta-2),

which is asymptotic to 1/(4epsilon). Crucially, this lower proof needs approximation only at deterministic subset means, not uniformly at arbitrary stochastic posterior means.

The explicit Phase7 channel has nontrivial means 1/3, 5/3, and -1/5. These are also epsilon-separated from the hinges. Its numerator errors are O(delta), and denominator perturbations give ratio errors O(delta/epsilon^3)=o(1). Its leading upper ratio is 1/(4epsilon), proving

    rho_det ~ n/(32 log n),
    rho_stoch ~ n/(64 log n).

Map z=4x-3/2. The four posterior locations are fixed at (1/8,3/8,5/8,7/8). Divide the transformed generator by 16 max F'' on [-3/2,5/2] to obtain a symmetric polynomial generator with 0<phi''<=1. Positive affine rescaling leaves every price ratio unchanged.

At curvature degree r=4n,

    rho_det ~ r/(128 log r),
    rho_stoch ~ r/(256 log r).

For degree-at-most-r classes, taking n=floor(r/4) proves Omega(r/log r) for every sufficiently large r. For arbitrary source counts and positive weights, the approved two-level bounds are therefore Omega(r/log r) and O(r^2). Section 9 below sharpens the equal-mass four-state upper bound to O(r). This is a sequence of different polynomial generators, not unbounded price for one fixed polynomial. No optimal-order or historical-priority claim is established.

## 9. Global equal-mass four-state polynomial upper O(r) — approved

### Scope and statement

Let four distinct posterior locations have probabilities exactly 1/4, and let the nonnegative, nonzero curvature polynomial have degree at most r>=1. The deterministic optimal two/three-cell hierarchy price is at most

    192(2r+9)=384r+1728.

This is uniform over all four distinct posterior locations, not just the equally spaced example. The stochastic price is no greater. The proof does not establish this O(r) factor for unequal source probabilities or for arbitrary source count; Section 6 retains the approved bounds in that broader setting.

### Weighted polynomial concentration

Affinely normalize the quartet's own hull to [-1,1], with points a=-1<b<c<d=1. This does not alter the curvature degree or the price ratios. Set

    w(t)=1-|t|,  mu_w=integral_{-1}^1 w(t)g(t) dt,  N=2r+9.

The function F(theta)=g(cos theta) sin^4(theta) is a nonnegative trigonometric polynomial of degree at most r+4. Every Fourier coefficient has magnitude at most its mean c_0. Therefore F<=N c_0. Changing variables gives

    c_0=(1/pi) integral_{-1}^1 g(t)(1-t^2)^{3/2} dt
       <=(2/pi) mu_w,

because (1-t^2)^{3/2}<=2w(t). Since (1-t^2)^2>=w(t)^2, this implies, for interior t,

    w(t)g(t) <= N mu_w/w(t).

Let eta=1/(16N). Exclude the two neighborhoods |t-s|<=eta w(s), for s=b,c. They remain inside [-1,1]. Since w is 1-Lipschitz, w(t)>=(1-eta)w(s) there. Each neighborhood has weighted curvature mass at most

    [2eta N/(1-eta)] mu_w.

Their union has mass at most [4eta N/(1-eta)]mu_w<mu_w/2. This remains true if the neighborhoods overlap or the inner points approach each other or the hull endpoints.

Outside the neighborhoods, writing h=|t-s| gives h>=eta w(s) and w(t)<=w(s)+h. Hence

    |t-s| >= eta w(t)/(1+eta),  s=b,c.

The distances to the outer endpoints are at least w(t).

### Jensen kernels and the hierarchy case distinction

For a pair u<v with each source weight 1/4, its Jensen cost is the integral against g of the kernel

    K_uv(t)=(1/4)min(t-u,v-t) on [u,v], and zero outside.

The three adjacent pair kernels have disjoint interiors, and their sum A(t) is one fourth of the distance to the nearest quartet node. Thus, outside the excluded neighborhoods,

    A(t)>=eta w(t)/[4(1+eta)].

At least half the weighted curvature mass remains, so the sum S of the three adjacent pair costs satisfies

    S >= eta mu_w/[8(1+eta)] >= mu_w/(256N).

Any equal-weight triple Jensen kernel is nonnegative, vanishes at both global hull endpoints, and has piecewise derivative of magnitude at most 1/2. Thus it is at most w(t)/2, and either one-outer triple cost is at most mu_w/2.

A triple Jensen gap dominates the gap of any constituent pair: group the pair first and apply the weighted Jensen decomposition to its mean and the third point. Applying this fact to hinge generators proves pointwise kernel domination. Since adjacent pair kernels have disjoint interiors, the triple BCD kernel dominates the sum of the BC and CD kernels, and the ABC kernel dominates the sum of AB and BC. These inequalities do not require equal spacing.

Flat optimal partitions can be chosen contiguous. To see this, for fixed ordered Bregman centers the difference between their assignment costs is affine in the point, with ordered slopes because phi' is increasing. A nearest-center assignment can therefore be made contiguous; updating centers to cell means does not increase cost. Empty or repeated-center cells do not obstruct the conclusion: with four distinct points and strict convexity, an underfilled solution can be improved by splitting until the required capacity is reached. Ties can be assigned consistently at the affine boundaries. Alternatively, for the three-cell level, a nonadjacent pair's Jensen cost is at least that of an adjacent pair contained in its interval, so an adjacent minimizing pair exists directly.

Write P_AB,P_BC,P_CD for adjacent pair costs. The contiguous two-cell candidates have costs T_BCD, P_AB+P_CD, and T_ABC.

* If AB is a minimal fine pair, its only incompatible contiguous coarse split is A|BCD. But T_BCD>=P_BC+P_CD>=P_AB+P_CD. The compatible split AB|CD is no worse, so a compatible flat-optimal coarse split can be selected. The CD case is its reflection.
* If BC is a minimal fine pair and either triple split is flat-optimal, choose that compatible split.
* The only remaining conflict is fine BC versus coarse AB|CD. Here P_BC<=P_AB,P_CD, and consequently P_AB+P_CD>=(2/3)S. Coarsen BC to either adjacent triple. Its cost is at most mu_w/2, while the flat two-cell denominator is at least mu_w/(384N). The resulting coarse ratio is at most 192N; the fine ratio is one.

This handles all tie cases without claiming that every optimizer is contiguous or that every choice of optimal partitions is compatible. Positive polynomial curvature except finitely many zeros makes phi strictly convex, so the relevant flat costs for four distinct points are positive.

### Final approved degree separation

For the supremum over degree-at-most-r generators and arbitrary distinct posterior quartets with masses 1/4, the deterministic and stochastic prices each satisfy

    Omega(r/log r) <= worst-case price <= O(r).

The Chebyshev lower uses fixed equally spaced posteriors; the upper holds uniformly over arbitrary spacing. The missing logarithmic factor is not resolved, and sharpness is not asserted.

## 10. Smaller constant for equally spaced quartets — approved

For points (-1,-1/3,1/3,1), retain w, mu_w and N above. The Fourier bound implies g(t)<=4N mu_w on |t|<=1/2. Exclude ordinary radius eta=1/(32N) neighborhoods of the two inner knots. Their total weighted curvature mass is at most mu_w/2. Outside them the adjacent-kernel sum is at least eta w/4, yielding the same lower S>=mu_w/(256N).

For equal spacing, each one-outer triple's mean is the middle point of that triple, and its triangular Jensen kernel is at most w/4. The preceding conflict analysis therefore improves the constant to

    96(2r+9)=192r+864.

Affine rescaling extends this smaller constant to any equally spaced quartet. It remains restricted to equal source probabilities.

## Publication qualifications

1. Fixed-generator and varying-generator quantifiers are distinct.
2. Arbitrary source configurations and a single fixed quartet have different claim domains.
3. These are excess-risk prices; none of the comparisons establishes a large total-risk ratio.
4. The supplied sources verify the classical ingredients. Novelty of the assembled propositions has not been established by this mathematical review.

This paper-specific record includes all curvature proof checks. The earlier beta-kernel result is retained as an explicitly superseded step; the Chebyshev lower construction and final linear upper bound determine the manuscript's current quantitative conclusions. The final assembled manuscript is separately checked in FINAL_ASSEMBLY_REVIEW.md.
