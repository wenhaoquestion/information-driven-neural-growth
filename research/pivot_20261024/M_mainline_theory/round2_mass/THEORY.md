# The sharp source-mass order for six-state binary Shannon hierarchy prices

P09-M2, 2026-10-25. This is the integrated analytical result. No numerical experiment was required. The upper argument and two independent lower constructions were developed separately and cross-checked. Internal proof review is not external originality certification.

## Main theorem

Fix the generator \(\varphi(t)=t\log t+(1-t)\log(1-t)\). A source has exactly six distinct posteriors \(t_i\in(0,1)\), masses \(p_i\ge\gamma>0\), and \(\sum_i p_i=1\), where \(0<\gamma\le1/6\). For a partition P set

\[
D(P)=H(Y\mid P(X))-H(Y\mid X)
=\sum_{U\in P}\left[\sum_{i\in U}p_i\varphi(t_i)-p_U\varphi(\bar t_U)\right].
\]

Let \(F_k=\min_{|P|\le k}D(P)\), minimizing over all deterministic partitions, and define

\[
\rho(X)=\min_{H_4\text{ refines }H_3,\ |H_3|\le3,\ |H_4|\le4}
\max\left\{\frac{D(H_3)}{F_3},\frac{D(H_4)}{F_4}\right\},
\qquad R_6(\gamma)=\sup_X\rho(X).
\]

All hierarchy cells may be noncontiguous. Both levels belong to the same hierarchy. Distinct posteriors and positive masses make the flat denominators positive. The symbol F_k in this document uses **capacity** k, not the deficit notation of M1.

**Theorem.** As \(\gamma\downarrow0\),

\[
R_6(\gamma)=\Theta\!\left(\sqrt{\log(1/\gamma)}\right).
\]

More explicitly, with \(C_\gamma=2+\log(1/\gamma)\), for every allowed gamma,

\[
R_6(\gamma)\le K_\gamma
=\frac14\left(\sqrt3+\sqrt{3+4\sqrt{3C_\gamma}}\right)^2,
\]

and

\[
\frac1{2\sqrt{\log2}}
\le\liminf_{\gamma\downarrow0}\frac{R_6(\gamma)}{\sqrt{\log(1/\gamma)}}
\le\limsup_{\gamma\downarrow0}\frac{R_6(\gamma)}{\sqrt{\log(1/\gamma)}}
\le\sqrt3.
\]

The leading envelope coefficient is not identified. The lower family itself has the exact asymptotic coefficient \(1/(2\sqrt{\log2})\). No total-risk lower bound, stochastic hierarchy statement, different target alphabet, or change of generator is used.

The key new lower-bound feature is a pair of positive constant-order masses at posterior scale \(\eta=\gamma\log^2(1/\gamma)\), with an extremely small separation. It costs almost nothing to keep the pair together, but merging it with the original near-zero heavy state is too expensive to free capacity. Its posterior is still sufficiently close to zero that it cannot absorb the rare states at constant-order divergence. The complete proof follows.

## Part I. Uniform upper bound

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

Part II supplies the matching divergent lower family. No sharp envelope coefficient is claimed.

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

Choose a coarse flat optimum P at capacity three and a fine flat optimum Q at capacity four. Since all posteriors are distinct and all weights positive, isolating the smallest posterior in any nonsingleton cell strictly reduces its Jensen cost; both optima use their full capacities. In a partition of six states into four cells, each cell has size at most three. Put s=max_{F in Q}|F|≤3.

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
- Phase4's square-root entropy bound and KL/Hellinger comparison are imported known tools. The representative regrouping is a transparent extension to a fine optimum whose cells have bounded cardinality. Part II proves the matching order by a controlled six-state family.


## Part II. A matching six-state lower family

Write h(t)=−t log t−(1−t)log(1−t), and let the excess cell distortion be

\[
D(S)=p_S h(\bar t_S)-\sum_{i\in S}p_i h(t_i).
\]

For L tending to infinity, define

\[
w=e^{-L},\quad \epsilon=w^2,\quad \eta=wL^2,\quad
\delta=\sqrt{\frac{\log2}{L}},\quad c=\frac{1-2w}{4}.
\]

Use the following six-state source:

| state | A | E | F | C | D | B |
|---|---:|---:|---:|---:|---:|---:|
| mass | c | c | c | w | w | c |
| Bernoulli posterior | epsilon | eta | eta+epsilon | delta | 1−delta | 1−epsilon |

For every sufficiently large L these are strictly increasing distinct points in (0,1). All masses are positive, sum to one, and their minimum is exactly w because c≥w for w≤1/6. This gives an actual full-support binary joint law by P(X=i,Y=1)=p_i t_i and P(X=i,Y=0)=p_i(1−t_i).

