# M8: the sharp order for one six-state 2/3/4/5 total-risk hierarchy

P09-M8-ALL-LEVELS, 2026-10-25. This is the main result for the scope in
CONTINUE19_FULL_HIERARCHY_JOINT_RESOURCE_ZH.md. All logarithms are natural.
All risks include the original conditional-entropy baseline. Every upper
construction below is one deterministic hierarchy with the same three-cell
partition used by its coarse and fine parts.

## 1. Statement

There are six original atoms with masses p_i >= gamma > 0 summing to one,
and distinct posterior probabilities t_i in (0,1). Thus 0 < gamma <= 1/6.
For a nonempty cell S, write

\[
m_S=\sum_{i\in S}p_i,\qquad
x_S=m_S^{-1}\sum_{i\in S}p_it_i,\qquad
R(S)=m_Sh(x_S),
\]

where h(x)=-x log x-(1-x) log(1-x). For a partition P, put

\[
R(P)=\sum_{S\in P}R(S),\qquad
H_0=\sum_i p_i h(t_i),\qquad
U_k=\min_{|P|\le k}R(P).
\]

The minimum defining U_k permits arbitrary noncontiguous deterministic
cells. Define

\[
\tau_{2345}=\min_{P_5\preceq P_4\preceq P_3\preceq P_2}
\max_{k=2,3,4,5}\frac{R(P_k)}{U_k},
\qquad |P_k|\le k,
\tag{1}
\]

where X preceq Y means that X refines Y. The four denominators are the
four separate flat TOTAL-risk minima for this same source. None is replaced
by an excess risk or by a restricted refinement optimum.

Set

\[
L=\log(1/\gamma),\qquad
D_L=1+\frac{L+1}{\log2},\qquad
A_L=\sqrt{D_L},\qquad
B_L=\frac{1+\sqrt{L+1}}{\log2}.
\tag{2}
\]

**Theorem.** Every source in this model admits a single exact 2/3/4/5
chain satisfying

\[
\boxed{\tau_{2345}\le B_L.}\tag{3}
\]

There is an explicit family of six distinct interior posteriors, with
minimum mass exactly gamma, for which

\[
\boxed{\tau_{2345}\ge
\left(\frac{1}{4\sqrt{\log2}}+o(1)\right)\sqrt L.}\tag{4}
\]

Consequently, if W_6(gamma) is the supremum of (1) over the specified
six-state sources with minimum mass at least gamma, then

\[
\boxed{W_6(\gamma)=\Theta\!\left(\sqrt{\log(1/\gamma)}\right)
\quad\text{as }\gamma\downarrow0.}\tag{5}
\]

The coefficient in (3) is an explicit sufficient bound, not a claim of
optimal constants. The theorem concerns this fixed six-state binary Shannon
model. It asserts neither an arbitrary-support extension nor a result about
neuron counts, training time, or neural-network performance.

## 2. Accepted inputs and elementary interfaces

Only the following old results are used as inputs; their previous proofs or
numerical certificates are not rerun.

1. A scalar Bernoulli flat optimum can be selected contiguous in the ordered
   posterior values. This is the accepted ordered-KL-report interface used
   in M7. A contiguous k-cell partition has k-1 cut positions.
2. The accepted Phase 4 stochastic hierarchy lower bound and stochastic-flat
   equivalence, precisely stated in Section 7 below.

The upper bound does not need M7's five-to-three greedy continuation lemma
or its flat-optimum compatibility classification. In particular, it does
not strengthen an already rejected requirement to retain exact flat-four
and flat-five optima simultaneously.

Refinement decreases total risk by concavity of h. Since all six posterior
values are distinct and all masses positive, a flat optimum at capacity
k <= 5 uses exactly k cells: a partition with fewer cells has a cell with
different posteriors that can be split with strictly smaller risk.

Every aggregate cell retains its original mass, at least gamma; all masses
in a subcollection sum to at most one. Aggregate posterior means need not
be distinct in the auxiliary lemmas. All auxiliary inequalities remain
valid when they coincide.

## 3. Coarsening by the two halves of the posterior interval

**Lemma 1 (half coarsening).** Let aggregate cells have positive interior
means, masses at least gamma, total mass at most one, and input entropy H.
Group them according to x <= 1/2 and x > 1/2. The resulting at-most-two
partition has risk at most D_L H.

To prove this, consider a nonempty subcollection whose means are all at
most b < 1. Let x_* be its maximum mean, M its total mass, and z its
total positive-label mass. Set s=log(1/x_*). Then

\[
H_{\rm group}\ge\sum_i m_ix_i\log(1/x_i)\ge zs,
\qquad z\ge\gamma x_*.
\]

Using -(1-y) log(1-y) <= y and M <= 1 gives

