# M14 bounded independent check of the completed subclass theorem

Reviewed THEORY.md against the independently checked constructions and inversion in crossed_parent_bridge.md. This was one bounded analytical review. No numerical computation, parameter change, accepted-proof rerun, or write outside M14 was used. No mathematical blocker was found.

## 1. One actual certificate and the matching-pair alternative

The proof starts from the same actual chain Q4 refining P3 refining P2, with ratios t,t,2t. Choosing the best exact-four refinement of a matching is legitimate under the stated C4 hypothesis; no independently selected middle partition is substituted.

For a matching pair e, retaining e and one other original matching pair gives a four-cell refinement of the same P3 with risk at most R(Q4)+d_e. Its five-cell refinement retaining e is compatible. Under rho(e)<=(r−2)B0 the actual four ratios are t,t,at most rt,and at most (r−2)t. Therefore universal failure above rt does force all three matching rho values above (r−2)B0.

The conversion from rho to pair TOTAL risk has the required H0 correction:

\[
R(ij)=\rho(ij)-H_0+H_i+H_j.
\]

Since H0<=B0, the resulting pair-risk lower bound is (r/2−1)B0. Using the ordered minority-mass upper bound then gives z3>kz4 and z5>kz6 with k=r/2−2. There is no invalid identification of U4 and U5 budgets.

## 2. The new 45 switch is one legal full chain for both parents

The simultaneous atom-label reassignment preserves nesting because it applies the same original-atom map at all three levels. At each changed receiver, its zero-label fraction q is no larger than atom 4's fraction. After adding atom 4 the fraction increases; h(q)/q is decreasing because its derivative is log(1−q)/q². Thus the receiver's total risk is multiplied by at most 1+z4/Z_receiver, and Z_receiver>=z5. Removing the atom from its donor cannot increase risk. This proves the three simultaneous bounds in Lemma 1.

Both parents were checked explicitly:

- 1234|56 becomes 123|456;
- 12|3456 remains unchanged.

The three-cell output is 12|3|456. The possible original fourth-level splits yield 1|2|3|456, 12|3|456, or 12|3|45|6. The three-cell-at-capacity-four case can remain at-most or be refined to 12|3|45|6. The exact-five partition retaining 45 refines every resulting fourth level. Hence the four ratios are bounded simultaneously by t(1+z4/z5), t(1+z4/z5), 2t(1+z4/z5), and rho45/U5.

The r-dependent fifth-level assumption is used exactly as rho45/U5<=rt/2. It is not promoted to a t-budget. If z4/z5<=r/2−1, this candidate is a complete rt chain. Otherwise it supplies the missing cascade inequality. When rho45 is larger, the direct pair-risk argument supplies that inequality instead. These two cases exhaust pair 45.

## 3. The 23 switch and logarithmic entropy budget

The cell containing 3 in the original Q4 is exactly {3} or {34}, so z3<=Z_R<=z3+z4. At coarser levels a changed receiver contains that fine receiver; its zero-label mass is therefore at least Z_R. For the parent 1234|56, atoms 2 and 3 already coincide and that coarse level is unchanged. For the other parent, the receiver is 3456. All changed receivers are to the right of atom 2, verifying the direction required by h(q)/q monotonicity.

The four ratios of the 23 candidate are t(1+A/Z_R), t(1+A/Z_R), 2t(1+A/Z_R), and t. Failure therefore forces A/Z_R>r/2−1. After the three mass inequalities are established, k>=6 implies Z_G<2z3<=2Z_R, and x3>=1/2 implies B=m3x3>=z3>=Z_R/2.

The full pair entropy F is increasing in each positive label mass. Thus rho23>=R23>=F(A,B), and its B0 budget gives Z_G/B0<=4/log(1+r/2). This obtains the certificate on the actual right receiver. It does not transfer a left-side or two-atom certificate to a different side.

## 4. Cubic growth does not require 45 to remain expensive

From the three mass ratios, z3>k²z5 and z4>k²z6, hence a=Z_G/(z5+z6)>1+k². The anchored inequality

\[
R_G\ge aR56-Z_G(1+\log a)
\]

follows directly from logarithmic entropy envelopes and M_G>=M56. It remains valid when Z_G>M56; no entropy function is evaluated outside its mass domain.

The right-half chord bound gives Z_G/B0<=1/c0. Since 1+log a<=a and R56/B0>k+1, the main text correctly concludes R_G/B0>k³. It does not apply an old three-expensive-edge theorem after allowing 45 to be inexpensive. Only the original expensive pair 56 and the new mass cascade are used at this step.

## 5. Original-mass amplification and finite constants

The upper bound R_G<=H_G+(L+1)Z_G retains the original mass scale. For each original i in G, Z_G>=m_i(1−x_i)>=m_min(1−x_i); weighting the resulting log bound by its minority mass gives the stated entropy term. The final m_min>=gamma and M_G<=1 substitution is valid.

Combining this bound with the preceding lower bound and logarithmic depletion yields

\[
L+1>\frac{(k^3-1)\log(1+r/2)}4.
\]

For r>=16 the conservative inequalities k>=r/4, k³−1>=r³/256, and log(1+r/2)>=log r/2 are all valid. They give L+1>=r³ log r/2048 as claimed.

## 6. Exactification, alternatives, and four simultaneous budgets

Each candidate is an admissible at-most full chain before any exactification. Its finest partition has exactly five cells and retains the intended pair. If an intermediate donor cell disappears, splitting coarser cells along complete fine cells restores the desired exact counts without splitting that fine pair or increasing any risk. Thus both the direct at-most argument and optional exactification are sound.

The three rows of the main candidate table correspond to three different complete chains. Their layer bounds are never concatenated. If no candidate qualifies, the matching-pair failures, the appropriate 45 branch, and the failed 23 switch imply the joint mass and entropy inequalities above. This establishes the implication from full-chain failure, without asserting that a single failed local repair is a lower bound for all chains.

## 7. Constant 64 and exact scope

Let s=tau/t. For s>16, applying the obstruction to r<s and passing to the limit gives s³ log s<=2048(L+1). The finite partition set and positive U_k make s finite. With Y=L+1 this also implies Y>8 log2>e.

The two inversion cases are correct. If s<=Y^(1/6), then s³<=sqrt Y<=2Y/log(e+L). Otherwise log s>log Y/6 gives s³<=12288Y/log Y<=24576Y/log(e+L). Since D=1+L/log(e+L)>=Y/log(e+L), both imply s<=32D^(1/3). The case s<=16 is immediate. Multiplication by t/T=2 gives the announced constant 64.

The accepted M13 family meets all three stated subclass hypotheses, including x2<1/2=x3 and affordable C4, so combining that accepted lower interface with this upper bound gives the matching asymptotic order within the subclass. No old construction was rerun during this review.

The theorem does not cover arbitrary nonmatching witnesses, a costly restricted middle refinement, or a same-half 23 pair without the stated boundary condition. The general six-state problem remains open. The sole suggested next question—removing C4 while retaining the matching and inexpensive cross-half pair hypotheses—respects this boundary.

Numerical/training runs and runtime: zero. This check is internal mathematical verification, not external originality certification or a neural-network benefit claim.
