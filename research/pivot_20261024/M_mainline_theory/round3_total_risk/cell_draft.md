# M3: direct entropy estimates for the single prescribed family

Analytical derivation by `m3_cell_math`, 2026-10-25. No numerical computation or parameter variation was used. Only this new round's directory was written. This note proves the cell estimates directly; the vanishing-mass mesoscopic anchor must not be treated by M2's small-centroid-displacement approximation.

## 1. Notation, scales and actual probability law

Put

\[
s=\sqrt L,\quad u=L^{1/4}=\sqrt s,\quad
w=e^{-L},\quad\epsilon=w^2,\quad\eta=e^{-s},\quad
v=\frac{w}{\eta s},\quad a=\frac{1-v-2w}{2},
\quad q=u^{-1},\quad r=u^{-3}.
\]

The prescribed six ordered states are

\[
\begin{array}{c|rrrrrr}
\text{state}&A&E&F&C&D&B\\\hline
p_i&a&v/2&v/2&w&w&a\\
t_i&\epsilon&\eta&\eta+\epsilon&q&1-r&1-\epsilon.
\end{array}
\]

For all sufficiently large L, a tends to 1/2, v tends to zero, v/(2w)=e^s/(2s) tends to infinity, and a>w. Thus the minimum mass is exactly w and the masses sum to one. Also

\[
0<\epsilon<\eta<\eta+\epsilon<q<1-r<1-\epsilon<1.
\]

These facts follow from exponential versus polynomial decay, with q+r tending to zero. The law P(X=i,Y=1)=p_i t_i, P(X=i,Y=0)=p_i(1−t_i) is therefore a genuine six-state full-support binary joint law.

Write h(t)=−t log t−(1−t)log(1−t), H_0=sum_i p_i h(t_i), and

\[
D(S)=M_S h(Z_S/M_S)-\sum_{i\in S}p_i h(t_i),
\qquad M_S=\sum_{i\in S}p_i,\quad Z_S=\sum_{i\in S}p_i t_i.
\]

The useful scale ordering is

\[
w\ll wu\ll ws\ll wu^3\ll wL\ll vL\ll1.
\tag{1}
\]

No ordering between the Bayes baseline and these scales is assumed; it is derived below.

## 2. Entropy expansion with an explicit error form

For 0<x≤1/2,

\[
h(x)=x\log(1/x)+x+O(x^2),
\]

where the constant is absolute. Hence whenever Z/M tends to zero,

\[
\Phi(M,Z):=M h(Z/M)
=Z\log(M/Z)+Z+O(Z^2/M).
\tag{2}
\]

When the centroid tends to one, apply (2) to the complementary label mass M−Z. Formula (2), together with the exact subtraction of within-state entropies, is used throughout; it does not require that a new centroid be close to the old anchor posterior.

### A uniform mesoscopic-cell estimate

Let T consist of one or both of E,F, so its mass is kappa v with kappa in {1/2,1}. Its posterior average is eta+O(epsilon), and its internal entropy is O(w). Add a nonempty subset U of {C,D}. Set

\[
Q_U=\sum_{i\in U}t_i\in\{q,1-r,1+q-r\},
\qquad n=|U|\in\{1,2\}.
\]

Then

\[
M=\kappa v+nw=\kappa v(1+O(\eta s)),
\]

\[
Z=\kappa v\eta+O(v\epsilon)+wQ_U
=w\left(Q_U+\frac\kappa s+O\left(\frac\epsilon{\eta s}\right)\right).
\tag{3}
\]

Since Q_U≥q=1/u, sQ_U≥u tends to infinity. Therefore

\[
\frac{Z}{wQ_U}=1+O(u^{-1})+o(1),
\qquad
\log(M/Z)=s+O(\log L),
\qquad Z/M=O(\eta s)\longrightarrow0.
\tag{4}
\]

The remainder Z²/M in (2), divided by wQ_U s, tends to zero (it is bounded by a constant times eta Q_U, up to vanishing relative errors). All entropies subtracted from Phi are O(w), also negligible compared with wQ_U s≥wu. Thus

