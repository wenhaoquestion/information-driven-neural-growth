# HB03 independent formal delta audit

Reviewer: `/root/hb02_formal_checkpoint`. Read-only formal-workspace review extending HB02. `CONTROL.json` was active, `STOP.json` absent, and the formal owner working. No worker messages, compiler rebuild, training, or formal-file edits were performed. Exact inspected source, registry, build and audit bytes are bound in `HB03_FORMAL_DELTA_AUDIT.json` (81 files).

## Decision and checkpoint boundary

The six new source closures are supported by the inspected original statements, actual Lean definitions and model bridges, complete final theorem types, relevant dependency proofs, and successful integrated build/type/axiom receipts. No material mathematical or source-fidelity defect was found. They support **17 complete source proofs with successful fresh same-kernel replay**, adding six to HB02's accepted eleven.

The replay completed during this review: `technical/kernel_replay.json` records exit 0 for the **31-module** run from **05:01:42 to 05:10:16 UTC on 2026-10-13**. All 32 entry-point/module source hashes match the inspected bytes, and `source_unchanged` is true. This is the same Lean kernel, not an independently implemented checker.

The owner then published `round4/checkpoints/integrated_188_525_20261013T0511Z/MANIFEST.json`, SHA-256 **`3cacca9db0c44b303ca1e5c936a1009a2e2ff1b700e3132c212cb70e65c087f6`**. I independently verified **all 234 frozen file hashes and byte lengths**, with no mismatch. All 76 overlapping previously inspected audit files match the checkpoint exactly. The source, strict-build, replay and immutable packaging stages are therefore accepted for these bytes. This is not an acceptance of later canonical changes or a full paper-content review.

Direct counts agree with the owner's status: **188 source records, 17 full proofs, 1 checked refutation, 170 unfinished**. The unfinished statuses comprise 149 unformalized records, 19 partial proofs, one empirical refutation and one pending formal counterexample. The semantic denominator remains incomplete; 525 declarations do not represent 525 original theorem closures.

## Integrated evidence checked

- The 21 previously accepted proof modules remain byte-identical to HB02. The entry point adds ten modules for this delta and imports exactly the 31 recorded stable modules. Rare-source asymptotics, duplication conjugacy and birth-step work remain explicitly excluded.
- All **36** commands in `round4/audits/integrated_20261013T050000Z/build_commands.json` record exit 0. Their logs exist. The strict aggregate build reports successful completion of 3516 jobs.
- **525/525** compiler-exported theorem types match the actual integrated type/axiom log after whitespace normalization; all declaration source hashes match the inspected module bytes. The log has 525 axiom entries. Only `propext`, `Classical.choice` and `Quot.sound` appear.
- No project axiom, `sorry`, `admit`, `native_decide`, or unsafe declaration was found in the ten new stable modules. Finite enumeration uses kernel-checked `decide`/`decide +kernel`.
- Original source-file hashes for all six reviewed records match the available source bytes. The unfinished ID list has exactly 170 lines.
- These are inspections of recorded builds and actual mathematical source, not an independently implemented proof checker or a rerun by this reviewer.
- **HB02's log-packaging gap is resolved:** all 36 referenced integrated command logs are present as hashed frozen copies, along with the new replay receipt and its log. Every source hash bound by the replay agrees with the checkpoint manifest.

## Six source closures

### F09-round3-C1: coupled finite-Adam perturbation

`OptimizerCoupling.lean` defines actual first/second moment recurrences and the variable-rate local-age Adam trajectory. Shared initial state is explicit between candidate and surrogate. Exact moment histories, the common inherited-variance coordinate in a Euclidean history vector, reverse triangle, the bias correction and positive denominator floor produce the source's `M`, `B`, `b`, `d` and endpoint sum. The quotient estimate and telescoping are derived, not assumed.

The final statement covers every finite prefix and arbitrary inherited first moment with nonnegative second moment; it adds no `beta1² < beta2`, positive-variance, frozen-feature or gradient-smoothness restriction. Zero-based indexing consistently represents source update one at index zero. `K=0` is a strengthening of the original domain.

The operational corollary defines clipping, shared-coordinate projection/zero extension, the paid first-gradient defect, exact first-step replay, and the universal residual envelope. Candidate and continuation initial states are not silently identified. This proves the conditional real-arithmetic trajectory bound; it does not establish useful smaller future residuals, floating-point correctness, or actual savings.

### F09-round3-C2: nonlinear endpoint CE enclosure

`OptimizerCoupledLoss.lean` derives global tanh Lipschitzness from its derivative, its range bound, actual affine preactivation error, and moving-hidden-feature product error. The exact surrogate class contrast produces the stated radius. Relative-logit CE is linked to ordinary log-sum-exp CE; the excluded correct class and positive constant one handle singleton class types correctly.

