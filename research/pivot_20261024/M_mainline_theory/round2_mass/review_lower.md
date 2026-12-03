# Independent adversarial check of the four-heavy/two-rare lower family

Reviewer: `m2_upper`. This is an analytic review with no numerical runs. The configuration was supplied by the parent; the estimates and exhaustive hierarchy argument below were independently derived. I find the family valid and sufficient for a matching square-root-logarithmic lower bound.

## 1. Realizable six-state source

Let w=gamma=e^(−L), let ell=log 2, and set

\[
\delta=\sqrt{\ell/L},\qquad
\eta=wL^2,\qquad c=(1-2w)/4.
\]

There are four heavy states, of mass c each, with posteriors

\[
t_A=w^2,\quad t_E=\eta,\quad
t_F=\eta+w^2,\quad t_B=1-w^2,
\]

and two rare states, each of mass w, with posteriors

\[
t_C=\delta,\qquad t_D=1-\delta.
\]

For all sufficiently large L, the strict order is

\[
0<t_A<t_E<t_F<t_C<t_D<t_B<1.
\]

The masses sum to 4c+2w=1, and c≥w as soon as w≤1/6. Hence these are genuinely six distinct binary posteriors satisfying the specified minimum-mass constraint, with no change of loss or label alphabet. The construction is provided for every sufficiently small gamma, not just a subsequence.

Write h(t)=−t log t−(1−t)log(1−t), and for any cell U use its original-mass Shannon excess cost

\[
D(U)=p_Uh(t_U)-\sum_{i\in U}p_i h(t_i).
\]

All o(1) statements below are as L→infinity. They are uniform over the explicitly finite list of cells/pairs used in the argument.

## 2. Pair estimates, with uniform bounds near the moving anchors

### The two exceptional inexpensive pairs

The rare pair is exact:

\[
D(CD)=2w[\ell-h(\delta)]\sim2w\ell.
\tag{L1}
\]

For EF, the second derivative of the negative entropy on [eta,eta+w²] is bounded by 1/[eta(1−eta−w²)]. The equal-mass Jensen bound therefore gives

\[
0\le D(EF)\le
\frac{c w^4}{4\eta(1-\eta-w^2)}
=O(w^3/L^2)=o(w).
\tag{L2}
\]

This bound uses the actual Shannon curvature, with no affine replacement of the generator.

### Every heavy–rare pair is expensive enough

For a left heavy posterior theta in {w²,eta,eta+w²}, let t be delta or 1−delta and let m=(c theta+w t)/(c+w). Since c stays bounded below by a positive constant,

\[
m\le\theta+w/c\le K wL^2
\]

for a fixed constant K and all sufficiently large L. The centroid KL identity and nonnegativity of the heavy contribution yield

\[
\begin{aligned}
D(\{\theta,t\})
&\ge w\,\operatorname{kl}(t,m)\\
&\ge w\{t\log(1/m)-h(t)\}\\
&\ge w\{t[L-2\log L-\log K]-h(\delta)\}.
\end{aligned}
\tag{L3}
\]

Here h(t)=h(delta) for both possible rare posteriors. Since t≥delta and

\[
h(\delta)=O(\delta\log L)=o(\delta L),
\]

(L3) implies, uniformly for all six left-heavy/rare pairs,

\[
D(\{\theta,t\})\ge(1-o(1))w\delta L.
\tag{L4}
\]

For the right heavy state B, reflection t↦1−t gives the same result for BC and BD. Thus (L4) covers all eight heavy–rare pairs. It does not approximate the large Bayes entropy of E or F and therefore avoids an uncontrolled cancellation in a Taylor expansion at the moving anchor.

The two pairs used for the coarse benchmark have the sharper equivalences

\[
D(AC)\sim w\delta L,\qquad D(BD)\sim w\delta L.
\tag{L5}
\]

For completeness, only the upper bound needs an extra argument. For AC let m=(c w²+w delta)/(c+w). The entropy bound h(m)≤m[log(1/m)+1] and nonnegativity of the subtracted entropies give

\[
D(AC)\le(c w^2+w\delta)[\log(1/m)+1].
\]

Since m≥w delta/(c+w),

