# M22: retained-23 interfaces without a midpoint assumption

Pure analytic work; numerical execution is zero. Only current
M22 files are written. This note proves a new midpoint-free
bound for both interfaces with actual third layer \(1|23|456\).
For \(1|234|56\), it proves the new \(x_4\le1/2\) branch,
records the limited direct extension when \(x_3\ge1/2\), and
leaves the exact crossing case \(x_3<1/2<x_4\) unresolved.

## 1. Uniform setting

Let \(s\ge2\), \(v=U_5>0\), and retain actual certificates
\[
 P_2=12\mid3456,\qquad P_3=12\mid34\mid56,\qquad
 R(P_k)\le sU_k,\qquad \rho_{23}\le sv.
 \tag{1}
\]
All posterior means are ordered but initially unrestricted
relative to \(1/2\). The original masses are at least
\(\gamma\), and all \(U_k\) remain the true unrestricted
noncontiguous at-most flat minima. Put
\[
 \ell=1+\log(1/\gamma),\quad c_0=2\log2,\quad
 p=U_2/v,\quad\lambda=U_4/v,\quad\beta=U_3/v.
\]
Thus \(p\ge\beta\ge\lambda\ge1\).
For a cell \(E\), \(Y_E\) and \(Z_E\) are its one- and
zero-label masses. Write \(H_i=m_i h(x_i)\), \(H_0\le v\),
\(d_E=R(E)-\sum_{i\in E}H_i\), and \(\rho_E=H_0+d_E\).

We use the accepted ordered directional increment
\[
 J(A,B)\le\ell\min(Z_A,Y_B)
 \quad\text{when }x_A\le x_B,
 \tag{2}
\]
and the accepted ordered three-aggregate product
\[
 R(A\cup B)R(B\cup C)
 \le [R(A)+R(B)+R(C)]R(A\cup B\cup C).
 \tag{3}
\]
Both are midpoint-free. Also \(F(a,b)\ge c_0\min(a,b)\),
where \(F\) is the homogeneous binary entropy, and
\(F\) is coordinatewise increasing. In particular,
\[
 \rho_{23}\ge R(23)\ge F(Z_2,Y_3).
 \tag{4}
\]

Every failure argument below assumes \(r\ge16\),
\(\tau>rs\), and writes \(q=r-1\).

## 2. An internal-pair bridge and a new quadratic parent necessity

The internal-pair construction was obtained in parallel by
the remaining-interface agent. Its complete-chain interface
is reproduced here because the sharpened finest-layer
accounting gives a new consequence needed for retained 23.

Suppose some internal pair
\(e\in\{34,45,56\}\) has \(\rho_e\le sU_4\).
Compress 3456 into three ordered aggregate cells retaining
\(e\). Their input entropy is
\[
 H'=H_{3456}+d_e\le\rho_e\le sU_4,
\]
and their fully merged entropy is
\(R(3456)\le R(P_2)\le sU_2\).
Equation (3) selects an adjacent aggregate merge with
TOTAL risk at most \(s\sqrt{U_2U_4}\).
The resulting two cells, denoted \(D_1,D_2\), retain \(e\).

Use the single complete chain
\[
 P_2\to12\mid D_1\mid D_2
 \to1\mid2\mid D_1\mid D_2\to S_e,
 \tag{5}
\]
where \(S_e\) is the exact-five partition retaining \(e\).
Its fourth risk obeys
\[
 R_4\le\rho_e+s\sqrt{U_2U_4},
\]
because the entropy of the unmerged aggregate and the
outside atoms is covered by \(\rho_e\). Its third risk
is \(R_4+d_{12}\le R_4+sU_3\). Consequently
\[
 \boxed{\frac{\tau}{s}\le
 \max\left\{2+\sqrt{p/\lambda},\
                  \frac{\rho_e}{sv}\right\}.}
 \tag{6}
\]
The actual finest risk is retained in (6), rather than
always replaced by the weaker \(\lambda\).

Now suppose an actual fourth-layer witness supplies some
internal pair \(e_0\) with \(\rho_{e_0}\le sU_4\).
This is true for either fourth layer
\[
 1\mid23\mid45\mid6
 \quad\text{or}\quad1\mid23\mid4\mid56.
 \tag{7}
\]
Then every failure \(\tau>rs\) forces
\[
 \boxed{p>(r-2)^2.}
 \tag{8}
\]

If \(\lambda\le r\), use \(e_0\) in (6). Its finest ratio
is at most \(r\), so failure gives
\(p>(r-2)^2\lambda\ge(r-2)^2\).

