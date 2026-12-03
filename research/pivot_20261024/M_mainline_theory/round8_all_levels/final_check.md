# M8 final narrow analytic check

2026-10-25. Reviewed `THEORY.md` Sections 1 and 3–7 against the completed lower interface. No blocking mathematical issue found. No numerical run or Phase 4 proof/certificate re-audit was performed.

## Quantifiers and lower transfer

- The definition of W6(gamma) takes the supremum over all six-state sources with masses at least the specified gamma, distinct interior posteriors, and unrestricted deterministic flat denominators. The upper proof uses only that mass floor, so it applies uniformly even when the actual minimum mass is larger than gamma.
- The lower construction has actual minimum mass exactly gamma for every sufficiently small gamma, by setting L=log(1/gamma). It therefore supplies a member of this same admissible class for every sufficiently small gamma, rather than merely a subsequence. Together the two directions justify the stated asymptotic Theta order.
- Section 7 agrees with `lower_interface.md`: conditional copy assignments induce the accepted old-source stochastic 2/3 refinement; stochastic-flat equivalence gives exact equality of the duplicated source's U2,U3 with the old total benchmarks; the explicit perturbation zeta=w^4 has a uniform partition-risk error E_L=(2L+log 2)w^4.
- The transfer is uniform over all full chains. Its selected coarse level may depend on the chain, which is allowed before taking the minimum. Since U2^(0)>=U3^(0) and E_L/U3^(0)=O(Lw^3), the bound `(rho_mix-r_L)/(1+r_L)` and the inherited coefficient `1/(4 sqrt(log 2))` are correct. U4,U5 are not replaced by four-state denominators.

## New upper construction

- Lemma 1's inequality uses z>=gamma x_max and total mass at most one. Both continue to hold for original aggregate cells and their subcollections; its entropy is the original aggregate entropy.
- Lemma 2 constructs entire chains. The union of the flat-two and flat-three cut sets has at most three cuts. Exact-three insertion and subsequent splitting preserve all stated risk bounds. The second chain uses the same flat-three partition at every interface.
- Lemma 3's two cases are exhaustive, including equal aggregate means. For the low pair, the tail bound gives coefficient 1+sqrt(L+1). For the high pair, its mean exceeds exp(-sqrt(L+1)) and the input entropy is at least z log 2, giving B_L. Reflection preserves the argument.
- Lemma 4 uses the half grouping of the original five cells. Its selected pair is within one half, so the resulting exact-four partition refines that grouping. If only one half is occupied, splitting along whole exact-four cells preserves this property. Inserting exact three therefore gives one nested 2/3/4/5 chain and charges both coarse risks to D_L U5, with no extra B_L factor.
- All four comparisons use the actual flat total minima: D_L/(a p), D_L/p, B_L/c, and 1. The branches p<=sqrt(D_L) and p>=sqrt(D_L) cover every source. Since c>=1 and B_L>=sqrt(D_L), they prove the advertised finite bound tau2345<=B_L.

## Retained scope

The conclusion is the sharp order for exactly six original states, binary posterior means, Shannon total risk, and the stated deterministic hierarchy objective. This check does not establish optimal constants, arbitrary-support extensions, neural-network performance claims, external originality, or the future adjacent-pair comparison question. It uses the accepted old interfaces without reopening their proofs. Only this review note was written in this subtask.
