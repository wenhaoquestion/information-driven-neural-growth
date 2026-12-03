# R04: the first Adam step of a zero-input tanh birth

Status: paper derivations and an explicit analytic counterexample. No training experiment, performance recommendation, novelty claim, or Lean verification. This note studies the actual source convention of zero newborn incoming parameters and nonzero newborn outgoing parameters. Its generic loss-change theorem freezes old parameters; an explicitly constructed special case also has zero old updates and therefore realizes the same result under a full ordinary Adam step.

## Source interface and bounded question

In `experiment_line_20261011/round2/code/controller.py`, `grow` appends W=0, b=0 and the proposed nonzero outgoing rows V, with new first/second moments and ages all zero. Initially tanh(0)=0, so these births preserve every logit. Their outgoing gradients vanish, but their incoming gradients need not vanish. The inherited optimizer uses Adam with beta1=.9, beta2=.999, epsilon=1e-8, global Euclidean gradient clipping at 5, and coordinate-local ages. The proposal's SVD uses the matrix residual^T X/N, excluding the hidden-bias gradient; all-parameter training subsequently includes that bias.

The bounded question is whether maximizing the newborn incoming gradient's Euclidean norm also maximizes its first Adam loss-decrease coefficient. In general it does not. The SVD initialization in [Evci et al., *GradMax: Growing Neural Networks using Gradient Information*](https://openreview.net/pdf?id=qjN4h_wwUO) solves a gradient-norm objective. The result below does not dispute that objective, its solution, or the paper's empirical findings. It identifies the different geometry induced by the specific zero-state Adam update.

The single-neuron counterexample is a mathematical initialization, not a claim that a stored training trajectory reached it. The controller's default menu births multiple units; the single-neuron example refutes a general Adam-optimality interpretation, not a claim about the measured behavior of that default menu.

## R04-B1: exact first-step update and first-order loss coefficient

Let N>0 examples have augmented input matrix \(\bar X=[X,\mathbf1]\in\mathbb R^{N\times(d+1)}\), labels y, and fixed old-network logits \(Z_0\in\mathbb R^{N\times C}\). Let

\[
 R_{ik}=\operatorname{softmax}(Z_{0,i})_k-\mathbf1\{y_i=k\},
 \qquad M=\bar X^\top R/N.
\]

Append one hidden tanh neuron with incoming \(u\in\mathbb R^{d+1}\), outgoing \(v\in\mathbb R^C\), and initial u=0. Its logits are

\[
 Z_i(u)=Z_{0,i}+\tanh(\bar x_i^\top u)v.
\]

Fix v while considering its first update. The newborn first/second moments and age are zero. Let \(g=Mv\) and let \(\alpha(v)>0\) be the global clipping multiplier computed at this initial state. Epsilon \(\epsilon>0\) is fixed. When old parameters are frozen, the first Adam parameter update is exactly

\[
 u(\eta)=-\eta\psi_v,
 \qquad (\psi_v)_a=
 \frac{g_a}{|g_a|+\epsilon/\alpha(v)}. \tag{B1}
\]

The newborn outgoing update is zero. If \(L_v(u)\) is mean CE on these same examples, then

\[
 \left.\frac{d}{d\eta}L_v(u(\eta))\right|_{\eta=0}
 =-F_\epsilon(v),
 \quad
 F_\epsilon(v)=\sum_{a=1}^{d+1}
 \frac{(Mv)_a^2}{|(Mv)_a|+\epsilon/\alpha(v)}. \tag{B2}
\]

**Proof.** At u=0, tanh'(0)=1, so the chain rule gives incoming gradient Mv. The outgoing gradient is mean tanh(0)R=0. After clipping, the incoming gradient is alpha(v)g. Because m=v_second=0 and age=0, the first bias-corrected Adam moments are exactly alpha(v)g and alpha(v)^2 g^2, independently of beta1 and beta2. Substitution into Adam yields (B1). The outgoing gradient/moments are zero, so its update vanishes. By the chain rule along the affine path u(eta), the derivative of L_v at eta=0 is \(-g^\top\psi_v\), proving (B2). □

