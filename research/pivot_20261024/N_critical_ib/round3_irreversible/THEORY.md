# Keeping an old random label: a global cost of irreversible refinement

P09-N3-IRREVERSIBLE-REFINEMENT · 2026-10-25 · all information quantities in nats.

The accepted N1/N2 results allow the encoder to be redesigned. This note changes the operation: a specified old random label must remain exactly recoverable from the new stored label. The cost below concerns this additional restriction and its total finite alphabet. It is not a claim about physical neurons, runtime, or the novelty of successive refinement.

## 1. Exact problem and main result

Let $X=(X_1,X_2)$ be uniform on $\{-1,1\}^2$. Independently pass the coordinates through BSCs of correlation $\sqrt a$, where $0<a<1$, obtaining $Y$. Write

\[
K=a(1-a),\quad \ell=\log2,\quad
\phi(s)=\frac{1+s}{2}\log(1+s)+\frac{1-s}{2}\log(1-s),
\quad f_a(r)=\phi(\sqrt a\,\phi^{-1}(r)).
\tag{1}
\]

The inverse takes values in $[0,1]$. For each $0<R<2\ell$, fix the old joint law by

\[
s_0(R)=\phi^{-1}(R/4),\qquad
P(Z=z\mid X=x)=\frac{1+zs_0(R)x_1}{2},
\quad z\in\{-1,1\}.
\tag{2}
\]

Thus $P(Z=z)=1/2$, $I(X;Z)=R/4$, and the posterior density in old group $z$ is $1+zs_0x_1$.

Choose a new finite representation $T$ with

\[
Y-X-T,\qquad I(X;T)\le R,\qquad |\mathcal T|\le m,
\tag{3}
\]

and a **deterministic** map $g:\mathcal T\to\{-1,1\}$ such that the joint law of $(X,g(T))$ is exactly (2). Define

\[
G_m(R)=\sup I(Y;T)
\tag{4}
\]

over these choices. All stored labels, including the information needed to recover $Z$, count in $m$. Equivalently, one may sample the fixed old $Z$ first and then use any refinement kernel $P(T\mid X,Z)$ supported on $g(T)=Z$. The refinement can read all of $X$ again.

The unrestricted, freely redesigned value is already known from the scalar/product result in N2:

\[
F_\infty(R)=2f_a(R/2)
=aR-\frac K6R^2+O(R^3).
\tag{5}
\]

**Theorem.**

1. For every $0<R<2\ell$, eight labels attain (5) while preserving (2). Any representation attaining (5) under deterministic recovery of $Z$ has at least eight positive-probability labels. Hence
   \[
   G_m(R)=F_\infty(R)\quad(m\ge8),\qquad
   G_m(R)<F_\infty(R)\quad(2\le m\le7).
   \tag{6}
   \]
2. For each fixed integer $m\ge3$, there exists a dimensionless constant $c_m^{\rm ret}$, independent of $a$, with
   \[
   G_m(R)=aR-Kc_m^{\rm ret}R^2+o(R^2).
   \tag{7}
   \]
   The constant is the attained grouped moment minimum in (12) below. It includes separate transverse-barycenter penalties in the two old groups.
3. The constants are nonincreasing in $m$, equal $1/6$ for $m\ge8$, and obey the explicit bounds
   \[
   \frac16+\frac1{24576}
   \le c_7^{\rm ret}\le c_m^{\rm ret}\le c_4^{\rm ret}
   \le\frac5{24},\qquad 4\le m\le7.
   \tag{8}
   \]
   Consequently, in particular for both $m=4$ and $m=7$,
   \[
   \boxed{\quad
   \frac K{24576}
   \le\lim_{R\downarrow0}\frac{F_\infty(R)-G_m(R)}{R^2}
   =K\left(c_m^{\rm ret}-\frac16\right)
   \le\frac K{24}.
   \quad}
   \tag{9}
   \]
   The irreversible-refinement loss is therefore genuinely of order $R^2$.
4. With only two labels, no nontrivial refinement is possible:
   \[
   G_2(R)=f_a(R/4).
   \tag{10}
   \]
   This is why the slope-$a$ expansion (7) starts at $m=3$. One label cannot recover the two positive-probability old labels.

The lower constant $1/24576$ is a deliberately conservative analytic certificate, not an optimized constant. Neither $c_4^{\rm ret}$ nor $c_7^{\rm ret}$ is evaluated exactly.

## 2. Posterior groups and the limiting moment problem

