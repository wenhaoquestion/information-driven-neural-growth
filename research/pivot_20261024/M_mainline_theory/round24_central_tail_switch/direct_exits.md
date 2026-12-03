# M24: finite direct exits for the central configuration

This note checks the supplied direct exits for the frozen central
configuration. It does not reopen the old second-crossing proof or
address another M22 interface. The full central theorem was subsequently
completed by the product argument in THEORY.md. The remaining-scope
discussion below describes these direct exits alone, not the final
status of M24.

Use original ordered binary posteriors, six positive original masses
at least \(\gamma\), and the true unrestricted TOTAL minima \(U_k\).
Write
\[
 v=U_5>0,\quad \ell=1+\log(1/\gamma),\quad c_0=2\log2,
 \quad p=U_2/v,\quad u=U_3/v,\quad\lambda=U_4/v.
\]
The actual common threshold \(s\ge2\) supplies
\[
\begin{gathered}
 P_2=12|3456,\quad P_3=12|34|56,\quad R(P_k)\le sU_k,\\
 S_3=1|2345|6,\quad S_4=1|23|45|6,\quad R(S_k)\le sU_k,
 \qquad \rho_{23}\le sv.
\end{gathered}                                                    \tag{1}
\]
The question takes \(s=t=2T\); changing a common threshold below
does not redefine \(T\).

For a failure test let \(r\ge16\), \(q=r-1\), and suppose
\(\tau>rs\). The accepted M22 reduction already supplies a cubic
obstruction outside
\[
                         \lambda<r<U_3/U_4.             \tag{2}
\]
All uses of (2) below are conditional on excluding those already
closed branches. It is not a source class independent of \(r\).

## 1. The coarse dichotomy remains a complete-chain argument

Put \(B=R(123)\), \(D=R(456)\), and \(G=R(3456)\).
The actual \(S_4\) supplies \(\rho_{45}\le sU_4\), so the accepted
internal-pair result gives \(p>(r-2)^2\).

The ancestor \(1|23456\) attaches to the actual
\(S_3,S_4,S_{23}\). Its failure and the directional increment
give
\[
                         \ell Z_2>qsU_2.                \tag{3}
\]
If \(B>qsU_2\), then
\[
 J(12,3)=B-R(12)-H_3>(r-2)sU_2,
\]
because \(R(12)+H_3\le R(P_3)\le sU_3\le sU_2\).
Consequently \(\ell Y_3>(r-2)sU_2\).
The cheap23 total entropy pays \(F(Z_2,Y_3)\), yielding
\[
 \ell>c_0(r-2)p>c_0(r-2)^3>r^3/128.                    \tag{4}
\]

Otherwise \(B\le qsU_2\). Since \(D\le G\le sU_2\), the
coarse layer \(123|456\) costs at most \(rsU_2\).
The new complete chain is
\[
 123|456\ \longrightarrow\
 1|23|456\ \longrightarrow\
 1|23|45|6\ \longrightarrow S_{23}.                    \tag{5}
\]
The third risk is at most
\(\rho_{23}+D\le sv+D\).
Thus, if \(D\le qsU_3\), its four prices are at most
\(rs,rs,s,s\). All partitions are exact and nested.
Full failure therefore forces
\[
                              D>qsU_3                  \tag{6}
\]
unless (4) has already supplied the cubic obstruction.

The current central fourth layer refines the new \(1|23|456\).
No use is made of the old second-crossing third layer.

## 2. The triple345 chain and its precise mass consequence

Under \(\lambda<r\), the fine45 certificate has risk
\(\rho_{45}\le sU_4<rsv\).
Move atom2 from the central cell to singleton1, obtaining
\[
 Q_3=12|345|6.
\]
The exact difference from the actual central third layer is at
most \(d_{12}\): removing atom2 saves at least \(H_2\), and
adding it to atom1 costs \(H_2+d_{12}\).
Therefore \(R(Q_3)\le2sU_3\).

