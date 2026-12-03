# Adversarial audit: retaining information for future structural learning

Inspected 20 September 2026 UTC. This report is an independent objection record, not a novelty certificate. It follows full reading of both Phase IV instructions, `phase4/research/independent_retained_moments.md`, and `phase4/new_research/evidence/manuscript/retained_theory.tex`. Earlier artifacts were not edited. Public full texts and extracted text are preserved in `sources/`; `source_manifest.json` records hashes.

## Verdict

**Do not select the generic retained-information characterization as the central new contribution.** Its most natural formulations are inherited optimal recovery, strong coresets, kernel mean matching, or approximate conditional-gradient optimization. "Future identities were not precommitted" does not escape a theorem that holds simultaneously over an entire fixed class. The relevant distinction is whether the encompassing class was fixed and covered, rather than whether a finite list of proposals was named before the data.

There remains a scientifically meaningful intersection: updating a bounded-memory historical objective when the *feature generator itself changes*, and showing that this makes an actual trainable new unit discoverable under an explicit computation budget. Existing algorithmic work already recognizes the changing-embedding problem. An exact new resource tradeoff or a practically substantial new algorithmic consequence would have to do the work; the conceptual observation is insufficient. No such theorem is established in this report.

## Three reductions that defeat easy novelty claims

### R1. Uniform approximation already covers adaptively discovered candidates

Let a dataset induce objective `F(f)` on a class `F_B` containing every model the learner can produce with its declared total parameter budget. Let a retained representation produce `Ftilde` and suppose one event gives

`sup_{f in F_B} |F(f) - Ftilde(f)| <= epsilon`.

Every adaptive sequence in `F_B` is covered on that same event, regardless of how many queries were made or how the candidates were optimized. If the retained-data optimizer returns `fhat` with `Ftilde(fhat) <= inf_F_B Ftilde + eta`, then

`F(fhat) <= inf_F_B F + eta + 2 epsilon`.

Proof: for every comparator `f`, `F(fhat) <= Ftilde(fhat)+epsilon <= Ftilde(f)+eta+epsilon <= F(f)+eta+2epsilon`; take the infimum. Similarly, the error in any adaptively selected pairwise loss difference is at most `2 epsilon`. This is a deterministic consequence of a strong coreset/uniform-convergence event. Adding a growth-specific name or storing the representation separately from weights changes none of these steps.

The genuine difficulties are constructing the coreset online at the claimed storage budget, keeping the encompassing model class meaningful, and obtaining small `eta` within the charged computation. The theorem cannot replace those obligations. Multiplicative loss coresets can also yield additive guarantees on a bounded-risk region; care is needed when gains are small differences of large risks.

### R2. Exact moments for a continuum of future actions remain optimal recovery

For the project's finite input law, unknown label mean `g in [-1,1]^m`, observation `Lambda(g)=B^T diag(mu)g`, and an arbitrary family of symmetric prediction changes `h_theta`, let

`G(g) = sup_theta <h_theta,g>`.

Each action value is linear in the unknown object, so `G` is a supremum of linear functionals on a convex set containing zero. Foucart's Theorem 1 below directly covers minimax estimation of this quantity from `Lambda(g)`, including infinite index sets. Thus replacing a supplied single pair by a continuum of trainable future actions does not by itself create a new optimal-recovery theorem. Foucart's observation-error lifting applies to bounded retained-moment error. Its Theorem 3 also treats differences of suprema. The symmetric-pair reduction is exact; arbitrary Brier offsets require an affine/homogenization step and should not be silently dropped.

Crucially, estimating the maximum value is not finding its maximizer. An estimator for `G(g)` can certify that improvement exists without outputting a trainable feature. Any claim about discovery must include a constructive optimization result and its cost. A finite LP over an oracle-provided dictionary does not solve continuous neural discovery.

### R3. Uniform score retention plus weak feature search gives a standard approximate oracle

Let the true feature score be `s(theta)`, its retained approximation `stilde(theta)`, and suppose `sup_theta |s-stilde| <= epsilon`. If search returns `thetahat` with `stilde(thetahat) >= sup stilde - eta`, then

`s(thetahat) >= sup s - 2 epsilon - eta`.

Proof: apply the two approximation inequalities to the selected point and an arbitrarily near-optimal true point. Inserting this inequality into a smoothness-based descent argument or Frank-Wolfe recurrence is an approximate linear-minimization-oracle proof. A memory-based implementation can be useful, but the composition requires an additional nontrivial rate, construction, or separation before it is a substantial theoretical contribution.

## Theorem and algorithm comparisons

