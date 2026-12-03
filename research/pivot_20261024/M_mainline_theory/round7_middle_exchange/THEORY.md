# M7: the sharp order for one six-state hierarchy at capacities 3, 4, and 5

P09-M7-MIDDLE-EXCHANGE, 2026-10-25. All logarithms are natural.

## 1. Main theorem

Keep exactly six distinct interior binary posterior probabilities, source masses at least gamma summing to one, arbitrary noncontiguous deterministic partitions, and a single nested hierarchy at at-most capacities 3, 4, and 5. Each approximation denominator is the corresponding flat optimal **total** Shannon risk U3,U4,U5, including the original Bayes baseline. Let T345(gamma) be the supremum of the optimal three-level price over this source class.

Set

\[
L=\log(1/\gamma),\qquad \lambda=\log(L+1),\qquad
C=\frac{L+1}{\lambda},\qquad K=1+C.
\]

For every admissible \(0<\gamma\le1/6\),

\[
\boxed{\quad T345(\gamma)\le\sqrt{8K}
=\sqrt{8\left(1+\frac{L+1}{\log(L+1)}\right)}.\quad} \tag{1}
\]

Together with the accepted M4 lower bound inherited from the 3/4 subproblem, this proves

\[
\boxed{\quad T345(\gamma)=\Theta\!\left(
\sqrt{\frac{\log(1/\gamma)}{\log\log(1/\gamma)}}\right),
\qquad\gamma\downarrow0.\quad} \tag{2}
\]

Thus adding capacity five to the same hierarchy does not increase the worst-case growth order in this fixed six-state model. The proof does not join independently chosen pairwise hierarchies.

There are two complementary arguments. When flat-four and flat-five optima cannot be nested, a local exchange produces a suitable complete chain, with upper bound sqrt K. When they can be nested, a new five-aggregate lemma preserves their cheapest first merge and gives a compatible three-cell coarsening of risk at most 8K U5. Balancing the latter chain against a coarse-optimum chain gives (1).

The factor eight is not optimized. No optimal leading constant, normalized-envelope limit, other loss, random hierarchy, arbitrary-state-count sharp order, or training benefit is claimed. The accepted M4/M5/M6 results are used at their stated interfaces; no previous counterexample or certificate is re-audited.

## 2. Definitions and exact-capacity reduction

For original state i let its mass be p_i and posterior be t_i. Write

\[
h(x)=-x\log x-(1-x)\log(1-x),\quad
m_S=\sum_{i\in S}p_i,\quad
x_S=\frac{\sum_{i\in S}p_it_i}{m_S},\quad R(S)=m_Sh(x_S).
\]

For a partition Pi, R(Pi) is the sum of its cell risks. Its fixed baseline and excess are

\[
H_0=\sum_i p_i h(t_i),\qquad D(\Pi)=R(\Pi)-H_0\ge0.
\]

For each cell, expanding binary KL gives \(D(S)=\min_q\sum_{i\in S}p_i d(t_i\Vert q)\), minimized at its weighted mean x_S. This identity also justifies the report-assignment argument below.

Let \(U_k=\min_{|\Pi|\le k}R(\Pi)\). Then \(U_3\ge U_4\ge U_5>0\). The source's three-level price is

\[
\tau_{345}=\min_{\Pi_5\preceq\Pi_4\preceq\Pi_3,\ |\Pi_k|\le k}
\max_{k=3,4,5}\frac{R(\Pi_k)}{U_k}, \tag{3}
\]

where finer cells must be contained in coarser cells.

An arbitrary at-most chain can be changed to an exact 5/4/3 chain without increasing any risk: first split its finest cells until there are five; next split its middle cells along whole fine cells until there are four; finally split its coarse cells along whole middle cells until there are three. The six original atoms supply enough fine cells, and nesting is preserved at every step. Exact constructions therefore suffice for upper bounds, and this reduction also validates exact-capacity arguments about the optimum.

Every flat optimum at k<6 has exactly k nonempty cells: otherwise split the smallest-posterior atom from a nonsingleton cell. Its posterior differs from the mean of the remainder, so strict concavity strictly lowers risk. Define original pair gaps

