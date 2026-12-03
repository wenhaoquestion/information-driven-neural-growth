# Independent question formation and reduction audit

Date: 2026-09-20 UTC. This is a bounded investigation, not a priority claim. Only this new directory is written. Prior phases are preserved.

## Decision

The best controlled next question is **whether explicit width growth has a finite-data computational advantage after charging for direction discovery and comparing with a fixed network that can learn the same directions**. Quadratic networks make that question exact, but their broad growth mechanism is already low-rank matrix learning. I do not recommend republishing spectral growth, an eigenvalue confidence gate, or width selection as new theory.

The useful new-to-this-project consequence is an exact stress test: a controller that repeatedly subtracts its current quadratic matrix from a once-estimated population moment is only computing spectral truncations of that initial estimate. It is not performing the finite-sample residual training update. This distinction can make noise-free learning appear to require further samples even when empirical residual fitting already has zero residual.

## What motivated the two candidates

I read Phase II `STATUS.md` and the main manuscript including its novelty account, Phase III `STATUS.md` and the movement/audit theory, and Phase IV's retained-moment theorem and finite-history proposition. These support the following constraints:

* A gain for supplied directions does not establish feature discovery.
* Valid testing of proposals does not establish that the proposals beat random or a fixed online network.
* A finite-sample theorem must count training information as well as auditing information.
* The exact-moment interface is a stipulated observation channel, not a memory lower bound.

Candidate A is **noise-aware rank/width adaptation with an explicit computational budget**. Learn an unknown quadratic teacher from full examples; let an actual trained neuron be a learned direction; ask whether a grow/refit/stop algorithm obtains the best prediction-versus-width tradeoff with less work than fixed-capacity fitting. The strongest tempting formulation is an unknown-rank algorithm with prediction error O(σ²rd/n), width O(r), and O(ndr polylog(n,d,1/ε)) work. This remains a target, not a theorem established here. Noise-free recovery should cost no residual error floor solely because the direction estimator used raw signal moments. Rank selection without a minimum signal assumption should be replaced by a prediction/approximation oracle statement.

Candidate B is **whether coordinated births can learn hidden interactions that individual first-order proposals cannot discover**. Use a Gaussian single-index Hermite target or a random sparse Boolean parity, give the learner full raw examples, and compare one-neuron and multi-neuron births at the same sample and gradient budget. This is independent of A: it concerns access to higher-order feature signals rather than low-rank approximation. The falsifiable hypothesis is that joint structural moves improve the dimension exponent of learning while all available label-dependent computations remain normalized correlational queries. That hypothesis is false in the explicit query model below; outside it, batch reuse already changes the signal class, so attributing gains to width changes alone would be confounded. I reject this broad candidate as a new theorem and retain it only as an experimental control question.

I selected A for a concrete mathematical audit because its neurons, proposal discovery, risk, and compute can all be accounted for without supplied hidden directions. The selected claim is narrower than the aspirational oracle rate: **the moment-subtraction growth controller is equivalent to a fixed spectral estimator, with a finite-sample error floor caused by its estimator rather than by architecture**. The following statements establish that claim; they are elementary matrix-regression consequences, not claimed original results.

## Exact model and reduction

Let x ~ N(0,I_d), q_A(x)=xᵀAx−tr(A), and Y=q_{A_*}(x)+ε, where A_* is symmetric and E[ε|x]=0. A signed quadratic neuron a((wᵀx)²−||w||²) contributes the rank-one matrix awwᵀ. Its smallest signed-neuron width equals rank(A), by the spectral theorem. With nonnegative outputs, restrict A to PSD; signed and PSD cases must not be mixed.

For H symmetric, Gaussian fourth moments give

    E[q_H(x)²] = 2||H||_F².
    S := (1/2) E[Y(xxᵀ−I)] = A_*.

Thus excess squared prediction risk is 2||A−A_*||_F². Centering is substantive: the uncentered quadratic risk instead equals 2||H||_F²+tr(H)². A constant output unit/intercept can implement the centering.

Define the empirical moment

    S_n = (1/(2n)) Σ_i Y_i (x_i x_iᵀ−I).

This is a regression moment estimator with signal-dependent design noise, even if ε=0. Calling it a learned splitting matrix does not change the estimator.

## Proposition 1: apparent repeated growth is one spectral truncation

Let S_n=Σ_j s_j v_jv_jᵀ with |s_1|≥…≥|s_d| and fix a deterministic tie convention. Start A_0=0. At each step take an eigenpair of M_t=S_n−A_t with largest absolute eigenvalue and set

    A_{t+1}=A_t+s_{t+1}v_{t+1}v_{t+1}ᵀ.

Then A_t=Σ_{j≤t}s_jv_jv_jᵀ. Stop when ||M_t||op≤θ. The output is exactly hard eigenvalue thresholding of S_n at θ. Proof: subtracting a selected spectral component leaves all other eigenvectors and eigenvalues unchanged; induction proves the statement. For PSD-only growth, keep positive eigenvalues and compare to positive spectral truncation.

