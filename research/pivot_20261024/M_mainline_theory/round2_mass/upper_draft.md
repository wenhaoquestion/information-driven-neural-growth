# A six-state Shannon upper bound via representative regrouping

Analytical derivation by `m2_upper`, P09-M2. No numerical computation was used. This is a consequence of the previously proved Phase4 square-root entropy perturbation lemma plus elementary weighted variance and regrouping arguments; it is not a claim that the perturbation method is new, nor that the six-state worst-case order is already sharp.

## Statement

Let X have exactly six states with positive normalized masses p_i≥gamma, where 0<gamma≤1/6, and distinct binary posterior probabilities t_i∈(0,1). Write P_i=(t_i,1−t_i). For a partition R let

\[
D(R)=\sum_{U\in R}\sum_{i\in U}p_i\operatorname{KL}(P_i\Vert P_U),
\qquad P_U=\frac{\sum_{i\in U}p_iP_i}{p_U}.
\]

This is precisely H(Y|R(X))−H(Y|X). Let A=OPT_3 and B=OPT_4, minimizing over all partitions at the indicated at-most capacities. Let rho(X) be the min over all nested deterministic (3,4) hierarchies of max(D(H_3)/A,D(H_4)/B). Neither the optima nor the hierarchy cells are assumed contiguous in this proof.

Put C_gamma=2+log(1/gamma). Then

\[
\rho(X)\le K_\gamma,
\qquad
K_\gamma=
\frac14\left(\sqrt3+\sqrt{3+4\sqrt{3C_\gamma}}\right)^2.
\tag{U1}
\]

In particular R_6(gamma)=O(sqrt(log(1/gamma))), and this bound gives

\[
\limsup_{\gamma\downarrow0}
\frac{R_6(\gamma)}{\sqrt{\log(1/\gamma)}}\le\sqrt3.
\tag{U2}
\]

This is solely an upper bound. It does not exclude a smaller order, a bounded envelope, or a sharper constant.

## 1. The imported entropy perturbation tool and its exact scope

Phase4, `phase4/publication/finite/manuscript/sharp_source_mass.tex`, proves the following. For a positive probability vector mu and nonnegative vectors u,v,

\[
\left|\sqrt{\operatorname{Ent}_\mu(u^2)}-
\sqrt{\operatorname{Ent}_\mu(v^2)}\right|
\le\sqrt{2+\log(1/\min_i\mu_i)}
\left(\sum_i\mu_i(u_i-v_i)^2\right)^{1/2},
\tag{U3}
\]

where Ent_mu(u²)=sum_i mu_i u_i² log(u_i²/E_mu u²), with continuous zero conventions. The complete Phase4 proof was read. It uses the scalar log-moment inequality followed by integration of the weighted gradient norm; there is no lower bound on label probabilities.

For any fixed partition R, any two posterior arrays P_i and Q_i, and unchanged source weights, apply (U3) inside each nonempty cell U using mu_i=p_i/p_U. Because p_U≤1, these normalized weights satisfy mu_i≥p_i≥gamma. For each label y, use u_i=sqrt(P_i(y)), v_i=sqrt(Q_i(y)). The cell/label entropy quantity, after multiplication by p_U, sums to the KL cluster distortion. Stack the square-root entropy quantities over all pairs (U,y), use the Euclidean reverse triangle inequality, then (U3), to obtain

\[
\left|\sqrt{D_P(R)}-\sqrt{D_Q(R)}\right|
\le\sqrt{C_\gamma\sum_i p_i
\|\sqrt{P_i}-\sqrt{Q_i}\|_2^2}.
\tag{U4}
\]

Here D_Q is an artificial distortion for comparison; it is not a new source or an observed channel. In particular its source weights are still p_i, not the aggregated representative weights. Aggregated weights will only be used to bound D_Q algebraically.

For clarity, the stacking step is literal: if a_{U,y} and b_{U,y} are the nonnegative square roots of the two mass-weighted entropy expressions, then D_P(R)=||a||² and D_Q(R)=||b||²; the per-coordinate squared error bounds sum to at most C_gamma sum_i p_i||sqrt(P_i)−sqrt(Q_i)||².

## 2. A maximum-mass representative has controlled Hellinger error

Fix any nonempty fine cell F. Write m=sum_{i in F}p_i, choose j in F with largest p_j, and let h_i=sqrt(P_i) in R². Define

\[
E_F=\sum_{i\in F}p_i\|h_i-h_j\|^2,
\quad\bar h=m^{-1}\sum_{i\in F}p_ih_i,
\quad V_F=\sum_{i\in F}p_i\|h_i-\bar h\|^2.
\]

The weighted variance identity gives

\[
V_F=E_F-\frac1m\left\|\sum_{i\in F}p_i(h_i-h_j)\right\|^2.
\]

Since the j term is zero, weighted Cauchy–Schwarz yields

\[
\left\|\sum_{i\ne j}p_i(h_i-h_j)\right\|^2
\le(m-p_j)E_F.
\]

Thus V_F≥(p_j/m)E_F. Also KL(P||Q)≥||sqrt(P)−sqrt(Q)||², so

\[
D(F)\ge\sum_{i\in F}p_i\|h_i-\sqrt{P_F}\|^2
\ge V_F.
\]

The last inequality allows an unrestricted Euclidean mean; sqrt(P_F) need not equal bar h. Consequently

