# Round 4 independent source fidelity reviews

Current frozen checkpoint: 188 source records, 17 complete original proofs, 1 checked refutation, 170 unfinished; 525 declarations across 31 modules. Same-kernel fresh replay passed. The semantic denominator remains incomplete. Timestamped review passages mentioning prior module/replay counts are historical; current evidence is recorded in independent_fidelity_reviews.json. The newer 30-declaration asymptotics module is independently reviewed but pending the next integrated batch.


Historical checkpoint before the 525-declaration integration: 188 source records (179 historical + 6 mechanism + 3 orientation additions), 11 complete original source proofs, one checked refutation and 176 unfinished. Separately 294 scoped declarations across 21 modules passed strict build, actual types, standard-axiom audit, direct dependencies and fresh same-kernel replay. Semantic denominator remains incomplete.

## F01-sharp-source-mass-lem-entropy-lipschitz

complete_source_statement_faithful_and_audited; current canonical status: kernel_checked_faithful

- Read all 328 lines of the module and original source lines29–75, plus exact elaborated final types and strict build/axiom receipts. Actual source file SHA matches audited SHA.
- Finite nonempty index type, every mass positive, total mass exactly1 and both vectors coordinatewise nonnegative match the complete source domain. Explicit Nonempty excludes no positive probability vector.
- The finite xlogx-minus-qlogq definition is a mathematical entropy definition, not an assumed target. entropy_source_formula proves equality to the source ratio expression including all-zero input; entropy_nonneg and rootEntropy_zero justify the real square root and F(0)=0.
- The weighted logarithmic second moment is proved by summing the previously checked scalar inequality with actual normalized coordinates and exact mean1; it is not a gradient-bound premise. Weighted finite Cauchy–Schwarz yields the path pairing bound.
- The actual derivative is proved for the finite entropy along a positive differentiable path. An outer positive square-root regularizer handles entropy zeros without assuming entropy positivity. Segment derivative and mean-value estimates are proved, followed by separate delta-to-zero and coordinate-epsilon-to-zero limits.
- Final theorem chooses the actual minimum mass via Finset.inf_prime, proves it lies in(0,1], and returns exactly sqrt(2+log(1/min mu))*sqrt(sum mu_i(u_i-v_i)^2). No weakened constant or strictly-positive-input restriction remains.
- Nonvacuity/domain checks: arbitrary finite dimensions including singleton; u=v,constantvectors,onevectorzero,zero individual coordinates and arbitrarily small positive masses remain admissible. The proof does not assume the final inequality, entropy-zero classification, or an unproved analytic gradient estimate.
- Metadata follow-up verified: term-style theorem statement extraction now stops at its first :=, so energy_nonneg contains only its own statement. Exact compiled types and axiom output are unchanged.

- This closes only the entropy perturbation original lemma. Artificial-cell KL/Hellinger regrouping, hierarchy construction, source-mass upper theorem and sharp-order corollary remain separate.
- The audit uses Lean and its standard kernel/foundational axioms; this is not a separately implemented proof checker.

Original parser-derived statement fields are superseded by a preserved corrected JSON whose statement is exactly compiler-exported elaborated_type_output. Proof source, actual type, build and axioms are unchanged; see round4/METADATA_CORRECTION.json.

Integrated as one fully faithful original source claim at the stable 21-module/294-declaration checkpoint. Unified strict build, exported types, axioms, direct dependencies and fresh same-kernel replay passed. This does not claim a complete semantic denominator or an independently implemented checker.

## F09-finite-adam-deletion-thm-bound

complete_source_statement_faithful_and_audited; current canonical status: kernel_checked_faithful

- Read the final full module and coordinate/moment/box definitions plus original manuscript setup, theorem and proof. Final module SHA9a3983cf... includes removal of the provisional q>0 restriction.
- Disjoint sum coordinate addresses cover W,b,V,c. deletionSlice reindexes parameters,first/secondmoments,and coordinateages with the same kept-unit injection and leaves outputbiascoordinates intact. Complement-cardinality and ascending keepFromDeleted image lemmas represent every actual finite deletion set.
- adamEndpoint is the actual recursive local-age bias-corrected Adam parameter update. canonicalRadius sums source min(A,B) fromt1toK with recursive Q and the canonical initial ratio, including zero second moments. Global norm clipping is a proved sufficient coordinate bound; no final parameter box is assumed.
- All tensor bounds feed actual Real.tanh affine/preactivation/product/logit enclosures. tensorLoss_eq_source proves exact equality with source relative-logit cross-entropy. Nonempty finite empirical means are bounded by summing per-example inequalities.
- The continuation is an Adam endpoint from the original full state evaluated on the same empirical data. Candidate and continuation gradient sequences are universally quantified, so the theorem includes any common-minibatch realization without assuming frozen features or equality of branch gradients. Since the conclusion only uses the realized continuation loss, it need not assume valid moments or clipping on that branch; this is a harmless strengthening.
- The full theorem now quantifies all q,K inNat. K0 radii/endpoints are separately established; q0 rejection uses the necessary threshold direction, not the false wider-domain iff. Candidate retained-state validity matches the source initial-state domain; requiring no validity of deleted-away coordinates is a strengthening.
- The actual comparator includes eligibility, strict score improvement or score equality with narrower width. Strict lower-bound test above min(.002,.001q) proves rejection. The branch need not compute network gradients symbolically because the source theorem explicitly holds for every clipped gradient sequence.
- Final strict build and actual-type/axiom audit reviewed: both commands exit0; all19 declarations carry the frozen source hash and use only propext,Classical.choice,Quot.sound. Elaborated main type has no positive-q premise.

- No NumPy/float outward rounding, code-level execution equivalence, usefulness of the bound, empirical diagnostic validation, or 42-step initialized-state obstruction is certified.
- The real source theorem permits K0 and the final version now also covers empty deletion. The separate exact competitiveness iff requires positive q because equal-width ties are different.

Original parser-derived statement fields are superseded by a preserved corrected JSON whose statement is exactly compiler-exported elaborated_type_output. Proof source, actual type, build and axioms are unchanged; see round4/METADATA_CORRECTION.json.

Integrated as one fully faithful original source claim at the stable 21-module/294-declaration checkpoint. Unified strict build, exported types, axioms, direct dependencies and fresh same-kernel replay passed. This does not claim a complete semantic denominator or an independently implemented checker.

## F09-adam-threshold

full_nonempty_deletion_interpretation_faithful_q_zero_variant_explicit; current canonical status: partially_formalized_source_claim

