# Critical information bottleneck: a realizable cardinality gap

P09-N1-CRITICAL-IB-CARDINALITY · 2026-10-25 · all information quantities in nats.

This note proves a global low-rate theorem for a specific full-support finite channel. It does not assert a theorem for every channel with a degenerate critical Hessian. In particular, the exact three-state constant remains unsolved here. No numerical optimization, training, simulation, or arithmetic script was used.

## 1. Model and result

Let $X=(X_1,X_2)\in\{-1,1\}^2$ have uniform law $p$. Conditional on $X$, pass the two coordinates independently through a binary symmetric channel with correlation $0<\lambda<1$:

\[
 W(y\mid x)=\prod_{j=1}^2\frac{1+\lambda x_jy_j}{2}.
\]

Thus each bit flips with probability $(1-\lambda)/2$, every channel entry is positive, and $pW=p$. Set

\[
 K=\lambda^2(1-\lambda^2)>0,
 \quad A(q)=D(q\Vert p),\quad B(q)=D(qW\Vert p),
 \quad L(q)=\lambda^2 A(q)-B(q).
\]

For integers $m\ge2$, define the **global** constrained value

\[
 F_m(R)=\sup\{I(Y;T):Y-X-T,\ I(X;T)\le R,\ |\mathcal T|\le m\}.
 \tag{1}
\]

The count $m$ includes all labels, including any background label. It is not the $k$ in the earlier local file `research/onset_theorem.md`, which permits $k+1$ labels.

Let $\mathcal P_m$ be the laws of $U=(U_1,U_2)\in\mathbb R^2$ satisfying

\[
 |\operatorname{supp}\nu|\le m,\qquad
 \mathbb E_\nu U=0,\qquad
 \mathbb E_\nu(U_1^2+U_2^2)=2.
\]

Define

\[
 \Psi(\nu)=\frac12(\mathbb E_\nu U_1U_2)^2
              +\frac1{12}\mathbb E_\nu(U_1^4+U_2^4),
 \qquad c_m=\min_{\nu\in\mathcal P_m}\Psi(\nu).
 \tag{2}
\]

**Theorem.** For this source and channel:

1. The KL contraction coefficient and local quadratic coefficient satisfy
   $\eta=\rho^2=\lambda^2$. Moreover $L(q)>0$ for every $q\ne p$.
2. The critical source space has dimension two. The actual KL deficit obeys the fourth-order coercivity established in Section 3.
3. The minimum in (2) exists. For every fixed integer $m\ge2$,

   \[
   F_m(R)=\lambda^2 R-Kc_mR^2+o(R^2)\qquad(R\downarrow0).
   \tag{3}
   \]

4. Its constants satisfy

   \[
   c_2=\frac13,\qquad
   \frac16<c_3\le\frac29<\frac13,\qquad
   c_m=\frac16\quad(m\ge4).
   \tag{4}
   \]

In particular there are **strict global second-order improvements** from two to three labels and from three to four labels. The coefficient gap from two to four labels is exactly $K/6$. The unrestricted value $F_\infty$, allowing arbitrary finite alphabets, also has coefficient $K/6$; a separate converse appears in Section 8.

In the notation $F_m=\eta R-C_mR^2+o(R^2)$, the coefficient is $C_m=Kc_m$. For the concrete choice $\lambda=1/2$,

\[
 C_2=\frac1{16},\qquad
 \frac1{32}<C_3\le\frac1{24},\qquad C_m=\frac1{32}\ (m\ge4).
 \tag{5}
\]

The inequalities in (4) do not claim that $c_3=2/9$. That endpoint comes from one explicit feasible family.

## 2. Exact posterior representation and strict contraction

For a finite-label encoder, write $w_i=P(T=i)$ and $q_i=P(X\mid T=i)$, omitting zero-weight labels. Then

\[
 \sum_iw_iq_i=p,\quad
 J:=I(X;T)=\sum_iw_iA(q_i),\quad
 I(Y;T)=\sum_iw_iB(q_i).
 \tag{6}
\]

Conversely any such posterior mixture is realized by the stochastic encoder

\[
 P(T=i\mid X=x)=\frac{w_iq_i(x)}{p(x)}.
 \tag{7}
\]

