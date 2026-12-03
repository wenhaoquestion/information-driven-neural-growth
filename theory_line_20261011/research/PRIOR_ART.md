# Primary-source audit for adaptive capacity and structural recourse

Date: 2026-10-11. Scope: targeted original statements and protocols, not a systematic novelty review. “Inspected” below means the listed sections/statements were read in the full paper. It does not mean every proof or the implementation was audited. No equivalence to biological development is asserted.

## Consequences for the present theory line

1. Residual spectral growth, exact coefficient refitting, compensated deletion, forward/backward selection, and finite-class simultaneous confidence are inherited tools. They should not be advertised as new mechanisms.
2. The current two-group dictionary candidate is best positioned as an explicit **state-conditioned limitation of restricted structural actions**, with an exact risk/temporary-width tradeoff if proved. It is not a general hardness theorem for finding a compact predictor or for neural training from a small initial model.
3. Sparse-regression local minima and support-space barriers are established topics. The comparison must identify what is specific about an unequal-width, exactly refitted construction, bounded additions with arbitrary deletions, and any sharp temporary-width barrier.
4. No identical two-group risk formula or exact recourse-barrier statement was found in this targeted search. That is a search outcome, not originality certification.

## Requested growth/pruning papers

### GECO (Shalev-Shwartz, Gonen, and Shamir, 2011)

**Inspected:** Algorithm 1; §§2.1.1–2.1.4; Theorems 1–2; Appendix A.1 proof.

