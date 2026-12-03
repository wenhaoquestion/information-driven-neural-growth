# Unequal BSC strengths: the range and boundary of cardinality gains

P09-N2-ASYMMETRIC-IB · 2026-10-25 · natural logarithms throughout.

This is an applicability extension of the accepted N1 result, using classical scalar BSC information-bottleneck and product-allocation tools. It is not an originality claim. N1 is used as a proved input and is not re-audited here. All arguments below are analytic; no numerical calculation or training was run.

## 1. Model and statements

Let $X_1,X_2$ be independent uniform signs. Independently pass them through BSCs with positive correlations $\sqrt a,\sqrt b$, where $0<b\le a<1$:

\[
W_{a,b}(y\mid x)=
\frac{1+\sqrt a\,x_1y_1}{2}\,
\frac{1+\sqrt b\,x_2y_2}{2}.
\]

The input and output laws are both uniform on four points. Let

\[
F_m(R;a,b)=
\sup_{\substack{T-X-Y,\ I(X;T)\le R\\|\mathcal T|\le m}}I(Y;T),
\]

and let $F_\infty$ allow arbitrary finite alphabets. Set $\ell=\log2$ and define

\[
\phi(s)=\frac{1+s}{2}\log(1+s)+\frac{1-s}{2}\log(1-s),\qquad
f_c(r)=\phi\!\left(\sqrt c\,\phi^{-1}(r)\right),
\quad 0\le r\le\ell,
\tag{1}
\]

where $\phi^{-1}$ takes values in $[0,1]$.

**Theorem A: exact allocation and fixed mismatch.** For $0\le R\le2\ell$,

\[
F_4(R;a,b)=F_\infty(R;a,b)=
\max_{\substack{0\le r_1,r_2\le\ell\\r_1+r_2\le R}}
\{f_a(r_1)+f_b(r_2)\}.
\tag{2}
\]

For $0<R<\ell$, the allocation is unique, uses the full budget, and gives positive rate to the weaker bit exactly when

\[
b>f_a'(R).
\tag{3}
\]

If $b\le f_a'(R)$, including equality, the unique optimum is $(r_1,r_2)=(R,0)$ and

\[
F_m(R;a,b)=f_a(R)\qquad\text{for every }m\ge2.
\tag{4}
\]

If $b>f_a'(R)$, any encoder attaining $F_\infty$ has at least four positive-probability labels. In particular

\[
F_2(R;a,b)\le F_3(R;a,b)<F_4(R;a,b)=F_\infty(R;a,b).
\tag{5}
\]

For fixed $0<b<a<1$, there is a unique $R_0(a,b)\in(0,\ell)$ satisfying $f_a'(R_0)=b$. Thus (4) holds on the exact nonzero interval $0\le R\le R_0$. A fixed positive mismatch eliminates the cardinality advantage at sufficiently low rates. This is a fixed-channel result, not a limit obtained by sending a scaled parameter to infinity.

**Theorem B: mismatch on the information-budget scale.** Fix $a\in(0,1)$ and $\theta\ge0$, and, for each sufficiently small $R>0$, set

\[
b_R=a-\theta R,\qquad
F_{m,\theta}(R)=F_m(R;a,b_R),\qquad
K=a(1-a),\qquad \theta_*=\frac{2K}{3}.
\tag{6}
\]

This is a family of actual channels depending on $R$. Then

\[
F_{2,\theta}(R)=aR-\frac K3R^2+o(R^2),
\tag{7}
\]

\[
F_{4,\theta}(R)=F_{\infty,\theta}(R)
=aR-C_\theta R^2+O(R^3),
\tag{8}
\]

where

\[
C_\theta=
\begin{cases}
\displaystyle \frac K6+\frac\theta2-\frac{3\theta^2}{8K},
 &0\le\theta\le\theta_*,\\[1mm]
\displaystyle \frac K3,&\theta\ge\theta_*.
\end{cases}
\tag{9}
\]

The remainders in (7) and (8) are uniform for $\theta$ in each fixed compact interval $[0,\Theta]$. Consequently

\[
F_{4,\theta}(R)-F_{2,\theta}(R)
=\frac{3}{8K}(\theta_*-\theta)_+^2R^2+o(R^2),
\tag{10}
\]

uniformly on such intervals. Thus exact equality of the BSC strengths is not necessary for a second-order gain.

