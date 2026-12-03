# R20 author appendix: an uncapped physical chord batch

Author /root/r20_uncapped_exchange. This is a collaborating author's proof, not a formal review. The earlier actual derivation is preserved unchanged in DEVELOPMENT_UNCAPPED_EXCHANGE_01.md.

## 1. Statement and exact limitation

For every finite uniform original source in the frozen R20 domain, fix an actual exact continuous a-cell optimum P, where 2<=a<b<=N-1. There is an exact continuous b-cell target Q and one actual a-to-b batch such that:

\[
 R(P_{a+j})\le
 (1-j/(b-a))U_a+(j/(b-a))U_b,
 \quad j=0,\ldots,b-a,                              \tag{1}
\]
and
\[
 M_{\rm batch}\le
 \frac1{2N}\sum_{\text{chains }e}(q_{e,r_e}-q_{e,0})
 \le\frac12\sum_{\text{changed blocks }B}\beta_B
 \le\frac12.                                      \tag{2}
\]
Here beta_B=(|B|-2)/N is the original mass of the nonextreme atoms of a changed block; every changed block has at least two atoms. The first bound in (2) is a certificate for the actual performed E routes, not merely an unexecuted endpoint injection.

The batch starts with the given P and its current permanent token identities. It performs exactly b-a stages, each with real adjacent E actions followed by exactly one S. Its final state is the actual exact Q, inherited by any later batch. No bound on cell lengths is assumed at any point, and arbitrarily long Q runs are allowed. Every repeated crossing in a later batch is charged again.

This is an unconditional physical and risk-certified batch theorem. It does not bound the number of needed batches, prove a from-capacity-2 entropy envelope, or by itself settle either full R20 endpoint. A schedule whose endpoint chords approximate the original value curve can use this lemma, but all schedule, prefix and repeated-motion costs still need a uniform bound.

## 2. Original values and strict ordered interval Monge geometry

Use original uniform masses throughout. Write
\[
 c(u,v)=\frac{v-u}{N}h\left(\frac1{v-u}\sum_{u<i\le v}x_i\right),
 \quad 0\le u<v\le N.
\]
For s<u<v<t,
\[
 c(s,t)+c(u,v)>c(s,v)+c(u,t).                      \tag{3}
\]

For a direct proof, the three nonempty successive blocks have means alpha<beta<gamma and positive original masses A,B,C. Set
\[
 \Psi(r,tau)=(B+rA+tau C)
 h\left(\frac{B\beta+rA\alpha+tau C\gamma}{B+rA+tau C}\right).
\]
For r,tau in [0,1], its mean z is strictly between alpha and gamma, and
\[
 \partial_r\partial_{tau}\Psi
 =\frac{AC}{B+rA+tau C}
 h''(z)(\alpha-z)(\gamma-z)>0.
\]
Integration over the unit square proves (3). This is an analytic identity; the continuous mass variables are not physical splitting of the original atoms.

The original unrestricted at-most-k U_k equals an exact continuous optimum. Fix the reports of an arbitrary original optimum. Bernoulli cross-entropy losses are affine in the ordered posterior x, with slopes ordered by report. Their lower envelope admits an interval-valued minimum assignment. Refitting cannot increase risk. If fewer than k nonempty cells remained while k<=N, a nonsingleton cell could be split with a strict decrease by strict concavity and the distinct source values. Thus an exact continuous representative exists for every k. No restricted strategy benchmark replaces U_k.

For an interval B of n atoms, let V_B(j) be its exact-j continuous minimum, using original unnormalized masses, 1<=j<=n. It is discretely convex:
\[
 2V_B(j)\le V_B(j-1)+V_B(j+1).                    \tag{4}
\]
Take optimal paths with j-1 and j+1 edges. A strictly nested edge pair can be uncrossed by (3), exchanging suffixes. The combined risk decreases and the combined edge count stays 2j. The sum of squared integer edge lengths decreases by 2(u-s)(t-v)>0, so uncrossing terminates. Vertex multiplicities are preserved, including all common vertices. Between consecutive common vertices in the terminal pair, exclusive vertices alternate colors; otherwise another nested pair exists. Local edge counts therefore differ by at most one. There is an even number of odd-difference blocks, since the total is 2j. Exchanging complete subpaths and orienting half each way yields two j-edge paths with no larger combined risk, proving (4).

