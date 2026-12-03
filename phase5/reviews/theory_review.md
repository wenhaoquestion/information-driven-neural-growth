# Adversarial theory and implementation review

Reviewed 2026-09-20 UTC. Scope: `phase5/research/ROOT_THEORY.md` T1–T4; the independent hard-threshold inequality; `phase5/code/moment_diagnostics.py`; all 128 saved raw diagnostic files and 1,024 stage records. This is internal mathematical review, not external peer review, formal verification, or a novelty assessment certifying originality.

## Verdict

The core identities, constants and inequalities in T1–T4 are correct under the stated centered Gaussian model, with fresh-block independence and signed quadratic neurons. No counterexample to the properly qualified statements was found. Complete self-contained proofs are now in `phase5/manuscript/theory.tex`, including strict threshold handling and an explicit same-batch counterexample. They compile cleanly in a six-page standalone wrapper after two pdflatex passes; no undefined references or overfull boxes remain in that wrapper. Final integrated typesetting remains the parent's responsibility.

These results are inherited or specialized Gaussian regression, spectral approximation and stochastic-approximation facts. The manuscript explicitly declines substantial originality, autonomous-growth optimality, optimal low-rank sample complexity, or equal-resource superiority claims.

## Complete reconstruction and restrictions

### T1: geometry

Expanding Gaussian fourth moments yields E[H_ij H_kl]=δ_ikδ_jl+δ_ilδ_jk. Summing against symmetric A and B gives E[q_A q_B]=2tr(AB). Noise independence and zero mean remove cross terms, giving risk σ²+2||B−A*||F² and moment E[YH]/2=A*.

Centering cannot be silently dropped: the uncentered prediction norm has the additional tr(B−A*)² term. Symmetry is substantive because q_A identifies only the symmetric part. The theorem makes no inverse claim for arbitrary nonsymmetric matrices. The minimum signed-neuron width is rank(A) by rank subadditivity and eigendecomposition; PSD-only outputs have a different feasible set.

### T2: spectral collapse

The exact invariant is a selected orthonormal set of eigenvectors of S. Residual eigenvectors with nonzero eigenvalue are orthogonal to that set and are original eigenvectors of S. Thus each update removes one remaining component. Stopping at maximum absolute eigenvalue ≤τ retains exactly |s_j|>τ.

Necessary wording: τ≥0; stop at zero; actual eigenvectors are required. Within equal signed eigenvalues any orthonormal basis works. Ties between +λ and −λ do not permit arbitrary mixing across the two eigenspaces. Intermediate rank-t truncations at ties need not be unique; full threshold outputs are unique. Explicit signed-tie, repeated-eigenvalue, singular and zero-matrix cases were checked.

The identity G_n(B)=S_n−T_n(B) is exact for every B, including adaptive B. The population replacement E T_n(B)=B is valid for fixed independent B, but its conditional use for same-sample B is false. G_n is exactly the negative matrix-coordinate gradient of L_n=(4n)^−1Σ residual². Parameter-gradient training of neural factors is a different update and cannot inherit the same trajectory by renaming matrices neurons.

### T3: variance and fresh-block contraction

I independently reconstructed c_d=(d²+9d+14)/2 and the additional 2tr(E)² term. Writing s=||X||², v=||E||F² and θ=tr E gives

- E q_E²=2v;
- E[q_E²s]=2(d+4)v;
- E[q_E²s²]=8θ²+2(d+4)(d+6)v;
- ||XXᵀ−I||F²=s²−2s+d.

Combining these identities, dividing by four and subtracting v proves the claimed centered matrix variance. Independent homoskedastic noise contributes σ²d(d+1)/4. Cross terms between independent centered observations vanish, so averaging divides variance by n.

The conditional statement requires a complete prior σ-field, with B measurable before a new block and that entire block independent of the prior. Merely saying “B is fixed” after conditioning on the same data is insufficient. Unconditional recursion assumes finite initial squared error; deterministic finite B_0 suffices and all later moments are then finite by induction.

Cauchy–Schwarz gives tr(E)²≤d||E||F²; hence κ=(c_d+2d)/n and ν=σ²d(d+1)/(4n). The geometric sum formula with denominator 1−κ is valid for κ≠1, and contraction requires κ<1. The manuscript retains the finite sum for all κ, eliminating the κ=1 singularity. For known-rank truncation, best approximation and a triangle inequality give the factor 2 in norm and factor 4 in squared error. All projection ties are allowed with a measurable convention. Unknown or underestimated rank does not satisfy that comparison.

The bound requires O(d²) fresh examples per contraction block, and the dense output can use d neurons. It therefore does not solve unknown-rank structural learning, prove dr sample complexity, or certify lower work than a fixed-factor model.

### T4: false growth

Define the surrogate explicitly as Rtilde_S(B)=2||B−S||F². At B=A*, adding λvvᵀ along the largest-magnitude eigenpair of D=S_n−A* reduces this surrogate by 2λ² and increases actual population risk by exactly the same amount. This is not a gain in empirical training loss.

