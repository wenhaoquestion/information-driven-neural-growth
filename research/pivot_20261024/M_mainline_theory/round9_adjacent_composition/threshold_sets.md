# M9: exactification, extension sets, and a containment exchange

2026-10-25. Pure analysis in the fixed six-state binary Shannon total-risk model. Arbitrary noncontiguous cells are allowed throughout. This note proves a complete-chain exact-capacity conversion, an exact middle-edge formulation of composition, and a quantitative exchange theorem with explicit residual configurations. It does not settle the unrestricted uniform-composition question.

Write Q preceq P when Q refines P. Refinement weakly decreases total risk. All U_k below are the original unrestricted flat TOTAL-risk minima, including H0.

## 1. Exactification of an entire at-most chain

**Proposition 1.** Suppose a partition chain on n atoms satisfies

\[
P_m\preceq P_{m-1}\preceq\cdots\preceq P_r,
\qquad |P_k|\le k,\qquad m\le n.
\]

There exists a chain of exact capacities

\[
Q_m\preceq Q_{m-1}\preceq\cdots\preceq Q_r,
\qquad |Q_k|=k,
\]

such that Q_k refines P_k for every k. In particular R(Q_k)<=R(P_k) at every level.

**Proof.** First split cells of P_m until an exact-m refinement Q_m is obtained. This is possible because there are at least m original atoms. Proceed downward. Suppose Q_{k+1} has k+1 cells and refines P_{k+1}, hence also P_k. Since P_k has at most k cells, two distinct Q_{k+1}-cells lie in the same P_k-cell. Merge such a pair and leave all other Q_{k+1}-cells unchanged. The resulting Q_k has exactly k cells, coarsens Q_{k+1}, and still refines P_k. Induction proves the claim. The risk bound follows separately at every level from Q_k preceq P_k. No contiguity, distinctness of aggregate means, or strict entropy decrease is required. □

Apply this proposition with (r,m)=(2,5), or with (r,m)=(k,k+1). Exact-capacity and at-most-capacity values are therefore identical both for the full objective and for each of its three adjacent objectives. It would not suffice to exactify each level independently; the downward construction is what preserves all interfaces.

## 2. Threshold extension sets and the exact edge criterion

For t>=1 define sets of **exact** partitions

\[
\begin{aligned}
A_3(t)=\{P_3:\;&|P_3|=3,\ R(P_3)\le tU_3,\\
&\exists P_2:\ |P_2|=2,\ P_3\preceq P_2,
\ R(P_2)\le tU_2\},\\
B_4(t)=\{Q_4:\;&|Q_4|=4,\ R(Q_4)\le tU_4,\\
&\exists Q_5:\ |Q_5|=5,\ Q_5\preceq Q_4,
\ R(Q_5)\le tU_5\}.
\end{aligned} \tag{1}
\]

Then

\[
\boxed{
\tau_{2345}\le t
\quad\Longleftrightarrow\quad
\exists P_3\in A_3(t),\ Q_4\in B_4(t)
\text{ with }Q_4\preceq P_3.
} \tag{2}
\]

For the forward direction use Proposition 1. For the reverse direction attach the two witnesses appearing in (1) to the middle refinement edge. The resulting four partitions are one chain and satisfy all four threshold inequalities. The minima and the witness choices are attained because the sets of partitions are finite.

If T=max(tau23,tau34,tau45), then A3(T) and B4(T) are nonempty. The condition tau34<=T says that a refinement edge exists between the larger individual risk sets

\[
C_3(T)=\{P_3:|P_3|=3, R(P_3)\le TU_3\},
\quad
C_4(T)=\{Q_4:|Q_4|=4, R(Q_4)\le TU_4\}.
\]

It does not by itself place either endpoint in the corresponding extension set. Equation (2) states the exact missing requirement, without replacing it by the nonemptiness of three separate edge sets.

## 3. A quantitative containment exchange

The following elementary fact uses TOTAL risks directly. If a cell S contains disjoint cells B1,B2, then

\[
R(B_1\cup B_2)\le R(S). \tag{3}
\]

Indeed entropy concavity gives R(S)>=R(B1 union B2)+R(S minus (B1 union B2)), and the second term is nonnegative. Empty remainders contribute zero.

**Lemma 2 (one-step exchange).** Let P be a partition with risk at most X and Q a partition with risk at most Y. If two whole Q-cells lie inside one P-cell, merging those two Q-cells gives a partition Q-minus with one fewer cell and

\[
R(Q^-)
=R(Q)-R(B_1)-R(B_2)+R(B_1\cup B_2)
\le X+Y. \tag{4}
\]

This operation is a genuine refinement/coarsening move on whole cells, valid for any noncontiguous partitions. It does not use overlap alone: both Q-cells must be contained in the certificate P-cell.

**Theorem 3 (two-sided containment composition).** Let (P2,P3) witness membership of P3 in A3(t), and let (Q4,Q5) witness membership of Q4 in B4(t).

