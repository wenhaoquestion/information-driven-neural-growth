# M6: a baseline-sensitive compatible three-level chain

2026-10-25. Pure analysis, no numerical runs. This note uses the accepted M5 four-cell lemma and the coordinator's new threshold-to-three-groups lemma from COORDINATOR_ADDITION.md. It does not reprove M4/M5 or claim the full M6 sharp order.

## 1. Notation and accepted inputs

There are six distinct interior binary posteriors, masses at least gamma, and total mass one. For a cell S, R(S)=m_S h(x_S) is its total risk; H0=sum_i p_i h(t_i) is the source baseline. Let U3>=U4>=U5>0 be the flat optimal total risks at the three capacities, and set

\[
L=\log(1/\gamma),\quad
C=\frac{L+1}{\log(L+1)},\quad K=1+C,
\quad u=U_3/U_4,\quad v=U_4/U_5.
\]

The global cheapest original pair e has Jensen gap d_e, and its exact-five partition Q5 consists of e plus the four other singleton atoms. Thus U5=H0+d_e. This is the standard exact-five interface, not a new result here.

The coordinator's threshold lemma coarsens any aggregate partition into at most three groups according to centroid intervals

\[
(0,t],\qquad(t,1-t),\qquad[1-t,1),
\quad t=1/(L+1),
\]

and the resulting total risk is at most K times the original risk. The same proof, when applied to just two original atoms in one common threshold interval, bounds their merge gap by C times their combined original entropy. In the middle interval this follows by dropping their nonnegative old entropy; in a tail interval it follows from the cancellation in the M5 tail bound. The masses retain their original scale.

## 2. New compatibility lemma: charge the middle merge only to original baseline

**Lemma.** Fix a globally cheapest pair e, let Q5 be its flat-five optimum, and let

\[
B_e=\sum_{i\notin e}p_i h(t_i),\qquad
\beta_e=B_e/U_5\le H_0/U_5\le1.
\]

There is a single deterministic chain Q5 refining Q4 refining P3 with

\[
\boxed{
R(Q_5)=U_5,\qquad
R(Q_4)\le U_5+C B_e,\qquad
R(P_3)\le K U_5.
} \tag{1}
\]

All three levels have exact capacities and therefore satisfy the at-most model as well. Their cells may be noncontiguous.

**Proof.** Apply the coordinator's threshold grouping to the five aggregate atoms of Q5, producing P0 with at most three cells. Four Q5 atoms are original singleton atoms outside e. Their four centroids lie in at most three threshold intervals, so two of them, say i,j, lie in the same interval. The original pair f={i,j} is disjoint from e, and its merge gap satisfies

\[
d_f\le C\{p_i h(t_i)+p_j h(t_j)\}\le C B_e. \tag{2}
\]

Let Q4 be the partition with pairs e and f and the two remaining singleton atoms. Since f's two singleton Q5 cells were in one threshold group, Q4 refines P0. It also coarsens Q5, and

\[
R(Q_4)=H_0+d_e+d_f=U_5+d_f\le U_5+C B_e.
\]

If P0 has three cells, take P3=P0. If it has fewer, refine it along whole Q4 cells until exactly three cells remain. This is possible since Q4 has four cells and refines P0; it does not split either retained pair. Refinement decreases entropy risk. Therefore Q4 still refines P3 and R(P3)<=R(P0)<=K U5. This proves (1).

The key new point is compatibility: the pair f is selected **inside a group of the same threshold coarse partition**. Choosing an arbitrary cheap pair outside e would not justify the three-level chain.

An optional sharper charge is to replace B_e in (1) by

\[
b_e=\min_{\substack{i,j\notin e\\t_i,t_j\text{ in one threshold interval}}}
\{p_i h(t_i)+p_j h(t_j)\}.
\]

The pigeonhole argument ensures this minimum is over a nonempty set. The stated B_e version is simpler and sufficient for the next bound.

## 3. Consequence: a new source-sensitive three-level upper bound

The new chain (1) gives price at most

