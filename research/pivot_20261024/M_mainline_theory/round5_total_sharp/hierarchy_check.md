# M5 independent hierarchy and model-interface proof

2026-10-25. Pure analytical check; no numerical computation or old-result rederivation. Verdict: no blocking issue in the four-cell-to-hierarchy interface. The finite-gamma upper bound and the matching-order conclusion follow with the original total-risk denominators.

## 1. Definitions and the only lemma input

For a finite source with positive masses p_i summing to one and binary posterior probabilities t_i in (0,1), define

\[
h(t)=-t\log t-(1-t)\log(1-t),\qquad
R(\Pi)=\sum_{S\in\Pi}p(S)h(\bar t_S),
\]

where \(p(S)=\sum_{i\in S}p_i\) and \(\bar t_S=\sum_{i\in S}p_it_i/p(S)\). Let

\[
H_0=\sum_i p_i h(t_i),\quad D(\Pi)=R(\Pi)-H_0,
\quad R_k^*=\min_{|\Pi|\le k}R(\Pi)=H_0+F_k.
\]

Every partition here is arbitrary: no contiguity condition is imposed. The deterministic nested 3/4 price is

\[
\tau=\min_{Q\preceq P,\ |Q|\le4,\ |P|\le3}
\max\left\{\frac{R(P)}{R_3^*},\frac{R(Q)}{R_4^*}\right\}.
\]

The only new analytic input needed is the four-aggregate lemma: if four nonempty aggregate cells have masses \(m_j\ge\gamma\), total mass at most one, and sorted centroids in (0,1), then some pair has merge increment

\[
J\le C\sum_{j=1}^4m_jh(x_j),\qquad
C=\frac{L+1}{\log(L+1)},\quad L=\log(1/\gamma)\ge1.
\tag{1}
\]

The seed proves the stronger assertion that an adjacent pair in the sorted centroid list suffices. This interface does not require that stronger detail. Sorting the aggregate centroids merely relabels whole cells, and never alters the original partition.

## 2. At-most capacities and saturation

For the six-state model all p_i are positive and the six original t_i are distinct. A flat optimum for any k<6 has exactly k nonempty cells. Indeed, if it had fewer cells, at least one nonsingleton cell would remain. Split off its smallest-posterior state. The remaining states in that cell have strictly larger posterior mean, so strict concavity of h gives a strict total-risk decrease. The new partition remains feasible, contradicting optimality.

Consequently flat optima P at capacity three and Q at capacity four exist and have exactly three and four nonempty cells, respectively. Existence needs no compactness argument: there are finitely many partitions of six states. Every cell centroid is interior, every total risk is strictly positive, and

\[
0<V:=R_4^*\le U:=R_3^*.
\tag{2}
\]

The inequality uses the inclusion of feasible partition sets, not any presumed nestedness of their minimizers.

## 3. Applying the lemma to a fine flat optimum

Choose any four-cell flat optimum Q. For each Q-cell S set \(m_S=p(S)\), \(x_S=\bar t_S\). Since each cell contains at least one original atom of mass at least gamma,

\[
m_S\ge\gamma,\qquad \sum_{S\in Q}m_S=1.
\]

Crucially, the aggregate entropy in (1) is

\[
\sum_{S\in Q}m_Sh(x_S)=R(Q)=V=H_0+F_4.
\tag{3}
\]

It is neither F_4 alone nor the original H_0 alone. No renormalization is performed, so the minimum-mass parameter stays gamma and the same L is legitimate.

Merge the pair supplied by (1). This produces a deterministic three-cell coarsening P_Q of Q, and its risk is exactly V+J. Thus

\[
R(P_Q)\le (1+C)V.
\tag{4}
\]

This remains admissible if either merged cell or their union is noncontiguous in the original posterior order: the target model allows arbitrary cells. There is no need to assume that Q or any coarse optimum is an interval partition, and no overlap-classification result is used.

If some aggregate centroids coincide, their zero-cost merge causes no difficulty. The lemma itself permits ties; one need not prove distinctness of aggregate centroids to use it.

## 4. Two explicit deterministic hierarchies

Set

\[
u=U/V\ge1,\qquad K=1+C>1.
\]

First preserve a coarse flat optimum P. It has a nonsingleton cell because it partitions six atoms into three cells. Split one such cell to obtain a four-cell refinement Q_P. Concavity of entropy implies
\(R(Q_P)\le R(P)=U\). This single hierarchy has coarse ratio one and fine ratio at most U/V, hence price at most u.

Second preserve a fine flat optimum Q and use its coarsening P_Q from (4). This single hierarchy has fine ratio one and coarse ratio at most KV/U=K/u, hence price at most \(\max\{1,K/u\}\).

We choose the better of these two deterministic hierarchies. There is no random mixture, no ability to switch hierarchies between evaluated levels, and no assumption that the two flat optima themselves are nested. Therefore

\[
\tau\le \min\{u,\max(1,K/u)\}\le\sqrt K.
\tag{5}
\]

