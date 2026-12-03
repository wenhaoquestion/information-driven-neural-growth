# Strict fifth-label benefit throughout the open resource interval

P09-N12-GLOBAL-FIFTH-BENEFIT · 2026-10-25 · natural logarithms.

N1–N11 are accepted inputs. This proof uses a different mechanism from N11's near-threshold sign estimate: a feasible one-atom insertion, with exact moment repair and multipliers from the original mean box.

## 1. Model and theorem

Keep the full N10 moment model. Set
\[
\mu=1/\sqrt2,\qquad \kappa=(1-\mu)/2,\qquad 0<\lambda<\kappa.
\]
A law nu of (z,U,V), z in {-1,+1}, is feasible when
\[
P(z=\pm1)=1/2,\quad E(U,V)=0,\quad E(U^2+V^2)=2,
\]
\[
b_\nu=(E[zU],E[zV])\in
\mathcal K_\lambda:=[\mu-2\lambda,\mu+2\lambda]\times[-2\lambda,2\lambda].
\tag{1}
\]
The original group-labelled support is charged, and
\[
Q(\nu)=\frac12(EUV)^2+\frac1{12}E(U^4+V^4),\qquad
C_m(\lambda)=\min_{|\operatorname{supp}\nu|\le m}Q(\nu).
\tag{2}
\]
We impose no symmetry, equal within-group weights, prescribed support allocation, or fixed choice of b within the box.

**Theorem.**
\[
\boxed{C_5(\lambda)<C_4(\lambda)\qquad
\text{for every }0<\lambda<\kappa.}
\tag{3}
\]
In fact every global four-label minimizer admits a strict improvement obtained by adding one group-labelled free corner, reducing one old weight in that same group, and moving only old positions so that all five mean/energy moments remain exactly fixed.

The proof also shows that a global C4 minimizer cannot use fewer than four distinct positive group-labelled atoms. It does not identify a globally optimal five-label family or a uniform quantitative lower bound on C4-C5 over the whole open interval.

By the accepted N10 value theorem, for each fixed lambda in this interval and any nonnegative budget sequence epsilon_R/sqrt(R)->lambda,
\[
\boxed{
\lim_{R\downarrow0}
\frac{H_5(R,\varepsilon_R)-H_4(R,\varepsilon_R)}{R^2}
=a(1-a)[C_4(\lambda)-C_5(\lambda)]>0.
}
\tag{4}
\]
This is a fixed-lambda result, not a moving-lambda uniform finite-rate expansion.

## 2. A minimizer and the five-moment rank

N10 gives attainment of C4 and the strict bound C4(lambda)>1/6 throughout this open interval. Choose a global minimizer nu_*; remove zero weights and merge identical positions within the same z group. Write its n<=4 positive atoms as
\[
(w_i,z_i,x_i),\qquad x_i=(U_i,V_i),\qquad w_i>0.
\]
Both groups are nonempty. Write b_*=b_{nu_*}, M=E_*UV, and D_*=Q(nu_*)-1/6>0.

The conditional group means are z b_*. The box ensures
\[
|b_*|^2<1+(1-\mu)^2<2,
\]
so the total within-group variance is strictly positive:
\[
E_*|x-zb_*|^2=2-|b_*|^2>0.
\tag{5}
\]
This is not a support-allocation assumption.

Keep the weights fixed and consider the position-to-moment map
\[
\Phi(x_1,\ldots,x_n)
=\left(\sum_iw_iU_i,\ \sum_iw_iV_i,\
\sum_iw_i z_iU_i,\ \sum_iw_i z_iV_i,\
\sum_iw_i|x_i|^2\right).
\tag{6}
\]

**Rank lemma.** The position Jacobian D Phi has rank five at the old law.

Indeed, a linear dependence among its rows would supply alpha,beta in R^2 and gamma in R such that, for every i,
\[
w_i(\alpha+z_i\beta+2\gamma x_i)=0.
\tag{7}
\]
If gamma=0, nonempty positive and negative groups imply alpha+beta=alpha-beta=0. If gamma is nonzero, every old position in a given group must be the same point. Both groups would then have zero conditional variance, contradicting (5). Thus the dependence is trivial.

The proof covers one singleton group and all lower-support configurations without assuming 2+2. Two singleton groups alone are infeasible, since their energy would be |b_*|^2<2. Merging duplicates does not change (5). More generally, this Jacobian criterion is exactly nonzero within-group variance when both groups have positive mass.

## 3. Constraint qualification and the original-box KKT multipliers

Parameterize the fixed n-label family by its positive weights and all old positions, keeping z_i fixed. The original minimizer is a local minimum in this family. Near the old law, the inequalities w_i>=0 are inactive.

Use exactly two group-mass equalities,
\[
\sum_{i:z_i=+}w_i=1/2,\qquad
\sum_{i:z_i=-}w_i=1/2,
\tag{8}
\]
the two overall mean equalities, the energy equality, and the four box inequalities from (1). Total mass and Ez=0 are already consequences of (8); they are not added again as redundant constraints.