If \(\lambda>r\), suppose instead \(p\le(r-2)^2\).
Apply (3) directly to original atoms 3,4,5:
\[
 R(34)R(45)\le H_{345}R(345)
 \le vR(3456)\le spv^2.
\]
Some \(e\in\{34,45\}\) therefore satisfies
\[
 \rho_e\le v+R(e)\le v(1+\sqrt{sp})
 \le v[1+\sqrt s(r-2)]\le rsv.
\]
The last inequality follows from \(\sqrt s\le s\) and
\(1+s(r-2)\le sr\). Since \(\lambda>r\), this also gives
\(\rho_e\le sU_4\).
Use this possibly new pair in (6).
Its finest ratio is at most \(r\), while
\[
 2+\sqrt{p/\lambda}
 \le2+(r-2)/\sqrt\lambda<r.
\]
The resulting full chain contradicts \(\tau>rs\).
This proves (8), without any posterior midpoint condition.

## 3. Both \(S_3=1|23|456\) interfaces close without a midpoint

Assume the actual third layer is
\[
 S_3=1\mid23\mid456,\qquad R(S_3)\le sU_3,
\]
and its actual fourth layer is either partition in (7),
at risk at most \(sU_4\).
Both coarse candidates \(123|456\) and \(1|23456\)
coarsen this same \(S_3\), and both can retain its
\(S_4,S_{23}\). Therefore full failure makes both
coarse risks exceed \(rsU_2\).

Relative to the original actual \(P_2\),
\[
\begin{split}
 R(123|456)-R(P_2)&\le J(12,3)\le\ell Y_3,\\
 R(1|23456)-R(P_2)&\le J(2,3456)\le\ell Z_2.
\end{split}
\tag{9}
\]
For the first comparison use
\(R(3456)\ge H_3+R(456)\); for the second use
\(R(12)\ge H_1+H_2\).
Since \(R(P_2)\le sU_2\), both \(Y_3,Z_2\) exceed
\(qsU_2/\ell\). Equation (4) gives
\[
 sv\ge F(Z_2,Y_3)>c_0qsU_2/\ell,
 \qquad
 \boxed{\ell>c_0qp.}
 \tag{10}
\]
Combining with the new (8),
\[
 \ell>c_0q(r-2)^2>r^3/128.
\]
Taking \(r=16\ell^{1/3}\) rules out failure, proving
\[
 \boxed{\tau\le16s\ell^{1/3}}
 \tag{11}
\]
for both retained-third-layer interfaces, with no midpoint
restriction. At \(s=2T\), their normalized constant is 32.

This argument does not need conditional flat-two rigidity,
a right-side minority cascade, or a false budget for
\(R(1234)\).

## 4. The \(1|234|56\) interface: general valid necessities

Now suppose the actual middle pair is
\[
 S_3=1\mid234\mid56,\qquad
 S_4=1\mid23\mid4\mid56,
 \qquad R(S_k)\le sU_k.
 \tag{12}
\]
In particular \(\rho_{56}\le R(S_4)\le sU_4\), so
the quadratic parent necessity (8) still applies.

Test
\[
 123\mid456\to123\mid4\mid56\to S_4\to S_{23}.
 \tag{13}
\]
If \(R(123)\le qsU_3\), its coarse risk is at most
\(qsU_3+R(3456)\le rsU_2\). Its third risk is at most
\(qsU_3+H_4+R(56)\le rsU_3\), using the actual
fourth-layer budget for the last two terms.
Its finer ratios are at most \(s\).
Thus failure forces
\[
 R(123)>qsU_3,\qquad
 J(12,3)>(r-2)sU_3.
 \tag{14}
\]
The second inequality uses
\(R(12)+H_3\le R(P_3)\le sU_3\).

The coarse candidate \(1|23456\) attaches to the actual
\(S_3,S_4,S_{23}\), so its failure also gives
\(\ell Z_2>qsU_2\).
Together with \(\ell Y_3>(r-2)sU_3\) from (2) and (14),
the cheap-pair bound (4) yields
\[
 \boxed{\ell>c_0(r-2)\beta.}
 \tag{15}
\]
This has the \(U_3/v\) scale; (8) cannot turn it into
a \(U_2/v\) bound.

The actual matching repair
\[
 P_2\to P_3\to1\mid2\mid34\mid56
 \to S_{34}\text{ or }S_{56}
 \tag{16}
\]
gives a useful dichotomy. If \(\lambda<r\), fine56
is affordable and its fourth risk is
\(\rho_{56}+d_{34}\le sU_4+d_{34}\).
Failure implies
\[
 R(34)\ge d_{34}>qsU_4\ge qsv.
\]
If \(\lambda\ge r\) and \(\beta>r\lambda\), then
\(\beta>r^2\) and (15) already gives the cubic
obstruction. Otherwise the fourth risk of (16)
is at most \(R(P_3)\le sU_3\le rsU_4\).
Both possible fine pairs must then exceed \(rsv\),
so again
\[
 \boxed{R(34)>qsv.}
 \tag{17}
\]
Thus either the cubic obstruction is already proved,
or (17) holds. In particular (17) implies
\(\beta>q\), since \(R(34)\le sU_3\).

## 5. New closure when \(x_4\le1/2\)

Under (12), suppose \(x_4\le1/2\). All atoms 1--4 are
in the left half. If the direct large-\(\beta\) branch
above does not already finish, use (17).