\[
\begin{aligned}
M h(z/M)
&\le z\{\log(M/z)+1\}\\
&\le z(L+s+1)\\
&\le\left(1+\frac{L+1}{s}\right)H_{\rm group}.
\end{aligned}\tag{6}
\]

For the left half, s >= log 2, so its coefficient is at most D_L.
Reflect x to 1-x for the right half and add the two inequalities.

If an exact-two partition is needed and only one half is occupied, split
the single group along whole input cells. The risk decreases. When another
partition must refine this exact-two partition, perform the split along
whole cells of that finer partition. This explicit choice preserves
compatibility and will be used below.

## 4. A complete chain when U3/U5 is small

Write

\[
a=U_2/U_3,\qquad b=U_3/U_4,\qquad c=U_4/U_5,
\qquad p=U_3/U_5=bc.
\tag{7}
\]

All these ratios are at least one.

**Lemma 2 (common-refinement bridge).** There is one complete chain with
price at most max(a,p), and another complete chain with price at most
max(D_L/a,p). Therefore

\[
\tau_{2345}\le
\min\{\max(a,p),\max(D_L/a,p)\}
\le\max\{A_L,p\}.
\tag{8}
\]

For the first chain, choose contiguous flat optima T_2 and Q_3. Their common
refinement W consists of their nonempty cell intersections. Its cut set is
the union of one and two cut positions, so

\[
3\le |W|\le4,\qquad W\preceq T_2,Q_3,
\qquad R(W)\le U_3.
\]

Insert an exact-three partition between T_2 and W. If W has four cells,
merge two W-cells lying inside the same T_2-cell; such a pair exists. If
W has three cells, use W itself. Use W at level four when it already has
four cells; otherwise split one mixed W-cell. Finally refine to five cells.
This constructs one chain with

\[
R_2=U_2,\qquad R_3\le U_2,
\qquad R_4\le U_3,\qquad R_5\le U_3.
\tag{9}
\]

Its price is at most max(a,p). In particular the finest bound is U3,
not the larger U2 scale.

For the second chain, retain a flat-three optimum, apply Lemma 1 to its
three aggregate cells to obtain an exact-two coarsening, and refine this
same three-cell partition to exact four and five cells. Then

\[
R_2\le D_LU_3,\quad R_3=U_3,\quad R_4,R_5\le U_3.
\]

Its price is at most max(D_L/a,p). Choosing between these two complete
chains proves (8), because min(a,D_L/a) <= sqrt(D_L). No levels are
selected independently and then asserted to nest.

In particular, p <= A_L implies tau2345 <= A_L.

## 5. A cheap merge inside one half of the posterior interval

This is the new local ingredient that closes the previously remaining
large-p regime.

**Lemma 3 (three cells in the same half).** Consider three aggregate cells
with ordered means x1 <= x2 <= x3 <= 1/2, masses at least gamma, and total
mass at most one. Some pair among them has merged total risk at most B_L
times the sum of that pair's two input entropies. The reflected statement
holds for three means greater than 1/2.

Put

\[
s=\sqrt{L+1},\qquad \alpha=e^{-s}.
\]

Since L >= log 6, alpha < 1/2. There are two cases.

* If x2 <= alpha, choose cells 1 and 2. Equation (6), whose maximum mean
  is now at most alpha, gives
  \[
  R(1\cup2)\le\left(1+\frac{L+1}{s}\right)
  [m_1h(x_1)+m_2h(x_2)]
  =(1+s)[m_1h(x_1)+m_2h(x_2)].
  \tag{10}
  \]
* If x2 > alpha, choose cells 2 and 3. Let M=m2+m3 and z=m2 x2+m3 x3.
  Their merged mean is at least alpha, while both original means are at
  most 1/2. Consequently
  \[
  R(2\cup3)=Mh(z/M)\le z\{\log(M/z)+1\}\le z(s+1),
  \]
  \[
  m_2h(x_2)+m_3h(x_3)\ge z\log2.
  \]
  Dividing proves the pair-total bound with coefficient (s+1)/log2=B_L.

The latter coefficient also dominates 1+s because log2 < 1. This proves
the lemma. It controls merged TOTAL risk, not merely a Jensen excess.

If the selected pair is part of a larger collection with entropy H,
merging only that pair produces total risk at most B_L H: its entropy
changes from H_pair to at most B_L H_pair, and the remaining nonnegative
entropy is unchanged. Thus

\[
H-H_{\rm pair}+R({\rm pair})\le B_L H.
\tag{11}
\]

## 6. A common two/three/four interface from five cells

**Lemma 4 (compatible half construction).** For any five aggregate cells
of total entropy H, masses at least gamma, and total mass at most one,
there is one exact 2/3/4/5 chain retaining those five cells at its finest
level, with