Let A_L and B_L be the unrestricted flat excess optima at capacities three and four. Let rho_L be the unrestricted deterministic nested price at those capacities. Then

\[
A_L\sim2w\delta L,\qquad B_L\sim2w\log2,
\qquad
\rho_L\sim\frac{\sqrt L}{2\sqrt{\log2}}.
\tag{1}
\]

In particular, for the mass envelope in the parent task,

\[
\liminf_{\gamma\downarrow0}
\frac{R_6(\gamma)}{\sqrt{\log(1/\gamma)}}
\ge\frac1{2\sqrt{\log2}}.
\tag{2}
\]

This is a family coefficient, not a claim that the envelope has this leading constant.

## 2. Why these additional states do not erase the old conflict

The new states E,F have macroscopic masses and almost equal posteriors. Their pair is exceptionally cheap, so it consumes one merge at each capacity. However, merging that pair with A costs order eta=wL², which is much larger than the relevant wL barrier. Its posterior eta still tends to zero fast enough that log(1/eta)=L−2log L is asymptotic to L. It consequently does not offer an interior report with O(w) loss for both rare states.

The two requirements are simultaneous:

\[
\eta/(wL)=L\longrightarrow\infty,
\qquad \log(1/\eta)/L\longrightarrow1.
\]

This is the mechanism missing from adding a fixed interior anchor or arbitrary tiny-mass states. It respects the fixed Shannon curvature rather than moving the old construction by an affine generator change.

## 3. Elementary cell estimates with controlled errors

Put a=w delta L and b=wL. We use h(x)=x log(1/x)+x+O(x²) as x→0, with an absolute local remainder constant, and the exact Bernoulli identity

\[
J(m,v;s,t)=v\,\mathrm{kl}(t,s)
 -(m+v)\,\mathrm{kl}\left(s+\frac{v}{m+v}(t-s),s\right).
\tag{3}
\]

Here J is the two-group Jensen cost, m is bounded above and below by positive constants, and v is w or 2w. The second term is nonnegative. The elementary bound kl(q,s)≤(q−s)²/[s(1−s)] gives

\[
0\le v\,\mathrm{kl}(t,s)-J(m,v;s,t)
\le\frac{v^2(t-s)^2}{(m+v)s(1-s)}.
\tag{4}
\]

For s=eta+O(epsilon), this error is O(w²/eta)=O(w/L²), which is negligible compared with a and b. This approximation is **not** applied at s=epsilon=w²; those endpoint cells use the small-entropy expansion directly.

### The two cheap pairs

Let q=D(EF) and r=D(CD). On the interval between eta and eta+epsilon, the Shannon curvature is O(1/eta). Taylor's second-order Jensen bound gives

\[
q=O(\epsilon^2/\eta)=O(w^3/L^2)=o(w),
\qquad
r=2w\{\log2-h(\delta)\}\sim2w\log2.
\tag{5}
\]

### Every other pair

The complete pair classification is

\[
\begin{array}{c|c}
\text{pairs}&\text{asymptotic cost}\\\hline
AC,\ CE,\ CF,\ DB & a\\
AD,\ DE,\ DF,\ CB & b\\
AE,\ AF & c\eta\log2\\
AB,\ EB,\ FB & 2c\log2\ \text{(positive limit)}.
\end{array}
\tag{6}
\]

The table contains all thirteen pairs other than EF and CD. For AC, the mean of the pair is (c epsilon+w delta)/(c+w), and h expansion gives

\[
D(AC)=w\delta\{L+\log c+1-\log\delta\}
 -w h(\delta)+O(w^2L)
=w\delta L+O(w\delta+w\delta^2+w^2L).
\]

DB is its reflected counterpart. Replacing delta by 1−delta gives AD and CB of cost asymptotic to b.

For CE and CF, apply (3)–(4) and

\[
\mathrm{kl}(\delta,\eta+O(\epsilon))
=-h(\delta)-\delta\log(\eta+O(\epsilon))
 -(1-\delta)\log(1-\eta+O(\epsilon))
\sim\delta L,
\]

because h(delta)=O(delta log L), log(1/eta)=L−2log L, and eta=o(delta L). The reflected rare point 1−delta gives divergence asymptotic to L. The two-heavy near-zero pairs follow from h expansion and epsilon/eta→0; the remaining heavy pairs follow by continuity at posteriors 0 and 1.

In particular, with m_L the minimum cost of any pair other than EF or CD,

