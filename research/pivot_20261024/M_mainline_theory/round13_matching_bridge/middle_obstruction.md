# M13: preserved middle-exchange work before the family pivot

The costly-middle investigation was paused when the new unequal-mass
crossing-pair family was proposed. The following risk-valued exchange
was established before that pivot. It is a conditional 2/3/4 certificate,
not a full-chain theorem.

Assume the actual interval matching witness
\[
 P_3=12\mid34\mid56\prec P_2,\qquad
 R(P_2)\le tU_2,\quad R(P_3)\le tU_3,
\]
where \(P_2\) is either \(1234\mid56\) or \(12\mid3456\).
Suppose an independent low-risk four-cell witness has the particular
form
\[
 S_4=123\mid4\mid5\mid6,\qquad R(S_4)\le tU_4.
\]
Define \(A_3=123\mid4\mid56\). Since \(d_{56}\le R(P_3)\),
\[
 R(A_3)=R(S_4)+d_{56}\le tU_4+tU_3\le2tU_3.
\]
If \(P_2=1234\mid56\), take \(A_2=P_2\). If instead
\(P_2=12\mid3456\), take \(A_2=123\mid456\); then
\[
 R(A_2)=R(123)+R(456)
       \le R(S_4)+R(P_2)
       \le tU_4+tU_2\le2tU_2.
\]
Here \(R(456)\le R(3456)\le R(P_2)\) follows from entropy
superadditivity. In either case
\[
 S_4\prec A_3\prec A_2
\]
is an actual interval chain with respective normalized risks at most
\(t,2t,2t\). Reflection gives the corresponding assertion for
\(S_4=1\mid2\mid3\mid456\).

The exchange uses the true \(U_4\) budget to bound a new triple, and
uses an actual coarse ancestor to bound its complementary cell. It does
not promote a crossing pair inside \(S_4\) to a \(U_5\)-affordable pair.
An additional compatible fifth layer is still required for a full
2/3/4/5 result. No bound on the entropy of a union follows merely from
two overlapping cheap cells; that unproved implication was not used.

The present new-family verification is in `family_coarse.md`. The
fixed-witness costly-middle route is not claimed to classify all sources
or to prove the proposed fourth-root bound.