- For q>0 the source exact iff and narrower-width tie are fully represented. For q=0, competitiveness under the explicitly strict/equal-narrower comparator is candidate<continuation, while Delta<=min(.002,0) admits an equal-loss same-width tie. The source prose does not explicitly state q>0.
- The full thm:bound strict-rejection conclusion is valid for allq and now proved for allq; this ambiguity affects the standalone iff prose record only.




Keep standalone original iff record open until its genuine-deletion domain is explicitly recorded/adjudicated; do not count the q>0 subtheorem as proof of an unrestricted q=0 iff.

## F09-structural-recourse-thm-exchange

complete_source_statement_faithful_and_audited; current canonical status: kernel_checked_faithful

- Read the entire796-line module, source construction/model and thm:exchange proof, supporting rational definitions, exact elaborated key types, and strictbuild/axiom receipts. The70 exported declaration records all match the unchanged modulehash and standard foundational axioms.
- The source explicitly allows the centered-standard-coordinate realization. The module constructs it in EuclideanSpace R(Fin m+Fin n): oldstandardbasis, normalizednewvectors with oldcoordinates1/sqrt(mn) and centeredauxiliarycoordinates. The unused ambient direction is harmless; span dimension is not assumed. Bothfamilies orthonormal, crossinner1/sqrt(mn), both targetrepresentations and norm²m are proved.
- True residualnorm expansion over arbitrary signed coefficient functions gives retained-old squares plus the residualized coefficientenergy. WeightedfiniteCauchy and completionofsquares give a lower bound and an explicit attainingcoefficientchoice. Normalization uses invertible scaling. Thep=n endpoint uses a fullnew representation; emptysupports and the singular fullunion are included.
- refitRisk is an infimum over actual squared Euclidean residuals, not a rational formula by definition. Attainment and equalitytomixedRisk are conclusions. residentEnergy uses oneunrestrictedsignedcoefficientfunction overanarbitraryresidentindexset; itsminimum and residentObjective_eq_infimum identifythe exact originalobjective.
- Thedictionaryfeaturemapisinjective in source domain2<=n<m, and actualvector-setcardinalityequalsindexcardinality. Everyresidentset decomposesintoitsold/newslices, so there is no hidden named-subset or count-onlyrestriction.
- Stricttrap is proved for every nonemptyadmissiblemove withnewcount<=b<n, withaniff onpositiveprices. Theendpointmove hasactualnewsubsets ofsizeb; existenceisconstructedintheiffproof. Tieatlambda=theta_b,improvementabove,and allpuredeletionstieatlambda1forb0 are explicitlyproved.
- Uniqueglobalcompactoptimum holds amongallresidentsetsfor0<lambda<m/n; the stricttrap regime inclusion isproved via theta_b<=1<m/n. Objectiveandwidthratios m/n, singleolddeletionrisk1, and zeropureadditionrisk are proved separately and together exhaustthm:exchange.
- Nonvacuity andscope: source parameterfamilym>n>=2 includes arbitrarily largem; e.g.m3,n2,b1 andpositivepricebelow3/4 satisfythepremises. Empty/fullsupports,zero coefficients,b0,priceboundary,and singularunionarenotexcluded. No sampling oroptimizerorcapacity-transferpremise isintroduced.

- At the Geometry-only checkpoint, only thm:exchange was eligible and the spectrum clause was open. The separate StructuralSpectrum review below now supplies that clause; Geometry alone still does not establish it.
- Spandimensionm+n-1, isotropicpopulationregressionrealization,conditioningcorollary,targetperturbation,fullpositiveatomicpathfrontier and from-small-startlearningremainseparateclaims.
- This is the source concrete fixed-feature dictionary family, not arbitraryneuralfeaturetraining or a universalstatementabout all dictionaries. No genericHilbertisometry/generalizeddictionary transfer isclaimed beyondtheexplicitcanonicalrealization.

Original parser-derived statement fields are superseded by a preserved corrected JSON whose statement is exactly compiler-exported elaborated_type_output. Proof source, actual type, build and axioms are unchanged; see round4/METADATA_CORRECTION.json.

Integrated as one fully faithful original source claim at the stable 21-module/294-declaration checkpoint. Unified strict build, exported types, axioms, direct dependencies and fresh same-kernel replay passed. This does not claim a complete semantic denominator or an independently implemented checker.

## F01-general-losses-prop-gen-curvature

complete_source_statement_faithful_and_audited; current canonical status: kernel_checked_faithful

- Read the entire frozen 440-line module, source general_losses.tex definitions and proposition/proof lines 220–262, and actual elaborated types. All 21 exported theorem declarations have matching source hash, strict build exit 0 and standard foundational axioms only.
- Curvature is genuine C² on the compact interval, with ordinary first differentiability on (0,1), matching preceding source context. The positive lower and finite upper ordinary second-derivative bounds are the source premises. Taylor Lagrange remainder proves the Bregman bounds; it does not assume a loss-comparison premise. This valid proof route differs from the source integral proof without changing the theorem.
- Positive cell mass and interval membership of weighted centroids are proved. The exact weighted Jensen gap equals the weighted Bregman sum by cancellation of linear terms. Summation gives m/2 and M/2 bounds for every actual finite partition into nonempty covering disjoint cells.
- Flat optima are attained minima over every partition of the specified cardinality, not given benchmark numbers. Level j represents j+1 cells. Canonical surjective labels produce an explicit legal partition at every cardinality and an inhabited complete hierarchy type.
- The hierarchy space contains every nested chain through cardinalities 1,...,n. In a finite partition, one-step refinement with cardinality increment one splits exactly one cell into two; reversing the chain is exactly a complete binary-merger hierarchy. Child orientation has no effect on costs. Thus this source-faithful representation excludes no legal source hierarchy and admits no extra merger step.
- The supremum is the actual maximum over any nonempty selected cardinality set, and the outer minimum is over all complete hierarchies using that same source and levels. Pointwise bounds imply optimum, normalized ratio, maximum and minimum comparisons; coefficients are exactly m/M and M/m. No four-state or cardinality-{2,3} restriction remains.
- The positive squared-error optimum premise matches the source positive-optimum domain; phi positivity is derived. Probability normalization is present, though the homogeneous inequalities need less. Source continuity and convexity outside the interval can be omitted because the proof uses only the interval. No conclusion about total risk or neural width follows.
- Nonvacuity is proved by the actual quadratic generator, equal-mass two-state source with posteriors 1/4 and 3/4, and exact one-cell squared-error optimum 1/16. The hierarchy type is constructively inhabited independently of this witness.