These constraints satisfy the linear independence constraint qualification (LICQ) at the old law. To verify it, take a dependence among gradients of the equalities and active inequalities and restrict to position variations. The two mean rows, energy row, and active box rows are a subset of the five independent rows in (6), up to signs. Because lambda>0, at most one side of either box coordinate can be active. All their coefficients vanish. The only remaining rows are the two group-mass gradients, which are independent on the weight variables because both groups are nonempty.

The classical Karush–Kuhn–Tucker necessary conditions under LICQ therefore apply to this smooth finite-dimensional problem. Let alpha in R^2 and gamma in R be multipliers for overall means and energy. Let beta be the multiplier vector formed from the nonnegative multipliers of the original box's upper and lower faces. It is an **outward normal of the original box**:
\[
\beta\cdot(b-b_*)\le0
\qquad\text{for every }b\in\mathcal K_\lambda.
\tag{9}
\]
For an inactive coordinate beta_j=0; at its upper face beta_j>=0, and at its lower face beta_j<=0.

With M fixed at the old covariance, define
\[
f_M(u,v)=\frac{u^4+v^4}{12}+Muv,
\]
\[
P_z(u,v)=f_M(u,v)+\alpha\cdot(u,v)
+\gamma(u^2+v^2)+z\beta\cdot(u,v).
\tag{10}
\]
The function f_M is the first-variation integrand of Q at nu_*, not an identity expressing Q itself as its integral for arbitrary laws.

Position stationarity gives w_i grad P_{z_i}(x_i)=0. Weight stationarity, with group-mass multipliers tau_z, gives P_{z_i}(x_i)+tau_{z_i}=0. Thus
\[
\boxed{\nabla P_{z_i}(x_i)=0,\qquad
P_{z_i}(x_i)=\ell_{z_i},\quad \ell_z=-\tau_z.}
\tag{11}
\]
All old positions are stationary, and all old atoms in a group have the same potential value. This includes a singleton group: its group-mass multiplier still gives the stated value, without requiring an internal weight-transfer direction in that group.

The box multiplier must come from this original problem. Replacing it by an arbitrary multiplier obtained by fixing b=b_* in advance would not provide (9).

## 4. An exact difference identity and a descending free corner

For any feasible finite-fourth-moment law nu, let M_nu=E_nu UV. Expanding the covariance square and using the common overall means and energy yields the exact identity
\[
\boxed{
Q(\nu)-Q(\nu_*)
=\int P\,d(\nu-\nu_*)
-\beta\cdot(b_\nu-b_*)
+\frac12(M_\nu-M)^2.
}
\tag{12}
\]
By (9), the last two terms are nonnegative. For perspective, if every P_z(x) were at least ell_z over the plane, the common group masses and (11) would make the first term nonnegative too, certifying global optimality even without a support cap. Stationarity alone does not imply such a global bound.

Here a finite comparison is enough to find a strict descent. Consider the eight-point free law
\[
\nu_0(z,\sigma,\tau)=\frac{1+z\mu\sigma}{8},
\qquad (U,V)=(\sigma,\tau),\qquad z,\sigma,\tau\in\{-1,1\}.
\tag{13}
\]
All its weights are positive. It has balanced groups, uniform total corner masses, mean zero, energy two,
\[
b_0=(\mu,0)\in\mathcal K_\lambda,\qquad
M_0=0,\qquad Q(\nu_0)=1/6.
\tag{14}
\]
This is a comparison law with eight charged points, not a mixture inserted into the final five-label construction.

Use (12) for nu_0. Since the group masses in nu_0 and nu_* agree, (11) implies
\[
\begin{aligned}
&\sum_{z,\sigma,\tau}\frac{1+z\mu\sigma}{8}
\,[P_z(\sigma,\tau)-\ell_z]\\
&\qquad=-D_*+\beta\cdot(b_0-b_*)-\frac{M^2}{2}
\le-D_*<0.
\end{aligned}
\tag{15}
\]
At least one of these eight original group-labelled corners, say (z0,x0), therefore satisfies
\[
\boxed{P_{z_0}(x_0)-\ell_{z_0}\le-D_*<0.}
\tag{16}
\]
It cannot coincide with an old point in that same group, since all such points have value ell_z0. It may have the same spatial coordinates as an opposite-group atom, which remains a different charged label.

The comparison generally changes b from b_* to b0. The sign of its normal term in (15) is exactly where the original box multipliers are essential. No fixed-b dual is substituted.

## 5. Insert one atom and repair exactly five moments

Choose any old positive-weight atom j in group z0. For a small parameter eta>0, reduce its weight from w_j to w_j-eta, leave all other old weights unchanged, and give the new fixed corner x0 in that group weight eta.

