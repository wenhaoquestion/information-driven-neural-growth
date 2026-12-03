# Final mathematical assembly review for version 1

7 October 2026

## Verdict

**Approved.** The assembled version 1 manuscript correctly incorporates the uniform logarithmic upper bound and the previously checked lower construction. Its principal conclusion is

    C_r^det = Θ(r/log r),
    C_r^stoch = Θ(r/log r),

for the optimal two/three-output excess-distortion hierarchy prices of four equally weighted source atoms, uniformly over arbitrary distinct posterior locations. The lower order is already witnessed by the fixed quartet (1/8, 3/8, 5/8, 7/8).

No substantive mathematical transcription error or scope inconsistency was found. The two final editorial changes were checked: the new theorem disclaims optimal leading constants and historical novelty, and the main-paper provenance credits the classical Chebyshev needle construction while proving its needed estimates independently.

This review is an internal independent mathematical check. It is not external peer review, a proof-assistant certificate, a certification of historical originality, or a claim of optimal constants.

## Reviewed materials and exact version

The review covered the assembled LaTeX source, its two included mathematical sections, the new abstract and scope table, the definitions, the lower-construction body, the conclusion, provenance, and bibliography. The revised 25-page compiled PDF was checked by text extraction for theorem inclusion, references, and final wording. Full visual layout inspection is recorded separately in the delivery quality record.

The audited source files have these SHA-256 hashes:

- `curvature_hierarchy.tex`: `f4226f6e1d33599308e7b034780cd6de470c611d95feae19c80a2862b1edee6f`
- `fixed_quartet.tex`: `da05b46bec298c4738473b04416ed2db247c4f0587cfc6f4f13abc4d38e9c8dd`
- `uniform_log_upper.tex`: `b558e0e636c592432a5926dbbb2e3fdc46174bb5501fb44c579bd6688728c372`

The compilation log inspected after the final wording changes contained no warnings, undefined references, multiply defined labels, overfull or underfull boxes, or reported TeX errors. The compiled PDF identifies the new title, version 1, and the new theorem as Theorem 10.1; the lower family is Theorem 11.1.

The original version 0 was not edited. All 50 entries in the preservation manifest were checked successfully against the original files. In particular, `fixed_quartet.tex` in version 1 remains byte-for-byte identical to its approved version 0 counterpart.

## 1. Main claim and quantifiers

The abstract, introduction, scope table, envelope definition, Theorem 10.1, and conclusion agree on the following domain:

- Four source masses are exactly 1/4
- Curvature is a nonnegative, nonzero polynomial of degree at most r
- The upper estimate is uniform over all distinct quartet locations, including geometries whose normalized gaps tend to zero
- The compared capacities are two and three
- Prices concern excess Jensen distortion and positive flat denominators
- The generator may vary with degree

The explicit theorem uses C(r+1)/log(r+2), which handles small degrees without division by log 1. The asymptotic Θ(r/log r) statements are correctly restricted to r tending to infinity or sufficiently large integer degree limits.

The manuscript does not extend the new degree order to unequal probabilities, arbitrary source counts, arbitrary capacity pairs, or all-capacity hierarchies. It retains the previously proved O(r²) and O(r⁴) bounds for those broader settings. It also distinguishes the leading terms of one constructed deterministic/stochastic sequence from the unknown leading constants of the two worst-case envelopes.

## 2. Hierarchy compatibility and the triple restriction

The unchanged contiguous-flat-optimizer argument provides existence of suitable contiguous optima, not a claim that all optima are contiguous. Its tie analysis correctly leaves only the nontrivial conflict between the middle fine pair BC and the outer-pair coarse split AB|CD.

The new proof uses two admissible hierarchies to obtain inequalities for the actual optimal price R. It does not assume an exact Pareto frontier or exclude an improving noncontiguous hierarchy. From these inequalities it validly obtains

    q=P_BC≤T_ABC/R²,
    P_AB+P_BC≤2T_ABC/R.

The affine change normalizes the triple hull [A,C] to [−1,1]. The manuscript explicitly notes that D may lie outside that normalized interval and is no longer used in the polynomial estimates. The original source weights remain 1/4; the triple is not renormalized to weights 1/3. Restricting the same nonnegative polynomial to this triple hull preserves its degree and all the displayed cost relations.

The pointwise triple-kernel bounds w/4≤K_ABC≤w/2 are correct. The lower bound follows from constituent endpoint-pair domination through Jensen decomposition; the upper bound follows from endpoint vanishing and slope magnitude at most 1/2. Thus 2T≤μ≤4T has the correct orientation.

## 3. Global upper proof and constants

The complete assembled proof in `uniform_log_upper.tex` was checked against the independently approved analytical proof. The constants and steps agree.

For R≥4096, ε=64/R≤1/64. Outside the relative core |t−b|≤εw(b), the adjacent-pair cost controls weighted mass by T/4. The core therefore contains at least T, yielding a point with

    F(θ0)≥T/(4ε),
    F(θ)=g(cos θ)sin⁴θ.

The factor w(b) cancels; the peak remains uniformly large even when b approaches a normalized endpoint. For s=sqrt(1−b²), h=εs, and θ_b=arccos b, the angular bounds |θ0−θ_b|≤2h and sin θ0≤2s remain valid uniformly.

