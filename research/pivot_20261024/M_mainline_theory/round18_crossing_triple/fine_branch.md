# M18: the entire large-\(\lambda\) branch has a cubic obstruction

This note resolves the large-\(\lambda=U_4/U_5\) branch of the
crossing-triple configuration, including the cases where 34,
12, or 56 cannot be purchased at the fine threshold. It keeps
the group-level coarse entropy denominator \(U_4\) intact:
a new lower bound for \(U_2/U_4\) supplies the missing two
powers of the failure threshold. No numerical work is used.

## 1. Exact scope and definitions

Use precisely the actual M18 witnesses:
\[
\begin{split}
&P_2=12\mid3456,\quad P_3=12\mid34\mid56,\quad
R(P_k)\le tU_k\quad(k=2,3),\\
&S_3=1\mid234\mid56,\quad S_4=1\mid234\mid5\mid6,\quad
R(S_k)\le tU_k\quad(k=3,4),\\
&\rho(23)\le tU_5,\qquad x_2\le1/2\le x_3.
\end{split}                                                   \tag{1}
\]
Here \(t=2T\) uses the actual same-source adjacent prices.
Set
\[
v=U_5>0,\quad \lambda=U_4/v,\quad \ell=L+1,\quad
c_0=2\log2,\quad q=r-1.
\]
The positive-denominator domain is explicit; \(t\ge2\).
A finite cheap cross-half witness itself excludes \(v=0\),
since positive original masses give
\(R(23)\ge F(m_2(1-x_2),m_3x_3)>0\).
Equal and endpoint posteriors are otherwise permitted.

**Proposition.** For \(r\ge16\), if
\[
\tau>rt,\qquad \lambda\ge r,
\]
then
\[
\boxed{\ell>r^3/256.}                                     \tag{2}
\]
The proof uses the previously accepted general upper bound
\(\tau\le4\sqrt{\ell}\) only when \(t>r/2\). In the main range
\(t\le r/2\), it is a direct risk and entropy argument for (1).

## 2. Group-level coarse input and valid whole-chain failures

The supplied two ancestors
\[
1234\mid56,\qquad1\mid23456
\]
both coarsen the actual \(S_3\). Each can be followed by
\(S_3,S_4,S_{23}\), whose finer three ratios are at most \(t\).
Under \(\tau>rt\), both resulting coarse risks exceed \(rtU_2\).

The source-level component-entropy bound therefore gives
\[
qtU_2<\min(m_2,m_{34})\ell,
\qquad m_{34}=m_3+m_4.
\]
Indeed the respective risk differences from the old \(P_2\)
are at most \(J(12,34)\) and \(J(3456,2)\). An added group
of mass \(m_{34}\ge\gamma\) or original atom of mass
\(m_2\ge\gamma\), with total union mass at most one, has
component entropy at most its mass times \(\ell\).

Put \(A=m_2(1-x_2)\) and \(B_{34}=m_3x_3+m_4x_4\).
The cross-half order gives
\(\min(m_2,m_{34})\le2\min(A,B_{34})\), while
\[
R(234)\ge F(A,B_{34})\ge c_0\min(A,B_{34}),
\qquad R(234)\le tU_4.
\]
Thus the valid group-level input is
\[
\boxed{\ell>(\log2)q\,U_2/U_4.}                           \tag{3}
\]
This retains the \(U_4\) denominator. The cheap pair 23 is
not used to pay the entropy of group 34.

We will also use the supplied matching repair
\[
P_2,\quad P_3,\quad1\mid2\mid34\mid56,\quad
S_{34}\ \hbox{or}\ S_{56}.                                \tag{4}
\]
Its four ratios are bounded by
\[
t,\quad t,\quad t+d_{56}/U_4,\quad
\min(\rho(34),\rho(56))/v.
\]
The fourth-risk bound follows because splitting 234 into
2 and 34 can only reduce the given \(S_4\) risk, before
merging 56. Every fine choice in (4) refines that fourth layer.

