# M24: the central tail switch closes by an overlapping-cell product

Pure analysis; numerical execution is zero. The initial task was
to test an anchor on 56 in the domain \(x_4<1/2<x_5\).
A shorter argument closes the remaining central test regime:
the ordered aggregates \(3,45,6\) make the actual fourth-layer
budget the input entropy of the required product inequality.
No midpoint restriction is needed for this new argument.

All original atoms remain indivisible. The flat minima \(U_k\),
same-source prices, and deterministic noncontiguous at-most
chain objective are unchanged.

## 1. Uniform certificates and the precise new conclusion

Let \(s\ge2\), \(v=U_5>0\), and assume the actual certificates
\[
\begin{gathered}
 P_2=12\mid3456,\quad P_3=12\mid34\mid56,\quad
 R(P_k)\le sU_k,\\
 S_3=1\mid2345\mid6,\quad S_4=1\mid23\mid45\mid6,\quad
 R(S_k)\le sU_k,\quad \rho_{23}\le sv.
\end{gathered}
\tag{1}
\]
Set
\[
 \ell=1+\log(1/\gamma),\quad c_0=2\log2,\quad
 p=U_2/v,\quad u=U_3/v,\quad\lambda=U_4/v.
\]
As usual \(H_i=m_i h(x_i)\), \(H_0\le v\),
\(d_E=R(E)-\sum_{i\in E}H_i\), and \(\rho_E=H_0+d_E\).
The exact-five partition retaining pair \(e\) is \(S_e\).

The new finite implication is
\[
 \boxed{
 r\ge16,\quad \lambda<r,\quad\tau>rs
 \quad\Longrightarrow\quad \ell>r^3/128.}
 \tag{2}
\]
It holds for arbitrary ordered posteriors. In particular it
closes the frozen remaining domain
\(\lambda<r<u/\lambda\), including
\(x_4<1/2<x_5\).
The additional condition \(u/\lambda>r\) is unnecessary
for this implication.

The accepted M22 complement is an independent input when
(2) is integrated into a theorem for every central source.
This note does not turn the \(r\)-dependent test inequality
\(\lambda<r\) into a source-class definition.

## 2. Accepted interfaces used at their stated scales

Under \(\tau>rs\), \(r\ge16\), \(q=r-1\), the actual
internal pair 45 has
\(\rho_{45}\le R(S_4)\le sU_4\).
The accepted M22 internal-pair theorem therefore gives
\[
 p>(r-2)^2.
 \tag{3}
\]
The true midpoint-partition flat bound, valid for every
ordered source, is
\[
 p\le1+\ell/c_0.
 \tag{4}
\]
This does not assume either actual coarse witness is
flat-optimal.

We also use the accepted directional increment
\(J(A,B)\le\ell\min(Z_A,Y_B)\) for ordered aggregate means.
For \(F\), homogeneous binary entropy, coordinate
monotonicity and
\(F(a,b)\ge c_0\min(a,b)\) are used only with actual
label masses.

## 3. An actual coarse-to-tail dichotomy

Put
\[
 B=R(123),\qquad D=R(456),\qquad G=R(3456).
\]
The coarse candidate \(1|23456\) can retain the actual
\(S_3,S_4,S_{23}\). Its failure, compared with
\(P_2=12|3456\), gives
\[
 \ell Z_2>qsU_2,
 \tag{5}
\]
because the risk difference is at most \(J(2,3456)\).

If \(B>qsU_2\), then
\[
 J(12,3)=B-R(12)-H_3>(r-2)sU_2,
\]
using \(R(12)+H_3\le R(P_3)\le sU_3\le sU_2\).
The directional bound gives
\(\ell Y_3>(r-2)sU_2\). Since
\[
 sv\ge\rho_{23}\ge F(Z_2,Y_3),
\]
equation (5) implies
\[
 \ell>c_0(r-2)p>c_0(r-2)^3>r^3/128.
 \tag{6}
\]
Thus this branch is already closed.

Otherwise \(B\le qsU_2\). The inequality
\(D\le G\le sU_2\) makes \(123|456\) an affordable
coarse candidate at threshold \(rs\).
If \(D\le qsU_3\), the complete chain
\[
 123\mid456
 \longrightarrow1\mid23\mid456
 \longrightarrow1\mid23\mid45\mid6
 \longrightarrow S_{23}
 \tag{7}
\]
has four ratios at most \(rs,rs,s,s\).
Its third risk is at most
\(\rho_{23}+D\le sv+qsU_3\le rsU_3\).
Consequently every remaining failure has
\[
 \boxed{D>qsU_3.}
 \tag{8}
\]

The original central \(S_3\) was not placed under
\(123|456\). Equation (7) explicitly uses a changed
third layer and pays its actual risk.

## 4. The other complete chain forces a large 345 risk

