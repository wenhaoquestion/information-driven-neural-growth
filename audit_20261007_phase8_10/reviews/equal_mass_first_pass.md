# C02 — frozen adversarial first-pass audit

Status: first pass frozen on 2026-10-07. No earlier review, author response, or positive-review artifact was consulted. Source-file comments asserting prior review were disregarded. The neutral packet and the final source proofs were the starting point.

**Outcome: no material error, refuted claim, essential missing proof step, or incorrect essential citation was found in C02.** This conclusion covers the equal-mass degree envelope, its spacing-uniform upper proof, the fixed interior lower family and displayed sequence constants, and the fixed-positive-weight extension. It does not certify unrelated Phase 8–10 claims or historical novelty.

## Source scope and comparison

Let `v1` denote `phase8_research_work/imports/v1/curvature_hierarchy_v1_source/` and `v2` denote `phase8_research_work/manuscript/`.

| Source | Audited portion | Version result |
|---|---|---|
| `fixed_quartet.tex` | Lines 1–101, especially flat-optimizer geometry and kernels | Entire file identical in v1 and v2 |
| `uniform_log_upper.tex` | Lines 1–195, all steps of the logarithmic upper bound | Entire file identical in v1 and v2 |
| `curvature_hierarchy.tex` | v2 lines 471–723: lower family and normalization | Identical to v1 lines 439–691 |
| `unequal_weights_endpoint.tex` | v2 lines 14–39: fixed-weight variational transfer | Added in v2; no corresponding v1 file |
| `curvature_hierarchy.tex` | Definitions, envelope quantifiers, and adjacent fixed-generator continuity arguments | Read to check domain and quantifier interactions |

The final logarithmic proof does **not** invoke a Remez inequality. Its propagation-of-smallness step is the outer-factor/Poisson argument. I therefore checked the actual argument, not a hypothetical Remez route. The fixed-generator compactness arguments do not supply the degree-uniform logarithmic bound and are not used as a substitute for it.

## C02.A1 — possible failure when the interior knot approaches an endpoint

**Allegation tested:** the upper proof silently assumes a lower bound on posterior gaps, on `w(b)=1-|b|`, or on `sin(arccos b)`. If true, this would be a major gap in the arbitrary-spacing envelope.

**Locations:** `uniform_log_upper.tex:39–153`, equations `logtriplekernel`, `logpeak`, `logangles`, `logpoissonwhole`, `logleakage`, `logharmonicmass`.

**Disposition: rejected; severity: none.** I independently rederived the constants with `b` arbitrarily close to either endpoint:

- Normalize the triple hull, not the four-state hull. Nonzero nonnegative polynomial curvature stays nonnegative on the triple and cannot vanish identically there. Thus `T>0`, `w_b>0`, `s=sqrt(1-b²)>0`, and every division is legitimate for every admissible distinct quartet, even without a uniform lower bound on these quantities.
- The triple kernel lies between `w/4` and `w/2`, giving `2T<=mu<=4T`. The sum of its two adjacent pair kernels is exactly `min(w,|t-b|)/4`.
- With `epsilon=64/R<=1/64`, the outside weighted mass is at most `8(1+epsilon)T/(R epsilon)<T/4`. The remaining mass gives a point with `F(theta_0)>=T/(4epsilon)`. The lost factor `w_b` is canceled by the `sin^4` factor; no endpoint-uniform positive lower bound on `w_b` is used.
- Setting `h=epsilon s`, the angular displacement is at most `2h`. The Poisson-kernel bound `P_a(u)<=8h/(h²+d²)` and `sin(theta)<=2s+d` give `P_a(theta±theta_0) sin(theta)<=20/epsilon`. The reflected term is necessary and is included. Consequently the whole Poisson average is at most `80mu/(2pi epsilon)<=64T/epsilon`, uniformly as `s` tends to zero.
- The arc `J=[theta_b-5h,theta_b-4h]` stays inside `(0,pi)` because `s<=theta_b`. Its image is to the right of `b`, within the `BC` pair, including when `b` is near either endpoint. Integrating `sin` gives `3epsilon s²<=t-b<=6epsilon s²`; since `w_b<=s²<=2w_b`, both arms of that pair kernel are at least `3epsilon w_b/4` on the image. This yields the stated leakage bound.
- The entire arc is within `7h` of `theta_0`; its Poisson mass is at least `1/(100pi)`. That lower bound is independent of `b`, even though both the arc length and the radial depth tend to zero.