\[
d_{ij}=R(\{i,j\})-p_i h(t_i)-p_jh(t_j),\qquad d_* =\min_{i<j}d_{ij}.
\]

An exact-five partition retains one pair, giving \(U_5=H_0+d_*\). A flat-five optimum refines a flat-four optimum if and only if some flat-four optimum contains a globally cheapest original pair. The accepted M6 interface also gives, for any exact-four Q, best five-refinement risk \(H_0+q(Q)\), where q(Q) is the cheapest pair contained in a Q-cell. It is not valid to replace q(Q) by d* without containment.

## 3. Entropy and coarsening inputs

For two aggregate cells define the Jensen merge gap

\[
J(a,b;x,y)=(a+b)h\!\left(\frac{ax+by}{a+b}\right)-ah(x)-bh(y).
\]

With binary KL d and weighted mean mu,

\[
J(a,b;x,y)=a d(x\Vert\mu)+b d(y\Vert\mu)
=\min_q[a d(x\Vert q)+b d(y\Vert q)]. \tag{4}
\]

In particular a gap can be bounded above by evaluating at either original report and below by either KL summand at mu. The elementary entropy inequalities are

\[
x\log(1/x)\le h(x)\le x[\log(1/x)+1],\qquad h(x)\le\log2.
\]

All aggregate masses retain their original scale and are at least gamma.

We use the accepted M5 four-cell lemma: among any four aggregate cells with mass sum at most one, a pair merge has increment at most C times their total entropy. Consequently a four-cell partition of risk V can be coarsened to three with risk at most KV.

We also use the accepted M6 threshold grouping: grouping aggregate means into

\[
\mathcal L=(0,t],\quad\mathcal M=(t,1-t),\quad\mathcal R=[1-t,1),
\qquad t=1/(L+1), \tag{5}
\]

gives a partition with at most three groups and risk at most K times the input risk. If needed, split groups along whole input cells to obtain exactly three.

The tail calculation behind these inputs also gives the following form needed for a new enlarged threshold. Suppose all means in a nonempty group are <=a0<1. Let x* be their largest mean, s=log(1/x*)>=log(1/a0), M their mass sum, z their label-one mass, and H_G their original aggregate entropy sum. Then z>=gamma x*, M<=1, merged risk<=z(L+s+1), and H_G>=zs. Hence

\[
R(G)-H_G\le\frac{L+1}{\log(1/a_0)}H_G. \tag{6}
\]

Reflection gives the right-tail form. For two cells in the middle interval in (5), their merge gap is at most C times their entropy sum, since h(x)>=h(t)>=1/C there. At a0=t, (6) has the same coefficient C. No normalization or posterior lower bound independent of gamma is introduced.

## 4. A local exchange when the two finest flat optima are incompatible

We prove only the local facts needed for this argument, rather than using the stronger M6 classification as an accepted black box.

### 4.1 A globally cheapest pair is adjacent

For ordered distinct means x<y<z with positive masses a,b,c, let q=(ax+cz)/(a+c). If y<=q, evaluation at report y gives

\[
J(a,b;x,y)\le a d(x\Vert y)\le a d(x\Vert q)<J(a,c;x,z).
\]

The report derivative \(\partial_r d(x\Vert r)=(r-x)/(r(1-r))\) proves the middle comparison. If y>=q, the reflected argument gives J(b,c;y,z)<J(a,c;x,z). Thus every cheapest original pair is adjacent in posterior order, regardless of the masses.

The same conclusion holds for a positive cheapest pair among aggregate means. If an aggregate minimum is zero, its selected endpoints have equal means and fall in the same threshold interval; such ties will be handled directly.

### 4.2 Endpoint removal and a strict triple inequality

For x<z and mu=(mx+nz)/(m+n),

\[
\partial_mJ=d(x\Vert\mu)>0,\quad
\partial_nJ=d(z\Vert\mu)>0,\quad
\partial_xJ=m[h'(\mu)-h'(x)]<0,\quad
\partial_zJ=n[h'(\mu)-h'(z)]>0.
\]

Thus increasing either mass or the endpoint separation increases the gap. Removing the first atom i1 from an ordered cell S={i1<...<ir} lowers its excess by

