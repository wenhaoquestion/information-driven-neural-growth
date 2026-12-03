# First-pass adversarial audit: weighted quartet and last two capacities

Frozen first pass, 2026-10-07. Claim ownership: **C05, C06, C08, C09**, deterministic proofs and their normalization/quantifier dependencies. This review was formed from the neutral packet and final mathematical sources before reading any earlier review or author response. Source comments referring to internal review were not treated as evidence. No earlier sources, experiments, or manuscripts were modified.

**Disposition: no material error found in the assigned deterministic claims.** The proof chains below close under their stated hypotheses. The stochastic lower statements in C05/C09 and matching stochastic order in C06 remain expressly conditional here on **C01**, which another reviewer owns; this report does not infer stochastic equality from deterministic restriction or anchor embedding.

This is a mathematical review with bounded fresh diagnostics, not formal verification. A failure to find a counterexample is not an independent certification of every possible extension of these statements.

## Findings by claim

| Claim | Exact target in final sources | Allegation tested / severity | First-pass result and impact |
|---|---|---|---|
| C05 | Phase 9 `endpoint_lower.tex:17–66`, equations `ext-endpointneedle`, `ext-tail`, `ext-max`, `ext-curvature`; same estimates in Phase 8 `unequal_weights_endpoint.tex:78–127` | Wrong degree, nonuniform tail threshold, or loss of global positivity; would invalidate the lower family | No error found. Degree is exactly `2n`, the tail is `1/(2 n^6 (log n)^2)`, and the curvature floor is global. An explicit sufficient absolute threshold is supplied below. |
| C05 | Phase 9 `endpoint_lower.tex:95–164`, equations `ext-core` through `ext-lower`; Phase 8 `unequal_weights_endpoint.tex:156–225` | Lower proof excludes a noncontiguous or underfilled hierarchy; would invalidate the deterministic lower bound | No error found. Every underfilled hierarchy can be refined simultaneously to full budgets. All six fine pairs are covered, and all three coarsenings of `BC` are covered, including `AD | BC`. The deterministic constant `1/(32d)` follows. |
| C05 / C11 overlap | Phase 9 `endpoint_lower.tex:187–208`; `weighted_four_state_upper.tex:263–278` | Affine lift loses strict properness or boundedness on the full report interval; would invalidate the advertised normalization | No error found. Whole-line positivity is used exactly where needed, and `1/(4M_n)` scales every distortion. Both reported flat upper bounds tend to zero. This does not furnish a positive absolute-risk separation. |
| C06 | Phase 9 `weighted_four_state_upper.tex:82–125` | Flat contiguity incorrectly imposed on the optimizing hierarchy; would restrict the theorem's scope | No error found. Flat contiguity identifies denominators and conflicts; hierarchy inequalities use feasible candidates only. No claim that every hierarchy is contiguous is needed. |
| C06 | Same file `:127–238`, equations `weighted-two-small-costs`, `weighted-H-comparison`, `weighted-peak`, `weighted-implicit` | Tiny masses/gaps defeat the selected triple, kernel comparison, peak inference, or coordinate rescaling; would invalidate weight-uniform upper bound | No error found. Choosing the orientation with `u <= v` is essential and sufficient. The small outer mass `w` is never divided out. The two powers of the triple hull length in transformed curvature are correct. |
| C06 | Same file `:240–250`, equations `weighted-Rlog`, `weighted-sharp-upper`; Phase 10 `quartet_analytic_upper.tex:146–154` | Constants or threshold cases lost when inverting the implicit inequality; would invalidate `1936` or the stated range | No error found. The extraction uses `log z <= z`, `R >= 256`, and `44^2 = 1936`. The remaining cases cover every integer `r >= 2`. |
| C08 | Phase 10 `model.tex:35–96`; `quartet_reduction.tex:27–82` | Triple overlap, a tied optimum, noncontiguous restricted partitions, or at-most budgets breaks exact denominators; would invalidate arbitrary-`N` reduction | No error found. The exchange cases exhaust every adjacent cheapest pair versus both contiguous deficit forms. Singleton extension applies to every restricted partition, not merely contiguous/full-budget ones. |
| C08 | Phase 10 `quartet_reduction.tex:85–119`; `degree_upper.tex:28–44` | Domination silently replaced by equality, or implicit inequality transferred in the wrong direction | No error found. Only domination is asserted sourcewise; the all-size envelope equality includes `N=4`. Both functions used to transfer the quartet bounds are increasing on the required domains. |
| C09 | Phase 10 `anchor_embedding.tex:43–102` | Extremely many tiny anchors lower the penalty or require an `N`-dependent degree threshold; would invalidate uniformity | No error found. The minimum mass enters `L`, not the degree threshold; `b mu L^2/4 = 1` exactly. At-most and noncontiguous hierarchies are covered. |
| C09 | Same file `:104–136` | Anchor exclusion establishes flat minima but not hierarchy-price equality | No error found. The explicit core-only hierarchy has price at most `C/(lambda Q_4)`, while every hierarchy mixing an anchor at the coarse level has strictly larger ratio `1/(lambda Q_4)` because `C<1`. Fine anchor mixing necessarily persists at the coarse level. |
| C09 / C11 overlap | Same file `:138–192` | Affine normalization, constant `1/9216`, or all-`N` vanishing bounds fail | No error found. The chain rule, full-domain curvature normalization, integral losses, floor-degree conversion, and displayed flat-cost bounds are correct. The resulting generator and support may depend on both `N` and `r`. |