- Only the bounded-curvature proposition is closed. The divergent endpoint-slope theorem, sharp endpoint logarithmic rate and unrelated general-loss conclusions remain separate.
- An empty selected-level set has no source-defined maximum ratio; the nonempty requirement states the implicit domain of that expression. Zero flat-optimum levels are deliberately excluded from ratios but partition and optimum inequalities cover them.
- No program-execution or floating-point correspondence is certified; the mathematical index set is Fin n up to arbitrary finite relabeling.

Original parser-derived statement fields are superseded by a preserved corrected JSON whose statement is exactly compiler-exported elaborated_type_output. Proof source, actual type, build and axioms are unchanged; see round4/METADATA_CORRECTION.json.

Integrated as one fully faithful original source claim at the stable 21-module/294-declaration checkpoint. Unified strict build, exported types, axioms, direct dependencies and fresh same-kernel replay passed. This does not claim a complete semantic denominator or an independently implemented checker.

## F09-structural-recourse-lem-risk

complete_source_statement_faithful_and_audited; current canonical status: kernel_checked_faithful

- Read all 237 lines of StructuralSpectrum.lean, exact source lemma and proof, Geometry risk definitions and bridge, and actual elaborated types. All 15 exports match the frozen source hash and have strict build plus type/standard-axiom audit exit 0.
- The selected matrix is defined as actual inner products of the previously reviewed concrete old/new Euclidean vectors on subtypes of arbitrary selected supports A and P. Equality to an identity-diagonal, constant-cross-block matrix is proved from orthonormality and actual cross inner products.
- A proved rank-two factorization reduces the characteristic polynomial to a concrete 2 by 2 matrix. Polynomial equality, complete factorization, and root multiset explicitly account for a+p-2 copies of one and one copy of each exceptional root 1±sqrt(ap/(mn)). These are algebraic multiplicities of the actual selected Gram matrix, not merely candidate eigenvectors.
- The actual linear map HasEigenvalue iff follows from its characteristic polynomial. Both nonempty supports are exactly the mixed-spectrum source domain; the a+p=2 case correctly omits the eigenvalue one. Pure-family matrices, including the empty matrix, are identities with the correct all-one root multiset.
- The full-union singular endpoint has exactly roots 0 and 2 and m+n-2 copies of one. No positive-definiteness premise excludes this source endpoint.
- The joint final theorem uses the proved actual arbitrary-signed-coefficient minimum from Geometry and the spectrum theorem. mixedRisk has the source rational expression; Lean division by zero gives zero at the sole full-union zero denominator, agreeing with the stated convention. The existing mixed_equals_deletion identity supplies the equivalent deletion-count expression and covers p=n with zero risk.
- All source m>n>=2, arbitrary support subsets and both empty/pure/mixed/full endpoints are included. A concrete nonempty source domain, such as m=3,n=2 with one old and one new feature, has exceptional values 1±sqrt(1/6); no impossible consistency premise or assumed spectrum/risk is used.

- This closes the original risk-and-spectrum lemma together with the already reviewed Geometry bridge; it does not close the distinct conditioning-budget corollary, target perturbation, span dimension, isotropic population realization, or atomic positive-risk frontier.
- The canonical Euclidean realization is the source construction. No full arbitrary-Hilbert-isometry theorem or neural-learning transfer is claimed.

Original parser-derived statement fields are superseded by a preserved corrected JSON whose statement is exactly compiler-exported elaborated_type_output. Proof source, actual type, build and axioms are unchanged; see round4/METADATA_CORRECTION.json.

Integrated as one fully faithful original source claim at the stable 21-module/294-declaration checkpoint. Unified strict build, exported types, axioms, direct dependencies and fresh same-kernel replay passed. This does not claim a complete semantic denominator or an independently implemented checker.

## F09-round3-C4

complete_source_statement_faithful_and_audited; current canonical status: kernel_checked_faithful

- Entire final EndpointSelection module and original interface definitions/C4 passage were read. Actual sample SE is the Euclidean norm of the centered gain vector divided by sqrt(N(N-1)), with a proved explicit squared-sum formula.
- Centering linearity, exact norm-square identity and contraction are proved, followed by reverse triangle. The SE error bound is derived from every valid per-example interval and the actual norm of coordinate radii; it is not supplied as a hypothesis.
- The exact source Flow/Fhigh formulas retain max(0,S-kappa). Mean monotonicity and SE bounds give interval containment for the actual growth statistic. Strict growth >.002 and weak deletion <=.002 are proved with correct equality rejection/certification.
- All real finite vectors on N>=2, simultaneous interval validity, and central forecasts within the intervals match the source statement. The latter assumption is in the final signature even though the stronger error proof does not need it. No concentration, independence, future-gradient or future-curvature property is assumed or inferred.
- Nonvacuity includes equal point intervals and constant gains; the bound is zero when actual and forecast losses agree. Projection of a forecast into a valid interval is an optional construction note, not an extra claimed branch of the theorem. No invalid interval is repaired by this result.

- Conditional endpoint interval/selection theorem only; no empirical usefulness, validity of prefix curvature estimates, neural reachability, numerical execution, or downstream/test guarantee.
- The exact C4/C5 statement passages are preserved at the final round3 interface hash. Earlier unpreserved whole-file interface variant is not claimed verified.



Integrated as one fully faithful original source claim at the stable 21-module/294-declaration checkpoint. Unified strict build, exported types, axioms, direct dependencies and fresh same-kernel replay passed. This does not claim a complete semantic denominator or an independently implemented checker.

## F09-round3-C5

complete_source_statement_faithful_and_audited; current canonical status: kernel_checked_faithful

- Entire final EndpointSelection module and original interface definitions/C5 passage were read. endpointScore is actual empirical mean plus integer width/1000. sourceEligible explicitly distinguishes always-eligible continuation, growth >.002 using actual mean-minus-half-SE, and deletion <=.002.
- The proof constructs an attained minimum of completed.filter eligible from a completed eligible continuation; minimality of the selected branch is not a hypothesis. completed is included in the original finite menu and the selected branch is returned with menu membership and actual eligibility.
- For every discarded branch, the proof requires either sound ineligibility or its actual interval lower score at least the exact score of an already completed eligible incumbent minus epsilon. The existential incumbent is allowed to differ by branch. Simultaneously valid lower bounds and the final completed minimum transfer every historical discard threshold without summing epsilon.
- The final source_controller_regret constructs nonemptiness of the complete original eligible menu and concludes selected score minus its actual Finset.inf' minimum is at most epsilon. Thus local score regret, not merely an abstract ordering surrogate, is formalized.
- The source callback may use any sound eligibility certificate; no C4 validity is assumed without its interval premises. Finite completed endpoints are mathematical inputs, matching the conditional theorem: no runtime or optimizer execution verification is claimed.
- At epsilon zero the score result becomes exact optimality; exact branch identity in ties remains deliberately unclaimed. Later trajectories and population/test performance remain outside scope. The continuation-only menu and menus with validly dominated discarded branches show the premises are consistent.

