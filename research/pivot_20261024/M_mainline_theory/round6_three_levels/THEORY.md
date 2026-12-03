# M6: compatible three-level chains and a limitation of exact-middle arguments

P09-M6-THREE-LEVELS, 2026-10-25. All logarithms are natural. This batch proves two quantitative compatibility lemmas and a counterexample to a proposed stronger merge estimate. The uniform sharp order for three levels is **not** closed.

## 1. Results and scope

Keep the exact six-state binary Shannon model: distinct posteriors in (0,1), masses at least gamma summing to one, arbitrary noncontiguous deterministic partitions, and one nested chain at at-most capacities 3, 4, and 5. Let U_k be the flat optimal **total** risk at capacity k, including the Bayes baseline H0. Define

\[
\tau_{345}=\min_{\Pi_5\preceq\Pi_4\preceq\Pi_3,
\ |\Pi_k|\le k}\max_{k=3,4,5}\frac{R(\Pi_k)}{U_k}.
\]

Let T345(gamma) be its supremum over the stated source class. Write

\[
L=\log(1/\gamma),\quad \lambda=\log(L+1),\quad
t=\frac1{L+1},\quad C=\frac{L+1}{\lambda},\quad K=1+C.
\]

The coordinator supplied a threshold-coarsening argument and three-chain balance giving the improved general upper bound K^(2/3). The accepted M4 3/4 lower bound directly remains a lower bound for this stricter three-level objective. Thus the current general range is

\[
\boxed{
\Omega\!\left(\sqrt{\frac{L}{\log L}}\right)
\ \le T345(\gamma)\ \le
K^{2/3}=O\!\left(\left(\frac{L}{\log L}\right)^{2/3}\right).
} \tag{1}
\]

The new compatibility results proved below are:

1. For any globally cheapest original pair e, put
   \(B_e=\sum_{i\notin e}p_i h(t_i)\) and \(\beta_e=B_e/U_5\).
   One can construct a **single** chain with
   \[
   R_5=U_5,\qquad R_4\le U_5+CB_e,\qquad R_3\le KU_5.
   \]
   Consequently
   \[
   \boxed{\tau_{345}\le
   \max\{\sqrt K,[K(1+C\beta_e)]^{1/3}\}.} \tag{2}
   \]
   In particular, if \(\beta_e\le1/(\sqrt K+1)\), then \(\tau_{345}\le\sqrt K\).
2. If some flat-five optimum has at least three aggregate centroids in one of the intervals \((0,t],(t,1-t),[1-t,1)\), there is another compatible chain giving
   \[
   \boxed{\tau_{345}\le\max\{\sqrt K,1+b_L\}=O(\sqrt C),} \tag{3}
   \]
   where
   \[
   b_L=\max\left\{\tfrac12\sqrt{C(1+2/\lambda)},
   \frac{\lambda+2}{2\log2}\right\}=O(\sqrt C).
   \]
3. The attractive strengthening “some exact flat-four optimum Q has a coarsening increment at most a constant times C U5” is false. A fixed analytic family has unique Q with
   \(\Delta(Q)/(CU_5)\sim\log L/[4(2+2\log2)]\to\infty\), yet admits a three-level chain of price at most \(8/3+o(1)\). Thus retaining an exact middle optimum can introduce an artificial obstacle; a general solution must allow changing it.

No new larger-order lower bound is claimed. No numerical experiment, parameter sweep, or re-audit of M4/M5 occurred.

## 2. Risk notation, exact capacities, and eliminating the fifth level

For a cell S, let

\[
m_S=\sum_{i\in S}p_i,\qquad
x_S=\frac{\sum_{i\in S}p_it_i}{m_S},\qquad
R(S)=m_Sh(x_S),
\quad h(x)=-x\log x-(1-x)\log(1-x).
\]

Write \(H_0=\sum_i p_i h(t_i)\), \(D(S)=R(S)-\sum_{i\in S}p_i h(t_i)\), and \(d_{ij}=D(\{i,j\})\). Merging whole cells increases total risk by their Jensen gap; refining decreases it. Source masses and aggregate masses retain their original scale.

