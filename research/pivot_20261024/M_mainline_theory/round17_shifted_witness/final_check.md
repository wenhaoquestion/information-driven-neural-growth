# M17 bounded independent proof check

Reviewed the complete proof in `central_entropy.md` on 2026-10-25,
after independently deriving the cross-half amplification argument in
`independent_central.md`. Subsequently checked `THEORY.md` once for
integration consistency with that already checked proof. The latter
pass did not restart the mathematical investigation. No numerical
test or old-source rerun was used. No blocking error was found.

## Checked claims

1. **Actual chains.** The parent 123|456 is used only with the NEW
   third layer 123|45|6. Both that chain and the right parent
   1|23456 attach to the stated S_4/S_23. The two repair chains
   using 12|345|6 have the advertised third-layer bound 2tU_3;
   fine pairs 34 and 45 both refine their triple-345 fourth layer.
   Every candidate's four denominators are the actual unrestricted U_k.

2. **New U_3 entropy obstruction.** The inequality
   R_12+H_3<=R(P_3)<=tU_3 correctly retains H_3 when converting a
   large R_123 to a Jensen-gap bound. Component-indicator entropy
   gives J(D,i)<=m_i(L+1) for original atom i. The cheap cross-half
   pair then bounds min(m_2,m_3), yielding
   L+1>log(2)(r-2)U_3/U_5. No M16 U_2 conclusion is imported.

3. **Small lambda.** S_4 really supplies rho_45<=tU_4<rtU_5,
   so the triple-345 repair is a legal complete-chain alternative.
   Its failure gives rho(345)>rtU_4. The subtraction of H_0 is
   retained as R_345>rtU_4-U_5. The right-half envelope makes
   Z_345<=2z_3. The cheap pair controls
   Z_345 log(1+A/Z_345)<=2tU_5, and only the intrinsic entropy of
   345 is used to control Z_345. The central 2345 cell is never
   falsely assumed to be a same-half cell. These bounds prove the
   claimed quadratic U_3/U_5 estimate.

4. **Large lambda.** The middle-failure and fine-failure alternatives
   are exhaustive. If U_3/U_4<=r, the triple-345 fourth layer is
   affordable by rho(345)<=R(S_3)<=tU_3. Its fine alternative 34
   therefore forces both rho_34 and rho_45 above rtU_5. The correct
   TOTAL pair lower bounds are (rt-1)U_5. After the minority-mass
   envelope and the anchor correction 1/(2log 2), the proof uses
   (rt-2)^2/2, which is valid. It follows that U_3/U_5>r^2/4.

5. **All boundary cases.** The finite cheap-cross-pair certificate
   excludes U_5=0. In the small-lambda branch Z_45=0 is treated
   separately before any division. In the large-lambda branch
   z_4>0 is forced by expensive 45; z_5=0 is explicitly allowed.
   All remaining denominators are positive when introduced.
   Repeated means do not invalidate any envelope or chain, and the
   proof never needs strict interval-flat uniqueness.

6. **Finite constant and scope.** The resulting failure implication
   L+1>r^3/128 for r>=16 is conservative. Setting
   r=16(L+1)^(1/3) gives the contradiction L+1>32(L+1), hence
   tau/T<=32(L+1)^(1/3). No large-t branch, M16 transfer, numerical
   argument, matching lower family, or general six-state conclusion
   is required or claimed.

The notation in `central_entropy.md` distinguishes B=m_3x_3 from
B_0=tU_5. The small-branch line Z<=2z_3<=2B uses the former;
the logarithmic-error budget uses the latter. This was checked
explicitly and introduces no budget substitution.

## Main-draft integration consistency

The final `THEORY.md` preserves the checked hypotheses, chains and
constants. In particular:

* Lemma 2 independently assumes rho_345>rtU_4 in addition to
  tau>rt and r>=16. The small-lambda use proves this assumption by
  failure of C345(45); it is not silently inferred in another branch.
* The M/F alternatives from C12 may overlap, and their union is
  exhaustive. The M branch splits at lambda=r. The F branch implies
  lambda>r and splits at U_3/U_4=r. These are the same exhaustive
  cases as the checked note, reorganized without an extra premise.
* Every use of a 2t third-layer budget is under r>=16. Every entropy
  simplification uses t>=2. The large-lambda fine branch retains the
  (rt-1) and (rt-2) corrections before its r^2t^2/8 bound.
* The finite inversion remains r=16(L+1)^(1/3), yielding exactly
  tau/T<=32(L+1)^(1/3). The listed candidates are actual complete
  chains; the fine choice in C12 means selecting either of its two
  expressly displayed legal refinements.
* The main draft explicitly declines a matching lower bound for the
  central subclass and does not import the M15 family. Its scope
  excludes the reflected coarse parent, other witnesses, and general
  six-state sources.

No mathematical or presentation correction was required in this
integration pass.

Verdict: the full central-configuration upper proof is accepted within
its stated scope. Numerical executions: zero. No external originality,
neural training benefit, or matching Theta order is certified.