These weight changes preserve both group masses exactly. Now allow only old positions to move. Define
\[
\psi_z(u,v)=(u,v,zu,zv,u^2+v^2)
\]
and seek old positions x_i(eta) satisfying
\[
\sum_{i=1}^n(w_i-\eta\mathbf1_{\{i=j\}})
\psi_{z_i}(x_i(\eta))
+\eta\psi_{z_0}(x_0)
=(0,0,b_{*,1},b_{*,2},2).
\tag{17}
\]
At eta=0 the derivative of the left side in old positions is the rank-five Jacobian from Section 2. Choose any invertible five-coordinate minor and keep all remaining old coordinates fixed. The classical finite-dimensional implicit function theorem produces a smooth solution to (17), with x_i(0)=x_i, for eta sufficiently close to zero.

For sufficiently small positive eta, the donor weight remains positive and all other old weights remain positive. The positions stay finite. The new corner is separated from every old same-group position at eta=0, so it remains a distinct group-labelled atom after a sufficiently small repair. Old same-group distinctness can likewise be preserved, although only an upper support bound is needed.

The resulting law nu_eta has at most n+1<=5 charged atoms. It retains exactly:
\[
P(z=\pm1)=1/2,\quad EU=EV=0,\quad
b_{\nu_\eta}=b_*,\quad E(U^2+V^2)=2.
\tag{18}
\]
Thus it remains in the original box even when b_* is on its boundary. The covariance M_nu is not an added constraint; it is part of the objective and is handled by (12).

This is one law with one additional stored label. It does not retain an eight-point comparison mixture or an uncharged randomization variable.

## 6. Strict decrease and the all-lambda conclusion

Along the repaired curve, b is fixed. Equation (12) becomes
\[
Q(\nu_\eta)-Q(\nu_*)
=\int P\,d(\nu_\eta-\nu_*)
+\frac12(M_{\nu_\eta}-M)^2.
\tag{19}
\]
The multipliers, M in P, and the old potentials are held fixed in this identity. The covariance square has zero first derivative at eta=0. Differentiating the first term and using (11),
\[
\begin{aligned}
\left.\frac{d}{d\eta}Q(\nu_\eta)\right|_{\eta=0}
&=P_{z_0}(x_0)-P_{z_j}(x_j)
+\sum_iw_i\nabla P_{z_i}(x_i)\cdot x_i'(0)\\
&=P_{z_0}(x_0)-\ell_{z_0}\\
&\le-D_*<0.
\end{aligned}
\tag{20}
\]
Consequently Q(nu_eta)<Q(nu_*)=C4 for every sufficiently small positive eta. For example, after shrinking the interval one has Q(nu_eta)<=C4-(D_*/2)eta. This is a local step estimate; its allowable eta is not asserted to be uniform in lambda or in minimizers.

Since nu_eta uses at most five labels,
\[
C_5(\lambda)\le Q(\nu_\eta)<C_4(\lambda).
\]
This proves (3) at every fixed lambda in the full open interval.

If the original minimizer had n<=3 positive distinct group-labelled atoms, the same construction would give a strict improvement with at most four atoms, contradicting its definition as a C4 minimizer. Thus the argument also proves n=4 without assuming that support count in the rank or KKT steps.

No step required a particular group allocation. In particular a singleton group, if present in a hypothetical minimizing representation, does not invalidate the Jacobian, constraint qualification, group constant, donor choice, or repair.

The only accepted value inputs used to exclude a non-descending situation were attainment of C4, the box's positive within-group variance, and C4>1/6. The rest of the argument is finite-dimensional first-order analysis plus exact moment repair.

## 7. Relation to finite encoders and scope

For each fixed lambda, N10 gives
\[
H_m(R,\varepsilon_R)=aR-a(1-a)C_m(\lambda)R^2+o(R^2)
\]
for m=4,5 and every nonnegative epsilon_R/sqrt(R)->lambda. Subtracting these two fixed-parameter expansions proves (4). The new law is a finite feasible moment law, so N10's original-support exact-rate construction applies to it.

There are no equality points C5=C4 in the open interval. N11's explicit near-threshold gap remains a quantitative accepted result, while the present proof establishes strictness everywhere without giving a closed-form uniform gap function.

The proof does not provide a universal insertion mass, a quantitative conditioning bound for the inverse moment Jacobian, a globally optimal five-label support description, or a moving-lambda finite-R remainder. It does not add an occupancy cap or change the source/channel.

The KKT necessary conditions under LICQ and the implicit function theorem are classical tools. The claims established here are their verified application to this support-constrained model, the normal-sign difference identity, and the resulting feasible one-atom descent. No originality claim for those tools or for the research result is made.

Rank/constraint qualification, the dual identity and insertion, and an independent obstruction check were completed analytically. The integrated new draft received one bounded review. Scientific numerical, arithmetic-script, and training cost is zero; no installation, payment, upload, user-chat contact, or old-certificate rerun occurred.

Finite-label information benefit is not a claim about neurons, training performance, or compute cost. The previous full-verification and final scale/cost obligations remain outstanding.

One substantive next question is to replace the existence argument by an explicit five-label family and a verifiable positive benefit function over the whole open interval, without assuming access to unknown C4 minimizers and their KKT multipliers. This asks for a constructive global certificate, not an optimal constant. It is not pursued here.
