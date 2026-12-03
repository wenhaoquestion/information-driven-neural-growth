# Primary-source audit

Checked 2026-09-20 UTC. URLs below were opened as primary full HTML/PDF, except the explicitly limited supplementary entries. arXiv abstract pages were separately checked for current version. A shell download attempt failed because outbound DNS was unavailable; primary HTML/PDF contents were still read through the web tool. No downloaded paper files are claimed. Mathematical statements are paraphrased; no priority is inferred from search failure.

## 1. GECO: nearest direct optimization reduction

Shalev-Shwartz, Gonen, Shamir, *Large-Scale Convex Minimization with a Low-Rank Constraint*, ICML 2011. [Full current arXiv v1](https://arxiv.org/html/1106.1622v1), [version history](https://arxiv.org/abs/1106.1622). Inspected Algorithm 1, §§2.1,3, Theorems 1–2, proof discussion. Only v1, 2011-06-08.

**Full relevant theorem in paraphrase.** Let R be convex and β-smooth along every unit rank-one atom: R(A+ηuvᵀ)≤R(A)+η〈∇R(A),uvᵀ〉+βη²/2. GECO runs k rounds with relative leading-singular-vector accuracy 1−τ, τ∈[0,1), and corrective refitting. For every ε>0 and comparator B satisfying ||B||_*²≤ε(k+1)(1−τ)²/(2β), its output obeys R(A_k)≤R(B)+ε.

**Transfer.** Empirical quadratic regression is convex in A; residual spectral direction addition plus corrective refitting is exactly the low-rank atom mechanism, with a symmetric/PSD restriction to check. **Non-transfer.** This alone supplies neither noisy population error, a selected terminal rank, nor savings over fixed neural factorization. β is the empirical directional curvature, not automatically a dimension-free constant. The paper also already allows improving replacements without increasing rank.

## 2. Stronger GECO rate

Khanna, Elenberg, Dimakis, Ghosh, Negahban, *On Approximation Guarantees for Greedy Low Rank Optimization*, ICML 2017. [Proceedings full PDF](https://proceedings.mlr.press/v70/khanna17a/khanna17a.pdf). Inspected Algorithms 1–2 and Theorems 2–5, especially theorem 4, PDF pp.4–5. Proceedings version, 2017; no claim about an uninspected later manuscript.

**Full relevant theorem in paraphrase.** For the fully corrective GECO support S after k iterations, compare with optimal r-atom support S*. Let the maximized smooth objective ℓ be m_{r+k}-strongly concave for matrices of rank at most r+k and have rank-one smoothness M̃₁. If its atom oracle has correlation accuracy τ, the normalized gain f(S)=max_H ℓ(U_S H V_Sᵀ)−ℓ(0) satisfies

    f(S) ≥ [1−exp(−τ² m_{r+k}k/(M̃₁r))] f(S*).

**Transfer.** This already covers geometric decrease with additional learned rank under restricted curvature. **Non-transfer.** A Gaussian quadratic sensing design cannot simply be declared well-conditioned in this geometry: its rank-one measurement concentration must be proved, and noisy generalization/operation counts remain separate. Rank/width growth plus a rate is not itself new.

## 3. Quadratic sampling: near-optimal recovery already exists

Chen, Chi, Goldsmith, *Exact and Stable Covariance Estimation from Quadratic Sampling via Convex Programming*, IEEE TIT 2015. [Full v5 HTML](https://arxiv.org/html/1310.0807v5), [history](https://arxiv.org/abs/1310.0807). Latest displayed revision v5, 2015-03-19. Inspected sensing assumptions, program (7), theorem 1, and ℓ2/ℓ1 versus ℓ2/ℓ2 RIP discussion.

**Full relevant theorem in paraphrase.** For y_i=a_iᵀΣa_i+η_i, Σ PSD, with independent isotropic sub-Gaussian sensing coordinates having fourth moment greater than one, solve min_{M≥0}tr M subject to ||y−A(M)||₁≤ε₁. If ||η||₁≤ε₁ and m>c₁dr, with probability ≥1−C₀exp(−c₀m), simultaneously for admissible Σ,

    ||Σhat−Σ||F ≤ C₁||Σ−Σ_r||*/sqrt(r)+C₂ ε₁/m.

Constants depend on the sensing distribution.

**Transfer.** Quadratic neurons reduce to this PSD matrix model. **Non-transfer.** The centered signed model needs its own reduction; adversarial ℓ1-noise stability is not the stochastic σ²rd/n risk rate; the theorem is not a finite-neuron optimization-time guarantee. Conventional ℓ2/ℓ2 RIP fails for raw quadratic sensing, so general Gaussian-matrix results cannot be substituted.

## 4. Fixed-width quadratic feature learning is already a baseline

Li, Ma, Zhang, *Algorithmic Regularization in Over-parameterized Matrix Sensing and Neural Networks with Quadratic Activations*, COLT 2018. [Full v5](https://arxiv.org/html/1712.09203v5), [history](https://arxiv.org/abs/1712.09203). Latest v5, 2019-02-14. Inspected theorem 1.2, Algorithm 1, §5 and its rank-one-measurement caveat.

**Full relevant theorem in paraphrase.** In their normalized noiseless Gaussian-input PSD quadratic teacher model of rank r and condition κ, use d-column initialization U₀=αB for orthogonal B. Given Õ(dr⁵κ⁶) examples, their truncated/rescaled GD variant with α≲min{1/d,1/(r²κ⁴log²d)} and η≲1/(κ³r^{3/2}log²d) attains generalization error O(dκα) throughout κlog(d/α)/η≲t≲1/(ηsqrt(dκα)).

**Transfer.** Actual quadratic hidden directions can be learned with fixed overparameterized width; direction learning is not supplied by a growth controller. **Non-transfer.** This is noiseless, modified GD, not vanilla SGD; Algorithm 1 uses the teacher Frobenius norm. Their explicit truncation handles the failure of raw rank-one RIP. It does not establish the finite-noise unknown-rank/work target in NOTE.md.

## 5. Whole-rank trajectories are also prior

Jin, Li, Lyu, Du, Lee, *Understanding Incremental Learning of Gradient Descent: A Fine-grained Analysis of Matrix Sensing*, ICML 2023. [Full v1](https://arxiv.org/html/2301.11500v1), [history](https://arxiv.org/abs/2301.11500). Only v1, 2023-01-27. Inspected §3 assumptions and theorem 4.1.

**Full relevant theorem in paraphrase.** Target Z*=XXᵀ has rank r*, distinct eigenvalues, and κ=σ₁(X)²/min_s[σ_s(X)²−σ_{s+1}(X)²]. Assume rank-(2r*+1) RIP δ≤10⁻¹²κ⁻⁴⋅⁵/r*, initialization αUbar with ||Ubar||=1 and σmin(V_{X_s}ᵀUbar)≥ρ for every s≤min(rhat,r*), and step μ≤10⁻⁴δ/||X||². For small α there are ordered times T_α^s and constants C,M such that

    ||U_{T_α^s}U_{T_α^s}ᵀ−Z_s*||F≤Cα^{1/(Mκ²)},
    lim_{α→0} max_{t≤T_α^s} σ_{s+1}(U_t)=0.

Here Z_s* is the best rank-s empirical sensing solution.

**Transfer.** Sequentially finding increasing rank at fixed width is established. **Non-transfer.** This noiseless RIP theorem is not an ordinary quadratic-input finite-sample theorem or an explicit finite-noise birth/stop algorithm. Distinct-spectrum and very-small-initialization assumptions matter.

## 6. Current optimal-width analysis is not a finite-sample algorithm theorem

Girardin et al., *How Width and Data Shape Generalization Scaling Laws in Quadratic Neural Networks*. [Full v1](https://arxiv.org/html/2606.28242v1), [history](https://arxiv.org/abs/2606.28242). Only v1, 2026-06-26. Inspected setup, Result 1, scaling discussion, and stated rigor limitation.

**Relevant complete characterization.** For a power-law PSD target with eigenvalues sqrt(d)i^(−γ)/sqrt(ζ(2γ)), γ>1/2, Gaussian inputs and Gaussian label noise Δ, their global-ERM prediction takes the form Shat ≍ (S*+δZ−λtilde εI)^+_(p), Z GOE; δ,ε solve their two self-consistency equations (9), with excess risk asymptotic to 2nδ²/d²−Δ/2. It is a prediction for n,p,d large, not a nonasymptotic probability theorem.

**Transfer/non-transfer.** The paper already studies width/noise/regularization scaling. The authors explicitly describe the finite-size AMP extension as heuristic and leave rigorous justification open. It therefore defeats a broad conceptual novelty claim but cannot be cited as a rigorous noisy finite-sample width-adaptive algorithm guarantee.

## 7. Why higher-order-birth CSQ arguments require caution

Lee, Oko, Suzuki, Wu, *Neural network learns low-dimensional polynomials with SGD near the information-theoretic limit*, NeurIPS 2024. [Full v2](https://arxiv.org/html/2406.01581v2), [history](https://arxiv.org/abs/2406.01581). Latest v2, 2024-12-22. Inspected Algorithm 1, assumptions 1–3, theorem 1–2 and proposition 5.

**Relevant theorem 1, paraphrase.** For a Gaussian degree-q single-index polynomial teacher and polynomial student activation of sufficiently high degree, require H(σ^(ℓ)(σ')^(ℓ−1);k)>0 for k∈{0,1}, 2≤ℓ≤degree(σ). With their projected, normalized, batch-reusing/interpolated SGD and suitable η=Õ(N/d), 1−ξ=o(1), after C(q)d polylog(d) steps a Θ̃(N) subset has direction overlap at least c≳1/polylog(d), with high probability. Further matched-Hermite-sign assumptions give strong alignment and ridge-readout generalization bounds.

**Non-transfer.** This modified learner does not establish vanilla SGD or a structural-growth theorem. It does show that architecture changes cannot be credited with escaping a CSQ barrier when the intervention also changes batch reuse.

Additional contemporary lead: [Barzilai–Shamir, COLT 2026](https://proceedings.mlr.press/v336/barzilai26a.html), *Limitations of SGD for Multi-Index Models Beyond Statistical Queries*. Abstract/proceedings page inspected only; no theorem reduction is claimed. Its explicit non-SQ focus is a warning against converting NOTE.md's adversarial-query statement into an actual SGD sample lower bound.

## Novelty verdict

These sources rule out the broad ideas as originality claims. The moment-subtraction/residual-subtraction distinction is algebra in quadratic regression; its value here is diagnostic and corrective. A theorem about noisy adaptive rank with a complete runtime comparison could still be worth investigating, but this audit neither establishes it nor establishes that it is open.