Both the loose source radii and the exact monotone tanh endpoint version are proved, including a comparison showing the latter are no larger. Coordinate error premises are genuine parameter-error bounds, not hidden/logit/loss conclusions. Their nonnegativity follows from the absolute-error assumptions. C2a remains part of the existing source record and receives no extra full-source count. These enclosures are conditional and do not reverse Round 3's negative practical screening result.

### F01-sharp-source-mass-thm-mass-bound: four-state source-mass upper bound

The proof constructs a real finite source model, posterior distributions, weighted centroids, KL distortion, flat minima over all partitions and complete deterministic hierarchies. KL is used with explicit support dominance; zero posterior coordinates remain allowed. The centroid identity, KL/Hellinger comparison, normalized cell mass bound, entropy perturbation and label aggregation are proved before regrouping.

The minimum pair is chosen from the actual three-cell optimum. Both compatible hierarchy candidates are constructed with actual partition/refinement relations. Regrouping handles the case where removing the source atom empties its original cell. The scalar selector treats zero optimum before division. The resulting factor is exactly `2 + 2 sqrt(3 + log(1/gamma))`, simultaneously at two and three cells. Total risk is actual centroid entropy with a proved common nonnegative baseline and actual total-risk optimum.

`Fin 4` is the documented finite indexing representation; it does not restrict the four masses or the arbitrary finite label distributions. There is no assumed good hierarchy, abstract distortion oracle, positive optimum or full posterior support in the final theorem. This closes the upper theorem, not the separate sharp lower/asymptotic or stochastic-encoding conclusions.

### F09-round4-C1: duplication logits, actual gradients and clipping identities

`NeuralGradients.lean` derives softmax residuals by differentiating actual CE, then tanh-network and nonempty batch-mean derivatives along arbitrary parameter paths. An augmented coordinate explicitly represents hidden bias and reconnects to the earlier `W,b,V,c` model. Thus the named gradient arrays are justified by derivatives rather than postulated.

`DuplicationGradients.lean` uses dependent finite copy types with arbitrary positive heterogeneous multiplicities. It proves all-input logit preservation, incoming gradient division by multiplicity, unchanged outgoing and output-bias gradients, and both weighted and ordinary enlarged norm formulas. Equality under every scalar norm function covers the clipping multiplier, including active clipping; multiplying the proved raw gradient identities by that common scalar preserves their scaling. No inactive-clipping or Adam epsilon premise is added. Full optimizer-state trajectory conjugacy remains a separate unclosed record.

### F09-structural-recourse-thm-path: exact atomic-path barrier

`StructuralAtomicFrontier.lean` defines literal single-feature insertions/deletions, arbitrary finite resident-set paths with backtracking, per-state resident cardinality, actual refitted Euclidean risk, peak over every path state and infimum over all legal paths. Count paths are derived from set changes. First-crossing and risk monotonicity bound every path; a concrete staircase support path attains the frontier. Attainment prevents reliance on a totalized infimum of an empty set.

The reciprocal finite-minimum formula is derived with positive denominators and an explicit cut/index bijection. The full-union path gives zero risk; the zero-risk characterization proves the converse width requirement. The final theorem includes attainment, both formulas, budgets above the union, the positive last gap, and exact zero-risk width threshold. It retains `m > n >= 2`, integer budgets and resident-width semantics. It does not apply to joint swaps, freely trained features, or counts of nonzero coefficients. The separate constant-time evaluation remark is not counted as part of this closure.

### F01-main-lem-enumeration: complete four-state partition enumeration

The rare-source module defines the actual binary posterior family and all six entropy-merge costs. Pair and triple identities follow from genuine centroid entropy distortion, including cancellation of intermediate entropy. Positive masses and normalized/posterior source validity are proved on an explicit sufficiently-large-parameter domain.

The partition module constructs seven distinct actual two-cell partitions and six distinct actual three-cell partitions, proves exhaustiveness and unique indices, and evaluates each actual distortion. Canonical cuts identify the cell containing state zero, so complement symmetry is removed without imposing posterior ordering. The two-cell table is a permutation of the original cost multiset; numerical equalities between costs do not erase partition multiplicity. The three-cell table has the stated multiplicities. This is complete enumeration, not proof of eventual optimal ordering or the main asymptotic prices.

## Follow-up requirements

1. Retain this frozen checkpoint and use the same complete evidence packaging for later deltas. No replay or packaging repair is needed for the audited checkpoint.
2. Continue full source obligations and semantic inventory. Neither adding scoped declarations nor these six mathematical successes establishes a trained autonomous-growth performance advantage or complete project assurance.