For the final inequality, if \(u\le\sqrt K\), use the first hierarchy; otherwise \(K/u<\sqrt K\), and \(1\le\sqrt K\), so use the second. All quantities are finite because V>0.

If the formulation asks for a full hierarchy beyond these two levels, either nested pair extends to one: continue splitting cells until all original atoms are singleton, and merge coarse cells until a single cell remains. Each split or merge is deterministic, so the stated levels remain part of one hierarchy.

The resulting nonasymptotic bound is

\[
\boxed{\quad
\tau\le
\sqrt{1+\frac{L+1}{\log(L+1)}}.
\quad}
\tag{6}
\]

For every admissible six-state source, \(\gamma\le1/6\), so \(L\ge\log6>1\), satisfying the lemma's range. All denominators remain the appropriate flat total risks from (2).

## 5. The sharp-order interface to accepted M4

Let T_6(gamma) be the supremum of the above price over the original six-state class with all source masses at least gamma. Bound (6) is uniform over this entire class, so

\[
T_6(\gamma)\le
\sqrt{1+\frac{L+1}{\log(L+1)}}
=(1+o(1))\sqrt{\frac{L}{\log L}}.
\tag{7}
\]

The only M4 input used here is the already accepted statement: for every sufficiently large real L there is an admissible source X_L with minimum mass exactly \(e^{-L}\) and

\[
\tau(X_L)\sim\frac{1}{2+2\log2}\sqrt{\frac{L}{\log L}}.
\tag{8}
\]

Take \(L=\log(1/\gamma)\). The exact mass interface in (8) places X_L in the very class defining T_6(gamma), for every sufficiently small gamma, not only on a discrete sequence. Thus (7) and (8) imply

\[
\boxed{\quad
T_6(\gamma)=\Theta\!\left(
\sqrt{\frac{\log(1/\gamma)}{\log\log(1/\gamma)}}
\right),\qquad\gamma\downarrow0.
\quad}
\tag{9}
\]

Equivalently, the normalized liminf is at least \(1/(2+2\log2)\) and the normalized limsup is at most one. Neither a limit nor its optimal leading constant is established. This note does not rederive or independently re-audit (8).

## 6. Direct adjacent-capacity upper corollary

Keep the same finite binary Shannon model, with distinct interior posteriors and atom masses at least gamma. For adjacent capacities k and k+1, suppose \(k\ge3\) and the source has at least k+1 atoms. A fine flat optimum has k+1 nonempty cells. Choose any four of them, retaining their original aggregate masses; their total mass is at most one and their entropy sum is at most the entire fine optimum V.

Apply (1) to those four cells and merge its pair, leaving every other fine cell unchanged. This gives exactly k cells and total risk at most KV. Preserving a k-cell flat optimum and splitting one cell gives the other hierarchy with price at most U/V. The balance (5) is unchanged. Hence (6) applies to this adjacent-capacity price as an upper bound.

This is only an upper corollary. It makes no claim of a matching lower bound, sharp order, or optimal constant for other source sizes or capacities. It uses only the four-cell lemma and the same deterministic partition argument.

## 7. Why a three-cell fine level is different

For capacities 2/3, the fine optimum has only three aggregate cells; one cannot select four existing cells to apply (1). Creating a fourth cell by splitting would change the fine representation and exceed its permitted capacity. In the seed proof, when the two tail alternatives fail, the ordered four-cell geometry supplies two distinct middle centroids in [t,1-t]. With three cells it supplies at most one such middle centroid, so the middle-pair entropy bound does not follow.

There is also an elementary obstruction to extending (1) verbatim to only three aggregate cells. This is a separate three-cell lemma diagnostic, not a reproof of any Phase4 hierarchy result. Put \(w=e^{-L}=\gamma\), \(a=(1-w)/2\), and consider masses \((a,w,a)\) with centroids \((w^2,1/2,1-w^2)\). Their aggregate entropy is

\[
H=2a h(w^2)+w\log2\sim w\log2.
\]

The two endpoint-to-middle merges have merged positive-label mass asymptotic to w/2 after reflection if needed, and merged mass tending to 1/2. Thus each gap is asymptotic to wL/2. The endpoint-to-endpoint gap tends to log2. Hence

\[
\frac{\min J}{H}\sim\frac{L}{2\log2},
\]

which exceeds every fixed multiple of \(L/\log L\). All three masses are at least gamma eventually. Thus even the analogous three-aggregate merge statement is false. There is no conflict with the preexisting capacity-2/3 order \(\sqrt L\), and no such old result was rerun here.

## 8. Scope and provenance

The upper-bound lemma originates in the coordinator's SEED_PROOF.md; this note independently checks its use in the exact hierarchy model. The new interface proof uses finite partitions, concavity of binary entropy, and deterministic merging and splitting. The M4 lower bound is an accepted input only. The proof does not use M4's unaccepted structural reduction, does not invoke contiguity of flat optima, and does not transfer total-risk claims to excess-risk denominators.

No numerical or training run was performed. Internal verification is not an external originality claim. This closes the specified asymptotic order, not the best constant or a claim about trainable neural networks.