\[
D(S)-D(S\setminus\{i_1\})
=J(p_{i_1},m_{S\setminus\{i_1\}};t_{i_1},x_{S\setminus\{i_1\}})
\ge d_{i_1i_2}\ge d_*. \tag{7}
\]

The right-endpoint statement follows by reflection. For three distinct ordered atoms a<b<c, merging a,b first similarly gives

\[
D(abc)>d_{ab}+d_{bc}. \tag{8}
\]

### 4.3 Contiguous flat optima can be selected

Flat-optimal cells have different centroids. Otherwise merge two equal-centroid cells without changing risk and then perform a strict split, contradicting optimality at the original capacity. With the distinct optimal reports fixed, each atom must be assigned to a nearest report in KL; a strict improvement by reassignment would contradict optimality, even before refitting.

For q1<q2,

\[
d(t\Vert q_1)-d(t\Vert q_2)
=t\log(q_2/q_1)+(1-t)\log[(1-q_2)/(1-q_1)]
\]

is strictly increasing in t. Nearest-report assignments therefore cannot cross in posterior order. Ties occur only at a single boundary and do not create a crossing between distinct original posteriors. We may consequently select contiguous flat-three and flat-four optima. This is a construction fact; the admissible hierarchies remain unrestricted.

### 4.4 Flanking pairs give a complete-chain exchange

Suppose a flat-four optimum Q has two pairs ab and cd on four consecutive atoms a<b<c<d, with the globally cheapest pair e=bc joining their inner endpoints. The other two Q-cells are singletons. Put u=U3/U4 and v=U4/U5.

Choose a contiguous flat-three optimum P. If P already contains e, its optimal-five refinement retaining e is feasible. Insert any four-cell level between them. Its risk is at most U3, so this complete chain has price at most u.

Otherwise P cuts between b and c. If b is singleton, let T be the cell starting at c. Replace {b},T by {b,c},T\{c}. When T has at least two atoms, (7) shows the removal saves at least d*, while the new pair costs exactly d*. The replacement is thus another flat-three optimum containing e, reducing to the preceding branch. The symmetric singleton-c case is identical. If both were singleton, merge them and split an endpoint from a nonsingleton third cell; (7) gives the same comparison. In the contiguous flanking configuration this last subcase is unnecessary, but the comparison is valid.

If neither b nor c is singleton, the P-cell ending at b contains a, and the P-cell starting at c contains d. Both Q pairs therefore lie inside P-cells, so Q refines P. Keep these two flat optima and refine Q to five; its fine risk is at most U4. This second complete chain has price at most v.

We have proved the local bound

\[
\tau_{345}\le\max\{u,v\}. \tag{9}
\]

### 4.5 Absence of nested finest optima implies the flanking configuration

Suppose no flat-five optimum refines any flat-four optimum. Choose contiguous flat-four Q and any globally cheapest e. Then Q contains no globally cheapest pair.

If Q has one triple abc, adjacency of e implies it is disjoint from the triple or touches a triple endpoint. In the disjoint case, retain the cheaper adjacent triple pair of cost r and replace the triple by that pair and e. Equation (8) gives D(abc)>r+d*. If e touches endpoint a, replace the triple by e and bc; (8) gives D(abc)>d*+d_bc. Reflection treats endpoint c. Each replacement strictly improves a four-cell partition, a contradiction.

Thus Q has two pairs f,g. If e is disjoint from g, replace f by e and keep g. Since d*<=d_f this is also flat optimal, now containing e, again a contradiction to the assumption. The same holds if e is disjoint from f. Hence e meets both pairs; adjacency and contiguity force exactly the flanking configuration of Section 4.4. No uniqueness classification is needed.

Therefore (9) holds whenever the two finest flat optima cannot be nested. It implies the uniform sqrt K bound for that class after comparison with two accepted complete-chain constructions:

- If v>=sqrt K, retain a flat-five optimum and threshold-coarsen to three, inserting a compatible four-cell level. Both coarser risks are <=K U5, so the price is <=max(1,K/v)<=sqrt K.
- If v<sqrt K but u>=sqrt K, retain flat four, use M5 for its coarse merge, and refine to five. Its price is <=max(K/u,v)<=sqrt K.
- If both u,v<sqrt K, use (9).

