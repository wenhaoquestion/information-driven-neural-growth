# M12 final bounded independent analytic review

2026-10-25. Reviewed the current `THEORY.md`, `bridge_bounds.md`, `entropy_obstruction.md`, and `insertion_obstruction.md`. The new finite statements pass this bounded check. The universal normalized fourth-root upper bound remains unproved, as the main document explicitly states. No numerical computation or re-audit of accepted older proofs was performed.

## Qualification clarified during review

The best-four-refinement alternative uses the fact that an exact-three partition acquires a fourth cell by splitting exactly one parent. The main Section 4.1 and the corresponding insertion note now explicitly assume an **exact interval 2/3 witness**. Both amended passages were read back. This removes a capacity ambiguity without changing the intended theorem or importing an independently chosen middle layer.

The conditional quartic statement also explicitly describes four atoms on the certified posterior side, not necessarily inside the fine receiver. This distinction is essential and is respected by its proof.

## Entropy guards and their complete-chain consequences

1. **Universal three-cell guard.** Reflection legitimately puts the median mean in the left half. The same-half input and the two cases for the combined mean exhaust all configurations, including ties and mean one half. In the combined-mean-above-half case, M12<=2W<=2R/c0 and z12<=H/c0 justify increasing both envelope arguments within their valid ranges. In the large-middle-log case with combined mean at most one half, H/q<=M follows from H<=M log 2; the proof does not wrongly use a same-half bound for all three original cells. In the small-log case, the separate argument when Z exceeds the receiving pair's mass is necessary and present. Factoring exp(q) out before bounding log(2+a) is valid. The constants below 2, below 3, and below 5 are correct, proving the universal coefficient 5 without a mass-floor or normalization assumption.

2. **Absent cheap triple edges.** The conversion from rho(e)=H0+d_e to a pair total risk subtracts only H0-H_i-H_j. Thus absence from E_s implies R(e)>sU5-H0. The stated quadratic lower bound for a triple follows from the guard when this threshold is positive. The further (s-1)^2 U5/25 bound uses H0<=U5 correctly. No excess-risk denominator is substituted.

3. **Nonmatching coarse-witness bridge.** An internal triple has intrinsic entropy at most H0 and merged risk at most R(P3). Its supplied pair can be retained at exact five, and an exact-four level can be inserted between that partition and the same P3. Keeping P2 gives the four ratios shown in the manuscript. The stronger shape-3+2+1 construction legitimately uses the accepted insertion lemma without its 4+1+1 exception. The conditions involving b=U3/U4, p=U3/U5, and an actual shared middle witness are not omitted. The consequence forcing p>=(rT-1)^2/(25T) when b<r and a nonmatching price-T witness exists follows from the maximum bound as stated.

4. **Balanced-half four-cell guard and logarithmic bridge.** When both half-pair risks are at least H, their masses are at least H/log 2. Therefore raising either pair's minority mass to H/c0 in the envelope is legitimate. The resulting mass lower bounds imply that both combined label masses are at least the smaller half-pair mass minus H/c0, yielding R/H>=exp(c0 v-1)-1. The small-v case justifies the unconditional logarithmic form. In the full-chain corollary, replacing intrinsic cell entropy by H0 and then U5 is valid because a[1+log(1+c/a)] increases in a>0. The finest-level expression includes the outside baseline; the fourth-level factor tb remains explicitly present.

## Products, original-mass bounds, and local powers

5. **Minority amplification.** The inequality Z>=m* x_i gives the logarithmic bound separately for every atom; weighting by z_i and summing proves R<=H+[1+log(M/m*)]Z. The use of L+1 requires the original-scale conditions M<=1 and m*>=gamma, which are stated. Reflection is valid. This retains the minority mass rather than replacing it by an unproved source-independent entropy ratio.

6. **Budgeted heterogeneous product.** For A>=H and all rho_i>1, the accepted two-cell minority inequality gives z_(i+1)/z_i>=rho_i-1. The independent entropy-envelope step is
   \[
   R\ge aR(12)-Z(1+\log a),\qquad a=Z/(z_1+z_2).
   \]
   It follows from M>=m1+m2 and the elementary entropy bounds, without a mass floor. Using Z/A<=1/c0 and 1+log a<=a has the correct sign. Iterating the positive ratios gives exactly the heterogeneous product in the main theorem. For all rho_i>=v>=2 its leading factor is at least (v-1)/2, proving the homogeneous consequence. The interpolation corollary treats the below-two case separately and correctly.

7. **Pair-local mass-floor bound.** The supplementary note's recurrence from kappa_i>t is valid for n>=3, including the empty middle recurrence when n=3. It simplifies to L>t^(n-2)(t log 2-1-log 2), with the stated absolute cutoff and exponent. The independent logarithmic-threshold proof of the interpolation powers also checks out: its low-pair envelope remains in z<=M, its middle comparison uses the pair's own entropy, and its high-pair branch follows from exactly n-3 successive ratios. These local results are not used as an automatic full-hierarchy theorem.

## Receiver relabeling and the conditional quartic connection

8. **One simultaneous recoding.** Assigning one endpoint the other endpoint's labels at all three original levels preserves nesting and cannot increase cardinalities. At levels where their labels already agree, nothing changes. At other levels, interval order gives the direction of the receiving mean needed by the monotonicity of h(q)/q. The receiver contains its original fine receiver, so the relevant label mass only increases at coarser levels. Choosing one transfer direction for all levels gives the common multiplier in the theorem. The exact-five pair partition refines the recoded fourth level; compatible exactification may keep that finest level fixed. The more general nonadjacent-endpoint version in `insertion_obstruction.md` is also valid: the receiving mean need only be on the appropriate side of the added endpoint, rather than beyond the opposite endpoint.

9. **Depletion and restricted-four alternative.** Failure above rt forces both directional bounds relative to A_a and B_b. The pair entropy controls only min(A_a,B_b), so the absolute fine-budget bound is guaranteed on at least one specified side, not automatically on both. That certified side is retained in the guard hypothesis. For the actual exact 2/3 witness alternative, C4(P3)<=2tU4 gives t*<=2t; applying the receiver theorem at failure ratio r/2 yields the displayed denominator r/2-1. The numerator remains the original rho(e)<=tU5, so no extra factor two is lost or silently removed. An already-retained pair would contradict the assumed failure.

10. **Conditional fourth power.** The four guard atoms are explicitly in the certified half and include the corresponding boundary endpoint. Graph absence is translated with the H0 correction at A=tU5. In minority order, each successive mass is at least r-2 times its predecessor. For r>=4 their sum is less than twice the boundary atom's minority mass, which is bounded by the fine receiver's depleted mass. This controls atoms outside that receiver by the product relation, not by false containment in a depleted coarse cell. The resulting K=2/c0 and v=r-1 give exactly
    \[
    L+1\ge c_0(r-2)^4/8.
    \]
    The certificate t=O(T), the guard's four-atom cardinality, its same-half location, and the three absent edges remain genuine hypotheses. They are not extracted from every full-chain failure in this batch.

## Final scope

The main document consistently distinguishes proved new inequalities and conditional constructions from the unresolved all-source target. It neither joins independent adjacent witnesses without an interface nor assumes that the M11 path exhausts possible obstructions. Its next question about a matching three-cell witness is a specified structural subproblem, not a claim that all other sources are solved.

No remaining mathematical correction was identified after the exact-witness qualification above. Numerical/training runs and runtime: zero. Only this review note was written in this subtask. This is an internal bounded analytic check, not external originality certification, a neural-network benefit claim, or discharge of older project-wide verification obligations.