The barycenter identity makes (7) sum to one, so this is an exact parametrization, not merely a local relaxation.

Every $q$ has unique Walsh coordinates

\[
 \frac{q(x)}{p(x)}=1+a x_1+b x_2+c x_1x_2.
 \tag{8}
\]

The valid domain $\mathcal D\subset\mathbb R^3$ is the compact polytope on which all four values in (8) are nonnegative. The barycenter condition in (6) is exactly

\[
 \sum_iw_i a_i=\sum_iw_i b_i=\sum_iw_i c_i=0.
 \tag{9}
\]

The channel acts diagonally:

\[
 \frac{(qW)(y)}{p(y)}=1+\lambda a y_1+\lambda b y_2+\lambda^2c y_1y_2.
 \tag{10}
\]

For a scalar bit with mean $s$, put

\[
 \phi(s)=\frac{1+s}{2}\log(1+s)+\frac{1-s}{2}\log(1-s)
 =\sum_{k\ge1}\frac{s^{2k}}{2k(2k-1)}.
 \tag{11}
\]

The series follows by integrating the power series of $\operatorname{atanh}s$, first for $|s|<1$, then at the endpoints by convergence and continuity. Hence

\[
 \phi(\lambda s)\le\lambda^2\phi(s),
 \quad\text{with strict inequality if }s\ne0.
 \tag{12}
\]

Indeed the $k=1$ terms agree, while every $k\ge2$ coefficient of $\lambda^2\phi(s)-\phi(\lambda s)$ is positive.

Here is a direct product-channel proof, including correlated input laws $q$. Let $u$ denote the uniform bit law, and form $X,Y$ using $q,W$. The KL chain rule and (12) give

\[
\begin{aligned}
 B(q)
 &=D(q_{Y_1}\Vert u)+\mathbb E_{Y_1}D(q_{Y_2\mid Y_1}\Vert u)\\
 &\le\lambda^2\left[D(q_{X_1}\Vert u)
       +\mathbb E_{Y_1}D(q_{X_2\mid Y_1}\Vert u)\right]\\
 &\le\lambda^2\left[D(q_{X_1}\Vert u)
       +\mathbb E_{X_1}D(q_{X_2\mid X_1}\Vert u)\right]
 =\lambda^2A(q).
 \tag{13}
\end{aligned}
\]

The first inequality applies (12) to $X_1\to Y_1$ and, conditional on $Y_1$, to $X_2\to Y_2$. For the second, $q_{X_2\mid Y_1}$ is a mixture of $q_{X_2\mid X_1}$, because $X_2-X_1-Y_1$ is Markov; use convexity of relative entropy and average over $Y_1$. Conditional terms with zero conditioning mass can be omitted.

The channel map (10) is invertible because $\lambda>0$. If $q\ne p$, then $qW\ne p$, so at least one output marginal or positive-probability conditional appearing in the first line of (13) is nonuniform. The corresponding input bias is nonzero. At least one application of (12) is then strict. Therefore

\[
 L(q)>0\quad\text{for every }q\ne p.
 \tag{14}
\]

This proves $\eta\le\lambda^2$. Taking $q/p=1+s x_1$ and $s\to0$ gives $B/A=\phi(\lambda s)/\phi(s)\to\lambda^2$, so $\eta=\lambda^2$. Notice that this supremum is not attained by any $q\ne p$.

The input and output Fisher quadratic forms in (8) are

\[
 G=a^2+b^2+c^2,\qquad H=\lambda^2(a^2+b^2)+\lambda^4c^2.
\]

Thus $\rho^2=\lambda^2$, and the critical tangent space is exactly

\[
 E=\{p(x)(a x_1+b x_2):a,b\in\mathbb R\}.
 \tag{15}
\]

It has two independent source directions, not merely multiple copies of a single direction assigned to different labels.

## 3. Actual KL expansion and global coercivity

Write $h=aX_1+bX_2+cX_1X_2$, with expectation under uniform $p$. The entropy expansion is

\[
 A=\frac12\mathbb E h^2-\frac16\mathbb E h^3
                       +\frac1{12}\mathbb E h^4+O(\|(a,b,c)\|^5),
\]

