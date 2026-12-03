# M25: a 56-risk split closes the large-ratio crossing triple

Pure analysis; numerical execution is zero. Only the current
round is written. The proof below is new work for the M25
large-\(\lambda\) regime with \(x_4>1/2\).
The accepted small-ratio result is not reproved.

## 1. Uniform setting and finite result

Fix an actual common threshold \(s\ge2\):
\[
\begin{gathered}
 P_2=12\mid3456,\quad P_3=12\mid34\mid56,\quad
 R(P_k)\le sU_k,\\
 S_3=1\mid234\mid56,\quad S_4=1\mid234\mid5\mid6,\quad
 R(S_k)\le sU_k,\quad \rho_{23}\le sv,\quad v=U_5>0.
\end{gathered}
\tag{1}
\]
All \(U_k\) are the same source's true noncontiguous at-most
TOTAL-risk flat minima. The original masses are at least
\(\gamma\), and the posteriors are ordered. Put
\[
 \ell=1+\log(1/\gamma),\quad c_0=2\log2,\quad
 p=U_2/v,\quad u=U_3/v,\quad\lambda=U_4/v.
\]
Write \(H_0=\sum_iH_i\le v\),
\(d_E=R(E)-\sum_{i\in E}H_i\), and \(\rho_E=H_0+d_E\).
Set
\[
 B=R(123),\quad D=R(456),\quad G=R(3456),\quad W=R(56).
\]

The new finite implication is
\[
\boxed{
 r\ge16,\quad \lambda>r,\quad x_4>1/2,\quad \tau>rs
 \ \Longrightarrow\ \ell>r^3/128.}
\tag{2}
\]
It closes the frozen remaining test domain and in fact never
requires a midpoint condition on atom3. Here
\(\lambda>r\) is a failure-test condition, not a
source class defined independently of \(r\).

All displayed outputs are complete exact chains and hence
are admissible for the original at-most objective.
The same threshold \(s\) is retained throughout; there
is no source-dependent enlargement of a known theorem's
witness threshold.

## 2. Accepted inputs at their precise scopes

Under failure \(\tau>rs\), write \(q=r-1\).
The actual fourth layer pays
\[
 \rho_{34}\le R(S_4)\le sU_4.
\]
The accepted M22 internal-pair argument gives, for every
\(\lambda\),
\[
 p>(r-2)^2.
 \tag{3}
\]
It does not give an extra factor \(\lambda\) in the
present large-\(\lambda\) regime.

The two actual coarse ancestors \(1234|56\) and
\(1|23456\), followed by \(S_3,S_4,S_{23}\), also give
the accepted group-entropy obstruction
\[
 \boxed{\ell>c_0q\,p/\lambda.}
 \tag{4}
\]
For scope, their excesses over the original \(P_2\) are
at most \(\ell Y_{34}\) and \(\ell Z_2\), respectively.
The actual \(R(234)\le sU_4\) pays
\(F(Z_2,Y_{34})\).
Thus (4) has the \(U_4\) denominator; it is not an
\(U_5\)-budget inequality.

The true half-partition flat bound is
\[
 p\le1+\ell/c_0.
 \tag{5}
\]

We use the accepted global M8 upper bound only to remove
large common thresholds. Its original exact statement is
in ../round8_all_levels/THEORY.md, Section 1, equations
(2)--(3):
\[
 \tau\le \frac{1+\sqrt\ell}{\log2}\le4\sqrt\ell.
 \tag{6}
\]
Only that statement was read, not its proof.
The relaxed inequality uses \(\ell\ge1\) and
\(\log2\ge1/2\).
The accepted finite-partition continuity extension applies
to tied and endpoint posteriors when \(v>0\): the global
theorem does not need the current certificates to survive
a perturbation.

Finally, the ordered three-aggregate product is used in
the exact form
\[
 R(A\cup B)R(B\cup C)
 \le[R(A)+R(B)+R(C)]R(A\cup B\cup C).
 \tag{7}
\]
No reverse-product inference from only one large factor
is made.

## 3. Large common thresholds already close

Assume the hypotheses of (2).
If \(s>r/2\), then (6) and \(\tau>rs\) imply
\[
 \ell>\frac{r^2s^2}{16}>
 \frac{r^4}{64}\ge\frac{r^3}{4}>
 \frac{r^3}{128}.
 \tag{8}
\]
We may therefore suppose for the remaining argument that
\[
 s\le r/2<\lambda/2.
 \tag{9}
\]

