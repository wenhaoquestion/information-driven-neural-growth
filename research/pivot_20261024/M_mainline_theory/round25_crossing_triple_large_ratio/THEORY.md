# M25: the crossing-triple configuration has a midpoint-free cubic upper bound

Pure analysis; numerical execution is zero. Only the current
round is written. The proof below is new work for the M25
large-\(\lambda\) regime with \(x_4>1/2\).
The accepted small-ratio result is not reproved.


The integrated theorem is
\[
 \boxed{\tau\le16s[1+\log(1/\gamma)]^{1/3},\qquad
        \tau/T\le32[1+\log(1/\gamma)]^{1/3}\text{ at }s=2T.}
\tag{0}
\]
It holds for the specified actual crossing-triple configuration
without any midpoint restriction. This is an upper bound only;
no matching lower family or Theta assertion is made.

There are six original indivisible atoms with
\(m_i\ge\gamma>0\), \(\sum_i m_i=1\), and
\(0\le x_1\le\cdots\le x_6\le1\). Define
\[
 R(E)=M_Eh(x_E),\quad H_i=m_ih(x_i),\quad H_E=\sum_{i\in E}H_i,
 \quad J(A,B)=R(A\cup B)-R(A)-R(B).
\]
Entropy uses natural logarithms. For a pair \(e\), \(S_e\) is
its exact five-cell partition. The label masses are
\(Y_E=\sum_{i\in E}m_ix_i\) and \(Z_E=\sum_{i\in E}m_i(1-x_i)\).
Homogeneous binary entropy is
\[
 F(a,b)=(a+b)\log(a+b)-a\log a-b\log b,
\]
with continuous endpoint values. The original adjacent benchmark
is \(T=\max(\tau_{23},\tau_{34},\tau_{45})\); \(\tau\) optimizes
one whole nested 2/3/4/5 chain. A common witness threshold never
redefines that benchmark.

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
 L=\log(1/\gamma),\quad\ell=1+L,\quad c_0=2\log2,\quad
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
\(x_4\le1/2\) check in Section 7, this supplies the
full configuration's cubic theorem. No finite-obstruction
constant from the older \(x_3\ge1/2\) proof is needed.
At \(s=2T\), the new branch has normalized constant 32.

No exact-flat assumption, right-parent budget
\(R(1234)\le sU_2\), or hidden source-dependent
threshold factor is used. The two new fourth-layer
budgets are explicitly \(rsU_4\); their role is to
contradict \(\tau>rs\), not to invoke a whole theorem
requiring an actual \(sU_4\) witness.


## 7. Completing all parameter and posterior domains

The main new result is the large-ratio finite implication (2).
The remaining integration uses only previously accepted interfaces
and one bounded direct half-domain check.

For \(\lambda\le r\), the accepted M22 implication is
\(p>(r-2)^2\lambda\). With the same group obstruction (4),
this gives
\[
 \ell>c_0(r-1)(r-2)^2>r^3/128.
\]
The extra factor \(\lambda\) is not used outside that range.
No separate \(x_3\ge1/2\) input is needed: the new implication
(2) requires only \(x_4>1/2\), and includes that range directly.

For \(x_4\le1/2\), all original atoms 1--4 are in the left
half, including equality. Hence
\(c_0Y_{1234}\le H_1+H_2+H_3+H_4\le v\).
The actual right coarse ancestor has risk
\[
 R(1234|56)=R(P_3)+J(12,34)
       \le sU_2+\ell Y_{1234}\le sU_2+\ell v/c_0.
\]
Here the directional bound gives
\(J(12,34)\le\ell Y_{34}\le\ell Y_{1234}\).
This ancestor coarsens the actual \(S_3,S_4,S_{23}\).
Its failure forces
\[
 \ell>c_0(r-1)s p
       >c_0(r-1)s(r-2)^2>r^3/128.
\]
The last step uses only the all-lambda necessity (3).

These domains, together with (2), exhaust the original ordered
source class under a failure test. All cases therefore give
\(\tau>rs\Rightarrow\ell>r^3/128\) for \(r\ge16\).
Taking \(r=16\ell^{1/3}\) would make strict failure imply
\(\ell>32\ell\). This proves (0) with no midpoint restriction.

The original \(v>0\) keeps every risk denominator positive.
The only label divisions in the new low-tail route are within the
accepted finite tail estimate; its zero-label cases are explicitly
handled in Section 5.3. Every constructed output is an exact
nested partition of the six original states, hence is an admissible
competitor for the unrestricted noncontiguous at-most optimum.
No source atom is split or assigned an artificial mass floor.

The elementary \(R123>(r-1)sU_4\) entry and additional valid
fixed-factor transfers are preserved in
[flat_transfers.md](flat_transfers.md). They are not confused with
the conditional \(U_2\)-scale split in Section 5.1.
The intermediate tail relation and its budget limitation remain in
[triple_transfer.md](triple_transfer.md). A completed-TOTAL product
investigation is scoped separately in
[alternative_product.md](alternative_product.md); the main theorem
does not depend on that stronger auxiliary product.

The new theorem closes this crossing-triple configuration only.
No M15 matching lower membership or Theta claim is imported.
The affordable left class, the entire left class, and general
\(G_6\) remain outside the theorem. No external originality or
actual neural quality, scale, or total-cost benefit is certified.
Scientific numerical executions and runtime: zero.