- Conditional endpoint interval/selection theorem only; no empirical usefulness, validity of prefix curvature estimates, neural reachability, numerical execution, or downstream/test guarantee.
- The exact C4/C5 statement passages are preserved at the final round3 interface hash. Earlier unpreserved whole-file interface variant is not claimed verified.



Integrated as one fully faithful original source claim at the stable 21-module/294-declaration checkpoint. Unified strict build, exported types, axioms, direct dependencies and fresh same-kernel replay passed. This does not claim a complete semantic denominator or an independently implemented checker.


## Newly reviewed modules awaiting canonical integration

### F09-round3-C1 — OptimizerCoupling

complete_source_statement_faithful_and_audited

- Read the entire module, original R3-C1 interface, source proof and surrogate construction, and all25 compiler-exported types. Source and actual audit hashes agree; strict build/type audit both exit0 and only standard foundational axioms occur.
- The actual first/second moment recurrences and variable-rate local-age Adam parameter recursion are defined, not abstract error sequences. Zero-based Lean step t corresponds to source step t+1. Finite-prefix residual hypotheses cover exactly the updates used; no future beyond K premise is imposed. K=0 is a harmless strengthening of the source K>=1 domain.
- The exact M and B weighted histories, bias-corrected b, actual surrogate denominator and max of inherited-variance floor with Dtilde-b reproduce all source formulas. The common inherited variance component is included in the Euclidean history norm, and cancels between streams. Actual reverse triangle and positivity prove every moment, variance and denominator bound before quotient comparison and telescoping.
- The final endpoint sum has exactly eta/(1-beta1^(age+t+1)) times M/d plus |mtilde|b/(dDtilde). Rates may vary with time. Each candidate coordinate has its own inherited age and theta/m/v, shared only with its surrogate. Continuation/candidate initial equality is never assumed.
- No beta1^2<beta2, positive variance, m0-v0 consistency, network smoothness or frozen-feature restriction is added. Epsilon>0 handles arbitrary m0 with v0=0; finite real residuals automatically imply their nonnegativity from abs<=rho.
- Actual standard global Euclidean clipping equals the source formula including the zero vector. Shared/deleted/new coordinate sum types implement the actual projection and zero-extension; its norm contraction is proved. Both raw candidate and raw continuation arrays are clipped before the map/replay construction.
- The paid first candidate gradient anchors the replay exactly; the first residual and actual first Adam update agree. Later universal residual G+|gtilde| is derived from actual clipped coordinate bounds, then the full endpoint sum is instantiated. This is a conditional real-arithmetic trajectory result, not a predicted smaller residual from observed prefixes.
- Nonvacuity includes arbitrary inherited m with zero v and positive epsilon, zero residual streams with exactly zero radius regardless of shared trajectory movement, and actual finite coordinate sets. No target perturbation inequality or clipping contraction conclusion is assumed.
- Only the exact registered R3-C1 conditional theorem and source surrogate instantiation are complete; the separate paper aside that raw-gradient clipping is nonexpansive is not proved here and is not required for these statements.
- No floating-point replay, learned future residual certificate, code-level persistent-ID reordering, neural gradient formula, useful interval width or downstream performance guarantee is asserted. The distinct new Round4 conjugacy claim F09-round4-C1 remains pending.
- This module is outside the completed 21-module294-declaration replay until the next root integration. Original source count and completion totals are unchanged by this review.

Eligible for full registered source C1 closure after stable unified build/type/axiom/dependency integration; current 21-module replay does not cover this new module.

### F01-sharp-source-mass-thm-mass-bound — FourStatePartitions

scoped_statement_faithful_and_audited

- Read all module lines, every actual export and all seven requested interface statements against the source mass-bound proof. Both strict build and type/axiom commands exit0; all13 exports have the frozen source hash and standard axioms.
- pairPartition constructs an actual Finpartition on Fin4 from the pair and complementary singleton cells. Its exact parts formula, three-cell count and pair-refinement iff are proved; no abstract partition existence is assumed.
- Every actual three-cell partition is proved to be exactly a pair partition. Every two-cell partition has an actual three-cell refinement. Equal-cardinality refinement implies equality by a constructed surjective cell map and finite bijectivity; the implemented theorem is scoped to Fin4, not claimed generic over arbitrary source cardinality.
- complete_from_middle constructs all four levels [top,Q,R,bottom] with actual cell counts1,2,3,4 and all refinement relations. This is exactly the finite hierarchy type already independently reviewed in GeneralLossCurvature.
- The actual two cells containing a cross pair are proved exhaustive. Regrouping constructs a two-cell partition compatible with the chosen merged pair; if the removed cell has a nonempty remainder its parts are exactly {S.erase i,insert i T}. In the empty-remnant case it proves the moved cell is the whole source and constructs a pair-versus-complement coarsening.
- The empty-remnant witness does not pretend an empty cell remains in the partition. Its later distortion comparison still requires the independently proved monotonicity/aggregation argument. No cost or posterior hypothesis belongs in these combinatorial statements.
- Nonvacuity is explicit: distinct indices exist in Fin4, the complement of a pair has exactly two elements, and the constructed pair/cut partitions satisfy all membership/nonempty facts.
- These are faithful scoped combinatorial dependencies of the mass-bound proof, not a proof of the source-mass theorem. Analytic entropy/KL equality, centroid minimization, Hellinger cost, mass orientation, regrouping distortion, attained flat optima, zero-optimum cases, exact factor and baseline-risk transfer remain separate composition obligations.
- The source uses an arbitrary four-element index set; Fin4 is a canonical finite representation. Any future full closure must account for relabeling or state that mathematical equivalence explicitly. No neural-width consequence follows from this partition construction.
- No original completion credit; current 21-module replay excludes this helper until next unified integration.

Scoped auxiliary proof components only. No original source claim closure from this module.

