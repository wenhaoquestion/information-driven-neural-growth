# Independent review: uniform logarithmic four-state upper bound

Reviewed 7 October 2026. This is an independent mathematical audit within the research project, not external peer review or a historical-priority assessment. The frozen v0 manuscript is unchanged.

## Verdict

**Approved.** I read and checked the complete proof in `UNIFORM_LOG_BOUND_PROOF.md`, including its explicit constants and endpoint geometry. It proves an absolute-constant upper bound

    ρ_stoch ≤ ρ_det ≤ C (r+1)/log(r+2)

for every nonnegative nonzero polynomial curvature of degree at most r≥1 and every four distinct posterior locations with source masses exactly 1/4. No lower bound on normalized posterior gaps is used. Combined with the previously audited fixed-quartet Chebyshev construction, this establishes

    C_r^det = Θ(r/log r),
    C_r^stoch = Θ(r/log r).

The result concerns optimal two/three-output excess-distortion prices. It does not determine a leading constant, extend to unequal masses or arbitrary source counts, or establish historical novelty.

There is one optional explanatory correction: if an initially chosen spectral factor has zeros at zero, remove the corresponding monomial before describing the reflection of its remaining interior zeros. This does not change its boundary modulus. The standard outer-factor existence assertion used in the proof is already correct; this is not a gap in the theorem. A self-contained factorization argument is included below.

## 1. Triple-hull normalization is valid

For four equal source masses, the previously checked contiguous-flat-optimizer argument says that a price above one can arise only from the conflict between the fine middle pair BC and the coarse split AB|CD. The proof uses only two admissible hierarchy alternatives:

    R≤min(P_AB,P_CD)/P_BC,
    R≤min(T_ABC,T_BCD)/(P_AB+P_CD).

It does not claim that these alternatives exhaust the deterministic Pareto frontier. Letting q=P_BC, Q=P_AB+P_CD, and T=T_ABC gives

    q≤P_AB/R≤Q/R≤T/R²,
    P_AB+q≤(1+1/R)T/R≤2T/R.

All ratios have positive denominators because a nonnegative nonzero polynomial curvature yields a strictly convex generator and the posterior locations are distinct.

Normalizing the triple hull [A,C], rather than the full quartet hull, to [−1,1] preserves all these cost inequalities and the polynomial degree. The fourth posterior may then exceed 1, but it is never used in the analytic estimates. Restricting a nonnegative polynomial to the triple hull is permissible. The source weights in the triple remain the original 1/4 weights; there is no mistaken renormalization to thirds.

The triple Jensen kernel dominates its endpoint-pair kernel w/4. This follows by grouping the endpoint pair first and applying Jensen to its mean and the remaining point, including for each hinge generator. Its slopes have magnitude at most 1/2 and it vanishes at both hull endpoints, giving the upper bound w/2. Thus 2T≤μ≤4T is exact in the required direction. The adjacent-pair-kernel sum is (1/4)min(w,|t−b|).

## 2. The concentrated peak remains large at degenerate endpoints

Set ε=64/R≤1/64 and I={|t−b|≤εw_b}. Outside I, the Lipschitz inequality w(t)≤w_b+|t−b| gives |t−b|≥εw(t)/(1+ε). Consequently outside weighted mass is at most

    4(1+ε)(P_AB+P_BC)/ε
    ≤8(1+ε)T/(Rε)
    =(1+ε)T/8≤T/4.

Since μ≥2T, the core has mass at least T (with slack). Its length is 2εw_b, so some point t0 satisfies w(t0)g(t0)≥T/(2εw_b). The Lipschitz bound w(t0)≥(1−ε)w_b and (1−t0²)²≥w(t0)² then give

    F(θ0)≥(1−ε)T/(2ε)≥T/(4ε).

This lower bound has no residual factor w_b. It remains valid as b approaches either endpoint.

For s=sqrt(1−b²), h=εs, and θ_b=arccos b, the estimate |(1−t²)−s²|≤2εs² between b and t0 gives sin(arccos t)≥s/2, |θ0−θ_b|≤2h, and sin θ0≤2s. These angular comparisons are all valid uniformly in b.

## 3. Full Poisson average: both angular contributions checked

Let a=1−h and let ν be harmonic measure at a exp(iθ0). For circular distance d∈[0,π],

    P_a(u)≤8h/(h²+d²).

Indeed 1−a²≤2h, while the denominator is h²+2a(1−cos u)≥(h²+d²)/4 because a≥63/64.

For θ∈[0,π], either circular distance to +θ0 or −θ0 gives sin θ≤sin θ0+d≤2s+d. This follows, for example, from the 1-Lipschitz function |sin θ| on the circle. Therefore

    P_a(θ±θ0)sin θ
    ≤16hs/(h²+d²)+8hd/(h²+d²)
    ≤16s/h+4≤20/ε.

The reflected contribution is necessary and has been included correctly. Since F is even, changing variables t=cos θ gives the sum of these two Poisson kernels, with the factor 1/(2π). Also

    (1−t²)^(3/2)/w(t)=(1+|t|)sin θ≤2sin θ.

Combining both terms and μ≤4T yields

    ∫F dν≤80μ/(2πε)≤160T/(πε)≤64T/ε.

There is no assumption that the unweighted integral of F is uniformly comparable to its local peak. The Poisson weighting handles endpoint concentration, which is the essential distinction from the earlier fixed-gap proof.

## 4. The one-sided arc works near either endpoint