Let $w_i=P(T=i)$, $z_i=g(i)$, and write each input posterior relative to uniform $p$ as

\[
q_i/p=1+\alpha_i x_1+\beta_i x_2+\gamma_i x_1x_2.
\]

Discard zero-weight labels. The exact old-joint constraint is equivalent to

\[
\sum_{i:z_i=z}w_i=\frac12,\quad
\sum_{i:z_i=z}w_i\alpha_i=\frac{zs_0(R)}2,\quad
\sum_{i:z_i=z}w_i\beta_i=
\sum_{i:z_i=z}w_i\gamma_i=0.
\tag{11}
\]

These are constraints on each old group, not just their sum. Conversely, any valid posterior family satisfying (11) defines a permissible refinement. Explicitly, for $z_i=z$,

\[
P(T=i\mid X=x,Z=z)
=\frac{2w_i\,q_i(x)/p(x)}{1+zs_0(R)x_1},
\]

and it is zero in the other group. The denominator is positive, and (11) makes the conditional probabilities sum to one. This constructs the refinement after the actual old draw $Z$ and preserves its joint law exactly.

For the limiting problem, put $\mu=1/\sqrt2$. Let $\mathcal V_m$ consist of pairs of probability laws $(\nu_+,\nu_-)$ on $U=(u,v)\in\mathbb R^2$ with

\[
|\operatorname{supp}\nu_+|+|\operatorname{supp}\nu_-|\le m,\qquad
\mathbb E_z u=z\mu,\quad \mathbb E_z v=0,\qquad
\frac12\sum_{z=\pm1}\mathbb E_z(u^2+v^2)=2.
\]

Here $\mathbb E_z$ denotes expectation under $\nu_z$, and $\mathbb E$ without a subscript averages the two groups with weights $1/2$. Identical points in different groups count as different stored labels.

Define $M_z=\mathbb E_z(uv)$ and

\[
\begin{aligned}
c_m^{\rm ret}
&=\min_{(\nu_+,\nu_-)\in\mathcal V_m}\mathcal Q(\nu_+,\nu_-),\\
\mathcal Q
&=\frac12\sum_{z=\pm1}
\left\{\frac12M_z^2+\frac1{12}\mathbb E_z(u^4+v^4)\right\}\\
&=\frac14(M_+^2+M_-^2)
+\frac1{24}\sum_{z=\pm1}\mathbb E_z(u^4+v^4).
\end{aligned}
\tag{12}
\]

The means $z\mu$ follow from the actual old law, since
$s_0(R)/\sqrt R\to1/\sqrt2$. The energy normalization in $\mathcal V_m$ concerns the total information $I(X;T)$, not only its increment beyond $I(X;Z)$.

For given group coordinates, write the normalized transverse correction as $h$. Its fourth-order contribution is

\[
\mathbb E_z\left[\frac12(h-uv)^2+\frac{u^4+v^4}{12}\right],
\qquad \mathbb E_z h=0.
\]

The constrained minimum is attained at

\[
h=uv-M_z.
\tag{13}
\]

It leaves the group penalty $M_z^2/2$. Replacing the two penalties by only the square of the overall covariance, or setting $h=uv$ independently on each posterior, would discard real constraints in (11).

## 3. Exact eight-label attainment and necessity

Let

\[
s=\phi^{-1}(R/2),\qquad c=s_0/s.
\]

For $0<R<2\ell$ one has $0<s_0<s<1$, hence $0<c<1$. Use labels $(z,\sigma,\tau)\in\{-1,1\}^3$ and set

\[
w_{z\sigma\tau}=\frac{1+zc\sigma}{8},\qquad
\frac{q_{z\sigma\tau}(x)}{p(x)}
=(1+s\sigma x_1)(1+s\tau x_2),
\qquad g(z,\sigma,\tau)=z.
\tag{14}
\]

All eight weights and posterior probabilities are positive. Each old group has total mass $1/2$. Its conditional corner weights are

\[
\pi_z(\sigma,\tau)=\frac{1+zc\sigma}{4},
\]

so $\mathbb E_z\sigma=zc$, $\mathbb E_z\tau=0$, and
$\mathbb E_z\sigma\tau=0$. Its posterior barycenter is exactly
$1+zs_0x_1$, verifying (11) and the old joint law.

Every posterior in (14) has

\[
D(q_{z\sigma\tau}\Vert p)=2\phi(s)=R,\qquad
D(q_{z\sigma\tau}W\Vert p)=2\phi(\sqrt a\,s).
\]

