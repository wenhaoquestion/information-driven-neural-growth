# M25: direct exits, an additional-pair closure, and true-flat transfers

This note keeps only the frozen crossing-triple interface:
\[
\begin{gathered}
 P_2=12|3456,\quad P_3=12|34|56,\quad R(P_k)\le sU_k,\\
 S_3=1|234|56,\quad S_4=1|234|5|6,\quad R(S_k)\le sU_k,
 \qquad \rho_{23}\le sv,
\end{gathered}                                                    \tag{1}
\]
where \(s\ge2\), \(v=U_5>0\), and all \(U_k\) are the true
unrestricted TOTAL flat minima of the original six states.
Set
\[
 \ell=1+\log(1/\gamma),\quad c_0=2\log2,\quad
 p=U_2/v,\quad u=U_3/v,\quad\lambda=U_4/v.
\]
The actual question uses \(s=t=2T\).

The main new auxiliary result here is Section 4: an additional
fixed-scale pair45 budget closes the straddling crossing-triple
interface. It combines actual changed-layer chains with the
accepted M23 tail entropy estimate. Sections 5--6 use this to
give precise true-flat exits.

A shorter full \(R(56)\)-threshold proof was found separately
during this work. These results are retained as valid auxiliary
derivations, not as gaps that the full proof still needs to repair.
No numerical work was performed.

## 1. Finite check of the \(x_4\le1/2\) direct exit

For a failure test let \(r\ge16\), \(q=r-1\), and
\(\tau>rs\). The actual fourth layer supplies
\(\rho_{34}\le sU_4\), so the accepted internal-pair theorem
gives \(p>(r-2)^2\) for every \(\lambda\).

If \(x_4\le1/2\), all atoms 1--4 are in the left half.
The original-mass entropy envelope and chord imply
\[
 R(1234)\le H_{1234}+\ell Y_{1234},
 \qquad c_0Y_{1234}\le H_{1234}\le v.
\]
Therefore the actual right-parent candidate satisfies
\[
\begin{split}
 R(1234|56)
 &\le H_{1234}+R(56)+\ell Y_{1234}\\
 &\le R(P_3)+\ell v/c_0
 \le sU_2+\ell v/c_0.
\end{split}
\]
It is a coarse ancestor of the original \(S_3,S_4,S_{23}\).
All three finer prices are at most \(s\), so failure forces
\[
 \ell>c_0qsp>c_0qs(r-2)^2>r^3/128.                    \tag{2}
\]
The usual finite inversion gives
\[
                  \tau\le16s\ell^{1/3}
                  \quad\text{when }x_4\le1/2.          \tag{3}
\]
Equality at \(x_4=1/2\) is included. If the left group's
one-label mass is zero, its entropy envelope is interpreted
directly with zero risk; no label division is needed.

This is a checked direct exit, not the new straddling argument.

## 2. The new \(R(123)\) necessity has only a fourth-layer scale

Write \(B=R(123)\), \(D=R(456)\), \(G=R(3456)\).
The complete chain
\[
 123|456\to123|4|56\to123|4|5|6\to S_{23}               \tag{4}
\]
is exact and nested.
If \(B\le qsU_4\), its four risks satisfy
\[
\begin{array}{c|c}
 \text{capacity}&\text{risk upper bound}\\ \hline
 2&B+D\le qsU_4+sU_2\le rsU_2\\
 3&B+H_4+R(56)\le qsU_4+sU_3\le rsU_3\\
 4&B+H_4+H_5+H_6\le qsU_4+v\le rsU_4\\
 5&\rho_{23}\le sv .
\end{array}
\]
Here \(D\le G\le sU_2\), \(H_4+R(56)\le R(P_3)\),
and \(v\le sU_4\) are the actual inputs.
Thus
\[
                       \tau>rs\ \Longrightarrow\
                       B>qsU_4.                       \tag{5}
\]
The original fourth layer is not used in (4); the new fourth
layer is displayed explicitly.

Neither \(B>qsU_3\) nor \(B>qsU_2\) follows from (5).
This distinction matters for the true-flat census below.