This is the accepted unbounded convexity mechanism, included here to make the endpoint selection self-contained. It is a comparison argument, not a physical execution.

## 3. Compatible target for one fixed actual P

Choose Q among exact b-cell continuous optima to maximize the number of common cuts with the fixed P. The class is finite and nonempty. Include 0,N as common endpoints. On every block B between consecutive common endpoints, let p_B,q_B be local cell counts. Each endpoint restriction realizes V_B at its count; otherwise replacing it by a better local partition would improve the original global optimum.

Every block satisfies q_B>=p_B, and equality means the restrictions are identical and hence p_B=q_B=1. Here are the details needed to preserve the actual current state.

If B is a deficit block and C a surplus block, put g_B(j)=V_B(j-1)-V_B(j). Global optimality under the opposite one-cell transfers and local convexity imply
\[
 g_B(q_B+1)\ge g_B(p_B)\ge
 g_C(p_C+1)\ge g_C(q_C)\ge g_B(q_B+1).             \tag{5}
\]
All counts lie between the respective known feasible local counts. Thus every comparison is equality. Transfer a Q cell from C into B at zero risk cost, retaining all original common endpoints. Repeat until B reaches count p_B; sufficient surplus remains because total surplus minus total deficit is always b-a>0. Replace the restriction in B by the actual P restriction. The original common cuts remain and an internal P cut absent from the originally selected Q is gained, contradicting maximal overlap. If an intermediate transfer had already gained a common cut, that itself would have given the same contradiction. Equal-count different restrictions are ruled out by the direct replacement.

Consequently changed blocks have
\[
 d_B=q_B-p_B\ge1,\qquad \sum_Bd_B=b-a.             \tag{6}
\]
These endpoint comparisons do not change the actual P or install a free model.

Inside a changed block write its two path vertices
\[
 l=v_0<\cdots<v_p=r,\qquad l=w_0<\cdots<w_q=r,
 \quad d=q-p>0,
\]
with no common internal cuts. In the spatial word write P at v_i and Q at w_j. The height walk adds one for Q and subtracts one for P. It starts at zero and ends at d.

A consecutive QQ or PP is a defect, with center height just after its first letter. For a QQ defect v_i<w_j<w_(j+1)<v_(i+1), the height is h=j-i. Uncrossing and suffix exchange gives paths of counts q-h,p+h with smaller combined risk. A PP defect has the same unordered counts. If h<=0 or h>=d, those feasible counts are at least as separated as p,q with equal sum, so (4) says their optimal combined value is at least V_B(p)+V_B(q). This contradicts strict decrease. Thus
\[
 0<h<d                                                    \tag{7}
\]
for every defect.

A QQ defect followed by a PP defect of equal center height is also impossible. If their indices satisfy j-i=ell-k, uncross both nested pairs simultaneously and exchange the middle portions. The resulting paths have counts
\[
 p+(\ell-k)-(j-i)=p,\qquad q+(j-i)-(\ell-k)=q
\]
and strictly lower combined risk. Their middle portions can have zero edges, but all new edges point right and both paths remain valid. This contradicts exact local optimality.

If a PP defect of height h existed, consider the first earlier arrival at h+1 and the last visit to h-1 before it. The two subsequent steps must be QQ at height h, giving the forbidden equal-height pair. Thus there is no PP. A word starting P forces a QQ at height zero; a word ending P forces a QQ at height d. Both violate (7). The changed word therefore starts Q, ends Q, and has no PP.

There is no assertion that QQQ is absent. Long runs of Q cuts are the central new issue addressed below.