\[
m_L\sim a,\qquad
\min\{D(HH'):H,H'\in\{A,E,F,B\},\ HH'\ne EF\}
\asymp\eta\gg b\gg a\gg w.
\tag{7}
\]

### Cells needed for coarse partitions

For a cell containing the two rare states and one heavy state,

\[
D(ACD)\sim D(BCD)\sim D(ECD)\sim D(FCD)\sim b.
\tag{8}
\]

For ACD the total mass is c+2w and total positive-label mass is c epsilon+w. Thus

\[
D(ACD)=(c+2w)h\left(\frac{c\epsilon+w}{c+2w}\right)
 -c h(\epsilon)-2w h(\delta)\sim wL.
\]

BCD follows by reflection. For ECD and FCD, evaluating each rare posterior against the heavy posterior s=eta+O(epsilon) and subtracting the centroid correction in (4) gives

\[
D(HCD)=w\{-2h(\delta)-\log[s(1-s)]\}+O(w/L^2)\sim b.
\]

The same calculation applies when EF is first aggregated to mass 2c and posterior eta+epsilon/2, adding only q=o(w). Therefore

\[
D(EFC)\sim a,\qquad D(EFD)\sim b,\qquad D(EFCD)\sim b.
\tag{9}
\]

Finally h expansion gives

\[
D(AEF)\sim2c\eta\log(3/2)\gg b,
\tag{10}
\]

and D(EFB) tends to (3/4)h(1/3), a positive constant. A cell's Jensen cost is at least the cost of any subset: splitting off the complement decomposes the original cost as the two within-cell costs plus a nonnegative merge gap. This subset monotonicity lets (7) control any cell containing a foreign heavy pair.

## 4. Exact fine optimum and the coarse flat scale

An exact four-cell partition of six states has one triple or two pairs. The partition

\[
Q_0=A\mid EF\mid CD\mid B
\]

has cost q+r. Any other two-pair partition contains a pair different from both EF and CD, hence costs at least m_L. Every triple contains such a pair too. Since m_L/(q+r)→infinity, Q_0 is the unique fine optimum for all sufficiently large L, and

\[
B_L=q+r\sim2w\log2.
\tag{11}
\]

An exact three-cell partition has one four-point cell, a triple and a pair, or three pairs. This list covers noncontiguous partitions too.

**Four-point cell.** There are only two rare states. Unless its heavy states are exactly E and F, it contains a foreign heavy pair and costs much more than b by (7). The sole exception EFCD costs asymptotic to b. Every candidate of this type thus costs much more than a.

**Triple and pair.** A triple containing a foreign heavy pair costs much more than b. The remaining triples are EFC, EFD, or one heavy plus CD. By (8)–(9), EFC is the only triple costing only order a. Its complementary available states are A,D,B, whose cheapest pair is DB of cost asymptotic to a. Thus every partition of this type costs at least (2−o(1))a; EFC|DB|A attains (2+o(1))a.

**Three pairs.** Without EF, pairing four heavy and two rare states forces a foreign heavy pair, of cost much larger than b. With EF included, the other states A,C,D,B can be paired as AC|DB, AD|CB, or AB|CD. Their costs are asymptotic to 2a, 2b, or a positive constant. The minimum is therefore (2+o(1))a.

These cases prove

\[
A_L\sim2a=2w\delta L.
\tag{12}
\]

No claim of a unique coarse optimizer is needed. Several coarse partitions can share this leading order.

## 5. All compatible hierarchies and the price

It is enough to consider exact capacities. Given any admissible at-most-capacity hierarchy, refine the fine partition inside coarse cells to four cells, then split coarse cells along unions of fine cells until three coarse cells are reached. Neither distortion increases and nesting is preserved.

If a hierarchy's exact fine partition differs from Q_0, its fine normalized cost is at least

\[
\frac{m_L}{B_L}\sim\frac{\delta L}{2\log2}.
\tag{13}
\]

If its fine partition is Q_0, the exact coarse partition merges two of Q_0's four cells. There are six possibilities, with coarse costs

\[
\begin{array}{c|c}
\text{merged fine cells}&\text{coarse cost}\\\hline
A,EF & D(AEF)+r\gg b\\
A,CD & D(ACD)+q\sim b\\
A,B & D(AB)+q+r\gg b\\
EF,CD & D(EFCD)\sim b\\
EF,B & D(EFB)+r\gg b\\
CD,B & D(BCD)+q\sim b.
\end{array}
\]

Hence the minimum compatible coarse cost T_L is asymptotic to b. Every such hierarchy has coarse normalized cost at least

\[
\frac{T_L}{A_L}\sim\frac1{2\delta}.
\tag{14}
\]

Combining (13)–(14),

\[
\rho_L\ge(1-o(1))\min\left\{
\frac{\delta L}{2\log2},\frac1{2\delta}\right\}
\sim\frac{\sqrt L}{2\sqrt{\log2}}.
\]

For the reverse bound within this family, use the coarse partition AC|DB|EF and its fine refinement A|C|DB|EF. Their costs are asymptotic to 2a and a. Equations (11)–(12) show that the coarse ratio tends to one and the fine ratio is asymptotic to delta L/(2log2). This proves (1).

## 6. Consequences and exact scope

Set L=log(1/gamma). For every sufficiently small gamma the above source has exactly six distinct interior posteriors and minimum source mass gamma, proving (2) along the full limit, not just a sequence. Combined with the uniform upper bound of Part I, this closes the deterministic excess-risk worst-case order as Theta(sqrt(log(1/gamma))).

The new macroscopic near-zero pair has substantial Bayes baseline. In fact

\[
H(Y\mid X)\sim2c\eta\log(1/\eta)\sim\tfrac12 wL^3.
\]

This dominates a=w sqrt(L log2). The displayed feasible hierarchy therefore has total-risk price tending to one. The proof is an excess-risk lower bound and cannot be advertised as the old four-state total-risk theorem extended to six states.

The old four-state mechanism and its asymptotic expansions are explicitly reused from `phase4/publication/finite/manuscript/main.tex`; the controlled extra-pair construction and the complete six-state partition analysis are the present derivation. `sharp_source_mass.tex` supplies an independently reusable upper-bound tool, not the lower result here. `phase10/research_20261007/manuscript/padding_counterexample.tex` explains why merely adding tiny masses would not suffice. No external priority claim is made.

## Appendix A. Proof of the imported entropy perturbation lemma

This appendix records the prior Phase4 tool to keep the integrated argument self-contained; it is not an additional contribution. For M≥1 and 0≤z≤M,

\[
z(\log z)^2\le(2+\log M)(z\log z-z+1).
\]

For z≤1, put t=−log z: the stronger coefficient-two assertion is t²≤2(e^t−1−t). For z≥1 put t=log z: the coefficient-(2+t) assertion is t−2+(t+2)e^(−t)≥0, whose derivative 1−(t+1)e^(−t) is nonnegative. Continuity handles z=0.

Let F(u)=sqrt(Ent_mu(u²)) for positive u, q=sum_i mu_i u_i² and z_i=u_i²/q. Then z_i≤1/min mu and, wherever F>0,

\[
\partial_i F=\frac{\mu_i u_i\log z_i}{F},\qquad
\sum_i\frac{(\partial_iF)^2}{\mu_i}
=\frac{q\sum_i\mu_i z_i(\log z_i)^2}{\operatorname{Ent}_\mu(u^2)}
\le2+\log(1/\min_i\mu_i).
\]

The last step uses sum_i mu_i z_i=1 and the scalar inequality. Integrating the bounded weighted gradient along the segment from u to v gives (U3). The zero set on the positive orthant is the line of constant vectors; a segment either lies there or intersects it at at most one point, across which continuity applies. For nonnegative vectors use u+epsilon·1 and v+epsilon·1, then take epsilon down to zero. Thus the tool needs no lower bound on posterior coordinates.

## Appendix B. Provenance and open constant

The log-loss/Bregman-information identification is established proper-loss theory: Reid–Williamson, [Theorem 8 and §4.6](https://www.jmlr.org/papers/volume12/reid11a/reid11a.pdf). The normalization of KL≥sum_y(sqrt(P_y)−sqrt(Q_y))² and the KL/chi-square comparison is checked against Sason–Verdú, [equations (17), (53)–(54), (95)–(96)](https://arxiv.org/html/1508.00335v4). The exact entropy-gradient bound in Appendix A is imported from the project's Phase4 proof; those external sources are not asserted to contain that exact lemma. See SOURCES.md for the passages actually read and the limits of the search.

The matching order here comes from combining the representative regrouping bound with a controlled six-state fixed-Shannon construction. Neither classical divergence inequalities nor the already closed four-state mass order is presented as a new result. The original family cannot simply be padded: the two extra heavy states must obey a scale separation. More generally eta=w a_L has the required behavior when a_L/L tends to infinity and log a_L=o(L); eta=wL² is one explicit choice.

The remaining precise question is the leading six-state envelope: does R_6(gamma)/sqrt(log(1/gamma)) converge, and what is its sharp value or exact lower/upper limiting interval? The present proof bounds it between 1/(2sqrt(log2)) and sqrt3. The family coefficient need not be the envelope coefficient. This is separate from the sharp order proved above, and from any claim about total-risk or stochastic hierarchies.