## 4. Large 56 risk: a genuine flat-four candidate supplies 45

First suppose
\[
 W>qsU_4.
 \tag{10}
\]
The exact-four partition \(1|23|45|6\) is a legitimate
candidate for the true \(U_4\). Its risk is
\(\rho_{23}+d_{45}\), so
\[
 U_4\le\rho_{23}+d_{45}\le sv+d_{45}.
\]
Consequently
\[
 R(45)\ge d_{45}\ge(\lambda-s)v>\lambda v/2.
 \tag{11}
\]
This is a lower bound from a real flat candidate. It
does not assert that \(1|23|45|6\) has the actual
\(sU_4\) budget.

Apply (7) to ordered original atoms \(4,5,6\):
\[
 R(45)W\le(H_4+H_5+H_6)D\le vD.
\]
Using (10)--(11),
\[
 D>\frac{q s\lambda^2v}{2}.
\]
Since \(D\le G\le R(P_2)\le sU_2\), this gives
\[
 p>\frac{q\lambda^2}{2},\qquad
 \frac p\lambda>\frac{q\lambda}{2}>\frac{qr}{2}.
\]
The correctly scaled group obstruction (4) now yields
\[
 \ell>\frac{c_0q^2\lambda}{2}>
 \frac{c_0q^2r}{2}>\frac{r^3}{128}.
 \tag{12}
\]
For example \(q\ge r/2\), \(c_0>1\), gives the
stronger relaxed lower bound \(r^3/8\).

The factor \(\lambda\) has been kept throughout and
canceled only against the actual \(p/\lambda\)
obstruction.

## 5. Small 56 risk: two new fourth layers fit the failure threshold

It remains to suppose
\[
 W\le qsU_4.
 \tag{13}
\]
This does not claim \(W\le sU_4\). The new fourth
layers below are paid at the tested \(rsU_4\)
threshold, which is sufficient for a failure argument.

### 5.1 Either the \(U_2\) scale closes, or the right tail is large

The actual coarse candidate \(1|23456\), with
\(S_3,S_4,S_{23}\), must have risk greater than \(rsU_2\).
Its difference from \(P_2\) is at most \(J(2,3456)\),
so the accepted directional bound gives
\[
 \ell Z_2>qsU_2.
 \tag{14}
\]

If \(B>qsU_2\), then
\[
 J(12,3)=B-R(12)-H_3>(r-2)sU_2,
\]
because \(R(12)+H_3\le R(P_3)\le sU_3\le sU_2\).
Hence \(\ell Y_3>(r-2)sU_2\).
The actual cheap pair pays
\[
 sv\ge\rho_{23}\ge F(Z_2,Y_3)
 \ge c_0\min(Z_2,Y_3).
\]
Together with (3) and (14), this yields
\[
 \ell>c_0(r-2)p>c_0(r-2)^3>r^3/128.
 \tag{15}
\]
This branch is finished.

Otherwise \(B\le qsU_2\).
The candidate \(123|456\) is affordable at the coarse
failure threshold since \(D\le G\le sU_2\).
Use the actual complete chain
\[
 123\mid456
 \longrightarrow1\mid23\mid456
 \longrightarrow1\mid23\mid4\mid56
 \longrightarrow S_{23}.
 \tag{16}
\]
The new fourth risk is
\[
 \rho_{23}+d_{56}\le sv+W
 \le sv+qsU_4\le rsU_4.
 \tag{17}
\]
If \(D\le qsU_3\), its third risk is at most
\(\rho_{23}+D\le rsU_3\).
Its coarse and fine risks are at most \(rsU_2,sv\).
Thus full failure forces
\[
 \boxed{D>qsU_3.}
 \tag{18}
\]

The original triple-234 fourth layer is not incorrectly
placed under the new third layer in (16).
It has been replaced by the explicitly budgeted
\(1|23|4|56\).

### 5.2 The original matching chain forces a large 34 risk

Use
\[
 P_2\longrightarrow P_3
 \longrightarrow1\mid2\mid34\mid56
 \longrightarrow S_{34}.
 \tag{19}
\]
The new fourth risk is
\[
 \rho_{34}+d_{56}\le sU_4+W\le rsU_4,
 \tag{20}
\]
because the actual triple-234 fourth layer pays
\(\rho_{34}\le sU_4\).
The two coarse ratios are at most \(s\).
If \(\rho_{34}\le rsv\), (19) would be a successful
full chain. Therefore
\[
 \rho_{34}>rsv,\qquad
 \boxed{R(34)>rsv-v\ge qsv.}
 \tag{21}
\]
In particular \(R(34)\le R(P_3)\le sU_3\) implies
\(u>q\).

