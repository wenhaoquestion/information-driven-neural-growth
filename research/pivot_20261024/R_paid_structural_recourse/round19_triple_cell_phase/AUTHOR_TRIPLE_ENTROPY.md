# R19 author appendix: true triple entropy, finite curve envelope and one quarter-power schedule

Author: /root/r19_entropy_geometry. This is a collaborating author's derivation, not an independent formal review. It was written only after reading the five R19 frozen inputs and checking the live STOP path. It concerns the complete frozen triple-cell phase. No scientific numerical evaluation, instance enumeration, parameter scan, simulation, training, external search, installation, payment or upload was performed.

The contribution here is a self-contained passage from actual three-atom Jensen costs to an entropy envelope for the original value curve, followed by a finite schedule using the new fixed-current triple exchange interface. The exchange interface itself is proved in AUTHOR_TRIPLE_EXCHANGE.md and must be included in the sole formal review. General interval-value convexity and the finite chord-counting mechanism are supporting interfaces, already present in accepted earlier work; restating their proofs below is not claimed as separate new science.

## 1. Notation and required physical interface

All masses are 1/N, the posteriors satisfy 0<x_1<...<x_N<1, and h is binary entropy with natural logarithms. Write F=-h and
\[
 H_0=\frac1N\sum_i h(x_i)>0,\qquad
 k_0=\lceil N/3\rceil,\qquad D=N-1-k_0.
\]
For 0<=s<=D+1 define the mathematical value
\[
 f_s=U_{k_0+s}-H_0.
\]
Here f_{D+1}=U_N-H_0=0 is only a mathematical endpoint. The last physical output remains s=D, capacity N-1.

A real pair and a real triple have excesses
\[
 g(a,b)=F(a)+F(b)-2F((a+b)/2),\qquad
 T(a,b,c)=F(a)+F(b)+F(c)-3F((a+b+c)/3),
\]
and their original-source costs are respectively g/N and T/N. Let
\[
 w_i=g(x_i,x_{i+1})/N
\]
and let w_(t) denote their nonincreasing order statistics, with arbitrary fixed tie handling. The only imported quantitative source result is the accepted R17 inequality
\[
 w_{(t)}\le 8\pi^2H_0/t^3,\qquad t\ge2.                  \tag{1}
\]
There is no assertion about the largest weight.

The triple-exchange interface used below is the following precise statement.

From any fixed actual exact p-cell optimum with every cell of size at most three, and any larger capacity q<=N-1 admitting such an optimum, there is an exact q-cell target with that same size restriction, and one actual p-to-q batch. Every integer intermediate output k is continuous, has k cells, and has risk at most the linear interpolation of U_p and U_q. The batch uses exactly q-p S actions, one per stage, preserves and physically moves the old ordered tokens, has all E before the corresponding S, and costs at most 1/2 of original total mass. It ends at the target actual state, whose token identities and geometry are inherited by the next batch. Repeated later crossings are charged again.

This is not a free comparison or a replacement of the current state. The companion proof uses bounded-cell target uncrossing, a Q/P interlacing word, QQ interfaces lying inside old triples, supermodularity of the mixed-state risk, greedy current marginal gains, and the cheaper of two legal token routes on each disjoint chain. No arbitrary interval-weight realizability is assumed.

All uses of that interface in this appendix start at an exact, physically inherited, at-most-three-cell state. The frozen domain supplies the required exact representative at every target capacity.

## 2. Actual three-point excess is controlled by adjacent-pair excess

The needed estimate is
\[
 T(a,b,c)\le4\{g(a,b)+g(b,c)\},
 \qquad 0<a\le b\le c<1.                                \tag{2}
\]
Every argument uses the same real Bernoulli coordinates; no cell cost is freely specified.

First, the function
\[
 (z_1,z_2,z_3)\longmapsto
 \sum_j z_j\log z_j-S\log(S/3),\quad S=\sum_jz_j,
\]
is jointly convex on positive triples. Its Hessian is
\[
 \operatorname{diag}(1/z_j)-\mathbf1\mathbf1^\top/S,
\]
which is positive semidefinite because
\[
 (\sum_jv_j)^2\le(\sum_jz_j)(\sum_jv_j^2/z_j).
\]
Applying this once to the success coordinates and once to the failure coordinates proves joint convexity of T. Holding a,c fixed and interpolating b between them gives
\[
 T(a,b,c)\le \max\{T(a,a,c),T(a,c,c)\}.                    \tag{3}
\]

Let m=(2a+c)/3 and z=(a+c)/2=(3m+c)/4. Ordinary convexity of F implies 4F(z)<=3F(m)+F(c), and therefore
\[
 2g(a,c)-T(a,a,c)=F(c)+3F(m)-4F(z)\ge0.
\]
The other repeated endpoint follows by reversing the coordinates. Thus
\[
 T(a,b,c)\le2g(a,c).                                    \tag{4}
\]