where

\[
\begin{aligned}
 \mathbb E h^2&=a^2+b^2+c^2,\\
 \mathbb E h^3&=6abc,\\
 \mathbb E h^4&=a^4+b^4+c^4+6a^2b^2+6a^2c^2+6b^2c^2.
\end{aligned}
\]

Substitute (10) into the same expansion for $B$. With $r^2=a^2+b^2$, this gives the ordinary degree-four expansion

\[
\begin{aligned}
 L(a,b,c)
 ={}&K\left[\frac12(c-ab)^2+\frac{a^4+b^4}{12}\right]\\
 &+\frac K2(1+\lambda^2)r^2c^2
 +\frac K{12}(1+\lambda^2+\lambda^4)c^4
 +O(\|(a,b,c)\|^5).
 \tag{16}
\end{aligned}
\]

All constants in this note may depend on the fixed $\lambda\in(0,1)$. No uniform claim as $\lambda$ approaches 0 or 1 is intended.

Set

\[
 Q_0=\frac12(c-ab)^2+\frac{a^4+b^4}{12}.
\]

The elementary inequalities

\[
 r^4\le2(a^4+b^4)\le24Q_0,
 \quad c^2\le2(c-ab)^2+2a^2b^2
             \le2(c-ab)^2+\frac12r^4\le16Q_0
 \tag{17}
\]

show that $r^4+c^2\le40Q_0$. On a ball of radius $\delta\le1$, the remainder in (16) has absolute value at most

\[
 C\delta(r^4+c^2),
\]

because $\|(a,b,c)\|^5\le C'(r^5+|c|^5)\le C'\delta(r^4+c^2)$. The other displayed terms in (16) are nonnegative. In particular, (17) gives $L\ge(K-40C\delta)Q_0$; once this coefficient is positive, it gives both $L\ge(K-40C\delta)(r^4+c^2)/40$ and $L\ge(K/24-(5/3)C\delta)r^4$. Thus, for sufficiently small $\delta$,

\[
 L\ge\gamma_0(r^4+c^2),
 \qquad L\ge\left(\frac K{24}-\varepsilon_\delta\right)r^4,
 \quad \varepsilon_\delta\to0\ (\delta\downarrow0),
 \tag{18}
\]

with $\gamma_0>0$. This is a quantitative fourth-order nondegeneracy of the real channel.

On the compact part of $\mathcal D$ outside this ball, $L>0$ by (14), and $r^4+c^2>0$. The ratio has a positive minimum there. Combining with (18) gives the **global** bound

\[
 L(a,b,c)\ge\gamma\big[(a^2+b^2)^2+c^2\big]
 \quad\text{on all of }\mathcal D,
 \tag{19}
\]

for some $\gamma>0$. Continuity includes boundary posteriors, using $0\log0=0$. We will also use the global inequality

\[
 A(q)\le\chi^2(q\Vert p)=a^2+b^2+c^2,
 \tag{20}
\]

which follows from $\log u\le u-1$, with the boundary obtained by continuity.

## 4. The transverse correction must preserve the common barycenter

Consider finitely many leading critical coordinates $(u_i,z_i)$ with weights $w_i$, satisfying

\[
 \sum_iw_i(u_i,z_i)=0,\qquad \sum_iw_i(u_i^2+z_i^2)=2.
\]

Use actual posterior families

\[
 \frac{q_i(t)(x)}{p(x)}
   =1+t(u_i x_1+z_i x_2)+t^2 v_i x_1x_2,
 \qquad \sum_iw_i v_i=0.
 \tag{21}
\]

Under this weighted scaling, (16) gives

\[
 \sum_iw_iL(q_i(t))
 =Kt^4\sum_iw_i\left[\frac12(v_i-u_iz_i)^2
                        +\frac{u_i^4+z_i^4}{12}\right]+o(t^4).
 \tag{22}
\]

Let $M=\sum_iw_i u_iz_i$. Because the residual $v_i-u_iz_i$ has weighted mean $-M$,

\[
 \sum_iw_i(v_i-u_iz_i)^2\ge M^2,
\]

with equality exactly when