## 4. Chains, mixed outputs and one mathematical refinement

Split the changed word between every QQ pair, even in a long run. The resulting tasks are alternating chains
\[
 q_0<p_1<q_1<\cdots<p_r<q_r,\qquad r\ge0.          \tag{8}
\]
Each has one more Q than P, so there are d_B chains in its block and d=b-a globally. A long run of Q cuts gives several consecutive r=0 tasks. Their chain spans are single points, not omitted stages.

For a task subset S, define a mixed partition P(S) by retaining common cuts, retaining all old P cuts of unprocessed chains, and using all Q cuts of processed chains. It has a+|S| cells. The cuts are distinct ordered original gaps, so every mixed state is a genuine continuous partition; its cells can be arbitrarily long. P(empty)=P and P(all)=Q.

Introduce a different object for mathematical comparison only. Let
\[
 A(S)=P_{\rm cuts}\ \cup\!
 \bigcup_{e\in S}Q_e,\qquad
 H(S)=R(A(S)),                                      \tag{9}
\]
where Q_e is the set of target cuts in chain e, and R of a cut set is the true partition risk. A(S) is the common refinement retaining ALL original P cuts, even those from processed chains.

Neither A(S) nor H(S) is an extra resident model, a free physical refinement, or an actual state of the proposed batch. H is an offline scalar comparison whose source reads, risk evaluation and storage are accounted separately. Actual execution will be given in Section 7.

## 5. Supermodularity without a bound on interaction order