Necessarily \(Y_3>0\). Otherwise \(x_3=0\), and sorting
would force \(x_1=x_2=0\), contradicting the strictly
positive \(J(12,3)\) in (14).
For the one-label fractions, monotonicity of \(h(u)/u\)
gives
\[
 R(34)\le(1+Y_4/Y_3)H_3
 \le(1+Y_4/Y_3)v.
\]
Equation (17) implies
\(Y_4>(qs-1)Y_3\).
Since atom 4 is in the left half,
\(c_0Y_4\le H_4\le v\), and therefore
\[
 Y_3<\frac{v}{c_0(qs-1)}.
 \tag{18}
\]
Combining (14), (2), (18), and \(\beta>q\) yields
\[
 \ell>
 c_0(r-2)s(qs-1)\beta
 >
 c_0(r-2)s(qs-1)q
 >
 r^3/128.
 \tag{19}
\]
For the last relaxed constant, use
\(r-2\ge r/2\), \(q\ge r/2\), \(s\ge2\), and
\(qs-1\ge q\).
The inversion proves (11) for (12) throughout
\(x_4\le1/2\), including the boundary.

This is an original one-label mass argument; it does
not assign atom 3 a right-half minority budget.

## 6. Limited direct extension when \(x_3\ge1/2\)

Only the needed interface in M19 cross_two.md, Section 4,
was checked. Its right-half anchor uses
\[
 Z_{34}\le2Z_3\le2Y_3,\qquad c_0Z_{34}\le H_3+H_4\le v,
\]
after (17), and the ordered coarse recoding failure
\[
 Z_2>q Z_{3456}.
\]
These statements require \(x_3\ge1/2\) and ordering;
they do not require \(x_2\le1/2\).

The logarithmic error is paid by
\(F(Z_2,Y_3)\le\rho_{23}\le sv\), which likewise needs
no midpoint condition on atom 2.
Thus the already accepted anchor conclusion
\(\beta>r^2/2\) remains valid in this branch.
Replace the old initial cross-half coarse estimate by
the midpoint-free directional estimate (15).
It again yields \(\ell>r^3/128\) and hence (11).

This is a finite scope check and direct extension of an
accepted argument, not a rerun of the earlier whole proof
or a new independent theorem for that already covered half.

## 7. Exact remaining crossing regime for (12)

The unresolved part of this note is
\[
 x_3<1/2<x_4
 \tag{20}
\]
for the interface (12). Equation (15) already gives
\(\ell>r^3/128\) whenever \(\beta>r^2/2\).
After discarding that certified cubic-obstruction branch
(equivalently, while testing a failure with
\(\ell\le r^3/128\)), a possible failure must obey all
of the following true conditions. In particular the upper
bound on \(\beta\) below does not follow from
\(\tau>rs\) alone:
\[
\begin{gathered}
 q<\beta\le r^2/2,\qquad
 p>(r-2)^2,\qquad 1\le\lambda\le\beta\le p,\\
 R(34)>qsv,\qquad
 R(123)>qsU_3,\qquad
 J(12,3)>(r-2)sU_3,\\
 R(234)\le sU_3,\qquad
 \rho_{56}\le sU_4,\qquad
 F(Z_2,Y_3)\le sv,\\
 \ell Y_3>(r-2)sU_3,\qquad
 \ell Z_2>qsU_2,\qquad
 \ell>c_0(r-2)\beta.
\end{gathered}
\tag{21}
\]
There is also the exact coarse-recoding necessity
\[
 Z_2>qZ_{3456}.
 \tag{22}
\]
To verify its scope, \(Z_{3456}>0\) in (20), and
\(x_2\le x_{3456}\). Monotonicity of \(h(u)/u\) for
zero-label fractions gives
\[
 H_1+R(23456)
 \le(1+Z_2/Z_{3456})R(P_2).
\]
If (22) failed, the actual finer chain in (12) would
have a coarse budget at most \(rsU_2\).

The allowable flat candidate \(1|23|456\) gives the
additional general relation
\[
 U_3\le\rho_{23}+R(456)\le sv+R(456).
 \tag{23}
\]
Although 456 is now right-half, atom 3 is not. Thus
neither \(c_0Z_{3456}\le H_0\) nor
\(Z_{34}\le2Y_3\) follows. Conversely, atom 4 is not
left-half, so the new estimate \(c_0Y_4\le H_4\) in
Section 5 is unavailable. These are the precise lost
steps, not counterexamples to the desired theorem.

The parent lower bound in (8) and the third-layer-scale
entropy bound (15) also cannot be multiplied as if
\(U_2\) and \(U_3\) were comparable. No such comparison
has been established here. This crossing regime remains
open in this note; no faster legal source family is claimed.

The proved results are the two fully midpoint-free
\(1|23|456\) interfaces, the new all-left \(1|234|56\)
branch, and the limited direct old-right-half extension.
No whole-left-class or unrestricted-six-state conclusion
is asserted by this note.