For every fixed $m\ge2$ there is also a global coefficient

\[
F_{m,\theta}(R)=aR-C_{m,\theta}R^2+o(R^2),
\tag{11}
\]

characterized by the moment formula in Section 6. In particular, for $0\le\theta<\theta_*$,

\[
C_\theta<C_{3,\theta}
\le \frac K3-\frac{(\theta_*-\theta)^2}{4K}
<\frac K3=C_{2,\theta}.
\tag{12}
\]

For $\theta\ge\theta_*$ all fixed $m\ge2$ have coefficient $K/3$. The exact three-state coefficient is not solved here.

**Theorem C: distinguish the boundary from the region above it.**

- If $\theta>\theta_*$ is fixed, then, for all sufficiently small positive $R$,
  \[
  F_{m,\theta}(R)=f_a(R)\qquad(m\ge2),
  \tag{13}
  \]
  exactly.
- If $\theta=\theta_*$, the optimal weaker-bit rate is positive and
  \[
  r_2^*(R)=\frac{1+6a}{10}R^2+O(R^3).
  \tag{14}
  \]
  Moreover
  \[
  F_{4,\theta_*}(R)-f_a(R)
  =\frac{K(1+6a)^2}{150}R^4+O(R^5)>0
  \tag{15}
  \]
  for sufficiently small $R$. By (5), both two and three labels remain strictly suboptimal there, despite equality of all second-order coefficients:
  \[
  0<F_{4,\theta_*}(R)-F_{m,\theta_*}(R)
  \le F_{4,\theta_*}(R)-f_a(R)=O(R^4),
  \quad m=2,3.
  \tag{16}
  \]

The explicit coefficient in (15) compares the unrestricted optimum with the strong-bit-only encoder. It is **not proved to be the coefficient of $F_4-F_2$ or $F_4-F_3$**. Those encoders could improve on $f_a(R)$ at higher orders.

## 2. Scalar curve: global value, strict concavity, and equality

The scalar formula (1) is the classical uniform-BSC IB curve associated with Mrs. Gerber's lemma. For completeness, the properties needed here have a short direct proof.

For a posterior of a uniform sign with bias $s$, input KL is $\phi(s)$ and output KL through the correlation-$\sqrt c$ BSC is $\phi(\sqrt c\,s)$. Since $\phi$ is even, the latter is $f_c(\phi(s))$.

For $0<r<\ell$, let $s=\phi^{-1}(r)\in(0,1)$. Differentiation gives

\[
f_c'(r)=
\frac{\sqrt c\,\operatorname{atanh}(\sqrt c\,s)}
     {\operatorname{atanh}(s)}.
\tag{17}
\]

Put $N(s)=\sqrt c\,\operatorname{atanh}(\sqrt c\,s)$ and $D(s)=\operatorname{atanh}(s)$. Both vanish at zero and $D'>0$. The derivative ratio

\[
\frac{N'(s)}{D'(s)}
=c\frac{1-s^2}{1-cs^2}
\tag{18}
\]

is strictly decreasing for $0<s<1$ when $0<c<1$. The ratio $N(s)/D(s)$ is its weighted average over $[0,s]$, with positive weight $D'$. It strictly exceeds the endpoint value (18), so

\[
\left(\frac ND\right)'=\frac{D'}D
\left(\frac{N'}{D'}-\frac ND\right)<0.
\]

Thus $f_c$ is strictly concave and strictly increasing on $[0,\ell]$, with continuous one-sided derivative values

\[
f_c'(0)=c,\qquad f_c'(\ell)=0.
\tag{19}
\]

For an arbitrary auxiliary variable $U-X-Y$ with uniform scalar input, let $s_U=\mathbb E[X\mid U]$. Then

\[
I(Y;U)=\mathbb E f_c(\phi(s_U))
\le f_c\!\left(\mathbb E\phi(s_U)\right)
=f_c(I(X;U)).
\tag{20}
\]

For a nonzero rate $r$, equality holds only when $|s_U|=\phi^{-1}(r)$ almost surely, by strict concavity. Conversely, two equiprobable posteriors with biases $\pm\phi^{-1}(r)$ have the required uniform barycenter and attain equality with exactly input rate $r$. They define a valid stochastic encoder by Bayes' rule. At $r=0$ a constant encoder suffices.

This proves the global scalar value, exact two-state achievability, and the equality information needed later. It does not require a uniform input after conditioning on some other variable.

