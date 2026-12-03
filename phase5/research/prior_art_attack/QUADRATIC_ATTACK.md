# Adversarial review of the narrowed Gaussian quadratic route

Reviewed 2026-09-20 UTC. This supplements `REPORT.md`; it is a novelty attack, not a claim that a surviving idea is new. Original artifacts were not changed. Public-source copies and extraction files are in `sources/`.

## Verdict

Residual-based spectral correction is stochastic projected gradient / stochastic iterative hard thresholding (StoIHT). Retaining a fourth-order feature operator together with a label cross-moment is ordinary retention of a lifted regression Gram matrix and cross-product. Approximate retention is directly exposed to matrix-sketching and ridge-regression theory. Exact Gaussian variance constants can be useful and falsifiable, but a calculation plus this established update does not itself establish a substantial new learning principle.

There is a real distinction between the label moment S and empirical residual operator S−T(B). A stored S alone cannot reconstruct T(B). This distinction can explain failure of one particular compression against residual replay, but it is not a lower bound against all same-memory learners, sketches, online fixed-capacity optimization, or alternative sufficient statistics.

A defensible remaining question would require a quantitatively new resource consequence for approximating the action-dependent historical operator over changing low-rank models, with finite-precision state counted and an actual optimizer. No such consequence has been established in this review. A full operator versus raw replay comparison alone will not meet that threshold.

## 1. Exact reduction to ordinary regression and projected SGD

Let x~N(0,I_d), H(x)=xxᵀ−I_d, q_A(x)=〈A,H(x)〉, Y=q_A(x)+ξ, Eξ=0, Varξ=σ², with ξ independent of x. Define

* S_n=(2n)⁻¹ ΣY_i H_i;
* T_n(B)=(2n)⁻¹ Σ〈B,H_i〉H_i;
* L_n(B)=(4n)⁻¹ Σ(Y_i−〈B,H_i〉)².

Then ∇L_n(B)=T_n(B)−S_n, E T_n(B)=B, and E S_n=A. The corrected estimate

    B + (2n)⁻¹ Σ(Y_i−q_B(x_i))H_i
      = B − ∇L_n(B)

is an empirical gradient step of size one. Following it by best rank-r approximation is exactly a rank-constrained IHT update. Repeating this on independent batches is stochastic/minibatch IHT. Interpreting the low-rank factors as trainable quadratic neurons does not change this identity.

Replacing T_n(B) by its population expectation B yields S_n. Repeated subtraction of B from S_n followed by a step B+(S_n−B) cancels B entirely. Thus that particular procedure is a spectral estimator rather than an empirical residual update. However, the supplied Phase-V experimental learner does **not** perform this full matrix replacement: it uses the largest-eigenvalue direction of S_n−B as a birth direction, initializes its coefficient to zero, and refits all neurons with Adam. Its entire trajectory must not be called algebraically identical to hard truncation of S_n.

An intercept c changes the empirical residual identity to S_n−T_n(B)−(c/2)mean(H). It is present in the experiment and must be acknowledged when relating it to intercept-free theory.

## 2. Closest algorithm and proof: Nguyen–Needell–Woolf

Primary sources:

* [arXiv:1407.0088](https://arxiv.org/abs/1407.0088), v1 July 1, 2014, current arXiv page lists no later version.
* [Author publication list](https://www.math.ucla.edu/~deanna/papers.html), confirming *Linear Convergence of Stochastic Iterative Greedy Algorithms with Sparse Constraints*, IEEE Transactions on Information Theory 63(11):6869–6895 (2017), DOI 10.1109/TIT.2017.2749330.

Inspected local `stoiht.pdf`/`stoiht.txt`: finite-sum/atomic model and rank-one matrix example, Definitions 1–2 (restricted strong convexity/smoothness), Algorithm 1, Theorem 1, its full proof §8.2 pp30–31, and low-rank application §5.2. Not every supporting lemma in §8.1 or every application proof was independently rederived.

The paper permits an infinite rank-one matrix dictionary and random component/block gradients. Algorithm 1 computes a stochastic gradient step and approximately projects onto the atomic sparsity constraint. Theorem 1 gives E||w_t−w*|| ≤ κ^t||w_0−w*||+σ_w*/(1−κ), for κ<1 under restricted curvature/smoothness and projection-accuracy conditions. Its noise term is formed from component gradients at w*, rather than the full signal magnitude. In statistical models these component gradients depend only on observation noise.

The proof starts from approximate projection, expands its error against w*, adds and subtracts ∇f_i(w*), separates the gradient-difference contraction from the true-model gradient, conditions on the previous random choices, and iterates the contraction recurrence. This is precisely the proof architecture that would be reused for residual correction.

**Limits of reduction:** their theorem is a finite-sum theorem with restricted smoothness constants for each component/block. Unbounded Gaussian rank-one measurements do not satisfy a deterministic uniform bounded component-smoothness constant over every possible future sample. A fresh-batch Gaussian expected-error theorem therefore needs a separate argument or truncation/high-probability event. That distinction may justify a model-specific corollary; it does not make the update or error-dependent-noise principle new.

## 3. Exact variance, independently derived here

Let D=A−B, s=tr(D²), t=tr(D), with B fixed independently of the fresh batch. For Z=(q_D(x)+ξ)H/2,

    E Z = D,
    E||Z−D||_F² = (d²+9d+14)s/2 + 2t² + σ² d(d+1)/4.       (V)

For the mean of n independent samples, divide (V) by n. This is a fresh-sample identity; it cannot be applied unchanged when B was adaptively fitted to those same samples.

Proof. Write R=||x||², so ||H||_F²=R²−2R+d. Gaussian polar decomposition or Wick contraction gives

    E q_D² = 2s,
    E q_D² R = 2(d+4)s,
    E q_D² R² = 2(d+4)(d+6)s + 8t².

One derivation is to write x=√R u, with R~χ²_d independent of uniform spherical u, and use E(uᵀDu)=t/d and E(uᵀDu)²=(t²+2s)/(d(d+2)). Substitution and E R^j=d(d+2)…(d+2j−2) give the three displayed identities. Therefore E[q_D²||H||²]=2(d²+9d+16)s+8t². Also E||H||²=d(d+1). Noise independence removes cross-terms, division by four gives E||Z||², and subtraction of ||EZ||²=s gives (V). For d=1 the signal contribution is 14D², agreeing with E(x²−1)^4=60.

With residual q_D−c+ξ from a fitted constant c, the variance in (V) has additional terms

    c² d(d+1)/4 − 2c(d+1)t.

Indeed E[q_D||H||²]=4(d+1)t. The total remains nonnegative; individual correction terms need not be.

As a basic corollary, if rank(A)≤r, the metric projection inequality ||P_r(A+E)−A||≤2||E|| gives E||B_new−A||²≤4(V)/n. Since t²≤d s, its dimension dependence is O(d²s/n)+O(d²σ²/n). This is a crude projected-SGD contraction for sufficiently large n, using a standard proof. It is not an optimal low-rank sample bound and is not claimed original. Improving it would require restricted/operator-norm analysis and comparison with matrix-sensing literature.

## 4. Earlier explicit failure of raw spectral moments

Primary source: Chen and Candès, [*Solving Random Quadratic Systems of Equations Is Nearly as Easy as Solving Linear Systems*](https://yuxinchen2020.github.io/publications/TruncatedWF.pdf), local `twf.pdf`/`twf.txt`. Inspected §2.1 discussion, complete §2.2 pp11–13 and Algorithm 1; no full global convergence proof audit.

Section 2.2 analyzes the ordinary spectral phase-retrieval matrix mean(y_i a_i a_iᵀ), whose population matrix for unit target x is I+2xxᵀ. It explicitly points out failure at m proportional to ambient dimension: the largest y_i is about 2log m, giving a sample-direction Rayleigh quotient about 2d log(m)/m while the signal-direction quotient stays around 3. Their truncation suppresses these influential observations. This is an existing signal-dependent/heavy-tail limitation of raw spectral initialization, with a constructive alternative.

This result is rank-one uncentered phase retrieval, not the exact centered signed-matrix model. It nonetheless rules out broad novelty claims that raw spectral signal moments suffer noise from already learned signal, or that robustification/residual iteration is a newly recognized cure. The precise finite-sample residual-versus-raw comparison still must be proved in the proposed model rather than borrowed from this informal asymptotic argument.

## 5. Fourth-order retention is lifted Gram retention

Choose an orthonormal basis of symmetric d×d matrices and write φ(x)=vec_sym(H(x))/√2∈R^p, p=d(d+1)/2. The quadratic prediction is linear in the lifted parameter. The operator T_n is the empirical Gram operator mean(φφᵀ), and S_n is the response cross-product in these coordinates. Storing both lets one evaluate empirical residual gradients at every future B. Their role is the ordinary normal-equation role, not a new sufficient-statistic principle.

The unstructured Gram matrix has p(p+1)/2 entries. Gaussian rank-one quadratic features have algebraic fourth-tensor symmetries, so that count is an upper bound and **not** an exact dimension or lower bound. Raw fourth moments require at most binom(d+3,4) values and second moments binom(d+1,2); some combined coordinates can be redundant. A finite-precision lower bound must specify the feasible moment set, separation metric, allowed query class, and all hidden state.

Primary direct sketching comparison: Shi and Phillips, [*A Deterministic Streaming Sketch for Ridge Regression*](https://proceedings.mlr.press/v130/shi21b/shi21b.pdf), AISTATS2021 PMLR130, current proceedings source. Inspected §2, Algorithm1, Lemma1 and full elementary proof, Algorithm2, Theorem4 and proof. Saved `fdrr.pdf/txt`.

Their Algorithm1 preserves Aᵀb exactly and sketches AᵀA via Frequent Directions. Lemma1 bounds ridge-solution error by ||AᵀA−CᵀC||₂/(λ_min(CᵀC)+γ) times the exact solution norm. Theorem4 converts the FD covariance guarantee to relative parameter error once ℓ≥k+||A−A_k||_F²/(γε); its guarantee also covers any later linear prediction query. The covariance approximation is uniform over directions and therefore survives adaptive selection within the fixed lifted feature space. The paper's risk calculations are for fixed-design linear regression and its memory units are machine words, not a proof about arbitrary finite-precision state.

Consequently, a proposed fourth-operator sketch must compare to FD, randomized subspace embeddings and regression sketches in lifted space, not only raw replay or cross-moment S. To exploit neural low rank materially, one would need a cheaper operator approximation on the rank-constrained query set and a new end-to-end consequence that existing restricted matrix sketches do not already give.

## 6. Current spectral-capacity work and a literal-assumption caveat

Primary source: Defilippis, Krzakala, Loureiro and Maillard, [*Optimal scaling laws in learning hierarchical multi-index models*](https://arxiv.org/abs/2602.05846), arXiv2602.05846v1 February5 2026; latest arXiv page inspected September20 shows only v1. Author listing confirms current preprint. Saved `scaling2026.pdf/txt`.

Inspected Definitions2.1–2.7, Assumption2.3, Definition3.3, Assumption3.4, Theorem3.6, Remark3.5 and AppendixA.2 (the complete upper-bound derivation pp17–20). Not a full audit of all Bayes lower bounds or subsequent readout theorem.

Their model has Gaussian covariates, weighted orthogonal single-index components with power-law strengths, even links with polynomial growth and nonzero second-Hermite coefficient, and positive Gaussian observation noise. They study a preprocessed label-weighted covariance and select a number of directions using spectral separation. Thus data-selected spectral capacity and sequential discovery of unknown directions already have explicit current treatment.

**Do not inherit Theorem3.6 as printed without a qualification.** Assumption3.4, PDFp6, requires only bounded preprocessing T, positive finite essential supremum, and P(T(Y)=0)<1. T(y)≡1 satisfies it. The spectral statistic of Definition3.3 is then a function of X alone, independent of the unknown target orientation. It cannot recover a uniformly random unknown target direction; averaging over that direction, any X-only unit direction has expected squared overlap1/d. Even optimizing the norm of an X-only rank-one estimator cannot remove the corresponding order-one normalized matrix error. Yet Theorem3.6, PDFp7, quantifies over T satisfying only3.4 and asserts the optimal scaling rates. In AppendixA.2, eq45 has RHS E[G_k(Y)]/(t−1)=0 for constant T, so no positive finite threshold solution exists. Eq66→70, PDFp20, needs a nonzero appropriately signed ∫T(y)Z′(y)dy, absent from the stated assumption; for constant T that integral is zero.

This is a counterexample to the literal preprocessing quantifier, not evidence that all intended spectral statements fail. A corrected nondegeneracy/sign condition and appropriate eigenvalue selection may repair it. It should be a cautious source-qualification note, not the headline of a purported new neural-learning paper. The prior work's conceptual overlap remains regardless of this gap.

## 7. Chen et al. 2026: inspected code; full theorem comparison unresolved

Primary publisher record: [*A unified analysis on cross-architecture generalizability of coresets*](https://www.sciencedirect.com/science/article/pii/S0031320326006953), Diqi Chen, Jiajun Liu, Frank de Hoog, Brano Kusy, Jun Zhou, Yongsheng Gao, Pattern Recognition179 PartD113730, DOI10.1016/j.patcog.2026.113730. Publisher and institutional metadata list November2026 issue; the article record is already online. Do not equate issue date with first-publication date without authoritative date metadata.

Publisher abstract/highlights claim bounds for coreset selection objectives across multiple downstream architectures and ensemble scoring. Those statements are enough to forbid treating cross-architecture coreset transfer as unoccupied territory. They do **not** establish the exact assumptions or theorem conclusions needed for a novelty comparison.

The official [CACS repository](https://github.com/diqichen91/CACS) links `source_code.zip`; the public archive was downloaded, inspected without executing, and has no manuscript. Saved copies: `cacs.zip`, `cacs_README.md`, `cacs_selection.py`. Read README and ensemble architecture-list/median/high/random selection functions. They compute class-margin scores from several specified source models, transform scores to ranks, aggregate ranks by mean/median, and select examples. README describes training/fine-tuning downstream architectures on the selected coresets. This is offline multi-model scoring over data, not evidence of an adaptive online memory theorem. Do not infer the paper's complete theoretical scope from code.

Access record: publisher direct page/PDF requests returned403; UQ institutional record `https://espace.library.uq.edu.au/view/UQ:efaf1ba` returned403. Public Elsevier article API returned only1998bytes of metadata (`chen_elsevier.xml`), including open-access CC-BY status; requesting FULL returned401 and a PDF route returned429. Further retries were stopped. ResearchGate record explicitly offered a full-text request, not an accessible manuscript. No authors were contacted. **The full manuscript remains uninspected; theorem-level clearance against this paper remains an unresolved limitation.**

## 8. Independent review of the actual Phase-V learner

Inspected full `phase5/code/quadratic_experiment.py` and `phase5/experiments/confirmation.json`. At check time code SHA256 is recorded in `code_check.json`; parent may subsequently edit, so a changed hash requires rechecking relevant changes.

* Data flow: learner receives observed stream arrays and slices only through the current arrival. Proposal/fit paths do not receive teacher parameters, evaluator outcomes, or evaluator inputs. Stored events and population risks are not read back into learner control. Future-access ledger checks exist, although the simulator physically stores the whole stream and those assertions alone would not certify arbitrary future edits.
* Quadratic hidden weights and output coefficients both train. New coefficient0 preserves function exactly; its direction receives zero gradient on the first update, then trains once its coefficient moves. This is a standard zero-output initialization, shared by growth arms.
* Random growth and fixed width are substantial controls: same full-parameter Adam, matching fitting proxy budgets, replay, clipping, and shared data stream. Fixed width7 has greater parameter/optimizer memory earlier; eventual widths agree. Shared hyperparameters are not evidence that every baseline is individually optimally tuned.
* Retention comparison: d12 gives historical128×14+144=1936 retained array words versus matched138×14=1932, a4-word difference. The experiment must not claim exact equality. Same-capacity reservoir128 comparison is also present. Reservoir replacement is independent of sample values, and equal-capacity arms share selection randomness.
* Budget: the ledger charges declared arithmetic proxies for fitting, candidate residual matrices, moment accumulation, and eigendecomposition. It is **not** exhaustive operation accounting: effective matrix multiplication, Adam/normalization, RNG, reservoir copies, memory allocation, and hardware library behavior are not all charged. Wording must stay 'matched declared proxy', not equal FLOPs or equal total compute.
* Memory: logs clearly exclude Python/logging/archive/BLAS/eigensolver workspace. Therefore this is persistent algorithm-array accounting rather than a total physical-memory experiment or bit-memory theorem.
* Same-checkpoint diagnostics clone one `random_matched138` incumbent and optimizer, use the same old/current data and fitting randomness/budget for all proposals, and run only after trajectories. Candidate work is explicitly additional, so these are direction/refit diagnostics rather than budget-matched learning trajectories. However, historical moment reconstruction rereads all past examples and was not included in `total_diagnostic_proxy` at inspection time. Charge that reconstruction or report it explicitly as extra posthoc historical-data access; the diagnostic is not a memory-feasible replay of the reference arm.
* Independent reproducible checks in `check_learner.py`: finite-difference gradient max scaled error1.8e−9, effective matrix/prediction identity2.7e−15, empirical residual identity including intercept8.9e−16. These checks verify formulas, not experimental superiority.

No teacher leakage or gradient correctness blocker was found. The cost and memory limitations prevent stronger equal-resource claims; they do not invalidate the declared-proxy comparison when disclosed.