1. Suppose Q4 refines P2 and two Q4-cells lie inside one P3-cell. Merge those two cells into P3-prime. Then
   \[
   Q_5\preceq Q_4\preceq P'_3\preceq P_2,
   \qquad
   R(P'_3)\le t(U_3+U_4)\le2tU_3.
   \]
   The other three levels retain their original t bounds. Consequently
   \[
   \boxed{\tau_{2345}\le2t.} \tag{5}
   \]
2. The assumption Q4 preceq P2 can be dropped if, after the first merge, some P2-cell contains two whole P3-prime cells. Merge those two cells into P2-prime. Then
   \[
   Q_5\preceq Q_4\preceq P'_3\preceq P'_2,
   \qquad
   R(P'_2)\le R(P_2)+R(P'_3)
   \le t(U_2+U_3+U_4)\le3tU_2.
   \]
   Therefore
   \[
   \boxed{\tau_{2345}\le3t.} \tag{6}
   \]

These bounds compare to the actual original U_k, not to a refinement-restricted optimum. In extension-set language, Part 1 constructs an edge from B4(t) to A3(2t), and Part 2 constructs an edge from B4(t) to A3(3t). This is a sufficient composition criterion for a source; it does not assert that arbitrary witnesses satisfy its containment hypotheses.

## 4. Exhausting the failures when a common coarse partition is available

Assume the hypotheses of Theorem 3 except for the two-whole-cell containment condition: P3 refines P2, Q4 refines P2, and the two adjacent witness pairs have threshold t. Since P3 has three cells and P2 has two, one P2-cell S is split into two P3-cells; the other P2-cell O remains whole at level three.

If O contains at least two Q4-cells, then O itself certifies the exchange and (5) holds. The only remaining allocation is

\[
Q_4|_O=\{O\},\qquad |Q_4|_S|=3. \tag{7}
\]

If either of the two P3-cells inside S is a singleton original atom, then the two Q4-cells not containing that atom both lie in the other P3-cell. Again (5) holds. The same conclusion holds if all three Q4-cells are already contained in P3-cells, by pigeonhole.

Consequently a failure of this exchange requires both P3-cells inside S to have at least two atoms. Since there are exactly six original atoms, and O is nonempty, the residual configurations are precisely contained in the following two cases:

### Case I: a quartet crossing inside a 2+4 coarse partition

Here |S|=4, |O|=2, and P3 has sizes 2+2+2. The Q4 partition inside S has shape 2+1+1. Its unique pair crosses the two P3-pairs; the two remaining singleton Q4-cells lie on opposite sides. This is the only way that no P3-cell contains two whole Q4-cells.

For example, using labels only,

\[
P_2=1234\mid56,\quad
P_3=12\mid34\mid56,\quad
Q_4=13\mid2\mid4\mid56. \tag{8}
\]

The bottom Q5 witness necessarily splits one nonsingleton Q4-cell; that fact alone does not remove the crossing in (8).

### Case II: a five-atom crossing inside a 1+5 coarse partition

Here |S|=5, |O|=1, and the P3 split inside S has sizes 2+3. Call these two cells A and B, with |A|=2 and |B|=3. The local Q4 partition has three cells, hence shape 3+1+1 or 2+2+1. The failures of whole-cell containment are exactly:

- **Triple and two singletons:** the triple contains one atom of A and two of B; the remaining singleton cells lie one in A and one in B.
- **Two pairs and one singleton:** one pair is contained in B, one pair crosses A and B, and the singleton lies in A; or both pairs cross A and B and the singleton lies in B.

To check exhaustiveness, a triple wholly in B leaves both singletons in A, and a triple containing both A atoms leaves both singletons in B; either is a safe containment case. With two pairs, a pair wholly in A leaves the other pair and the singleton inside B, also safe. The listed crossing patterns are the remaining allocations.

In particular, when the shared P2 has shape 3+3, Theorem 3 always applies. The proof also covers all 1+4 or 1+3 local splits, and all 2+2 distributions of Q4 cells across P2. These claims do not assume that any block is an interval in posterior order.

The residual list is an obstruction to this sufficient exchange, not a lower bound on full composition. A different witness in A3(t) or B4(t), a larger threshold, or another exchange could still supply the needed edge.

## 5. One failed argument and the remaining scientific gap

The tempting claim “four fine cells in three coarse cells imply that two whole fine cells lie in one coarse cell” is false unless the fine partition already refines that coarse partition. In (8), Q4 refines the two-cell P2 but not the three-cell P3, and no P3-cell contains two whole Q4-cells. Thus a direct pigeonhole argument cannot force the required middle edge. Replacing containment by intersection also invalidates the entropy bound (3): the risk of the union need not be bounded by the risk of a cell that merely intersects it.

The actual new quantitative result is Theorem 3, with the noncontiguous common-coarse reduction in Section 4. To prove a uniform C for the whole problem, one still needs either a threshold-preserving way to align a B4 witness with an A3 witness's two-cell parent and then resolve the quartet/five-atom residual cases, or another argument that uses the low-price 3/4 witness to bridge them. Nothing here proves that those residual cases yield divergent tau2345/T.

No numerical or training runs, installations, uploads, or old-proof reruns were used. Only this new-directory note was written. This is an internal analytic result, not a claim of external originality or neural-network performance.
