# Minimal label recourse and a global stability theorem

P09-N4-RETENTION-RECOURSE · 2026-10-25 · natural logarithms.

This note keeps the N3 source, channel, and prescribed old joint law, but permits the old label to be changed at a charged probability. It proves exact minimal-recourse formulas and, separately, a stability statement for all near-optimal encoders. It does not equate failure of exact equality with a second-order loss.

## 1. Model and results

Let $X=(X_1,X_2)$ be two independent uniform signs, and let $Y$ be the output of independent BSCs of common correlation $\sqrt a$, $0<a<1$. Set

\[
K=a(1-a),\quad \ell=\log2,\quad
\phi(u)=\frac{1+u}{2}\log(1+u)+\frac{1-u}{2}\log(1-u),
\quad f_a(r)=\phi(\sqrt a\,\phi^{-1}(r)).
\]

For each $0<R<2\ell$, the old target joint law $P_0$ has conditional probabilities

\[
P_0(Z=z\mid X=x)=\frac{1+zs_0x_1}{2},\qquad
s_0=\phi^{-1}(R/4).
\tag{1}
\]

The new representation satisfies $Y-X-T$, $I(X;T)\le R$, and $|\mathcal T|\le m$, and deterministically produces $Z'=g(T)\in\{-1,1\}$. Its recourse cost is

