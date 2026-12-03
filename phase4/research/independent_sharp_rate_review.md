# Adversarial check: matching source-mass exponent for four-state hierarchies

Reviewed derivation: `phase4/reviews/finite_sharp_rate_discovery.md`, produced independently by the finite-representation investigator. Review date: 2026-09-15 UTC. This review is separate from the retained-moment exploration and from editorial preparation of the original finite manuscript.

## Conclusion

I found no counterexample or mathematical defect in the stated four-state bound

    D(H_k) <= [2 + 2 sqrt(3 + log(1/gamma))] D_k*,  k=2,3.

The proof closes the upper/lower exponent gap stated in the original manuscript, assuming the inherited family lower asymptotic already proved there. This is a substantive new result within this project. Priority relative to all external literature is not certified by this review.

## Independent derivation of the load-bearing steps

1. **Scalar inequality.** Let f(r)=r log r−r+1. For 0<r≤1, set t=−log r. Then

       2 f(r)−r(log r)² = 2−exp(−t)(t²+2t+2) >= 0.

   This follows from exp(t)≥1+t+t²/2. For r≥1,

       (2+log r) f(r)−r(log r)²
         = (r+1)log r−2(r−1) >= 0,

   because log r≥2(r−1)/(r+1); differentiating their difference gives (r−1)²/[r(r+1)²]≥0. Therefore r log²r≤(2+log M)f(r) throughout [0,M], with continuous endpoint at zero.

2. **Entropy gradient.** For F(u)=sqrt(Ent_ν(u²)), the weighted dual gradient norm is

       ||∇F||²_(ν^{-1}) = Eν[u² log²(u²/Eνu²)] / Ent_ν(u²).

   The normalized ratios are at most 1/ν_min; the scalar inequality bounds this norm by 2+log(1/ν_min). The derivation has no missing factor 2: differentiating entropy gives 2ν_i u_i log ratio and differentiating its square root cancels the 2. This was checked independently.

3. **Global extension.** On a positive segment, entropy vanishes only where the vector is constant. A nonconstant segment meets that line in at most one point, so integration on the remaining intervals and continuity suffice. Shifting both endpoints by ε times the all-ones vector preserves their difference and removes zero coordinates. Passing to ε↓0 is legitimate because finite entropy is continuous, including the zero vector. There is no differentiability assumption on the label probabilities beyond these finite-dimensional facts.

4. **Cluster normalization.** A cluster of total mass W≤1 has normalized weight p_i/W≥p_i≥gamma. Thus the same C_gamma=2+log(1/gamma) is a valid Lipschitz constant for every enlarged cell, even with nonbinary target alphabets.

5. **Duplication.** If the lighter endpoint i has mass a≤b=p_j, replacing its posterior by P_j increases j's total mass to a+b≤2b. Evaluating the enlarged cell at the original centroid gives D_replaced≤D_C+a KL(P_j||centroid)≤2D_C. This remains true with zero target probabilities: any coordinate positive for a member is positive at the original centroid.

6. **Hellinger step.** Weighted KL to the mixture dominates weighted squared Hellinger to that mixture. The unconstrained Euclidean centroid lower-bounds the latter by ab/(a+b) times ||sqrt(P_i)−sqrt(P_j)||². Hence the light endpoint displacement a He² is at most 2r, where r is minimum pair distortion. Allowing an unconstrained Euclidean centroid only weakens the lower bound, so the fact that square roots of probability vectors lie on a sphere causes no problem.

7. **Source-cell accounting.** Moving i can only reduce the distortion of its former cell. The total bound must nevertheless retain that cell's old contribution:

       t <= (A−D_C)+(sqrt(2D_C)+sqrt(2Cr))²
          <= (sqrt(2A)+sqrt(2Cr))²
          <= 4A+4Cr.

   The middle inequality follows by expanding: the first expression has constant part A+D_C≤2A and cross term 4sqrt(Cr D_C)≤4sqrt(Cr A). I asked the authoring agent to show this step explicitly; omitting the former cell entirely would be a mistake, but the claimed final bound is valid.

8. **Nonempty partitions.** If the moved lighter point was a singleton, the operation leaves one cell. Split that cell into two nonempty unions of the fine cells {i,j}, {k}, {l}. Refinement cannot increase distortion and preserves compatibility. Exactly four source states guarantees the needed fine cells exist.

9. **Zero optima.** When r=0, the same regrouping produces D(H_3)=0 and D(H_2)≤2A, which lies within the theorem constant. This also handles A=0. Exact recovery of both flat optima is unnecessary for the stated bound; no unproved assumption that every optimal partition groups identical posteriors is needed.

10. **Balancing hierarchies.** For r>0, A≥r. Keeping an optimal two-cell partition and splitting once gives factor at most x=A/r. Keeping a minimum pair and regrouping gives at most 4+4C/x. The crossing point solves x²−4x−4C=0, giving 2+2sqrt(1+C). One function increases and the other decreases, so their minimum never exceeds that crossing value. Adding the common nonnegative Bayes-noise baseline preserves factors at least one.

## Lower-order transfer

The original finite manuscript's explicit family uses min source mass w=exp(−L), with the two anchors larger than w for sufficiently large L, and has deterministic and stochastic hierarchy prices asymptotic to positive constants times sqrt(L). Taking L=log(1/gamma) makes the family admissible for the new class. Since deterministic hierarchies are allowed stochastic refinements, the deterministic upper also bounds the stochastic optimum. The inherited lower and new upper therefore match in exponent for both classes. No leading-constant sharpness follows.

## Remaining scope and novelty checks

- The result uses exactly four source states and hard simultaneous two/three-cell comparison. It is not an upper bound for an arbitrary number of source states or for parametric neural growth.
- The entropy Lipschitz and divergence inequalities may have established formulations. The contribution should be the resulting hierarchy exponent, not a priority claim for each elementary lemma.
- A limited web search on entropy/Bregman hierarchical approximation and price-of-hierarchy formulations found related objectives but did not complete an exhaustive equivalence search. The finite investigator's theorem-level comparison to the inherited primary sources remains necessary.
- The finite investigator has its own larger computational stress suite; I reviewed the proof directly and did not claim to have executed that suite. Numerical checks cannot replace this argument.
