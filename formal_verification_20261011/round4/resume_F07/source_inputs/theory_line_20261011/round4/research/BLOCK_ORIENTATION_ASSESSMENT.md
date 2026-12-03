# Fixed-subspace birth orientation: bounded mathematical assessment

Status: paper derivation for the HB01 question, 2026-10-13 UTC. No new diagnostic, numerical training, pilot access, formal-verification claim, registry addition, or change to the six-claim Round4 interface. This note has not yet received independent mathematical review. It specializes established Adam basis dependence to the controller's actual zero-input, nonzero-output block birth.

The proposed comparison is useful beyond the single-neuron example: holding an orthogonal outgoing subspace and its common scale fixed makes initial full-gradient clipping and the complete first old-parameter Adam update identical. Therefore the old contribution cancels in comparisons of the full first-step loss derivative, even with arbitrary inherited moments and local ages. This does not freeze old parameters. The result is a mechanism comparison, not a growth policy or a general finite-rate ordering.

## 1. Exact model, orientation, and optimizer conventions

Take a nonempty, fixed training minibatch with input matrix $X\in\mathbb R^{N\times d}$, labels in $\{1,\ldots,C\}$, and augmented input matrix $\bar X=[X,\mathbf1]\in\mathbb R^{N\times p}$, where $p=d+1$. The old network is

\[
 Z_{\rm old}(\theta)=\tanh(XW+b)V+c.
\]

All old parameters, including the output bias $c$, are trainable. Let $g_{\rm old}$ denote the vector of their gradients for mean softmax cross-entropy on this minibatch before insertion. Write

\[
 R=\operatorname{softmax}(Z_{\rm old})-Y,
 \qquad M=\bar X^\top R/N\in\mathbb R^{p\times C}.
\]

Fix $1\le k\le C$, a common scale $s>0$, and an orthonormal-column matrix $D\in\mathbb R^{C\times k}$, so $D^\top D=I_k$. A birth appends incoming weights and biases $U=0\in\mathbb R^{p\times k}$, outgoing rows

\[
 V_{\rm new}=sD^\top\in\mathbb R^{k\times C},
\]

and zero first moments, second moments, and ages on every newborn coordinate. Thus the extra logit matrix is $s\tanh(\bar XU)D^\top$. This is the source `grow` convention; the incoming parameters are zero and outgoing parameters are nonzero.

For $Q\in O(k)$, the rotated birth uses $D_Q=DQ$ and $V_{{\rm new},Q}=sQ^\top D^\top$, with incoming parameters and newborn states still zero. Both births have the same width, outgoing row norms $s$, outgoing Gram matrix $s^2I_k$, class-space projector $DD^\top$, outgoing span, and initial logits on every input. The common scale is essential to this stated orthonormal-basis comparison. Arbitrarily rescaling individual directions is a different intervention.

Use the source Adam rule with a common positive epsilon $\epsilon$, clipping threshold $\kappa>0$, and one common learning rate $\eta\ge0$. The inherited state consists of finite $m_a\in\mathbb R$, $\nu_a\ge0$, and integer local ages $A_a\ge0$, identical between branches. The source uses $\beta_1=.9,\beta_2=.999,\epsilon=10^{-8}$, but the proof permits $0\le\beta_1,\beta_2<1$. There is no weight decay or other optimizer operation. No assumption that arbitrary prescribed old states arose from a particular training history is needed: the comparison is conditional on any common valid input state, including an actual saved state.

All identities below are real-arithmetic identities. Floating-point matrix products and reductions may differ in their last bits; exact bitwise equality is not asserted.

## 2. Equal initial clipping and equal entire old-state update

At insertion, the unrotated and rotated newborn incoming gradients are respectively

\[
 G=sMD,\qquad G_Q=sMDQ=GQ. \tag{1}
\]

The outgoing gradients are zero because their activations are zero. The old gradients are exactly $g_{\rm old}$ in both branches: the initial residuals, old activations, and old outgoing parameters agree. The augmented bias row in (1) is part of the training gradient even though the source's SVD proposal omits this row.

Orthogonality gives

