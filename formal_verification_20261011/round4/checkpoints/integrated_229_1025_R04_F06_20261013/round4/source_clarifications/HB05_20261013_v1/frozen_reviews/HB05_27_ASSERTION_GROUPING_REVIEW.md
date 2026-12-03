# HB05 — independent review of all 27 semantic assertion groups

Reviewed at 2026-10-13T06:17:34.376116+00:00. All 27 original passages, retained context, the old-188 title inventory and the closest 29 complete old statements were read. No builds, owner edits or proof completion credit.

**Decision:** retain all 27 as pending source units. No exact or semantic duplicate of the compared old statements was found. Two source/interface ambiguities require explicit clarification before the affected records can close. Other records require the inherited domains and conjuncts recorded below. This is not global source completeness or a novelty determination.

## Bound evidence

- Integrated delta: `formal_verification_20261011/round4/source_deltas/semantic_20261013_v1/claims.json` — `15b3b340629356a656090903cec5a0d68fdf7fd0d9765ef707a77fff04616258`
- Corrected old188 registry: `formal_verification_20261011/round4/checkpoints/integrated_188_734_20261013T0552Z/audit/claim_registry.json` — `c6a7ad963bba0bcb7eea8a2a6df6a3592256d95ca66f3df3d84d348396909be5`
- Delta manifest: `a1ed353b8351f6d3484c4f273720c72da9d913975dfd68664a3c4fec167e2b5a`
- JSON companion preserves every source statement/hash, retained context, compared old statement/hash, per-ID verdict and required domain.

## Material findings

**G27-F1 — population regression identity.** `SRC-F09-recourse-population-realization` says a fixed-coefficient expected squared loss equals eq:model, but eq:model defines the minimum over coefficients. With m=3,n=2, y=e1+e2+e3, S={e1}, c=0, the expectation is3 while refitted risk is2. The intended bridge is valid: fixed-c population loss equals the corresponding Hilbert residual squared; minimizing both yields R_y(S). Preserve the original wording and add this explicit reviewed bridge (or an optimal-coefficient premise). Do not silently equate arbitrary coefficients with the optimum.

**G27-F2 — telescope transition model.** `SRC-F09-recourse-telescope-scope` is a boundary caveat using “requires,” not a complete sufficient theorem. Comparing accepted drops to the immediately preceding retained state does not imply A<=F0/tau if other retained transitions can worsen F: 1→2 uncounted, then2→1 accepted with tau=1, repeated indefinitely. Specify an accepted-state trajectory with no hidden increases, require nonincreasing uncounted transitions, or charge their positive variation U, giving A*tau<=F0+U. Do not classify the cautious original paragraph as a refuted theorem; clarify the prospective formal statement.

## Per-ID dispositions

### 1. `SRC-F09-recourse-population-realization`

Source: `theory_line_20261011/manuscript/structural_recourse.tex:77–77`. **clarify_model_identity**.

A population expectation bridge is distinct from the old refitted Hilbert formula. However the literal sentence equates a fixed-coefficient expectation to eq:model, which is minimized over coefficients. Require fixed-c expectation equals squared residual, then minimization equals R_y(S), or explicitly constrain c to a minimizer.

Required domain: Finite-dimensional actual dictionary span, isotropic second moment, y and features in that span; m>n>=2 for this construction; signed-basis witness normalized by sqrt(m+n-1).

Grouping boundary: Two conjuncts: expectation identity and bounded isotropic realization. Preserve both; do not inherit either from the risk algebra.

Compared with: `F09-structural-recourse-lem-risk`.

### 2. `SRC-F09-recourse-inexact-risk`

Source: `theory_line_20261011/manuscript/structural_recourse.tex:198–198`. **retain_pending**.

Uniform risk-oracle error and incomplete refitting add distinct interfaces to exact stability; they are not duplicated by the perturbation theorem.

Required domain: Uniform common event for all queried risks, epsilon>=0, positive exact gap delta with 2epsilon<delta, known structural penalty, exact old-fit baseline.

Grouping boundary: Two separate conjuncts: noisy-risk rejection robustness and inability of incomplete candidate refit to beat an unfavorable exact optimum.

Compared with: `F09-structural-recourse-prop-stability`.

### 3. `SRC-F09-recourse-barrier-evaluation`

Source: `theory_line_20261011/manuscript/structural_recourse.tex:243–247`. **retain_pending**.