Averaging gives exact budget $R$ and value (5), proving eight-label attainment.

For necessity, use the equality characterization of the accepted scalar/product theorem: with both component rates positive, a free optimum at total rate $R$ has only product posteriors with fixed bias magnitudes. In the equal-strength case, strict concavity of $f_a$ makes the unique allocation $(R/2,R/2)$, hence these magnitudes are both $s$ above. This equality argument applies for all $0<R<2\ell$, since both component rates lie strictly inside $(0,\ell)$. Thus every positive-weight posterior of any free-optimal $T$ is one of the four corners in (14).

Within old group $z$, its aggregate corner weights must satisfy

\[
\sum_{\sigma,\tau}\pi_z(\sigma,\tau)=1,\quad
\mathbb E_z\sigma=zc,\quad
\mathbb E_z\tau=\mathbb E_z\sigma\tau=0.
\]

The inverse Walsh transform uniquely gives $\pi_z=(1+zc\sigma)/4$. All four corners have positive conditional mass in each group. Deterministic $g$ forbids one stored label from belonging to both groups; therefore at least eight labels are necessary. Splitting or repeating identical posteriors does not reduce that count.

For fixed finite $m$, stochastic encoder matrices form a compact set. There are only finitely many possible maps $g$ after padding to $m$ labels. The old-joint and information constraints are closed and mutual information is continuous. Thus a maximum exists, so impossibility of equality gives the strict inequality in (6), rather than merely failure of one construction to attain it.

For comparison, if deterministic recovery were replaced by a random degradation, the free four-label corner variable $V=(\sigma,\tau)$ would suffice: the kernel

\[
P(Z=z\mid V=(\sigma,\tau))=\frac{1+zc\sigma}{2}
\tag{15}
\]

produces the exact old joint law. Storing $(V,Z)$ turns this into deterministic recovery without increasing either mutual information, but has eight labels. This familiar label-concatenation operation explains why charging all labels matters; it does not resolve the finite-label quantitative loss by itself.

## 4. Existence of the grouped minimum and simple feasible bounds

The class $\mathcal V_m$ is nonempty for $m\ge3$. One example has $\nu_+$ concentrated at $(\mu,0)$ and $\nu_-$ equally supported at $(-\mu,\pm\sqrt3)$. It has the required means and energy, zero $M_z$, and objective $19/48$.

A bounded sequence of objectives in (12) bounds the overall fourth moment. Regard each pair as a joint law on $\{-1,1\}\times\mathbb R^2$, with each group having mass $1/2$. Tightness gives a weakly convergent subsequence. First and second moments are uniformly integrable, so the group means, energy, and each $M_z$ pass to the limit. A support-at-most-$m$ restriction on this product space is weakly closed: $m+1$ distinct limit support points would have disjoint open neighborhoods of positive mass, forcing the same for sufficiently late measures. The fourth-moment term is lower semicontinuous, while the covariance penalties are continuous under the stated moment convergence. Therefore the minimum is attained. No uniform integrability of fourth moments is assumed.

For four labels, let each $\nu_z$ give equal mass to

\[
(u,v)=(z\mu,\pm\sqrt{3/2}).
\tag{16}
\]

Then $M_z=0$, total energy is $1/2+3/2=2$, and

\[
\mathcal Q=\frac{(1/2)^2+(3/2)^2}{12}=\frac5{24}.
\tag{17}
\]

This bound also has a particularly simple exact encoder: let $T=(Z,V_2)$, where $V_2$ is an independent scalar BSC representation of $X_2$ at rate $3R/4$. It exists for all sufficiently small $R$ and satisfies

\[
I(X;T)=R,\qquad
I(Y;T)=f_a(R/4)+f_a(3R/4)
=aR-\frac{5K}{24}R^2+O(R^3).
\tag{18}
\]

The old first-bit encoder is unchanged. Equation (18) is a feasible upper bound on the loss coefficient, not a claim that this product refinement is optimal among all four-label refinements.

Similarly, three labels can achieve $J=R$: leave one old group unsplit, and split the other using second-bit posteriors of biases $\pm t$, with $\phi(t)=3R/2$. Their exact value is $f_a(R/4)+\frac12f_a(3R/2)$, whose loss coefficient is $19K/48$. This establishes an $O(R^2)$ deficit for all $m\ge3$ before the global converse.

## 5. Global converse, including disappearing labels