### PA1 — Optimal recovery of the best action value

**Simon Foucart, _Optimal Algorithms for Nonlinear Estimation with Convex Models_.** arXiv:2512.20826v1, submitted 23 December 2025; arXiv lists no later revision. Also inspected current [author manuscript `OR_NonlinearQ_v3.pdf`](https://foucart.github.io/publi/OR_NonlinearQ_v3.pdf), listed as a preprint on the [author's publication page](https://foucart.github.io/papers.html). Filename v3 is not an arXiv v3 claim. Relevant locations: Theorem 1 and its full proof, pp.3–4; Theorem 3 statement and pp.4–7 proof structure; §2.3 p.8; Proposition 5 pp.10–11.

Theorem 1 supplies an optimal sup-affine reconstruction for a sup-linear target on a convex model containing zero, from fixed linear observations. Its proof uses identical-observation fibers, a doubled model, dominated Hahn–Banach extension, and affine envelopes. §2.3 treats bounded errors by adjoining the error vector to the unknown object. This includes R2's best-gain value. It does not supply neural maximizers, streaming updates, or finite-precision memory bounds. The exact single-gain formula in the prior project is a simpler symmetric convex optimal-recovery instance. **Disposition: generic characterization inherited; structural discovery remains outside this result.**

### PA2 — Historical gradients beyond the current fitted model

**Lukas Balles, Giovanni Zappella, Cédric Archambeau, _Gradient-Matching Coresets for Rehearsal-Based Continual Learning_.** [arXiv:2203.14544v1](https://arxiv.org/abs/2203.14544), 28 March 2022, no later revision listed. Inspected §§2–3 completely, Algorithms 1–2, cost discussion, Appendix A.4, and methods paragraphs of §5. A short earlier version was a NeurIPS 2021 workshop contribution; do not label this manuscript a main-track NeurIPS paper.

The algorithm matches aggregate gradients over a distribution of random model initializations, using finite projected gradient embeddings and OMP. Algorithm 2 retains the full historical target embedding while selecting a coreset from retained examples plus the new batch. Appendix A.4 explicitly notes that changing embeddings prevent exact target accumulation; its local variant instead approximates the target using retained data. Thus storing information useful away from the present fitted parameters is already an algorithmic objective. The guarantee is not uniform over all future architectures; the initialization-distribution error can miss rare directions. **Disposition: fixed-probe gradient memory strongly overlapped; genuinely changing-feature guarantees still require research.**

### PA3 — Gradient approximation and optimization error

**Krishnateja Killamsetty, Durga S, Ganesh Ramakrishnan, Abir De, Rishabh Iyer, _GRAD-MATCH: Gradient Matching based Data Subset Selection for Efficient Deep Model Training_.** [ICML 2021, PMLR 139:5464–5474](https://proceedings.mlr.press/v139/killamsetty21a.html). Inspected main Theorem 1, Algorithms 1–2, §3, and supplement B.1 proof through the convex telescoping bound, including its normalization assumptions.

Theorem 1 bounds optimization error by the standard optimization term plus averaged gradient mismatch. The proof explicitly invokes convexity and normalized subset weights, assumptions more visible in the appendix than the abbreviated statement. The algorithm can re-evaluate the complete training set when refreshing its subset. Therefore it is not an equal-access online bounded-memory comparator without adaptation. Conversely, calling the retained approximation error an "adaptation deficit" does not create a new convergence theorem. **Disposition: gradient-error-to-optimization composition inherited; no general nonconvex global-learning guarantee.**

### PA4 — Uniform query coresets and streaming

**Vladimir Braverman, Dan Feldman, Harry Lang, Adiel Statman, Samson Zhou, _New Frameworks for Offline and Streaming Coreset Constructions_.** [arXiv:1612.00889v3](https://arxiv.org/abs/1612.00889), revised 18 September 2022. Inspected Definitions 1.3–1.10, Theorem 1.1, Algorithm 0, and the §2 proof's reduction to relative sampling. Full application-specific proofs were not independently audited.

A coreset event preserves every query in the specified query space. Sensitivity sampling has size scaling `O(t epsilon^-2 [d log t + log(1/delta)])` with total sensitivity upper bound `t` and query-space dimension `d`. Identifying queries with feasible grown predictors proves R1's adaptation claim without changing the coreset theorem. Applicability still requires finite sensitivity and a valid construction; arbitrary neural classes can make the resulting bound large or useless. **Disposition: adaptively chosen identities within a covered class inherited; unknown/changing query classes are not automatically covered.**

### PA5 — Feature generation as conditional-gradient optimization

**Francis Bach, _Breaking the Curse of Dimensionality with Convex Neural Networks_.** [JMLR 18(19):1–53, 2017](https://jmlr.org/papers/v18/14-546.html). Inspected §2.5 pp.8–11, including the duality derivation and approximate-oracle discussion, plus §3.2–3.3 and §5.5 statements about the feature-search subproblem.

The method grows a convex combination of continuously parameterized units. The linear oracle maximizes correlation with the negative functional gradient; coefficient correction and local feature fine-tuning are explicitly discussed. Existence and statistical adaptation are separated from the potentially hard nonconvex neuron-addition problem. R3 maps retained scores directly to an approximate oracle. **Disposition: residual-guided learned feature additions and oracle convergence inherited; the burden is an efficient, memory-limited oracle with a new guarantee.**

### PA6 — Architecture adaptation with statistical bounds

**Corinna Cortes, Xavier Gonzalvo, Vitaly Kuznetsov, Mehryar Mohri, Scott Yang, _AdaNet: Adaptive Structural Learning of Artificial Neural Networks_.** [ICML 2017, PMLR 70:874–883](https://proceedings.mlr.press/v70/cortes17a.html). Inspected Theorem 1, its supplement proof reduction to the preceding DeepBoost bound, §5.2, Figure 3 pseudocode and weak-learner options.

Architecture and weights are selected jointly using a complexity-penalized empirical objective, with previously learned representations feeding later subnetworks. Candidate generation may use random networks or direct training; its general search can be hard. A statistical guarantee over the enclosing function class allows data-dependent architectures. Observations are an available training sample rather than a bounded online store. **Disposition: learned, data-dependent structure plus bounds is established; an online resource separation would require a different theorem.**

### PA7 — Trainable additions from a residual functional direction

**Manon Verbockhaven, Sylvain Chevallier, Guillaume Charpiat, Théo Rudkiewicz, _Growing Tiny Networks: Spotting Expressivity Bottlenecks and Fixing Them Optimally_.** [arXiv:2405.19816v2](https://arxiv.org/abs/2405.19816), 12 December 2024. Inspected §3.2, Propositions 3.2–3.3, Appendix C.2 fully connected derivation, and its linearization premise. Author ordering here follows the checked arXiv record.

After subtracting attainable existing-parameter motion, its proxy addition problem uses a whitened residual cross-moment; truncated SVD yields optimal added weights and a sum-of-squared-singular-values proxy improvement. The paper distinguishes its jointly optimized problem (7) from sequential residual problem (8). These are empirical and first-order/linearized statements, not a finite-sample global neural optimization result. **Disposition: storing residual cross-moments and growing from their spectrum is strongly overlapped. A new changing-summary mechanism must identify its additional consequence.**

### PA8 — Adaptive sketches can fail despite individual-query guarantees

**Moritz Hardt and David P. Woodruff, _How Robust are Linear Sketches to Adaptive Inputs?_** [arXiv:1211.1056v1](https://arxiv.org/abs/1211.1056), 5 November 2012; STOC 2013. Inspected Theorem 1.1, definitions of the norm gap problem, §5 algorithm and proof assembly, and Theorem 7.1. The complete chain of Gaussian technical lemmas was not independently verified.

For fixed low-dimensional sketch row space, polynomially many adaptive queries can produce a norm-estimation failure even when the reconstruction algorithm has unrestricted computation. Its attack is materially stronger than selecting a nullspace vector while being given the sketch matrix. The setting is adversarial query inputs to a fixed sketch, not automatically a stochastic learner's historical sample store. **Disposition: generic adaptive-sketch warning inherited; transferring the theorem requires a valid observation mapping.**

### PA9 — Actual bit-memory/sample tradeoffs

**Vatsal Sharan, Aaron Sidford, Gregory Valiant, _Memory-Sample Tradeoffs for Linear Regression with Small Error_.** [arXiv:1904.08544v2](https://arxiv.org/abs/1904.08544), revised 10 October 2020. Inspected Theorem 1, branching-program model, §4 proof assembly, and §5–§6 mechanism at the level of the stopping and significant-vertex lemmas; not a complete independent verification of every concentration lemma.

A branching-program width counts all data-dependent memory states. The lower bound treats Gaussian covariates and exponentially small bounded label noise, with a stringent small-error regime; it already implies prediction-error bounds through Gaussian isotropy. Mapping a vector to a learned neuron does not by itself add a neural consequence. The prior project's population-moment rank is not this bit-memory model. **Disposition: any proposed neural memory lower bound must exhibit a genuine strengthening rather than rename a streaming regression lower bound.**

### PA10 — Current representation-certification boundary

**Zijie Huang, _Self-Certification of Representation Adequacy: Sequential Certification at Minimum Task Loss_.** [arXiv:2608.02267v2](https://arxiv.org/abs/2608.02267), revised 12 September 2026, remains latest in the checked record. Read the exact §5.1–5.4 boundary discussion in [author HTML](https://arxiv.org/html/2608.02267v2). Full v2 main proofs were not re-audited here. Local direct downloads returned HTTP 406, while web HTML was accessible.

The current version explicitly leaves representation repair and certification-dependent switching outside its fixed-kernel theorem. This is evidence of a stated open direction, not evidence that all repair results are new or that classical controlled-inference machinery cannot apply. **Disposition: do not cite v1 as current; do not count restating §5.3's question as a contribution.**

### PA11 — Blackwell comparison remains an unresolved source-access item

David Blackwell, _Equivalent Comparisons of Experiments_, Annals of Mathematical Statistics 24(2):265–272 (1953), DOI [10.1214/aoms/1177729032](https://doi.org/10.1214/aoms/1177729032). The publisher route exposed only an iframe, and the Berkeley primary scan route returned 403 through web and an empty direct download. Full original proof was therefore **not inspected in this run**. No claim of a completed Blackwell theorem audit is made. The elementary deterministic reductions above do not depend on treating this inaccessible source as verified. If a final theorem claims a new statistical sufficiency ordering, obtaining and checking the original/general deficiency comparison is a mandatory unresolved step.

## What could still be worth investigating

One narrowly stated problem survives these *particular* comparisons, without being certified new:

Given an online learner with `b` finite-precision words and a mutable feature generator `phi_theta`, can it update a retained empirical objective so that a bounded-time optimization routine discovers a new nonlinear feature with a provable risk improvement, when all historical raw samples except its budgeted state have disappeared? Compare at identical access times with (i) reservoir replay, (ii) fixed random gradient-probe GMC, (iii) a fixed-width online learner, and (iv) a full-history oracle diagnostic. The consequence must involve a sharp resource advantage or failure boundary that a fixed-class coreset theorem and an approximate Frank-Wolfe oracle cannot already imply.

The difficult interaction is historical target drift: new feature coordinates cannot be retrospectively accumulated from discarded data. A fixed all-future-features kernel avoids this only by paying its effective dimension; a replay store avoids it only by sampling error and optimization cost. It is possible that a meaningful theorem would characterize this tradeoff, but this report provides no matching lower/upper construction. The result may also be that no advantage survives competent random retention; that would be a useful negative result if established under visible budgets.

## Falsification and implementation controls

1. **Fixed-class escape:** if the proposed action family fits one precommitted class with a standard small coreset, the adaptivity slogan has no novelty force.
2. **Gradient-zero trap:** matching present gradients can preserve a stationary point while discarding a useful new-feature score. This is a known limitation unless a new quantitative consequence is proved. Compare against random-initialization GMC, not only local gradients.
3. **Average-to-uniform gap:** a small score error averaged over probes does not control a rare best candidate. A family with one nonzero score among `M` uniform probes has mean-squared error `1/M` while its maximum error is one.
4. **Oracle leakage:** allowing exact historical loss evaluation to choose a new feature while calling the retained state bounded makes the resource comparison invalid.
5. **Uncounted storage:** weights, optimizer states, feature generators, probe seeds, indices, and target embeddings all count; a tiny replay set can have a large hidden gradient matrix.
6. **Optimization escape:** a fixed-capacity nonlinear online model may already discover the desired feature. A parameter-count match alone is inadequate; show compute and access timing.
7. **Gate explanation:** a superior acceptance test or release of old labels may explain gains. Use the same gate and data schedule when testing a new memory principle.
8. **Supplied dictionaries:** precommitted feature dictionaries can test information geometry but cannot establish trainable discovery.

## Completion and exact next steps

Completed: major natural memory claims were reduced or strongly overlapped at theorem/algorithm level; the directly relevant changing-embedding limitation in GMC was located; current arXiv versions were checked; public source copies and extraction evidence were preserved.

Next if the root selects memory: state one exact finite-precision model and an optimization-aware claim; prove a separation against PA2/PA4/PA5 rather than only local-gradient memory; freeze and run resource-matched controls. Next if the root selects another route: retain this report as a rejected-direction record and refresh the comparison around the actual theorem. No publication-readiness or priority conclusion follows from this audit.