\[
D(T\cup U)\sim wQ_U s.
\tag{5}
\]

The finite choices of T,U make these estimates uniform over the cells used here. A valid common relative error envelope is O(u^(−1)+(log L)/s+eta s+epsilon/eta), which tends to zero.

In particular, after C is added to EF, the new centroid divided by eta is asymptotic to u; after both C,D are added it is asymptotic to s. The centroid displacement is large relative to eta. Equation (5) is valid precisely because it uses the direct entropy formula, not a small-displacement Taylor formula about eta.

### Endpoint-cell estimate

For the heavy endpoint A plus a nonempty subset U of {C,D}, the total positive-label mass is a epsilon+wQ_U. Since a epsilon=o(wQ_U), the mass is asymptotic to wQ_U and the cell mass tends to 1/2. Formula (2) gives

\[
D(A\cup U)\sim wQ_U L.
\tag{6}
\]

The subtracted baseline is O(w)+O(w²L), negligible even when Q_U=q. Reflection yields the corresponding statement for B with Q_U replaced by sum_{i in U}(1−t_i). That complementary sum may be r=u^(−3); its leading scale is then wrL=wu, still much larger than O(w).

### A and mesoscopic states

For T consisting of one or both E,F, with mass kappa v, the cell A union T has positive-label mass

\[
a\epsilon+\kappa v(\eta+O(\epsilon))
\sim\frac{\kappa w}{s}.
\]

Its mass tends to 1/2 and log(M/Z)=L+O(log L). Its output entropy is consequently asymptotic to kappa wL/s=kappa ws. The subtracted entropy is O(w), so

\[
D(A\cup T)\sim\kappa ws.
\tag{7}
\]

For B union T, use the complementary label mass, asymptotic to kappa v. Because log(1/v)=L−s+log s is asymptotic to L,

\[
D(B\cup T)\sim\kappa vL.
\tag{8}
\]

These are direct entropy expansions. In particular D(AE) and D(AF) are only asymptotic to ws/2; they are not much larger than the canonical coarsening scale ws.

## 3. Bayes baseline and the two cheap pairs

The endpoint contribution is 2a h(epsilon)=O(w²L)=o(w). The rare contribution is w[h(q)+h(r)]=o(w). For E,F, the displacement epsilon changes h by O(epsilon s); hence

\[
\frac v2[h(\eta)+h(\eta+\epsilon)]
=v h(\eta)+O(v\epsilon s)
=w\left(1+\frac1s\right)+O(w\eta/s)+O(v\epsilon s).
\]

Here v epsilon s=w³/eta=o(w). Thus

\[
H_0\sim w.
\tag{9}
\]

The EF distortion can be bounded by the maximum of phi'' on their interval, with phi=−h. Equal masses give

\[
0<D(EF)\le\frac{v\epsilon^2}{8\eta(1-\eta-\epsilon)}
=O\left(\frac{w^5 e^{2s}}s\right)=o(w).
\tag{10}
\]

For CD,

\[
D(CD)=2w h\left(\frac{1+q-r}{2}\right)-w h(q)-w h(r)
\sim2w\log2.
\tag{11}
\]

Notice that H_0 and D(CD) have the same order. Omitting H_0 would change the leading total-risk coefficient.

## 4. Complete pair and needed cell tables

Equations (5)–(11), plus continuity for AB, give all fifteen pair costs:

| Pair(s) | Asymptotic cost |
|---|---:|
| EF | o(w) |
| CD | 2w log 2 |
| AC | w u³ = w L^(3/4) |
| AD, BC | w L |
| BD, CE, CF | w u = w L^(1/4) |
| DE, DF | w s = w sqrt(L) |
| AE, AF | w s/2 |
| EB, FB | v L/2 |
| AB | log 2 |

Thus, if m_L is the least pair cost outside {EF,CD},

\[
m_L\sim wu.
\tag{12}
\]

The cells needed for the coarse comparison are:

| Cell(s) | Asymptotic cost |
|---|---:|
| EFC | w u |
| EFD, ECD, FCD | w s |
| EFCD | w s |
| ACD, BCD | w L |
| AEF | w s |
| EFB | v L |

Any cell containing a pair inherits at least its pair distortion: splitting off the complementary states gives the pair cost, the complement's nonnegative cost and a nonnegative Jensen aggregation gap. This controls all other triples and four-point cells needed below.

## 5. Consequences for the flat benchmarks and all hierarchies

The following is included to expose the implications of the cell table; the parent should independently review the combinatorial argument.

An exact four-cell partition has one triple or two pairs. The partition Q0=A|EF|CD|B costs D(EF)+D(CD) asymptotic to 2w log2. Every other two-pair partition contains a pair outside {EF,CD}, and every triple contains such a pair. Its cost is therefore at least m_L~wu. Q0 is eventually the unique four-cell flat optimum, and

\[
F_4\sim2w\log2,\qquad H_0+F_4\sim w(1+2\log2).
\tag{13}
\]

An exact three-cell partition has one four-point cell, a triple plus a pair, or three pairs.

- A four-point cell either is EFCD, costing ws, or contains a pair among A,E,F,B other than EF, costing at least (1/2+o(1))ws. Either is much larger than wu.
- Among triples, EFC is the only one whose cost can be of order wu. The other triples either appear explicitly in the table with larger scale or contain a pair among A,E,F,B other than EF, of cost at least (1/2+o(1))ws. Its complementary states A,D,B have cheapest pair DB~wu. Thus triple-plus-pair costs at least (2−o(1))wu, and A|EFC|DB achieves that scale.
- For three pairs, if EF is absent, the four states A,E,F,B must contain some other pair, giving cost at least (1/2+o(1))ws. If EF is present, the remaining pairings of A,C,D,B are AC+DB~wu³, AD+CB~2wL, or AB+CD~log2. Each is much larger than wu.

Consequently

\[
F_3\sim2wu,\qquad H_0+F_3\sim2wu.
\tag{14}
\]

If the exact fine partition is not Q0, the fine total-risk ratio is at least

\[
\frac{H_0+m_L}{H_0+F_4}\sim\frac{u}{1+2\log2}.
\tag{15}
\]

If the fine partition is Q0, its exact coarse partition merges two of its four cells. The six coarse costs are

\[
\begin{array}{c|c}
\text{merged fine cells}&\text{coarse distortion}\\\hline
A,EF&D(AEF)+D(CD)\sim ws\\
A,CD&D(ACD)+D(EF)\sim wL\\
A,B&D(AB)+D(EF)+D(CD)\sim\log2\\
EF,CD&D(EFCD)\sim ws\\
EF,B&D(EFB)+D(CD)\sim vL\\
CD,B&D(BCD)+D(EF)\sim wL.
\end{array}
\]

The least compatible coarse distortion is asymptotic to ws; its total-risk ratio is asymptotic to u/2. Since log2>1/2, 1/(1+2log2)<1/2. Every hierarchy therefore has price at least (1−o(1))u/(1+2log2).

Conversely use coarse A|EFC|DB and fine A|EF|C|DB. Their distortions are asymptotic to 2wu and wu respectively. The coarse total-risk ratio tends to one, and the fine total-risk ratio is asymptotic to u/(1+2log2). Thus this family has

\[
\rho_{\mathrm{total}}(X_L)\sim\frac{L^{1/4}}{1+2\log2}.
\tag{16}
\]

The at-most formulation has the same minimum: first refine a fine partition within its coarse cells to four cells, then split coarse cells along unions of fine cells to three cells. Both costs weakly decrease and nesting persists. Thus the comparison covers all unrestricted deterministic hierarchies, not only contiguous ones.

This proves a divergent total-risk family with minimum mass gamma=w, but it does not determine the full worst-case order of T_6(gamma). The inherited O(sqrt(log(1/gamma))) upper bound and the present Omega(log(1/gamma)^(1/4)) lower bound leave a real gap.
