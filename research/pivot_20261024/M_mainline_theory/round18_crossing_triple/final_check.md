# M18 bounded independent proof check

On 2026-10-25, performed one bounded analytic check of the complete
arguments in `middle_branch.md` and `fine_branch.md`, followed by
one integration-consistency pass over `THEORY.md`. The latter pass
did not rederive the already checked branch proofs. No numerical
test, scan, old-source rerun, or additional mathematical expansion
was undertaken. The branch proofs and integrated main draft passed
with no blocking error.

## Checked mathematical points

1. **The denominator domain.** A finite cheap cross-half 23 witness
   forces U_5>0, so all U_k are positive and t=2T>=2. Endpoint means
   and repeated means are allowed wherever the strict forced gaps do
   not already exclude them.

2. **The group coarse interface.** Both 1234|56 and 1|23456 are actual
   ancestors of the stipulated S_3=1|234|56, so they each extend the
   same S_3/S_4/S_23 fine chain. The entropy differences are bounded
   using original atom/group masses m_2 and m_34, both at least gamma.
   Cross-half mass control uses R_234<=tU_4. The result therefore has
   the correct U_4 denominator:
   L+1>log(2)(r-1)U_2/U_4. No U_5 substitution is made.

3. **Small lambda, same-chain repair.** When lambda<r, refinement of
   S_4 makes fine 34 affordable at rtU_5. Failure of the two original
   matching repairs forces d_12,d_56>(r-1)tU_4, hence U_3>2(r-1)U_4.
   The new chain P_2 <- 12|345|6 <- 1|2|345|6 <- S_34 has third
   risk at most R(P_3)+rho_345. If rho_345<=rtU_4, the true U_3/U_4
   gap makes this less than 2tU_3; all four layers would fit. The
   inferred inequality rho_345>rtU_4 is therefore valid.

4. **Small lambda, anchor constants.** The baseline correction gives
   R_345>(rt lambda-1)U_5. The d_56 inequality gives
   R_56>(r-1)t lambda U_5. The zero-mass envelopes and the anchor at
   56 then give U_2/U_4>r(r-1)t lambda/8. The original actual P_2
   budget is sufficient; no flat optimality of that parent is assumed.
   Combining with the group interface gives the stated r^3/128
   obstruction with slack.

5. **Large lambda, true flat competitors.** In t<=r/2 and lambda>=r,
   the two legal flat-four competitors 1|23|45|6 and 1|23|4|56 imply
   d_45,d_56>=(lambda-t)U_5>=lambda U_5/2. These are lower bounds
   obtained from the actual unrestricted optimum. They do not assert
   fine affordability for either pair.

6. **The two large-lambda cases.** If rho_34>rtU_5, the proof correctly
   starts from R_34>(rt-1)U_5, then uses the (rt-2) correction in the
   minority-mass ratio. Together with 45 and 56, the anchor gives
   U_2/U_4>r lambda/64. If rho_34<=rtU_5, the second matching chain
   instead forces d_56>(r-1)tU_4, and the 456 anchor gives
   U_2/U_4>(r-1)lambda/16. No information about rho_12 is needed in
   this latter case. The cases exhaust the fine cost of 34.

7. **Large t and the common constant.** For t>r/2, the accepted M8
   bound tau<=4 sqrt(L+1) and tau>rt imply L+1>r^4/64, which is
   stronger than r^3/256 for r>=16. The two other branches also
   imply L+1>r^3/256. The standard choice r=16(L+1)^(1/3) would
   therefore yield tau/T<=32(L+1)^(1/3), with no sharp-constant claim.

8. **Endpoint divisions.** Positive d_56 forces z_5>0: otherwise
   ordering makes both 5 and 6 pure ones. Hence Z_56>0 before each
   anchor. The case z_6=0 is handled directly; z_4>0 in the large
   branch follows from ordering and the positive right-side gaps.
   The chord bound H_right>=2log(2)Z_right remains valid at x=1/2.
   The use of M8 on the positive-denominator closed posterior domain
   is justified by continuity of the finitely many chain objectives.

The proofs concern only the specified M18 witnesses. They do not
assert a matching lower family, a result for all seven middle shapes,
or a general six-state normalized upper bound. Numerical usage: zero.

## Integrated main-draft consistency

The main draft preserves the checked branch logic and all actual
budgets. Its C345 capacity-three identity is exactly
R(12|345|6)=rho_345+d_12; affordability is derived only after
U_3>2(r-1)U_4 has been established. There is no unconditional
2t third-layer assertion for that candidate.

The group coarse obstruction keeps U_4 in its denominator in the
statement, proof, small-lambda application, and both large-lambda
applications. Small lambda is handled for every t. Large lambda
splits exhaustively into t<=r/2 and t>r/2; in the former range the
two cases rho_34>rtU_5 and rho_34<=rtU_5 are exhaustive.

The common failure constant is 1/256. The final choice
r=16(L+1)^(1/3) correctly gives the contradiction
L+1>16(L+1), and hence tau/T<=32(L+1)^(1/3).

The sole old whole-chain theorem used is M8 in the large-t branch.
The main draft supplies its exact file/section reference and gives
the explicit fixed-mass perturbation
x_i(epsilon)=(1-epsilon)x_i+epsilon i/7. This has strictly ordered
interior means, preserves the original mass floor, and converges to
the given source. Positivity of U_5 and the finite partition/chain
sets justify convergence of the normalized minima. It is correctly
not required that these approximants preserve the special M18
witness hypotheses, since the invoked M8 bound is general.

The main draft handles all divided zero-label masses before use,
does not claim a matching lower bound, and does not import the M15
family. The auxiliary internal-34 lemma is correctly labeled as
unneeded by the main proof. No mathematical or formatting correction
was required in this integration pass.