For completeness, the required pair inequality also has a direct analytic proof. Set
\[
 \phi(u,v)=u\log u+v\log v-(u+v)\log((u+v)/2),\qquad u,v>0.
\]
Then
\[
 \phi(u,v)=
 \int_0^\infty
 \frac{(e^{-ut/2}-e^{-vt/2})^2}{t^2}\,dt.                 \tag{5}
\]
The integral converges: near zero its numerator is O(t^2), and at infinity positive u,v give exponential decay. Locally differentiating twice in u gives 1/u-1/(u+v), the same as the second derivative of phi. Both the value and the first derivative vanish at u=v, proving (5). These are identities and analytic limits, not numerical evaluations.

The identity g(a,c)=phi(a,c)+phi(1-a,1-c), together with the pointwise inequality (A+B)^2<=2(A^2+B^2), gives
\[
 g(a,c)\le2\{g(a,b)+g(b,c)\}.                             \tag{6}
\]
Combining (4) and (6) proves (2). Positivity for distinct coordinates follows from strict convexity of F.

Equation (2) is deliberately a coarse estimate. Its role is to connect true triple costs to the already accepted pair rank tail. It does not identify a triple cost with two independent pair weights.

## 3. The original optimal curve has a uniform entropy envelope

Choose an exact at-most-three-cell representative P of U_{k0}, as supplied by the frozen premise. Fix an integer 1<=s<=D+1. Consider all of the globally largest s pair-weight gaps. Insert each of these gaps that is not already a boundary of P; this uses at most s cuts. If fewer than s cuts have been added, add any other previously absent gaps until exactly s have been added. There are N-k0>=s initially absent gaps, so this is possible.

The resulting comparison partition has k0+s cells and is a refinement of P. Every cell still has at most three atoms, and none of its internal gaps belongs to the selected global top s. Its TOTAL risk minus H0 is, by (2) and the pair/singleton cases, at most
\[
 4\sum_{\text{remaining internal gaps }i}w_i
 \le4\sum_{t>s}w_{(t)}.
\]
Original optimality therefore gives
\[
 0\le f_s
 \le4\sum_{t>s}w_{(t)}
 \le32\pi^2H_0\sum_{t=s+1}^{\infty}t^{-3}
 \le\frac{16\pi^2H_0}{s^2},\qquad s\ge1.                 \tag{7}
\]
The final inequality follows by integration of x^(-3) over [s,infinity). All ranks used from (1) are at least 2.

This comparison does not purport to install a free partition in the actual history. It only bounds the original optimum. The actual construction later uses the fixed-current batch interface. In fact, only the at-most-three representative at k0 is needed to prove (7); the all-capacity premise is needed separately for the physical batch targets.

## 4. Supporting fact: finite discrete convexity of original U_k

Here is a self-contained proof of the needed value-curve interface. It also explains why no spatial convexity of the adjacent pair weights is being imposed.

For any nonempty ordered block A, write r(A)=m_A h(mean_A). If A is wholly to the left of B, define its merge excess
\[
 J(A,B)=r(A\cup B)-r(A)-r(B).
\]
With A fixed, increasing the mass of B at a fixed mean b cannot decrease J. Indeed, if A has mass a_0 and mean a, B has mass b_0, and z is the merged mean, the mass derivative equals
\[
 h(z)+(b-z)h'(z)-h(b)\ge0
\]
by concavity. Increasing b while a<=b cannot decrease J either: its derivative is b_0[h'(z)-h'(b)]>=0. Appending a block C to the right of B increases both its mass and its mean. Hence
\[
 r(A\cup B\cup C)+r(B)
 \ge r(A\cup B)+r(B\cup C).                              \tag{8}
\]
The empty-middle case follows directly from concavity. This is the needed Monge inequality for real interval costs.

Original at-most-k optima admit exact continuous representatives: fix the reports of an original optimum, assign each ordered x to a report of minimum cross-entropy loss, and refit. Cross-entropy is affine in x, with ordered single-crossing slopes, so an interval assignment can be selected without increasing risk. If fewer than k nonempty cells remained for k<N, a cell with at least two distinct posteriors could be split and strict concavity would decrease risk, contradicting optimality.

Take exact continuous optima with k-1 and k+1 cells, and cut lists
\[
 0=A_0<\cdots<A_{k-1}=N,\qquad
 0=B_0<\cdots<B_{k+1}=N.
\]
The sequence e_i=B_{i+1}-A_i, 0<=i<=k-1, starts positive and ends negative. If some internal e_i is zero, exchange the two suffixes at that common boundary; this produces two k-cell partitions with the same combined cost.