\[
\log(1/m)\le L+\log((c+w)/\delta)=L+O(\log L).
\]

Also w²=o(w delta). This proves the desired upper asymptotic, and (L4) provides the lower one. BD follows by reflection.

### Foreign heavy pairs cannot be used cheaply

The five heavy pairs other than EF are AE, AF, AB, EB, FB. Let a=w² and b=eta (or eta+w²). For equal masses c, as a/b→0 and b→0,

\[
\frac{D(\{a,b\})}{cb}
=(1+r)\log\frac{2}{1+r}+r\log r+o(1)
\longrightarrow\ell,
\qquad r=a/b.
\]

This follows directly from h(u)=u log(1/u)+u+O(u²); the log(1/b) terms and linear terms cancel algebraically. Therefore

\[
D(AE)\sim c\eta\ell,\qquad D(AF)\sim c\eta\ell,
\]

both of order wL². Each of AB, EB, FB tends to the positive constant ell/2 because both masses tend to 1/4 and their posteriors tend to 0 and 1. Consequently

\[
\min\{D(AE),D(AF),D(AB),D(EB),D(FB)\}\gg wL.
\tag{L6}
\]

In particular every pair other than EF and CD has cost at least (1−o(1))w delta L.

## 3. Complete fine-level dichotomy

Define the canonical four-cell partition

\[
Q_0=A\mid EF\mid CD\mid B.
\]

Its distortion is D(Q_0)∼2w ell by (L1)–(L2), so

\[
\mathrm{OPT}_4\le(1+o(1))2w\ell.
\tag{L7}
\]

Any exact four-cell partition of six states has deficit two: it consists of a triple and three singletons, or two disjoint pairs and two singletons. More directly, if every nonsingleton cell contained only the two permitted pair edges EF and CD, its cells could only be EF, CD and singletons. Deficit two then forces Q_0 exactly. Thus **every other** four-cell partition contains a pair other than EF or CD.

For original weights, D(U)≥D(V) whenever V⊆U, by the Jensen aggregation identity. Hence every noncanonical exact fine partition Q satisfies

\[
D(Q)\ge(1-o(1))w\delta L,
\qquad
\frac{D(Q)}{\mathrm{OPT}_4}
\ge(1-o(1))\frac{\delta L}{2\ell}.
\tag{L8}
\]

This argument includes arbitrary noncontiguous cells. It also shows that Q_0 is the unique fine flat optimum for sufficiently large L, since delta L→infinity, though uniqueness is not needed for the lower bound.

## 4. Every compatible coarse partition for Q_0 is expensive

At exact capacities (3,4), a coarse partition compatible with Q_0 is obtained by merging one pair of its four blocks. There are exactly six possibilities.

- Merging A with EF gives a cell containing AE; merging A with B contains AB; merging EF with B contains EB. Each costs much more than wL by (L6).
- The remaining three choices merge CD with A, EF, or B. Treat CD as a block of mass 2w and posterior 1/2, preserving its nonnegative internal distortion. The A block has mass c and posterior w². The EF block has mass 2c and posterior eta+w²/2. For either left block, its merged centroid m is at most K' wL². Its between-block Jensen gap is therefore at least

\[
2w\operatorname{kl}(1/2,m)
\ge2w\{\tfrac12\log(1/m)-\ell\}
\ge w[L-2\log L-O(1)]
=(1-o(1))wL.
\tag{L9}
\]

  Merging with B is the reflected version. Including the unchanged other fine-cell costs and the internal CD/EF costs cannot lower the bound.

Thus **all** exact three-cell coarsenings P of Q_0 satisfy

\[
D(P)\ge(1-o(1))wL.
\tag{L10}
\]

Meanwhile, AC|BD|EF is a feasible coarse partition, so (L2) and (L5) imply

\[
\mathrm{OPT}_3\le(1+o(1))2w\delta L.
\tag{L11}
\]

Consequently every hierarchy with canonical fine level has coarse ratio at least

\[
\frac{D(P)}{\mathrm{OPT}_3}\ge(1-o(1))\frac1{2\delta}.
\tag{L12}
\]

No claim about the exact identity of the coarse optimum is necessary: an upper bound on its denominator is the direction needed for a hierarchy lower bound.