\[
 v_i=u_iz_i-M\quad\text{on positive-weight labels}.
 \tag{23}
\]

This produces (2). Setting $v_i=u_iz_i$ separately for each label is generally invalid: its barycenter is $M$, not zero. The covariance penalty $M^2/2$ is a real feasibility cost. For example, an equal-weight two-point law at $(1,1)$ and $(-1,-1)$ would give the spurious value $1/6$ if this penalty were erased; its actual value is $1/2+1/6=2/3$.

Section 4 alone is a local construction. Sections 5–7 establish existence, exact-budget achievability, and the global converse.

## 5. Existence and evaluation of the moment constants

### 5.1 A minimum really exists

The class $\mathcal P_m$ is nonempty for $m\ge2$; take equal mass at $\pm(\sqrt2,0)$. A minimizing sequence with bounded $\Psi$ has uniformly bounded $\mathbb E(U_1^4+U_2^4)$, hence uniformly bounded $\mathbb E\|U\|^4$. It is tight and has a weakly convergent subsequence.

The set of probability measures with support size at most $m$ is weakly closed. Otherwise the limit would give positive mass to $m+1$ disjoint open neighborhoods of distinct support points; the Portmanteau inequality would force every sufficiently late measure to give positive mass to all these neighborhoods, a contradiction.

The fourth-moment bound makes first and second moments uniformly integrable: for example,

\[
 \mathbb E[\|U\|^2\mathbf1_{\{\|U\|>M\}}]
 \le M^{-2}\mathbb E\|U\|^4.
\]

Therefore $\mathbb EU$, $\mathbb E\|U\|^2$, and $\mathbb EU_1U_2$ converge to the corresponding moments of the weak limit. The limit stays in $\mathcal P_m$. The fourth-moment term is lower semicontinuous; the squared covariance term is continuous under this convergence. The limit is a minimizer. This argument uses uniform integrability only for moments of order at most two, not for the fourth moments.

### 5.2 Universal lower bound and its exact equality law

Put $x=\mathbb EU_1^2$, $y=\mathbb EU_2^2$, $M=\mathbb EU_1U_2$, so $x+y=2$. Jensen gives

\[
 \Psi\ge\frac{M^2}{2}+\frac{x^2+y^2}{12}\ge\frac16.
 \tag{24}
\]

Equality requires simultaneously

\[
 M=0,\quad x=y=1,\quad U_1^2=U_2^2=1\ \text{almost surely}.
 \tag{25}
\]

Together with $\mathbb EU_1=\mathbb EU_2=0$, these uniquely force the uniform law on the four corners $(\pm1,\pm1)$. Indeed its corner probabilities are the inverse Walsh transform of $(1,\mathbb EU_1,\mathbb EU_2,\mathbb EU_1U_2)=(1,0,0,0)$, hence each equals $1/4$. This law is feasible for all $m\ge4$, so $c_m=1/6$ there. Since the three-point minimum exists and cannot attain the unique four-point equality law,

\[
 c_3>1/6.
 \tag{26}
\]

### 5.3 The two-point minimum

A centered nonconstant two-point law lies on a line through the origin. Write its masses as $w,1-w$, with $0<w<1$. If a scalar variable along that line is standardized to variance one, its fourth moment is

\[
 \kappa(w)=\frac{1}{w(1-w)}-3\ge1.
\]

Thus its rank-one covariance gives $M^2=xy$, and

\[
 \mathbb E(U_1^4+U_2^4)=\kappa(w)(x^2+y^2).
\]

Using $x+y=2$,

\[
 \Psi\ge\frac{xy}{2}+\frac{x^2+y^2}{12}
       =\frac13+\frac{xy}{3}\ge\frac13.
 \tag{27}
\]

Equality is achieved by masses $1/2,1/2$ at $\pm(\sqrt2,0)$, or with the coordinates exchanged. Hence $c_2=1/3$.

### 5.4 A strictly better three-point law

Take $h=2/\sqrt3$, and put masses $1/2,1/4,1/4$ at

\[
 (h,0),\quad(-h,h),\quad(-h,-h).
\]