### F01-sharp-source-mass-thm-mass-bound — full constructed composition

Complete source statement fidelity passed; canonical integration pending.

- Read all540 lines of FiniteKLDistortion, all387 lines of SourceMassHierarchy, the separately reviewed full FourStatePartitions module, original sharp_source_mass theorem/proof and main.tex source model definitions. All74 audit exports agree with current source hashes and actual compiler types; all strict builds/type audit exit0, standard axioms only.
- The finite source is canonically indexed by Fin4; an arbitrary four-element source alphabet can be relabeled bijectively without changing any finite sum, posterior, partition cardinality, refinement relation, or risk. This mathematical indexing equivalence is the representation translation; no dimension or neuron-width consequence is asserted.
- IsDistribution permits every posterior coordinate to vanish. Actual cell centroids are proved normalized/nonnegative and support-dominating for every member. Real-valued KL is interpreted only on this derived dominance domain; no false finite KL claim for unsupported predictions or global Real.log0 convention is used.
- The xlog centroid distortion equals the actual weighted KL cluster objective. Its centroid decomposition/minimization and nonnegativity are derived; KL>=squared Hellinger includes zero coordinates under proved support dominance. The logarithmic-loss source definitions, not an assumed abstract cost, are used.
- Normalized cell masses have the required source gamma lower bound. Exact label entropy identity feeds the independently reviewed entropy perturbation; finite Cauchy-Schwarz/root triangle aggregates labels. Replacing one posterior is an explicit artificial array, not a probabilistic encoder assertion.
- The artificial cell is evaluated at the old centroid with the smaller mass at most the larger, deriving its2A_T bound. The actual pair KL cost dominates the weighted Hellinger square, deriving a*He²<=2r. These prove the enlarged-cell square-root bound without assuming the analytic comparison.
- Actual finite minima range over every legal partition with exactly j+1 nonempty cells and are attained. Every three-cell partition is a pair merge; minimum_pair_exists chooses a genuine optimum pair and orders its masses. Both complete hierarchy candidates are constructed through actual partitions and refinement.
- Cross-cell regrouping handles both a surviving source cell and the empty-remnant whole-source case. Removing an atom and refinement monotonicity follow from actual centroid minimization; the latter case constructs a valid two-cell coarsening and bounds it by whole-cell distortion.
- The selector branches on r=0 before division and obtains t<=2A, including A=0. For r>0, the proof derives r<=A and positivity before quotient balancing. The simultaneous factor is exactly2+2sqrt(3+log(1/gamma)); no weakened order-only statement replaces it.
- Total risk is the actual sum of cell masses times centroid Shannon entropy. Its exact common baseline identity, baseline nonnegativity and actual total-risk flat optimum are proved. One constructed hierarchy satisfies both D and R at both intermediate levels.
- Nonvacuity includes uniform source masses and gamma<=1/4, identical posteriors giving zero excess optimum, deterministic posteriors with zeros, and positive-cost distinct posteriors. No preconstructed hierarchy, pair cost, distortion comparison, nonzero optimum or full posterior support is a main-theorem hypothesis.
- This closes only the registered four-state source-mass upper theorem upon unified integration. Sharp worst-case order requires its distinct matching lower/asymptotic and stochastic admissibility arguments; no corollary closure follows automatically.
- The source target alphabet is finite and the theorem permits arbitrary finite labels. It does not claim continuous-target extension, neural architecture width, empirical training behavior or numerical implementation verification.
- Fin4 relabeling is documented as the mathematical representation equivalence; no separately named transport theorem is claimed. The current21-module294-declaration fresh replay does not yet include these new modules.

### F09-round3-C2 — actual nonlinear endpoint bounds

Complete source statement fidelity passed; canonical integration pending.

- Read all277 module lines, source R3-C2/C2a interface and original nonlinear interval proof. All14 actual exports match the frozen source and authoritative statement types; strictbuild/typeaudit bothpass, standard axioms only.
- Actual tanh derivative gives global1-Lipschitz; tanh range gives the loose min(q,2) hidden error. The true hidden magnitude min(1,|Htilde|+eH) is derived from the real affine preactivation error, not supplied externally.
- All W,b,V,c coordinate errors feed actual moving nonlinear network logits. The product decomposition retains the exact surrogate outgoing class contrast, yielding the source R=sum(eH*|Vtilde_k-Vtilde_y|+hmax*(EV_k+EV_y))+Ec_k+Ec_y. Direct logit-coordinate radius from the proof is also proved.
- Actual standard logsumexp CE equals relative-logit CE via the existing proved gapCE adapter. Incorrect classes use univ.erase y, the positive constant1 handles singleton class sets, and positive exponential sums justify log monotonicity. Both exact source lower and upper formulas hold for arbitrary input rows; applying the universally quantified theorem to each gate row gives the stated simultaneous per-example conclusion.
- Finite types permit arbitrary feature/hidden/class cardinalities; supplying y ensures a valid nonempty class type. Coordinate radii nonnegativity follows from abs(error)<=radius, so omitting a separate nonnegative-radii premise is a strengthening. No final hidden, contrast or CE interval is assumed in either full theorem.
- C2a independently derives true hidden membership in monotone tanh endpoints, then endpoint maxima for absolute distance and magnitude, and composes the identical class-contrast CE proof. The separate exact-radii<=loose lemma establishes the claimed tightening. It remains a scoped implementation corollary under the existing C2 record, not an added original-count credit.
- Nonvacuity includes identical networks/zero radii giving exact loss intervals, empty hidden collections, one class with CE0, signed arbitrary inputs and nonzero hidden motion. No same-optimizer-stream premise, conditional future-gradient estimate or frozen feature model is introduced.
- This proves real-arithmetic nonlinear endpoint enclosures conditional on simultaneous actual parameter bounds. C1 is a proved way to supply those bounds but is not an intrinsic C2 hypothesis; no learned residual/curvature certificate, narrowness/usefulness, floating-point outward rounding or runtime correctness follows.
- C2a has its exact separate source passage and declaration mapping; the historical old whole-interface variant is not claimed verified. Current21-module294-declaration replay excludes this new module until next unified integration.

### F09-round4-C1 — actual neural derivatives and duplicate clipping

Complete source statement fidelity passed; canonical integration pending.