## 3. A fixed-gap transfer to the accepted second crossing

For a source-independent \(K\ge0\), suppose
\[
                           d_{56}\le K sU_4.
\]
The actual third layer already has the required second-crossing
shape. Replace only the fourth layer by
\[
                     \widehat S_4=1|23|4|56.
\]
Its exact TOTAL risk is
\[
 R(\widehat S_4)=\rho_{23}+d_{56}
 \le sv+KsU_4\le(1+K)sU_4.
\]
It refines the actual \(S_3=1|234|56\), and \(S_{23}\)
refines it. The other actual certificates retain their budgets
at the common threshold \((1+K)s\).

The accepted all-posterior M23 second-crossing result gives
\[
                  \tau\le16(1+K)s\ell^{1/3}.            \tag{6}
\]
A source-dependent or \(r\)-dependent \(K\) must remain in
this bound; it is not an absolute-constant exit.

## 4. New conditional closure supplied by a pair45 budget

Assume now the straddling domain
\[
                         x_3<1/2<x_4
\]
and, at the same common threshold \(s\), an additional
actual pair budget
\[
                            \rho_{45}\le sU_4.          \tag{7}
\]
Then
\[
                       \boxed{\tau\le16s\ell^{1/3}.}    \tag{8}
\]
No condition on \(\lambda\) or \(u/\lambda\) is required
for this conditional theorem.

### 4.1 One changed fourth layer forces a large tail

The original ancestors \(1234|56\) and \(1|23456\)
give the accepted crossing-triple group obstruction
\[
                  \ell>c_0q\,p/\lambda                \tag{9}
\]
under full failure. Their actual triple234 budget remains
the payer; this denominator is not changed.

We also have \(\ell Z_2>qsU_2\).
If \(B>qsU_2\), the directional estimate for \(J(12,3)\)
and cheap23 give
\[
 \ell>c_0(r-2)p>c_0(r-2)^3>r^3/128.
\]
This uses the accepted all-\(\lambda\) quadratic parent
necessity from internal pair34.

Otherwise \(B\le qsU_2\).
The new fourth layer \(W_4=1|23|45|6\) obeys
\[
 R(W_4)=\rho_{45}+d_{23}
         \le sU_4+sv\le2sU_4.
\]
The complete chain
\[
 123|456\to1|23|456\to W_4\to S_{23}                    \tag{10}
\]
has coarse price at most \(rs\).
If \(D\le qsU_3\), its third price is at most \(rs\),
and its fourth/fifth prices are at most \(2s,s\).
Therefore every remaining failure forces
\[
                              D>qsU_3.                 \tag{11}
\]

### 4.2 Large and small \(U_3/U_4\)

Put \(\mu=U_3/U_4\).

If \(\mu>r\), (11) and the actual parent imply
\[
 p>qu>qr\lambda.
\]
Using (9) gives
\[
                         \ell>c_0q^2r>r^3/128.         \tag{12}
\]

If \(\mu\le r\), test the actual matching chain
\[
 P_2\to P_3\to1|2|34|56\to S_{34}.
\]
The fourth risk is at most \(R(P_3)\le sU_3\le rsU_4\).
Thus full failure forces \(\rho_{34}>rsv\), and hence
\[
                              R(34)>qsv.                \tag{13}
\]
Equations (11),(13), the original matching budget, and
\(x_4>1/2\) are exactly the risk hypotheses of the accepted
M23 tail entropy estimate. That estimate, which does not
require an actual low fourth layer containing56, gives
\[
                      G>\frac{q^2s^2U_3}{4},
 \qquad p>\frac{q^2su}{4}.                             \tag{14}
\]
Only the entropy estimate is being reused; the old
second-crossing witness is not asserted.

Combine (14) with the actual group obstruction (9):
\[
 \ell>c_0q\,p/\lambda
      >\frac{c_0q^3s\mu}{4}
      \ge\frac{c_0q^3}{2}>r^3/128,
\]
since \(s\ge2\) and \(\mu\ge1\).
This closes both cases and proves (8) by finite inversion.