Thus

\[
\boxed{\text{no nested flat-four/five optima}\quad\Longrightarrow\quad
\tau_{345}\le\sqrt K.} \tag{10}
\]

Every option is one deterministic chain.

## 5. Five aggregates: preserve a cheapest first merge and coarsen to three

**Lemma.** Let five aggregate cells have masses >=gamma summing to one and interior binary means, with total entropy H. Fix any pair e attaining their globally smallest merge gap, and let Q4 be the result of merging it. There is an exact-three coarsening P3 of this fixed Q4 such that

\[
\boxed{R(P_3)\le8KH.} \tag{11}
\]

This preserves the specified first merge, not just an independently selected four-cell partition. Aggregate means may be tied, and original memberships need not be contiguous.

**Small C.** If C<4, apply M5 to any four of the five input cells. Their entropy is at most H, and e is no more costly than the pair that lemma finds. Hence R(Q4)<=KH. A further M5 merge gives R(P3)<=K²H<5KH<=8KH. The new aggregate masses still meet the same floor.

Now assume C>=4 and use the three threshold intervals (5).

**Within-interval first merge.** If e lies in one interval, the threshold grouping already coarsens Q4 and costs at most KH. If fewer than three groups are nonempty, refine along Q4 cells to obtain exactly three without increasing risk.

**A disjoint same-interval pair.** Suppose e crosses intervals, but two of the other three cells belong to one interval. Call their pair f. Equation (6), or the middle-interval bound, gives J_f<=C H_f. Since e is cheapest, J_e<=J_f. Merging e and f leaves three cells with

\[
R(P_3)=H+J_e+J_f\le(1+2C)H\le2KH. \tag{12}
\]

**The only residual configuration.** The three cells outside e must now occupy three different intervals. A cross-interval minimum has positive gap and is adjacent by Section 4.1; it cannot join left and right across the remaining middle cell. By reflection and relabeling, the residual case is therefore

\[
x_1\le x_2\le t<x_3\le x_4<1-t\le x_5,
\qquad e=\{2,3\}. \tag{13}
\]

Zero-gap ties are already in the within-interval case. This classification exhausts all five-cell configurations.

### 5.1 Enlarge the threshold

Set

\[
\alpha=C^{-1/2},\qquad \sigma=\log(1/\alpha)=\tfrac12\log C.
\]

Then

\[
t\le\alpha\le1/2,\qquad
\sigma=\tfrac12(\lambda-\log\lambda)\ge\lambda/4,
\qquad\sigma\ge\log2. \tag{14}
\]

Indeed t<=alpha follows from lambda(L+1)>=2log2>1 for L>=1; alpha<=1/2 follows from C>=4. Finally log(lambda)<=lambda/2 for every lambda>0, since the minimum of lambda/2-log(lambda) is 1-log2 at lambda=2.

If x3<=alpha, all three means x1,x2,x3 are in the enlarged left tail. Merge cell 1 with the already retained pair 23. Applying (6) with a0=alpha gives

\[
R(123\mid4\mid5)
\le H+\frac{L+1}{\sigma}(H_1+H_2+H_3)
\le(1+4C)H\le4KH. \tag{15}
\]

If instead x4>=1-alpha, cells 4,5 are in the enlarged right tail. Cheapestness and (6) give

\[
J_{23}\le J_{45}\le4C(H_4+H_5).
\]

Merging 45 in addition to 23 therefore yields

\[
R(1\mid23\mid45)\le(1+8C)H\le8KH. \tag{16}
\]

### 5.2 The two remaining middle means have an entropy floor

Only

\[
\alpha<x_3\le x_4<1-\alpha
\]

remains. Let mu be the centroid of the fixed pair 23. Comparing that globally cheapest gap with the available pair 34 and evaluating the latter at x4 gives

\[
J_{23}\le J_{34}\le m_3 d(x_3\Vert x_4)\le m_3\sigma. \tag{17}
\]

Both x4 and 1-x4 exceed alpha, so their cross-entropy logarithms are bounded by sigma; dropping -h(x3) proves the last inequality.

The original gap contains a nonnegative KL contribution from cell 3:

\[
J_{23}\ge m_3d(x_3\Vert\mu)
\ge m_3[x_3\log(x_3/\mu)-x_3]. \tag{18}
\]

For the second step, use
\((1-x_3)\log((1-x_3)/(1-\mu))\ge(1-x_3)\log(1-x_3)\ge-x_3\).
Equations (17)–(18) imply

\[
\log(1/\mu)\le\log(1/x_3)+\sigma/x_3+1
\le\sigma+\sigma/\alpha+1. \tag{19}
\]

Also mu<=x3<=x4<1-alpha, so 1-mu>=alpha. Evaluate the merge of aggregate 23 with cell 4 at the report mu:

\[
\begin{aligned}
J_{23,4}
&\le m_4d(x_4\Vert\mu)\\
&\le m_4[\log(1/\mu)+\log(1/(1-\mu))]\\
&\le m_4[\sigma/\alpha+2\sigma+1]
\le 3m_4\sigma/\alpha.
\end{aligned} \tag{20}
\]

The last step uses alpha<=1/2 and sigma>=log2, which give 2sigma<=sigma/alpha and 1<=sigma/alpha. Since h(x4)>=h(alpha)>=alpha sigma,

\[
J_{23,4}\le3C H_4. \tag{21}
\]

Similarly h(x3)>=alpha sigma, so (17) gives
\(J_{23}\le H_3/\alpha\le C H_3\). The compatible partition 1|234|5 thus has

\[
R(1\mid234\mid5)=H+J_{23}+J_{23,4}
\le H+C H_3+3C H_4\le(1+3C)H\le3KH. \tag{22}
\]

All cases preserve the fixed first merge e and produce exactly three cells. Equations (12), (15), (16), and (22), together with the small-C case, prove (11). \(\square\)

The enlarged threshold is the new quantitative step. It either keeps a proposed triple in a sufficiently small tail, supplies a cheap disjoint pair in the opposite tail, or places both comparison means in an interval where their entropy controls the KL cost of the second merge.

## 6. Closing the complementary case and the general order

Suppose some flat-five optimum S refines a flat-four optimum Q. Exact capacities differ by one, so Q is obtained by a single pair merge among S's five aggregate cells. That merge must be globally cheapest among those five: otherwise a cheaper one would produce a strictly better original four-cell partition. This is different from requiring the original six-state cheapest pair to be preserved in every source.

Apply the lemma with H=R(S)=U5 and with precisely the merge producing Q. The resulting **single** chain has

\[
R(S)=U_5,\qquad R(Q)=U_4,\qquad R(P_3)\le8K U_5.
\]

Put p=U3/U5>=1. Its price is at most max(1,8K/p). A different complete chain retains a flat-three optimum and refines twice, giving price at most p. Selecting the better whole chain gives

\[
\tau_{345}\le\min\{p,\max(1,8K/p)\}\le\sqrt{8K}. \tag{23}
\]

The final inequality follows by using the first term if p<=sqrt(8K), and the second otherwise. Combined with the complementary bound (10), this proves the uniform finite-gamma upper bound (1). There is no unhandled 221/212/122 configuration or baseline-size condition.

For the lower side, every three-level chain restricts to an admissible 3/4 chain with the same U3,U4 denominators. Hence its price is at least the optimal 3/4 price. The accepted M4 family, with minimum mass exactly gamma=e^(-L), satisfies

\[
\tau_{34}(X_L)\sim\frac1{2+2\log2}\sqrt{L/\log L}.
\]

This is used as an established input only. Thus

\[
\liminf_{\gamma\downarrow0}\frac{T345(\gamma)}{\sqrt{L/\log L}}
\ge\frac1{2+2\log2},\qquad
\limsup_{\gamma\downarrow0}\frac{T345(\gamma)}{\sqrt{L/\log L}}
\le\sqrt8,
\]

because K~L/logL. This proves (2), without asserting a normalized limit or sharp constant.

## 7. Why retaining the original finest optimum is not a valid universal strategy

The initial fixed-pair route failed, and that failure is retained as a separate new result. It does not conflict with the complete theorem, whose incompatible-optima branch permits changing the finest partition.

One fixed analytic family is defined by