First, true interval risk is supermodular in its inserted-cut set. If an absent cut t currently lies between neighbors l<t<r, its split gain is
\[
 \Delta(l,r;t)=c(l,r)-c(l,t)-c(t,r).                \tag{10}
\]
If the left neighbor moves to l' with l<l'<t, then
\[
 \Delta(l,r;t)-\Delta(l',r;t)
 =c(l,r)+c(l',t)-c(l,t)-c(l',r)\ge0                \tag{11}
\]
by (3). Moving the right neighbor inward to r', t<r'<r, likewise gives
\[
 \Delta(l,r;t)-\Delta(l,r';t)
 =c(l,r)+c(t,r')-c(l,r')-c(t,r)\ge0.               \tag{12}
\]
Equality covers unchanged neighbors. Therefore adding other cuts cannot increase the split gain. Equivalently, the risk's marginal change under insertion cannot decrease:
\[
 R(C\cup\{t\})-R(C)\le
 R(D\cup\{t\})-R(D)
 \quad(C\subseteq D,\ t\notin D).                 \tag{13}
\]

The Q_e are mutually disjoint and are disjoint from the old P cuts. For S contained in T, insert the cuts of a task e outside T in the same fixed internal order into A(S) and A(T). At every insertion the first current cut set is contained in the second, so (13) applies termwise. Thus H(S) in (9) is supermodular in its task set:
\[
 H(S\cup\{e\})-H(S)\le
 H(T\cup\{e\})-H(T).                              \tag{14}
\]
This proof allows an arbitrary number of task insertions in one large old cell. It does not reduce the interaction to a polynomial of degree two.

Now compare the refinement A(S) to the mixed state P(S). If task e is processed, its old cut p_i lies between consecutive target cuts q_(i-1),q_i of that chain. Both targets are already present in A(S). There is exactly one old P cut p_i in this interval, and no cut of any other chain can occur there. Hence the change in scalar risk when that old cut is omitted is precisely
\[
 c(q_{i-1},q_i)-c(q_{i-1},p_i)-c(p_i,q_i).
\]
Different such intervals are disjoint except for fixed boundary endpoints. The total is therefore
\[
 \tau_e=\sum_{i=1}^r
 \bigl[c(q_{i-1},q_i)-c(q_{i-1},p_i)-c(p_i,q_i)\bigr],
 \tag{15}
\]
independent of every other task's status. A zero-P task has tau_e=0. The exact identity is
\[
 \boxed{R(P(S))=H(S)+\sum_{e\in S}\tau_e.}          \tag{16}
\]

Omitting the old cut in (15)-(16) is only a mathematical comparison of partition risks. No token is actually deleted. The actual same-token relocation realizing this mixed geometry is Section 7.

Adding a unary set function preserves supermodularity, so (14)-(16) prove that R(P(S)) is supermodular for arbitrary old cell lengths. Consequently
\[
 G(S)=R(P)-R(P(S))
\]
is submodular. This common-refinement-plus-unary argument replaces the bounded shared-triple expansion from R19.

## 6. Current-gain ordering gives every intermediate chord bound

Let C=G(all)=U_a-U_b. For any processed S, add the remaining tasks in any comparison order. Submodularity bounds each later gain above by its marginal at S, so
\[
 \sum_{e\notin S}\bigl[G(S\cup\{e\})-G(S)\bigr]
 \ge C-G(S).                                      \tag{17}
\]
Choose a remaining task with greatest CURRENT gain. If |S|=j, its gain is at least (C-G(S))/(d-j). Induction gives
\[
 G(S_j)\ge jC/d.                                  \tag{18}
\]
Indeed the next lower bound is
\[
 \frac{d-j-1}{d-j}G(S_j)+\frac C{d-j},
\]
whose coefficient on the existing G is nonnegative, and substituting jC/d yields (j+1)C/d. At the last step the coefficient is zero and the exact endpoint is attained. No assumption that every candidate marginal is positive is needed.

Equation (18) is the chord-risk statement (1). The chosen task order is the order actually executed below. Current-gain selection and rejection are finite mathematical definitions, not a claim that their computational work is free.

## 7. Actual one-stage routes and localized crossed-mass accounting

At a chosen task (8), all current cuts belonging to other tasks lie strictly outside [q_0,q_r], whether those tasks are processed or not. All its old P tokens are still at p_i; none has moved earlier in this batch. Two routes are legal:

1. Left route: in increasing i move the same token p_i to q_(i-1) by an adjacent true E, then execute the stage's one S at q_r.
2. Right route: in decreasing i move token p_i to q_i by an adjacent true E, then execute S at q_0.

The alternating inequalities in (8) keep each destination strictly between current neighboring tokens. The stated move order ensures an internal neighbor already moved lies on the appropriate exterior side; all outside-task cuts remain outside the chain span. After these E actions the final target cut is absent and is strictly inside its current cell. If r=0 there are no moves and only one S. Arbitrarily many consecutive zero-P tasks remain legal in any chosen order.

Each E uses only the two cells adjacent to its old cut, truly merges them, and restores that same permanent token at its new gap. No token crosses another, no token is replaced and no boundary disappears for free. Both routes finish at the identical geometric P(S union {e}); they may differ in which target token was newly born, and those actual identities are inherited subsequently.

The exact route masses are
\[
 L_e=\frac1N\sum_{i=1}^r(p_i-q_{i-1}),\qquad
 R_e=\frac1N\sum_{i=1}^r(q_i-p_i),
\]
so
\[
 L_e+R_e=(q_r-q_0)/N.                             \tag{19}
\]
Choose the cheaper direction separately for each actual task. It does not change the mixed output or its current gain. Different chain spans are disjoint in spatial order, even when some are points. Within a changed block B=(l,r], all spans lie between its first and last exclusive Q cuts, themselves in [l+1,r-1]. Thus
\[
 \sum_{e\subset B}(q_{e,r_e}-q_{e,0})
 \le r-l-2.
\]
Every changed block has at least two atoms; in the two-atom case its only possible span is a point, so both sides are zero. Summing the cheaper-route fees proves (2). Distinct changed blocks are disjoint source intervals.

Each old token moves at most once in this batch. New S tokens are not moved again within it. In later batches every new crossing of any token is fully charged; the localized estimate is not a license to pay an atom only once over the full history.

The number of E actions in this batch is exactly the number of old P cuts lying in changed blocks, at most a-1. This is a local count only and does not assert a globally linear J bound, which is already known to fail generally.

## 8. Buffer service, original denominators and concatenation

Every task is one stage with new capacity K and q=K-1 complete cells before its E actions. The prescribed one-buffer lifecycle is
\[
 q,\ q+1,\ q+1,\ q,\ q-1,\ q,\ q,
\]
followed eventually by the single S to K cells. The maximum is K, within the unchanged allowance K+1. The argument does not store the comparison refinement as a resident model.

For every real E on adjacent old cells A,B and resulting A',B', report
\[
 R,\qquad
 R^-=R-r(A)-r(B)+r(A\cup B),\qquad
 R'=R-r(A)-r(B)+r(A')+r(B').
\]
Buffer creation serves the old state. Merge routing, release and new-report preparation serve the actual merged state. Resplit commitment serves the new state. S serves its old state until refinement commits, and then the refined state. Every completed output releases its temporary buffer. Initial P2 alone uses U2; all later stage entries and every transient use the original new-stage U_K, regardless of temporary cell count. No transient quality ceiling or J restriction is added.

A batch ends at the selected exact Q and its actual token geometry. This very Q can be the fixed P for any later batch. Thus any recursively selected exact anchor list admits one shared physical route with total mass at most the sum of the corresponding chain-span certificates, in particular at most half its number of batches.

If the original endpoint chord on [a,b] exceeds each U_k by at most delta, (1) yields R(P_k)<=U_k+delta. Choosing delta<=epsilon H0 certifies original (1+epsilon) quality. Exact endpoints avoid accumulated additive error between batches. Any future schedule using different allowances must establish its own same-history output certificates; this lemma does not optimize an unrelated path's budget.

Taking unit-capacity batches from a free exact P2 through N-1 directly proves nonemptiness of the original complete allowed class and a finite fully paid exact path. It uses exactly N-3 S actions. Its elementary mass bound (N-3)/2 is not a quarter-power theorem. A full positive endpoint must still bound all batches and repeated motion independently of N and source geometry.

## 9. Development, sources and remaining scientific gap

The actual early derivation is preserved in DEVELOPMENT_UNCAPPED_EXCHANGE_01.md. The abandoned direct extension was to treat long old cells as sums of the pairwise shared-triple interactions used in R19. Long Q runs produce arbitrary numbers of interacting tasks, so such a bounded-degree expansion is unjustified. The successful identity (16) handles those interactions via a genuine supermodular cut-refinement function plus a unary correction.

The original from-capacity-2 curve is not bounded here by the R19 small-cell envelope. No convenient initial cuts are installed freely, no restricted tree or quantization benchmark replaces U_k, and no weighted-to-uniform atom replication is made. This new lemma supplies an unconditional physical chord module, not the full uniform quarter-power conclusion or a negative all-history source.

Actual prior files read in full for this author derivation:
- research/pivot_20261024/R_paid_structural_recourse/round19_triple_cell_phase/AUTHOR_TRIPLE_EXCHANGE.md
- research/pivot_20261024/R_paid_structural_recourse/round6_single_halving_jump/COORDINATOR_ACCEPTANCE.json

The five current frozen files were also read in full and remain unchanged. The older geometry is included above as a self-contained supporting argument, not subjected to a second formal review. M70 and global controls were not read or changed.

Scientific numerical/source-instance/candidate evaluations, enumeration, parameter scans, simulation, training, external search, installation, payment and upload are all zero. Source access, exact optimum and maximum-overlap selection, common-refinement scalar evaluations, current-gain candidate evaluation and rejection, comparison precision, sorting, route choice, refits and risk reports, token records, routing writes, logs and storage are separate costs.

Live STOP was absent before intake and immediately before this first write. Only this appendix and the explicitly authorized current-round development snapshot were written. This is the actual first write of the appendix; it will remain unchanged until root has archived its actual bytes. No formal reviewer has been appointed or invoked by this author.
