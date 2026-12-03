# M15: positive same-chain exchanges retained from the search

This note records valid analytic exchanges for the M15 hypotheses.
The completed negative answer is in family_fine.md; these bounds
are not claimed to prove the proposed rate. There were no numerical
experiments.

Use the actual original matching \(P_3=12\mid34\mid56\), an allowed
parent \(P_2\), and the actual \(S_4\) at respective budgets
\(tU_3,tU_2,tU_4\). Assume \(\rho_{23}\le tU_5\). All displayed
ratios below have their own actual unrestricted \(U_k\) denominators.
The exact five-cell partition is always
\[
 S^{23}_5=1\mid23\mid4\mid5\mid6.
\]

Write
\[
 Y_{12}=m_1x_1+m_2x_2,\qquad B_3=m_3x_3,\qquad
 z_i=m_i(1-x_i),\qquad Z_{56}=z_5+z_6.
\]
Because \(x_3\) exceeds the mean of \(12\), adding atom 3 increases
the one fraction; because \(x_4\) is below the mean of \(56\), adding
atom 4 increases the zero fraction. Monotonicity of \(h(q)/q\)
therefore gives
\[
 R(123)\le(1+B_3/Y_{12})R(12),\qquad
 R(456)\le(1+z_4/Z_{56})R(56).                              \tag{1}
\]
No comparison between \(U_4\) and \(U_5\) is used to manufacture a
cheap fine pair.

## Shifted two-pair shape, old left parent

Suppose \(S_4=1\mid23\mid45\mid6\) and \(P_2=12\mid3456\).
Put \(v=B_3/Y_{12}\) and choose the exact layers
\[
 P'_3=123\mid45\mid6,\qquad P'_2=123\mid456.
\]
These, the original \(S_4\), and \(S^{23}_5\) form one nested chain.
Since \(R(456)\le R(3456)\),
\[
 R(P'_2)\le(1+v)R(12)+R(3456)\le(1+v)R(P_2).
\]
Also
\[
 R(P'_3)
 \le(1+v)R(12)+R(45)+H_6
 \le(1+v)R(P_3)+R(S_4).
\]
The four ratios, in order \(2,3,4,5\), are at most
\[
 \boxed{t(1+v),\quad t(2+v),\quad t,\quad t.}               \tag{2}
\]

## Shifted two-pair shape, old right parent

Suppose \(S_4=1\mid23\mid45\mid6\) and \(P_2=1234\mid56\).
Put \(u=z_4/Z_{56}\) and instead choose
\[
 P'_3=1\mid23\mid456,\qquad P'_2=123\mid456.
\]
Again the original \(S_4\) and \(S^{23}_5\) refine these layers.
The first inequality in
\[
 R(P'_2)\le R(1234)+(1+u)R(56)\le(1+u)R(P_2)
\]
uses (1) and monotonicity under deleting atom 4 from \(1234\).
Furthermore \(H_1+R(23)\le\rho_{23}\), so
\[
 R(P'_3)\le\rho_{23}+(1+u)R(56)
           \le tU_5+(1+u)tU_3.
\]
The four ratios are therefore at most
\[
 \boxed{t(1+u),\quad t(2+u),\quad t,\quad t.}               \tag{3}
\]

## Shape retaining the old pair 56

Suppose \(S_4=1\mid23\mid4\mid56\) and \(P_2=12\mid3456\).
Take
\[
 P'_3=123\mid4\mid56,\qquad P'_2=123\mid456.
\]
The same coarse bound as in (2) applies. This time
\[
 R(P'_3)\le(1+v)R(12)+H_4+R(56)\le(1+v)R(P_3),
\]
because \(H_4\le R(34)\). Thus the four ratios improve to
\[
 \boxed{t(1+v),\quad t(1+v),\quad t,\quad t.}               \tag{4}
\]

## Triple shape

If \(S_4=1\mid234\mid5\mid6\) and \(P_2=12\mid3456\), put
\[
 v_*=\frac{m_3x_3+m_4x_4}{Y_{12}}.
\]
Adding the whole group \(34\) to \(12\) similarly gives
\(R(1234)\le(1+v_*)R(12)\). Choose
\[
 P'_3=1234\mid5\mid6,\qquad P'_2=1234\mid56.
\]
These are coarsenings of \(S_4\), and the same fine pair 23 refines
\(S_4\). Their four ratios are at most
\[
 \boxed{t(1+v_*),\quad t(1+v_*),\quad t,\quad t.}           \tag{5}
\]
Indeed \(R(56)\le R(3456)\) controls the coarse layer and
\(H_5+H_6\le R(56)\) controls the three-cell layer.

These are genuine risk-valued exchanges and precise necessary transfer
ratios under full-chain failure. They are not constant bounds: the
family in family_fine.md satisfies the exact M15 input thresholds
and still has \(\tau_{2345}/T=\Theta(L^{1/3})\).