There are two explicit clipping conventions for the frozen-old intervention. One may clip only the incoming newborn gradient, giving \(\alpha(v)=\min\{1,G/\|Mv\|\}\). Alternatively, compute the learner's complete initial gradient, including the old-coordinate vector \(g_{\mathrm{old}}\), and hold the old parameter update at zero; then

\[
 \alpha(v)=\min\left\{1,
 \frac{G}{\sqrt{\|g_{\mathrm{old}}\|^2+\|Mv\|^2}}\right\}. \tag{B3}
\]

The old initial gradient is independent of v because the added feature is initially zero. Both conventions give (B1)-(B2); they must not be mixed silently. In (B3) the full-gradient zero-norm convention gives alpha=1. The coefficient includes the candidate-specific alpha. Treating alpha as constant across candidates without checking it can change the finite-epsilon ranking.

For fixed v and positive alpha, put \(\tau=\epsilon/\alpha\). For each nonzero g_a,

\[
 \frac{g_a^2}{|g_a|+\tau}
 =|g_a|-\frac{\tau|g_a|}{|g_a|+\tau}.
\]

If s(v) is the number of nonzero incoming gradient coordinates, this gives the quantitative comparison

\[
 \|Mv\|_1-s(v)\epsilon/\alpha(v)
 \le F_\epsilon(v)\le\|Mv\|_1. \tag{B4}
\]

Thus \(F_\epsilon(v)\to\|Mv\|_1\) as epsilon decreases to zero. Zero coordinates contribute exactly zero throughout; the limit uses sign(0)=0 and does not require taking an undefined 0/0 Adam update. With finite positive epsilon, (B2), rather than exactly L1, is the coefficient.

By comparison, unclipped SGD on u gives first-order loss coefficient \(\|Mv\|_2^2\), or alpha(v) times that quantity if its step is clipped. Under a fixed Euclidean norm constraint on v, a top right singular vector of M maximizes the unclipped squared-norm coefficient. Adam's (B2) is a different objective. The distinction is a standard consequence of the normalized first Adam step, not a new general optimizer principle.

For a block of newborn rows arranged as \(V_{\rm new}\in\mathbb R^{k\times C}\), the incoming gradient matrix is \(Q=MV_{\rm new}^\top\). The exact corresponding coefficient is the sum of \(Q_{aj}^2/(|Q_{aj}|+\epsilon/\alpha)\) over all a,j, with a common global alpha. The outgoing first updates remain zero. This follows by the same coordinatewise proof; it does not solve the constrained block-direction optimization problem.

## R04-B2: a finite-step remainder with explicit tanh/CE constants

The next bound applies to the frozen-old, fixed-v path above, and is used only to make the following counterexample finite-step rather than merely infinitesimal. Define

\[
 D(v)=\max_kv_k-\min_kv_k,
 \qquad A_X=N^{-1}\sum_i\|\bar x_i\|_2^2,
\]
\[
 H(v)=A_X\left(\frac{D(v)^2}{4}
                 +\frac{4D(v)}{3\sqrt3}\right).
\]

For every eta≥0,

\[
 \left|L_v(-\eta\psi_v)-L_v(0)+\eta F_\epsilon(v)\right|
 \le\frac12 H(v)\eta^2\|\psi_v\|_2^2. \tag{B5}
\]

**Proof.** For one example, abbreviate a=bar x^T u, h=tanh(a), p=softmax(Z_0+hv), and delta=p-e_y. The scalar coefficient multiplying \(\bar x\bar x^\top\) in its Hessian with respect to u is