The eigenvectors are learned from labels, not supplied by the teacher. Nevertheless, all discovery happens in S_n. The controller does not obtain extra statistical benefit by naming each retained component a separate growth event. A fixed estimator allowed the same S_n, threshold and eigensolver outputs the identical predictor. A random-growth control alone is insufficient.

This equivalence assumes exact component insertion and no subsequent nonlinear empirical refitting. Once weights are trained by genuine empirical regression, Proposition 1 no longer identifies the trajectory.

## Proposition 2: the finite-sample residual identity differs

Define the actual empirical residual moment

    G_n(A) = (1/(2n))Σ_i [Y_i−q_A(x_i)](x_i x_iᵀ−I),
    T_n(A) = (1/(2n))Σ_i q_A(x_i)(x_i x_iᵀ−I).

Then G_n(A)=S_n−T_n(A), whereas the shortcut is M_n(A)=S_n−A. Consequently

    M_n(A)−G_n(A)=(T_n−I)(A).

For a fixed deterministic A, E[T_n(A)]=A. This does not imply T_n(A)=A, nor conditional unbiasedness when A was fitted on the same examples. In the noiseless model G_n(A_*)=0 exactly for every dataset. But M_n(A_*)=S_n−A_* generally remains nonzero. This is a direct, executable falsification test for treating the shortcut as exact finite-sample residual learning.

In Euclidean symmetric-matrix coordinates, G_n is exactly the negative gradient of L_n(A)=(1/(4n))Σ_i[Y_i−q_A(x_i)]². In factor coordinates A=U diag(a)Uᵀ, the gradient also includes the derivative of this factorization; a matrix update is not the same operation as a fixed neuron-parameter gradient step. The key finite-sample distinction is the subtraction operator T_n.

## Proposition 3: a deterministic width and risk certificate

Assume ||S_n−A_*||op≤b with b>0. Let Â keep eigenvalues of S_n with absolute value >2b. Then

    rank(Â) ≤ #{j: singular_value_j(A_*)>b},
    ||Â−A_*||_F² ≤ inf_{0≤r≤d} [3 Σ_{j>r} singular_value_j(A_*)² + 16 b²r].

The first assertion follows from singular-value perturbation. For the second, hard thresholding minimizes ||S_n−B||_F²+4b²rank(B) over symmetric B. Compare its objective with the best rank-r truncation B=A_{*,r}; write e=||Â−A_*||F, a=||B−A_*||F, k=rank(Â). Basic inequality and nuclear/operator duality give

    e² ≤ a² + 2b sqrt(k+r)(e+a) + 4b²(r−k).

Using 2b sqrt(k+r)e ≤ e²/2+2b²(k+r) and the analogous inequality for a gives e²≤3a²+16b²r. Multiply by 2 for excess squared prediction risk.

This is inherited hard-threshold/model-selection reasoning. It proves an approximation-versus-width certificate conditional on an operator-norm confidence radius; it does not prove optimal n or computational superiority. In particular, b must cover the estimator actually used and its signal/design noise.

## An explicit finite-sample radius, and its limitation

For independent ε with mean zero and variance σ², put F²=||A_*||F² and t=tr(A_*). Direct Gaussian moment calculation yields

    E||S_n−A_*||F² = V/n,
    V = ((d²+9d+14)/2) F² + 2t² + σ²d(d+1)/4.

Hence b=sqrt(V/(nδ)) gives P(||S_n−A_*||op>b)≤δ by Markov's inequality. Known upper bounds on F and |t| make this operational. This crude bound is not sample optimal; its purpose is to give a completely specified finite-n statement rather than silently assume a confidence radius. Sharper operator concentration/robust mean estimates may improve it, but cannot erase signal noise from this particular raw moment estimator.

Derivation: Z=Y(xxᵀ−I)/2 has E Z=A_*. With s=||x||², ||xxᵀ−I||F²=s²−2s+d. Gaussian radial/angular moments give E[q_A²(s²−2s+d)]=2(d²+9d+16)||A||F²+8tr(A)². Subtract ||A||F² after dividing by 4 and add the independent noise contribution. The attached script numerically checks this identity and the deterministic controller equivalence, while separately demonstrating the residual mismatch. Simulations are diagnostic, not a substitute for the calculation.

## Concrete stress-test protocol

