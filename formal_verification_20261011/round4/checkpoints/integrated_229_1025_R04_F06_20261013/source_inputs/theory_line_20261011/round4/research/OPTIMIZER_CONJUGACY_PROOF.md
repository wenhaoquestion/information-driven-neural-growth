# R04-T01: exact Adam control on the neuron-duplication subspace

Status: proved below in real arithmetic; executable numerical checks are supplementary, not formal verification. This is an optimizer-control construction, with no novelty, performance-gain, or general capacity-improvement claim. The implementation requires a modified optimizer and modified clipping metric. The enlarged architecture has more available functions away from the constrained duplication subspace.

Prior-art disposition: unclipped dynamic equivalence, Adam hyperparameter scaling, and optimizer-state transfer are already covered by Ma et al., [*μpscaling Small Models: Principled Warm Starts and Hyperparameter Transfer*, Proposition 2.4 and Appendices C/D](https://arxiv.org/html/2602.10545v2). Treat those parts here as inherited mathematics. This note spells out a project-specific heterogeneous-duplication, bias/local-age, weighted-global-clipping specialization and a reproducible control. No novelty is claimed for that specialization either.

## Question and scope

A function-preserving duplication can change the subsequent optimizer trajectory. Consequently, a widened network outperforming its unmodified continuation does not, by itself, isolate a benefit of additional realizable features. We construct a widened, materialized network whose entire finite training trajectory is exactly the original trajectory, provided it uses the prescribed optimizer. This supplies an algebraically specified control for realized function-space changes. It does not establish that comparisons with another growth intervention isolate only capacity: optimizer rules, initial states, search, and computation must still be reported.

The proof concerns a fixed duplication map during a finite refit, all trainable parameters, shared minibatches, and arbitrary shared scalar learning-rate schedules. It includes nonzero inherited Adam moments, coordinate-local ages, heterogeneous replication counts, the output bias, and active global clipping. It does not cover weight decay, additional parameter regularization, dropout masks, mixed-precision rounding, nondeterministic reductions, or later structure changes unless their transformations are separately proved compatible.

The actual controller appends zero incoming weights/biases with nonzero outgoing directions and zero new optimizer states. That intervention is different from the duplication defined here. In particular, tanh(0) makes its initial added feature zero while its first incoming gradient can be nonzero. This note does not replace the controller's growth rule or characterize it as zero-outgoing growth.

## Definitions

For input dimension d, width H, and class count C, let

\[
 z(x;\theta)=\sum_{j=1}^H h_j(x)V_j+c,
 \qquad h_j(x)=\tanh(\bar x^\top u_j),
 \qquad \bar x=(x,1),
\]

where \(u_j=(W_{:j},b_j)\in\mathbb R^{d+1}\), \(V_j\in\mathbb R^C\), and \(c\in\mathbb R^C\). All these coordinates train. A nonempty minibatch B has mean softmax cross-entropy

\[
 L_B(\theta)=|B|^{-1}\sum_{(x,y)\in B}
 \left[\log\sum_{k=1}^C e^{z_k(x;\theta)}-z_y(x;\theta)\right].
\]

Fix positive integers \(r_1,\ldots,r_H\) and new width \(H'=\sum_jr_j\). Write a duplicate index as \((j,a)\), \(1\le a\le r_j\). Define the parameter embedding \(D_r\) by

\[
 u'_{ja}=u_j,\qquad V'_{ja}=V_j/r_j,\qquad c'=c. \tag{D}
\]

For each original parameter coordinate let its Adam state be first moment m, second moment v, and age A. The notation v here denotes the optimizer second moment; uppercase V always denotes an outgoing network weight. Ages are nonnegative integers, and are allowed to differ by coordinate. Original moments may be nonzero; assume v is nonnegative. The original update uses \(0<\beta_1,\beta_2<1\), \(\epsilon>0\), a clipping threshold \(G>0\), and any finite sequence of scalar rates \(\eta_t\ge0\). For raw gradient g,

\[
 \alpha(g)=\min\{1,G/\|g\|_2\},\quad \alpha(0)=1,
 \qquad q=\alpha(g)g,
\]
\[
 m^+=\beta_1m+(1-\beta_1)q,\qquad
 v^+=\beta_2v+(1-\beta_2)q^2,\qquad A^+=A+1,
\]
\[
 \widehat m=m^+/(1-\beta_1^{A^+}),\qquad
 \widehat v=v^+/(1-\beta_2^{A^+}),\qquad
 p^+=p-\eta_t\frac{\widehat m}{\sqrt{\widehat v}+\epsilon}. \tag{A}
\]

All powers, divisions, and square roots in (A) are coordinatewise. The implementation's denominator \(\max(\|g\|,10^{-300})\) in its clipping multiplier is also compatible with the proof because equal norms give equal multipliers. The mathematical statement also holds with \(\epsilon=0\) along trajectories where every updated denominator is positive; the positive-epsilon case needs no such extra assumption.

Extend D to the full optimizer state, denoting that embedding by \(\mathcal D_r\):

| Coordinate group | Parameter | First moment | Second moment | Age |
|---|---|---|---|---|
| Incoming copy \((j,a)\), including hidden bias | \(u_j\) | \(m_{u_j}/r_j\) | \(v_{u_j}/r_j^2\) | \(A_{u_j}\) |
| Outgoing copy \((j,a)\) | \(V_j/r_j\) | \(m_{V_j}\) | \(v_{V_j}\) | \(A_{V_j}\) |
| Output bias | \(c\) | \(m_c\) | \(v_c\) | \(A_c\) |

For a gradient in duplicate coordinates define the positive definite weighted norm

\[
 N_r(g')^2=
 \sum_{j=1}^H\sum_{a=1}^{r_j}
 \left[r_j\|g'_{u_{ja}}\|_2^2+
 \frac1{r_j}\|g'_{V_{ja}}\|_2^2\right]+
 \|g'_c\|_2^2. \tag{N}
\]

The duplicate optimizer clips by \(\alpha_r(g')=\min\{1,G/N_r(g')\}\), with the zero convention above, and uses the same \(\beta_1,\beta_2\) and same moment recursion (A). Its coordinate-dependent epsilon and learning rate are:

| Group | Epsilon | Learning rate at step t |
|---|---|---|
| Incoming copy \((j,a)\) | \(\epsilon/r_j\) | \(\eta_t\) |
| Outgoing copy \((j,a)\) | \(\epsilon\) | \(\eta_t/r_j\) |
| Output bias | \(\epsilon\) | \(\eta_t\) |

## R04-C1: gradient and clipping identities

**Statement.** At every embedded parameter vector D_r(theta), on any shared minibatch,

\[
 z(x;D_r\theta)=z(x;\theta) \quad\text{for every input }x, \tag{1}
\]
\[
 g'_{u_{ja}}=g_{u_j}/r_j,\qquad
 g'_{V_{ja}}=g_{V_j},\qquad g'_c=g_c, \tag{2}
\]
\[
 N_r(g')=\|g\|_2. \tag{3}
\]

**Proof.** The r_j identical activations each multiply V_j/r_j, so their sum is h_j V_j, proving (1). For each minibatch example let \(\delta=\operatorname{softmax}(z)-e_y\). Since logits agree, delta agrees. Differentiation gives

\[
 g_{V_j}=|B|^{-1}\sum_B h_j\delta,\qquad
 g_{u_j}=|B|^{-1}\sum_B
 (\delta^\top V_j)(1-h_j^2)\bar x,\qquad
 g_c=|B|^{-1}\sum_B\delta.
\]

Replacing V_j by V_j/r_j in the incoming derivative divides it by r_j. The outgoing derivative uses only the unchanged activation; the output-bias derivative is unchanged. This proves (2) for every coordinate, including b_j. Substituting (2) into (N) gives, for each j,

\[
 \sum_{a=1}^{r_j}r_j\|g_{u_j}/r_j\|^2=\|g_{u_j}\|^2,
 \qquad
 \sum_{a=1}^{r_j}r_j^{-1}\|g_{V_j}\|^2=\|g_{V_j}\|^2.
\]

Adding the unchanged bias contribution proves (3). Consequently both clipping multipliers agree, including when clipping is active, and the clipped gradients satisfy (2) as well. □

For comparison, clipping by the ordinary enlarged-network Euclidean norm gives

\[
 \|g'\|_2^2=
 \sum_j\left[\|g_{u_j}\|^2/r_j+r_j\|g_{V_j}\|^2\right]+
 \|g_c\|^2. \tag{4}
\]

Equation (4) can be either larger or smaller than the original norm. Equal thresholds therefore do not generally mean equal clipping. With zero initial moments and epsilon zero, a common positive gradient scaling cancels in the first Adam step; norm inequality alone is not a proof of first-step parameter inequality in that special case.

## R04-C2: finite-step optimizer conjugacy on the duplication subspace

**Statement.** Let S_0 be any original parameter/Adam state satisfying the preceding hypotheses. Set \(S'_0=\mathcal D_r(S_0)\). Train the original state by (A), and the duplicate state by (N) and the prescribed epsilon/rate rules, using the same minibatch B_t and rate eta_t at every step. For every finite time T and every \(0\le t\le T\),

\[
 S'_t=\mathcal D_r(S_t). \tag{5}
\]

In particular, for every input x, the logits and predicted probabilities are identical at every step. Softmax CE on any evaluation set is identical as well. If an argmax tie rule is shared, predictions and accuracy also agree.

Equivalently, if U_t is an original state update and U'_t the modified duplicate update, then

\[
 U'_t\circ\mathcal D_r=\mathcal D_r\circ U_t. \tag{6}
\]

This is conjugacy between the original state space and the invariant image of \(\mathcal D_r\), or an intertwining into the full duplicate state space. It is not a conjugacy onto all expanded-network states.

**Proof.** Equality (5) holds at t=0 by construction. Suppose it holds immediately before a step. R04-C1 says that the incoming clipped gradients are divided by r_j, and outgoing/bias clipped gradients are unchanged. Linearity of the first-moment recursion and homogeneity of the squared-gradient recursion give

\[
 m_{u_{ja}}^{\prime+}=m_{u_j}^+/r_j,\qquad
 v_{u_{ja}}^{\prime+}=v_{u_j}^+/r_j^2.
\]

The corresponding outgoing and output-bias moments remain equal to the original moments. The copied ages all increase by one, so every corresponding bias-correction factor is identical. Thus

\[
 \frac{\widehat m'_{u_{ja}}}
 {\sqrt{\widehat v'_{u_{ja}}}+\epsilon/r_j}
 =
 \frac{\widehat m_{u_j}/r_j}
 {\sqrt{\widehat v_{u_j}}/r_j+\epsilon/r_j}
 =\frac{\widehat m_{u_j}}
 {\sqrt{\widehat v_{u_j}}+\epsilon}.
\]

Incoming learning rates are unchanged, so every incoming copy makes exactly the original incoming parameter update. For outgoing coordinates, moment ratios are identical and learning rates are divided by r_j. Therefore

\[
 V_{ja}^{\prime+}=V_j/r_j-
 \frac{\eta_t}{r_j}\frac{\widehat m_{V_j}}
 {\sqrt{\widehat v_{V_j}}+\epsilon}=V_j^+/r_j.
\]

All output-bias quantities are unchanged, so its update is identical. Parameters, moments, second moments, and ages now satisfy exactly the embedding at the next step. This proves the induction. No stationarity, gradient-size restriction, zero-moment initialization, or inactive-clipping hypothesis was used. The function and loss conclusions follow from (1) after every step. □

The state embedding is injective: on its image, recover u_j from any incoming copy, recover V_j by summing its outgoing copies, undo the incoming moment scaling, retain one outgoing moment copy, and retain c. This justifies the stated restricted conjugacy terminology.

## R04-C3: ordinary Adam generally breaks trajectory preservation

**Statement.** There is a one-example, one-hidden-unit tanh softmax problem for which exact function-preserving duplication, correctly transformed zero optimizer states, zero epsilon, and inactive clipping still yield different logits after one ordinary Adam step. Thus initial function preservation and Adam-state copying alone do not imply trajectory preservation.

**Construction and proof.** Use x=1, label y=0, C=2, incoming weight w=1, hidden bias b=0, outgoing V=(a,-a), and output bias c=(0,0), with a=0.1. Set all moments and ages to zero and use epsilon=0. Let h=tanh(1) and \(s=(1+e^{2ah})^{-1}>0\). The raw gradients are

\[
 g_w=g_b=-2as(1-h^2)<0,\qquad
 g_V=(-hs,hs),\qquad g_c=(-s,s).
\]

Duplicate this neuron r=2 times with outgoing rows V/r. Every gradient coordinate remains nonzero; the signs are the same as in the original coordinates. Both ordinary Euclidean gradient norms are less than 5, so choose clipping threshold G=5 and no clipping occurs. With zero moments, age increment 0 to 1, and epsilon zero, Adam's first bias-corrected ratio is exactly the gradient's sign for every coordinate.

For any eta>0, both original and duplicated incoming weights/biases therefore become w+=1+eta and b+=eta, giving \(h^+=\tanh(1+2\eta)>0\). Both output biases become (eta,-eta). Original outgoing weights become (a+eta,-a-eta). Each ordinary duplicate outgoing row becomes (a/r+eta,-a/r-eta), whose sum is (a+r eta,-a-r eta). Hence

\[
 z'_0(1)-z_0(1)=(r-1)\eta h^+>0,\qquad
 z'_1(1)-z_1(1)=-(r-1)\eta h^+.
\]

The two-class probability and CE differ as well. This failure does not rely on finite epsilon, active clipping, inherited momentum, or floating-point error. □

**Finite epsilon is a separate issue.** Even after correcting the outgoing rate, keeping ordinary epsilon on incoming copies is insufficient in general. With zero initial moments, no clipping, incoming gradient g≠0, and r>1, the original first incoming update is

\[
 -\eta\frac{g}{|g|+\epsilon},
\]

whereas the copy with gradient g/r and unscaled epsilon updates by

\[
 -\eta\frac{g}{|g|+r\epsilon}.
\]

These differ when epsilon>0. Using epsilon/r restores equality. Likewise, with arbitrary inherited moments, changing the clipping multiplier generally changes the ratio of the current contribution to the inherited contribution; first-step scale cancellation is not a general optimizer invariance.

## Code interface and measured predictions

The inspected source `experiment_line_20261011/code/adaptive.py` uses ordinary Euclidean clipping, scalar learning rate, epsilon=1e-8, beta1=.9, beta2=.999, and coordinate-local ages. Its `grow` appends zero incoming weights/biases and prescribed nonzero outgoing rows with new zero moments/ages. Neither this `grow` nor an unmodified call to its `adam` implements R04-C2. The construction requires a separate duplication operation and an optimizer accepting the fixed replication map, the weighted norm, and the epsilon/rate arrays. The source is read-only in this task.

An implementation can precompute for each expanded coordinate: clipping weight r_j, epsilon scale 1/r_j, and rate scale 1 for incoming coordinates; clipping weight 1/r_j, epsilon scale 1, and rate scale 1/r_j for outgoing coordinates; all ones for c. The underlying first/second-moment formulas and age update remain unchanged. Using a single scalar epsilon or a single scalar rate cannot express all rules when some r_j>1, including the uniform-replication case because incoming and outgoing groups need different rules.

The numerical diagnostic in `conjugacy_check.py` verifies the full parameter/moment/age relation after every update, raw-gradient scaling, weighted clipping-factor equality, and probe-logit equality. It tests heterogeneous r, different coordinate ages, nonzero moments, variable common rates, active clipping, and large epsilon as a sensitivity check. It also evaluates the analytic ordinary-Adam counterexample and one-at-a-time wrong-epsilon/wrong-norm/wrong-rate controls. These are synthetic algebra diagnostics, not training-performance experiments, held-out data, or evidence of controller advantage. Their initial states need not be reachable by the repository learner; R04-C2 itself applies to every reachable original state as a special case and prescribes an explicit state transformation.

Exact equality is the real-arithmetic prediction. Floating-point reductions and copying may introduce discrepancies, which can accumulate; the theorem supplies no a priori floating-point error bound. A practical diagnostic should report absolute/relative parameter and logit discrepancies, symmetry residuals, CE differences, clipping-factor discrepancies, dtype, reduction implementation, and all tested cases. It should not silently regard exact bitwise hashes as the mathematical criterion.

## Resource interpretation and limits

With dense materialized copies, H' replaces H in forward/backward work. The scalar parameter count is \(P'=H'(d+1+C)+C\), versus \(P=H(d+1+C)+C\); moments and ages also expand. Forming a weighted norm and applying parameterwise scales remain O(P') and require no extra minibatch or future-gradient observation. Constructing the expanded state costs O(P'); storing all three scaling arrays costs O(P') unless represented by the replication map. Relative to ordinary enlarged-network Adam, the custom rule adds constant-factor elementwise work, not extra forward/backward passes.

One could train only the quotient/original state and materialize duplicates on demand, obtaining the same mathematical function more cheaply. That shortcut is inappropriate if the intended measurement is the actual compute/memory overhead of physically widened training. Report logical-width and materialized-width costs separately if both are measured.

The theorem guarantees no change in the realized function or task performance under its hypotheses, although allocated width and work increase. It does not show that ordinary duplication helps or hurts, that additional capacity is generally useful, that all extra units are individually useful, or that pruning them without a compatible reverse state transformation is harmless. It does not certify a controller's causal capacity benefit by itself. It supplies one explicit optimizer-equivalent continuation baseline and detects when an allegedly null widening changes the training algorithm.

## Dependency and evidence status

| ID | Statement | Mathematical status | Depends on |
|---|---|---|---|
| R04-C1 | Logit, raw-gradient, and weighted-norm identities | Unconditional within the stated tanh/CE duplication model; paper proof above | Chain rule; duplication definition |
| R04-C2 | Finite-step all-state conjugacy with the modified optimizer | Conditional on the explicit update/mapping/shared-batch hypotheses; paper proof above | R04-C1; Adam recursions |
| R04-C3 | Ordinary Adam does not generally preserve the duplicated trajectory | Explicit analytic counterexample above | First-step Adam formula |

These IDs are local to this note pending parent integration. No Lean theorem, empirical advantage, novel optimizer, general impossibility result, or proof of the wider research objective is asserted. The full numerical record is `conjugacy_results.json`; it can falsify the implementation checks but does not replace the proofs.