We use the following accepted N1 facts about the true equal-strength channel, expanded relative to the original uniform input $p$:

\[
A(q)=D(q\Vert p),\quad
L(q)=aA(q)-D(qW\Vert p)\ge0,
\]

\[
A(q)\le\alpha^2+\beta^2+\gamma^2,\qquad
L(q)\ge\kappa[(\alpha^2+\beta^2)^2+\gamma^2]
\quad\text{on the whole posterior simplex},\quad\kappa>0,
\tag{19}
\]

and, for bounded normalized coordinates,

\[
\frac{L(\sqrt R\,u,\sqrt R\,v,Rh)}{R^2}
\longrightarrow K\left[\frac12(h-uv)^2+\frac{u^4+v^4}{12}\right].
\tag{20}
\]

These are consequences of the actual KL expansion and global strict contraction proved in N1, not an assumption about an arbitrary quartic polynomial. We do not expand around the biased group posterior and then incorrectly apply a uniform-source theorem there.

Fix $m\ge3$. For any refinement with $J=I(X;T)\le R$,

\[
aR-I(Y;T)=a(R-J)+\sum_iw_iL(q_i).
\tag{21}
\]

Both terms are nonnegative. Along any sequence of $o(R^2)$-near-optimal refinements, Section 4 supplies a feasible $O(R^2)$ upper bound on this deficit. Hence

\[
J=R-O(R^2),\qquad
\sum_iw_i[(\alpha_i^2+\beta_i^2)^2+\gamma_i^2]=O(R^2).
\tag{22}
\]

Pad to $m$ labels and pass to a subsequence on which the map $g$ is fixed and all $w_i\to\pi_i$. Zero-weight padded labels may be assigned posterior $p$.

If $\pi_i=0$, (22) and Cauchy–Schwarz give

\[
\frac{w_i(\alpha_i^2+\beta_i^2)}R\to0,\qquad
\frac{w_i\gamma_i^2}{R}\to0,\qquad
\frac{w_iA(q_i)}R\to0,
\tag{23}
\]

\[
\frac{w_i(\alpha_i,\beta_i)}{\sqrt R}\to0,\qquad
\frac{w_i\gamma_i}{R}\to0.
\tag{24}
\]

For instance the first bound in (23) is at most
$\sqrt{w_i}\sqrt{w_i(\alpha_i^2+\beta_i^2)^2/R^2}$, and the last bound in (24) is at most
$\sqrt{w_i}\sqrt{w_i\gamma_i^2/R^2}$.
These labels cannot carry leading rate or either scaled group barycenter, including when their posteriors stay far from $p$ or approach it at intermediate scales.

For every retained label $\pi_i>0$, (22) forces
$(\alpha_i,\beta_i)=O(\sqrt R)$ and $\gamma_i=O(R)$. Extract limits

\[
(\alpha_i,\beta_i)/\sqrt R\to(u_i,v_i),\qquad
\gamma_i/R\to h_i.
\]

Since each exact group has weight $1/2$, its retained limiting weights also sum to $1/2$. Dividing (11) by the relevant powers of $R$, and using (24) and $s_0/\sqrt R\to\mu$, yields

\[
\sum_{i:z_i=z}\pi_i u_i=z\mu/2,\quad
\sum_{i:z_i=z}\pi_i v_i=0,\quad
\sum_{i:z_i=z}\pi_i h_i=0.
\tag{25}
\]

The input entropy expansion and (23), together with $J/R\to1$, yield

\[
\sum_i\pi_i(u_i^2+v_i^2)=2.
\tag{26}
\]

Thus the conditional critical laws, with conditional weights $2\pi_i$, lie in $\mathcal V_m$. Applying (20), dropping the nonnegative unused-budget cost and all nonnegative disappearing-label deficits, and minimizing separately under the two constraints in (25), gives

\[
\liminf_{R\downarrow0}\frac{aR-I(Y;T)}{R^2}
\ge K\mathcal Q(\nu_+,\nu_-)\ge Kc_m^{\rm ret}.
\tag{27}
\]

This argument does not assume smooth optimal branches, fixed weights, or locality of all labels. In particular, disappearing labels cannot erase either group-specific transverse penalty.

## 6. Achievability with both the old channel and the budget exact

Choose any finite feasible pair in $\mathcal V_m$, with joint label weights $w_i=\nu_{z_i}(i)/2$. Set

