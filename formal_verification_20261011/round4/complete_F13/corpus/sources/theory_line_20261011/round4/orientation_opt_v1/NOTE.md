# Two-direction newborn orientation: an exact optimum and a limited selection guarantee

R04-T-ORIENTATION-OPT01. One bounded manual analysis pass, starting from the independently accepted O3 result. The new statements below are not kernel checked. All statements interpret finite, independently stored source-layout state over exact reals, with valid one-step counter headroom. No model, dataset, saved array, training run or experiment arm is used or changed.

**Disposition.** The O3 diagonal-row witness has a global coefficient maximum at45 degrees, not merely a better score than the original basis. This follows from elementary strict concavity. A universal45-degree rule is false even for a realizable full-rank matrix whose starting directions are the source's distinct-singular-value SVD basis. A predeclared finite angular grid has an explicit additive coefficient error bound, but this is a limited selection statement, not a new optimizer or evidence of useful growth. Finite-step CE requires a separate remainder bound; the accepted O2 bound applies only when old logits are fixed or their actual update is zero.

## 1. Exact first-step interpretation and inherited results

For the particular fitting minibatch on which the first Adam step is taken, put

\[
\bar X=[X,\mathbf1],\quad R=P-Y,\quad M=\bar X^TR/N,
\quad D^TD=I_2,\quad s>0,\quad G=sMD\in\mathbb R^{p\times2},\quad p=d+1.
\]

Birth uses zero incoming weights/biases and zero newborn moments/ages, and outgoing rows \(sD^T\). For
\[
Q_\theta=\begin{pmatrix}\cos\theta&-\sin\theta\\\sin\theta&\cos\theta\end{pmatrix},
\]
the outgoing rows become \(sQ_\theta^TD^T\). Common scale, outgoing span/projector, width and initial function stay fixed. The complete initial gradient norm is
\[
n_0^2=\|g_{old}\|^2+\|G\|_F^2,
\quad \alpha=\min\{1,5/\max(n_0,10^{-300})\}>0,
\quad \tau=10^{-8}/\alpha.
\]
The raw newborn incoming gradient is \(GQ_\theta\); its outgoing gradient is zero. Orthogonality preserves \(n_0\), so \(\alpha\) and \(\tau\) are common to all orientations, including active clipping. There is no omitted factor of \(\alpha\) in the following coefficient: the clipped fresh-state Adam update is
\[
U_\theta^+=-\eta\Phi_\tau(GQ_\theta),\qquad
\Phi_\tau(A)_{aj}=\frac{A_{aj}}{|A_{aj}|+\tau}.
\]
This uses ordinary Adam(.9,.999,1e-8), coordinate ages incremented from zero, and their bias correction. The first inherited parameter/moment/age update is identical across orientations; call its normalized parameter update \(B\). O1 already proves
\[
L_\theta'(0)=-\langle g_{old},B\rangle-F_\tau(GQ_\theta),
\qquad F_\tau(A)=\sum_{a,j}\frac{A_{aj}^2}{|A_{aj}|+\tau}.
\]
Thus maximizing F maximizes the orientation-dependent part of the first-step same-minibatch loss decrease. It does not ensure that either complete derivative is favorable. Arbitrary stale old momentum is permitted by O1.

The source proposal can compute D from a larger fitting population than the next scheduled minibatch. To optimize the **actual next update**, G and the complete clipping norm above must use that exact scheduled minibatch. Substituting the full-fit proposal matrix generally changes the objective being scored. Both populations can be fitting-only information, but they must not be conflated.

O2 already supplies the fixed-old-logit block remainder. O3 already supplies the exact three-class initialized witness, the strict0-versus45-degree score comparison and the CE gap greater than.003018 at rate.003. None of those results is claimed again as a new theorem here. The new content is global angular optimality, a counterexample to its universal extension, and a bounded selection error statement.

## 2. Rowwise bound and the exact O3 global maximum

For finite \(\tau>0\), define \(\varphi_\tau(u)=u/(\sqrt u+\tau)\) on \(u\ge0\). For \(u>0\),
\[
\varphi_\tau'(u)=\frac{\sqrt u+2\tau}{2(\sqrt u+\tau)^2},\qquad
\varphi_\tau''(u)=-\frac{\sqrt u+3\tau}{4\sqrt u(\sqrt u+\tau)^3}<0.
\]
The right derivative at zero is \(1/\tau\); continuity and the strictly decreasing derivative give strict concavity on the entire nonnegative half-line. At \(\tau=0\), define the score continuously by \(\varphi_0(u)=\sqrt u\), also strictly concave. This zero limit is not an instruction to execute epsilon-zero Adam.