GECO grows a matrix representation by a gradient-aligned approximate leading singular-vector pair, then fully corrects coefficients in the accumulated left/right spans. Theorem 1 compares its rank-r output with trace-norm-bounded comparators for a convex smooth objective; this is an optimization guarantee, not automatically population generalization. The diagonal-coefficient variant preserves the analysis. Crucially, §2.1.2 already adds a candidate, refits, removes the smallest singular component, and accepts a rank-preserving replacement if objective value improves. A bounded number of replacement attempts preserves the complexity order. Thus “growth plus deletion with refitting while retaining a descent guarantee” is already present. [Primary paper](https://arxiv.org/pdf/1106.1622).

### Livni, Shalev-Shwartz, and Shamir (2014), §4.3

**Inspected:** complete §4.3, especially Theorems 6–7.

For two-layer squared-activation networks, the method starts with an affine fit, obtains a new quadratic unit from an eigenvector of the empirical loss-derivative-weighted second-moment matrix, and reoptimizes output coefficients. For convex β-smooth empirical risk, Theorem 6 states that more than 2βk²/ε iterations attain empirical risk within ε of the constrained k-unit comparator. The comparator has unit-norm input directions and bounded output coefficients; the returned network is allowed to be larger. Three-layer polynomial networks use an approximate tensor-direction oracle with a dimension-dependent guarantee. The fixed empirical objective and coefficient-correction oracle differ from finite-budget joint Adam training. [Primary paper, §4.3](https://arxiv.org/pdf/1410.1141).

### Splitting Steepest Descent (Liu, Wu, and Wang, 2019)

**Inspected:** Theorems 2.2–2.5; Algorithm 1; Appendix B.2–B.4 protocol passages.

Theorem 2.2 separates ordinary parameter displacement from a second-order splitting term under bounded third derivatives. Theorem 2.3 uses a negative minimum splitting-matrix eigenvalue and an equal-weight, opposite-direction binary split to optimize the local splitting term. Algorithm 1 requests ordinary training until no further improvement, then selects neurons by eigenvalues, with a preset maximum count and threshold. Experiments use explicit staged training: prototype experiments split after 60 epochs; CIFAR networks are retrained/fine-tuned for 160 epochs after splits; keyword experiments increase channels by 30% per stage. It therefore provides local structural descent theory, not a finite-sample test proving a plateau is missing capacity rather than noise or incomplete fitting. No deletion certificate is established in these inspected statements. [Primary paper, v2](https://arxiv.org/pdf/1910.02366v2).

### GradMax (Evci et al., 2022)

**Inspected:** §2; §3 equations (4)–(11); experiment growth-schedule passages.

The stated focus is initialization; where and when to grow are held fixed for fair comparisons. Under the zero-input-weight construction, f(0)=0 and f′(0)=1, output preservation holds and the gradient objective simplifies to a matrix problem solved using SVD. The derivation fixes the current network and chooses new weights to improve a local learning-dynamics surrogate; subsequent training is measured experimentally. It does not certify the population benefit after a specified number of optimizer steps, detect optimal stopping, or delete units. Its empirical FLOP accounting is valuable, but cannot be transferred to another controller without accounting for proposal and refit costs. [Primary paper](https://arxiv.org/pdf/2201.05125).

### Growing Tiny Networks / TINY (Verbockhaven, Chevallier, and Charpiat, 2024)

**Inspected:** §§2–3, Propositions 3.1–3.3; §5.1; §6; Appendices C.2, D.4–D.5.

TINY projects desired layer updates onto the currently reachable span and constructs new neurons from the remaining component. Its whitened matrix/SVD gives optimal rank-K improvement for the stated local quadratic surrogate; this directly overlaps residualization plus spectral growth. Line search controls insertion amplitude. The compared experiments in Appendix D.4 loop over specified growth depths, train for Δt epochs, and stop at a target ResNet18 architecture. Do not equate the adaptive motivation with fully learned timing/amount in that protocol. The paper explicitly discusses statistical-significance selection, with statistical reliability a future-work topic. Its complexity analysis includes matrix accumulation, SVD, line search, and ordinary training. No finite-sample adaptive-reuse guarantee or whole-unit deletion theorem was found in the inspected statements. [Primary paper, v1](https://arxiv.org/html/2405.19816v1).

### MorphNet (Gordon et al., CVPR 2018)

**Inspected:** §4.1 Algorithm 1; §§4.2–4.3.

MorphNet learns channel widths by a resource-weighted sparsifying regularizer, then uniformly expands all surviving widths with the largest multiplier compatible with a prescribed resource budget. The targeted resources include inference FLOPs and model parameter count. Thus resource-aware channel pruning and subsequent expansion already exist. This is an outer architecture-optimization cycle with training/refinement costs, not automatically a single continuously growing small model. The paper notes that one cycle can require several training runs to choose regularization strength and leaves convergence/optimal iteration count open. A claim about total training budget must include these runs rather than cite inference resource savings alone. [Primary paper](https://arxiv.org/pdf/1711.06798).

### Growing Networks with Autonomous Pruning / GNAP (de Lambilly and Duffner, 2026)

**Inspected:** full §§3.1–3.5 and §4.1, arXiv v1 dated 2026-03-20.

Timing is adaptive to a threshold on the relative change in open gates, checked each epoch; growth is allowed only before a preset cutoff. The prose sets that cutoff to 30% of training, whereas the experimental protocol specifies 12 growth phases plus 200 refinement epochs. Location and amount are prescribed: C new neurons in every layer, plus a new layer in every dense block. Differentiable stochastic gates prune individual weights or entire 2D convolution kernels. A kernel connects an input/output channel pair and is not necessarily a whole output filter/channel. Training jointly optimizes prediction plus gate count; checkpoint selection uses validation accuracy and size tolerance. Zero-initialized new-to-old connections were abandoned because new weights were dismissed under sparsity pressure. This is close to the intended growth/deletion vision, but does not establish a population-risk certificate or globally minimal width. Code was not inspected. [Primary paper](https://arxiv.org/html/2603.19759v1).

## Direct mathematical predecessors for the discarded certificate-first framing

### Adaptive forward/backward selection: FoBa

**Inspected:** Zhang's 2011 full version, Figure 4, Proposition 3.1, Theorems 3.1–3.3 and associated discussion; Liu, Fujimaki, and Ye 2014 Algorithm 1 and Theorems 1–5.

FoBa adds a coordinate chosen by one-dimensional improvement, refits the active coefficients, and permits backward deletion when its cost is controlled relative to a previous forward gain; then it refits again. Proposition 3.1 already bounds the number of forward/backward steps through guaranteed net decrease. Sparse-eigenvalue assumptions yield noise-dependent termination, prediction, and support-recovery guarantees. This is not merely an intuitive growth/prune heuristic. The 2014 general-convex version also analyzes gradient-selected forward steps under restricted strong convexity/smoothness. Importantly, individual backward steps need not each be statistically correct; the theory can reason about the final support. [Zhang primary paper](https://www.tongzhang-ml.org/papers/it11-foba.pdf), [2014 primary paper](https://arxiv.org/pdf/1401.0086).

### Compensated deletion: Optimal Brain Surgeon

**Inspected:** original 1992 paper's pruning derivation and the 1993 extension's §1–2 discussion. Some equations in web extraction were not readable; the argument and assumptions are explicit.

OBS deletes a weight while adjusting the other weights using the inverse Hessian to minimize a quadratic local error model. The general neural derivation assumes a trained stationary point and neglects higher-order terms. In a fixed-feature least-squares model the loss is already quadratic, so the corresponding constrained quadratic minimization is exact. Consequently, inverse-Gram/Schur-complement deletion cost with a full coefficient refit is an exact specialization of old mathematics, not a new neural contribution measure. [Original primary paper](https://proceedings.neurips.cc/paper/1992/file/303ed4c69846ab36c2904d3ba8573050-Paper.pdf), [extension](https://papers.nips.cc/paper/1993/file/b056eb1587586b71e2da9acfe4fbd19e-Paper.pdf).

### Simultaneous concentration and data reuse

**Inspected:** Dwork et al. (2015), Theorem 9 and proof; description-length discussion and Theorem 29.

Theorem 9 states a finite-range union-bound guarantee for data-dependent output selection. It is a concrete predecessor for the principle that adaptivity is harmless when one valid simultaneous event covers the entire relevant fixed family. A fixed dictionary's moment table can be covered first, then supports and coefficients chosen adaptively on that event, subject to deterministic stability bounds. This does not cover arbitrary hidden features trained on the same sample merely by counting the final moment entries: the random function family must itself be controlled. Nor is a norm-sensitive inverse bound new adaptive-data machinery. [Primary paper](https://arxiv.org/pdf/1506.02629).

## Closest literature for the current obstruction candidate

### SWAP: exact refitting under support exchange

**Inspected:** Vats and Baraniuk, NeurIPS 2013, §2–4, Algorithm 1 and Theorem 4.2.

SWAP evaluates exact least-squares risk after exchanging one included and one excluded predictor. It stops when no exchange decreases risk. Theorem 4.2 gives conditions making every incorrect support admit an improving swap and hence yields support recovery, including a noiseless condition on conditional correlations. Its support size is supplied by initialization and stays fixed. Its assumptions inspect relationships to the true support, not just conditioning of an isolated proposed edit. Therefore a bad oversized support with a cheaper exact representation is outside its guarantee and cannot be called a contradiction. [Primary paper](https://papers.neurips.cc/paper/5003-when-in-doubt-swap-high-dimensional-sparse-recovery-from-correlated-measurements.pdf).

### Sparse-regression overlap barriers

**Inspected:** Gamarnik and Zadik, arXiv:1711.04952, §2.2 Definition 2.2, Definition 2.4, Proposition 2.5 and proof, Theorems 2.6–2.7; not the full lengthy random-design proof.

Definition 2.4 allows all coefficient choices after a one-variable support edit. Proposition 2.5 proves that an overlap gap yields a nontrivial local minimum for sparse regression. Theorems 2.6–2.7 give an opposite regime: sufficiently many Gaussian-design samples remove these minima and make local search succeed. This establishes clear prior art for discrete support barriers even with coefficient optimization. The present candidate differs in using a deterministic two-group dictionary, unequal exact representation sizes, a size-penalized objective, and an intended explicit width/barrier calculation. These differences still require technical comparison; “local pruning can get stuck” alone is not a new theorem. [Primary paper](https://arxiv.org/pdf/1711.04952).

### Local-search guarantees from restricted curvature

**Inspected:** Fujii, ICML 2020, Definition 4, Proposition 8, Theorems 9 and 13.

This work defines the refitted set value f(S)=max over coefficients supported on S of u(w), then obtains local-search approximation guarantees from restricted strong concavity and smoothness. The curvature assumption in Proposition 8 includes the union scale Ω_(2s), not only the matrices seen by a particular bounded edit around one oversized state. A two-group construction whose full union is singular need not satisfy that premise, even if every locally attempted union is well conditioned. The candidate should describe this exact assumption gap rather than claim that restricted-eigenvalue theory has been defeated. [Primary paper](https://proceedings.mlr.press/v119/fujii20a/fujii20a.pdf).

### Addition/deletion interactions and weak submodularity

**Inspected:** Thiery and Ward, COLT 2022, §1, §3 regression setting and spectral-bound discussion; full local-search proof not audited.

The paper introduces an upper submodularity ratio to compare deleting a set with the sum of individual deletion effects, complementing the lower ratio for additions. It gives spectral bounds for regression and analyzes a distorted local-search potential. This is relevant to the claim that individual importance need not imply collective indispensability. The objective is monotone explained variance under a matroid constraint; it is not the candidate's risk-plus-unit-price objective or its atomic-edit peak-width problem. [Primary paper](https://proceedings.mlr.press/v178/thiery22a/thiery22a.pdf).

### Two orthogonal representations: uncertainty geometry

**Inspected:** Elad and Bruckstein (2002), Theorem 1 and its complete elementary proof, including a locally rendered original page because extracted mathematics was missing.

The support-product uncertainty bound for two orthonormal representations is |supp(α)|·|supp(β)| ≥ 1/μ², with μ the largest cross inner product. The shared flat vector and rank-one cross-block used in the candidate satisfy equality in the same Cauchy–Schwarz argument restricted to the two orthonormal systems. Thus the representation geometry has a classical antecedent; its existence alone is not a novelty claim. The theorem does not itself give the candidate's mixed-support refit risk or a structural-edit resource barrier. Completing the systems to full bases can change global coherence, so do not assert literal equality of the completed-basis theorem without checking that point. [Primary paper](https://freddy.cs.technion.ac.il/wp-content/uploads/2017/12/a-generalized-uncertainty-principle.pdf).

## Mathematical scope checks for the candidate (independent deductions)

For the proposed old/new groups, with m>n and normalized target y:

- At the empty model, each new atom has correlation 1/√n with y, greater than the old atom correlation 1/√m. Hence ordinary correlation-greedy growth begins in the compact group. A trapped oversized state is not evidence that an ordinary small-start greedy learner reaches it.
- A fixed dictionary is essential. If admissible births include the target direction y itself, one unit exactly represents the target. If hidden directions can be changed freely, support-edit barriers need not survive.
- Exact refitting of each support removes incomplete coefficient optimization as the cause of a barrier. It does not remove limitations imposed by the candidate dictionary or action neighborhood.
- The global union has a dependence. Conditioning bounds for subsets with at most b new atoms are local to that action family; they do not imply a global sparse-eigenvalue condition on all competitor unions.
- Peak **allocated** unit count and peak **nonzero coefficient** count differ. Zero-output births may consume memory/compute while contributing no effective width. A path theorem must state which is charged and whether a simultaneous add/delete is one admissible operation.
- A barrier to monotone immediate penalized-risk descent does not rule out temporary risk increases, randomized exploration, alternate potentials, restarts, or a global coefficient/sparsity solver.

## Unread or incomplete comparisons

- No implementation code was audited for any listed method. Reported experiment protocols above are from the papers.
- TINY was inspected at arXiv v1, not certified as the newest revision; GNAP at v1. Avoid statements about subsequent versions.
- The hierarchy/Blackwell/successive-refinement literature was not pursued because the current candidate is fixed-dictionary structural recourse, not a hierarchy theorem.
- Sparse PCA s-swap lower bounds, circuit-specific reconfiguration, and general sparse-representation uniqueness remain adjacent leads; a full theorem-level reduction was not established here. A limited matroid-basis comparison was subsequently inspected below.
- The original Frisch–Waugh–Lovell papers were not inspected. The residualization identity should be described as classical linear algebra rather than assigned a novel provenance.

Local source record: `research/sources/elad_bruckstein2002.pdf` and its rendered page preserve the inspected formula. Other sources were inspected through web primary-document views. No numerical experiment or new theorem is claimed by this audit.


## Follow-up audit: closer constructive counterexamples

### Foster–Karloff–Thaler, *Variable Selection is Hard* (2015), Appendix B

**Inspected:** complete Appendix B, pp. 20–21 of arXiv:1412.4832, including its induction for residualized greedy selection.

The construction uses an all-ones target in dimension M, M/2 mutually orthogonal disjoint-pair indicator vectors, and two vectors v± = ±γ + δ·1, with alternating-sign γ and δ=1/√M. The two special vectors exactly represent the target. Nevertheless, the residualized greedy algorithm starts from the empty support and selects all M/2 pair vectors before reaching its error tolerance. This is a substantially closer antecedent than a generic local-minimum result: an exact sparse alternative coexists with a much wider representation reached by greedy growth. Its **from-zero reachability is stronger** than the present state-conditioned construction. [Primary paper, Appendix B](https://arxiv.org/pdf/1412.4832).

**Independent comparison:** normalizing v± gives inner product −(M−1)/(M+1), so their two-column Gram minimum eigenvalue is 2/(M+1). The present compact group is instead orthonormal. Its candidate contribution must be sought in the precise bounded-addition/arbitrary-deletion threshold and exact peak-width path calculation, rather than the existence of an oversized representation or greedy failure. Those formulas were not found in this appendix. Conversely, the present construction does not inherit FKT's small-start greedy trajectory.

### Axiotis–Sviridenko, *Sparse Convex Optimization via Adaptively Regularized Hard Thresholding* (JMLR 2021)

**Inspected:** Algorithm 3, §5.1, and complete §5.2 Lemma 28 proof, pp. 33–35.

Lemma 28 gives an Ω(s*κ²) sparsity obstruction for OMPR from a specified initial support. Its diagonal design has three coordinate groups. OMPR inserts a coordinate maximizing gradient magnitude, deletes a coordinate minimizing coefficient magnitude, and exactly refits. The proof shows that the algorithm keeps replacing one intermediate-group coordinate by another, retaining a Θ(s*κ²) objective gap. Thus exact coefficient refitting alone already fails to rescue a particular grow/delete selection rule. §5.1 also explicitly discusses the Foster–Karloff–Thaler example. [Primary paper](https://jmlr.org/papers/volume22/20-661/20-661.pdf).

**Independent comparison:** this is not failure of every exact-refit exchange. Because the design is diagonal, exchanging a retained I3 coordinate for an I1 coordinate lowers loss by [κ²(1−4δ)−1]/2 > 0 for sufficiently small δ. The rule overlooks that move. The present proposed theorem quantifies over all proposals with bounded additions and arbitrary deletions. Its sharp threshold and path barrier therefore require separate comparison; neither should be described as the first obstruction for refitted sparse selection.

### Limited matroid-reconfiguration check

**Inspected:** Ito et al., *On the Complexity of Reconfiguration Problems*, §3 Proposition 1 and its complete proof; §4's definition of optimizing the worst intermediate objective. Other complexity proofs were not audited.

Proposition 1 states that two bases of the same weighted matroid can be connected by exchanges without ever exceeding the larger endpoint weight. The proof uses a basis-exchange matching and induction. Section 4 already formulates the general optimization of a worst intermediate objective along an edit path. Thus the path-barrier framework itself is established. [Primary paper](https://www.math.uwaterloo.ca/~harvey/Publications/Reconfiguration/Reconfiguration-TCS.pdf).

**Independent comparison:** the unequal-size minimal supports representing one target in the proposed dictionary are not two bases of the same matroid, and refitted risk is not a modular element-weight sum. The matroid-basis theorem consequently supplies neither the proposed risk barrier nor a contradiction. A circuit-specific theorem equivalent to the candidate's exact formula was not located in this brief check; this remains an incomplete novelty audit.