**Capacity saturation.** Exact 3/4/5 capacities lose nothing relative to the at-most problem. Starting with any at-most nested chain, first refine its finest level to exactly five cells, possible since there are six atoms. Next split middle cells along whole fine cells until there are exactly four middle cells. Finally split coarse cells along whole middle cells until there are exactly three coarse cells. Each stage preserves nesting, and each risk can only decrease. This order avoids having to cut an already chosen finer cell. The original distinct-interior assumption also ensures each flat optimum saturates its own capacity, by strict concavity after splitting off an extreme-posterior atom of a nonsingleton cell.

An exact-five partition of six atoms has exactly one nonsingleton cell, which is a pair. Therefore, if \(d_* =\min_{i<j}d_{ij}\),

\[
U_5=H_0+d_*.
\]

For an arbitrary exact-four partition Q, define

\[
q(Q)=\min_{\substack{i<j\\i,j\text{ in one Q-cell}}}d_{ij}.
\]

Its best exact-five refinement has total risk **exactly** H0+q(Q): keep a minimizing pair and split every other atom into a singleton. Conversely every five-cell refinement retains a pair lying in one Q-cell. Thus

\[
\boxed{
\tau_{345}=\min_{Q\preceq P,\ |Q|=4,\ |P|=3}
\max\left\{\frac{R(P)}{U_3},\frac{R(Q)}{U_4},
\frac{H_0+q(Q)}{U_5}\right\}.
} \tag{4}
\]

This exact interface was provided in COORDINATOR_ADDITION.md. It exposes the compatibility constraint; it does not replace q(Q) by the globally cheapest pair unless that pair lies in Q.

## 3. Threshold coarsening and the general K^(2/3) baseline

This subsection records the coordinator's new input with attribution. It is not counted as a separately discovered contribution of the subtask.

Given an aggregate partition, group its cells by centroid into the three intervals

\[
\mathcal L=(0,t],\qquad\mathcal M=(t,1-t),\qquad
\mathcal R=[1-t,1).
\]

Each aggregate mass is at least gamma and their sum is one. Let H_G denote the original entropy sum in one nonempty group G. For a left group let \(x_*\) be its largest mean, \(s=\log(1/x_*)\ge\lambda\), \(M=\sum_Gm_i\), and \(z=\sum_Gm_ix_i\). Then \(z\ge\gamma x_*\), \(M\le1\), and the M5 tail calculation gives

\[
R(G)\le z(L+s+1),\qquad H_G\ge zs,
\quad R(G)\le H_G+(L+1)z\le KH_G.
\]

Reflection handles the right group. In a middle group,

\[
R(G)\le M\log2\le\frac{\log2}{h(t)}H_G\le C H_G\le K H_G.
\]

Adding gives a coarsening to at most three groups with total risk at most K times the input risk. Empty groups are omitted. If needed, refine groups along whole input cells to obtain exactly three coarse cells without increasing risk. Compatible intermediate refinements can likewise be chosen along those whole cells.

Put \(u=U_3/U_4\ge1\), \(v=U_4/U_5\ge1\). Three complete chains give:

- preserve a flat-three optimum and refine twice: price at most uv;
- preserve a flat-four optimum, use accepted M5 for one coarsening and refine once: price at most max(K/u,v);
- preserve a flat-five optimum, threshold-coarsen to three, and insert a compatible four-cell level: price at most max(1,K/v), since the coarse ratio K/(uv) is no larger than K/v.

Their minimum is at most K^(2/3). If uv<=K^(2/3), use the first chain. Otherwise, if v>=K^(1/3), use the third. In the remaining case u>K^(1/3), and the second has both ratios at most K^(2/3). Each option is one deterministic chain; none stitches independent pairwise optimizers.

## 4. A compatible chain charged to baseline outside the cheapest pair

Fix a globally cheapest original pair e. Its flat-five partition Q5 consists of e and four original singleton atoms. Let

\[
B_e=\sum_{i\notin e}p_i h(t_i),\qquad
\beta_e=B_e/U_5\le H_0/U_5\le1.
\]

**Lemma 1.** There is an exact nested chain \(Q_5\preceq Q_4\preceq P_3\) such that

\[
R(Q_5)=U_5,\qquad R(Q_4)\le U_5+CB_e,\qquad
R(P_3)\le KU_5. \tag{5}
\]

**Proof.** Threshold-group the five cells of Q5 as in Section 3, obtaining P0 with at most three groups. The four original singleton atoms outside e occupy only three centroid intervals, so two, i and j, belong to the same interval. For two atoms in one tail interval, the M5 entropy subtraction gives
\(d_{ij}\le C[p_ih(t_i)+p_jh(t_j)]\). In the middle interval the same bound follows by bounding merged entropy by mass times log2 and using h(t)>=1/C. Thus