This law has zero mean, second-moment trace $3h^2/2=2$, and $M=0$. Its fourth-moment sum is $3h^4/2=8/3$, so

\[
 \Psi=2/9,\qquad c_3\le2/9.
 \tag{28}
\]

For transparency, an exact posterior implementation of this geometry is

\[
\begin{array}{c|c}
 w_i&q_i(x)/p(x)\\ \hline
 1/2&1+s x_1\\
 1/4&(1-s x_1)(1+s x_2)\\
 1/4&(1-s x_1)(1-s x_2).
\end{array}
 \tag{29}
\]

For $|s|<1$ these are positive probability laws and their weighted density is exactly one. Each posterior is a product distribution. Therefore

\[
 J(s)=\frac32\phi(s),\qquad I(Y;T)=\frac32\phi(\lambda s).
\]

As $s\to0$, $J=3s^2/4+O(s^4)$ and the deficit is $Ks^4/8+O(s^6)$, giving the achievable coefficient $2K/9$. This family proves an upper bound on $c_3$, not its optimality.

## 6. Achievability at every sufficiently small rate

Choose any finite feasible law in (2), and use (21) with (23). Its coefficients are fixed and finite, so all four probabilities of each posterior are strictly positive for sufficiently small $|t|$. Its barycenter equals $p$ exactly for all such $t$, by the first-moment constraints and $\sum_iw_i v_i=0$. Equation (7) realizes a valid encoder with at most $m$ labels.

The rate and deficit are analytic near $t=0$. Simultaneously flipping $x_1,x_2$ transforms $q_i(t)$ to $q_i(-t)$; it preserves the uniform reference and the channel. Consequently both information quantities are even analytic functions of $t$. Equations (16), (21), and the energy normalization yield

\[
 J(t)=t^2+O(t^4),\qquad
 \sum_iw_iL(q_i(t))=K\Psi(\nu)t^4+O(t^6).
 \tag{30}
\]

Set $s=t^2$. The even power series defines an analytic function $J(s)=s+O(s^2)$, with derivative one at zero. The inverse function theorem in $s$, not in $t$, gives $s(R)=R+O(R^2)>0$ for every sufficiently small positive $R$. Thus this encoder saturates $J=R$ exactly and achieves

\[
 I(Y;T)=\lambda^2R-K\Psi(\nu)R^2+O(R^3).
\]

Using a minimizing law proves

\[
 \limsup_{R\downarrow0}\frac{\lambda^2R-F_m(R)}{R^2}\le Kc_m.
 \tag{31}
\]

## 7. Global fixed-alphabet converse

Fix $m\ge2$. For any encoder with at most $m$ labels and $J\le R$, define the total budget deficit

\[
 D_R=\lambda^2R-I(Y;T)
     =\lambda^2(R-J)+\sum_iw_iL(q_i).
 \tag{32}
\]

Both terms on the right are nonnegative, by (13). Consider an arbitrary sequence $R\downarrow0$ of encoders. If the liminf of $D_R/R^2$ is infinite, the desired lower bound is automatic. Otherwise pass to a subsequence realizing a finite liminf. It satisfies $D_R=O(R^2)$. Hence

\[
 J=R-O(R^2),\qquad
 \sum_iw_i\big[(a_i^2+b_i^2)^2+c_i^2\big]=O(R^2),
 \tag{33}
\]

using (19). Pad to $m$ labels, assigning $q_i=p$ to zero-weight labels. Passing to a further subsequence, $w_i\to\pi_i$ for every $i$. Write $r_i^2=a_i^2+b_i^2$.

### 7.1 Labels whose weights vanish

If $\pi_i=0$, (33) gives

\[
 \frac{w_ir_i^2}{R}
 \le\sqrt{w_i}\left(\frac{w_ir_i^4}{R^2}\right)^{1/2}\to0,
 \qquad \frac{w_ic_i^2}{R}=O(R)\to0.
 \tag{34}
\]

Therefore (20) implies $w_iA(q_i)/R\to0$. They contribute no leading input rate. Moreover