## 3. Exact product converse and four-state achievability

Consider an arbitrary encoder $T-X-Y$ for the independent two-bit source, and put

\[
r_1=I(X_1;T),\qquad
r_2=I(X_2;T\mid X_1),\qquad J=I(X;T)=r_1+r_2.
\]

The output coordinates are independent before conditioning on $T$. The Markov chains

\[
(T,Y_1)-X_2-Y_2,\qquad
X_2-(T,X_1)-(T,Y_1)
\]

hold under the independent component channels. Thus

\[
\begin{aligned}
I(Y;T)
&=I(Y_1;T)+I(Y_2;T\mid Y_1)\\
&=I(Y_1;T)+I(Y_2;T,Y_1)\\
&\le f_a(r_1)+f_b(I(X_2;T,Y_1))\\
&\le f_a(r_1)+f_b(I(X_2;T,X_1))\\
&=f_a(r_1)+f_b(r_2).
\end{aligned}
\tag{21}
\]

The first inequality applies the scalar theorem to the auxiliary variable $(T,Y_1)$ as a whole: the unconditional source $X_2$ remains uniform. It does not condition a scalar uniform-source theorem on $Y_1$ or $T$. The second uses data processing and monotonicity of $f_b$; the last uses $X_1\perp X_2$. This establishes the upper bound in (2) for all encoders, regardless of their alphabet, posterior locality, or label weights.

For any feasible pair $(r_1,r_2)$, take independent scalar optimal encoders $T_j$ for each $X_j$, and let $T=(T_1,T_2)$. This has at most four labels and gives

\[
I(X;T)=r_1+r_2,\qquad I(Y;T)=f_a(r_1)+f_b(r_2).
\tag{22}
\]

The allocation maximum is attained on its compact domain. Equations (21)–(22) prove (2), including exact budgets. The same integral form of the scalar inequalities also bounds more general auxiliary variables.

For $R<2\ell$, the allocation uses the entire budget: increasing any unsaturated component strictly increases its value. The resulting value is strictly increasing in $R$ on $[0,2\ell]$.

## 4. Exact activation, fixed mismatch, and minimum cardinality

For $0<R<\ell$, write the weaker rate as $t$ and define

\[
H_R(t)=f_a(R-t)+f_b(t),\qquad 0\le t\le R.
\]

It is strictly concave. Its endpoint derivatives satisfy

\[
H_R'(0)=b-f_a'(R),\qquad
H_R'(R)=f_b'(R)-a<0.
\tag{23}
\]

The second inequality follows from $f_b'(R)<b\le a$. Hence the unique maximizer is zero if and only if $b\le f_a'(R)$; otherwise it is interior and solves

\[
f_b'(t)=f_a'(R-t).
\tag{24}
\]

This proves (3)–(4). When $0<b<a$ is fixed, (19) and strict decrease give a unique $R_0\in(0,\ell)$ with $f_a'(R_0)=b$. An explicit implicit specification is

\[
R_0=\phi(s_0),\qquad
\sqrt a\,\operatorname{atanh}(\sqrt a\,s_0)
=b\,\operatorname{atanh}(s_0),\qquad s_0\in(0,1).
\tag{25}
\]

This proves the fixed-channel boundary independently of all scaled-mismatch asymptotics. If $b=0$, the second output is independent noise and $F_m(R;a,0)=f_a(R)$ for $m\ge2$ and $0\le R\le\ell$.

We next prove the strict cardinality statement, including at the delicate scaled threshold. Suppose both optimal allocation rates are positive, and an encoder attains $F_\infty$ at $0<R<\ell$. Define

\[
u_2=I(X_2;T,Y_1).
\]

Independence and the chain rule give the exact identity

\[
J-(r_1+u_2)=I(X_2;X_1\mid T,Y_1)\ge0.
\tag{26}
\]

For example, expand $I(X_2;T,X_1,Y_1)$ in the two possible orders; $Y_1$ is independent of $(X_2,T)$ given $X_1$. Because $F_\infty$ is strictly increasing, equality throughout the global bound forces $r_1+u_2=J=R$. In particular the right side of (26) vanishes.

For each positive-probability $T=t$, view its input posterior $q_t$ as a $2\times2$ table. Conditioning further on $Y_1=y$ multiplies each row by a strictly positive BSC probability and then normalizes. Zero conditional mutual information in (26) says the resulting table has rank one. Positive row scaling preserves rank, so $q_t$ itself has rank one:

\[
X_1\perp X_2\mid T.
\tag{27}
\]

Consequently $u_2=I(X_2;T)$, and equality in the two scalar bounds forces fixed nonzero bias magnitudes $s_1,s_2$ for every posterior. Each posterior therefore has density, relative to uniform input,

\[
q_t(x)/p(x)=(1+s_1\sigma_1(t)x_1)(1+s_2\sigma_2(t)x_2),
\qquad \sigma_j(t)\in\{-1,1\}.
\tag{28}
\]

Both magnitudes are positive because both allocation rates are positive. The uniform independent input barycenter requires

\[
\mathbb E\sigma_1=\mathbb E\sigma_2=\mathbb E\sigma_1\sigma_2=0.
\]

The four sign pairs must then each have total weight $1/4$. In particular at least four labels are necessary. Four suffice by (22).

For a fixed finite label bound, the stochastic encoder matrices form a compact set; the information constraint is closed and mutual information is continuous. Thus a maximum exists. A maximum over two or three labels cannot equal the unrestricted value just characterized. This proves (5); it is an exact finite-rate assertion, not a deduction from a non-strict asymptotic coefficient.

## 5. Uniform expansion and the two-/four-state comparison

Set $z=s^2$. Near zero,

\[
\phi(\sqrt z)=\frac z2+\frac{z^2}{12}+\frac{z^3}{30}+O(z^4).
\]

The analytic inverse function theorem gives

\[
z(r)=2r-\frac23r^2-\frac4{45}r^3+O(r^4).
\]

Substituting into $f_c(r)=\phi(\sqrt{c\,z(r)})$ yields

\[
f_c(r)=cr-\frac{c(1-c)}3r^2
-\frac{2c(1-c)(1+6c)}{45}r^3+O(r^4).
\tag{29}
\]

This expansion, and its differentiated forms, are uniform for $c$ in any compact subinterval of $(0,1)$: the map $\phi(\sqrt z)$ and its inverse are analytic near zero, independently of $c$, and their compositions are jointly analytic in $(c,r)$ there.

Fix $\Theta<\infty$ and take $R$ small enough that $a-\theta R\in[a/2,a]$ for every $0\le\theta\le\Theta$. With $t=r_2/R\in[0,1]$, (29) uniformly gives

\[
f_a((1-t)R)+f_{a-\theta R}(tR)
=aR-R^2Q_\theta(t)+O_\Theta(R^3),
\tag{30}
\]

\[
Q_\theta(t)=\frac K3[(1-t)^2+t^2]+\theta t.
\]

The uniform remainder is crucial: maximizing (30) over all allocations is legitimate and gives an error of the same order. The strictly convex quadratic has minimizer

\[
t_\theta=\left(\frac12-\frac{3\theta}{4K}\right)_+.
\tag{31}
\]

Its minimum is precisely (9), proving (8) uniformly even across the transition. For fixed $\theta<\theta_*$, differentiating the uniform expansion in the interior gives

\[
r_2^*(R)=t_\theta R+O(R^2).
\tag{32}
\]

The two-state expansion needs no new compactness argument. The weaker second BSC is a degradation of a strength-$a$ BSC, by an additional BSC of correlation $\sqrt{b/a}$. Thus, for every $0<b\le a$,

\[
f_a(R)\le F_2(R;a,b)\le F_2(R;a,a),\qquad 0\le R\le\ell.
\tag{33}
\]

The left side encodes only $X_1$. By the accepted N1 theorem,

\[
F_2(R;a,a)=aR-\frac K3R^2+o(R^2).
\]

The left side has the same second-order expansion by (29). The two bounding functions in (33) do not depend on $\theta$, so the resulting $o(R^2)$ in (7) is uniform on compact $\theta$ intervals (indeed wherever $0\le b\le a$). Equations (8) and (7) yield (10).

This proof of the main two-/four-state result controls all encoders through exact inequalities, rather than assuming a common local posterior scaling.

## 6. Supplement: the varying-channel moment problem and three states

This section records a short extension of the accepted N1 coercivity argument, without optimizing the full three-point geometry.

Let $\mathcal P_m$ be laws $\nu$ of $U=(U_1,U_2)\in\mathbb R^2$ with at most $m$ support points, mean zero, and $\mathbb E\|U\|^2=2$. Define