More generally, if \(\rho_{45}\le K sU_4\) for a fixed
\(K\ge1\), apply (8) at the actual threshold \(Ks\):
\[
                         \tau\le16K s\ell^{1/3}.        \tag{15}
\]
This is a genuine complete-chain closure using a new
fourth layer. It does not assume a low central third
layer and is not an unjustified call to M24.

## 5. True flat2 and selected flat3 exits

Use the accepted scalar fact that the unrestricted flat
minimum admits an interval representative. Refinement
allows exact capacity without raising risk, so this
selection does not change the at-most \(U_k\).

If an interval flat2 optimum has cut 1 or cut 4, it is
a coarse ancestor of the actual \(S_3,S_4,S_{23}\).
The resulting chain has price at most \(s\).

If it has cut 5, the actual right-parent candidate obeys
\[
 R(1234|56)\le U_2+d_{56}
                \le U_2+sU_3\le(s+1)U_2.
\]
The original matching and cheap23 certificates therefore
meet the M21 right-parent hypotheses at threshold \(s+1\):
\[
                         \tau\le16(s+1)\ell^{1/3}.      \tag{16}
\]
This is a fixed-factor transfer because \(s+1\le3s/2\).
Unless such an exit is available, an interval flat2 optimum
can have only cut 2 or cut 3.

There is also a true flat3 exit if \(1234|5|6\) is optimal:
\[
 R(1234|56)=U_3+d_{56}
            \le(s+1)U_3\le(s+1)U_2,
\]
so the same right-parent transfer proves (16).

In contrast, the shapes \(123|4|56\) and \(123|45|6\)
cannot be excluded merely by (5). If one is optimal,
the valid conclusion is only
\[
                     U_3>qsU_4,\qquad \mu>qs.
\]
The earlier M23 exclusion of such shapes depended on
a different \(U_3\)-scale \(R(123)\) necessity.
It is not imported into this round.

## 6. A sharper true-flat4 reduction in the straddling domain

Suppose an interval exact-flat4 optimum places56 in one
cell. Then \(S_{56}\) refines it, so
\[
                            d_{56}\le\rho_{56}\le U_4.
\]
The fourth replacement in Section 3 has risk at most
\((s+1)U_4\); use threshold \(s+1\) rather than the
looser \(2s\).
This covers the four shapes
\[
 12|3|4|56,\quad1|2|34|56,\quad
 1|23|4|56,\quad1|2|3|456,
\]
with the bound (16).

If an exact-flat4 optimum contains pair45, then
\(\rho_{45}\le U_4\le sU_4\), and the new conditional
theorem in Section 4 applies. The additional interval
shapes thereby covered are
\[
            1|2|345|6,\quad12|3|45|6,\quad1|23|45|6.
\]
The shape \(123|4|5|6\) cannot be flat-optimal under a
failure test \(r\ge16\): it would give
\(B\le U_4\), contradicting (5).

Thus, unless one of these actual exits is already sufficient,
the only remaining interval flat4 representatives are
\[
                        12|34|5|6
 \quad\text{or}\quad     1|234|5|6.                     \tag{17}
\]
This census uses true optimal risks, not an assumed
flat-optimality of the supplied \(S_4\).
If any tied optimal representative has an exiting shape,
that single representative suffices.
It also does not assert that the two remaining shapes
are intrinsically difficult.

## 7. Role in the completed round

The conditional theorem (8) and the fixed-factor true-flat
exits are genuine proved auxiliary results.
They retain every source-dependent quantity and do not
silently replace a fourth-layer budget by a fine budget.

The subsequently found direct \(W=R(56)\) threshold split
closes the whole frozen interface without needing the
true-flat reduction (17). This note is therefore a record
of valid parallel work, not a claim that those residual
shapes remain open after the round's main theorem.

No affordable-left task or other M22 interface was opened.
No matching lower family, full-left theorem, general
\(G_6\) conclusion, external originality, or neural
quality/scale/total-cost benefit is asserted here.
Numerical executions and parameter searches are zero.
Only the current round was written.