\[
 \frac{\|w_i(a_i,b_i)\|}{\sqrt R}
 \le\sqrt{w_i}\left(\frac{w_ir_i^2}{R}\right)^{1/2}\to0,
 \qquad
 \frac{|w_ic_i|}{R}
 \le\sqrt{w_i}\left(\frac{w_ic_i^2}{R^2}\right)^{1/2}\to0.
 \tag{35}
\]

They also contribute no limiting critical or transverse barycenter. This conclusion includes rare nonlocal posteriors, intermediate scales, and arbitrarily small weights; locality of every posterior has not been assumed. Since $m$ is fixed, summing these negligible contributions over the disappearing labels is valid.

### 7.2 Positive limiting weights

For every $i$ with $\pi_i>0$, (33) implies

\[
 (a_i,b_i)=O(\sqrt R),\qquad c_i=O(R).
\]

Extract a further subsequence so that

\[
 (a_i,b_i)/\sqrt R\to(u_i,z_i),\qquad c_i/R\to v_i.
 \tag{36}
\]

The weights $\pi_i>0$ sum to one. Equations (9), (35) give

\[
 \sum_{\pi_i>0}\pi_i(u_i,z_i)=0,
 \qquad\sum_{\pi_i>0}\pi_i v_i=0.
 \tag{37}
\]

For these labels $A(q_i)/R\to(u_i^2+z_i^2)/2$, by its Taylor expansion. Combining $J/R\to1$ with (34) yields

\[
 \sum_{\pi_i>0}\pi_i(u_i^2+z_i^2)=2.
 \tag{38}
\]

Thus their limiting critical law belongs to $\mathcal P_m$. Equation (16) gives

\[
 \frac{L(q_i)}{R^2}\to
 K\left[\frac12(v_i-u_iz_i)^2+\frac{u_i^4+z_i^4}{12}\right].
 \tag{39}
\]

No assumption about a smooth optimizing branch or second-order expansion of its weights was made. The bounds in (33) alone produced the necessary subsequential scaling.

Dropping the nonnegative unsaturated-budget term and the nonnegative deficits of disappearing labels in (32), and using (37) and the constrained minimization of Section 4, gives

\[
\begin{aligned}
 \liminf\frac{D_R}{R^2}
 &\ge K\sum_{\pi_i>0}\pi_i
       \left[\frac12(v_i-u_iz_i)^2+\frac{u_i^4+z_i^4}{12}\right]\\
 &\ge K\Psi\left(\sum_{\pi_i>0}\pi_i\delta_{(u_i,z_i)}\right)
 \ge Kc_m.
 \tag{40}
\end{aligned}
\]

Apply this to encoders within $o(R^2)$ of the supremum in (1). Existence of such encoders follows from the definition of the supremum, and (31) ensures their deficits are $O(R^2)$. Equations (31) and (40) prove (3). This is a converse over the global encoder class, including unused rate budget, rather than only a comparison of candidate local branches.

## 8. Optional extension: no finite-alphabet restriction

The fixed-$m$ extraction in Section 7 cannot simply be used when the number of labels grows with $R^{-1}$. An independent integrated bound settles the unrestricted second-order coefficient.

Represent an encoder by its posterior probability measure $\mu_R$ on the compact polytope $\mathcal D$. Equations (6), (19), and (32) become integrals. As before, it suffices to consider $D_R=O(R^2)$, which implies

\[
 J/R\to1,\qquad \int(r^4+c^2)\,d\mu_R=O(R^2).
 \tag{41}
\]

Fix a small $\delta>0$ and partition into the near ball $\|(a,b,c)\|\le\delta$ and its complement. By (14), compactness, and continuity, $L\ge\ell_\delta>0$ on the complement. Consequently its mass is $O_\delta(R^2)$; its contribution to $J$ is also $O_\delta(R^2)$, since $A\le\log4$.

In the near ball,

\[
 A=\frac12(r^2+c^2)+O\big(\delta(r^2+c^2)\big).
\]

Together with $\int c^2=O(R^2)$ and (41), this implies

\[
 \liminf_{R\downarrow0}\frac{\int_{\rm near}r^2\,d\mu_R}{R}
 \ge\frac{1}{1/2+C\delta}.
 \tag{42}
\]

Cauchy–Schwarz and $\mu_R(\mathrm{near})\le1$ give