## 5. At-most capacities and the final lower bound

Any admissible hierarchy with coarse capacity at most three and fine capacity at most four can be refined, with weakly smaller costs, to exact capacities three and four. First refine the fine level within the existing coarse cells until it has four cells. Then split coarse cells along unions of fine cells until it has three cells. This preserves refinement and decreases neither cell count beyond its cap; both distortions weakly decrease. Therefore a lower bound for every exact hierarchy is also a lower bound for all at-most hierarchies.

Every exact hierarchy falls under (L8) or (L12), so

\[
\rho(X_L)\ge(1-o(1))
\min\left\{\frac{\delta L}{2\ell},\frac1{2\delta}\right\}.
\]

With delta²=ell/L, the two quantities agree. The family gives

\[
\rho(X_L)\ge(1-o(1))\frac{\sqrt L}{2\sqrt{\log2}},
\qquad
\liminf_{\gamma\downarrow0}
\frac{R_6(\gamma)}{\sqrt{\log(1/\gamma)}}
\ge\frac1{2\sqrt{\log2}}.
\tag{L13}
\]

Together with the independently derived upper bound in `upper_draft.md`, this closes the order as Theta(sqrt(log(1/gamma))). It does not identify the sharp leading constant.

## Why the padding objection is actually addressed

The added heavy pair EF is not tiny-mass padding. Its joint mass stays near 1/2, its internal cost is o(w), and merging it with the neighboring heavy A costs order eta=wL², which is much larger than the hard coarsening scale wL. At the same time log(1/eta)=L−2log L preserves the leading rare-to-anchor KL cost w delta L. These two inequalities are compatible, and are the reason the extra cluster cannot provide an inexpensive escape.

More conceptually, an anchor location eta=w a_L has the required two-sided window when a_L/L→infinity and log a_L=o(L). The chosen a_L=L² is an explicit convenient instance. The EF gap w² makes its internal distortion negligible. This scale separation must be proved; arbitrary new tiny masses or arbitrary anchor locations would not suffice.

## Alternative three-heavy/three-rare family

The other lower-bound agent reports a variant with three heavy anchors and a pooled rare triple. Its counting mechanism is consistent: a noncanonical fine partition necessarily contains an anchor pair or anchor–rare pair; the rare triple has limiting mean 1/3, making every compatible coarse merge pay order wL. Its proposed benchmark constants give the weaker coefficient 1/[2 sqrt(log(27/4))]. I have not independently checked that draft's full arithmetic; the complete independent review above concerns the four-heavy/two-rare family only.

## Follow-up: independent check of the stronger family equivalence

After finishing the preceding argument, I read `independent_draft.md` in full. Its stronger claims OPT_3~2w delta L and rho_family~sqrt(L)/(2sqrt(log2)) are also supported:

- At exact coarse capacity three, the only block-size types are a four-point block, a triple plus a pair, or three pairs. A four-point block either contains a foreign heavy pair or is EFCD; both cost much more than w delta L.
- Among triples avoiding foreign heavy pairs, only EFC costs order w delta L; EFD and every heavy-plus-CD triple cost order wL. The cheapest complementary pair for EFC is BD, with cost asymptotic to w delta L. Thus the triple-plus-pair minimum is asymptotic to 2w delta L.
- Three-pair partitions avoiding a foreign heavy pair must contain EF. The residual four-state matchings have costs asymptotic to 2w delta L, 2wL, or a positive constant. This proves the coarse flat lower scale matching (L11).
- The actual hierarchy AC|BD|EF, refined to A|C|BD|EF, has coarse ratio tending to one and fine ratio asymptotic to delta L/(2log2). This supplies the reverse bound for the price of this specific family.

I checked the pair expansion and centroid-correction identity in that draft, including the distinction between applying the quadratic KL remainder at eta=wL² and using direct entropy expansion at epsilon=w². The complete finite candidate lists permit uniform o(1) statements.

Its warning about total risk is also correct: H(Y|X)~(1/2)wL³, due to the two heavy near-zero states E,F. This dominates all distortions in the displayed feasible hierarchy. The family's total-risk hierarchy price therefore tends to one. The six-state lower bound is an excess-risk result and cannot be stated with total-risk denominators.