The full Poisson-average estimate includes both reflected angular terms. Its use of

    P_a(u)≤8h/(h²+d²),
    P_a(θ±θ0)sin θ≤20/ε,
    (1−t²)^(3/2)/w(t)≤2sin θ

correctly gives ∫F dν≤64T/ε. No unweighted angular-mass comparison or hidden minimum-gap assumption is inserted.

The inward arc J=[θ_b−5h,θ_b−4h] stays inside (0,π) near either endpoint. Its image has both BC endpoint distances at least 3εw(b), so the BC kernel is bounded below there. The constants yield

    ∫_J F dν≤64q/(3πε²)≤T/(192π)≤T,
    ν(J)≥1/(100π).

The outer Fejér–Riesz factor is chosen with no zeros in the open unit disk. The rootwise radial inequality has the correct direction and gives |p(ae^(iθ0))|≥a^n|p(e^(iθ0))| for n=r+4. The manuscript now explains the factorwise Poisson identity and the L¹ limit for unit-circle zeros. Those zeros therefore cause no missing correction term.

Conditional Jensen on the arc and complement gives the entropy term and the correct negative-logarithm sign. The assembled explicit inequality is exactly

    4(r+4)ε≥(1/(100π))log(1/ε)−log 512.

Substituting ε=64/R gives R log(R/K)≤A(r+4), with K=64·512^(100π) and A=25600π. The subsequent fixed-threshold and square-root split proves the absolute-constant O(r/log r) result. The constants are deliberately loose and are not presented as optimal.

## 4. Stochastic scope

The flat deterministic and stochastic denominators agree by the random-function-table argument already in the definitions section. Every deterministic hierarchy is an admissible stochastic chain, so the new upper estimate transfers without asserting that an optimal stochastic chain is deterministic.

The lower bound continues to quantify over every stochastic chain with fine budget three and coarse budget two. Conditioning on independent encoder/coarsener function tables produces deterministic nested partitions. Revealing the tables is used solely to lower-bound distortion; public randomization is not supplied to the admissible predictor. Underfilled budgets are refined to exactly three and two cells while preserving compatibility and reducing distortion.

The lower proof therefore needs approximation only at deterministic subset means. The separate explicit stochastic channel is checked at its own finite list of posterior means. There is no unjustified uniform approximation requirement over arbitrary stochastic means near a hinge.

## 5. Chebyshev lower construction and degree

The mathematical lower-construction body is unchanged from the approved version 0. Its relevant checks remain valid:

- The density is proportional to T_n(1+(ε²−s²)/16)² on [−4,4]
- Its tail bound uses the independently proved upper inequality p≤1 outside the ε-core
- Its normalization is proved directly using the Chebyshev hyperbolic representation and the core interval
- ε_n=16log(n)/n gives approximation error o(ε_n³)
- The density is cut off outside [−4,4], but every later hinge argument lies strictly inside that interval for the generator domain used
- Each shifted curvature summand has degree 4n and positive leading coefficient, so cancellation cannot lower the total curvature degree
- The positive quadratic baseline ensures strictly positive curvature
- The final affine normalization gives a polynomial generator on [0,1], with curvature degree exactly 4n and 0<φ_n''≤1

The deterministic and stochastic asymptotics remain r/(128log r) and r/(256log r), respectively, for the constructed sequence r=4n. Choosing n=floor(r/4) correctly supplies a lower order for every sufficiently large degree-at-most-r envelope, not merely a subsequence. The normalized proper losses remain smooth, strictly proper, and bounded; the construction concerns ratios rather than a nonvanishing absolute excess loss.

## 6. Attribution and remaining questions

The revised bibliography and provenance correctly credit:

- Classical outer Fejér–Riesz factorization through Dritschel and Woerdeman's introduction
- The directly matching squared-Chebyshev needle construction of Kroó and Szabados, including logarithmic-over-degree localization width, up to scaling and normalization
- The prior Phase 7 hinge gadget, deterministic alternatives, random-table lower comparison, and explicit stochastic channel
- The classical hierarchy-transfer and Bregman/proper-loss tools already used in version 0

The neutral final provenance does not rely on the questionable positive lower-tail assertion in the repository draft of the needle source. The needed upper tail and normalization estimates are fully proved in this manuscript. The bounded literature audit is not promoted to a novelty certificate, and the manuscript retains the accurate limitation that the original Lin article's full text was not inspected for this project.

No stale claim that the four-equal-mass logarithmic gap remains open was found in the final root sources or the revised compiled text. The phrase “previous logarithmic gap” is historical and correctly says it is now resolved in asymptotic order. The genuinely remaining questions are optimal constants, broader-source degree dependence, and a complete fixed-generator regularity characterization.

## 7. Source and PDF delivery integrity

A copied version 0 output tree was identified during assembly and has been replaced. All three TeX files in the refreshed `curvature_hierarchy_v1_source` delivery folder were compared byte-for-byte with the reviewed root sources and match. The new `uniform_log_upper.tex` is included, and no obsolete open-gap statement remains in the delivery TeX files.

The final `curvature_hierarchy_sharp_degree_v1.pdf` was compared byte-for-byte with the compiled PDF of the reviewed source and matches. Its SHA-256 hash is `c360f36eda737bf2c49d010ba15b7e1538e88ba322754cb09b6f067952d02f7d`. ZIP integrity and full-page visual inspection are recorded separately in the final delivery quality record.

The manuscript is mathematically ready as a revised working paper with the stated review and originality qualifications.