\[
 \int_{\rm near}r^4\,d\mu_R
 \ge\left(\int_{\rm near}r^2\,d\mu_R\right)^2.
\]

Using the sharp local bound in (18), then taking $R\downarrow0$ for fixed $\delta$, and only afterwards $\delta\downarrow0$, proves

\[
 \liminf\frac{D_R}{R^2}\ge K/6.
 \tag{43}
\]

Four labels attain this coefficient. Explicitly, assign mass $1/4$ to each $(\sigma,\tau)\in\{-1,1\}^2$ and set

\[
 q_{\sigma\tau}(x)/p(x)=(1+s\sigma x_1)(1+s\tau x_2).
 \tag{44}
\]

The barycenter is exactly $p$, $J=2\phi(s)$, and $I(Y;T)=2\phi(\lambda s)$. Since $J=s^2+O(s^4)$, its deficit is $Ks^4/6+O(s^6)$. Inverting the rate yields

\[
 F_\infty(R)=\lambda^2R-\frac K6R^2+o(R^2).
 \tag{45}
\]

This proof covers arbitrarily large finite alphabets and also posterior probability measures. It is included for completeness, not as an originality claim about the unrestricted product-BSC curve, which is connected to the classical multibit Mrs. Gerber lemma.

## 9. Scope, comparison, and remaining work

The proved positive statement is about the number of states of a stochastic representation at the **same information budget**, allowing the encoder to be redesigned. It says nothing by itself about physical neurons, a prescribed split operation, sample complexity, computational cost, or whether an optimizer will find the encoder.

The earlier strict-gap argument assumes $\eta>\rho^2$, a positive-definite local quadratic deficit, and nontrivial remote posteriors attaining $B/A=\eta$. Here $\eta=\rho^2$, no $q\ne p$ attains that ratio, and useful posteriors approach $p$ along a two-dimensional critical space. The replacement is the globally coercive quartic bound plus a finite-support moment problem, with coupled transverse barycenters.

Relevant primary sources were compared at their actual quantifiers; access scope and details are in [SOURCES_ZH.md](SOURCES_ZH.md).

- Ngampruetikorn–Schwab (2021) locate onset through the KL contraction coefficient and distinguish fixed-unperturbed-support perturbations; their nontrivial emerging-posterior formulas do not directly provide the present fixed-$m$ quartic global converse. [Conference paper](https://papers.nips.cc/paper/2021/file/af8d9c4e238c63fb074b44eb6aed80ae-Paper.pdf), [author archive](https://pmc.ncbi.nlm.nih.gov/articles/PMC9806839/).
- Parker–Dimitrov (2022) analyze symmetry-breaking local stationary branches and their stability under their $M$-singular hypotheses. Multiple label copies of one crossing source direction do not constitute the two independent source directions here; local stability alone does not establish (3). [Full primary article](https://pmc.ncbi.nlm.nih.gov/articles/PMC9498195/).
- Benger–Asoodeh–Chen (2023) prove tight cardinality requirements for the uniform $n$-ary Hamming channel, including a low-rate linear segment. This product BSC is a different channel, with transition probabilities depending on the number of flipped bits; their result is not a fixed-two-state curvature formula for it. [arXiv v2](https://arxiv.org/html/2305.07000v2).
- The unrestricted multibit BSC problem has classical Mrs. Gerber connections. The 1973 original was located through bibliographic metadata, while a later primary article restates the multibit inequality; the original full proof was not accessible in this batch. [Original record](https://cris.technion.ac.il/en/publications/a-theorem-on-the-entropy-of-certain-binary-sequences-and-applicat/), [Levhari–Samorodnitsky (2022), Section 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC9601360/).

The finite targeted source check did not establish originality. The claim here is a self-contained proof of the specified subproblem, with its literature boundary recorded.

The next narrow analytic question is the exact minimum $c_3$ in (2) and the geometry of its minimizing three-point laws. It is not needed for the strict inequalities already proved. General critical channels, higher-dimensional critical spaces, a uniform theory in $\lambda$, higher-order terms, and the original project's full mathematical verification remain open in this batch. The separate M1 line and the original onset manuscript were not modified.