\[
\max\left\{1,\frac{1+C\beta_e}{v},\frac{K}{uv}\right\}. \tag{3}
\]

Combine this with two already legitimate complete chains:

- retain a coarse flat optimum and refine twice: price at most uv;
- retain a four-cell flat optimum, use M5 to coarsen to three and refine to five: price at most max(K/u,v).

Set M=1+C beta_e, so 1<=M<=K. These three constructions imply

\[
\tau_{345}\le
\min\left\{uv,\ \max(K/u,v),\ 
\max(1,M/v,K/(uv))\right\}. \tag{4}
\]

The right side has the bound

\[
\boxed{
\tau_{345}\le
\max\left\{\sqrt K,\ [K(1+C\beta_e)]^{1/3}\right\}.
} \tag{5}
\]

**Proof of the balance.** Let

\[
R=\max\{\sqrt K,(KM)^{1/3}\},\qquad p=uv.
\]

If p<=R, use the coarse-retaining chain. Suppose p>R. Then K/p<K/R<=R. If v>=M/R, the third chain has all three ratios at most R. If instead v<M/R, use the middle chain: since u=p/v,

\[
K/u=Kv/p<KM/R^2\le R,
\qquad v<M/R\le R.
\]

The last inequality uses M<=K<=R^2. This proves (5).

Because beta_e<=1, equation (5) recovers the coordinator's K^(2/3) bound in the worst case. It improves that bound whenever the original entropy outside a cheapest pair is smaller relative to U5. In particular,

\[
\beta_e=O(K^{-1/2})
\quad\Longrightarrow\quad
\tau_{345}=O(\sqrt K).
\tag{6}
\]

Thus the matching upper order is proved for this source class. Since beta_e<=H0/U5, the stronger-to-check condition H0/U5=O(K^-1/2) also suffices. If there are several globally cheapest pairs, choose one minimizing B_e; no uniqueness assumption is needed.

There is also a simple exact finite threshold:

\[
\boxed{\quad
\beta_e\le\frac1{\sqrt K+1}
\quad\Longrightarrow\quad
\tau_{345}\le\sqrt K.
\quad} \tag{7}
\]

Indeed C=K-1, so this condition gives M=1+C beta_e<=sqrt K and hence (KM)^(1/3)<=sqrt K. It is a sufficient condition, not a necessary one.

## 4. Exact remaining gap

This does not prove a uniform O(sqrt K) bound. The remaining case includes sources for which every useful cheapest pair leaves baseline B_e comparable to U5. Then M is of order K and (5) remains K^(2/3). The unresolved step is to use flat3/flat4 optimality or source geometry to control the entropy charge b_e more sharply, or to construct another compatible chain in this regime.

The scalar ratio obstruction is now precise. Before using a refined baseline charge, the three generic chains can be worst at u and v both near K^(1/3). Merely bounding best five-level risk by U4 hides the actual cheapest pair inside the chosen four-cell partition; independently good two-level hierarchies still cannot be stitched.

No claim is made that a larger-order lower example exists. The accepted M4 lower bound remains the only general lower input, and it was not rederived here.

## 5. Failed or insufficient routes

1. An arbitrary cheap pair among the four singleton atoms outside e has merge cost <=C B_e by M5, but may cross a chosen coarse partition. That observation alone is not a three-level construction. Selecting a pair in a common threshold interval repairs this compatibility gap and is essential to (1).
2. The inequalities R4<=U4 and R5<=U4 for a chain retaining flat4 only give the coarse bound max(K/u,v); together with existing strategies they do not improve the uniform exponent past 2/3.
3. A claim that extra singleton states automatically make the last-two-capacity price constant has not been established and is not used. Tiny masses and endpoint posterior scales can behave differently, and padding is not assumed harmless.

This is a proved compatibility and source-sensitive upper lemma, not a table of possible partitions or a numerical result. Its threshold coarse-risk input is attributed to COORDINATOR_ADDITION.md. All numerical/training usage remains zero.