\[
d_{ij}\le C[p_ih(t_i)+p_jh(t_j)]\le CB_e. \tag{6}
\]

Merge this pair f={i,j} within Q5. Since f is disjoint from e, the new Q4 has two pairs e,f and two singletons. Since f lies entirely within one P0 group, Q4 refines that **same** P0. Its risk is

\[
R(Q_4)=H_0+d_*+d_{ij}=U_5+d_{ij}\le U_5+CB_e.
\]

If P0 has fewer than three cells, refine it along whole Q4 cells until there are three. Q4 has four cells, so this is possible and decreases risk while preserving both pairs. The resulting P3 has risk at most K U5 and is coarser than Q4. This proves (5). The within-group choice of f, not just its small cost, ensures compatibility. \(\square\)

One may replace B_e by the smaller quantity

\[
b_e=\min_{\substack{i,j\notin e\\t_i,t_j\text{ in one threshold interval}}}
\{p_i h(t_i)+p_jh(t_j)\};
\]

the eligible set is nonempty by the same counting argument. The simpler B_e version suffices below. If several globally cheapest pairs exist, the construction works for each and one may choose the smallest B_e.

The chain (5) has price at most

\[
\max\{1,(1+C\beta_e)/v,K/(uv)\}.
\]

Combining it with the first two chains of Section 3 gives

\[
\tau_{345}\le\min\{uv,\max(K/u,v),
\max(1,(1+C\beta_e)/v,K/(uv))\}. \tag{7}
\]

For completeness, set \(M=1+C\beta_e\in[1,K]\), \(p=uv\), and
\(A=\max\{\sqrt K,(KM)^{1/3}\}\). If p<=A, use the first chain. Otherwise K/p<K/A<=A. If v>=M/A, every ratio of the last chain is at most A. If v<M/A, then

\[
K/u=Kv/p<KM/A^2\le A,
\qquad v<M/A\le A,
\]

where M<=K<=A² was used. This proves (2).

The finite sufficient condition follows from

\[
\beta_e\le\frac1{\sqrt K+1}
\quad\Longrightarrow\quad
1+C\beta_e\le1+\frac{K-1}{\sqrt K+1}=\sqrt K.
\]

More generally \(\beta_e=O(K^{-1/2})\) gives \(\tau_{345}=O(\sqrt K)\). This is a source-sensitive upper result, not a lower bound on that subclass.

## 5. A compatible chain when one threshold group has three cells

Consider five aggregate cells of total entropy H and mass sum one, each mass at least gamma. Suppose at least three are in one threshold interval. We prove that a merge wholly within that interval costs at most b_L H, with b_L defined in Section 1.

**Three cells in a tail.** Order three left-tail means as \(x_1\le x_2\le x_3\le t\), let \(H_i=m_ih(x_i)\), and put \(s=\log(1/x_2)\ge\lambda\). The accepted M5 tail estimate gives

\[
J_{12}\le\frac{L+1}{s}(H_1+H_2). \tag{8}
\]

Evaluating the second merge at the report x2, and using \(-\log(1-x_2)\le2x_2\), gives

\[
J_{23}\le m_3 d(x_3\Vert x_2)
\le m_3x_3(s+2)
\le\frac{s+2}{\lambda}H_3. \tag{9}
\]

The last step uses \(h(x_3)\ge x_3\log(1/x_3)\ge\lambda x_3\). Taking the geometric mean of (8)–(9) and then using \(\sqrt{(H_1+H_2)H_3}\le(H_1+H_2+H_3)/2\) yields

\[
\min(J_{12},J_{23})\le
\tfrac12\sqrt{C(1+2/\lambda)}(H_1+H_2+H_3). \tag{10}
\]

Reflection proves the right-tail version. Tied means give zero gaps and cause no problem.

**Three cells in the middle.** Two of the three means lie in one closed half interval. By reflection take \(t<x\le y\le1/2\), with respective masses a,b. Evaluating at x gives

\[
J(a,b;x,y)\le b\,d(y\Vert x)
\le by[\log(1/x)+2]\le by(\lambda+2).
\]

Concavity gives \(h(y)\ge2y\log2\) for y<=1/2. Therefore