The old finite minimum formula does not state convex interpolation or the floor/ceiling evaluation rule.

Required domain: Integer d=m+n-w>=1, m,n>0; domain (0,d+1), clamped optimizer in [1,d]; O(1) is real-arithmetic operation count, not bit complexity.

Grouping boundary: Convexity, continuous optimizer, discrete minimizer and declared cost are one dependent package; all must close.

Compared with: `F09-structural-recourse-thm-path`.

### 4. `SRC-F09-recourse-ce-bounded`

Source: `theory_line_20261011/manuscript/structural_recourse.tex:339–339`. **retain_pending**.

The audit assumes bounded loss; this supplies a sufficient logit condition and does not itself establish audit independence or coverage.

Required domain: Finite nonempty class set K>=1, valid true class, A>=0 and every logit in [-A,A]; log loss uses natural logs.

Grouping boundary: Core bound CE<=log K+2A; surrounding reused-holdout/clipped-objective boundaries do not create a new statistical guarantee.

Compared with: `F09-structural-recourse-prop-audit`.

### 5. `SRC-F09-recourse-telescope-scope`

Source: `theory_line_20261011/manuscript/structural_recourse.tex:343–343`. **clarify_transition_model**.

The old audit only certifies against continuation. The new source is a caveat, but comparison to the immediately previous retained state alone is insufficient if other retained transitions increase F.

Required domain: Nonnegative F, tau>0; accepted drops at least tau; every uncounted retained-state transition nonincreasing OR its positive variation explicitly charged.

Grouping boundary: Separate a valid count telescope from a failure example. The word requires in the source is not a sufficiency theorem; formal scope must choose a precise transition model.

Compared with: `F09-structural-recourse-prop-audit`.

### 6. `SRC-F01-general-delta-tradeoff`

Source: `phase4/publication/finite/manuscript/main.tex:438–447`. **retain_pending**.

A general delta(L) sequence is a larger quantified family than the old fixed square-root sequence; no duplicate. Complete sentence extraction now retains all three asymptotic conditions.

Required domain: L tends to infinity, delta>0 eventually, delta->0, log(1/delta)=o(L), delta L->infinity; same w/c/label-noise definitions and positive total-risk benchmarks.

Grouping boundary: Keep uniform/sequence-valid estimates, Pareto identification and baseline negligibility; old fixed-sequence closure cannot transfer automatically.

Compared with: `F01-main-lem-asymptotics`, `F01-main-prop-pareto`.

### 7. `SRC-F01-expected-maximum-randomization`

Source: `phase4/publication/finite/manuscript/main.tex:479–483`. **retain_pending**.

E[max] minimum is attained by a deterministic hierarchy, whereas old prop:randomized solves max[E]. These are different objectives.

Required domain: Finite nonempty hierarchy set, probability distribution, well-defined finite scores and positive benchmark denominators.

Grouping boundary: Finite expectation/minimum inequality plus point-mass attainment; do not conflate random hierarchy choice with a stochastic per-input encoder.

Compared with: `F01-main-prop-randomized`, `F01-main-prop-pareto`.

### 8. `SRC-F01-mixture-polygon-rule`

Source: `phase4/publication/finite/manuscript/main.tex:668–677`. **retain_pending**.

A general finite planar convex-hull rule extends beyond the old two-Pareto-vector formula. It computes the hierarchy-mixture objective, not the exact stochastic encoder optimum.

Required domain: Nonempty finite set of finite risk vectors, compact convex hull including lower-dimensional cases, positive benchmark denominators; all pair segments include hull edges.

Grouping boundary: Mathematical hull minimization, enumeration/code equivalence and observed agreement are distinct obligations. Retain empirical clauses as evidence, not proofs.

Compared with: `F01-main-prop-randomized`, `F01-main-lem-stoch-lower`, `F01-main-prop-stoch-upper`.

### 9. `SRC-F03-input-screening-label-cost`

Source: `phase3/manuscript/theory.tex:380–388`. **retain_pending**.

Input inspections versus purchased labels are distinct resources from the old common-batch reuse theorem.

Required domain: Fixed K coordinate tests, uniform iid X on K coordinates, m usable labels per coordinate, label-free inspection and separate fresh waiting streams; conditional sampling changes the cost.