\[
E_F\le\frac{m}{p_j}V_F
\le\frac{m}{p_j}D(F)
\le |F|D(F).
\tag{U5}
\]

For a singleton both E_F and D(F) vanish. The KL/Hellinger inequality used here is also proved in the Phase4 source through the scalar inequality z log z−z+1≥(sqrt(z)−1)².

## 3. Regrouping a fine optimum into at most three coarse cells

Choose a coarse flat optimum P at capacity three and a fine flat optimum Q at capacity four. Since all posteriors are distinct and all weights positive, splitting a nonsingleton cell strictly reduces its Jensen cost; both optima use their full capacities. In a partition of six states into four cells, each cell has size at most three. Put s=max_{F in Q}|F|≤3.

For each F in Q choose a maximum-mass representative j(F). Assign the **whole** fine cell F to the original coarse cell C of P that contains j(F). For each original coarse cell C define

\[
U_C=\bigcup_{F\in Q:\ j(F)\in C}F.
\]

Discard empty U_C. The resulting partition R has at most three cells and Q refines R. Thus (R,Q) is an admissible hierarchy, including when an original coarse cell receives no representative. If exactly three coarse cells were desired, split R along unions of its four fine cells; the distortion cannot increase. The at-most convention needs no such adjustment.

Artificially replace P_i by P_{j(F)} for every i in F; call this array P'_i. Evaluate the artificial distortion of each U_C at the **original** coarse centroid P_C. Optimizing its report can only improve that value. Hence

\[
\begin{aligned}
D_{P'}(R)
&\le\sum_{C\in P}\sum_{F:\ j(F)\in C}
m_F\operatorname{KL}(P_{j(F)}\Vert P_C)\\
&\le s\sum_{C\in P}\sum_{F:\ j(F)\in C}
p_{j(F)}\operatorname{KL}(P_{j(F)}\Vert P_C)\\
&\le s\sum_{C\in P}\sum_{i\in C}
p_i\operatorname{KL}(P_i\Vert P_C)=sA.
\end{aligned}
\tag{U6}
\]

The middle inequality uses m_F≤|F|p_{j(F)}≤s p_{j(F)}. Representatives of different fine cells are distinct, so the last sum over representatives is a subset of the original coarse sum. No total mass is created, no state is duplicated, and the p_i used in (U4) are unchanged.

By (U5), the total Hellinger perturbation obeys

\[
E:=\sum_i p_i\|\sqrt{P_i}-\sqrt{P'_i}\|^2
=\sum_{F\in Q}E_F\le s\sum_{F\in Q}D(F)=sB.
\tag{U7}
\]

Combining (U4), (U6), and (U7),

\[
D_P(R)\le(\sqrt{sA}+\sqrt{sC_\gamma B})^2
\le(\sqrt{3A}+\sqrt{3C_\gamma B})^2.
\tag{U8}
\]

Thus the originally suggested bound with a perturbation coefficient 8B is valid but unnecessary: weighted variance gives 3B. This is a convenient constant improvement, not the unresolved scientific issue.

## 4. Balancing the two admissible hierarchies

Distinct positive-weight posteriors imply A≥B>0. Write u=A/B≥1. Keep the coarse optimum P and split one nonsingleton coarse cell to obtain a fine partition with four cells and distortion at most A. This produces a hierarchy with price at most u.

Alternatively retain fine optimum Q and use R from Section 3. Its price is at most

\[
3\left(1+\sqrt{C_\gamma/u}\right)^2;
\]

the fine ratio is one and the displayed coarse bound is at least three. Therefore

\[
\rho(X)\le\min\left\{u,
3\left(1+\sqrt{C_\gamma/u}\right)^2\right\}.
\tag{U9}
\]

The first function increases in u; the second decreases. Their unique positive intersection K_gamma satisfies, after putting w=sqrt(K_gamma),

\[
w=\sqrt3\left(1+\frac{\sqrt{C_\gamma}}w\right),
\quad
w^2-\sqrt3\,w-\sqrt{3C_\gamma}=0.
\]

The positive quadratic root gives (U1). Since

\[
K_\gamma=\sqrt{3C_\gamma}+O(C_\gamma^{1/4}),
\]

(U2) follows. A simpler, looser display is K_gamma≤3+sqrt(9+6C_gamma), obtained from 3(1+sqrt(C_gamma/u))²≤6+6C_gamma/u; no optimization of constants is asserted.

## Boundaries and possible use by the parent proof

- This establishes the O(sqrt(log(1/gamma))) side for the exact six-state binary Shannon problem. It does not prove any divergent lower bound.
- The construction respects original source states and weights and allows arbitrary noncontiguous hierarchy cells. No restriction to continuous intervals is needed.
- The entropy comparison uses original weights inside the regrouped cells. Using the representative's aggregated weight vector for (U4) would require a separate check and is not done here.
- The artificial replaced posterior array is solely a proof device. The admissible hierarchy still uses the actual original posteriors and hence the original two flat denominators.
- Common nonnegative Bayes baselines play no role. All displayed ratios are excess-risk ratios; no total-risk lower bound or stochastic result is claimed.
- Phase4's square-root entropy bound and KL/Hellinger comparison are imported known tools. The representative regrouping is a transparent extension to a fine optimum whose cells have bounded cardinality. The main remaining task is a matching lower family or a stronger upper argument exploiting six-state binary structure.
