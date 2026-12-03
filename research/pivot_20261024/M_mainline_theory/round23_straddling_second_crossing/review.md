# M23 bounded independent key review

**Disposition: accepted.** The current main proof establishes
\[
 \tau\le16s\ell^{1/3},
 \qquad
 \tau/T\le32(1+\log(1/\gamma))^{1/3}
 \quad\text{at }s=2T
\]
for the frozen straddling second-crossing class.
I found no mathematical blocker and request no mathematical correction.

This is the round's one formal bounded independent key check.
Its independent scope is THEORY.md and tail_transfer.md Sections 1--5.
The main arguments in those sources agree. The accepted M22 failure
interfaces and the accepted M21 directional and flat2 bounds were
used at statement level; their old proofs were not reopened.

I authored flat_candidates.md, so that file is not independently
reviewed here and is not needed for acceptance of the main theorem.
The tail note's Section 6 backup and alternative_bridge.md are also
outside this independent review. Scientific numerical executions: zero.

## 1. The new \(B\) split is at the correct actual coarse scale

Write \(B=R(123)\), \(D=R(456)\), \(G=R(3456)\),
\(q=r-1\), and suppose \(r\ge16\), \(\tau>rs\).

If \(B>qsU_2\), then the actual matching budget gives
\[
 R(12)+H_3\le sU_3\le sU_2,
 \qquad J(12,3)>(r-2)sU_2.
\]
The directional bound therefore supplies
\(\ell Y_3>(r-2)sU_2\), while the accepted coarse failure
supplies \(\ell Z_2>qsU_2\).
Cheap23 pays \(F(Z_2,Y_3)\), proving
\[
 \ell>c_0(r-2)p.
\]
The accepted all-\(\lambda\) result \(p>(r-2)^2\) closes this
branch. It is used at its \(U_2/v\) scale and is not promoted
to a \(U_3/v\) statement.

If \(B\le qsU_2\), the displayed chain
\[
 123|456\ \longrightarrow\
 1|23|456\ \longrightarrow\
 1|23|4|56\ \longrightarrow S_{23}
\]
is one exact nested chain. Its coarse risk is at most
\(B+D\le qsU_2+G\le rsU_2\).
If \(D\le qsU_3\), its third risk is at most
\(\rho_{23}+D\le sv+qsU_3\le rsU_3\), while the actual
fourth and fine prices are at most \(s,s\).
Thus full failure really forces
\[
                              D>qsU_3.
\]
The new third layer is essential. The proof does not insert
the incompatible original \(1|234|56\) under cut 3.

This verifies the all-\(\lambda\) reduction and its four
actual budgets.

## 2. The matching repair has the claimed raw 34 lower bound

The fourth matching refinement
\(1|2|34|56\) has exact risk
\(\rho_{56}+d_{34}\), and is also a refinement of the
actual matching \(P_3\). Accordingly, its risk is bounded
both by \(sU_4+d_{34}\) and by \(sU_3\).

For \(\lambda<r\), the actual \(\rho_{56}\le sU_4\)
gives an affordable fine56, so failure yields
\(d_{34}>qsU_4\) and hence \(R(34)>qsv\).

For \(\lambda\ge r\), either \(u>r\lambda\ge r^2\),
which closes through the accepted \(U_3\)-scale obstruction,
or the fourth risk is at most \(rsU_4\).
In the latter case fine34 must exceed \(rsv\), and
\[
 R(34)\ge\rho_{34}-H_0
          \ge\rho_{34}-v>rsv-v\ge qsv.
\]
All outside intrinsic entropies are accounted for in this
conversion from \(\rho_{34}\) to the raw cell risk.
No \(sU_4\) fine budget is silently treated as \(sv\).

Since \(R(34)\le R(P_3)\le sU_3\), the remaining branch
also has \(u>q\). The resulting triple of statements
\[
 D>qsU_3,\qquad R(34)>qsv,\qquad u>q
\]
is therefore valid after excluding only branches already
proved to satisfy the cubic obstruction.

## 3. Tail zero-label denominators and concentration

Set
\[
 z=Z_{456}=z_4+Z_{56},\qquad
 Z=Z_{3456}=z_3+z,\qquad a=Z/z.
\]
Only the original atoms 4,5,6 receive the minority-mass bound:
\[
 c_0z\le H_{456}\le H_0\le v.
\]
This is valid because \(x_4>1/2\) and the posteriors are ordered.
No such bound is applied to \(Z\) or \(z_3\).

The large-tail condition implies \(D>qR(56)\).
If \(z_4=0\), ordering forces all of 456 to be pure one-label,
making \(D=0\), a contradiction. Thus \(z_4>0\).