\[
w=e^{-L},\quad s=\sqrt L,\quad v=w e^s,\quad
\eta=e^{-s}/s,\quad\delta=2/s,\quad\varepsilon=w^2,
\quad a=(1-2v-2w)/2.
\]

The six ordered states A,E,C,D,F,B have masses (a,v,w,w,v,a) and posteriors
\((\varepsilon,\eta,\delta,1-\delta,1-\eta,1-\varepsilon)\).
Their minimum mass is gamma=w, and the posteriors are distinct and interior for large L. The complete analytic proof, including all fifteen original pair costs and all ten aggregate pair costs after fixing the unique minimum pair, is in [fixed_pair.md](fixed_pair.md). A separate derivation is in [restriction_adversary.md](restriction_adversary.md).

The decisive facts are

\[
H_0\sim2w,\quad
U_5\sim(2+2\log2)w,\quad
U_4\sim6w,\quad
(1+o(1))ws\le U_3\le(2+o(1))ws.
\]

CD is the unique cheapest original pair, with gap asymptotic to 2w log2. EC and DF each have gap asymptotic to 2w; every other original pair has gap at least (1+o(1))ws. This gives unique flat four Q=A|EC|DF|B and unique flat five S=A|E|CD|F|B. The latter has threshold counts 212 and outside-pair entropy fraction tending to 1/(1+log2)>0, so it belongs to the intended M7 residual class.

If S is fixed, its cheapest next merge costs asymptotically ws. A complete chain retaining it attains that middle scale with bounded coarse ratio, giving the exact restricted asymptotic

\[
\boxed{\tau_{345}^{\rm retain\ CD}\sim\sqrt L/6.} \tag{24}
\]

It exceeds O(sqrt K) by a factor of order sqrt(logL). Uniqueness means that selecting another globally cheapest original pair cannot help.

But the unrestricted chain

\[
A\mid EC\mid D\mid F\mid B
\preceq A\mid EC\mid DF\mid B
\preceq AEC\mid DF\mid B
\]

has fifth-level risk ratio tending to \(4/(2+2\log2)\), middle ratio one, and coarse ratio at most 3+o(1). Hence its full price is at most 3+o(1). A controlled replacement of the original finest pair repairs all levels at bounded cost.

This is a strict counterexample to a strategy restriction, not a new larger-order source lower bound. It explains why the theorem separates compatible and incompatible finest flat optima, instead of preserving the globally cheapest original pair in both branches. No tuning, padding, or numerical scan was used.

## 8. Scope, next question, and provenance

The fixed six-state, fixed binary Shannon, deterministic same-hierarchy 3/4/5 worst-case growth order is now closed. Noncontiguous cells, at-most capacities, original mass floors, and the three total-risk denominators were retained throughout. Absolute risks in the lower examples may still vanish; no nonvanishing loss or neural-network training advantage is implied.

One justified next question is to add **capacity two to the same six-state hierarchy**, evaluating capacities 2/3/4/5 simultaneously. The current theorem does not solve that problem: its extra coarse step has only three aggregate cells, outside the four-cell merge interface. The old four-state 2/3 theorem is not automatically a six-state same-hierarchy result. No additional construction, experiment, or research on that next question is begun here.

Provenance:

- M4 supplies the accepted lower-bound interface; M5 supplies its four-cell and tail estimates; M6 supplies threshold grouping and the exact refinement interfaces. These earlier results were not rerun or re-audited.
- [pair_repair.md](pair_repair.md) derives the necessary local exchange facts independently, without the unaccepted stronger uniqueness classification.
- [greedy_draft.md](greedy_draft.md) records the new enlarged-threshold five-aggregate proof. [greedy_check.md](greedy_check.md) and [greedy_independent.md](greedy_independent.md) independently check the residual classification, KL bounds, fixed-merge compatibility, and global theorem interface.
- [fixed_pair.md](fixed_pair.md) and [restriction_adversary.md](restriction_adversary.md) preserve the failed strategy's full analytic counterexample.
- Numerical and training runs: zero. No installation, payment, upload, old-certificate rerun, new user chat, or user-chat contact. Only round7_middle_exchange was written.
- Internal verification does not establish external originality or discharge the project's separate final verification obligations. No best-constant or broader-model result is claimed.