\[
d_{\rm TV}(P_{X,Z'},P_0)
=\frac12\sum_{x,z}|P(X=x,Z'=z)-P_0(X=x,Z=z)|.
\tag{2}
\]

No marginal constraint on $Z'$ is imposed. The old label is not stored in a free side channel. Define

\[
\Delta_m(R)=
\min_{\substack{|\mathcal T|\le m,\ I(X;T)\le R,\ Z'=g(T)\\
I(Y;T)=F_\infty(R)}}
d_{\rm TV}(P_{X,Z'},P_0),
\qquad F_\infty(R)=2f_a(R/2).
\tag{3}
\]

The free value and its equality characterization are accepted N2/N3 inputs.

Put

\[
s=\phi^{-1}(R/2),\qquad
c=s_0/s,\qquad d=1-c,\qquad r=s-s_0=sd.
\tag{4}
\]

Thus $0<s<1$, $0<c<1$, and, as $R\downarrow0$,

\[
s/\sqrt R\to1,\qquad c\to\mu:=1/\sqrt2.
\]

**Theorem A: exact free-optimum recourse.** For every $0<R<2\ell$,

\[
\boxed{\Delta_6(R)=\frac{s(s-s_0)}{2(1+s)},\qquad
\Delta_7(R)=\frac{s(s-s_0)}{2(1+s)^2},\qquad
\Delta_8(R)=0.}
\tag{5}
\]

For all sufficiently small positive $R$, also

\[
\boxed{\Delta_4(R)=\frac{s-s_0}{2},\qquad
\Delta_5(R)=\frac{s-s_0}{2}
-\frac{s(s-s_0)}{2(1+s)^2}.}
\tag{6}
\]

Consequently, with $\kappa=(1-1/\sqrt2)/2>0$,

\[
\Delta_4(R)\sim\Delta_5(R)\sim\kappa\sqrt R,\qquad
\Delta_6(R)\sim\Delta_7(R)\sim\kappa R.
\tag{7}
\]

These costs are independent of $a$ in the stated open interval: the relevant free-optimum posterior geometry is the same for all such $a$. The output-value loss below still depends on $a$.

Every cost in (2) is also the smallest possible probability of changing the actual old sample label, among couplings that keep the same $X$. Section 3 gives a kernel that starts with the old $(X,Z)$, produces $T$, and realizes this cost.

**Theorem B: stability for unrestricted near-optimal encoders.** Define

\[
H_m(R,\varepsilon)=
\sup_{\substack{|\mathcal T|\le m,\ I(X;T)\le R,\ Z'=g(T)\\
d_{\rm TV}(P_{X,Z'},P_0)\le\varepsilon}} I(Y;T).
\tag{8}
\]

For every fixed $m\ge3$ and every nonnegative budget function
$\varepsilon_R=o(R)$,

\[
\boxed{H_m(R,\varepsilon_R)
=aR-Kc_m^{\rm ret}R^2+o(R^2),}
\tag{9}
\]

where $c_m^{\rm ret}$ is exactly the grouped coefficient proved in N3 for zero recourse. In particular, for $4\le m\le7$,

\[
\frac K{24576}
\le\lim_{R\downarrow0}
\frac{F_\infty(R)-H_m(R,\varepsilon_R)}{R^2}
=K(c_m^{\rm ret}-1/6)
\le\frac K{24}.
\tag{10}
\]

Thus $o(R)$ changes cannot even achieve an $o(R^2)$ output gap in that alphabet range. The proof of this statement does not restrict encoders to the free-optimum four-corner family.

## 2. Exact finite-dimensional reduction

The free-optimum equality conditions for this uniform product channel force every positive-weight posterior to be one of

\[
q_{\sigma\tau}(x)/p(x)
=(1+s\sigma x_1)(1+s\tau x_2),\qquad
(\sigma,\tau)\in\{-1,1\}^2,
\tag{11}
\]

with total mass $1/4$ at each corner. The budget is exactly $R$. Multiple labels can carry the same posterior.

Merge all labels having both the same corner and the same value of $Z'$. This leaves $P(X,Z')$, $I(X;T)$, and $I(Y;T)$ unchanged: posterior KL values are identical within each merged class. Let

\[
b_{\sigma\tau}=\mathbb E[Z'\mid\text{corner }(\sigma,\tau)]\in[-1,1].
\]

A corner with $|b_{\sigma\tau}|=1$ needs one label; one with $|b_{\sigma\tau}|<1$ needs two. Therefore the smallest total number of labels for this $b$ is exactly

\[
4+\#\{(\sigma,\tau):|b_{\sigma\tau}|<1\}.
\tag{12}
\]

Conversely, every $b\in[-1,1]^4$ is realized with weights

\[
w_{\sigma\tau z}=\frac{1+zb_{\sigma\tau}}8,
\tag{13}
\]

the posteriors (11), and $g(\sigma,\tau,z)=z$, after deleting zero weights. Each corner retains mass $1/4$, each posterior input KL is $R$, and each output KL is $F_\infty(R)$. Thus (12) is an exact equivalence with the original global constraint, not only a sufficient construction.

Define the four uniform Walsh coefficients of $b$:

\[
A_0=\frac14\sum b_{\sigma\tau},\quad
A_1=\frac14\sum\sigma b_{\sigma\tau},\quad
A_2=\frac14\sum\tau b_{\sigma\tau},\quad
A_{12}=\frac14\sum\sigma\tau b_{\sigma\tau}.
\]

Then

\[
\mathbb E[Z'\mid X=x]
=A_0+sA_1x_1+sA_2x_2+s^2A_{12}x_1x_2.
\tag{14}
\]

With residual

\[
e(x_1,x_2)=
A_0+s(A_1-c)x_1+sA_2x_2+s^2A_{12}x_1x_2,
\tag{15}
\]

the exact cost is

\[
D(b)=\frac12\mathbb E_X|e(X)|=\frac18\sum_{x_1,x_2}|e(x_1,x_2)|.
\tag{16}
\]

For $4\le m\le8$, $\Delta_m$ is the minimum of (16) over the cube points with at most $m-4$ interior coordinates. This set is a finite union of closed faces, hence compact, and the minimum is attained. In particular, $A_0$ is allowed to vary; setting it to zero would impose an unrequested marginal constraint.

## 3. From a joint-law distance to actual changed old labels

Take any desired encoder $Q(t\mid x)$ and deterministic $g$. For a fixed input $x$, put

\[
p_x=P_0(Z=+\mid x),\qquad
q_x=\sum_{t:g(t)=+}Q(t\mid x).
\]

The old probabilities $p_x$ and $1-p_x$ are positive. Couple the old and new binary labels conditionally on this same $x$ with joint table

\[
\begin{array}{c|cc}
 & Z'=+ & Z'=-\\ \hline
Z=+ & \min(p_x,q_x) & (p_x-q_x)_+\\
Z=- & (q_x-p_x)_+ & \min(1-p_x,1-q_x).
\end{array}
\tag{17}
\]

Divide each row by its old row probability to obtain $C_x(z'\mid z)$. After observing the actual old sample $(x,z)$, use the refinement-with-recourse kernel

\[
P(T=t\mid X=x,Z=z)
=C_x(g(t)\mid z)\frac{Q(t\mid x)}{q_{g(t)}(x)},
\tag{18}
\]

where $q_+(x)=q_x$, $q_-(x)=1-q_x$. Terms in a target group of zero probability are defined as zero.

Averaging (18) over the old conditional law of $Z$ recovers $Q(t\mid x)$ exactly. Hence the desired $P(X,T)$, its information values, and $g(T)=Z'$ are all preserved. Use randomness independent of $Y$; because the old $Z$ is also conditionally independent of $Y$ given $X$, the resulting representation satisfies $Y-X-T$.

The probability of changing the observed old label is

\[
P(Z'\ne Z)=\mathbb E_X|p_x-q_x|
=d_{\rm TV}(P_{X,Z'},P_0).
\tag{19}
\]

For any coupling at the same $x$, the difference between the two positive-label probabilities is at most its disagreement probability, so no smaller cost is possible. Thus (19) is the minimal physically implementable label-change probability in this model. This construction does not retain the old $Z$ in the final stored representation unless $T$ itself encodes it.

## 4. Six, seven, and eight labels

Write $D_1=A_1-c$ and $\delta=D(b)$. From (15),

\[
A_0=\mathbb Ee,\quad D_1=\frac{\mathbb E(eX_1)}s,\quad
A_2=\frac{\mathbb E(eX_2)}s,\quad
A_{12}=\frac{\mathbb E(eX_1X_2)}{s^2}.
\tag{20}
\]

We repeatedly use $|\mathbb E(eh)|\le2\delta\|h\|_\infty$.

### 4.1 Seven labels

At least one corner is saturated. At any corner,

\[
b_{\sigma\tau}-c\sigma
=\mathbb E\left[
e(X)(1+\sigma X_1/s)(1+\tau X_2/s)
\right].
\tag{21}
\]

If $b_{\sigma\tau}=\pm1$, the left absolute value is at least $d=1-c$. The kernel norm is $(1+1/s)^2$, giving

\[
\delta\ge\frac{ds^2}{2(1+s)^2}.
\tag{22}
\]

To attain it, take $e$ zero except at $(X_1,X_2)=(+,+)$, where

\[
e(+,+)=\frac{4ds^2}{(1+s)^2}.
\]

With $k=d/(1+s)^2$, this corresponds to

\[
\begin{aligned}
b_{++}&=1,\\
b_{+-}&=c-k(1-s^2),\\
b_{-+}&=-c-k(1-s^2),\\
b_{--}&=-c+k(1-s)^2.
\end{aligned}
\tag{23}
\]

For $0<s,c<1$, the last three coordinates lie strictly in $(-1,1)$. For example $k(1-s^2)=d(1-s)/(1+s)<d$, and $0<k(1-s)^2<d$. Thus precisely seven labels suffice, and (22) is exact. The construction has $A_0=ds^2/(1+s)^2>0$, so it uses the permitted change in the marginal of $Z'$.

### 4.2 Six labels

At least two corners are saturated. Choose any two and classify their locations and boundary signs. The following table gives a constraint and its consequence using (20):

| Locations | Boundary values | Necessary constraint | TV lower bound |
|---|---|---|---|
| Same $\tau$, opposite $\sigma$ | Opposite | $\lvert D_1+\tau A_{12}\rvert\ge d$ | $ds^2/[2(1+s)]$ |
| Same $\tau$, opposite $\sigma$ | Equal | $\lvert A_0+\tau A_2\rvert=1$ | $s/[2(1+s)]$ |
| Same $\sigma$, opposite $\tau$ | Equal | $\lvert A_0+\sigma D_1\rvert\ge d$ | $ds/[2(1+s)]$ |
| Same $\sigma$, opposite $\tau$ | Opposite | $\lvert A_2+\sigma A_{12}\rvert=1$ | $s^2/[2(1+s)]$ |
| Opposite in both signs | Opposite | $\lvert D_1\pm A_2\rvert\ge d$ | $ds/4$ |
| Opposite in both signs | Equal | $\lvert A_0\pm A_{12}\rvert=1$ | $s^2/[2(1+s^2)]$ |

The signs in the last two rows depend on the chosen diagonal. For example, in the first row, averaging the difference of the two boundary values gives $A_1+\tau A_{12}=\pm1$; subtract $c$ and apply the kernel $X_1/s+\tau X_1X_2/s^2$, whose norm is $(1+s)/s^2$. All other rows follow by taking the sum or difference of the two boundary values in the same way. This covers every placement and every pair of saturated signs.

For $0<s\le1$ and $0<d<1$, every bound in the last column is at least $ds^2/[2(1+s)]$. Hence that is a global lower bound.

It is attained by

\[
A_0=A_2=0,\qquad
A_1=c+\frac{ds}{1+s},\qquad A_{12}=\frac d{1+s}.
\tag{24}
\]

Here $b_{\sigma,+}=\sigma$ and

\[
b_{\sigma,-}=\sigma\frac{2c-1+s}{1+s}\in(-1,1).
\]

The residual is $e(x_1,x_2)=ds^2x_1(1+x_2)/(1+s)$, which has cost $ds^2/[2(1+s)]$. Exactly six labels implement it. This proves the first two formulas in (5) without assuming symmetry of an optimizer.

### 4.3 Eight labels

Take $b_{\sigma\tau}=c\sigma$. All four coordinates are interior and (15) vanishes, so eight labels achieve zero recourse. This recovers the exact N3 construction and proves the last formula in (5).

The additional benefit from a seventh label is, exactly,

\[
\Delta_6-\Delta_7=\frac{ds^3}{2(1+s)^2}.
\tag{25}
\]

Thus it improves the $R^{3/2}$ term, although both leading costs are $\kappa R$.

## 5. Four labels and the direct five-label supplement

The statements in this section are for all sufficiently small $R$. In particular we may assume

\[
s^2<s_0<s,\qquad s_0>s/2,\qquad r/2<1/4.
\tag{26}
\]

### 5.1 Four labels

All four $b$ coordinates are $\pm1$. If $A_0\ne0$, its absolute value is at least $1/2$, so $\delta\ge|A_0|/2\ge1/4$.

The six balanced vertices $A_0=0$ are exactly

\[
b=\sigma,\quad -\sigma,\quad \tau,\quad-\tau,\quad
\sigma\tau,\quad-\sigma\tau.
\]

Using (26), their respective costs are

\[
\frac{s-s_0}{2},\quad\frac{s+s_0}{2},\quad
\frac s2,\quad\frac s2,\quad\frac{s_0}{2},\quad\frac{s_0}{2}.
\]

The unique smallest value is $r/2$, attained by $b=\sigma$. This proves the four-label formula.

### 5.2 Five labels

There is at most one interior coordinate, so the feasible set is the union of the cube's edges, including their vertices. If the three fixed coordinates on an edge all have the same sign, then $|A_0|\ge1/2$, excluding that edge from optimality at small $R$.

Otherwise that edge has one balanced endpoint $B$. If its active coordinate changes by $\eta$ from $B$, then $A_0=\eta/4$. Since $r/2$ is already feasible, any global optimizer satisfies $|\eta|\le4r$.

At each balanced endpoint, the residual random variable $e_B(X)$ is symmetric about zero. Convexity therefore gives
$\mathbb E|e_B+A_0|\ge\mathbb E|e_B|$. The nonconstant change caused by the moving coordinate is pointwise at most $|\eta|(2s+s^2)/4$. Thus

\[
D(b)\ge D(B)-\frac r2(2s+s^2).
\tag{27}
\]

All balanced endpoints except $B=\sigma$ have $D(B)\ge s_0/2$. For sufficiently small $R$,

\[
2s_0-s>r(2s+s^2),
\tag{28}
\]

because the left side divided by $s$ tends to $\sqrt2-1>0$, while the right side divided by $s$ tends to zero. Therefore (27) excludes all edges not incident to $B=\sigma$ from beating $r/2$.

The four remaining edges are equivalent under sign symmetries preserving the target law. Choose

\[
b_{++}=1-h,\quad b_{+-}=1,\quad b_{-+}=b_{--}=-1,
\qquad 0\le h\le2.
\]

Its residual is

\[
e(x_1,x_2)=rx_1-\frac h4(1+sx_1)(1+sx_2).
\tag{29}
\]

Up to the first kink $h_*=4r/(1+s)^2$, the cost is $r/2-sh/8$. Just after this kink its slope is $(1+s^2)/16>0$. Since the cost is convex in $h$ and $h_*<2$ at small $R$, this is the global minimum on the edge. It equals

\[
\Delta_5=\frac r2-\frac{sr}{2(1+s)^2}.
\]

The optimizer has $A_0=-h_*/4\ne0$. Thus an added restriction of fixed $Z'$ marginal would erase this improvement. Equations (5)–(6) and the limits in (4) prove (7).

## 6. Global stability under $o(R)$ recourse

This proof concerns the full class in (8), including arbitrary nonlocal posteriors, changing weights, and encoders that only approach their best value. It does not impose (11).

Recall the accepted N3 coefficient. Let $\mathcal V_m$ be pairs of conditional laws $\nu_z$ on $(u,v)\in\mathbb R^2$, with total support at most $m$, satisfying

\[
\mathbb E_z(u,v)=(z/\sqrt2,0),\qquad
\frac12\sum_z\mathbb E_z(u^2+v^2)=2.
\]

Points in different groups count separately. With $M_z=\mathbb E_z uv$,

\[
c_m^{\rm ret}
=\min_{\mathcal V_m}
\left\{\frac14(M_+^2+M_-^2)
+\frac1{24}\sum_z\mathbb E_z(u^4+v^4)\right\}.
\tag{30}
\]

N3 proves this minimum is attained and that exact-retention encoders achieve
$aR-Kc_m^{\rm ret}R^2+o(R^2)$ for fixed $m\ge3$. These encoders are feasible for every nonnegative recourse budget, proving the achievable direction of (9).

For the converse, consider any sequence of $o(R^2)$-near-optimal encoders for (8). Write their weights as $w_i$, their recovered groups as $z_i=g(i)$, and their posteriors as

\[
q_i/p=1+\alpha_i x_1+\beta_i x_2+\gamma_i x_1x_2.
\]

The old and new joint laws have the same $X$ marginal. If
$d_z(x)=P(X=x,Z'=z)-P_0(X=x,Z=z)$, then $d_{-z}(x)=-d_z(x)$ and

\[
\sum_x|d_z(x)|=d_{\rm TV}(P_{X,Z'},P_0)\le\varepsilon_R.
\tag{31}
\]

Every groupwise unnormalized Walsh moment therefore changes by at most $\varepsilon_R$. In particular,

\[
\sum_{i:z_i=z}w_i=\frac12+O(\varepsilon_R),\qquad
\sum_{i:z_i=z}w_i\alpha_i=\frac{zs_0}{2}+O(\varepsilon_R),
\tag{32}
\]

\[
\sum_{i:z_i=z}w_i\beta_i=O(\varepsilon_R),\qquad
\sum_{i:z_i=z}w_i\gamma_i=O(\varepsilon_R).
\tag{33}
\]

The group masses are not fixed; their permitted variation is explicitly retained in these formulas.

Use the accepted global N1 deficit bounds, relative to the original uniform $p$:

\[
L(q)=aD(q\Vert p)-D(qW\Vert p)
\ge c_0[(\alpha^2+\beta^2)^2+\gamma^2],\quad c_0>0,
\]

\[
D(q\Vert p)\le\alpha^2+\beta^2+\gamma^2.
\tag{34}
\]

The exact-retention feasible encoders give an $O(R^2)$ total deficit. Hence near-optimal encoders satisfy

\[
aR-I(Y;T)=a(R-J)+\sum_iw_iL(q_i)=O(R^2),
\quad J=I(X;T)\le R,
\]

\[
J/R\to1,\qquad
\sum_iw_i[(\alpha_i^2+\beta_i^2)^2+\gamma_i^2]=O(R^2).
\tag{35}
\]

Both terms in the deficit decomposition are nonnegative.

Pad to $m$ labels, extract a subsequence with fixed $g$ and $w_i\to\pi_i$. If $\pi_i=0$, (34)–(35) imply

\[
\frac{w_iD(q_i\Vert p)}R\to0,\qquad
\frac{w_i(\alpha_i,\beta_i)}{\sqrt R}\to0,\qquad
\frac{w_i\gamma_i}R\to0.
\tag{36}
\]

For example,
$w_i(\alpha_i^2+\beta_i^2)/R
\le\sqrt{w_i}\sqrt{w_i(\alpha_i^2+\beta_i^2)^2/R^2}$,
and $|w_i\gamma_i|/R\le\sqrt{w_i}\sqrt{w_i\gamma_i^2/R^2}$.
These bounds do not assume that a disappearing posterior is local.

For retained labels, extract

\[
(\alpha_i,\beta_i)/\sqrt R\to(u_i,v_i),\qquad
\gamma_i/R\to h_i.
\]

Because $\varepsilon_R=o(R)$, the errors in (32)–(33) vanish after division by the respective critical scale $\sqrt R$ and transverse scale $R$. Together with (36), the limiting group masses are $1/2$, the group critical means are $(z/\sqrt2,0)$, and each transverse group mean is zero. The entropy expansion and $J/R\to1$ give total energy $2$. Thus the limiting conditional laws lie in the original $\mathcal V_m$, with no extra freedom from the changing group masses.

The true local deficit expansion is

\[
\frac{L(q_i)}{R^2}\longrightarrow
K\left[\frac12(h_i-u_iv_i)^2+\frac{u_i^4+v_i^4}{12}\right].
\tag{37}
\]

Drop the nonnegative unused-budget and disappearing-label terms, and minimize (37) under the two transverse mean-zero constraints. This gives the same two penalties $M_z^2/2$ as N3, so

\[
\liminf\frac{aR-I(Y;T)}{R^2}\ge Kc_m^{\rm ret}.
\tag{38}
\]

Combined with the original exact-retention achievable direction, this proves (9). The N3 explicit bounds on $c_m^{\rm ret}$ then give (10).

The decisive scale is the transverse group moment: its perturbation divided by $R$ vanishes under $o(R)$ recourse. Merely knowing a perturbation is $o(\sqrt R)$ would not justify this proof. No entropy-continuity estimate or extrapolation from exact free-optimum corner counts is used.

## 7. Distinctions, source scope, and remaining question

Three different assertions have now been established:

1. Exact free optimum: the least admissible recourse is precisely $\Delta_m(R)$; formulas (5)–(6) concern equality to $F_\infty$.
2. Near-free optimum: with $m=4,\ldots,7$ and recourse $o(R)$, even an output gap $o(R^2)$ is impossible.
3. Actual old samples: the joint-TV cost equals the minimum probability of changing the observed old label, implemented by (17)–(18), without a free stored old-label channel.

The proof uses the accepted N2 free-optimum equality characterization and the N3 grouped coefficient/coercivity results. The classical successive-refinement sources already checked in N3 remain the background: deterministic nesting itself is not new, and converting stochastic degradation to deterministic nesting can increase the alphabet. No identical literature search was repeated. The elementary binary coupling and finite weighted absolute-value calculations are proved here; they are not presented as new general coupling theory. See [SOURCES_ZH.md](SOURCES_ZH.md) for the precise source boundary.

The exact formulas allow changes of the new-label marginal; this is essential for the displayed five- and seven-label optimizers. The limit $a\to0$ or $a\to1$, other old encoders, and other source/channel families are outside this note.

One useful next problem is the intermediate regime $\varepsilon_R/R\to\rho>0$, particularly for six and seven labels: determine how the optimal second-order loss decreases from the retained-label coefficient to zero as the recourse budget reaches the free-optimum threshold. The $o(R)$ theorem does not determine that transition. This is left for the coordinator's decision.

No numerical computation, training, arithmetic script, dependency installation, upload, or old-result rerun was performed. No external originality or neural-network advantage is certified.
