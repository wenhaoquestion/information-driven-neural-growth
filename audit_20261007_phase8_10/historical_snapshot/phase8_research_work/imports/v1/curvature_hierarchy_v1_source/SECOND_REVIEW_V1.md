# Independent audit of the global logarithmic upper proof

7 October 2026. Reviewed file: `UNIFORM_LOG_BOUND_PROOF.md`, complete 258-line version read at 17:17 UTC. This is an internal mathematical audit, not external peer review or a certification of historical novelty.

## Verdict

PASS. The proof establishes an absolute-constant bound

    ρ_det ≤ C(r+1)/log(r+2)

uniformly over all four distinct posterior locations with source weights exactly 1/4, for nonnegative nonzero polynomial curvature of degree at most r. Since deterministic hierarchies are stochastic admissible, the same upper holds for stochastic price. Combined with the separately audited v0 lower family, both global degree envelopes have order Θ(r/log r).

No equal-spacing assumption, minimum normalized posterior gap, or positive pointwise curvature lower bound enters the argument. The fourth point lying outside the normalized triple hull causes no difficulty: all later estimates use only the restriction of the same polynomial curvature to that triple hull.

The nondegenerate-quartet Taylor/Lagrange proof developed separately in the separately developed nondegenerate-quartet proof supplies a distinct local propagation argument and is consistent with this result. The global Poisson proof is preferable as the main presentation because it handles endpoint geometry directly and gives a concise explicit intermediate inequality.

## Detailed checks

### 1. Hierarchy inequalities and normalization

The existing contiguity and tie analysis permits the only nontrivial conflict to be taken as fine pair BC and coarse split AB|CD. The two candidate hierarchies give inequalities for the actual optimum R even when other noncontiguous coarsenings exist; the proof never assumes they exhaust the Pareto frontier.

From R≤min(P_AB,P_CD)/q and R≤min(T_ABC,T_BCD)/Q, q≤T/R² and S=P_AB+q≤2T/R are valid. The stronger q≤T/(2R²) is available but unnecessary.

The triple kernel lower bound K_ABC≥K_AC=w/4 is valid with original source weights 1/4: adding the third point cannot reduce the unnormalized Jensen cost. Equivalently, the weighted Jensen/centroid decomposition gives the same domination for hinge generators and hence pointwise kernels. The upper w/2 bound follows from endpoint vanishing and maximal slope magnitude 1/2. Therefore 2T≤μ≤4T.

Affine normalization of [A,C] preserves all ratios and polynomial degree. D maps beyond 1, but polynomial nonnegativity on [A,C] suffices for every subsequent estimate.

### 2. Weighted localization and peak

Outside |t−b|≤εw_b, Lipschitz continuity of w gives |t−b|≥εw(t)/(1+ε). Combining the exact adjacent-pair kernel with S≤2T/R gives outside weighted mass ≤(1+ε)T/8≤T/4. Thus the asserted inside mass ≥T is conservative.

The conversion from a large value of wg to F=g sin⁴ is correct:

    F ≥ (wg)w ≥ [(T/(2εw_b))][(1−ε)w_b] ≥ T/(4ε).

The angular location estimates |θ₀−θ_b|≤2εw_b/s≤2εs=2h and sin θ₀≤2s remain valid as b approaches either endpoint.

### 3. Full Poisson average, including reflection

For a=1−h≥63/64, denominator control gives P_a(u)≤8h/(h²+d²) with circular distance d. The inequality sin θ≤sin θ₀+d holds for the reflected center −θ₀ as well, by the circular Lipschitz property of sine (the displayed weaker upper bound is sufficient).

For either reflected term, P_a sin θ≤16/ε+4≤20/ε. The evenness of F correctly produces BOTH Poisson factors after the change of variables t=cos θ. The ratio

    (1−t²)^(3/2)/w(t)=(1+|t|)sin θ

is exact. The resulting bound is at most (40/(πε))μ≤(160/π)T/ε<64T/ε, establishing (11) with room to spare.

### 4. Inward arc geometry and leakage

J=[θ_b−5h,θ_b−4h] is inside (0,π), including when b approaches the right endpoint, because sin θ_b≤θ_b and 5ε<1. It is also valid near the left endpoint.

On the complete path from θ_b to J, sine lies between (1−5ε)s and (1+5ε)s. Thus the stated bounds

    3εw_b ≤ t−b ≤12εw_b,
    1−t ≥(1−12ε)w_b ≥3εw_b

are valid for ε≤1/64. The BC kernel lower bound therefore applies throughout the arc image.

The integration constants in (12) and (13) are correct: the Poisson-weighted arc integral is at most 64q/(3πε²), and Rε=64 yields T/(192π). The arc mass lower bound follows from |θ−θ₀|≤7h, denominator ≤50h², numerator ≥h, and arc length h, giving α≥1/(100π).

### 5. Outer factor, radial estimate, and boundary zeros

The scalar Fejér–Riesz theorem supplies a polynomial p with no roots in the open unit disk, with F=|p|² and degree at most n. Unit-circle roots are allowed.

For each |ζ|≥1, the difference

    |az−ζ|²−a²|z−ζ|²
      =(1−a)[(1+a)|ζ|²−2a Re(z conjugate ζ)]

is nonnegative for |z|=1. Thus the radial lower bound has the correct direction. Since 0<a<1 and deg p≤n, replacing a^(deg p) by a^n weakens it correctly.

The Poisson identity for log|p| is valid despite boundary zeros: log|e^{iθ}−ζ| is integrable for |ζ|=1, and the factorwise Poisson formula gives the identity. The high value F(θ₀)>0 ensures θ₀ is not a zero.

Jensen on J and its complement gives the stated entropy term. The use α≥α₀ with log ε<0 has the correct direction. Combining the peak lower bound and logarithmic upper bound gives

    2n[−log(1−h)] ≥ α₀ log(1/ε)−log512.

The subsequent upper bound −log(1−h)≤2h≤2ε correctly implies inequality (1).

### 6. Final asymptotics

Substituting ε=64/R gives

    R log(R/K)≤25600π(r+4),
    K=64·512^(100π).

The large fixed threshold K is harmless for an asymptotic absolute-constant estimate. Splitting into R≤√(r+4), bounded R, and R above both fixed thresholds gives the claimed O(r/log r) upper bound. The result identifies degree order, not optimal constants or deterministic/stochastic leading-constant equality.

## Presentation recommendations

- Keep the triple-hull normalization explicit; it is the step that removes the degenerating-middle-gap obstruction.
- Retain the original source weights 1/4 when defining the triple cost, rather than renormalizing the triple to probability one.
- State clearly that Fejér–Riesz is a classical ingredient and retain its verified primary citation.
- Preserve the distinction between a varying degree-indexed generator family and the behavior of one fixed polynomial generator.
- Do not describe this internal audit as external peer review or as evidence of historical novelty.
