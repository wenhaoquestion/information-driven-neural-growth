# R04-T01: optimizer-preserving widening — primary-source audit

Prepared 2026-10-12 local time. Scope: literature and algebra only; no training, dataset access, test-metric access, or external messages. Read the round4 prompt, collaboration protocol, authorization, and active control; checked that `STOP.json` was absent before new browsing batches. Only this report was written.

## Decision

**Exact Adam trajectory preservation under neuron duplication is directly covered by prior work.** Use it as an implementation control, not a new conjugacy theorem. The remaining project-specific work is matching the actual global clipping rule, per-coordinate ages, epsilon, and schedule. A wider parameterization has a larger unrestricted model class; “zero capacity gain” here means the prescribed dynamics stay within the duplicated subspace and reproduce the narrow model's functions.

The proposed Adam-versus-GradMax first-step diagnostic is useful but combines an existing growth construction with classical Adam/sign geometry. No novelty claim is supported by this targeted search.

## Closest inspected primary sources

### 1. Direct overlap: μpscaling small models (Ma et al., 2026)

Inspected [arXiv:2602.10545v2](https://arxiv.org/html/2602.10545v2), dated 2 July 2026: §2.1–2.3, Proposition 2.4, Appendix C.1 Example C.2, Appendix D state transfer, and the clipping search hit in F.3. Proposition 2.4 establishes all-step equivalence for homogeneous entrywise optimizers. For layer multipliers (k_\ell), Adam uses learning rate (\eta_\ell/k_{\ell-1}) and epsilon (\epsilon_\ell/k_\ell). Appendix D transfers first moments like gradients and second moments with the squared scaling factor. Thus mid-training checkpoint transfer is explicitly included. Zero perturbation retains the narrow trajectory; noise enables departure from that subspace.

**Boundary:** the inspected proof uses entrywise gradient-history maps. Global clipping couples coordinates and is not covered by that hypothesis as written. F.3 mentions clipping in GPT experiments, but supplies no clipping conjugacy rule. Code was not inspected; no claim is made that the implementation satisfies exact equivalence with active clipping. This is the closest source and must receive primary attribution.

### 2. Earlier optimizer-state/schedule precedent: Staged Training (Shen et al., ICML 2022)

Inspected [full PMLR paper](https://proceedings.mlr.press/v162/shen22f/shen22f.pdf), §2.1–2.2, §3.1–3.3 and optimizer/schedule ablations in §6/Figure 3. Training state includes weights, Adam moments, and learning-rate schedule. Equations (5)–(6) request growth maps compatible with gradients and squared gradients; §3.3 explicitly discusses 0.5/0.25 state scaling. Resetting all state can destabilize post-growth training.

Its term *training-dynamics preserving* means matching the loss-decrease-versus-compute rate of a **target wide model trained from scratch** at matched loss (§2.2.2, Eq. 2). It does not mean exact equality with the narrow model at every future step. It is strong prior art for treating optimizer state and schedule as part of the structural intervention, but is not the same theorem as the proposed narrow-trajectory control.

### 3. Static duplication: Net2Net (Chen, Goodfellow, Shlens, ICLR 2016)

Inspected [arXiv:1511.05641v4](https://arxiv.org/html/1511.05641v4), §2.2–2.3, Algorithm 1 and Figure 2. Net2Wider copies incoming weights and divides each outgoing weight by the number of copies of its source neuron. This establishes identical outputs at insertion for elementwise activations, including tanh. Biases are handled as constant-input weights. The paper discusses adding noise or training randomness to break copy symmetry. The inspected construction does not give an Adam moment/epsilon/learning-rate map guaranteeing equality of the continued narrow and wide trajectories. Do not attribute that later guarantee to Net2Net.

### 4. Network Morphism (Wei et al., ICML 2016)

Inspected [full PMLR paper](https://proceedings.mlr.press/v48/wei16.pdf), §3.3–3.4.1, especially Eqs. (12)–(18). Standalone width morphing keeps the new paths' summed contribution zero; one side can be zero and the other arbitrary. The paper treats nonlinear morphing through parameterized activations. Its relevant guarantee is function preservation at morphing, not continued Adam trajectory equality. The report's tanh-duplication conclusion follows directly from Net2Wider's copy-and-divide formula; it does not rely on Network Morphism's narrower characterization of Net2Net.

### 5. Splitting Steepest Descent (Liu, Wu, Wang, NeurIPS 2019)

Inspected [arXiv:1910.02366v2](https://arxiv.org/pdf/1910.02366v2), §2.1–2.3, Theorems 2.2–2.4 and the proof of Theorem 2.3. A duplicate with equal outgoing weights and opposite displacements is chosen using a minimum splitting-matrix eigenvector. The Taylor expansion separates ordinary parameter movement from a second-order splitting contribution. This deliberately seeks a departure from the duplicated subspace, unlike a trajectory-preserving control. The inspected statements provide neither Adam state transfer nor an epsilon/clipping-aware equality theorem.

### 6. Optimizer-state symmetry intervention: SPARKLING (Yu et al., 2026)

Inspected [arXiv:2602.02472v2](https://arxiv.org/html/2602.02472v2), dated 29 June 2026, §4.1–4.2.1 and Appendix K. Symmetric copied states or resetting every state maintain copy symmetry. Equation (24) instead retains old optimizer states and resets only new states, deliberately allowing different subsequent updates; learning-rate re-warmup is also asymmetric. AdamW and Muon are discussed. This is direct prior art for distinguishing optimizer-state interventions from parameter/function preservation. It is not an exact narrow-trajectory control, and its RMS-preservation goal is distinct from equality of every output. Code and claimed compute savings were not independently audited.

### 7. Adam scaling and sign geometry

Inspected [Kingma–Ba, arXiv:1412.6980v9](https://arxiv.org/pdf/1412.6980v9), Algorithm 1 and §2.1. The moment recurrences, bias corrections and epsilon placement make the first-step formula below immediate. The familiar gradient-rescaling invariance in §2.1 assumes epsilon zero; with nonzero epsilon its scaling must also be accounted for.

Inspected [Balles–Pedregosa–Le Roux, The Geometry of Sign Gradient Descent](https://arxiv.org/html/2002.08056), §2 Eq. (5), §3.1.2 Eq. (11), Table 1 and Lemma 2. Adam is related to a variance-damped momentum-sign update; sign descent uses maximum-norm geometry and the dual L1 gradient norm. Also inspected [Balles–Hennig, Dissecting Adam](https://proceedings.mlr.press/v80/balles18a/balles18a.pdf), §1.4–2.1/Eqs. (12)–(14), comparing sign and gradient directions via local loss improvement. These are established geometric principles, not new consequences of structural growth.

## Independent specialization and clipping audit

The following is an algebraic check for the proposed single-hidden-layer control, not a new theorem claim. Write (f(x)=V\tanh(Wx+b)+c); duplicate neuron (j) exactly (r_j\geq1) times. Each copy gets (W_j,b_j,V_j/r_j). Use the same ordered minibatches and learning-rate schedule, and couple any stochastic operations so copies see the same randomness.

For each copy, the loss gradients are (g'_{W_j}=g_{W_j}/r_j), (g'_{b_j}=g_{b_j}/r_j), and (g'_{V_j}=g_{V_j}); (g'_c=g_c). If the scalar clipping multiplier is shared between the narrow and wide computations, the Adam map is:

| Quantity | Incoming weights and hidden bias | Outgoing weights | Output bias |
|---|---|---|---|
| Parameter | copy unchanged | divide by (r_j) | unchanged |
| First moment | divide by (r_j) | copy unchanged | unchanged |
| Second moment | divide by (r_j^2) | copy unchanged | unchanged |
| Epsilon | divide by (r_j) | unchanged | unchanged |
| Learning rate | unchanged | divide by (r_j) | unchanged |
| Bias-correction age | inherit original age | inherit original age | unchanged |

Direct substitution into the moment recurrences preserves their scaling. The normalized incoming update is unchanged; the outgoing update is divided by (r_j). This gives an induction on optimizer steps. For uniform duplication, set every (r_j=r). Per-neuron duplication needs per-coordinate or suitable parameter-group hyperparameters. Resetting ages or moments does not implement this map.

**Global Euclidean clipping is the concrete implementation trap.** Define (A_j=\|g_{W_j}\|_2^2+|g_{b_j}|^2) and (B_j=\|g_{V_j}\|_2^2). The ordinary norms satisfy

\[
 \|g\|_2^2=\sum_j(A_j+B_j)+\|g_c\|_2^2,
 \qquad
 \|g'\|_2^2=\sum_j(A_j/r_j+r_jB_j)+\|g_c\|_2^2.
\]

Consequently the same fixed clipping threshold generally produces a different multiplier. A single constant threshold rescaling cannot correct all gradient configurations. One sufficient implementation is to compute the wide clipping norm as

\[
 N_{\rm pull}^2=
 \sum_{j,\alpha=1}^{r_j}
 \left[r_j\bigl(\|g'_{W_{j\alpha}}\|_2^2+|g'_{b_{j\alpha}}|^2\bigr)
       +r_j^{-1}\|g'_{V_{j\alpha}}\|_2^2\right]
 +\|g'_c\|_2^2.
\]

On the duplicated subspace this equals the narrow norm. Apply the original clipping function to this norm, then feed the resulting common multiplier into Adam. This preserves the inductive gradient scaling even when clipping is active. Merely invoking Adam's scale invariance is insufficient: clipping factors can vary over time and then do not factor out of historical moments. This calculation is an implementation specialization; its absence from inspected papers does not establish novelty.

The above assumes no weight decay. Coupled L2 decay additionally needs incoming coefficients divided by (r_j) and outgoing coefficients multiplied by (r_j). Decoupled decay needs unchanged incoming coefficients and outgoing coefficients multiplied by (r_j), preserving the learning-rate-times-decay product. Width penalties and structural selection decisions are separate from predictive function equality. Finite-precision summation may differ, so test numerical agreement with stated tolerances rather than claiming bitwise equality.

## GradMax versus the actual first Adam step

Inspected [GradMax, arXiv:2201.05125v3](https://arxiv.org/html/2201.05125v3), §3 Eqs. (5), (10)–(12), §4.1–4.2 and Appendix D. Its criterion maximizes squared Frobenius gradient norm, motivated by ordinary gradient descent. Zero incoming weights preserve outputs; outgoing directions come from SVD. Tanh is explicitly allowed. CIFAR training uses SGD with momentum 0.9; Appendix D restricts teacher–student training to constant-rate gradient descent to avoid optimizer confounds. The Adam mention in §4.1 concerns solving the auxiliary GradMaxOpt initialization problem. No explicit L1-versus-L2 correction for a fresh Adam growth step was found in these inspected sections. ImageNet optimizer details and official implementation were not independently checked.

Local code inspection, **not execution**: `experiment_line_20261011/code/adaptive.py:43–58` uses common global clipping, per-coordinate ages, epsilon (10^{-8}), and initializes new moments/ages to zero. `proposal` at lines 101–110 forms the SVD matrix without the bias column. Therefore any optimizer-matched score that includes the actual hidden-bias update must include that additional gradient coordinate.

For a new block with raw gradient (g(D)), clipped by scalar (a(D)>0), its first bias-corrected Adam update is exactly

\[
 \Delta\theta_{\rm new}
 =-\eta\frac{a(D)g(D)}{|a(D)g(D)|+\epsilon},
 \quad
 g(D)^\top\Delta\theta_{\rm new}
 =-\eta\sum_i\frac{g_i(D)^2}{|g_i(D)|+\epsilon/a(D)}.
\]

For coordinates well above the epsilon floor, this is approximately (-\eta\|g(D)\|_1), not (-\eta\|g(D)\|_2^2). This identity follows from the existing Adam rule. It is the **new-block first-order contribution to the same minibatch objective**, not a finite-step loss guarantee. Important limits:

- Candidate-dependent global clipping changes the updates of inherited old coordinates too. Their moments can be nonzero. Compare the full update's inner product with the full loss gradient if claiming a total first-order improvement.
- A gradient from one batch and loss from another require a cross-gradient inner product; squared-gradient/L1 expressions no longer describe that other loss.
- The finite Adam step has a Taylor remainder and all later gradients change. Ranking this score does not certify one-step actual loss, later refitting, held-out benefit, or compute savings.
- With zero new incoming weights, the new outgoing gradient is zero at insertion, but the incoming and hidden-bias gradients need not be. An inherited global age instead of a fresh per-coordinate age would change the formula; the inspected code uses fresh ages.

An SVD direction versus one cheap sign-informed direction is therefore a defensible fixed-state diagnostic. Freeze equal outgoing norms, compute both scores on the same training minibatch, preserve exact optimizer semantics, and charge proposal/scoring work. If later pursued, any substantive contribution must come from reproducible usefulness beyond these known algebraic facts.

## Scope, provenance, and hashes

This was a targeted search, not proof that all related work has been found. Primary full-paper sections listed above were inspected. No source-code verification of the cited papers, exhaustive citation search, or empirical validation was performed. Secondary search summaries served only as leads. Versioned arXiv identifiers and PMLR PDF URLs identify the inspected publications; no downloaded-paper byte hashes are asserted.

Local SHA-256 at this audit checkpoint:

| Input | SHA-256 |
|---|---|
| `research/continuous_20261012/CONTROL.json` | `04a507ebfd4a9bf3f211ed80ebce1fba3c72d77e4c5b1e4ded9d71d3259ba69b` |
| `research/continuous_20261012/COLLABORATION_PROTOCOL_EN.md` | `ce14ac87947d1431d7e9f6ece6dab91e5049ddc36f34c22fcb5ea4b6cb044290` |
| `research/continuous_20261012/THEORY_ROUND4_PROMPT_EN.md` | `251100618530b94e00a4b3817fef0e7d82c85e1136946fe218a7f5c1a5ef5ee1` |
| `research/continuous_20261012/AUTHORIZATION.md` | `90912552e14fdb06ee3160cf7ab5890b9640a4fcf7e7735f92930e468f9da006` |
| `experiment_line_20261011/code/adaptive.py` (current observed source, not claimed historical freeze) | `f39cc01147953a3ebe924dc01df6a07464ff8f6b410cd469c788c7a210e49849` |

The report's own SHA-256 is returned to the parent separately to avoid a self-referential file hash.