\[
\xi_i=u_i-z_i\mu,\qquad \zeta_i=v_i,\qquad
h_i=u_iv_i-M_{z_i}.
\tag{28}
\]

All three variables $\xi,\zeta,h$ have conditional mean zero in each old group. Their centered critical energy is

\[
\mathbb E(\xi^2+\zeta^2)=2-\mu^2=\frac32.
\tag{29}
\]

For a scalar $k$ near one define actual posterior coefficients by

\[
\alpha_i(R,k)=z_i s_0(R)+\sqrt R\,k\,\xi_i,\qquad
\beta_i(R,k)=\sqrt R\,k\,\zeta_i,\qquad
\gamma_i(R,k)=Rh_i.
\tag{30}
\]

Every posterior is positive for sufficiently small $R$, uniformly for $k$ near one, because there are finitely many coefficients. The group constraints (11) hold **exactly for every such $k$**. Varying $k$ changes only the within-group centered perturbations, not the specified old channel.

It remains to meet the budget exactly. Let $J(R,k)=\sum_iw_iA(q_i(R,k))$. The function

\[
m(R)=\frac{s_0(R)}{\sqrt R}
\]

has an analytic extension to a neighborhood of zero with $m(0)=\mu$. To see this, set $h(s)=\phi(\sqrt s)$; it is analytic near zero with derivative $1/2$. Its inverse $h^{-1}(R/4)=s_0(R)^2$ is analytic and equals $R/2+O(R^2)$. Taking the positive square root of its ratio to $R$ gives $m(R)$.

Write $t=\sqrt R$ in (30). Simultaneously changing the signs of $t,x_1,x_2$ leaves each entropy unchanged: the first two coefficients change sign, while the transverse coefficient does not. Thus $J$ is an even analytic function of $t$ and $J(R,k)/R$ extends analytically to $R=0$. Its limiting value, using conditional centering, is

\[
\left.\frac{J(R,k)}R\right|_{R=0}
=\frac12\mu^2+\frac{k^2}{2}\mathbb E(\xi^2+\zeta^2)
=\frac14+\frac34k^2.
\tag{31}
\]

At $(R,k)=(0,1)$ this is one and its derivative in $k$ is $3/2$. The implicit function theorem therefore gives an analytic $k(R)=1+O(R)$ satisfying

\[
J(R,k(R))=R
\tag{32}
\]

for every sufficiently small positive $R$. The exact old joint remains fixed throughout this correction, and no extra label is added.

Under (30)–(32), the normalized coordinates converge to $(u_i,v_i,h_i)$. Equations (20) and (28) give

\[
I(Y;T)=aR-K\mathcal Q(\nu_+,\nu_-)R^2+o(R^2).
\tag{33}
\]

Choosing an attained minimum in (12) and combining with (27) proves (7). This supplies a global value theorem, rather than only a formal expansion or an exactly rate-matched encoder with a perturbed old channel.

## 7. Strict and explicit second-order losses below eight labels

First observe the exact identity, valid for every feasible pair in $\mathcal V_m$:

\[
\begin{aligned}
\delta:=\mathcal Q-\frac16
&=\frac14(M_+^2+M_-^2)\\
&\quad+\frac1{12}\mathbb E\left[(u^2-1)^2+(v^2-1)^2\right]\ge0.
\end{aligned}
\tag{34}
\]

The energy constraint $\mathbb E(u^2+v^2)=2$ is essential in this identity. Equality requires $u^2=v^2=1$ almost surely and $M_+=M_-=0$. In each group the means are $(z\mu,0)$, so the unique equality law on the four corners has weights

\[
\nu_z(\sigma,\tau)=\frac{1+z\mu\sigma}{4}.
\tag{35}
\]

All four are positive. Hence equality requires four support points in each group, for a total of eight. This law also proves $c_m^{\rm ret}=1/6$ for $m\ge8$. Attainment of the minimum alone would imply strict positivity of the gap for $m\le7$. The following Gram-matrix argument gives an explicit lower bound.

For any one old group let

\[
D_z=\mathbb E_z[(u^2-1)^2+(v^2-1)^2].
\]

Since both groups have unconditional mass $1/2$, (34) implies

\[
M_z^2\le4\delta,\qquad D_z\le24\delta.
\tag{36}
\]

Put $e=\sqrt{24\delta}$ and suppose $e\le1$. Conditional Cauchy–Schwarz yields

\[
|\mathbb E_z u^2-1|,\ |\mathbb E_z v^2-1|,\ |M_z|\le e,
\]