Otherwise there is an i with e_i>0 and e_{i+1}<0. Thus
\[
 A_i<B_{i+1}<B_{i+2}<A_{i+1}.
\]
The A cell contains the displayed B cell. Exchange their nested intervals for the two crossing intervals with cut endpoints (A_i,B_{i+2}) and (B_{i+1},A_{i+1}), and exchange suffixes. Each new partition has exactly k cells. Inequality (8) says their combined cost is no larger. Consequently
\[
 2U_k\le U_{k-1}+U_{k+1}.                               \tag{9}
\]
This argument is a mathematical comparison, not a legal free state change. Its new crossing cells are no longer than the old outer cell, which is also useful in bounded-cell uncrossing, but the physical batches are supplied by the companion proof.

It follows that f_s decreases and is discretely convex. Set
\[
 d_s=f_s-f_{s+1}\ge0.
\]
The d_s are nonincreasing. Strict positivity holds before the all-singleton mathematical endpoint, but the counting proof needs only nonnegativity.

For even a>=2 in the index range of the differences,
\[
 \frac a2 d_a
 \le\sum_{j=a/2}^{a-1}d_j
 =f_{a/2}-f_a
 \le f_{a/2}.
\]
Using (7),
\[
 d_a\le \frac{128\pi^2H_0}{a^3}.                         \tag{10}
\]

## 5. Finite maximal-chord count

Let f be any decreasing discrete convex sequence on integer indices [a,b], with b>a. For u<v let E(u,v) be the maximum, over integer t in [u,v], of the linear chord from (u,f_u) to (v,f_v) minus f_t. A unit interval has E=0.

Fix delta>0. Starting at u=a, select the farthest v<=b with E(u,v)<=delta, then restart from that endpoint and continue until b. This finite definition makes no assumption that every longer chord error is monotone. It only uses the fact that if a chosen endpoint v<b is not final, its immediate extension v+1 is inadmissible.

For interior t, the chord gap is exactly
\[
 \frac{(t-u)(v-t)}{v-u}
 \left[
 \frac{f_u-f_t}{t-u}
 -
 \frac{f_t-f_v}{v-t}
 \right].
\]
The bracket is nonnegative and at most d_u-d_{v-1}. Therefore
\[
 E(u,v)\le\frac{v-u}{4}(d_u-d_{v-1}).                   \tag{11}
\]
For a nonfinal accepted interval [u,v] of length ell=v-u, rejection of [u,v+1] gives
\[
 \delta<\frac{\ell+1}{4}(d_u-d_v)
 \le\frac{\ell}{2}(d_u-d_v).                            \tag{12}
\]
If there are m accepted intervals, the nonfinal lengths sum to at most b-a. Their slope drops telescope and sum to at most d_a-d_{b-1}. Applying Cauchy-Schwarz to (12) gives
\[
 m\le1+
 \sqrt{\frac{(b-a)(d_a-d_{b-1})}{2\delta}}.              \tag{13}
\]
For m=1 the formula is immediate; the proof also covers flat slopes, unit intervals and a truncated final interval.

Now put delta=epsilon H0. For an even a>=2 and b=min(2a,D)>a, (10) and (13) imply
\[
 m_a\le1+\frac{8\pi}{a\sqrt{\epsilon}}.                  \tag{14}
\]
Every chosen interval is implemented by one actual batch from its actual exact starting state to an exact endpoint. At an intermediate index s, the batch interface and E<=delta imply
\[
 R(P_{k0+s})\le U_{k0+s}+\epsilon H_0
 \le(1+\epsilon)U_{k0+s}.                               \tag{15}
\]
The inequality concerns every completed intermediate output, not just anchors. The construction actually uses this fixed tolerance; there is no minimization of a certificate for a different history.

## 6. One physical schedule and the absolute constant 9

Put
\[
 \alpha=\epsilon^{-1/4}>1,\qquad
 B=4\pi\alpha^2,\qquad
 T=2\lceil\sqrt{5\pi}\,\alpha\rceil.                     \tag{16}
\]
T is a positive even integer.

Start at the actual chosen exact at-most-three-cell state at k0. For the first min(T,D) tail stages, use one exact unit-capacity batch per stage. These stages have total E mass at most min(T,D)/2, and every output is exact. If D<=T, stop at N-1.

Otherwise the current actual exact anchor is a=T<D. If a>=B, go directly to the S-only ending below. If a<B, use the finite chord decomposition on [a,min(2a,D)], implementing each accepted chord as its own physical batch. At the end of a full band, the actual endpoint is exact and its permanent token identities are inherited. Double a and continue while a<B and a<D. If D is reached, stop. Every nonempty band starts at an even a; no missing half-index or auxiliary physical output is used.