Consider the complete chain
\[
 P_2\ \longrightarrow\
 12|345|6\ \longrightarrow\
 1|2|345|6\ \longrightarrow S_{45}.                    \tag{7}
\]
Its first, third-capacity, and fifth-capacity prices are at most
\(s,2s,r s\), respectively. Its fourth risk is exactly
\(\rho_{345}\). Hence full failure gives
\[
                         \rho_{345}>rsU_4.              \tag{8}
\]
Although the fourth layer also has risk at most \(sU_3\),
that is not a \(U_4\) budget.

Now assume the large-tail branch (6). Write
\(z_i=m_i(1-x_i)\) and \(Z_{45}=z_4+z_5\).
The case \(Z_{45}=0\) would force \(x_4=x_5=x_6=1\),
and hence \(D=0\), contradicting (6). Thus \(Z_{45}>0\).

The ordered entropy-per-zero-label inequality gives
\[
 R(345)\le(1+z_3/Z_{45})R(45).
\]
Including the outside intrinsic entropies shows the TOTAL
comparison
\[
 \rho_{345}\le(1+z_3/Z_{45})\rho_{45}.                  \tag{9}
\]
Indeed, with \(H_{\rm out}=H_1+H_2+H_6\), the left side is
\(H_{\rm out}+R(345)\), whereas
\(\rho_{45}=H_{\rm out}+H_3+R(45)\).
Equations (8),(9), and \(\rho_{45}\le sU_4\) imply
\[
                              z_3>qZ_{45}.              \tag{10}
\]

Also \(D>qsU_3\ge qR(56)\).
If \(z_4=0\), ordering again makes \(D=0\), so \(z_4>0\).
If \(Z_{56}>0\), zero-label monotonicity gives
\[
 D\le(1+z_4/Z_{56})R(56),
 \qquad z_4>(q-1)Z_{56}.
\]
If \(Z_{56}=0\), no division is needed. Thus in all cases
\[
                  0<z_4\le Z_{456}\le2z_4.             \tag{11}
\]
These statements do not require 456 to lie in a single half.
They also do not supply the unavailable assertion
\(R(34)>qsv\).

## 3. The \(x_4\ge1/2\) exit, including equality

Suppose \(x_4\ge1/2\). Then all atoms of 456 are in the
right half. Write
\[
 z=Z_{456},\quad Z=Z_{3456}=z_3+z,\quad a=Z/z.
\]
Equation (6) excludes \(z=0\), and
\[
 c_0z\le H_{456}\le v.                                 \tag{12}
\]
This minority bound is applied only to 456.

From (10),(11),
\[
 a=1+z_3/z>1+q/2>q/2.                                 \tag{13}
\]
There is no extra factor \(s\) in this amplification estimate.
The difference from the M23 \(qs/2\) estimate must be retained.

The same elementary entropy envelope gives
\[
                       G\ge a[D-z(1+\log a)].           \tag{14}
\]
Its logarithmic error is paid by the actual 34 cell:
\(Y_4\ge z_4\), including \(x_4=1/2\), and hence
\[
\begin{split}
 R(34)&\ge F(z_3,Y_4)\ge F(z_3,z_4)
        \ge z_4\log(1+z_3/z_4),\\
 z\log a&\le2z_4\log(1+z_3/z_4)
          \le2R(34)\le2sU_3.
\end{split}                                                    \tag{15}
\]
Together with (12), this gives
\[
 z(1+\log a)\le2sU_3+U_3/c_0
                  <qsU_3/2<D/2.                       \tag{16}
\]
Thus
\[
 G>\frac{qD}{4}>\frac{q^2sU_3}{4},
 \qquad
 p>\frac{q^2u}{4}.                                     \tag{17}
\]
The remaining M22 test domain (2) gives
\(u>r\lambda\ge r\), so
\[
 p>\frac{q^2r}{4}.
\]
Apply the accepted true-flat2 bound \(p\le1+\ell/c_0\):
\[
 \ell>c_0(q^2r/4-1)>r^3/128.                           \tag{18}
\]
For the relaxed final constant, \(q\ge r/2\) and \(r\ge16\)
suffice.

The branches removed before (2) and (6) already have the same
cubic obstruction. Therefore this direct combination proves
\[
 \boxed{x_4\ge1/2\quad\Longrightarrow\quad
        \tau\le16s\ell^{1/3}.}                         \tag{19}
\]
At \(s=2T\), its normalized constant is 32.
When \(x_4=1\), the large-tail branch is impossible; this is
handled before any zero-label division.

