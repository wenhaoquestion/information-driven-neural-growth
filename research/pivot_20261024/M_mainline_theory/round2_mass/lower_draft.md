# A six-state Shannon lower family with three heavy anchors

Analytical derivation by `m2_lower`, P09-M2. No numerical experiment or old-result rerun was used. This is a genuine six-state construction for the fixed binary Shannon generator; it is not an invariance claim about padding a four-state source.

## Claim and explicit source

Let h(t)=−t log t−(1−t)log(1−t), and put

\[
K=3h(1/3)=\log(27/4),\qquad
w=\gamma,\quad L=\log(1/w),\quad
\delta=\sqrt{K/(4L)},\quad
\varepsilon=w^2,\quad \eta=wL^2,\quad
c=(1-3w)/3.
\]

For sufficiently large L, define the six-state source by

| State | posterior | mass |
|---|---:|---:|
| A | epsilon | c |
| E | eta | c |
| C | delta | w |
| D | 2 delta | w |
| F | 1−delta | w |
| B | 1−epsilon | c |

These are six distinct, interior, ordered posteriors because
epsilon < eta < delta < 2 delta < 1−delta < 1−epsilon eventually.
The masses sum to one and their minimum is exactly w=gamma. The constant
c is at least gamma whenever gamma≤1/6. Every binary label probability is
strictly positive. In particular this is an admissible source for the
stated R_6(gamma) envelope for all sufficiently small gamma.

Write F_3 for the flat optimum at **capacity three** and F_4 for the flat
optimum at **capacity four** in this note; subscripts here denote capacity,
not deficit. All costs are Jensen excess entropy, not total conditional
entropy. Then the deterministic unrestricted hierarchy price satisfies

\[
\liminf_{\gamma\downarrow0}
\frac{\rho^{3,4}(X_\gamma)}{\sqrt{\log(1/\gamma)}}
\ge \frac1{2\sqrt{\log(27/4)}}>0.
\tag{1}
\]

This is a lower-bound coefficient, not a claim that it is the exact
asymptotic coefficient of this family or of the global envelope.

## Why the third anchor does not become a cheap middle cluster

The added heavy anchor E has posterior eta=w L². It is exponentially close
to zero on the L scale, so absorbing a rare posterior delta or 1−delta
still costs order w delta L or w L. Nevertheless E is separated from A
enough that merging the two heavy anchors costs order w L², exceeding all
relevant rare-merge costs. These two properties are compatible: the heavy
anchor separation and the rare-label contrast live on different scales.

This is the feature missing from naive padding. A new heavy anchor at an
ordinary middle posterior would absorb the rare states for O(w) cost,
destroying the obstruction. A near-duplicate anchor separated much less
than w would itself furnish a cheap merge and release capacity. Neither
occurs at the scale eta=w L².

## Elementary cost facts

For a cell S, with original weights retained, write

\[
D(S)=m_S h(\bar t_S)-\sum_{i\in S}p_i h(t_i).
\]

For disjoint cells S,T, Jensen aggregation gives

\[
D(S\cup T)=D(S)+D(T)+J(m_S,m_T;\bar t_S,\bar t_T),
\]

where J is nonnegative. Consequently D(S)≤D(T) whenever S⊆T. This
subset monotonicity applies to arbitrary, including noncontiguous, cells.

The entropy expansion

\[
h(u)=u\log(1/u)+u+O(u^2),\qquad u\downarrow0,
\tag{2}
\]

has an absolute remainder bound on a fixed neighborhood of zero. In this
family delta is a fixed constant times L^(−1/2), so log(1/delta)=O(log L),
delta L→infinity, eta=o(delta), and epsilon=o(eta).

### Lemma 1: rare-to-anchor pair costs

Uniformly for q in [delta,1−delta] (and therefore for all three rare posteriors),

\[
J(c,w;\varepsilon,q)=(1+o(1))wqL,
\qquad J(c,w;\eta,q)=(1+o(1))wqL,
\tag{3}
\]

and by reflection

\[
J(c,w;1-\varepsilon,q)=(1+o(1))w(1-q)L.
\tag{4}
\]

**Proof for epsilon.** Let M=c+w and z=c epsilon+wq. The pair cost is
M h(z/M)−c h(epsilon)−w h(q). Here z=wq+O(w²), uniformly, since q≥delta.
Expansion (2) gives

\[
M h(z/M)
=wq\{L+\log(1/q)+\log M+1\}+O(w^2L),
\]

where the additional small-entropy remainder is also O(w²). The term
c h(epsilon)=O(w²L). The remaining terms after wqL are
O(wq log(1/q)+w h(q)+wq+w²L), which are o(wqL). For q near one the
same bound is even smaller relative to wqL. This proves the first part of
(3).

**Proof for eta.** Let m=(c eta+wq)/(c+w). The exact Bregman identity is

\[
J(c,w;\eta,q)
=w\operatorname{kl}(q,\eta)-(c+w)\operatorname{kl}(m,\eta).
\]

The elementary Bernoulli bound kl(v,u)≤(v−u)²/[u(1−u)] gives

\[
0\le(c+w)\operatorname{kl}(m,\eta)
\le\frac{w^2(q-\eta)^2}{(c+w)\eta(1-\eta)}
=O(w/L^2).
\]

Also

\[
\operatorname{kl}(q,\eta)
=q\{L-2\log L\}-h(q)+O(\eta).
\]

The error terms are o(qL), since q≥delta and h(q)/q≤log(1/q)+1≤log(1/delta)+1=O(log L).
The O(w/L²) correction is o(wqL). This proves the second assertion.
Reflection h(1−t)=h(t) proves (4), since the same interval is closed under reflection. All o(1) bounds can be chosen simultaneously. In particular,