If an actual exact anchor a>=B is reached before D, (7) gives f_a<=epsilon H0. Thereafter refine any nontrivial current cell with the stage's single S and perform no E, stopping at capacity N-1. Risk cannot increase under refinement, so at every such output
\[
 R\le H_0+\epsilon H_0\le(1+\epsilon)U_k.
\]
The construction never outputs capacity N. If T>=B, the same ending applies immediately after the initial exact stages.

Let L be the number of nonempty dyadic bands used. For B/T>1,
\[
 L\le\lceil\log_2(B/T)\rceil\le B/T,
\]
while L=0 if B/T<=1. The last inequality follows from m<=2^(m-1) for integers m>=1 and 2^(m-1)<B/T whenever m is that ceiling. The reciprocal starting indices satisfy
\[
 \sum_{\text{used bands}}1/a\le2/T.
\]
Using (14) and mass at most 1/2 for each implemented chord,
\[
 M_{\rm tail}
 \le\frac T2+\frac L2+
      4\pi\alpha^2\sum_{\text{used bands}}1/a
 \le\frac T2+\frac{10\pi\alpha^2}{T}.                    \tag{17}
\]
If there are no bands, or D<=T, these expressions only overestimate the actual mass.

Since T>=2 sqrt(5pi) alpha and T/2<=sqrt(5pi) alpha+1,
\[
 M_{\rm tail}
 \le[1+2\sqrt{5\pi}]\,\epsilon^{-1/4}
 <9\,\epsilon^{-1/4}.                                  \tag{18}
\]
The strict coarse constant uses the elementary inequality pi<22/7<16/5. No numerical estimate of any scientific source or candidate is involved.

All N modulo 3 are included because only k0=ceil(N/3) and D=N-1-k0 enter the schedule. For N=5 and N=6, k0=2 and D is respectively 2 or 3; the initial exact-stage branch covers them directly. Their prefix is empty with exact fee zero. For k0>=3, the same actual prefix interface used in the main manuscript installs the selected k0 exact state from one free exact P2, with finite separately charged mass less than (k0-2)(k0-1)/2. This appendix neither treats that prefix as free nor claims a quarter-power prefix bound.

## 7. Physical and quantifier boundary

All calls to the batch lemma start at the actual exact endpoint just reached. Outputs between anchors are the mixed states generated by that same batch. Later batches inherit actual permanent tokens and pay later repeated crossings. The prefix and tail therefore belong to one original complete history; no unrelated paths or error budgets are spliced.

The only free initial state is one qualified P2. Tail S count is D=N-1-k0; the separately executed prefix contributes k0-2 S actions, so full S=N-3. Each nontrivial E is the original adjacent true merge/resplit, with old, merged and resplit risks reported by the original formulas. Buffer creation serves the old state; merge routing and releases serve the true merged state; resplit commitment serves the new state. All later states use the original new-stage U_K, while initial P2 uses U2. E-before-S allows the one-buffer witness W<=K, within the unchanged W<=K+1 class. No instantaneous risk ceiling or J restriction is introduced.

The original infimum remains over every qualified complete history, every qualified inherited k0 state and every allowed approximate output, including larger cells. The proof chooses one small-cell witness; it does not restrict that infimum. Thus (18), once combined with the companion batch proof and actual prefix, bounds the unchanged nu and excludes its normalized divergence on the entire frozen domain. It does not resolve general complete-history quarter-power or square-root bounds, general static bounds, arbitrary-source absence of the representative premise, or neural-training performance.

Source reads, optimum and candidate selection, rejected chord endpoints, exact comparisons and precision, sorting and route selection, refitting, risk reports, token records, routing writes, logs and storage are separate obligations. No existence theorem here makes those operations free or computationally efficient.

## 8. Actual source access and provenance

The five R19 frozen files were read in full and not modified. The only prior scientific file actually opened by this author was:

research/pivot_20261024/R_paid_structural_recourse/round17_uniform_arbitrary_geometry/COORDINATOR_ACCEPTANCE.json

Its accepted universal adjacent-pair rank tail is precisely (1), with its t>=2 restriction. The file was read in full. No prior proof or formal review was reopened. R18/R5 background supplied in the parent discussion identifies already accepted supporting mechanisms; all analytic identities used here apart from (1) are proved above, and the R19 physical exchange is explicitly delegated to its separate current author proof. M69 and global control files were not read or changed.

This is the author's actual first write. Root must archive its actual bytes before any future revision. The author does not amend it after notifying root until that archive is confirmed. Only the current R19 directory was written. This author has not commissioned or conducted a formal review.