1. Draw an unknown randomly rotated rank-r teacher, with equal eigenvalues as well as decaying eigenvalues. Controllers never receive teacher directions.
2. Use centered Gaussian quadratic features and both zero/noisy labels. Count data rows, scalar operations, eigensolver matrix-vector products, refitting passes, memory and final neuron count.
3. Compare (i) S_n−A spectral births; (ii) a one-shot spectral estimator using exactly the same S_n; (iii) true empirical residual-moment births S_n−T_n(A), followed by weight fitting; (iv) fixed-width models with identical fitting data and optimizer; (v) random direction births. Include a fixed overparameterized small-initialization model, because implicit rank growth is prior art.
4. The invariant check is exact prediction agreement between (i) and (ii), modulo ties and numeric tolerance. If they differ, identify the algorithm change before interpreting results.
5. At A=A_* on noiseless data, (iii)'s residual is identically zero while (i)'s generally is not. Plot both against n; this isolates the design-noise artifact.
6. A meaningful benefit would be the same risk at lower measured work or width for (iii) against competent fixed-capacity fitting. Beating (i) only demonstrates a better estimator/optimizer. Beating (v) only demonstrates direction discovery.
7. For a tail-recovery stress test use A_*=λ₁u₁u₁ᵀ+λ₂u₂u₂ᵀ with λ₂≪λ₁. Estimate the second direction both from S_n after top-eigenvalue subtraction and by fitting/subtracting q_{λ₁u₁u₁ᵀ}(x_i) at the example level before recomputing the moment. The former retains fluctuations caused by the large leading component; the latter removes them if that component is accurately fitted. Run an explicitly oracle-subtraction arm only as a diagnostic and a separately learned-subtraction arm as the real method. Distinguish its fitting error and same-sample dependence. Do not label the oracle arm a learned growth result.

## Independent candidate B: exact CSQ reduction and its boundary

Let X be uniform on {−1,+1}^d and targets be all M=binomial(d,k) degree-k parities χ_S. They are orthonormal in L2. A deterministic controller may adapt its entire architecture, split groups, prune, and optimize, but its label-dependent information consists of Q calls returning E[Yφ(X)] to adversarial tolerance τ, with ||φ||L2≤1. It must output ||f||L2≤1 with E[fY]≥c for every target and every valid oracle.

Along the all-zero-answer transcript, any query has |E[χ_S φ]|>τ for at most 1/τ² targets by Bessel's inequality. At least M−Q/τ² targets admit the same transcript. A single output has correlation ≥c with at most 1/c² orthogonal targets. Therefore uniform success requires

    Q/τ² + 1/c² ≥ M.

This applies to adaptive architecture because the zero transcript fixes all its subsequent queries and architecture choices. For squared-loss gradients, the label-dependent part of each coordinate is a correlation with the parameter derivative; normalize and charge its norm. All proposal evaluation and gating queries must also be counted. This is classical orthogonal-query lower-bound reasoning, not new structural impossibility.

Do not replace τ by 1/sqrt(n) and announce an unconditional nQ lower bound for actual SGD: empirical reuse and non-adversarial noise need separate treatment. Lee–Oko–Suzuki–Wu already give a strong counterexample to such overextension for Gaussian polynomial links, and Barzilai–Shamir 2026 explicitly develop a non-SQ analysis of vanilla SGD. A multi-neuron experiment must compare the same batch-reuse procedure at fixed width to determine whether any advantage is structural.

## Final assessment

No publication-level novelty survives from generic spectral birth, approximate-rank recovery, or a CSQ lower bound merely augmented with the word “growth.” The strongest retained contribution of this bounded audit is the exact finite-sample distinction between population-moment subtraction and empirical residual subtraction, plus the resulting falsification protocol. The computational unknown-rank/noisy oracle target remains substantive, but proving it would require another research step and current algorithm comparisons; it is not established by the conditional spectral certificate above.

See `SOURCE_AUDIT.md` for checked versions, full theorem assumptions and exact transfer/non-transfer decisions.

## Independent audit of the proposed residual-correction variance identity

The root investigator independently proposed the same variance constant. I confirm it by the radial calculation above: c_d=(d²+9d+14)/2, including the trace term 2tr(E)². Let B be measurable before a fresh n-example block, E=A_*−B, and set

    C=B+(1/(2n))Σ_i [Y_i−q_B(x_i)](x_ix_iᵀ−I).

Conditional on B and independent noise of variance σ²,

    E[C|B]=A_*,
    E[||C−A_*||F²|B]
      =[c_d||E||F²+2tr(E)²+σ²d(d+1)/4]/n.

Therefore the unprojected fresh-block iteration has mean-square contraction factor at most (c_d+2d)/n, plus σ²d(d+1)/(4n). Taking n>c_d+2d proves a contraction. This is an exact variance calculation for a control-variate/stochastic-approximation update, not a new growth principle. Its O(d²) batch size and dense matrix output do not solve low-rank learning. Rank truncation, uncertain centering, same-sample reuse and heteroskedastic noise each require a separate argument. There is no finite-noise guarantee from this identity when B depends on the same block.

For exact empirical re-evaluation, let h(x) be a symmetric-vectorization of xxᵀ−I, so q_A(x)=〈vec_s(A),h(x)〉. Retaining the label cross moment ΣY_i h_i and design Gram Σh_i h_iᵀ suffices to compute residual moments for every A. The former is label-weighted degree 2; the latter contains degree-4 input moments. This is the usual regression normal equation, and the naive Gram has Θ(d⁴) entries. Calling the missing Gram “lost information” does not yield a memory lower bound. Low-rank factors, raw-example replay or matrix-vector products are alternative computational representations, whose actual costs should be counted.