\[
 \|GQ\|_F^2=\operatorname{tr}(Q^\top G^\top GQ)=\|G\|_F^2.
\]

Consequently the norm of the **complete** raw gradient is identical:

\[
 n_0^2=\|g_{\rm old}\|_2^2+\|G\|_F^2,
 \qquad
 \alpha=\min\{1,\kappa/\max(n_0,10^{-300})\}>0. \tag{2}
\]

Equation (2) includes the source's norm floor. In particular, the equality is valid when clipping is active, not only in the unclipped regime. Epsilon and the effective epsilon $\tau=\epsilon/\alpha$ are the same in both branches.

For every inherited coordinate $a$, both branches compute the same

\[
 m_a^+=\beta_1m_a+(1-\beta_1)\alpha(g_{\rm old})_a,
 \quad
 \nu_a^+=\beta_2\nu_a+(1-\beta_2)\alpha^2(g_{\rm old})_a^2,
 \quad A_a^+=A_a+1.
\]

Define the common normalized update

\[
 B_a=\frac{m_a^+/(1-\beta_1^{A_a+1})}
 {\sqrt{\nu_a^+/(1-\beta_2^{A_a+1})}+\epsilon}.
 \tag{3}
\]

Then both branches have exactly the same old parameters $\theta^+(\eta)=\theta-\eta B$, old moments, and old local ages after the complete first step, for every $\eta$. This conclusion includes nonzero old momenta, unequal ages, and the output bias. Old gradients need not vanish and old parameters need not be frozen. The global step counter is incremented equally and is not used for the local-age bias correction.

## 3. Full first-step derivative: old contributions cancel

Bias correction of the zero-state newborn moments gives the exact first incoming update

\[
 U_Q^+(\eta)=-\eta\Phi_\tau(GQ),
 \qquad (\Phi_\tau(A))_{aj}=\frac{A_{aj}}{|A_{aj}|+\tau}.
 \tag{4}
\]

The newborn outgoing parameters remain $sQ^\top D^\top$: their gradients and initial moments are zero. Define

\[
 F_\tau(A)=\langle A,\Phi_\tau(A)\rangle_F
 =\sum_{a,j}\frac{A_{aj}^2}{|A_{aj}|+\tau}. \tag{5}
\]

Let $L_Q(\eta)$ be the mean CE of the **complete** first-step state, with old parameters $\theta-\eta B$, incoming block (4), and unchanged newborn outgoing block. All (L_Q(0)) agree. The loss is differentiable in $\eta$, and the chain rule at zero yields

\[
 L_Q'(0)=-\langle g_{\rm old},B\rangle-F_\tau(GQ).
 \tag{6}
\]

The inner product with $B$ is common. Hence the comparison of full ordinary Adam steps satisfies

\[
 \boxed{\left.\frac{d}{d\eta}\bigl(L_I(\eta)-L_Q(\eta)\bigr)
 \right|_{\eta=0}=F_\tau(GQ)-F_\tau(G).} \tag{7}
\]

This is the precise strengthening of the frozen-old generic result in R04-B1. Its proof uses candidate-independent clipping established in Section 2; it does not discard hidden-feature motion or inherited optimizer state. The coefficient $F_\tau$ alone is still not the full loss-decrease coefficient of either branch. For example, stale inherited momentum may make the common old contribution unfavorable.

If the right side of (7) is positive, differentiability and the common initial loss imply the existence of $\eta_0>0$ such that $L_Q(\eta)<L_I(\eta)$ for $0<\eta<\eta_0$. This existence statement supplies no uniform or checkpoint-specific numerical value of $\eta_0$. General inherited-state finite-rate control would need an additional bound for the moving old-network path; the fixed-old bound below is not such a bound.

For positive epsilon all zero gradient coordinates in (4)-(5) are unambiguous. The limit $\epsilon\downarrow0$ at fixed initial gradient satisfies $F_\tau(A)\to\|A\|_1$ with zero entries contributing zero. This is a continuous-limit statement, not an instruction to run source Adam with epsilon zero on zero coordinates.