### 5.3 Finite application of the accepted M23 tail entropy lemma

The accepted M23 tail-transfer lemma uses the following
entropy inputs:
\[
\begin{gathered}
 x_4>1/2,\quad H_0\le v,\quad
 D>qsU_3,\quad R(34)>qsv,\\
 R(34),R(56)\le sU_3,\quad
 G\le sU_2,\quad r\ge16,\ s\ge2.
\end{gathered}
\tag{22}
\]
Every item in (22) has now been established from the
current M25 certificates and the actual chains (16),
(19). In particular the lemma does not require that
the new fourth layer in (16) have budget \(sU_4\).

Its conclusion, paid by the actual risk \(R(34)\), is
\[
 \boxed{p>\frac{q^2s u}{4}>
             \frac{q^3s}{4}\ge\frac{q^3}{2}.}
 \tag{23}
\]
For precision about its scope, write \(z=Z_{456}\)
and \(a=Z_{3456}/z\). The accepted lemma proves
\(z\le2z_4\), \(a>qs/2\), and
\[
 z\log a\le2R(34)\le2sU_3.
\]
Only \(z\), the minority mass of the true right-half
tail 456, is bounded by \(v/c_0\).
The mixed ancestor's \(Z_{3456}\) is never bounded
by \(H_0/c_0\).
Thus the anchor error is less than \(D/2\), yielding
\(G>q^2s^2U_3/4\), which is (23) after the actual
parent budget.

The zero-label cases are already part of that finite
interface: \(z_4=0\) would force the entire ordered
tail 456 to be pure one and \(D=0\), contradicting
(18); if \(Z_{56}=0\), simply \(z=z_4>0\).
There is no suppressed zero denominator or new
half-domain assumption.

Combining (23) with the true flat bound (5) gives
\[
 \ell>c_0(q^3/2-1)>r^3/128.
 \tag{24}
\]
This closes the small-\(W\) branch.

## 6. Result and normalization

The alternatives \(s>r/2\), \(W>qsU_4\), and
\(W\le qsU_4\) exhaust the frozen large-\(\lambda\)
crossing regime. Equations (8), (12), (15), and (24)
prove the finite implication (2).

Taking \(r=16\ell^{1/3}\) rules out this remaining
failure case for every \(x_4>1/2\). Together with the
accepted small-ratio M22 result and the finite
\(x_4\le1/2\) check in THEORY.md, this supplies the
full configuration's cubic theorem. No finite-obstruction
constant from the older \(x_3\ge1/2\) proof is needed.
At \(s=2T\), the new branch has normalized constant 32.

No exact-flat assumption, right-parent budget
\(R(1234)\le sU_2\), or hidden source-dependent
threshold factor is used. The two new fourth-layer
budgets are explicitly \(rsU_4\); their role is to
contradict \(\tau>rs\), not to invoke a whole theorem
requiring an actual \(sU_4\) witness.

## 7. Retained intermediate tail-transfer lemma

Before the successful split above, the following
valid relation was obtained:
\[
 R(45)\ge(\lambda-s)v,\qquad
 U_3\le \rho_{234}+d_{56}\le sU_4+W.
\]
Using (7) on 456 gives
\[
 D\ge(\lambda-s)W.
 \tag{25}
\]
If \(\lambda\ge s\) and \(W>K sU_4\) for a fixed \(K>0\), the second
inequality gives
\[
 D\ge
 \frac{\lambda-s}{1+1/K}\,U_3.
\]
This alone is not a \(qsU_3\) lower bound: the missing
factor \(s\) cannot be discarded. The successful
argument does not make that substitution. Instead it
splits at the actual threshold \(W=qsU_4\); the high
side uses the correctly scaled group obstruction,
and the low side pays new fourth layers explicitly.

The all-chain proof above was independently checked
in short form by the two other analytic agents before
this write-up. A separate bounded integration review
belongs to the main round workflow. No numerical
execution, old-proof rerun, unrelated-interface
extension, matching lower-bound claim, or general
\(G_6\) conclusion is made here.