Variance positivity establishes that some entry of D is a nonzero polynomial of the Gaussian sample. Its zero set is null, so D≠0 almost surely when A*≠0 and n is finite. Rank deficiency of A* does not invalidate this argument. For A*=0,σ=0 the moment is exact and there is no false growth; this case is correctly excluded. Operator/Frobenius norm comparison yields both 2V/(dn)≤E[increase] and E[increase]≤2V/n.

The rule must allow signed additions and have no positive acceptance threshold. A thresholded or audited rule may reject. Conditional on accepting any nonzero change at the true optimum it is harmful, but the unconditional expected-accepted-harm lower bound does not follow. The exact optimum is an oracle diagnostic checkpoint; it is not evidence that the controller itself learned A*.

### Hard-threshold oracle inequality

On ||S−A*||op≤b, retaining exactly |λ(S)|>2b gives

    rank(Ahat)≤#{j:s_j(A*)>b},
    ||Ahat−A*||F²≤min_r [3Σ_{j>r}s_j(A*)²+16b²r].

The rank inequality follows by singular-value perturbation. Thresholding minimizes ||S−B||F²+4b²rank(B). Comparison with A*'s best rank-r approximation gives e²≤a²+2b√(r+k)(e+a)+4b²(r−k). Applying Young's inequality twice with coefficients 1/2 cancels the k term and yields e²≤3a²+16b²r. This works for singular matrices, r=0, r=d, and b=0.

The strict threshold is essential for the displayed rank bound. Counterexample to a non-strict variant: d=1,b=1,A*=1,S=2. Retaining equality produces rank 1 while #{s_j(A*)>b}=0. The risk inequality still holds because either tie decision minimizes the penalized objective.

Any probability version must prove an operator-radius event for the actual estimator. The manuscript supplies the conservative radius sqrt(Vbar/(nδ)) for a deterministic known Vbar≥V*, using exact Frobenius variance and Markov. It does not replace unknown teacher quantities with unvalidated same-sample estimates.

## Explicit counterexample to adaptive reuse

For d=n=1,A*=1,σ=0, let H=X²−1,Y=H and choose B=S₁=H²/2. Then T₁(B)=B², so E[T₁(B)|B]=B²≠B generally. Same-sample residual correction C=B+S₁−T₁(B)=2B−B² has squared error (B−1)^4. The fresh-sample formula would be 14(B−1)². These differ almost surely except isolated values of B. Thus the independence qualification is mathematically necessary rather than a conservative presentation choice.

## Actual code and evidence audit

`audit_moment_math.py` independently reconstructs every saved estimate using direct per-sample matrix moments and manually assembled centered-quadratic regression features, without importing the runner. `theory_numerical_audit.json` records:

- 128 NPZ files, 1,024 stage records;
- four methods reconstructed at every stage;
- maximum matrix-estimate discrepancy 1.78e−15;
- maximum reported-risk discrepancy 3.55e−15;
- raw-risk expectation and fresh-bound discrepancies zero;
- maximum false-birth-risk discrepancy 1.45e−15;
- spectral signed-tie, repeated-eigenvalue, singular and zero cases passed.

The checker preserves all original result files. Its `source_sha256` identifies the current runner inspected, not the original generating source. The original execution hash is separately recoverable from `runner_snapshot.py`; see `ACCOUNTING_CORRECTION.md` in the results directory. The raw-variance identity is mathematically established and independently checked by Gaussian quadrature in the runner; the report does not treat a Monte Carlo average as proof. Tensor five-point Gauss–Hermite quadrature is sufficient here because each coordinate's polynomial degree is at most eight, below the per-coordinate exactness limit nine.

For d=8, c_d=75 and κ=91/512; the code's hard-coded constants are correct for its frozen d=8 configuration. Changing the configured d without changing that bound would make it wrong. The experimental known-rank arm is explicitly supplied r=2; actual ordinary arms receive no teacher matrix in their update equations. Teacher matrices are used to generate data, calculate exact population risk, and construct the oracle-fit false-growth diagnostic.

The label count is 4,096 observations per arm per trajectory, delivered in eight disjoint blocks of 512. All four estimators use identical labels within a trajectory. The lifted least-squares arm retains their effects in its accumulated Gram and right-hand side. Reusing that state is computational/statistical history use, not fresh label acquisition. Across σ=0 and σ=.1, seed-resetting pairs input and underlying noise draws; these are not 128 independent draws when comparing noise regimes. There are 64 independent seeds within either fixed noise regime.

## Accounting limitations and correction status

The saved original `execution.json` labeled selected arrays as `persistent_words`, mixing a matrix plus batch accumulator for some arms with only the final matrix for another. This was not an actual measurement of memory and did not support equal-memory comparison. The parent preserved the original runner and added `ACCOUNTING_CORRECTION.md`; current source uses `selected_array_words` and explicitly states its scope. The review accepts that correction while retaining provenance.