\[
|\mathbb E_z u^2v|\le e\sqrt{1+e}\le2e,\qquad
|\mathbb E_z uv^2-z\mu|\le e\sqrt{1+e}\le2e,
\tag{37}
\]

\[
|\mathbb E_z u^2v^2-1|\le2e+e^2\le3e.
\tag{38}
\]

For (38), expand $u^2v^2-1=(u^2-1)+(v^2-1)+(u^2-1)(v^2-1)$ and use (36).

Consider the Gram matrix of the four functions $(1,u,v,uv)$ under this group. The matrix at the equality moments is

\[
H_z=
\begin{pmatrix}
1&z\mu&0&0\\
z\mu&1&0&0\\
0&0&1&z\mu\\
0&0&z\mu&1
\end{pmatrix},
\qquad \lambda_{\min}(H_z)=1-\mu>\frac14.
\tag{39}
\]

The exact first moments agree with $H_z$. Bounds (37)–(38) make the absolute row sums of the difference at most $e,4e,4e,8e$, respectively. Since the difference is symmetric, its operator norm is at most $8e$. If

\[
\delta\le\frac1{24576}=\frac1{24\cdot32^2},
\]

then $e\le1/32$ and the actual Gram matrix is positive definite:

\[
\lambda_{\min}\ge1-\mu-8e>0.
\tag{40}
\]

But a measure on at most three points gives a Gram matrix of rank at most three. Thus under this small-defect hypothesis each old group must have at least four support points. Total support at most seven makes this impossible. We may therefore use the conservative bound

\[
\mathcal Q\ge\frac16+\frac1{24576}
\quad\text{for every feasible pair with total support }\le7.
\tag{41}
\]

Together with (17), monotonicity in $m$, and (7), this proves (8)–(9). The gap is a proved $R^2$ operational loss with an explicit positive certificate; it is not inferred merely from the lack of exact finite-rate equality.

Finally, when $m=2$, both old groups must contain exactly one positive-weight label. Equations (11) then force their posteriors to be precisely the old posteriors, so $T$ is just a relabeling of $Z$ and (10) follows.

## 8. Relation to successive refinement and the scope of the result

Classical successive refinement already includes nested messages and deterministic retention of earlier message indices. Equitz–Cover's rate-distortion result is an asymptotic block-coding theorem with an existence condition on optimal test channels and a generally stochastic Markov degradation; it is not a theorem about every prespecified single-letter old channel at a fixed total alphabet. [Equitz–Cover (1991), Definitions 2–3 and Theorem 2](https://isl.stanford.edu/~cover/papers/paper94.pdf).

For IB specifically, Charvin–Catenacci Volpi–Polani explicitly define nested $T_i=(T_{i-1},S_i)$. Their equivalent stochastic-Markov formulation is converted to deterministic nesting by retaining tuples $(T_i,\ldots,T_1)$, preserving the relevant mutual informations but not the alphabet sizes. Their fixed-marginal soft-refinement problem also does not impose the total-label bound in (3). [Exact and Soft Successive Refinement of the Information Bottleneck (2023), Definition 5, Proposition 1, Section 3.1, Appendix B.1](https://uhra.herts.ac.uk/id/eprint/10690/1/entropy-25-01355.pdf).

Thus the distinction here is not that previous work forgot deterministic nesting. It is that the old joint law is fixed and every label needed to retain it is charged to a single-letter finite alphabet. The exact eight-state construction is consistent with classical tuple retention; Sections 5–7 quantify what happens when that tuple cannot be stored within the allowed label count. The old $Z$ is specified by the task, and is not assumed to be an unrestricted two-bit IB optimum at its old rate. This is not a counterexample to a theorem about jointly chosen optimal successive-refinement stages.

The literature access scope and restrictions are recorded in [SOURCES_ZH.md](SOURCES_ZH.md). No external originality is certified. N1/N2, other research lines, and the original manuscripts were not modified; no numerical computation, training, or arithmetic script was run.

The exact values of $c_4^{\rm ret}$ and $c_7^{\rm ret}$ remain open here, but are unnecessary for the strict $R^2$ loss. A more informative next question is to vary the old-rate fraction in $I(X;Z)=\alpha R$: identify the boundary between losses that extra stored labels can eliminate and losses that persist even with unlimited refinement labels. This would test the effect of the old decision itself rather than merely sharpen the conservative constant in (41). It is proposed for the coordinator's decision, not pursued in this batch.
