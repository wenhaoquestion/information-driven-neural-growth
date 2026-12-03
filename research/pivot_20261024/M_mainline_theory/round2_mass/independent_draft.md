# A six-state Shannon family retaining the square-root logarithmic obstruction

P09-M2 analytical derivation by `m2_independent`. No numerical experiment was run. All earlier artifacts were read-only. The source is fixed binary Shannon throughout; no affine change of generator, extra labels, or tiny-mass padding argument is used.

## 1. Statement and probability law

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

and D(EFB) tends to 3c h(1/3), a positive constant. A cell's Jensen cost is at least the cost of any subset: splitting off the complement decomposes the original cost as the two within-cell costs plus a nonnegative merge gap. This subset monotonicity lets (7) control any cell containing a foreign heavy pair.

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

Set L=log(1/gamma). For every sufficiently small gamma the above source has exactly six distinct interior posteriors and minimum source mass gamma, proving (2) along the full limit, not just a sequence. Combined with any independently established O(sqrt(log(1/gamma))) six-state upper bound, this closes the deterministic excess-risk worst-case order as Theta(sqrt(log(1/gamma))).

The new macroscopic near-zero pair has substantial Bayes baseline. In fact

\[
H(Y\mid X)\sim2c\eta\log(1/\eta)\sim\tfrac12 wL^3.
\]

This dominates a=w sqrt(L log2). The displayed feasible hierarchy therefore has total-risk price tending to one. The proof is an excess-risk lower bound and cannot be advertised as the old four-state total-risk theorem extended to six states.

The old four-state mechanism and its asymptotic expansions are explicitly reused from `phase4/publication/finite/manuscript/main.tex`; the controlled extra-pair construction and the complete six-state partition analysis are the present derivation. `sharp_source_mass.tex` supplies an independently reusable upper-bound tool, not the lower result here. `phase10/research_20261007/manuscript/padding_counterexample.tex` explains why merely adding tiny masses would not suffice. No external priority claim is made.