## 3. A large flat-four denominator forces two actual merge gaps

First assume
\[
t\le r/2,\qquad\lambda\ge r.                               \tag{5}
\]
The unrestricted flat-four minimization permits both actual
comparison partitions
\[
1\mid23\mid45\mid6,\qquad1\mid23\mid4\mid56.
\]
Their risks are \(\rho(23)+d_{45}\) and
\(\rho(23)+d_{56}\). Hence
\[
d_{45},d_{56}\ge U_4-\rho(23)
\ge(\lambda-t)v\ge\lambda v/2.                            \tag{6}
\]
The last step uses \(\lambda\ge r\ge2t\).
These are lower bounds from legal flat competitors.
They are not assertions that 45 or 56 is affordable at \(tU_5\).

Let \(z_i=m_i(1-x_i)\) for \(i=3,4,5,6\).
All four zero fractions are at most \(1/2\), so
\[
c_0Z_{3456}\le H_3+H_4+H_5+H_6\le H_0\le v.                \tag{7}
\]
In particular the entropy budget in all following anchors is
the true \(v=U_5\), not \(tU_4\).

If a leftward atom has zero mass \(z_i\) and its rightward
receiver has zero mass \(z_j>0\), monotonicity of \(h(u)/u\)
gives
\[
R(ij)\le(1+z_i/z_j)H_j\le(1+z_i/z_j)v.                    \tag{8}
\]
The same inequality holds for ordered groups with their actual
masses. We explicitly handle a zero receiver below.

For a subgroup \(E\subseteq G\subseteq3456\) with \(Z_E>0\),
the elementary entropy envelope and (7) give, with
\(a=Z_G/Z_E\ge1\),
\[
R(G)\ge aR(E)-Z_G(1+\log a),
\qquad
\boxed{R(G)/v\ge a\{R(E)/v-1/c_0\}.}                      \tag{9}
\]
It uses \(M_G\ge M_E\) and \(1+\log a\le a\).
No small fine-cell mass is silently assigned to an ancestor.

## 4. Case A: 34 itself is unaffordable at the fine threshold

Suppose
\[
\rho(34)>rtv.                                             \tag{10}
\]
This condition already implies \(\lambda>r\), because 34
is contained in the actual \(S_4\) cell 234.

By (6), \(d_{45},d_{56}>0\). In particular \(z_5>0\):
if \(x_5=1\), ordering makes \(x_6=1\), contrary to
\(d_{56}>0\). Also \(z_4>0\).
The actual pair TOTAL risks satisfy
\[
R(34)>(rt-1)v,\qquad R(45),R(56)\ge\lambda v/2.             \tag{11}
\]
Applying (8),
\[
z_3>(rt-2)z_4\ge(rt/2)z_4,\qquad
z_4\ge(\lambda/2-1)z_5\ge(\lambda/4)z_5.                  \tag{12}
\]
If \(z_6>0\), it also gives
\(z_5\ge(\lambda/2-1)z_6\), hence \(z_5\ge z_6\).
If \(z_6=0\), the ratio below equals one directly.
Thus
\[
\frac{z_5}{z_5+z_6}\ge\frac12.
\]
Anchor \(E=56\) inside \(G=3456\). Its zero-mass ratio obeys
\[
a\ge\frac{z_3}{z_5+z_6}>
\frac{rt}{2}\,\frac{\lambda}{4}\,\frac12
=\frac{rt\lambda}{16}.
\]
Since \(\lambda\ge16\), (11) gives
\(R(56)/v-1/c_0\ge\lambda/4\). Equation (9) therefore yields
\[
\boxed{R(3456)/v>rt\lambda^2/64.}                         \tag{13}
\]
The original actual coarse budget, without flat optimality,
gives
\[
U_2/U_4\ge\frac{R(3456)}{tU_4}
>\frac{r\lambda}{64}\ge\frac{r^2}{64}.
\]
Combining with (3),
\[
\ell>(\log2)q\,r^2/64>r^3/256,                            \tag{14}
\]
using \(q\ge r/2\) and \(\log2>1/2\).