## 4. The \(x_5\le1/2\) exit, including equality

Now suppose \(x_5\le1/2\). All atoms 1--5 lie in the left
half. In the remaining test domain \(\lambda<r\), use
\[
 12345|6\ \longrightarrow\
 S_3\ \longrightarrow S_4\ \longrightarrow S_{45}.       \tag{20}
\]
These are nested. The three finer prices are at most
\(s,s,r s\), because fine45 is paid by
\(\rho_{45}\le sU_4<rsv\).

The original-mass entropy envelope on the genuine left-half
group 12345 gives
\[
 R(12345)+H_6
 \le H_0+\ell Y_{12345}
 \le v+\ell v/c_0.                                    \tag{21}
\]
If the left group's one-label mass is zero, its risk is zero
and the same inequality holds directly.
No half assumption on atom6 is needed.

Full failure of (20) therefore gives
\[
 \ell>c_0(rs p-1)
      >c_0[rs(r-2)^2-1]>r^3/128.                      \tag{22}
\]
Here the all-\(\lambda\) internal-pair necessity
\(p>(r-2)^2\) is used at its actual coarse scale.
The already closed complement of (2) covers the other ranges.

Thus
\[
 \boxed{x_5\le1/2\quad\Longrightarrow\quad
        \tau\le16s\ell^{1/3}.}                         \tag{23}
\]
Equality \(x_5=1/2\) is included by the same bounded entropy
chord, without a limiting argument.

Equations (19),(23) leave exactly
\(x_4<1/2<x_5\) as the new posterior domain after these exits.
They do not certify that every source in that domain is hard.

## 5. Fixed-gap transfer to the accepted second crossing

For a fixed source-independent \(K\ge0\), suppose
\[
                             d_{56}\le K sU_4.          \tag{24}
\]
Construct
\[
 \widehat S_3=1|234|56,\qquad
 \widehat S_4=1|23|4|56.
\]
Removing atom5 from 2345 and adding it to singleton6 changes
the third risk by at most \(d_{56}\). Hence
\[
 R(\widehat S_3)\le R(S_3)+d_{56}
 \le sU_3+KsU_4\le(1+K)sU_3.
\]
The fourth risk has the exact TOTAL form
\[
 R(\widehat S_4)=\rho_{23}+d_{56}
 \le sv+KsU_4\le(1+K)sU_4.                            \tag{25}
\]
The new third and fourth layers are nested and retain fine23.
The old parent, matching third, and cheap23 certificates also
meet the uniform threshold \(s'=(1+K)s\ge2\).

The accepted all-posterior second-crossing theorem therefore
applies directly, giving
\[
 \boxed{\tau\le16(1+K)s\ell^{1/3}.}                    \tag{26}
\]
For the supplied \(K=1\) condition,
\[
                       \tau\le32s\ell^{1/3}
                             =64T\ell^{1/3}
 \quad\text{when }s=2T.                               \tag{27}
\]
This is a fixed-factor transfer, not a new proof of M23.
If \(K\) depends on \(r\), \(\lambda\), \(u\), or source masses,
equation (26) keeps that dependence and is not an absolute
constant upper bound.

## 6. Exact remaining scope

All supplied direct exits pass with the stated finite constants.
They preserve the true unrestricted flat denominators and use
one nested chain at every failure test.

After the accepted M22 exits, the two new half-domain combinations,
and any fixed-\(K\) transfer that is actually available, the
remaining analytic problem is in
\[
 x_4<1/2<x_5,\qquad \lambda<r<U_3/U_4,
\]
with the genuine necessities
\[
 D>qsU_3,\qquad \rho_{345}>rsU_4,\qquad
 z_3>qZ_{45},\qquad Z_{456}\le2z_4.
\]
Only 56 now has a right-half intrinsic minority bound.
The step \(z\le v/c_0\) in (16) is not available for 456,
and \(Y_4\ge z_4\) in (15) is reversed.
Neither of those steps is silently extended to the main domain.

No conclusion for the other M22 interfaces or general \(G_6\)
is made. No lower-family membership is assumed. Numerical
executions and searches are zero; only this round is written.