Let row a have Euclidean norm \(r_a\). Its rotated squared coordinates x,y satisfy \(x+y=r_a^2\). Strict concavity gives
\[
\varphi_\tau(x)+\varphi_\tau(y)
\le2\varphi_\tau(r_a^2/2)
=\frac{r_a^2}{r_a/\sqrt2+\tau}.
\tag{1}
\]
For a nonzero row, equality holds exactly when both coordinate absolute values equal \(r_a/\sqrt2\). A zero row contributes zero, including at \(\tau=0\).

O3 has rows \((2,0),(0,1),(0,0)\). Both nonzero rows achieve equality simultaneously exactly when \(|\cos\theta|=|\sin\theta|\). Hence, for every finite \(\tau\ge0\),
\[
\max_{\theta\in\mathbb R}F_\tau(GQ_\theta)
=\frac4{\sqrt2+\tau}+\frac1{1/\sqrt2+\tau},
\quad\operatorname*{argmax}_\theta=\{\pi/4+k\pi/2:k\in\mathbb Z\}.
\tag{2}
\]
This also optimizes over O(2): a reflection differs from some rotation by a column sign, which leaves the score unchanged. For this witness \(s=1,n_0=\sqrt5<5\), so the actual source value is \(\tau=10^{-8}\).

More generally, summing(1) yields a global upper bound. For G with at least one nonzero row, that bound is attainable by a common rotation **if and only if all nonzero rows lie on the union of two perpendicular lines through the origin**. Necessity follows because all rows must rotate onto the two lines \(y=\pm x\); sufficiency follows by rotating the original perpendicular pair onto those lines. This condition does not hold for arbitrary residual gradients. For G=0 every orientation is optimal.

## 3. Why45 degrees is not universal