No entry above is a refuted claim, a missing proof step, or a requested correction. The remaining dependency/scope limitations are listed at the end.

## Independent checks of the difficult steps

### C05: endpoint family and all hierarchy classes

The lower proof needs `d <= 1/16`, `tau <= d^2/2`, `4b <= d`, and `tau + 128 n^2 b <= 1/2`. These requirements are jointly possible at a threshold independent of all source-count choices. In fact, the deliberately conservative **`n >= 2^24`** suffices:

- `d = 16 (log n)^2/n^2` decreases for `n>e`; at `2^24`, using `log 2<1`, it is at most `16*24^2/2^48 < 1/16`.
- `128 n^2 b = 32768 (log n)^4/n^2` decreases for `n>e^2`; at that threshold it is at most `24^4/2^33 < 1/4`.
- `tau <= 1/(2 n^6) < 1/4` because `log n>=1`.
- `tau/(d^2) = 1/[512 n^2 (log n)^6] <= 1/2`.

Thus all endpoint estimates used subsequently hold, without numerically constructing a huge-degree polynomial. This threshold is sufficient, not optimized. The actual asymptotic `tau/d^3 = 1/[8192 (log n)^8] -> 0` is also correct.

The exact means used in the kernel lower bounds are `m_AB=4bd` and `m_ABC=b/(1/2+b)<=2b`. On `I=[4b,d]`, these give `K_AB>=bd`, `K_ABC>=b/2`, and `K_AD>=4ab>=b`. Combining with needle mass at least `1/2` gives `P>=bd/2`, `T>=b/4`, and `J>=b/2`. The upper bounds `P<=4bd` and `q<=bd^2` have the stated factors.

For any hierarchy with at-most budgets, first refine fine cells within each old coarse cell until the fine count is the target. Then split coarse cells into unions of those fine cells until the coarse count is the target. There are enough fine blocks because the target fine count exceeds the target coarse count. Jensen distortion cannot increase at either level. This proves that checking exactly three fine and two coarse cells suffices for a lower bound on every original hierarchy.

The six fine pairs are exhausted: `AB` and `CD` cost `P`; `AC` pointwise dominates the `AB` kernel with the same two endpoint masses, and `BD` is its reflection; `AD` costs at least `b/2 >= P`; only `BC` can avoid this fine penalty. If that pair is chosen, the three possible exact coarsenings have costs `T`, `T`, and `J+q`, all at least `b/4`. Feasible flat candidates, rather than an unproved exact flat-optimizer assertion, give the denominators needed for `1/(32d)`.