\[
\min_{\substack{a\in\{A,E,B\}\\r\in\{C,D,F\}}}
D(ar)=(1+o(1))w\delta L.
\tag{5}
\]

### Lemma 2: anchor-to-anchor pair costs

The smallest anchor-pair cost satisfies

\[
D(AE)\sim \frac{\log2}{3}\,wL^2,
\qquad D(AB),D(EB)\longrightarrow\frac23\log2.
\tag{6}
\]

Indeed
D(AE)=c[2h((epsilon+eta)/2)−h(epsilon)−h(eta)]. Since epsilon=o(eta),
h(epsilon)=o(eta), and epsilon log(1/eta)=o(eta), replacing epsilon by zero
changes this expression by o(eta). Expansion (2) then gives
2h(eta/2)−h(eta)=eta log2+O(eta²). The other two limits follow directly
from c→1/3 and their posterior limits 0 and 1.

Thus every cell containing two anchors has cost at least a constant times
wL²; in particular its cost is much larger than wL or w delta L.

## The two flat benchmarks

Let R={C,D,F} be the triple of rare states. Its cost is

\[
D(R)=w\left[3h\!\left(\frac{1+2\delta}{3}\right)
-2h(\delta)-h(2\delta)\right]
=(K+o(1))w.
\tag{7}
\]

Consider the fine partition

\[
Q_* = A\mid E\mid R\mid B.
\]

Every other partition with exactly four cells contains either two anchors
in one cell or an anchor together with a rare state. Otherwise all three
anchors would be singleton cells and the three rare states would have to
form the sole fourth cell, giving exactly Q*. By (5)–(6) and cell-cost
monotonicity, every such different fine partition has distortion at least
(1−o(1))w delta L, which is much larger than D(R)=O(w). Therefore Q* is
the unique fine flat optimum for all sufficiently large L, and

\[
F_4=(K+o(1))w.
\tag{8}
\]

For the coarse benchmark we only require an upper bound. The partition

\[
P_0=ACD\mid E\mid BF
\]

has three cells. The entropy expansion (2), applied to the first cell's
mass c+2w and positive-label mass c epsilon+3w delta, gives
D(ACD)=(3+o(1))w delta L. Equation (4) gives
D(BF)=(1+o(1))w delta L. Hence

\[
0<F_3\le D(P_0)=(4+o(1))w\delta L.
\tag{9}
\]

No claim about the exact identity or uniqueness of the coarse flat optimum
is needed below. The inequality direction in (9) is deliberate: an upper
bound for the denominator strengthens the lower bound for a hierarchy's
coarse ratio.

## Lower bound against every deterministic hierarchy

It suffices to consider hierarchies with exactly three and four cells.
Given any at-most-capacity hierarchy, first refine its fine partition
inside coarse cells to exactly four cells, then split coarse cells along
unions of those fine cells until there are exactly three coarse cells.
Both relevant costs weakly decrease and nesting is preserved. A lower bound
for every saturated hierarchy therefore also applies to every original
at-most-capacity hierarchy.

Let P,Q be any such exact hierarchy, with Q refining P.

**Case 1: Q differs from Q*.** The characterization preceding (8) and
(5)–(6) give

\[
\frac{D(Q)}{F_4}
\ge(1-o(1))\frac{\delta L}{K}.
\tag{10}
\]

This covers all noncontiguous fine partitions too: it only uses which
anchors and rare states share a cell, not their order.

**Case 2: Q=Q*.** A three-cell coarsening merges two of its four cells.
If it merges two anchors, (6) gives cost much larger than wL. Otherwise
it merges R with an anchor. If that anchor is A or E, the resulting cell
contains the far pair AF or EF, whose cost is (1+o(1))wL by (3). If the
anchor is B, it contains BC, whose cost is (1+o(1))wL by (4). Hence every
coarsening of Q* satisfies D(P)≥(1−o(1))wL. Together with (9),

\[
\frac{D(P)}{F_3}
\ge(1-o(1))\frac1{4\delta}.
\tag{11}
\]

Combining both cases and taking the minimum over all hierarchies,

\[
\rho^{3,4}(X_w)
\ge(1-o(1))\min\left\{\frac{\delta L}{K},\frac1{4\delta}\right\}.
\]

The chosen delta balances these two expressions, giving (1). In particular
R_6(gamma)=Omega(sqrt(log(1/gamma))). With a separately established uniform
O(sqrt(log(1/gamma))) upper bound, this closes the order as Theta.

## Scope and relation to the old four-state mechanism

The four-state family in Phase4 has two heavy endpoint anchors and two
rare states. Directly adding a generic fifth/sixth posterior can introduce
a cheap new cluster, as the Phase10 padding counterexample warns. Here
both the rare block and anchor architecture are changed: three heavy
anchors and three rare states, with one deliberately intermediate *scale*
eta=wL² but no ordinary middle anchor. The proof checks every fine
partition and every coarsening of the only cheap fine optimum. It does not
invoke any unproved preservation under padding.

The mechanism and entropy expansions build on the existing Phase4 rare
state argument. The six-state realization and the control of the extra
anchor must be presented as the specific new extension, not as a new
entropy identity, new loss, or an external originality certification.

No stochastic encoder assertion, total-risk denominator statement,
ordinary neural-network training guarantee, or optimal leading constant
has been proved here. The lower family is an asymptotic existence proof;
no floating search or numerical labels were used to establish it.