\[
\Psi(\nu)=\frac12(\mathbb EU_1U_2)^2+
\frac1{12}\mathbb E(U_1^4+U_2^4).
\]

Then, for each fixed $\theta\ge0$ and $m\ge2$, the coefficient in (11) is

\[
C_{m,\theta}=
\min_{\nu\in\mathcal P_m}
\left\{K\Psi(\nu)+\frac\theta2\mathbb EU_2^2\right\}.
\tag{34}
\]

### 6.1 Why (34) is a global coefficient

Use posterior coordinates

\[
q/p=1+\alpha x_1+\beta x_2+\gamma x_1x_2.
\]

Write $A(q)=D(q\Vert p)$, $B_{a,b}(q)=D(qW_{a,b}\Vert p)$, and

\[
L_R(q)=aA(q)-B_{a,a-\theta R}(q),\qquad
L_0(q)=aA(q)-B_{a,a}(q).
\]

N1 supplies two proved inputs:

\[
L_0(q)\ge c_0[(\alpha^2+\beta^2)^2+\gamma^2]
\quad\text{on the whole posterior simplex},\quad c_0>0,
\tag{35}
\]

and, at $\alpha=\sqrt R\,u+o(\sqrt R)$, $\beta=\sqrt R\,z+o(\sqrt R)$, $\gamma=Rv+o(R)$,

\[
\frac{L_0(q)}{R^2}\longrightarrow
K\left[\frac12(v-uz)^2+\frac{u^4+z^4}{12}\right].
\tag{36}
\]

Channel degradation gives $L_R\ge L_0$ pointwise. A near-optimal encoder has total deficit

\[
aR-I(Y;T)=a(R-J)+\sum_iw_iL_R(q_i)=O(R^2),
\tag{37}
\]

since encoding the stronger bit provides such an upper bound on the deficit. All terms on the right are nonnegative. Therefore $J/R\to1$ and (35) implies the same bounds as in N1:

\[
\sum_iw_i[(\alpha_i^2+\beta_i^2)^2+\gamma_i^2]=O(R^2).
\tag{38}
\]

For fixed $m$, extract $w_i\to\pi_i$. If $\pi_i=0$, the following quantities all tend to zero:

\[
\frac{w_i(\alpha_i^2+\beta_i^2)}R,\quad
\frac{w_iA(q_i)}R,\quad
\frac{w_i(\alpha_i,\beta_i)}{\sqrt R},\quad
\frac{w_i\gamma_i}R.
\tag{39}
\]

Indeed the first is at most $\sqrt{w_i}\sqrt{w_i(\alpha_i^2+\beta_i^2)^2/R^2}$, the second uses $A\le\alpha_i^2+\beta_i^2+\gamma_i^2$ and $w_i\gamma_i^2/R=O(R)$, and the two barycenters follow by Cauchy–Schwarz. Vanishing labels may retain nonzero deficit of order $R^2$, but that deficit is nonnegative and can be dropped.

For $\pi_i>0$, the normalized coordinates $(\alpha_i,\beta_i)/\sqrt R$ and $\gamma_i/R$ are bounded. Extract limits $(u_i,z_i),v_i$. Their constraints are

\[
\sum_i\pi_i(u_i,z_i)=0,\quad \sum_i\pi_i v_i=0,\quad
\sum_i\pi_i(u_i^2+z_i^2)=2.
\tag{40}
\]

The only new local calculation is the change of channel. Its output density is

\[
1+\sqrt a\,\alpha y_1+\sqrt b\,\beta y_2+\sqrt{ab}\,\gamma y_1y_2.
\]

The entropy Taylor expansion, differentiated in $b$ on a compact neighborhood of $a$, gives

\[
\partial_b B_{a,b}(q)
=\frac12\beta^2+\frac a2\gamma^2-a\alpha\beta\gamma
+O(\|(\alpha,\beta,\gamma)\|^4).
\tag{41}
\]

The remainder is uniform there by joint analyticity; the output probabilities stay positive. On the retained-label scaling this is $\beta^2/2+O(R^2)$. Integrating over $b\in[a-\theta R,a]$ therefore yields

\[
B_{a,a}(q_i)-B_{a,a-\theta R}(q_i)
=\frac{\theta R}{2}\beta_i^2+O(R^3).
\tag{42}
\]

Combining (36), (40), and (42), the limiting cost is