- Read entire NeuralGradients and DuplicationGradients sources and the exact Round4 C1 interface/canonical proof including clipping conventions. All19 paired compiler exports carry the frozen source hashes and standard axioms; both strict module builds and actual type/axiom audit exit0.
- Actual log(sum exp)-correct logit is differentiated by the chain rule after proving the exponential sum positive. Softmax residual is derived as the CE derivative, not supplied as a gradient oracle. Actual tanh derivative gives1-tanh².
- For every differentiable finite parameter path, network_crossEntropy_hasDerivAt derives the complete incoming, outgoing and output-bias gradient pairing. Arbitrary coordinate directions identify the actual coordinate partial derivatives. The explicit augmented input/weight bridge recovers the prior W,b,V,c tensor logits and includes hidden bias with input coordinate1.
- Finite nonempty batch meanLoss differentiation sums those actual per-example derivatives and divides by the real batch cardinality. Labels are actual class indices, hence nonempty class domain is guaranteed on a nonempty batch. No softmax-gradient or complete-batch-gradient identity is a premise.
- Copies r is an actual dependent sigma type with r_j positive finite integers; each incoming vector is copied and each outgoing row divided by its own r_j. The finite logit sum proves equality for every input, beyond the specific batch. Arbitrary heterogeneous counts, bias coordinates and empty hidden collections are represented.
- Actual shared-batch gradients obey incoming/r_j, outgoing unchanged, outputbias unchanged. These follow from the derived gradients and logit equality, not assumed scaling. Weighted squared norm explicitly uses r_j on incoming coordinates and1/r_j on outgoing ones with outputbias unchanged; its square root equals the full original flattened Euclidean norm.
- Universal equality under every scalar norm function includes both real clip min(1,G/norm) with its zero convention and implementation-style max(norm,1e-300) floor. Multiplying the derived coordinate scalings by this common scalar gives the same clipped scalings. No inactive-clipping restriction or epsilon assumption enters C1.
- The ordinary enlarged Euclidean squared norm is separately proved with1/r_j incoming and r_j outgoing contributions; equality of ordinary clipping multipliers is not asserted. Positive definiteness of the weighted norm on all arbitrary wider arrays is not needed as a hypothesis to the restricted norm identity.
- Nonvacuity includes r_j=1 identity replication, true r_j>1, nonzero gradients, zero gradients and common norm functions with active clipping. No final trajectory equality or loss improvement is a C1 conclusion.
- This closes only the exact C1 duplicate logits/actual-gradient/clipping statement after unified integration. Complete inherited-state optimizer conjugacy C2 and ordinary-Adam counterexample C3 remain separate source records.
- The mathematical finite real network, augmented tensor representation and exact derivatives are verified; source NumPy array execution, floating-point arithmetic/roundoff, metadata, serialized persistent IDs and full code equivalence are not claimed.
- The current21-module294-declaration fresh replay excludes these newly audited modules until next unified integration.

## Atomic path frontier — 2026-10-13T05:00:07.262382+00:00

Full source theorem `F09-structural-recourse-thm-path` passes independent statement review against `lean/Project/StructuralAtomicFrontier.lean` (`d63597d4a89383a4e1763250ed425725097c823bfaeecbfc22a1072d04dd7e59`). All35 compiler-exported declarations and strict build pass. The proof uses actual support sets and the actual Euclidean refit-risk minimum, proves a lower bound for arbitrary backtracking paths, constructs a legal attaining staircase/union path, derives the positive reciprocal finite-minimum formula, and proves the exact last-gap value and zero-risk width iff. No optimality or final barrier inequality is assumed. Full closure awaits the next unified evidence integration.

The separate O(1) floor/ceiling evaluation remark remains a staged unproved obligation. This theorem does not describe joint swaps or freely trained neural features.

## Actual rare-source partition enumeration — 2026-10-13T05:01:56.190278+00:00

`F01-main-lem-enumeration` passes full original statement review. The two modules prove actual source validity, binary KL/entropy cell identities, exact pair/triple costs, and bijective enumeration of all7 two-cell and6 three-cell partitions. Table order is a permutation of the source multiset with multiplicities preserved. Both strict builds and all64 exported type/axiom checks pass; full closure awaits unified evidence integration.

The separate three leading limit clauses and conditional flat-three optimizer result remain scoped components. No complete asymptotics, deterministic/stochastic price, or sharp-order result follows from enumeration alone.

## Six actual rare-source costs and baseline — 2026-10-13T05:10:20.733714+00:00

`F01-main-lem-asymptotics` passes independent full-source fidelity against `lean/Project/RareSourceAsymptotics.lean` (`f3c091b94b2a398b475a81476d4d947e09ed1e8636b60eb4d606a0a92afba95a`). The premise-free main theorem proves all six source equivalents/limits and the actual irreducible entropy baseline little-o for the full real-parameter limit. The proof derives positive domains, logarithmic rates, entropy remainders, correct near/far/triple label-mass scales, removed-entropy bounds, and the actual monotonicity bound0<=u-q<=wlog2. All30 actual type/axiom checks and strict build pass.

This module is pending the next unified integration after the525-declaration checkpoint; canonical mappings remain unchanged. Flat-optimum uniqueness, hierarchy Pareto comparison and deterministic/stochastic main prices remain separate obligations.

## Full network-generated optimizer conjugacy — 2026-10-13T05:19:39.236102+00:00

`F09-round4-C2` passes full original statement review against `lean/Project/DuplicationConjugacy.lean` (`795b880bad6334a838d1d6faf36ccc1eb1bf6808e02121800804d8276676fb23`). All29 exported type/axiom checks and strict build pass. Independently defined actual-network trajectories satisfy the complete parameter/moment/local-age embedding under the source custom epsilon/rate rules and weighted clipping; injectivity and all function/loss/prediction observations are proved. Positive epsilon covers zero states, and the zero-epsilon extension retains the true positive-denominator premise. The shared norm-floor convention is also covered.

This is a real mathematical optimizer theorem, with no floating-point or ordinary scalar-Adam equivalence claim. Closure awaits the next unified integration after the immutable525-declaration checkpoint.

## Exact newborn Adam coefficient and historical source-mass conclusion — 2026-10-13T05:28:05.004832+00:00

`F09-round4-B1` exact Adam statement passes the paired BirthStep/FrozenBirthLoss review: arbitrary old logits, actual gradients, full clipping convention, fresh local-age update, zero outgoing update, true frozen-old CE derivative, support-count bounds and epsilon limit, including newborn blocks. All34 strict/type/axiom checks pass. The separate fixed-norm SGD singular-direction maximizer remains staged and unproved; no full inherited-state derivative or finite-step decrease is inferred.