\[
J(a,b;x,y)\le\frac{\lambda+2}{2\log2}\,b h(y)
\le\frac{\lambda+2}{2\log2}H. \tag{11}
\]

**Compatibility and the hierarchy bound.** Perform the chosen within-group merge to get four cells with risk at most (1+b_L)H. Threshold-coarsening the original five cells has risk at most K H, and this coarse partition is also a coarsening of the new four cells because the first merge was within one group. If fewer than three groups are nonempty, split along the four-cell blocks to get exactly three without increasing risk. Hence this is one chain with

\[
R_4\le(1+b_L)H,\qquad R_3\le KH. \tag{12}
\]

Apply it to a flat-five optimum with H=U5. If U3/U5<=sqrt K, retain a flat-three optimum and refine twice. Otherwise use (12); its coarse ratio is below sqrt K and its middle ratio is at most 1+b_L because U4>=U5. This proves (3).

The first term of b_L is asymptotic to sqrt C/2, while
\(\lambda(\lambda+2)^2/(L+1)\to0\). Thus b_L=O(sqrt C). Among five cells, if no threshold interval has three cells, their three interval counts are necessarily

\[
(2,2,1),\qquad(2,1,2),\qquad(1,2,2). \tag{13}
\]

These are precisely the configurations not covered by this construction. They are not asserted to have a larger hierarchy price.

## 6. Why an exact-flat-middle strengthening fails

A promising route was to retain a flat-four optimum Q and prove

\[
\Delta(Q):=\min_{P\succeq Q,\ |P|\le3}[R(P)-R(Q)]
\le c C U_5 \tag{14}
\]

for an absolute constant c. Together with the other chains this would give the desired sqrt K order. But (14) is false even when one may choose among all flat-four optima.

Here is a single fixed analytic counterexample, developed specifically to test (14). Put

\[
w=e^{-L},\quad s=\sqrt L,\quad v=w e^s,\quad
\eta=e^{-s}/s,\quad\varepsilon=w^2,\quad\delta=1/4,
\quad a=(1-2v-2w)/2.
\]

The ordered six states A,E,C,D,F,B have masses (a,v,w,w,v,a) and posteriors
\((\varepsilon,\eta,\delta,1-\delta,1-\eta,1-\varepsilon)\).
For large L the masses sum to one, their minimum is gamma=w, and all posteriors are distinct and interior. The complete proof and original/aggregate pair tables are in [merge_increment_counterexample.md](merge_increment_counterexample.md). Its decisive estimates are

\[
H_0\sim[2+2h(1/4)]w,\quad
U_5\sim(2+2\log2)w,\quad
U_4\sim\tfrac12 w\sqrt L,
\quad\Delta(Q)\sim\tfrac14 wL. \tag{15}
\]

The unique cheapest original pair is CD. The unique flat-four partition is
\(Q=A\mid EC\mid DF\mid B\). To see why uniqueness covers all partitions, the only original pairs with cost below \((3/4+o(1))ws\) are EC,CD,DF, with costs respectively \((1/4+o(1))ws\), O(w), \((1/4+o(1))ws\). This path has no triangle, and its unique two-edge matching is EC,DF. Any other at-most-four partition contains a more expensive pair. Jensen-gap monotonicity under adding cell members gives the required lower bound for arbitrary noncontiguous or larger cells.

The six Q-cell merge increments have scales \(\delta wL\) (the two near-end merges), vL (the two far-end merges), \(2v\log2\) (the middle merge), and log2 (the endpoint merge). Their minimum is therefore \((1/4+o(1))wL\). It follows that

\[
\frac{\Delta(Q)}{C U_5}
\sim\frac{\log L}{4(2+2\log2)}\longrightarrow\infty. \tag{16}
\]

The estimates use the actual-mass entropy expansion
\(Mh(z/M)=z\log(M/z)+z+O(z^2/M)\); in the buffer cells of mass v+w its error is O(w e^(-s)), not an error based on a fictitious fixed cell mass.

This is **not** a new large-price source. The explicit chain

\[
A\mid E\mid CD\mid F\mid B
\ \preceq\ AE\mid CD\mid F\mid B
\ \preceq\ AE\mid CD\mid FB
\]

has fine risk U5, middle risk asymptotic to ws, and coarse risk asymptotic to 2ws. Every at-most-three partition contains a pair outside the same allowed path, so \(U_3\ge(3/4+o(1))ws\). Together with (15), its price is at most \(8/3+o(1)\). Changing the middle partition from its exact optimum to a constant-factor approximation avoids the large forced coarsening cost. No assertion about this family's exact optimal price is needed.