**Effect:** the strongest endpoint-spacing attack does not invalidate the theorem. Exact endpoint or repeated-point limits are not admissible positive-denominator quartets, and the proof does not pass to those limits to claim a uniform ratio bound.

## C02.A2 — possible invalid factorization or missing boundary-zero correction

**Allegation tested:** nonnegative curvature can have zeros, so the claimed outer polynomial or Poisson identity for `log F` might require strict positivity. A missing boundary-zero term could reverse the logarithmic inequality.

**Locations:** `uniform_log_upper.tex:155–193`, equations `logouter`, `logimplicit`.

**Disposition: rejected; severity: none.** The independently inspected primary source is [Dritschel and Woerdeman, *Outer Factorizations in One and Several Variables*, Introduction, p. 1](https://arxiv.org/pdf/math/0403099). Its scalar theorem covers nonnegative trigonometric polynomials, preserves degree at most `n`, and permits the factor to have no roots in the open disk. It does not require strict positivity on the circle. Those are exactly the hypotheses needed here; the paper's multivariable statements are not being imported.

For each factor with `|zeta|>=1`, direct expansion gives

`|az-zeta|²-a²|z-zeta|²=(1-a)[(1+a)|zeta|²-2a Re(z conjugate(zeta))]>=0`.

If the actual factor degree is `m<n`, multiplication gives `a^m>=a^n`, so the use of the upper degree `n=r+4` is in the correct direction. `F(theta_0)>0` by the peak estimate. The logarithm of each boundary-root factor is integrable; moving that root radially outward gives convergence dominated by an integrable logarithmic singularity. For each fixed admissible quartet the Poisson kernel is bounded, so the passage to its weighted integral is valid. A bound uniform in the root regularization and simultaneously in degenerating quartets is not needed: the identity is first obtained pointwise for every interior Poisson center, and the later inequalities have uniform constants.

The two-piece Jensen estimate is also in the correct direction. Since `log epsilon<0` and `alpha>=alpha_0`, replacing `alpha log epsilon` by `alpha_0 log epsilon` is an upper bound. The binary entropy contributes at most `log 2`. Combining the peak, leakage, and radial estimates gives exactly

`4(r+4)epsilon >= (1/(100pi)) log(1/epsilon)-log 512`.

With `epsilon=64/R`, the rearranged constants are `K=64*512^(100pi)` and `A=25600pi`, as displayed. They are enormous but finite absolute constants. The split at `R<=sqrt(r+4)`, together with fixed-threshold absorption, establishes the asserted order; it supplies no useful optimized leading constant.

**Effect:** the factorization citation has the required assumptions, and no unaccounted boundary-zero correction or sign reversal was found.

## C02.A3 — possible exclusion of noncontiguous or underfilled hierarchies

**Allegation tested:** the proof might compute a contiguous/exact-count price while the definition allows all partitions and at-most budgets. This would be fatal to a claimed lower bound and could corrupt the flat denominators used in the upper bound.

**Locations:** `fixed_quartet.tex:53–92`; `uniform_log_upper.tex:23–37`; v2 `curvature_hierarchy.tex:551–639` (v1 subtract 32).

**Disposition: rejected; severity: none.** For the upper bound, ordered-center Bregman differences are affine with positive slope. Nearest-center reassignment, followed by centroid replacement, proves existence of a contiguous flat optimum over the full partition class. Distinct inputs and strict convexity ensure a flat optimum fills the two or three cells. The proof needs neither universal contiguity nor contiguity of an optimal hierarchy.

The compatible-optimizer argument uses pointwise triple domination of adjacent pair kernels. If an outer pair is cheapest, a compatible coarse optimum exists; if the middle pair is cheapest and a triple is coarse optimal, compatibility also exists. Therefore `R>1` implies the displayed middle-pair/outer-split conflict. Its two candidate hierarchies are merely admissible upper bounds. Even if a noncontiguous hierarchy improved on them, the inequalities would remain true.

In that conflict, `Rq<=min(P_AB,P_CD)` and `RQ<=T`. Hence `q<=T/R²` (in fact a factor-two improvement is available) and `P_AB+q<=2T/R`. These deductions do not assume equality of the true price with the candidates.

For the lower family, the source enumerates all seven exact two-cell partitions and all six exact three-cell partitions, including crossing cells. Every remaining three-cell ratio vector dominates one of the two stated Pareto corners. An underfilled nested pair can first be refined to three fine cells inside its coarse cells, then, if needed, its single coarse cell can be split by grouping fine cells. Both costs weakly decrease. Thus the exact-count Pareto calculation extends to every at-most-budget hierarchy.

**Effect:** the partition-domain attack fails. The independent exact arithmetic checks described below deliberately enumerated all 15 set partitions and all 39 admissible at-most `(2,3)` hierarchies, not just interval partitions.

## C02.A4 — possible lower-family approximation error amplified by vanishing denominators

**Allegation tested:** the polynomial approximation could be too inaccurate relative to the `epsilon²` fine optimum; stochastic means might approach the hinges and invalidate the error estimate; or a degree/normalization mistake could change `1/128` and `1/256`.

**Locations:** v2 `curvature_hierarchy.tex:475–723`, equations `chebkernel`, `deltarate`, `paretopoly`, `stochlower`, `channelcosts`, `normalize`, `lowerfinal`; v1 subtract 32.

**Disposition: rejected; severity: none.** A separate adversarial subaudit rederived the kernel, all reference cell costs, the stochastic lower argument, the explicit channel, and full-domain loss normalization. Its detailed first-pass record is `cross_stage_audit_work/research/equal_mass/lower_family.md`.

The decisive scale is `delta_n=2 n^(1-4sqrt(3))/log n=o(epsilon_n³)`, with `epsilon_n=16 log n/n`. All deterministic subset means are separated from each shifted hinge by at least `epsilon_n`. The lower bound for arbitrary stochastic channels uses only deterministic conditional-table means; it does not assume arbitrary stochastic means share that separation. The explicit upper channel's actual additional means are `1/3`, `5/3`, and `-1/5`, which also satisfy the required separation. Its fine and coarse reference costs are respectively `epsilon/8+(2/3)epsilon²` and `1/8+epsilon/2+(26/15)epsilon²`. The worst ratio-error amplification is `O(delta_n/epsilon_n³)=o(1)`.

Both curvature terms have degree exactly `4n` with positive leading coefficients, so they cannot cancel. The quadratic addition makes curvature strictly positive. Although the auxiliary density is cut off, all shifted arguments on the entire eventual report domain remain strictly inside its polynomial region. Under `z=4x-3/2`, the quartet is fixed at `(1/8,3/8,5/8,7/8)`, and the chain rule in `phi_n=F_n/(16M_n)` gives `0<phi_n''<=1` throughout `[0,1]`. Affine posterior transformation and positive generator scaling also preserve stochastic distortions and their ratios. The proper losses are smooth, strictly proper, and bounded by `1/2` on the whole report domain.

Finally, `rho_det~1/(2epsilon_n)` and `rho_stoch~1/(4epsilon_n)` become `r/(128 log r)` and `r/(256 log r)` for `r=4n`. Taking `n=floor(r/4)` handles every sufficiently large degree budget. These are sequence constants; neither proof identifies optimal constants of the separate envelopes.

## C02.A5 — possible failure of fixed-weight comparison after centroid refitting

**Allegation tested:** changing source weights changes every centroid, so multiplying old cell costs by a mass ratio may be invalid. For stochastic chains the feasible hierarchy or marginal channel might also depend on the source law.

**Location:** v2 `unequal_weights_endpoint.tex:14–39`, equation `ext-weightcomparison`.

**Disposition: rejected; severity: none.** For a fixed channel `W`, write its distortion as the infimum over output centers of the nonnegative sum `sum p_i W(z|i) B_phi(x_i,c_z)`. If `ell q_i<=p_i<=u q_i`, comparison holds for every choice of centers before minimization; it therefore survives refitting. The source does not replace the new centroids by the old ones.

A fixed degradation pair `(W,V)` defines the same fine channel and composite coarse channel `VW` under either source law. Its output budgets and Markov feasibility do not change. Both flat optima compare by the same factors. Thus each hierarchy's normalized maximum compares by `ell/u` and `u/ell`, and infimizing over the common feasible class proves the stated price inequality in both models. Relative to equal masses, `ell/u=min(p_i)/max(p_i)>0` is fixed. This transfers the lower family as well as the upper bound, proving `Theta_p(r/log r)`.

**Effect:** valid for every fixed positive weight vector. It does not give absolute constants for degree-varying weights approaching zero; the v2 source explicitly disclaims that extension. The exact equal-mass sequence constants do not transfer unchanged to unequal weights.

## C02.A6 — possible misuse of continuity, compactness, or a fixed generator

**Allegation tested:** finite-instance continuity might be mistaken for a uniform bound as denominators vanish, or degree-varying witnesses might be described as one fixed generator with divergent price.

**Locations:** v2 `curvature_hierarchy.tex:235–285`, `375–413`, `451–468`, `709–723`; v1 corresponding sections; `uniform_log_upper.tex:10–20`.

**Disposition: rejected within the checked scope; severity: none.** The envelope explicitly takes a supremum over generators of curvature degree at most `r`. The lower source explicitly changes its generator with `n`. The fixed-generator compactness proof is a separate assertion: off-diagonal ratios are continuous and positive, finite-order local models have positive finite extrema, and a finite cover yields constants depending on that generator. It does not claim uniformity over degrees.

I also checked the nearby endpoint compactness reduction: bounded costs plus a flat-fine hierarchy force `OPT_2` to zero along a divergent sequence; a limit with two distinct values has one zero-cost two-cell partition and eventually compatible fine optima; a common interior limit has local positive-curvature comparison. Those steps correctly use finitely many partitions and fixed positive masses. The final local monotone-curvature and general hierarchy-transfer lemmas were not independently reaudited here and belong to C03/C04, so this is not a separate full endorsement of those claims.

The C02 polynomial upper proof uses explicit inequalities rather than continuity of ratios at zero denominators. No quantifier exchange was found.

## New checks and their limits

`cross_stage_audit_work/research/equal_mass/adversarial_diagnostics.py` was newly written and executed with the existing Python standard library. Its output is `adversarial_diagnostics_results.json`. It used exact `Fraction` arithmetic and passed all assertions for:

- 448 polynomial-curvature instances of degrees through eight, including interior/end-point curvature zeros, tiny added positive baselines, and posterior gaps down to `10^-12`.
- Every one of the 15 set partitions and 39 compatible at-most-budget hierarchies in each case: full-class flat optima, compatible-optimizer implications, candidate inequalities, and `logbothratios`.
- Two unequal positive weight vectors per polynomial instance: every deterministic partition with newly fitted means, optimal deterministic prices, and one fixed genuinely stochastic channel. The most imbalanced vector had minimum mass `1/10000`.
- Five exact hinge-reference gadgets with `epsilon` from `10^-2` through `10^-16`. These create arbitrarily large-price candidates and test the algebraic conflict inequalities well above the `R>=4096` branch. They are explicitly nonpolynomial reference generators, so they do not test the analytic propagation bound.

The independent lower subaudit additionally verified its reference Pareto domination over the whole interval `0<=epsilon<=1/16` using exact quadratic differences, endpoint values, and interior stationary points. This supports the enumeration rather than merely sampling epsilon.

No finite diagnostic proves the asymptotic envelope. There was no global stochastic optimization, historical-experiment rerun, dependency installation, training, or external publication. No old source or review file was edited.

## Remaining boundaries

Not checked here: optimal envelope leading constants; an improved explicit upper constant; historical priority; the complete arbitrary-weight endpoint theorem; the general all-capacity hierarchy theorem and its original external proof; claims C03–C12 except local overlaps explicitly described above. No blocker remains for the assigned C02 first pass. Any later author response must be assessed separately against this frozen record.