When \(Z_{56}>0\), the entropy-per-zero-label monotonicity gives
\[
 D\le(1+z_4/Z_{56})R(56).
\]
In this case \(R(56)>0\): the tail aggregate has both a
positive zero mass and a positive one mass.
Combining the two strict inequalities yields
\(z_4>(q-1)Z_{56}\).
When \(Z_{56}=0\), no division is made and \(z=z_4\).
Consequently the required statement
\[
                       0<z_4\le z\le2z_4
\]
holds in every remaining case.

Adding ordered atom3 to atom4 similarly gives
\[
 R(34)\le(1+z_3/z_4)H_4\le(1+z_3/z_4)v.
\]
With \(R(34)>qsv\), this implies
\(z_3>(qs-1)z_4\) and hence
\[
             a=1+z_3/z>1+(qs-1)/2>qs/2.
\]
This comparison requires ordering, not a half assumption on atom3.

## 4. The new logarithmic-error payment is valid

The anchor
\[
                       G\ge a[D-z(1+\log a)]
\]
follows from
\[
 D\le z[\log(M_{456}/z)+1],\qquad
 G\ge Z\log(M_{3456}/Z),\qquad M_{3456}\ge M_{456}.
\]
It is valid even if \(Z\) exceeds \(M_{456}\), or if the
intermediate lower bound is negative. No additional
minority-mass hypothesis on the larger group is hidden here.

The original condition \(x_4>1/2\) gives \(Y_4\ge z_4\).
Therefore
\[
 R(34)\ge F(z_3,Y_4)\ge F(z_3,z_4)
            \ge z_4\log(1+z_3/z_4).
\]
Since \(z_4\le z\le2z_4\),
\[
 z\log a
 \le2z_4\log(1+z_3/z_4)
 \le2R(34)\le2sU_3.
\]
The first comparison uses \(a\le1+z_3/z_4\); its direction
is correct. This is the new error payment that removes
the need for a false bound on \(z_3\).

Combining it with the genuine right-tail bound gives
\[
 z(1+\log a)\le2sU_3+U_3/c_0.
\]
For \(q\ge15\), \(s\ge2\), and \(c_0>1\), this is strictly
below \(qsU_3/2\), and hence below \(D/2\).
All quantities are on the same TOTAL \(U_3\) scale.

## 5. Amplification, universal flat2 comparison, and finite inversion

The verified estimates now give
\[
 G>\frac{aD}{2}>
       \frac{q^2s^2U_3}{4}.
\]
The actual parent budget supplies \(G\le sU_2\), so the
source-dependent thresholds cancel as stated:
\[
 p>\frac{q^2su}{4}>
       \frac{q^3s}{4}\ge\frac{q^3}{2}.
\]
This is a cubic lower bound on \(U_2/v\). The proof never
requires the unproved intermediate assertion \(u\gtrsim r^2\).

The accepted universal true-flat2 bound
\(p\le1+\ell/c_0\) is applied to the same original source.
It yields
\[
 \ell>c_0(q^3/2-1)>r^3/128
\]
for \(r\ge16\). The manuscript's relaxed algebraic constant
is valid. The large-\(B\) and large-\(u\) exits have at least
the same stated obstruction.

Since \(\ell\ge1\), the choice \(r=16\ell^{1/3}\) lies in
the permitted finite range. Strict failure would imply
\(\ell>32\ell\). Thus
\(\tau\le16s\ell^{1/3}\), and at the actual \(s=2T\)
the normalized constant is 32.

## 6. Boundary cases and exact scope

The argument covers all original ordered endpoints and ties
compatible with \(x_3<1/2<x_4\) and \(v>0\).
All risk denominators are positive because \(U_k\ge v>0\).
The only new zero-label divisions are handled in Section 3
above. Ties do not affect the required mean-order
comparisons. A pure-one atom4 makes the large-tail branch
impossible rather than creating a missing case.

Both tested full chains are exact partitions of the original
six indivisible states and are therefore admissible for the
specified at-most optimization. No independent optimal
layers are concatenated. No original source mass is split
or reassigned a larger mass floor.

The proof does not assume the left parent is flat-optimal,
does not use the right-parent \(R(1234)\) budget, and does
not reverse the accepted product upper bound on
\(R(34)R(456)\). The supplementary true-flat exits and
conditional bridges are not needed to repair the main proof.

The theorem closes this fixed M23 interface. Combining it
with the two accepted adjacent half-domain results gives
the stated all-posterior corollary for this same fixed
configuration. It does not close the other three M22
interfaces, the full left class, or general \(G_6\).
No M15 lower-family membership or matching lower bound is
imported into this subclass.

The conclusion is accepted with these stated limits.
No old proof was certified anew, no numerical work was
performed, and no further research or review round was started.