The same identities apply directly for any admissible $k$, including four, five, or eight. A signed permutation of the columns leaves $F_\tau$ unchanged, and $G=0$ gives zero in every orientation. No assertion that every nontrivial rotation improves the coefficient is made. Finding a global maximizer over $O(k)$ is outside this assessment.

## 4. Actual three-class softmax/tanh realization, with two births

Reuse the initialized model and batch from R04-B3. Let

\[
 q_1=(1,-1,0)^\top/\sqrt2,\qquad
 q_2=(1,1,-2)^\top/\sqrt6.
\]

Take $N=C=3$, one example from each class, and two input columns $X_{:1}=-6q_1$, $X_{:2}=-3q_2$. The old model has one hidden neuron with zero incoming weights and bias, outgoing row $\mathbf1^\top/\sqrt3$, zero output bias, and zero moments and ages. Its initial logits are zero. Direct substitution gives

\[
 R=\tfrac13\mathbf1\mathbf1^\top-I,
 \qquad M=\begin{pmatrix}2q_1^\top\\q_2^\top\\0\;0\;0\end{pmatrix}.
 \tag{8}
\]

All old gradients vanish: the hidden activation is zero; its outgoing direction is class-constant; and the mean residual is zero. Thus all old updates are zero in this specified initialization. This is a valid initialized network, not a claim about a stored training trajectory.

Use $s=1$ and $D=[q_1,q_2]$. The scale equals the source proposal's clipped mean outgoing norm of the old network. The source SVD of $R^\top X/N$ selects these two directions, up to signs; its omission of the bias row has no effect in this example. The following determinant-one rotation stays inside precisely the same two-dimensional outgoing subspace:

\[
 Q=\frac1{\sqrt2}\begin{pmatrix}1&-1\\1&1\end{pmatrix},
 \qquad
 G=\begin{pmatrix}2&0\\0&1\\0&0\end{pmatrix},
 \qquad
 GQ=\begin{pmatrix}\sqrt2&-\sqrt2\\1/\sqrt2&1/\sqrt2\\0&0\end{pmatrix}.
 \tag{9}
\]

The complete raw gradient norm is $\sqrt5$ in both branches. With clipping threshold 5, $\alpha=1$. More generally, the coefficient comparison at any common $\tau\ge0$, interpreting zero epsilon by continuity, is

\[
 F_\tau(G)=\frac4{2+\tau}+\frac1{1+\tau},
 \qquad
 F_\tau(GQ)=\frac4{\sqrt2+\tau}+\frac1{1/\sqrt2+\tau}.
 \tag{10}
\]

Both denominators on the right are strictly smaller than their corresponding denominators on the left, so $F_\tau(GQ)>F_\tau(G)$ for every finite $\tau\ge0$. At zero the limiting coefficients are $3\sqrt2$ and 3. At the actual epsilon $10^{-8}$, the elementary inequality $x^2/(|x|+\tau)\ge|x|-\tau$ on nonzero entries gives

\[
 F_\epsilon(GQ)-F_\epsilon(G)
 \ge3\sqrt2-3-4\epsilon>1.24. \tag{11}
\]

Thus the SVD basis is not a maximizer of this Adam first-step coefficient even when its entire two-dimensional outgoing subspace, scale, width, Frobenius gradient norm, clipping, and old-state update are held fixed. This is a stronger isolation of basis orientation than the single-unit comparison, which changed the outgoing subspace.

## 5. A finite-rate bound for this witness only

For fixed old logits and any orthonormal $D\in\mathbb R^{C\times k}$, consider the newborn-block loss at incoming $U\in\mathbb R^{p\times k}$ with logits

\[
 z_i(U)=z_{{\rm old},i}+sD\tanh(U^\top\bar x_i).
\]

Put $A_X=N^{-1}\sum_i\|\bar x_i\|_2^2$. Its Hessian, with respect to the vectorized incoming block, obeys the global bound

\[
 \|\nabla_U^2L\|_{\rm op}\le H_{\rm block},
 \qquad
 H_{\rm block}=A_X\left(\frac{s^2}{2}
                 +\frac{4\sqrt2s}{3\sqrt3}\right). \tag{12}
\]