\[
\boxed{R_2,R_3\le D_LH,\qquad R_4\le B_LH,
\qquad R_5=H.}\tag{12}
\]

Among five cells, at least three have means in the same half of (0,1).
Apply Lemma 3 to three such cells, and merge its selected pair to obtain
an exact-four partition Q4. Equation (11) gives R(Q4) <= B_L H.

Let T2 be the half grouping of the ORIGINAL five cells. Its risk is at
most D_L H by Lemma 1. Since the selected pair was inside one half, Q4
refines T2. This compatibility is the essential new step.

If both halves are occupied, T2 already has exactly two cells. If only
one half is occupied, split its single cell into exactly two groups along
the four whole Q4-cells. This retains Q4-refines-T2 and only lowers the
coarse risk. In either case an exact-three partition can be inserted
between T2 and Q4: among four Q4-cells in two T2-cells, some two share
a T2-cell and can be merged. The inserted partition refines T2, so its
risk is also at most D_L H. This proves (12).

Crucially, the D_L bound is charged to the original H. We do not apply
Lemma 1 to the already merged Q4 entropy and incur a D_L B_L product.
The pair's same-half location permits using the original half grouping.

Apply Lemma 4 to any flat-five optimum of the original six-state source.
Here H=U5, with original aggregate masses still at least gamma. Dividing
the four risks in (12) by their actual flat denominators gives

\[
\frac{R_2}{U_2}\le\frac{D_L}{ap},\qquad
\frac{R_3}{U_3}\le\frac{D_L}{p},\qquad
\frac{R_4}{U_4}\le\frac{B_L}{c},\qquad
\frac{R_5}{U_5}=1.
\]

Thus this single chain has price at most

\[
\boxed{\max\{D_L/p,B_L/c,1\}.}\tag{13}
\]

For p >= A_L, (13) is at most max(A_L,B_L), since c >= 1. For
p <= A_L, Lemma 2 gives a complete chain of price at most A_L.
Finally B_L >= A_L: with s=sqrt(L+1), the numerator of B_L^2-D_L,
after multiplication by (log2)^2, is

\[
(1-\log2)s^2+2s+1-(\log2)^2>0.
\]

This proves the finite bound (3) for every 0 < gamma <= 1/6.

The upper proof covers arbitrary noncontiguous candidate hierarchies by
constructing admissible chains and comparing them with the unrestricted
flat minima. Contiguity is used only to choose the two flat inputs to
Lemma 2. The upper bound supplies exact capacities, and therefore also
applies to the requested at-most-capacity objective.

## 7. A lawful six-state lower bound

The full lower-interface proof is in `lower_interface.md`. The details
essential to avoiding an invalid padding argument are included here.

The accepted Phase 4 inputs, from
`phase4/publication/finite/manuscript/main.tex`, are `lem:flat`,
`prop:randomized`, and `lem:stoch-lower`, for its family `eq:parameters`.
They state that stochastic flat encoders cannot improve the deterministic
flat benchmark, and that every stochastic refinement X -> Z3 -> Z2 on
that four-state family satisfies

\[
\max_{k=2,3}\frac{H(Y\mid Z_k)}{R_k^*}
\ge\rho_{{\rm mix},L},\qquad
\rho_{{\rm mix},L}\sim\frac{\sqrt L}{4\sqrt{\log2}}.
\tag{14}
\]

These are previously accepted total-risk results; the old four-state
lower proof itself is not new M8 work.

Let

\[
w=e^{-L},\quad \varepsilon=w^2,\quad
\delta=\sqrt{\log2/L},\quad d=(1-2w)/2.
\]

The old masses are (d,w,w,d), with posteriors
(epsilon,delta,1-delta,1-epsilon), and R3* ~ 2w log2.
First split each heavy anchor into two equal copies. The six masses are

\[
(d/2,d/2,w,w,d/2,d/2),\tag{15}
\]

and the initially duplicated posteriors are

\[
(\varepsilon,\varepsilon,\delta,1-\delta,
1-\varepsilon,1-\varepsilon).
\tag{16}
\]

For every deterministic six-state nested 2/3 pair, averaging over the
conditional fair choice of anchor copy induces a stochastic old-source
encoder X -> Z3 followed by the deterministic coarse map Z3 -> Z2.
Both risks agree exactly with the induced old-source risks. Hence (14)
applies even when copies are assigned to different new cells.

The duplicated source's flat total minima satisfy

\[
U_k^{(0)}=R_k^*,\qquad k=2,3.\tag{17}
\]

Indeed, lifting an old deterministic partition proves <=. Every partition
of the copies induces a stochastic old-source flat encoder, so accepted
stochastic-flat equivalence proves >=. This checks the denominators as
well as the hierarchy risks.

To obtain six DISTINCT interior means, put zeta=w^4 and replace (16) by

