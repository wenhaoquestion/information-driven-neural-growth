# A global joint law for recourse and seventh-label mass

P09-N9-JOINT-RESOURCE-LAW · 2026-10-25 · natural logarithms.

N1–N8 are accepted inputs. This note proves the candidate joint law for every nonnegative TV budget and occupancy cap in one common small-rate range. It adds an unconditional seven-label witness and a feasible construction that includes zero recourse.

## 1. Model and main result

Let X=(X1,X2) be uniform on the four sign pairs, and let independent BSCs of correlation sqrt(a), with fixed 0<a<1, produce Y. Write
\[
K=a(1-a),\quad
\phi(t)=\frac{1+t}{2}\log(1+t)+\frac{1-t}{2}\log(1-t),
\quad f_a(r)=\phi(\sqrt a\,\phi^{-1}(r)),
\]
\[
s=\phi^{-1}(R/2),\quad s_0=\phi^{-1}(R/4),\quad
c=s_0/s,\quad d_R=1-c,\quad \kappa=(1-1/\sqrt2)/2.
\tag{1}
\]
The old target is P0(Z=z|X=x)=(1+z s0 x1)/2. New encoders satisfy Y-X-T, I(X;T)<=R, and have at most seven charged labels. They recover Z'=g(T) deterministically. The marginal of Z' may vary. Define
\[
D_T=d_{\rm TV}(P_{X,Z'},P_0),\qquad
\pi_7(T)=\min_{1\le i\le7}P(T=i)
\]
after padding the probabilities with zeros. Thus every at-most-six-positive-label encoder has pi7=0.

For arbitrary epsilon,u>=0, let
\[
H_{\rm cap}(R,\varepsilon,u)
=\max_{\substack{|T|\le7,\ I(X;T)\le R\\D_T\le\varepsilon,\ \pi_7(T)\le u}}
I(Y;T),\qquad
G_{\rm cap}=F_\infty(R)-H_{\rm cap},
\quad F_\infty(R)=2f_a(R/2).
\tag{2}
\]
These feasible sets are nonempty: the old label itself has input rate R/4, TV zero, and padded minimum zero. They are compact on the joint-array simplex for each of finitely many maps g; information, TV, and the minimum of seven probabilities are continuous. Thus the maximum exists, including at zero budgets.

Use the accepted exact thresholds and define
\[
k_s=\frac{2s^2}{1+s},\quad
\Delta_6=\frac{d_Rs^2}{2(1+s)},\quad
\Delta_7=\frac{d_Rs^2}{2(1+s)^2},
\]
\[
\boxed{\mathcal B(R,\varepsilon,u)
=\max\{\Delta_7-\varepsilon,\ \Delta_6-\varepsilon-k_su,\ 0\}.}
\tag{3}
\]

**Theorem.** For fixed a, there are R0(a)>0 and a finite C(a)>0 such that, simultaneously for every 0<R<R0 and every epsilon,u>=0,
\[
\boxed{
\frac{a(1-a)}{864}\,\mathcal B^2
\ \le\ G_{\rm cap}(R,\varepsilon,u)\
\le C(a)\,\mathcal B^2.
}
\tag{4}
\]
In particular, exact free equality holds if and only if
\[
\boxed{\varepsilon\ge\Delta_7,\qquad
\varepsilon+k_su\ge\Delta_6.}
\tag{5}
\]
This covers zero recourse, zero occupancy cap, arbitrarily small positive joint deficits, the intersection of the two resource constraints, and all larger budgets. The constants and R0 do not depend on epsilon or u. No best constant is asserted.

The distinction between the two lower bounds is essential. The cardinality witness in Section 3 is unconditional. The stronger mass witness from N7 is used only after localization in a narrow parameter band, never as an unconditional inequality for arbitrary encoders.

## 2. Accepted interfaces

For every posterior write
\[
q_i/p=1+\alpha_i x_1+b_i x_2+\gamma_i x_1x_2,\qquad p(x)=1/4,
\]
with weights w_i. Their true source barycenter implies
\[
E\alpha=Eb=E\gamma=0.
\tag{6}
\]
All label expectations in this note use the actual weights. Put
\[
\lambda=f_a'(R/2),\quad
\mathcal P_s(q)=\lambda D(q\Vert p)-D(qW\Vert p)
-[\lambda R-F_\infty(R)],
\]
\[
S_s(q)=(\alpha^2-s^2)^2+(b^2-s^2)^2+(\gamma-\alpha b)^2.
\]
The accepted N6 global certificate says, for every posterior and sufficiently small R,
\[
\mathcal P_s(q)\ge\frac K{24}S_s(q),\qquad
G=\lambda(R-J)+\sum_iw_i\mathcal P_s(q_i),\qquad
E S_s(q)\le\frac{24G}{K},
\tag{7}
\]
where J=I(X;T)<=R and G=F∞-I(Y;T). It includes nonlocal or boundary posteriors and unused input rate.

The free product posteriors are
\[
q^*_{\sigma\tau}/p=(1+s\sigma x_1)(1+s\tau x_2).
\tag{8}
\]
They have input information exactly R and output information exactly F∞. Their total weight must be 1/4 at every corner for free equality. The potential has zero value and full coordinate gradient at these points, with a uniformly bounded Hessian on a fixed neighborhood of uniform.

N7 supplies this **conditional** exact mass witness:
\[
G\ge\frac{K(1+s)^2}{54}
\left[\Delta_6-D_T-k_s\pi_7(T)\right]_+^2.
\tag{9}
\]
Its premise is that the six large labels obey the critical endpoint sign pattern, with the sign-error probability at most the remaining minimum weight. The accepted N7 localization lemma guarantees this premise eventually along sequences with
\[
G=o(R^2),\qquad D_T\le(\kappa+o(1))R,\qquad \pi_7\to0.
\tag{10}
\]
It retains arbitrary actual group masses, label splitting, and a possibly nonlocal small posterior. We use (10) only in the band identified in Section 6.

## 3. A missing-sign-slot witness for every seven-label encoder

For every positive-weight label, choose
\[
\sigma_i=\operatorname{sgn}\alpha_i,\qquad
\tau_i=\operatorname{sgn}b_i,\qquad z_i=g(i),
\]
with either sign allowed at a zero coordinate. There are at most seven occupied slots among the eight possible triples (sigma,tau,z). Hence some slot (A,B,C) in {+1,-1}^3 is absent, and on every active label
\[
(1+A\sigma)(1+B\tau)(1+Cz)=0.
\tag{11}
\]
Duplicates reduce the number of occupied slots. Zero-weight labels may be deleted.

Define
\[
\delta_\alpha=\alpha-s\sigma,\quad
\delta_b=b-s\tau,\quad
\delta_\gamma=\gamma-s^2\sigma\tau.
\]
Expanding (11), multiplying by C s^2, and using all three true barycenters in (6) gives the exact identity
\[
L:=s^2Ez+AsE[z\alpha]+BsE[zb]+AB E[z\gamma]
=-Cs^2+\operatorname{err},
\]
\[
\operatorname{err}
=E[(z+C)(As\delta_\alpha+Bs\delta_b+AB\delta_\gamma)].
\tag{12}
\]
In particular the third barycenter is E gamma=0; no assumption E(alpha b)=0 is made.

For every posterior, irrespective of locality, put
\[
U=|\alpha^2-s^2|,\quad V=|b^2-s^2|,\quad W=|\gamma-\alpha b|.
\]
Actual signs imply
\[
s|\delta_\alpha|\le U,\quad s|\delta_b|\le V,\quad
|\delta_\gamma|\le W+U+V.
\tag{13}
\]
The last bound follows because |alpha| |b| lies between alpha^2 and b^2. It remains valid when either coefficient is zero. Thus weighted Cauchy–Schwarz and (7) give
\[
|\operatorname{err}|
\le2E(2U+2V+W)
\le6\sqrt{E S_s(q)}
\le\sqrt{864G/K}.
\tag{14}
\]

The bounded TV test
\[
F(x,z)=z(s+Ax_1)(s+Bx_2)
\]
has norm (1+s)^2. Its new expectation is L and its old expectation is A s s0. Consequently
\[
\begin{aligned}
2(1+s)^2D_T
&\ge|L-As s_0|\\
&\ge|Cs^2+As s_0|-|\operatorname{err}|\\
&\ge s(s-s_0)-\sqrt{864G/K}.
\end{aligned}
\]
The last step holds for every choice of the absent slot. Since s(s-s0)=2(1+s)^2 Delta7,
\[
\boxed{
G\ge\frac{K(1+s)^4}{216}[\Delta_7-D_T]_+^2.
}
\tag{15}
\]
This is unconditional within the full seven-label model at small R. It requires neither six positive limiting weights nor small pi7. Nonlocal posteriors, zero coordinates, repeated labels and unbalanced recovered marginals are all included. Deterministic recovery and the charged seven-label bound are essential to the slot count.

## 4. A construction for every pair of resource budgets

Let
\[
w_{\max}=\frac{d_Rs}{4(1+s)},\qquad
w_{\rm marg}(\varepsilon)=\frac{(1+s)\varepsilon}{2s}.
\tag{16}
\]
The identities
\[
\Delta_6=(1+s)\Delta_7,\qquad
\Delta_6-\Delta_7=k_sw_{\max},\qquad
w_{\rm marg}(\Delta_7)=w_{\max}
\tag{17}
\]
will be useful.

### 4.1 Free cases and mass selection

If epsilon>=Delta6, use the free six-label encoder; pi7=0 satisfies every cap. If Delta7<=epsilon<Delta6 and u>=(Delta6-epsilon)/k_s, use the accepted N7 free weight segment at mass (Delta6-epsilon)/k_s. It lies in [0,w_max]. These are exactly the cases where the barrier in (3) vanishes.

In the remaining, non-free cases choose the table mass w as follows:
\[
\begin{cases}
w=u,&\Delta_7\le\varepsilon<\Delta_6,\
u<(\Delta_6-\varepsilon)/k_s,\\
w=\min\{u,w_{\rm marg}(\varepsilon)\},&
0\le\varepsilon<\Delta_7.
\end{cases}
\tag{18}
\]
Then
\[
0\le w\le u,\quad w\le w_{\max},\quad
w\le w_{\rm marg}(\varepsilon).
\tag{19}
\]
For the first branch, w<w_max<=w_marg; for the second, the inequalities follow from the minimum and w_marg(epsilon)<w_max.

Define the actual repair deficit
\[
D=\Delta_6-\varepsilon-k_sw,\qquad v=2D.
\tag{20}
\]
In every non-free case,
\[
0<D\le\Delta_6,\qquad
0<v\le\frac{d_Rs^2}{1+s}\le s^2.
\tag{21}
\]

### 4.2 Weights, actual marginal, and directions

Use the accepted N7 seven-slot vector at mass w. Put
\[
L_0=\frac{c+s}{4(1+s)},\quad M_0=\frac{d_R}{4(1+s)},
\quad h_0=\frac{1-s}{1+s}.
\]

| (sigma,tau,z) | Weight |
|---|---:|
| (+,+,+) | 1/4 |
| (-,+,-) | 1/4-w |
| (-,+,+) | w |
| (+,-,+) | L0 |
| (+,-,-) | M0 |
| (-,-,+) | M0-w h0 |
| (-,-,-) | L0+w h0 |

Its corner totals are 1/4 and its minimum padded weight is w; zero slots are deleted. Start with the free posteriors (8), and keep this vector and g(i)=z_i fixed during repair.

Let expectations refer to these weights. Then E sigma=E tau=E sigma tau=0, and
\[
m=Ez=\frac{4ws}{1+s},\quad
A_1=E[z\sigma]=\frac{c+s}{1+s}-m,\quad
A_2=E[z\tau]=\frac{4w}{1+s}.
\tag{22}
\]
Since w<=w_max=O(s), the estimates m=O(s^2), A1=1/sqrt(2)+O(s), and A2=O(s) are uniform over all budgets in the construction.

Define
\[
\ell=\frac{z-m}{1-m^2},\quad
\xi=\sigma-A_1\ell,\quad
\zeta=\tau-A_2\ell.
\tag{23}
\]
These variables are uniformly bounded, with no inverse of w, and satisfy exactly
\[
E\ell=0,\quad E[z\ell]=1,\quad
E\xi=E\zeta=E[z\xi]=E[z\zeta]=0.
\tag{24}
\]

For a bounded parameter k take
\[
\alpha=s\sigma+v(-\ell+k\xi),\qquad
b=s\tau+vk\zeta,\qquad
\gamma=s^2\sigma\tau-v\ell.
\tag{25}
\]
The source barycenter remains uniform by (24), every posterior is normalized, and their densities are uniformly positive at small s because the baseline is at least (1-s)^2 and the displacement is O(v)=O(s^2). This estimate is valid on a fixed bounded k interval and its connecting segments.

The actual channel is Q(i|x)=w_i q_i(x)/p(x). Its actual marginal is the same w_i, so pi7=w<=u. The recovered marginal remains P(Z'=+)=(1+m)/2, which is not forced to be balanced. There is no additional stored mixing variable.

### 4.3 Exact TV including zero recourse

For the table before perturbation, the residual e0(x)=E[Z'|X=x]-s0 x1 is zero when x2=-1, and
\[
e_0(+,+)=4\Delta_6+\frac{8ws(1-s)}{1+s},\qquad
e_0(-,+)=-4\Delta_6+8ws.
\tag{26}
\]
Equations (24)–(25) change the recovered conditional mean by exactly -v x1(1+x2), independently of k.

Substituting v=2(Delta6-epsilon-k_s w), the repaired residual is therefore exactly
\[
\boxed{
e(+,+)=4\varepsilon+\frac{8ws}{1+s},\qquad
e(-,+)=-4\varepsilon+\frac{8ws}{1+s},\qquad
e(+,-)=e(-,-)=0.
}
\tag{27}
\]
By (19), the first is nonnegative and the second is nonpositive. Hence
\[
\boxed{D_T=\frac18\sum_x|e(x)|=\varepsilon.}
\tag{28}
\]
No absolute sign margin or beta-window condition is used. If epsilon=0, then w=0 and all four residuals vanish. The construction then has at most six positive labels and exactly preserves the old joint law.

### 4.4 Exact input rate in the wider v=O(s^2) range

For completeness, we verify the rate-repair range anew; merely quoting N8's narrower parameter domain would not suffice. Fix the current R and selected w vector, and regard v as an auxiliary displacement variable while keeping the weights fixed. Let J(k,v) be input information, and write
\[
r_i(k)=(-\ell_i+k\xi_i,\ k\zeta_i,\ -\ell_i).
\]
At v=0 the input rate is R and the KL coordinate gradient at a product corner is
\[
(\sigma_i\operatorname{atanh}s,\ \tau_i\operatorname{atanh}s,\ 0).
\]
Put
\[
\mathcal A=\frac{A_1}{1-m^2},\qquad
\mathcal D=2-\frac{A_1^2+A_2^2}{1-m^2},\qquad
k_0=\mathcal A/\mathcal D.
\tag{29}
\]
The projection inequality
\[
0\le E[(z-m)-A_1\sigma-A_2\tau]^2
=1-m^2-A_1^2-A_2^2
\]
gives \(1\le\mathcal D\le2\), so k0 is uniformly bounded.

On |k-k0|<=1, uniform positivity and the convex KL Hessian give an exact integral Taylor representation
\[
J(k,v)-R
=v\operatorname{atanh}s(-\mathcal A+k\mathcal D)+v^2 E_{R,w}(k,v),
\quad 0\le E_{R,w}(k,v)\le C_0.
\tag{30}
\]
The constant is independent of epsilon,u,w and positive label lower bounds; it uses only bounded directions, positive densities, and sum w_i=1.

Crucially, the new range (21) still ensures
\[
v/\operatorname{atanh}s\le s.
\tag{31}
\]
Thus, after choosing the fixed k neighborhood and its constant C0, decrease the common small-rate cutoff so that
\[
k_-=k_0-(C_0+1)v/\operatorname{atanh}s
\]
lies in that neighborhood. At k0, J-R>=0; at k_-,
\[
J(k_-,v)-R
=v^2[-(C_0+1)\mathcal D+E_{R,w}(k_-,v)]
\le-v^2.
\]
The intermediate-value theorem gives a bounded k with J=R exactly. When v=0 the free encoder is retained. This proof keeps v^2 throughout and is valid even if the chosen positive deficit is arbitrarily small. There is no circular choice of constants or division by a small label probability.

The selected k leaves (28), the source barycenter, and every marginal weight unchanged.

### 4.5 Output loss and comparison with the joint barrier

The exact potential in (7) is stationary at the free corners and has uniformly bounded Hessian in the established neighborhood. Each displacement is v r_i(k), so
\[
0\le\mathcal P_s(q_i)\le C_1(a)v^2.
\]
With exact J=R,
\[
F_\infty-I(Y;T)=\sum_iw_i\mathcal P_s(q_i)
\le C_1(a)v^2=4C_1(a)D^2.
\tag{32}
\]
This uses the full free value, not a truncated expansion.

We now compare D with the proposed barrier. When w=u and epsilon>=Delta7, the first barrier is nonpositive and \(D=\mathcal B\). When w=u<=w_marg and epsilon<Delta7,
\[
D=\Delta_6-\varepsilon-k_su
\ge\Delta_6-(1+s)\varepsilon
=(1+s)(\Delta_7-\varepsilon),
\]
so again \(\mathcal B=D\). When w=w_marg<=u,
\[
D=(1+s)(\Delta_7-\varepsilon),
\]
while the second barrier is at most D. Thus in every non-free case,
\[
\boxed{\mathcal B\le D\le(1+s)\mathcal B.}
\tag{33}
\]
Combining (32)–(33), with 1+s<=2, proves the upper bound in (4) uniformly over every budget pair. This proof is independent of the lower-bound localization below.

The accepted coupling from N4 realizes these target encoders starting with the actual old sample and changed-label probability D_T, without free old-label storage.

## 5. A small-loss baseline for the only band needing localization

Define
\[
h_s=\Delta_6-\Delta_7
=\frac{d_Rs^3}{2(1+s)^2}=\Theta(s^3).
\tag{34}
\]
For the band
\[
\Delta_7-h_s<\varepsilon<\Delta_6,
\tag{35}
\]
the just-proved construction can also be used with w=0, irrespective of the cap. It has pi7=0 and repair deficit D=Delta6-epsilon<2h_s, with v=2D<4h_s. The same exact residual and rate calculation applies, giving
\[
G_{\rm cap}\le C(a)h_s^2=O_a(s^6)
\tag{36}
\]
for every cap in this band.

This baseline comes from the present wider construction, not from applying the old beta-window theorem outside its range. It uses no assertion of the sought lower bound.

## 6. Combining the two lower bounds with uniform quantifiers

Set
\[
b_1=[\Delta_7-\varepsilon]_+,\qquad
b_2=\Delta_6-\varepsilon-k_su,
\quad \mathcal B=\max\{b_1,b_2,0\}.
\]
For every optimizer, (15) gives
\[
G_{\rm cap}\ge\frac K{216}b_1^2.
\tag{37}
\]

**Case 1: b1>=h_s.** Then epsilon<Delta7 and
\[
b_2\le b_1+h_s\le2b_1,\qquad \mathcal B\le2b_1.
\]
Equation (37) gives
\[
G_{\rm cap}\ge\frac K{864}\mathcal B^2.
\tag{38}
\]
This includes b1=h_s and arbitrary large caps.

**Case 2: b1<h_s and b2<=0.** Here \(\mathcal B=b_1\), so (37) suffices, including \(\mathcal B=0\).

**Case 3: b1<h_s and b2>0.** These inequalities imply
\[
\Delta_7-h_s<\varepsilon<\Delta_6,\qquad
u<\frac{\Delta_6-\varepsilon}{k_s}
<\frac{2h_s}{k_s}=2w_{\max}=O(s).
\tag{39}
\]
The baseline (36) therefore ensures for every optimizer in this band
\[
G_{\rm cap}=O_a(s^6)=o(R^2),\quad
\pi_7\le u=O(s),\quad
D_T\le\varepsilon=(\kappa+o(1))R,
\tag{40}
\]
with uniform bounds. The last expression is an upper-bound statement about actual TV; no convergence of actual TV/R itself is assumed.

There is a common R0(a) such that all these optimizers satisfy the premise of the N7 mass witness (9). Otherwise choose a sequence of failing optimizers with R->0 and parameters obeying (39). The uniform estimates (40) satisfy the accepted N7 localization hypotheses (10), which force the six large labels into the required pattern after a subsequence. This contradicts the failure. No positive lower bound on b2 is involved.

We may now use the exact conditional witness:
\[
G_{\rm cap}\ge\frac{K(1+s)^2}{54}b_2^2
\ge\frac K{54}b_2^2.
\tag{41}
\]
Together with (37), it gives \(G_{\rm cap}\ge K\mathcal B^2/216\) in this case. Combining all three cases proves the lower bound in (4).

The parameter partition is exhaustive, and localization was confined to (39). All inequalities after the sign premise is obtained are exact. Consequently no rate of localization competes with an arbitrarily small joint barrier.

The free cases in Section 4 show that \(\mathcal B=0\) is sufficient for exact equality. If \(\mathcal B>0\), (4) gives a strictly positive gap. This completes (5) as well as the main theorem.

## 7. Scope and one next question

The theorem replaces the earlier separate windows by one finite-rate comparison for the same model and all nonnegative resource budgets. It includes epsilon=0, arbitrary small distances to either free boundary and their intersection, and all u>=0. Its constants depend only on fixed a, with one common small-rate cutoff.

There is no extension of N7's conditional mass witness to arbitrary encoders. The unconditional result (15) is new and uses the missing actual sign slot; the mass correction is applied only in the proven thin band. Likewise the achievable construction does not assume a local small-label posterior in the converse, freeze the recovered marginal, or add an uncharged randomization state.

We have not optimized constants, identified exact positive-gap values, changed the source or channel, or proved uniformity as a approaches 0 or 1. Probability mass and label count are not equated with compute cost, neuron activation, or training advantage. External originality and the prior final verification/scale/cost obligations remain outside this batch's certification.

The missing-slot algebra, global construction/rate repair, and uniform lower-bound partition were checked independently; the new integrated draft received one bounded review. Scientific numerical and training cost is zero. No arithmetic or optimization script, installation, payment, upload, user-chat contact, or old-certificate rerun was used.

One substantive next question is the corresponding joint resource law with **at most five labels and a cap on the padded minimum fifth-label probability**. In the same accepted model its exact-free recourse threshold is of order sqrt(R), whereas zero-recourse output loss is of order R^2. Thus simply squaring that TV deficit cannot have the scale of the present seven-label law; the correct rate factor and the interaction with minimum label mass would need to be determined. This is a different finite-support regime, not a best-constant refinement of (4), and is not pursued here.