Grouping boundary: Km purchased labels and K^2m expected inspected inputs require the waiting construction. No universal lower bound or adaptive holdout validity follows.

Compared with: `F03-theory-thm-reset-cost`, `F03-theory-thm-shared-evidence`.

### 10. `SRC-F03-neutral-action-adequacy`

Source: `phase3/manuscript/theory.tex:389–397`. **retain_pending**.

An intermediate theta=epsilon/2 witness lies outside the old exact adequacy subfamily {0,epsilon}; no duplicate.

Required domain: Original local Brier module law, epsilon>0 and valid posterior range, fixed other modules; compare full epsilon with theta-matching half epsilon.

Grouping boundary: Zero full-amplitude gain and positive half-amplitude gain; action-family adequacy must remain restricted.

Compared with: `F03-theory-thm-shared-evidence`.

### 11. `SRC-F03-initial-history-information`

Source: `phase3/manuscript/theory.tex:412–428`. **retain_pending**.

The old lemma excludes environment-dependent initial information; this explicitly adds it, plus a conditional-stream extension.

Required domain: Measurable stopped transcript/common randomized rule; initial laws P_H,Q_H; fresh iid laws P,Q independent of H under each environment; stopping/integrability or extended-KL conventions.

Grouping boundary: Initial KL term plus expected stopped new-information term; adaptive observations need conditional divergences, not the same unconditional product.

Compared with: `F03-theory-lem-stopped-kl`, `F03-theory-stopped-kl-as-finite`.

### 12. `SRC-F06-info-no-linear-lower`

Source: `phase7/manuscript/information.tex:210–216`. **retain_pending**.

Old upper/reverse-with-posterior-floor bounds do not exclude a universal linear lower bound without a floor; the rare Bernoulli family does.

Required domain: 0<p<1, X=Y~Bernoulli(p), constant coarse representation, fine X, Brier=(Y-a)^2, natural entropy.

Grouping boundary: Explicit ratio p(1-p)/h(p)->0 refutes only a positive uniform linear coefficient, not every nonlinear comparison.

Compared with: `F06-information-prop-p7-basic-bounds`, `F06-information-prop-p7-counterexamples`.

### 13. `SRC-F06-info-markov-chain-extension`

Source: `phase7/manuscript/information.tex:294–296`. **retain_pending**.

Deterministic nesting is replaced by a jointly specified stochastic degradation chain; this is a genuine extension of the old statement.

Required domain: Standard Borel common joint law Y-X-Z_T-...-Z_0; finite target for log-risk equality, finite information where subtraction/telescoping requires it, bounded real target for squared endpoint bound.

Grouping boundary: The short hypothesis field is incomplete alone. Full referenced context is retained and must be normalized; marginal pairwise graphs do not imply the needed joint chain.

Compared with: `F06-information-prop-p7-chain-budget`, `F06-information-prop-p7-basic-bounds`.

### 14. `SRC-F06-info-reveal-forget-cycle`

Source: `phase7/manuscript/information.tex:296–307`. **retain_pending**.

This explicit alternating witness violates retention and is not duplicated by the conditional-information identity itself.

Required domain: Balanced binary X=Y, Z_0 constant, odd Z_t=X and even Z_t constant on one probability space.

Grouping boundary: Odd forward gain log2, even zero, reverse forgetting cancellation, and zero final information after full cycles. Remove the leading sentence fragment only in a versioned presentation, not original evidence.

Compared with: `F06-information-prop-p7-log-forgetting`, `F06-information-prop-p7-chain-budget`.

### 15. `SRC-F06-info-common-history`

Source: `phase7/manuscript/information.tex:308–317`. **retain_pending**.

An application rule for learned encoders adds random-history conditioning and fresh evaluation; not an unconditional training guarantee.

Required domain: One common H determines all encoders, standard conditional laws, fresh evaluation independent of H in the stated source version; each conditional law satisfies the relevant base theorem domain.

Grouping boundary: Conditional application and averaging require the appropriate measurable/integrable quantities; finite/bounded-target and Jensen qualifications cannot be dropped.

Compared with: `F06-information-prop-p7-chain-budget`, `F06-information-prop-p7-fitting-gaps`.

### 16. `SRC-F06-memory-small-n-rank`

Source: `phase7/manuscript/memory.tex:194–208`. **retain_pending**.

The old theorem gives rank D for sufficiently large n. New arbitrary-n local rank r_n and ordered-data upper bound are distinct.