\[
 (h')^2v^\top[\operatorname{diag}(p)-pp^\top]v
 +h''\delta^\top v.
\]

The quadratic form is the variance of values v_k under p. Writing m=min v and M=max v, the pointwise inequality \((v_k-m)(M-v_k)\ge0\), followed by expectation, bounds this variance by \((M-E_pv)(E_pv-m)\le(M-m)^2/4\). Also \(|\delta^\top v|=|E_pv-v_y|\le D(v)\), \(|h'|\le1\), and \(\sup|h''|=4/(3\sqrt3)\): with t=tanh(a), maximize \(2|t|(1-t^2)\) over |t|≤1. Therefore the absolute Hessian coefficient is at most \(D(v)^2/4+4D(v)/(3\sqrt3)\). The operator norm of \(\bar x\bar x^\top\) is \(\|\bar x\|^2\). Averaging bounds the CE Hessian operator norm by H(v) at every u. The integral Taylor remainder along the fixed segment from 0 to -eta psi_v proves (B5). □

## R04-B3: an actual softmax-CE instance where the SVD direction loses after one Adam step

Define orthonormal, class-centered vectors

\[
 q_1=(1,-1,0)^\top/\sqrt2,
 \qquad q_2=(1,1,-2)^\top/\sqrt6.
\]

Use C=N=3, labels (0,1,2), and two-dimensional input matrix with columns

\[
 X_{:1}=-6q_1,\qquad X_{:2}=-3q_2. \tag{B6}
\]

The old model has one tanh neuron with incoming weights/bias zero, outgoing row \((1,1,1)/\sqrt3\), and output bias zero. Initialize all its Adam moments and ages to zero. Its logits are zero on every input. On the chosen minibatch,

\[
 R=\frac13\mathbf1\mathbf1^\top-I=-P,
 \qquad P=I-\frac13\mathbf1\mathbf1^\top,
\]
\[
 M=\frac13\bar X^\top R
 =\begin{pmatrix}2q_1^\top\\q_2^\top\\0\;0\;0\end{pmatrix}. \tag{B7}
\]

Indeed Pq_l=q_l and the bias row mean residual is zero. The old incoming gradients vanish because its outgoing vector is class-constant, the old outgoing gradients vanish because its activation is zero, and the output-bias gradient vanishes because the classes are balanced. All old parameter updates are therefore zero in an ordinary Adam first step. The source proposal's outgoing norm scale is exactly 1, and omitting the bias row in its SVD has no effect here.

Compare two allowed unit-norm newborn outgoing directions:

\[
 v_{\rm SVD}=q_1,
 \qquad v_*=\frac{2q_1+q_2}{\sqrt5}. \tag{B8}
\]

The singular values of M are 2,1,0, so q1 is the unique leading right singular direction up to sign. The source matrix is M's first two rows transposed and therefore chooses q1 as its leading outgoing direction. The corresponding incoming gradients are

\[
 g_{\rm SVD}=(2,0,0)^\top,
 \qquad g_*=(4,1,0)^\top/\sqrt5. \tag{B9}
\]

Their squared Euclidean norms are 4 and 17/5, respectively: the SVD direction wins its stated L2 objective. Their L1 norms are 2 and sqrt(5), respectively: the alternative wins Adam's zero-epsilon limiting coefficient. In fact \(\max_{\|v\|_2\le1}\|Mv\|_1=\sqrt5\), since

\[
 2|q_1^\top v|+|q_2^\top v|
 \le\sqrt5\sqrt{(q_1^\top v)^2+(q_2^\top v)^2}
 \le\sqrt5,
\]

and v* attains equality.

Now use the source's clip threshold G=5, epsilon=1e-8, and rate eta=.003. All old and newborn outgoing gradients are zero, and the two incoming norms are 2 and sqrt(17/5), both below 5, so alpha=1 for both candidates. By (B4),

\[
 F_\epsilon(v_*)-F_\epsilon(v_{\rm SVD})
 \ge\sqrt5-2-2\epsilon>0.236. \tag{B10}
\]

This is already a strict first-order ranking at the actual positive epsilon. To establish a finite-step difference, note that \(A_X=16\), because the squared input columns have sums 36 and 9. The class ranges are

\[
 D(v_{\rm SVD})=\sqrt2,
 \qquad D(v_*)=2\sqrt{2/5}.
\]

Thus

\[
 H(v_{\rm SVD})=8+\frac{64}{3}\sqrt{2/3}<26,
\]
\[
 H(v_*)=\frac{32}{5}+\frac{128}{3}\sqrt{2/15}<23.
\]

The update vectors in (B1) have squared norms at most 1 and 2, respectively, because each nonzero coordinate has magnitude below 1. Both initial losses are log(3). Applying (B5) separately and subtracting yields

\[
 L_{v_{\rm SVD}}(-\eta\psi_{\rm SVD})
 -L_{v_*}(-\eta\psi_*)
 >0.236\eta-36\eta^2.
\]

At eta=.003 this gives

\[
 \boxed{L_{\rm SVD}^{\rm after\;one\;step}
       -L_*^{\rm after\;one\;step}>0.000384.} \tag{B11}
\]

Because every old-coordinate update is zero in this explicit instance, (B11) holds for a complete ordinary all-parameter Adam step as well as for the frozen-old intervention. This special equality does not extend to arbitrary inherited states. No numerical training, artificial nonzero moment history, or unproved actual-training reachability claim enters the argument. It is a specified valid initialization and a one-minibatch mathematical counterexample. □

## Executable diagnostic consequence and limits

At an actual growth checkpoint, reuse the training-side current logits/residuals and form M including the hidden-bias row. For each predeclared outgoing candidate, compute g=Mv, the actual complete-gradient clip multiplier, F_epsilon(v), and its L2 score. This adds matrix-vector products, coordinatewise arithmetic, and a norm; it requires no future minibatches or validation/test outcomes. If the proposal already formed X^T R/N, adding the bias row uses the mean residual. Reusing a full old gradient makes (B3) available without another backward pass; if that gradient is not already available, charge its computation rather than declaring it free.

A one-step mechanism diagnostic should record the candidate directions and their norms, source batch, M, old-gradient norm, clip multipliers, local ages, moments, epsilon, and learning rate. Freeze old parameters for this diagnostic, perform the exact newborn first update, and compare observed batch CE changes with -eta F_epsilon and the remainder in (B5). Optionally record the full ordinary update separately. The generic proof certifies the frozen-old intervention; it does not certify the full old-parameter contribution at a real checkpoint. The latter depends on inherited moments and a candidate-dependent clip multiplier. A gate minibatch distinct from the gradient minibatch has a different residual matrix and therefore a different directional derivative; (B2) is not an out-of-sample certificate.

Under a full subsequent refit, old parameters move, new outgoing gradients become nonzero, local ages exceed one, and Adam moments accumulate. First-step direction rankings need not persist. There is no theorem here that choosing a larger F_epsilon improves later CE, generalization, structure selection, compute, or the growth/deletion trajectory. The counterexample only rules out a blanket interpretation of the SVD gradient-norm solution as first-step Adam loss optimality. It motivates a tightly bounded diagnostic if a future protocol selects one; it does not by itself authorize or justify a new performance experiment.

## Dependency and claim status

| Local ID | Statement | Status and dependencies |
|---|---|---|
| R04-B1 | Exact newborn first Adam update and its CE directional derivative | Paper-proved from chain rule and zero-state bias correction; generic loss path freezes old coordinates |
| R04-B2 | Explicit global tanh/CE Hessian remainder on that path | Paper-proved; uses softmax variance, bounded tanh derivatives, finite batch input moment |
| R04-B3 | SVD direction has strictly larger CE after one full Adam step in the constructed instance | Analytic counterexample, uses B1/B2 and specified initialized network; not a claim about stored runs or default multi-unit growth |

All three claims are local scoped results pending independent review and parent integration. The elementary first-step normalization and SVD variational identities are inherited mathematics; no new general optimization or growth theorem is claimed.