## 7. A fixed-coarse refinement compatibility lemma

The additional self-contained note [pair_exchange.md](pair_exchange.md) proves two finite structural interfaces. The one most directly useful for three levels is the following.

**Lemma 2.** For any fixed exact-three partition P of six atoms with size shape 2+2+2 or 3+2+1, its individually best four-cell and five-cell refinements can be chosen nested. This holds even when P is noncontiguous.

For three pairs, keep the two cheapest pairs at level four and only the cheapest at level five. For a triple T plus a pair g and singleton, let

\[
r=\min_{i,j\in T}d_{ij},\qquad d=D(T),\qquad e=D(g).
\]

The optimal refinement risks are H0+min(d,r+e) at level four and H0+min(r,e) at level five. For three ordered distinct points in T one has \(d>2r\): merge the left two first; their aggregate has greater mass and a smaller mean than the middle atom alone, so its Jensen gap to the rightmost atom is strictly larger than the middle-right gap. The two adjacent pair gaps are each at least r. The monotonicities follow directly from
\(\partial_mJ=d(x\Vert\mu)>0\) and \(\partial_xJ=m[h'(\mu)-h'(x)]<0\) for a left endpoint x below the other endpoint.

If e<=r, then r+e<=2r<d, so the optimal four-refinement retains g and the optimal five-refinement can retain g alone. If r<e, either choice of optimal four-refinement contains a cheapest pair of T, which the five-refinement can retain. Ties can be resolved consistently. This proves the claim.

The remaining size shape 4+1+1 contains an internal four-atom 2/3 refinement problem, so this proof does not establish nestedness there. Nor does the lemma by itself compare these best refinements with the global U4,U5.

The same note gives a limited flat-four/five exchange classification: if no flat-five optimum refines any flat-four optimum, the global cheapest pair is unique, and the unique flat-four optimum has two contiguous pairs on four consecutive original states, flanking that pair as the middle bridge. It proves adjacency of cheapest pairs, flat contiguity, and a strict three-point inequality directly. This is an interface only; it does not assert that exchanging a pair respects a separately chosen P3. It is not presented as a new external-priority claim or a substitute for the quantitative compatibility lemmas above.

## 8. The precise remaining question

The general range (1) remains open. We have the target upper order for sources satisfying either sufficient condition:

- some globally cheapest pair e has \(B_e/U_5=O(K^{-1/2})\), with the explicit finite threshold in (2); or
- some corresponding flat-five optimum places at least three aggregate means in one threshold interval.

The remaining case for these methods has only 2/2/1 threshold counts at every useful flat-five optimum and no sufficiently small outside-pair baseline charge. These conditions identify what the proofs do not cover; they do not prove such sources have a larger price.

The single proposed next step is to handle this remaining case by constructing an **approximately** optimal four-cell partition Q with both
\((H_0+q(Q))/U_5\) controlled and a low-risk compatible three-cell coarsening. Equation (16) proves that insisting Q be exactly flat optimal is too restrictive. A repair must be allowed to change Q while retaining all three total-risk denominators. No new parameter search or stronger lower-bound claim is started in this batch.

## 9. Provenance, verification, and cost

- M4 supplies only the accepted lower-bound interface. M5 supplies its accepted four-cell merge/tail bounds. Their previous proofs and certificates were not rerun or re-audited.
- [COORDINATOR_ADDITION.md](COORDINATOR_ADDITION.md) supplied threshold coarsening, the general K^(2/3) balance, and the exact fifth-level interface. Sections 2–3 make their use explicit.
- [balance.md](balance.md) proves the new baseline-charged compatible chain; [adversarial.md](adversarial.md) proves the same-interval three-cell condition and both coefficient bounds.
- [merge_increment_counterexample.md](merge_increment_counterexample.md) gives the full single-family falsification; [merge_increment_check.md](merge_increment_check.md) records a separate interface check. [pair_exchange.md](pair_exchange.md) supplies the structural proofs.
- All work is analytic. Numerical/training runs and runtime: zero. No installation, payment, upload, old-certificate recomputation, or user-chat contact. Only round6_three_levels was written.
- No claim of external originality, a closed uniform three-level order, best constants, nonvanishing absolute-risk loss, or neural-network training benefit.