Required domain: d,n>=1 fixed, actual polynomial F_n on unrestricted ordered real datasets, continuous universally sufficient summary, no uncharged side information.

Grouping boundary: Maximum rank, local minor/slice injection, r_n<=min(D,n(d+1)), and raw-data storage are retained; no exact small-n classification claimed.

Compared with: `F06-memory-lem-memory-fullrank`, `F06-memory-thm-memory-dimension`.

### 17. `SRC-F06-memory-as-to-pointwise`

Source: `phase7/manuscript/memory.tex:209–221`. **retain_pending**.

Almost-sure correctness is weaker than the old universal premise; continuity and full support bridge that gap.

Required domain: Continuous encoder and finite fixed-query decoders, continuous polynomial true queries, almost-sure equality under a full-support dataset law; retain n threshold when invoking full D.

Grouping boundary: Full support alone and arbitrary fixed random seed do not suffice. For a seed reduction, its map must already be universally correct.

Compared with: `F06-memory-thm-memory-dimension`, `F06-memory-thm-memory-canonical`.

### 18. `SRC-F06-memory-hamel-borel-encoding`

Source: `phase7/manuscript/memory.tex:270–289`. **retain_pending**.

The weighted-measure/continuous-summary lower bounds do not cover ideal discontinuous equal-weight encodings.

Required domain: Fixed known finite count, real records, Hamel basis over Q with choice; integer multiplicities/equal weights. Borel coordinate encoding is general and need not be additive.

Grouping boundary: At least two constructions: nonmeasurable additive Hamel encoding and general one-real Borel encoding. Do not combine into a claimed measurable additive Hamel encoding.

Compared with: `F06-memory-prop-memory-linear`, `F06-memory-thm-memory-dimension`.

### 19. `SRC-F06-memory-affine-decoder`

Source: `phase7/manuscript/memory.tex:290–294`. **retain_pending**.

Old theorem permits arbitrary decoder for arbitrary-real-weight measures; affine decoder on equal-weight datasets is a different model, although the span consequence is elementary.

Required domain: Decoder affine in stored feature averages, universal repeated-record datasets, constants included in span and actual canonical feature independence.

Grouping boundary: The span criterion and D bound are linked consequences, not a new unrestricted additive-summary lower bound.

Compared with: `F06-memory-prop-memory-linear`.

### 20. `SRC-F06-memory-unbounded-code`

Source: `phase7/manuscript/memory.tex:369–375`. **retain_pending**.

Old compact quantitative bit lower bound does not state impossibility on the unbounded real domain.

Required domain: Fixed finite state set, fixed decoder at query (0,0), finite uniform absolute error, unrestricted real dataset domain, no free data-dependent side channel.

Grouping boundary: Finite decoded outputs cannot cover unbounded S_y. This deterministic uniform statement is not automatically a randomized expected-error theorem.

Compared with: `F06-memory-thm-memory-bits`.

### 21. `SRC-F06-memory-randomized-bits`

Source: `phase7/manuscript/memory.tex:376–391`. **retain_pending**.

Random coins and pointwise simultaneous success are additional quantifiers beyond deterministic packing.

Required domain: Uniform index on finite N-point packing; all coins independent of index; at most 2^b states; simultaneous finite-query success>=1-delta on every dataset, 0<=delta<1.

Grouping boundary: Condition on all coins, at most one success per state by 25epsilon/12epsilon separation, average and take logs. Per-query success must not substitute; free side information requires a common fixed slice.

Compared with: `F06-memory-thm-memory-bits`, `F06-memory-lem-memory-stability`.

### 22. `SRC-F06-memory-quantized-upper`

Source: `phase7/manuscript/memory.tex:392–416`. **retain_pending**.

Constructive quantization upper bound is not the old lower bound. Its matching leading order combines two directions under fixed local parameters.

Required domain: d>=1,n>=D0 and the particular realizable compact cube/section, fixed r>0, epsilon>0, simultaneous p+2 query metric; known count and declared side-information model.

Grouping boundary: Grid cardinality, coordinate error, tensor/query error, optional exact S_y and epsilon->0 leading order all remain; no dimension-uniform r or all-query accuracy claim.

Compared with: `F06-memory-thm-memory-bits`, `F06-memory-lem-memory-stability`.