The simulator jointly stores all arms, the pre-generated complete stream, teacher, symmetric basis, intermediate arrays, output histories and linear-algebra scratch. Therefore reported selected arrays are not peak RSS, deployed inference memory or a lower bound on necessary storage. No per-arm wall time, FLOP counts or eigensolver-operation ledger is measured. The execution duration is a whole-run duration. A performance-versus-compute or equal-memory superiority conclusion is unsupported.

The planted teacher has unknown rotated directions but the exercise remains quadratic matrix estimation. Matrix correction followed by eigendecomposition is not hidden-parameter SGD, and rank=2 truncation is an oracle control. The correct conclusion is diagnostic separation of raw moment inversion, fresh residual correction and empirical least squares, not proof of a successful autonomous neural architecture learner.

## Delivery

`phase5/manuscript/theory.tex` contains complete T1–T4 proofs, the conditional hard-threshold oracle inequality, an explicit finite-n confidence corollary, edge-case conventions, the same-batch counterexample and scope qualifications. It introduces no bibliography keys or bespoke macros; the parent supplies theorem environments and the surrounding source discussion. The standalone compile wrapper and log are in this review directory.

The final integrated pass also tightened T3 from merely almost-surely finite adaptive B to square-integrable B. Pointwise conditional kernels could be used with the weaker formulation, but conventional signed conditional expectations require integrability, which a finite yet heavy-tailed adaptive B does not itself supply. Square integrability makes every displayed conditional mean/variance well-defined and follows inductively for the stated fresh-block algorithm started at deterministic finite B0. This removes a technical quantifier ambiguity without changing any experiment or finite-iterate conclusion.

An initial assembled snapshot of `main.tex`, including both new appendices and the bibliography, was compiled separately to `reviews/integrated_theory_review.pdf` (then 20 pages) with BibTeX and the required repeated LaTeX passes. That snapshot had no undefined references, undefined citations or overfull boxes; its remaining underfull boxes concerned the prior-art table and one bibliography entry. The parent subsequently added the adaptive section while this review was in progress; the newer 22-page build produced one 23.1pt overfull inline contrast in `adaptive_experiments.tex:70–76`, reported to the parent. Final layout QA therefore belongs to the parent's final assembled build. The nonlinear projection appendix was independently checked: its only nonzero centered quadratic coefficient is 0.8(E[Z tanh(1.5Z)])² on Z1Z2, and its risk decomposition and two signed eigen-neurons follow from orthogonal projection.


## Bounded independent check of a current source caveat

On 2026-09-20 I separately inspected [arXiv:2602.05846v1](https://arxiv.org/html/2602.05846v1), *Optimal scaling laws in learning hierarchical multi-index models*, and its [current version history](https://arxiv.org/abs/2602.05846), which lists only v1 (2026-02-05). Definitions 2.1–2.7, 3.3, Assumptions 2.3/3.4, Theorem 3.6 and Appendix A.2 were checked. The literal preprocessing assumptions allow the bounded constant T(y)=1. The spectral definition uses ΣT(y_i)x_ix_iᵀ and normalizes selected eigenvectors to norm sqrt(d). Its theorem claims the resulting spectral estimate attains the stated vanishing optimal rates. The step from equations (66) to (70) contains a coefficient proportional to ∫T(y)Z′(y)dy, with no displayed nonvanishing condition. This is a narrow theorem-assumption objection; other results and appropriately restricted preprocessors are not evaluated by this counterexample.

Here is the independent mathematical counterexample, rather than an inference from an abstract. Set all links g_k(z)=(z²−1)/sqrt(2), choose normalized a_k proportional to k^(−γ) for γ>1/2, and any positive label-noise variance. These links are even, have unit L2 norm and expected second derivative sqrt(2), so satisfy the target-side conditions. T(y)=1 has positive essential supremum 1 and is nonzero almost surely. The resulting spectral matrix is input-only isotropic Wishart, independent of the target directions' information in the labels.

For n≥d the spectrum is simple almost surely. Its ordered eigenvectors are rotationally invariant conditional on the eigenvalues; selecting their number from eigenvalue gaps preserves this invariance. If v and the fixed teacher direction w both have norm sqrt(d), then E[(vᵀw)²|spectrum]=d. Consequently the normalized matrix error E||vvᵀ−wwᵀ||F²/d²=2−2/d. A zero-padded row has error 1. For any selected number r≤m*, the weighted error with Σa_k²=1 is therefore at least 1 for d≥2. It cannot tend to zero in the large-α regimes claimed. The same argument holds for random orthogonal teachers independent of inputs.

For the constant preprocessing, ∫T(y)Z′(y)dy=∫Z′(y)dy=0, explaining why the displayed leading-order inversion is unavailable. A missing signal-coupling/sign condition is a substantive repair, not something implied by boundedness and nonzero preprocessing. This issue supplies no new growth algorithm or claim of originality for the present report.