Now use \(\lambda<r\).
The exact chain
\[
 P_2\longrightarrow12\mid345\mid6
 \longrightarrow1\mid2\mid345\mid6
 \longrightarrow S_{45}
 \tag{9}
\]
has its first ratio at most \(s\).
Its third-layer risk differs from the actual \(S_3\) by
\[
 R(12|345|6)-R(1|2345|6)
 =d_{12}-J(2,345)\le d_{12}\le sU_3.
\]
Thus the third ratio is at most \(2s\).
The fourth risk is exactly \(\rho_{345}\), and
the finest risk obeys
\[
 \rho_{45}\le sU_4=s\lambda v<rsv.
\]
If \(\rho_{345}\le rsU_4\), all four ratios in (9)
would be at most \(rs\).
Therefore failure forces
\[
 \rho_{345}>rsU_4,\qquad
 E:=R(345)>rsU_4-v\ge qsU_4.
 \tag{10}
\]
The subtraction in (10) keeps the TOTAL baseline;
the last inequality uses \(sU_4\ge v\).

## 5. New product transfer: fourth-layer entropy pays the parent amplification

Apply the accepted ordered three-aggregate product to
\[
 A=3,\qquad B=45,\qquad C=6.
\]
Their means are ordered even if 45 crosses the midpoint.
Its two adjacent unions are exactly 345 and 456, and its
total union is the actual right cell 3456. Therefore
\[
 E D\le[H_3+R(45)+H_6]\,G.
 \tag{11}
\]
The entropy multiplying \(G\) is paid by the actual
fourth layer, not by \(U_3\):
\[
 H_3+R(45)+H_6
 \le H_1+R(23)+R(45)+H_6
 =R(S_4)\le sU_4.
 \tag{12}
\]
Combining (8), (10), (11), (12), and \(G\le sU_2\),
\[
 q^2s^2U_4U_3
 < E D
 \le sU_4\,G
 \le s^2U_4U_2.
\]
All denominators are positive since \(v>0\). Canceling
the same actual \(s^2U_4\) gives the new amplification
\[
 \boxed{U_2>q^2U_3,\qquad p>q^2u.}
 \tag{13}
\]
This uses lower bounds on both factors in a genuine
product upper bound. It does not reverse a product
inequality from a lower bound on only one factor.

A direct matching-chain observation supplies \(u>r\):
choose any compatible exact-four and exact-five
refinements of the actual \(P_3\).
Their risks are at most \(R(P_3)\le sU_3\), while
each denominator is at least \(v\); the coarse ratio
is at most \(s\). This is a complete chain of price
at most \(su\).
Thus \(\tau>rs\) implies \(u>r\), independently of
any previously imposed \(u/\lambda\) test.
Consequently
\[
 p>q^2r.
\]
The true flat bound (4) now yields
\[
 \ell>c_0(q^2r-1)>r^3/128.
 \tag{14}
\]
For \(r\ge16\), even \(q\ge r/2\) gives the relaxed
lower bound \(r^3/4-1>r^3/128\).
Together with (6), this proves (2).

Taking \(r=16\ell^{1/3}\) rules out the frozen remaining
failure case. The proof has no zero-label division or
posterior-interior assumption, so ties and endpoints
are included wherever the original certificates hold.
The displayed outputs are exact chains and hence
admissible for the at-most optimization.

## 6. The initial 56-anchor attempt: valid local fact and why it was superseded

The following restricted fact was obtained before (11).
It is retained to preserve the actual attempted route;
it is not required by the proof above.

In the originally assigned domain \(x_4<1/2<x_5\), put
\[
 W=R(56),\qquad z_{56}=Z_{56},\qquad z_i=m_i(1-x_i).
\]
If \(W>2v\), then \(z_5>0\). If \(z_6>0\), ordered
zero fractions give
\[
 W\le(1+z_5/z_6)H_6\le(1+z_5/z_6)v,
\]
hence \(z_5>z_6\); if \(z_6=0\), handle it directly.
In either case \(0<z_{56}\le2z_5\).
For \(a_{45}=1+z_4/z_{56}\), one has
\[
\begin{split}
 z_{56}\log a_{45}
 &\le2z_5\log(1+z_4/z_5)\\
 &\le2R(45)\le2sU_4.
\end{split}
\tag{15}
\]
Here \(Y_5\ge z_5\), and
\(R(45)\ge F(z_4,Y_5)\ge F(z_4,z_5)\)
pays the logarithm.
This correctly pays the error for adding atom 4 to 56
at the \(U_4\) scale.

It does not by itself pay the additional logarithmic
term from atom 3 when anchoring all of 3456 on 56.
A direct bound for that extra term can involve
\(R(345)\), which has only a \(U_3\)-scale actual
budget. Treating that as \(sU_4\) would be invalid.
No such substitution is made here.

The overlapping aggregate 45 in (11) removes this
unnecessary anchor-error problem: its input entropy
is exactly controlled at the needed fourth-layer
scale, while the two genuine chain failures retain
their different \(U_4\) and \(U_3\) scales.

The new conclusion is the closure of the specified
remaining central test regime. Integration with the
accepted complementary M22 exits belongs to the
round's main theorem. No matching lower family,
other remaining M22 interface, general \(G_6\) result,
external originality, or neural-network benefit is
asserted here.