To verify (12), take a direction $E$ and write $a=E^\top\bar x_i$, $h_j=\tanh((U^\top\bar x_i)_j)$, and $p_i=\operatorname{softmax}(z_i)$, $\delta=p_i-e_{y_i}$. The second derivative of the individual CE in this direction is

\[
 (sD\operatorname{diag}(h')a)^\top
 [\operatorname{diag}(p_i)-p_ip_i^\top]
 (sD\operatorname{diag}(h')a)
 +\sum_j\delta^\top(sD_{:j})h_j''a_j^2. \tag{13}
\]

The softmax Hessian has operator norm at most $1/2$: its quadratic form is a variance, at most one quarter of the squared coordinate range, and that range squared is at most twice the squared Euclidean norm. Since $\|D\|_{\rm op}=1$ and $|h'|\le1$, the absolute first term in (13) is at most $s^2\|a\|^2/2$. Also

\[
 |\delta^\top(sD_{:j})|
 \le\max_c(sD_{cj})-\min_c(sD_{cj})\le\sqrt2s,
 \qquad |h_j''|\le4/(3\sqrt3).
\]

The absolute second term is consequently at most $4\sqrt2s\|a\|^2/(3\sqrt3)$. Finally $\|a\|^2\le\|E\|_F^2\|\bar x_i\|^2$; averaging proves (12) by the Rayleigh characterization of the symmetric Hessian norm. Integral Taylor remainder then gives, with $\Psi_Q=\Phi_\tau(GQ)$,

\[
 |L_Q(-\eta\Psi_Q)-L_Q(0)+\eta F_\tau(GQ)|
 \le\tfrac12H_{\rm block}\eta^2\|\Psi_Q\|_F^2. \tag{14}
\]

Here (L_Q(U)) in (14) is the fixed-old block loss, not the general moving-old path of Section 3. They coincide in the witness because its old updates are exactly zero. For that witness, $A_X=16,s=1,H_{\rm block}<26$, and the squared update norms are bounded by 2 for $I$ and 4 for $Q$. Using (11) and adding the two remainders gives, for $\eta>0$,

\[
 L_I^{\rm after}(\eta)-L_Q^{\rm after}(\eta)
 >1.24\eta-78\eta^2.
\]

In particular the source rate $\eta=.003$, positive epsilon $10^{-8}$, and clip threshold 5 give the analytic finite-step inequality

\[
 \boxed{L_I^{\rm after}(.003)-L_Q^{\rm after}(.003)>.003018.} \tag{15}
\]

This is a real-arithmetic calculation, not numerical evidence or a training result. It involves the complete ordinary Adam update of the specified initialization. It gives no finite-rate certificate for arbitrary inherited old states.

## 6. Which conclusions extend, and which do not

The equal old parameters after one step are an exact finite-rate conclusion under the stated interface. Therefore the old logits after that step are also identical in the two branches. This does not make the two total CE values additive in old and new contributions, nor force their finite-rate ordering: CE and the new tanh activations are nonlinear. Their differing predictions generally produce different gradients, clipping factors, old-state updates, and outgoing newborn updates at the second step.

Orthogonal rotation is not a global gauge symmetry of the tanh network. In general $\tanh(AQ)Q^\top\ne\tanh(A)$. The preserved initial function and first-order gradient transformation at $U=0$ do not define an all-time optimizer conjugacy. This distinction separates this note from the exact duplicate-subspace intervention in R04-C2. If all parameters subsequently train, both births have the same architectural width; no claim about improved capacity, function-class inclusion, or useful feature diversity follows.

For a gate batch different from the gradient minibatch, the incoming CE gradient at insertion is a different matrix. Its newborn directional derivative pairs that gate gradient with the training update (4), rather than equaling (5). Equation (7) is a same-minibatch statement. Neither it nor (15) proves gate improvement, eligibility, generalization, later-refit improvement, deletion behavior, or a better compute/performance tradeoff.

Evaluating a predeclared rotation needs the current training matrix $M$, complete old-gradient norm, and common clipping factor. Once $G$ is available, forming $GQ$ costs order $pk^2$ arithmetic and evaluating its coefficient costs order $pk$; it needs no future minibatches or gate outcomes. Any missing current forward/backward calculation must be charged. This is a cost description, not a diagnostic run or a proposed search over rotations.

The matrix result in Sections 1–3 is already a $k$-unit result and therefore applies to the source's actual multi-unit proposals whenever the chosen outgoing columns are orthonormal with common scale. The frozen controller contains a nominal `[4, 8]` menu; the current Round4 kernel declares actual `[4, 5]` and nominal `[4, 8]`. Actual returned column count and class dimension must be used rather than labeling a truncated proposal as eight units. The algebra is independent of these menu labels.

The explicit witness is exactly two units in three classes. Appending zero-gradient directions, embedding this example into a larger class space, or using a block-diagonal $Q\oplus I$ would not supply substantive evidence about typical four/five/eight-unit births. No such padding is offered as a new result. A substantive empirical bridge would need actual nondegenerate block gradients at already exposed checkpoints and separately charged measurements; none are collected here. The note also does not solve or recommend orientation optimization.

## 7. Prior overlap and bounded assessment

Adam's dependence on coordinate orientation is established. Ling, Sharp, and Jacobson derive the coordinatewise first-step normalization and discuss the resulting rotation dependence in Section 3.2; their VectorAdam uses a shared second-moment scale to obtain rotation equivariance (Section 4.1, Proposition 1). See [*VectorAdam for Rotation Equivariant Geometry Optimization*](https://www.dgp.toronto.edu/~zling/vector-adam/vectoradam.pdf).

An especially close source is Singh's Proposition 4.4 and Appendix B.5, which give an exact positive-epsilon, zero-state Adam first-step rotation defect for factorized models; Section 3 states their orthogonal gauge and gradient transformation. See [*The Loss Does Not See the Basis, but Adam Does*, arXiv:2608.05136v1](https://arxiv.org/html/2608.05136v1). That model has a global factorization symmetry, whereas the tanh block here has the relevant initial/tangent relation only. This assessment uses those theoretical statements; it does not independently reproduce that paper's experiments or import its performance conclusions.

The companion `BLOCK_ORIENTATION_PRIOR_ART.md` records the broader block L1-PCA overlap as well. No block-orientation search algorithm is claimed here.

The first-step normalization, noncommutation with rotations, Frobenius invariance, and Taylor argument are inherited elementary mathematics. The useful local specialization is the exact coupling of the controller's initial full clip and arbitrary inherited old Adam state, followed by a realizable CE example and an explicit boundary on what it predicts. This is not an originality claim.

The answer to HB01 is therefore **yes for a bounded mechanism bridge**: fixed-subspace basis rotation provides a multi-unit comparison in which full first-derivative ordering can be studied without freezing old parameters or confounding it with different clipping. It is **insufficient for operational adoption** or for a claim that the actual multi-unit menu benefits. No pilot arm should change on the strength of this note.

## 8. Source snapshot and scope of work

Control was active and the STOP override absent before this assessment. Only this note is written. No diagnostics, numerical training, Lean builds, experiment outcomes, pilot/test files, or formal files were accessed for new measurements. The source reads used to fix the interface are bound below; these are content hashes, not verification certificates.

| File | SHA-256 |
|---|---|
| `research/continuous_20261012/reviews/HB01_NEXT_THEORY_QUESTION.md` | `96465614f47535ed760b8bd811a3a7da53372e7e2469dcdc85e9eec982ae50ae` |
| `theory_line_20261011/round4/research/BIRTH_STEP_GEOMETRY.md` | `f9a6f39c586259681092b7ec18ac80eda61c149e29a01cc2b5b16b9e65ac90d3` |
| `theory_line_20261011/round3/reference/code/controller.py` | `d84189630bfe0f88a9a330262f14d4ecb9bc04f3a54c91d06fb53dad14fe29fe` |
| `experiment_line_20261011/round4/code/kernel.py` | `221ae546ba0f37c8de8aaf722ddf56479712d348d7cbd4c86f7a7c983969806b` |

The six-claim formalization interface remains unchanged. This note does not assign a new stable claim ID or request kernel closure.