\[
K\sum_i\pi_i\left[\frac12(v_i-u_iz_i)^2+
\frac{u_i^4+z_i^4}{12}\right]+\frac\theta2\sum_i\pi_i z_i^2.
\]

Minimizing over the shared constraint $\sum_i\pi_i v_i=0$ gives
$v_i=u_iz_i-\sum_j\pi_j u_jz_j$, and hence the expression in (34). Dropping the nonnegative unused-budget and disappearing-label terms proves the global lower bound for the coefficient. The extraction applies to arbitrary sequences of $o(R^2)$-near-optimal encoders, including nonlocal rare posteriors.

Conversely, for any finite feasible law in (34), use the N1 exact-barycenter family

\[
q_i(t)/p=1+t(u_i x_1+z_i x_2)
+t^2\left(u_iz_i-\sum_jw_j u_jz_j\right)x_1x_2.
\tag{43}
\]

It is positive for sufficiently small $|t|$. Its input rate is an even analytic function $J(t)=t^2+O(t^4)$, independent of the output channel. Invert in $t^2$ to achieve $J=R$ for every small $R$. Equations (36), (42), and (43) give the desired coefficient for the actual channel $b_R$.

The minimum in (34) exists: a bounded objective controls fourth moments because $\theta\ge0$ and $K>0$. This gives tightness and uniform integrability of first and second moments. The support-at-most-$m$ class is weakly closed, the first/second-moment constraints and covariance pass to the limit, and the fourth-moment term is lower semicontinuous. This is exactly the compactness mechanism already established in N1; fourth-moment uniform integrability is not assumed. Thus the converse and construction prove (11)–(34).

### 6.2 Constants and strict three-state separation

Let $x=\mathbb EU_1^2$, $y=\mathbb EU_2^2$, and $M=\mathbb EU_1U_2$, so $x+y=2$. Jensen gives

\[
K\Psi+\frac\theta2y
\ge\frac K2M^2+\frac K{12}(x^2+y^2)+\frac\theta2y.
\tag{44}
\]

The minimum over $x,y\ge0$, $x+y=2$, $M=0$ is $C_\theta$ in (9); its minimizing $y$ is

\[
y_\theta=\left(1-\frac{3\theta}{2K}\right)_+.
\]

For $\theta<\theta_*$ both $x=2-y_\theta$ and $y=y_\theta$ are positive. Equality in (44) forces $U_1^2=x$, $U_2^2=y$ almost surely and $M=0$. Zero coordinate means then uniquely force the uniform law on the four points $(\pm\sqrt x,\pm\sqrt y)$. Hence $C_{m,\theta}=C_\theta$ for $m\ge4$, while existence of the three-point minimum implies $C_{3,\theta}>C_\theta$.

For a centered two-point law, its covariance has rank one, so $M^2=xy$. Its fourth moments are $\kappa(x^2+y^2)$ with $\kappa\ge1$. Therefore

\[
K\Psi+\frac\theta2y
\ge\frac K3+\frac K3xy+\frac\theta2y\ge\frac K3.
\tag{45}
\]

Equality is attained by equal masses at $(\pm\sqrt2,0)$, confirming $C_{2,\theta}=K/3$. When $\theta\ge\theta_*$ this same law attains the unrestricted minimum, so all fixed $m\ge2$ have coefficient $K/3$.

A useful three-state feasible family has weights $1/2,1/4,1/4$ and posterior densities

\[
1+s x_1,\qquad
(1-sx_1)(1+t x_2),\qquad
(1-sx_1)(1-t x_2).
\tag{46}
\]

It is positive for $|s|,|t|<1$, with exact uniform barycenter. Put $r_1=\phi(s)$ and $r_2=\phi(t)/2$. The exact rate and value are

\[
J=r_1+r_2,\qquad
I(Y;T)=f_a(r_1)+\frac12 f_b(2r_2).
\tag{47}
\]

At $r_2=uR$, its second-order loss is

\[
\frac K3[(1-u)^2+2u^2]+\theta u.
\]

For $\theta<\theta_*$ the minimizing fraction is $u=(\theta_*-\theta)/(2K)$, and the minimum is $K/3-(\theta_*-\theta)^2/(4K)$. This proves (12), without asserting that (46) is an optimal three-state family.

## 7. The exact boundary and its higher-order activation

From (29), put