This closes every source for which 34 is unavailable at the
test fine budget, independently of whether 12 or 56 is available.

## 5. Case B: 34 is affordable but the second matching repair fails

Now suppose
\[
\rho(34)\le rtv.                                          \tag{15}
\]
The complete chain (4) can use \(S_{34}\) at its finest level.
Since \(\tau>rt\), its fourth budget must fail, giving
\[
\boxed{d_{56}>qtU_4=qt\lambda v.}                         \tag{16}
\]
We do not need to infer anything about 12's fine affordability.

Again \(z_5>0\) follows from \(d_{56}>0\). From (6) and
(8),
\[
z_4\ge(\lambda/2-1)z_5\ge(\lambda/4)z_5.
\]
If \(z_6>0\), (16) and (8) give
\[
z_5>(qt\lambda-1)z_6.
\]
If \(z_6=0\), the same fraction statement holds directly.
In either case \(z_5/(z_5+z_6)\ge1/2\).

Use (9) with \(E=56\) and \(G=456\). Here
\[
a=\frac{Z_{456}}{z_5+z_6}>\lambda/8,\qquad
R(56)/v>qt\lambda.
\]
As \(qt\lambda\ge480\), one has
\(R(56)/v-1/c_0>qt\lambda/2\). Thus
\[
\boxed{R(456)/v>qt\lambda^2/16.}                          \tag{17}
\]
The original parent controls this actual subgroup:
\[
R(456)\le R(3456)\le R(P_2)\le tU_2.
\]
Consequently
\[
U_2/U_4>q\lambda/16.
\]
The group-level coarse lemma (3) now implies
\[
\ell>(\log2)q^2\lambda/16>r^3/128.                        \tag{18}
\]
In particular it implies the common constant in (2).

Cases A and B exhaust the possible fine cost of 34.
This proves (2) for every \(\lambda\ge r\) in range (5).

## 6. Large \(t\) and endpoint domains

If \(t>r/2\), use the accepted general M8 complete-chain
bound, read-only:
\[
\tau\le\frac{1+\sqrt{L+1}}{\log2}\le4\sqrt{\ell}.
\]
The exact earlier reference is
round8_all_levels/THEORY.md, Section 1, equations (2)--(3).
Its proof is not rerun. As already made explicit in M16, it
extends to tied or endpoint posteriors on \(U_5>0\) by
approximating only the posteriors and using continuity of the
finitely many partition and chain objectives.

Failure gives \(4\sqrt{\ell}>\!rt>r^2/2\), hence
\[
\ell>r^4/64\ge r^3/4>r^3/256
\]
for \(r\ge16\). This finishes (2) without imposing any
restriction on \(t\).

All denominators within the main entropy proof are legitimate:
(6) or (16) makes \(z_5>0\), hence \(Z_{56}>0\);
\(z_4>0\) follows from ordering. A possibly pure final
atom has \(z_6=0\) and is treated directly, never by
division. The same-half chord remains valid at posterior
\(1/2\), and equal means are permitted except where a
strictly positive forced gap excludes them.

## 7. New result and remaining scope

The new mechanism is the pair of true flat-four comparisons (6).
They turn the large \(U_4/U_5\) factor into two lower bounds on
right-side entropy, allowing an anchor to produce
\(U_2/U_4\) of quadratic order in \(r\). The group-level
coarse lemma consequently suffices with its original \(U_4\)
denominator; no false \(U_5\) upgrade is made.

This note proves the large-\(\lambda\) obstruction, and in
particular the entire branch where 34 cannot meet the fine
budget. It does not by itself settle the remaining
\(\lambda<r\) branch. That branch makes 34 affordable and
requires handling the two resulting large matching gaps.
There is no claimed lower family or \(\Theta\) order for the
new configuration, and no general six-state upper claim.
Numerical usage and writes outside M18 are zero.