\[
(\varepsilon-\zeta,\varepsilon+\zeta,\delta,1-\delta,
1-\varepsilon-\zeta,1-\varepsilon+\zeta).
\tag{18}
\]

For all sufficiently large L these are strictly ordered in (0,1), and the
minimum mass in (15) is exactly gamma=w. Along this perturbation every
cell mean lies in [epsilon/2,1-epsilon/2], where
|h'(x)| <= 2L+log2. Uniformly over EVERY partition P, including
noncontiguous and fewer-than-capacity partitions,

\[
|R^{(\zeta)}(P)-R^{(0)}(P)|
\le (2L+\log2)\sum_i p_i|t_i^{(\zeta)}-t_i^{(0)}|
\le E_L:=(2L+\log2)w^4.
\tag{19}
\]

The flat minima obey the same bound. Put

\[
r_L=E_L/U_3^{(0)}=O(Lw^3)\longrightarrow0.
\]

For every full six-state 2/3/4/5 chain, (14) selects one k in {2,3}
for its same unperturbed partitions. Equations (17)--(19) then give

\[
\max_{k=2,3,4,5}\frac{R^{(\zeta)}(P_k)}{U_k^{(\zeta)}}
\ge\frac{\rho_{{\rm mix},L}-r_L}{1+r_L}.
\tag{20}
\]

This proves (4) after minimizing over all chains. U4 and U5 remain the
perturbed six-state source's actual flat total minima; no four-state
replacement is made for them. Taking L=log(1/gamma) covers every
sufficiently small gamma, not only a subsequence. Equations (3) and (4)
therefore prove (5).

## 8. Other new results and failed restrictions

The main sharp-order proof is Sections 3--7. Additional results produced
before the short half-based construction are preserved with their proofs:

* `coarse_refine.md`: a full sqrt(D_L) bound for the class with no compatible
  flat-four/five optima, using the accepted M7 local exchange and new common
  refinements; simultaneous optimal internal refinements for a fixed 3+3
  partition; controlled internal refinements for shapes 1+5 and 2+4; and
  other sufficient compatible subclasses.
* `three_bridge.md`: the common-refinement bridge, a separate coarse/fine
  repair for a large first flat-risk ratio, and two exact failed
  restrictions. These auxiliary bounds are not required to close (5).
* `restriction_check.md`: an independent check of the five-aggregate
  fixed-first-merge obstruction, including an explicit unrestricted escape
  chain and a legal six-state extension. It prevents interpreting that
  restricted obstruction as a larger-order lower bound for (1).

Two failed restrictions are worth separating from the theorem. First,
retaining a specified globally cheapest first merge of five aggregates can
force every two-cell continuation to have risk omega(LH). The new Lemma 4
instead chooses a merge in one half, allowing a controlled loss at level
four. Second, insisting on an exactly optimal three-cell layer can force
its finest refinement price to exceed sqrt(L). The main proof only retains
flat three in the small-p branch where that retention is affordable; the
large-p branch constructs a different, jointly compatible three-cell layer.

The earlier D_L^(2/3) universal upper bound and the intermediate unresolved
compatible-bottom regime are superseded by (3). No such gap remains in
the fixed-six sharp-order statement. The auxiliary notes retain the search
history; their provisional open questions are not the final status.

## 9. Verification, cost, and the next question

The same-half lemma, all four risk ratios, the original-entropy accounting,
single-half exactification, and the finite B_L >= sqrt(D_L) comparison were
independently checked in `full_upper_check.md`. An independent presentation
of the upper construction is in `full_upper.md`. The lower interface checks
the copy-induced randomization, flat denominator identity, and uniform
distinct-posterior perturbation; it uses the already accepted stochastic
lower theorem only at its stated interface.
The final narrow review in `final_check.md` also verifies the source-supremum
quantifiers and the lower transfer as presented in this main document; no
blocking issue was found.

This round used pure analysis: zero numerical or training runs, zero
numerical runtime, no installation, payment, or upload. M1--M7 and their
certificates were not rerun or modified. All new artifacts are in
`round8_all_levels/`. Internal finite proof checks do not certify external
originality or discharge the project's separate final-verification and
literature-attribution obligations.

One next question stays within this same six-state total-risk model: can
the ratio

\[
\frac{\tau_{2345}}
{\max\{\tau_{23},\tau_{34},\tau_{45}\}}
\]

diverge as gamma tends to zero, where each adjacent-pair price is optimized
over its own two-level hierarchy? This asks whether requiring a common
middle layer has an unbounded cost beyond every individual adjacent
conflict. The present lower family already inherits a two/three conflict,
so the sharp worst-order theorem does not answer this source-by-source
question. It changes neither the support size nor the loss and is not a
search for the best constant. This is a future question only; no further
batch is started here.