`F01-main-thm-mass-bound` passes its exact original conclusion via SourceMassCorollaries, with actual complete hierarchy and zero optima. The old853-line manuscript’s KL/Hellinger and Euclidean five-hierarchy proof remains distinct and pending. Both modules await next unified integration; accepted checkpoints are unchanged.

## Complete actual hierarchy Pareto value and scoped deterministic limit — 2026-10-13T05:29:26.800496+00:00

`F01-main-prop-pareto` passes full original review against RareSourcePareto (`ec7a7493…`). All36 declarations pass strict/type/axiom audit. The proof derives eventual order, actual flat minima, dominance over every complete hierarchy, both attaining frontier hierarchies, endpoint ratios and actual minimum. No frontier or optimum comparison is assumed in the final theorem.

RareSourcePriceLimits (`2dde518c…`,9 audited declarations) proves the exact deterministic total-risk asymptotic and divergence for that actual minimum. It is a scoped component of `F01-main-thm-main`; stochastic, excess-risk and unique-optimum clauses remain separate. Both additions await unified integration.

## Ordinary Adam duplication witness — 2026-10-13T05:31:18.321625+00:00

`F09-round4-C3` passes full exact statement review against OrdinaryDuplicationWitness (`3e8362d0abd692bcc8bb8573609d4216c80d3e48435b0a70c6801c567f4329a2`). All35 declarations pass strict/type/standard-axiom audit. The explicit network derives true gradients, nonzero coordinates, inactive ordinary clipping, positive zero-epsilon denominators, independent same-optimizer updates and the exact logit departure. The separate finite-epsilon incoming mismatch is also proved. No empirical or general performance conclusion is inferred. Canonical promotion awaits unified integration.

## Full randomized-hierarchy value — 2026-10-13T05:33:46.196747+00:00

`F01-main-prop-randomized` passes full source review against RareSourceMixtures (`2279c8430657689947d148ebd9b0e95bc1a987bdc233d8e8ef577da52a71894c`,6 audited exports). The full simplex over all actual complete hierarchies has a proved supporting-line lower bound and explicitly attaining law; nonempty/bounded infimum and exact asymptotic constant follow. This is max of expected risks. E[max], stochastic-channel converse, and full main theorem remain separate. Unified integration is pending.

## Actual frozen-old CE remainder — 2026-10-13T05:36:48.033402+00:00

`F09-round4-B2` passes full exact conclusion review via SoftmaxCurvature and FrozenBirthRemainder,28 audited declarations. True softmax derivatives, finite variance/range bounds, the concrete tanh second-derivative upper bound, global scalar Taylor and batch Cauchy-Schwarz yield the exact sourceH/2 eta² normpsi² remainder on the actual FrozenBirthLoss path. ArbitraryZ0, class-constantv/H0, and everyeta>=0 are retained. B1 supplies actual fresh-Adam interpretation for epsilon/alpha positive. No simultaneous old-parameter update or full refit bound is inferred. Canonical integration remains pending.

## HB04 exact-source scope correction (2026-10-13T05:49:04.652126+00:00)

The earlier full-source recommendations for B1 and B2 are withdrawn. The registered statements and hashes are unchanged. B1 includes the still-unproved fixed-norm SGD spectral maximizer. B2 includes sharp tanh supremum attainment and matrix operator-norm dependencies not discharged by the alternate scalar Taylor proof. Their main Adam/CE and remainder conclusions remain verified components, but both original records must stay partial. Historical review text above describes the earlier, now-corrected judgment. All 734 audited declarations remain accepted. See `HB04_SOURCE_SCOPE_CORRECTION.json`.


Stochastic matching construction review (2026-10-13T06:09:26.945688+00:00): PASS for the exact original existential proposition F01-main-prop-stoch-upper via explicit theta=1/2. Both actual channel entropy calculations and flat-optimum normalization are derived. The all-channel stochastic total-risk asymptotic is accepted only as a component of F01-main-thm-main. Generic fixed-theta proof passages remain distinct pending obligations. Evidence and exact hashes: pending_fidelity_reviews/stochastic_upper_20261013.json. Current canonical declaration credit is unchanged until the next unified audit.


Rare-source main theorem assembly review (2026-10-13T06:13:53.155538+00:00): PASS for exact registered F01-main-thm-main. All total-risk asymptotics, eventual unique actual flat partitions and deterministic excess-risk asymptotic are present. Complete real hierarchy/channel domains and eventual hypotheses checked. See pending_fidelity_reviews/rare_main_remainder_20261013.json. Canonical credit remains pending next unified evidence; nearby unnumbered derivations are not silently closed.


## F09-round4-O2 — 2026-10-13T06:36:44.977937+00:00

Core declarations pass independent fidelity review. Full original closure is withheld for the explicit sharp tanh supremum dependency.

Independently read the complete HessianRayleighBridge and OrthogonalBirthRemainder sources, all38 compiler-exported types, strict command receipts, and the exact registered O2 passage including its Dependencies sentence. Source hashes and standard-only axioms match; no new build was launched by this reviewer.

The full batch loss is actual mean cross-entropy of arbitrary fixed old logits plus the actual finite tanh block. The input index permits every augmented coordinate including the trained bias. All classes and all newborn directions occur in finite sums. Finite nonempty batch and class hypotheses make normalization/logarithm valid. The source orthonormal matrix is stored transposed as outgoing rows; Frame is exactly pairwise orthonormality, not a hidden desired norm conclusion.

Actual CE and tanh differentiation yields blockCurvature, then curvature_expansion is the source variance-plus-residual directional Hessian formula. Frame pairing, coordinate range and actual finite-distribution variance derive the constants1/2 and sqrt2*s. Cauchy-Schwarz and actual batch averaging give H_block with no assumed final Hessian bound.

The actual Euclidean loss is C2 on the full vectorized incoming space. HessianRayleighBridge proves that an affine-line second derivative is the diagonal of the actual second Frechet derivative; C2 gives symmetry, Riesz identifies the bounded self-adjoint operator and the Rayleigh characterization yields its norm without an extra dimension factor. newborn_block_hessian_norm therefore proves the genuine operator norm claim, not merely a scalar directional proxy.

The remainder is proved by an equivalent second-derivative Taylor inequality over [min(0,eta),max(0,eta)]. Fresh loss derivative uses actual residual moments. incoming_rotate derives GQ from actual rotated outgoing rows; positivity epsilon/alpha and nonnegative eta are retained in the final theorem. Zero gradient entries are valid. This is a fixed-old/fixed-output path throughout, with no arbitrary inherited-state finite-rate extension.