### 23. `SRC-F06-memory-fourth-collision`

Source: `phase7/manuscript/memory.tex:428–437`. **retain_pending**.

The canonical equivalence does not itself exhibit two actual samples with same second moments but different queries.

Required domain: d=1,n=2, labels0, inputs(-1,1) versus(0,sqrt2); H=x^2-1 and source half-factor in G.

Grouping boundary: S_y=0,M2=1; mean H^2=0 versus1; G(1,0)=0 versus-1/2; equal replication only establishes even sample sizes.

Compared with: `F06-memory-thm-memory-canonical`.

### 24. `SRC-F06-memory-expanded-output`

Source: `phase7/manuscript/memory.tex:470–483`. **retain_pending**.

Old matrix-query sufficiency and Gaussian risk formulas do not state enlarged unrestricted empirical moment dimensions.

Required domain: Unrestricted real x,y, source canonical moments, affine feature-space dimension; gradient/loss for all B,c; fixed-n topological bounds need their own rank threshold.

Grouping boundary: Adding E[y] and E[y^2] gives D+1 and D+2 affine moments. It does not by itself reconstruct minibatches/Adam/replay or claim all small-n continuous lower bounds.

Compared with: `F06-memory-thm-memory-canonical`, `F05-theory-prop-p6-risk`.

### 25. `SRC-F06-memory-no-intercept`

Source: `phase7/manuscript/memory.tex:484–507`. **retain_pending**.

Restriction to c=0 changes the polynomial span in low dimensions; cannot infer it by removing p coordinates from the old theorem.

Required domain: d>=1 integer; H=xx^T-I, all symmetric B, unrestricted real domain; positive finite n; distinguish affine feature dimension from attainable fixed-n image dimension.

Grouping boundary: Retain d>=3 rank-one identities and D count, d=1 count2, d=2 count9. All dimension branches and polynomial independence must close before the grouped record closes.

Compared with: `F06-memory-thm-memory-canonical`, `F06-memory-thm-memory-dimension`.

### 26. `SRC-HIST-main-kl-hellinger`

Source: `manuscript/main.tex:569–576`. **retain_pending**.

A general dominated KL/Hellinger comparison is not equivalent to either hierarchy conclusion or weighted square-root-entropy bound.

Required domain: Finite normalized P,Q, M>=1, coordinate P<=M Q; common zeros contribute0 with continuous xlogx/support conventions.

Grouping boundary: Both lower and upper comparisons comprise the record. Existing lower comparison cannot close the upper logarithmic factor or the historical proof route.

Compared with: `F01-main-thm-mass-bound`, `F01-sharp-source-mass-thm-mass-bound`, `F01-sharp-source-mass-lem-entropy-lipschitz`.

### 27. `SRC-HIST-main-five-hierarchy`

Source: `manuscript/main.tex:609–638`. **retain_pending**.

The old KL factor and generic Hilbert transfer do not state this actual four-point Euclidean factors5/1 hierarchy.

Required domain: Exactly four weighted Euclidean points, positive weights, actual squared-centroid distortion, exact2/3 budgets and refinement; zero optimum included; no unit-vector restriction needed for this subargument.

Grouping boundary: Minimum-pair optimality, cluster lower bound, lighter-point move and empty-cell repair are retained. Conclude simultaneous V3=V3* and V2<=5V2*, not arbitrary dictionary compression.

Compared with: `F01-main-thm-mass-bound`, `F07-curvature-hierarchy-lem-hilbert`.

## Review limits and closure rule

No completion status should change based on this review. In particular max[E] versus E[max], hierarchy mixtures versus stochastic encoders, pointwise simultaneous randomized success versus per-query success, constructive upper versus packing lower bounds, and historical proof routes remain distinct.

Normalized hypothesis fields for some records are blank or abbreviated while saying `additional_preceding_hypotheses_possible: false`. Their full frozen sources preserve the assumptions, so this does not invalidate pending registration. The per-ID domains above must become part of a precise formal interface before closure; do not treat the short fields as self-contained.

Compound source paragraphs can remain one stable record with an explicit conjunction checklist. Closing one subclaim does not close the record. The two clarification findings should be versioned while preserving the old source and related unfinished obligations.

This per-ID report supplies the previously missing independent grouping evidence, with the two disclosed findings outstanding. It does not assert whole-corpus deduplication or that all 27 mathematics have been proved.