\[
A=\frac K3,\qquad B=\frac{2K(1+6a)}{45}.
\]

Then

\[
f_a'(R)=a-2AR-3BR^2+O(R^3).
\tag{48}
\]

For $b_R=a-\theta R$,

\[
b_R-f_a'(R)=(\theta_*-\theta)R+3BR^2+O(R^3).
\tag{49}
\]

For fixed $\theta>\theta_*$ this is negative at all sufficiently small positive $R$. The exact activation criterion (3), rather than an extrapolation of a limiting coefficient, gives (13).

At $\theta=\theta_*$, define $\delta_R=b_R-f_a'(R)=3BR^2+O(R^3)>0$. The weaker bit is active. Expand the allocation objective at weaker rate $t=0$:

\[
H_R(t)-f_a(R)
=\delta_Rt-(2A+O(R))t^2+O(t^3),
\tag{50}
\]

with uniformly bounded derivatives for $0\le t\le R$. Strict concavity, or the mean value theorem applied to $H_R'$ with curvature bounded away from zero, first gives $t^*=O(R^2)$. Substituting this scale in the derivative expansion gives

\[
t^*=\frac{\delta_R}{4A}+O(R^3)
=\frac{1+6a}{10}R^2+O(R^3).
\]

Substitution back into (50) yields

\[
H_R(t^*)-f_a(R)
=\frac{\delta_R^2}{8A}+O(R^5)
=\frac{K(1+6a)^2}{150}R^4+O(R^5).
\tag{51}
\]

This proves (14)–(15). The exact finite-rate threshold in the scaled variable is

\[
\theta_c(R)=\frac{a-f_a'(R)}R
=\theta_*+\frac{2K(1+6a)}{15}R+O(R^2).
\tag{52}
\]

Thus $\theta=\theta_*$ lies on the active side for small positive $R$; $\theta=\theta_c(R)$ itself is inactive, with the unique boundary allocation $t=0$. This resolves the apparent conflict between equal second-order coefficients and strictly positive finite-rate benefit.

Since two and three labels cannot achieve the active unrestricted optimum, (5) gives strict positivity in (16). The strong-bit construction gives $F_{m,\theta_*}\ge f_a$, which gives its upper bound. No higher-order expansion for the optimal two- or three-state value has been proved here.

## 8. Interpretation, attribution, and next question

There are three distinct statements:

1. A fixed positive gap $a-b$ leaves only one active bit below the exact threshold $R_0(a,b)$; two labels are exactly sufficient.
2. A gap of size $\theta R$ with $\theta<2a(1-a)/3$ preserves strict second-order two-/three-/four-state separation.
3. At equality of this scaled threshold, the second-order separation disappears but four states are still strictly necessary at each sufficiently small positive rate. The gain over the strong-bit construction is of order $R^4$; the true restricted-cardinality gain has only a strict-positive $O(R^4)$ bound here.

These statements concern representation alphabets under an information budget, not physical neurons, an algorithmic split operation, or runtime costs.

The scalar curve is classical: see Agmon's author manuscript, Appendix E, which attributes it to Mrs. Gerber's lemma and earlier binary-channel work. [Agmon, arXiv:2306.09790v2, Appendix E](https://arxiv.org/html/2306.09790v2#A5). Polyanskiy–Wu's author book manuscript explicitly treats the scalar BSC curve and i.i.d. whole-curve tensorization; its stated i.i.d. exercise is not itself a theorem for unequal component strengths. [Author book manuscript, Definition 16.5, Example 16.1, Exercise III.32](https://people.lids.mit.edu/yp/homepage/data/itbook-export.pdf). Section 3 supplies the short nonidentical-component proof needed here. The precise access scope and original-source limitations are in [SOURCES_ZH.md](SOURCES_ZH.md).

The main result is appropriately classified as an applicability and boundary corollary of N1 plus these classical tools. Neither the scalar solution nor tensorization is presented as a new discovery, and external originality is not certified.

One narrow follow-up remains scientifically useful: at the critical joint limit $\theta=\theta_*$, determine the first nonzero asymptotic order of $F_{4,\theta_*}-F_{2,\theta_*}$. In particular, can a two-state encoder absorb part or all of the order-$R^4$ gain over the strong-bit-only construction, while still remaining strictly below four states? This requires higher-order control of the optimal binary encoder, not another optimization of the unrestricted allocation. It is left to the coordinator to decide whether to pursue it.