Full closure is withheld: exact statement SHA8fd5903bb1a863aa665f5220084eaf9d3cbeec4d767e64c4e6da59c1ecdb9843 explicitly includes sup|tanh second derivative|=4/(3sqrt3). The imported tanh_second_bound proves only the upper inequality. No attained point or exact supremum appears in this audited38-declaration batch; the proof owner independently confirmed that omission and is preparing a separate repair. Main theorem validity does not erase an explicitly retained source dependency.

The frame_pairing identity proves the exact norm preservation underlying output operator norm s on the source nonempty column domain. The actual Hessian expression is identified directionwise for every direction with the true Frechet derivative, rather than assumed as a smoothness certificate.

O2 remains incomplete until its explicit sharp tanh supremum/attainment dependency has independently reviewed kernel evidence. Preserve the original ID, original statement hash and all38 accepted components.

No O3 witness, old-motion remainder, executable floating-point correspondence, training guarantee or global semantic completeness credit follows.

Canonical registry/build evidence remains220 source records with734 declarations until root integrates the next stable batch.

Machine record: `round4/pending_fidelity_reviews/orthogonal_remainder_20261013.json`.


## F01-sharp-source-mass-cor-sharp-mass-order — 2026-10-13T06:36:44.977937+00:00

Full exact original statement passes independent fidelity review; next unified evidence is still required.

Independently read all498 lines of the four new modules, all39 compiler-exported theorem types, exact original corollary177–184 and proof185–191, and the original definitions of deterministic/stochastic price at main.tex199–226. All four frozen source hashes, strict build receipts and standard-only axiom audits match.

The comparison Source contains a normalized strictly positive mass vector on all four inputs, arbitrary natural targetSize, posterior probability vectors with zeros allowed, and positive actual flat total-risk benchmarks at exactly capacities2 and3. Those are the denominators in the original price definitions. Source has no lower conditional-label bound or target-size upper bound.

FiniteTargetRelabeling proves entropy, all actual partition risks, every flat benchmark, and arbitrary finite-output channel risk invariant under target equivalences. canonicalSource_preserves_risks realizes every finite target alphabet in the canonical Fin targetSize class. Thus the real suprema are over the original arbitrary finite-target domain, not an unproved cardinality truncation.

The deterministic price is the genuine finite minimum over all complete Fin4 hierarchies at capacities2/3. The stochastic price is the actual sInf over every row-stochastic3-output channel and2-output coarsening; zero entries allow unused labels. HierarchyChannels labels the actual nonempty cells bijectively and constructs the coarsening function from refinement, proving exact risk equality and real deterministic-to-stochastic inclusion.

The stochastic sInf is bounded below by proved nonnegative conditional entropy, and feasible channels are constructed from a feasible complete hierarchy. The source class is nonempty throughout gamma<=1/4: uniform source masses with constant fair Bernoulli target have baseline log2>0 and positive flat benchmarks. Hence no empty-set/default supremum convention underlies the main result.

Actual source_mass_bound yields a universal bound K_gamma for the deterministic minimum; channel inclusion gives the stochastic bound. Both sets of price values are bounded above; members lie below their sSup and the universal bound transfers to the sSup using actual nonempty witnesses. No envelope inequality is assumed as a premise.

The exact noisy rare source is an admissible member for L>=16. Its actual deterministic and stochastic prices are identified with the independently reviewed rare-family objectives, including reduction of the former four-level maximum to the exact2/3 source price. Its proved limits give a common positive lower coefficient, deterministicCoefficient/4.

rare_mass_log_inverse proves exp(-log(1/gamma))=gamma on gamma>0. Choosing gamma0=min(1/4,exp(-max(16,A))) enforces both source validity and the eventual lower-price bounds for every0<gamma<=gamma0. Upper bound K_gamma<=6sqrt(log(1/gamma)) is proved on this range. sharp_source_mass_order then supplies common positive c,C,gamma0 and two-sided bounds for both actual suprema: exactly the original Theta statement.

The construction gives a nonempty asymptotic domain and both upper/lower sides, so it is not a one-sided estimate or an existential hard-source statement substituted for a supremum theorem. No exact worst-case leading coefficient is asserted. Nearby historical logarithmic proof routes, other source sizes and neural width interpretations remain separate obligations.

Full exact corollary is faithful and locally audited; root must bind all39 declarations and their reviewed dependencies in the next unified evidence before canonical completion.

Neither a new exact asymptotic leading constant nor all-corpus semantic completeness is claimed.

Machine record: `round4/pending_fidelity_reviews/source_mass_envelope_20261013.json`.


## O2 sharpness repair resolves the historical partial finding — 2026-10-13T06:38:26.647675+00:00

The previously identified exact tanh-supremum omission is now discharged by frozen TanhSharpness SHA4ef0c0c7a2a80ed8a274d766d8f116fc4f15510c4c0264e1af817dee00e14c62. Independently read all53 lines and all6 audited actual types: actual derivatives are identified, artanh(1/sqrt3) is in the valid real inverse-tanh domain and attains4/(3sqrt3), IsGreatest proves boundedness and attainment, and sSup equals that constant. This is genuine sharpness, not only an upper bound or limiting heuristic.

Full exact registered O2, including the Dependencies sentence, is now covered by44 declarations across HessianRayleighBridge, OrthogonalBirthRemainder and TanhSharpness. The earlier partial review is retained as historical evidence at orthogonal_remainder_20261013.json; its missing-sharpness finding is resolved only by this separately audited repair.

Actual C2, exact all-direction Hessian expression, orthonormal norm-preserving frame identity, actual softmax Hessian norm, exact tanh supremum, finite-batch bound and Taylor inequality have all been independently checked. Algebraic storage transposition and an equivalent Taylor proof do not change source domain or conclusion.

Complete exact original O2 is eligible for closure only after root integrates this44-declaration group and its dependencies in unified evidence.

Old logits and outgoing frame remain fixed; no arbitrary moving-old finite-rate claim, O3 numerical witness, code/floating-point equivalence or global learning theorem follows.

B2 and B1 remain partial in their own unchanged full scopes. This tanh repair can discharge their shared sharpness component but does not supply B2 full rank-one Hessian/operator expression or B1 SGD maximizer.

Current machine review: `round4/pending_fidelity_reviews/orthogonal_remainder_complete_20261013.json`. The prior partial review remains historical; do not interpret its status as the final verdict.