The arc J=[θ_b−5h,θ_b−4h] always lies in (0,π). Indeed θ_b≥sin θ_b=s and 5h=5εs<θ_b. It points toward C, corresponding to increasing t, regardless of which endpoint b approaches.

Throughout the arc and the segment joining it to θ_b, sine differs from s by at most 5h. Integration of sine gives

    t−b≥4ε(1−5ε)s²≥3εs²≥3εw_b,
    t−b≤5ε(1+5ε)s²≤6εs²≤12εw_b.

Then 1−t≥(1−12ε)w_b≥3εw_b because ε≤1/64. Thus the BC pair kernel is at least 3εw_b/4 on the entire image of J. This proves

    ∫_(cos J) g≤4q/(3εw_b).

Using sin θ≤2s, s²/w_b≤2, and P_a≤2/h gives the constants stated in the candidate proof:

    ∫_J F dθ≤64s q/(3ε),
    ∫_J F dν≤64q/(3πε²)
                ≤T/(192π)≤T.

The last equality uses R²ε²=4096.

For θ∈J, |θ−θ0|≤7h. The Poisson denominator is then at most 50h² and its numerator at least h. Since J has length h,

    α=ν(J)≥1/(100π)=α0.

All of these estimates remain uniform when b→−1 or b→1. No separation assumption is implicit.

## 5. Outer factor and logarithmic comparison

For a nonnegative nonzero trigonometric polynomial F of degree at most n=r+4, an outer polynomial factor p of degree m≤n exists with F(θ)=|p(e^(iθ))|² and all roots outside or on the unit circle. Boundary zeros are allowed.

For each root ζ with |ζ|≥1 and |z|=1,

    |az−ζ|²−a²|z−ζ|²
    =(1−a)[(1+a)|ζ|²−2a Re(z conjugate(ζ))]≥0.

The direction is correct. Multiplying gives |p(az)|≥a^m|p(z)|≥a^n|p(z)|. Since the interior logarithm is harmonic, its Poisson formula yields

    log F(θ0)+2n log a≤∫log F dν.

Unit-circle zeros create integrable logarithmic boundary singularities, not an interior singularity or an additional negative term.

Conditional Jensen on J and its complement, using their masses α and 1−α, gives

    ∫log F dν
    ≤α log(T/α)+(1−α)log(64T/((1−α)ε))
    ≤log(T/ε)+α log ε+log128
    ≤log(T/ε)+α0 log ε+log128.

The last inequality has the correct direction because log ε<0. Combining with F(θ0)≥T/(4ε) gives

    2n[−log(1−h)]≥α0 log(1/ε)−log512.

Since −log(1−h)≤2h≤2ε,

    4nε≥(1/(100π))log(1/ε)−log512.

The full logarithmic chain is valid. It would fail if the spectral factor had the wrong root orientation, but the proof explicitly chooses the correct one.

## 6. Degree-rate extraction and small cases

Substituting ε=64/R and multiplying by 100πR gives exactly

    R log(R/K)≤A(r+4),
    K=64·512^(100π),  A=25600π,

for R≥4096. For R≥max(4096,K²), this gives R log R≤2A(r+4). If R≤sqrt(r+4), the desired O(r/log r) bound holds directly for sufficiently large r. Otherwise log R≥(1/2)log(r+4), giving R≤4A(r+4)/log(r+4). All fixed finite thresholds, and all finitely small degrees, can be absorbed into one absolute constant. This is quantitatively very loose but sufficient for the asserted asymptotic order. The displayed (r+1)/log(r+2) statement is equivalent after another absolute constant adjustment for r≥1.

Unlike the fixed-gap proof, this proof does not need to import the v0 O(r) upper bound for its analytic or asymptotic step.

## 7. Self-contained justification of the outer factor

For completeness, the factorization can be established directly. Write the actual trigonometric degree as d. If d=0, take the positive constant square root. Otherwise set

    Q(z)=z^d∑_(k=−d)^d c_k z^k.

This is a degree-2d polynomial with nonzero constant term and reciprocal-conjugate symmetry. Its non-unit roots occur in reciprocal-conjugate pairs ζ and 1/conjugate(ζ). Every unit-circle root has even multiplicity because the nonnegative real analytic function F(θ) has even order at each zero, and θ↦e^(iθ) has a nonzero local derivative.

Choose the outer member of every off-circle pair, and half the multiplicity of every unit-circle root, to form a degree-d polynomial p0 with no roots in the open disk. The polynomial obtained from z^d|p0(z)|² on the circle has exactly the roots and multiplicities of Q. Thus F(θ)=c|p0(e^(iθ))|² for a constant c. At a point where F>0, this constant is real and positive. Taking p=sqrt(c)p0 proves the factorization needed above without relying on an unproved root-reflection step.

For the Poisson formula, apply the harmonic identity separately to each log|z−ζ| for |ζ|>1. For |ζ|=1, approach ζ by (1+η)ζ from outside the disk. Boundary logarithms converge in L¹: locally they are bounded below by the integrable logarithm of the unit-circle distance and bounded above by a fixed constant. The fixed interior Poisson kernel is bounded, so the formula passes to the limit. This handles all boundary zeros rigorously.

## Final conclusion and reporting limits

The global upper proof is approved and closes the mathematical logarithmic gap for the two stated equal-mass four-state envelopes, using the existing Ω(r/log r) lower bound. It also subsumes the separately approved nondegenerate-quartet upper bound. It does not prove a sharp multiplicative constant or historical priority. The lower construction remains a sequence of changing polynomial generators; no fixed polynomial is asserted to have an unbounded hierarchy price.