The needle definition is a squared Chebyshev polynomial, hence nonnegative on the entire real line. Adding `d^2` establishes the floor needed later by anchors. The hyperbolic identity used for its tail follows from the exponential form in [DLMF 18.5.1](https://dlmf.nist.gov/18.5#E1). The classical rescaled Markov inequality is the one substantive standard inequality accepted in this audit; its constants and all deductions from it were checked. The author-hosted Markov reference returned a fetch error during this pass, so this review does not claim to have independently inspected that PDF.

### C06: mass-directed interval and constants

After reflection, write the selected triple as `0<c<1` with masses `u<=v,w>0`. For `t<c`, `K<=ut`, giving

`k_q/K >= min(1, v(c-t)/(ut)) >= min(1,(c-t)/t)`.

For `t>c`, write `Delta=t-c`. Then

`min(v Delta,w(1-t))/min(ut+v Delta,w(1-t)) >= v Delta/(ut+v Delta) >= Delta/(c+2 Delta)`.

The comparison `0<=K-H<=k_q+k_p` follows from increasing one entry of a minimum at a time. It is valid even as `w` tends to zero. The proof's use of `H<=ut`, rather than a positive lower bound on `H(c)`, prevents a hidden dependence on `w`.

Candidate hierarchies imply both `p_L,p_R>=Rq`, hence `q<=Q/(2R)<=T/(2R^2)`. They also imply `S=p_R+q<=2T/R`. With `epsilon=16/R<=1/8`, the outside mass is at most

`[(1+2epsilon)/epsilon]*(2T/R) <= 5T/32`.

Subtracting the kernel-comparison error leaves at least `53T/64` of `Hg` in the central interval. Even using only `3T/4`, its length bound `2epsilon c` and height bound `u(1+epsilon)c` give the claimed weaker peak `T/(4epsilon u c^2)`.

The comparison interval `E=[c/4,c(1-2epsilon)]` has length at least `c/2`, lies strictly to the left of the peak interval, and satisfies `k_q>=2u epsilon c`. The extrapolation distance is at most `3epsilon c`. Thus the exponential cost is at most `exp(sqrt(24) r sqrt(epsilon))`, bounded by `exp(20r/sqrt(R))` since `4sqrt(24)<20`. Markov mass then gives the lower bound `q >= T exp(-20r/sqrt(R))/(32r^2)`. No gap or mass lower bound remains.

Under the posterior-coordinate change `x=B+L_0 t`, the generator is `phi(B+L_0 t)` and its curvature is `L_0^2 g(B+L_0 t)`. Therefore every selected-triple cost is unchanged. This rescaling is distinct from conditional renormalization of masses, which the proof correctly avoids.

Finally, with `z=r/sqrt(R)`, the implicit bound gives `log(R/16)<=20z+2log z<=22z`. For `R>=256`, `log(R/16)>=log(R)/2`, so `sqrt(R)log(R)<=44r`. The cases `R<=r`, `R<256`, and `R>=256,R>r` indeed cover the advertised explicit upper bound.

### C08: exact restriction, ties, and dependencies

For a triple flat optimum, a cheapest adjacent edge either lies inside the triple, misses it, or meets exactly one endpoint. In the latter two cases one constituent adjacent pair of the triple is disjoint from that edge. The replacement cost is at most the triple cost because the other constituent pair is no cheaper than the globally cheapest edge, and the two adjacent kernels have disjoint interiors. These statements remain true at ties.

For two disjoint pair cells, any cheapest edge other than the bridge between them either equals a cell or is disjoint from at least one of them. Replacing the other cell by that edge gives compatible flat optima. If the edge meets both, adjacency forces exactly four consecutive original states. This is a complete classification under the proved contiguous flat deficit forms.

For this quartet, any partition with at most three/two cells extends with outside singletons to at most `N-1`/`N-2` cells. Its cost is unchanged using original source weights. This proves both denominator identities against the entire unrestricted partition class. Extending a whole compatible pair proves domination; reversing that extension for an arbitrary global hierarchy is neither justified nor claimed.

There is no circularity between the Phase 10 reduction and analytic upper estimate: `model.tex` proves contiguous flat optima and the triple inequality directly; `quartet_reduction.tex` uses those elementary facts only. The reproduced quartet analytic proof may therefore invoke the already-independent reduction at `quartet_analytic_upper.tex:48–53`. The separate Phase 9 proof supplies its own four-state conflict argument.

For implicit bound transfer, the logarithmic derivative of `s^2 exp(-20r/sqrt(s))` is `2/s+10r/s^(3/2)>0`. Also `s(log s)^2` increases for `s>=1`. This validates transfer from the dominating quartet price.

### C09: anchor cutoff and normalization

For any two points, the global floor gives `D(uv)>=b p_u p_v (u-v)^2/[2(p_u+p_v)]`. Every anchor-touching pair therefore costs at least `b mu L^2/4=1`. A nonsingleton cell containing an anchor contains such a pair, and the Jensen decomposition implies its cost is no smaller than that pair's cost. This reasoning is independent of whether the cell is contiguous.

The entire core, of mass `lambda=1/2`, has kernel at most `lambda/2`, and integrated curvature `2+b`; hence its one-cell cost is `C<1`. A core-only candidate at either target capacity costs at most `C`, excluding anchors from every flat optimum and proving the exact denominators `lambda q_4,lambda Q_4`.

For hierarchy equality, choose a flat-optimal core fine partition and any compatible core two-cell coarsening. This achieves ratio at most `C/(lambda Q_4)`, which is at least one. Every coarse anchor merge has ratio at least `1/(lambda Q_4)`, strictly larger. A fine anchor merge cannot disappear when coarsening. Thus every optimal augmented deterministic hierarchy leaves the anchors singleton at both levels, and restriction now does give exact equality for this special construction. This addresses the possible gap between flat anchor exclusion and hierarchical anchor exclusion.

The smallest source mass may shrink with `N`, but the prescribed `L` compensates for that shrinkage. The threshold requirements `a>=b`, `lambda P<1`, `C<1`, and the original core estimates all follow from the preceding absolute endpoint threshold. For example **`r_0=2^25`** is sufficient for the proof, taking `n=floor(r/2)`. The stated coefficient follows from `n>=r/3`, `log n<=log r`, and `1/(64d)=n^2/[1024(log n)^2]`.

Writing `x=sy+t`, division of the generator by `s^2 M` gives curvature `g(sy+t)/M` and multiplies all source distortions by `1/(s^2 M)`. The interval used to define `M` is the full inverse image of the report domain `[0,1]`, not merely the source hull. The integral loss definitions in `anchor_embedding.tex:155–162` are nonnegative, at most `1/2`, and have conditional-risk derivative `(q-p) g_tilde(q)`, establishing strict properness. The excess risk has the stated Bregman orientation.

The flat upper bounds are also consistent: for `N>=5`, `s^2 M>=8` and `lambda=1/2` give `OPT_fine_tilde<=d^4/16` and `OPT_coarse_tilde<=d^3/2`. For `N=4`, the original normalization gives `d^4/8` and `d^3`. These vanish uniformly in `N`; the unnormalized anchor penalty of one vanishes under the same scaling and is not an absolute normalized penalty.

## Fresh bounded diagnostics

New code: `cross_stage_audit_work/research/weighted_top/adversarial_exact.py`.

Output: `cross_stage_audit_work/research/weighted_top/results.json` (includes source SHA-256 digests and Python version).

Reproduction from workspace root:

```sh
python3 cross_stage_audit_work/research/weighted_top/adversarial_exact.py
```

The script uses Python standard-library exact rational arithmetic, fresh set-partition enumeration, and no inherited test code. It checks all compatible at-most-budget hierarchies for each supplied finite source, including noncontiguous partitions. Its output was:

- 29 sources with `N=3,...,7`.
- 125,972 compatible at-most-budget hierarchy candidates evaluated exactly.
- 20,000 exact rational checks of the kernel comparisons, with mass ratios extending to `10^20` and locations very near endpoints/middle knots.
- Four nontrivial source instances: a deliberately conflicting quartet of price approximately `3.4590944075791215`, and its far-anchor versions at `N=5,6,7`.
- Exact equality, as rational numbers, of those four hierarchy prices; augmented flat denominators are exactly half of the core denominators.
- At-most and full-budget optimal prices agree in all checked instances; every positive-price conflict choice passes the consecutive-quartet identities and domination check.

The designed core uses the globally strictly convex polynomial `phi(t)=(t-1/2)^20+10^-8 t^2`, not the high-degree Chebyshev endpoint family. Therefore these computations stress the unrestricted partition classes, kernel comparisons, and general anchor-cutoff mechanism. They do **not** numerically verify endpoint asymptotics, exercise the upper proof's `R>=128` regime, optimize stochastic hierarchies, or prove theorems beyond the finite inputs. The asymptotic conclusions above rest on the analytic derivations.

## Remaining scope and dependencies

1. **C01 remains external to this review.** Stochastic lower bounds use the arbitrary-finite-`N` factor-two comparison, not a claim that stochastic prices equal deterministic ones. Exact deterministic embedding does not establish exact stochastic embedding. The elementary deterministic-admissibility direction provides the stochastic upper bound once flat minima are identified.
2. **Markov's inequality is an accepted classical input.** The Chebyshev extremal step has a direct alternation proof in the manuscript, and its constants were checked. No unproved project-stage theorem is needed for the deterministic proof chains audited here.
3. **Uniform constants do not mean fixed witnesses.** The generator, masses, spacing, coordinate scale, and normalization can depend on `N,r`. The proofs do not give fixed-generator equality for every `N`, a minimum mass or gap, or a positive normalized absolute-risk lower bound.
4. **Only the last two capacities are reduced to a quartet.** Neither C08 nor C09 proves the sharp degree order for arbitrary prescribed capacities or a complete hierarchy on general `N`.
5. The supplied main manuscripts state these boundaries explicitly. No out-of-scope inference was needed to validate the assigned claims.

**First-pass outcome:** no correction requested for C05/C06/C08/C09's deterministic assertions; carry the C01 dependency into the combined adjudication. No author response has been used in reaching this disposition.