The smallest algebraic counterexample is a single nonzero row \((a,a)\), \(a>0\). It is already balanced; rotating45 degrees makes it \((\sqrt2a,0)\), strictly reducing F by(1). This alone would leave a rank-deficient/SVD-basis objection, so the informative counterexample uses the minimum active matrix dimensions for rank two:
\[
G_c=\begin{pmatrix}2&1\\-2&1\\0&0\end{pmatrix},\qquad
G_c^TG_c=\operatorname{diag}(8,2),
\quad G_cQ_{\pi/4}=\frac1{\sqrt2}\begin{pmatrix}3&-1\\-1&3\\0&0\end{pmatrix}.
\tag{3}
\]
Each original nonzero row has squared entries(4,1), while each rotated row has(9/2,1/2). To see the strict inequality without numerical evaluation, let \(h(t)=\varphi_\tau(t)+\varphi_\tau(5-t)\). For \(5/2<t<5\), strict concavity makes \(h'(t)<0\). Therefore \(h(4)>h(9/2)\), including the square-root limit. It follows that, for every finite \(\tau\ge0\),
\[
F_\tau(G_c)=\frac8{2+\tau}+\frac2{1+\tau}
>\frac9{3/\sqrt2+\tau}+\frac1{1/\sqrt2+\tau}
=F_\tau(G_cQ_{\pi/4}).
\tag{4}
\]
At zero the two scores are6 and \(4\sqrt2\). This refutes a universal45-degree improvement or global-optimum rule; it does not claim that theta0 globally optimizes the positive-epsilon counterexample.

### Actual tanh/softmax realization

Use the O3 class directions
\[
q_1=(1,-1,0)^T/\sqrt2,\quad q_2=(1,1,-2)^T/\sqrt6,\quad D=[q_1,q_2].
\]
Take three examples, one per class, with input columns
\[
X_{:1}=-3(2q_1+q_2),\qquad X_{:2}=-3(-2q_1+q_2).
\]
The old network has one zero-input/zero-bias hidden unit with outgoing row \(\mathbf1^T/\sqrt3\), zero output bias, and zero moments/ages. Initially logits are zero and \(R=\mathbf1\mathbf1^T/3-I\). Thus
\[
X^TR/3=\begin{pmatrix}2q_1^T+q_2^T\\-2q_1^T+q_2^T\end{pmatrix},\qquad
\mathbf1^TR/3=0,
\]
so \(sMD=G_c\). All old gradients and updates vanish: the old activation is zero, its outgoing row is class-constant, and mean residual is zero. Its outgoing norm is1, so the source clipped mean-norm scale is \(s=1\). The full birth gradient norm is \(\sqrt{10}<5\), hence \(\alpha=1\) and \(\tau=10^{-8}\).

For the source feature-only SVD matrix \(A=R^TX/3\),
\[
AA^T=8q_1q_1^T+2q_2q_2^T.
\]
Consequently q1,q2 are precisely its two leading directions, up to signs, with distinct positive singular values \(\sqrt8,\sqrt2\). Swapping or signing the starting columns does not rescue the45-degree rule: it merely interchanges/signs the same balanced-versus-spread comparison. There is no repeated-singular-value choice confound.

Two active rows and two columns are minimal for rank two. The three-example/three-class realization is convenient and uses the smallest class-centered subspace dimension supporting two orthonormal directions; no globally minimal sample count over arbitrary nonlinear models is claimed. The old width1 plus two births is the O3 primitive-level setting, not an admitted execution of the frozen six-class4/5-birth experiment. No specified-seed reachability or saved-run occurrence is asserted.

## 4. A bounded fitting-only selection statement

Put \(f_\tau(x)=x^2/(|x|+\tau)\). For \(x\ne0\),
\[
|f_\tau'(x)|=1-\frac{\tau^2}{(|x|+\tau)^2}\le1;
\]
at zero the positive-tau derivative is zero. At tau0, the absolute-value function is1-Lipschitz. A rotating row has angular speed \(r_a\), so its L1 speed is at most \(\sqrt2r_a\). Therefore
\[
|F_\tau(GQ_\theta)-F_\tau(GQ_\psi)|\le L_G|\theta-\psi|,
\qquad L_G=\sqrt2\sum_a r_a.
\tag{5}
\]
The score is periodic with period \(\pi/2\), since a quarter turn is a signed column permutation. Let a **predeclared** grid contain m angles \(\theta_j=j\pi/(2m)\), j=0,...,m-1. Score every angle and choose the largest exact score, using the smallest index on ties. A global maximizer exists by continuity and compactness of this circle; its nearest grid point is within \(\pi/(4m)\). Hence
\[
0\le\max_\theta F_\tau(GQ_\theta)-F_\tau(GQ_{\hat\theta})
\le\delta_m:=\frac{\pi L_G}{4m}.
\tag{6}
\]
Because theta0 is included, exact grid selection cannot lower the coefficient relative to the supplied basis. It need not strictly improve it. For O3 an even m includes the exact optimum; generic use of the bound is unnecessary there. Equation(6) is a standard Lipschitz covering argument, not a claimed new optimization method. We do not solve the global positive-epsilon problem for general G.

Scoring needs only fitting inputs/labels, the old model/state, the fixed D,s, and the exact first-update minibatch. It uses no gate, development or holdout labels. If a different evaluation batch E were used, its derivative would instead contain
\[
-\langle g_{old,E},B\rangle
-\langle sM_E DQ_\theta,\Phi_\tau(GQ_\theta)\rangle_F,
\]
which is not F unless the populations/gradients agree. Optimizing this expression would use additional evaluation information and require a different declared protocol.

Once G and alpha are available, grid scoring costs O(mp) scalar work and applying the chosen rotation to two outgoing rows costs O(C). An illustrative count treats multiplication, addition, absolute value and division as one operation each: per row per angle there are4 multiplies+2 additions for rotation and2 squares+2 absolute values+2 denominator additions+2 divisions+2 accumulations, at most16 operations. Add angle generation/trigonometric evaluation, comparisons, row-norm/certificate work, and6C arithmetic operations to rotate the outgoing rows. This is an explicit scalar accounting convention, not a wall-time or existing cost-contract certificate. Any missing fitting forward/backward pass, full old-gradient norm, augmented bias gradient, SVD, allocations and state copies must also be charged; shared computations may be reused only when their population and exact contents agree. No source code or numeric harness is supplied or executed here.

## 5. Finite-step guarantees and their limits

For fixed old logits, O2 provides, uniformly over Q,
\[
H=A_X\left(\frac{s^2}{2}+\frac{4\sqrt2s}{3\sqrt3}\right),\quad
A_X=N^{-1}\sum_i\|\bar x_i\|^2,
\]
\[
L_Q^{after}(\eta)=L_0-\eta F_Q+e_Q,\qquad
|e_Q|\le\frac H2\eta^2 S_Q,\quad
S_Q=\|\Phi_\tau(GQ)\|_F^2.
\tag{7}
\]
This is the actual full-step loss when the old parameter update is zero, as in both constructed initializations. Otherwise O1's equal old updates do not let us apply(7) around the original fitting gradient: inherited parameter motion changes the old logits, and a separate full-path bound is required.

For any two fixed orientations A,B in the domain of(7),
\[
L_A^{after}-L_B^{after}
\ge\eta(F_B-F_A)-\frac H2\eta^2(S_A+S_B).
\tag{8}
\]
A positive coefficient gap certifies finite-step improvement only when it exceeds the displayed quadratic allowance divided by eta. O3 retains the accepted comparison \(F_{45}-F_0>1.24\), \(H<26\), \(S_0\le2,S_{45}\le4\), giving \(L_0^{after}-L_{45}^{after}>1.24\eta-78\eta^2\), and greater than.003018 at eta.003. This is inherited O3, not new evidence.

For a grid selected by(6), let q be the number of nonzero rows of G; \(S_Q\le2q\) for every angle. Against any angle theta, (7) gives
\[
L_{\hat\theta}^{after}-L_\theta^{after}
\le\eta\delta_m+\frac H2\eta^2(S_{\hat\theta}+S_\theta)
\le\eta\delta_m+2qH\eta^2.
\]
Taking the minimum over theta yields the same additive finite-CE regret bound. This is a bounded approximation statement for the fixed-old/zero-old-update domain, with all quantities obtainable from fitting information. With an exact coefficient optimum the residual allowance is still \(2qH\eta^2\); it does not establish a global finite-step CE optimum.

In particular, O3 global coefficient optimality does not extend its accepted0-versus45 CE gap to a strict comparison with every nearby angle: coefficient gaps can approach zero, while a uniform quadratic remainder allowance need not. We neither prove nor refute exact finite-rate global CE optimality for that particular O3 witness. For the counterexample \(A_X=31\); we do not claim a CE reversal at eta.003 from its coefficient reversal. Beyond the first update, residuals, clipping, newborn outgoing updates and inherited trajectories can diverge. There is no later-refit or controller guarantee, and no float64 equality or error certification.

## 6. Protocol, overlap and disposition

Selecting an orientation using fitting information changes architecture discovery even if the selected span and first-order tangent image are fixed. The frozen experiments must remain unchanged. Any future fair comparison would need a separately approved prospective protocol fixing the orientation candidate set/grid and tie rule, the fitting population and first-update stream, scale and clipping, allowed reuse, selection cost and all failures. It must compare against the original basis with the same subspace/width and disclose additional discovery work; quality-cost comparisons must count this work and keep comparable data/tuning opportunities and budget constraints. Actual finite-step and later-refit CE, all-unit usefulness and complete rollout costs require their own predeclared endpoints. No evaluation-label search or post-result refinement of the grid may be silently added. This note authorizes no new arm, tuning or execution.

The nearby primary literature already treats Adam's coordinate dependence: [Ling, Sharp and Jacobson, VectorAdam, §3–4](https://www.dgp.toronto.edu/~zling/vector-adam/vectoradam.pdf). The zero-epsilon objective is the maximum-projection L1 objective in [Markopoulos, Karystinos and Pados, Eq.(9)](https://arxiv.org/pdf/1405.6785), by setting their X=G^T and R=Q with ambient/component dimension2. Those primary passages were rechecked in this pass; neither paper is used as a positive-epsilon tanh performance theorem. The positive-epsilon objective differs from its L1 limit. Strict concavity, signed-permutation invariance and finite-grid Lipschitz bounds are standard mathematics; no literature novelty or new general optimization algorithm is claimed.

This branch therefore closes with an elementary exact specialization and a useful narrow obstruction. It adds no autonomous-growth success, benchmark improvement, formal proof credit or change to either global acceptance gate. DG1/F11 and the canonical manuscript/registry are untouched.
