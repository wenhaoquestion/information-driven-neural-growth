# M20: the right-parent triple and shifted-pair interfaces

This note uses only the current-round model and accepted entropy
interfaces. It is purely analytic, with zero numerical execution.
The original right parent is essential; no left-parent failure
inequality is imported.

## 1. Uniform hypotheses and notation

Fix any \(s\ge2\). The actual certificates are
\[
 P_2=1234\mid56,\qquad P_3=12\mid34\mid56,\qquad
 R(P_k)\le sU_k,
 \tag{1}
\]
and
\[
 \rho_{23}=H_0+d_{23}\le sv,\qquad
 x_2\le\tfrac12\le x_3,\qquad v=U_5>0.
 \tag{2}
\]
The \(U_k\) are the original unrestricted, noncontiguous at-most
TOTAL-risk minima. Set
\[
 \ell=1+\log(1/\gamma),\quad c_0=2\log2,\quad
 \lambda=U_4/v,\quad q=r-1.
\]
Here \(H_i=m_i h(x_i)\), \(H_0=\sum_iH_i\), and
\(d_E=R(E)-\sum_{i\in E}H_i\), so
\(\rho_E=H_0+d_E\). The symbol \(S_{23}\) denotes the exact-five
partition retaining only pair 23; likewise for \(S_{34}\).
Every displayed chain lists coarse to fine partitions.

The direct argument below closes both actual interfaces
\[
\begin{array}{c|c}
S_3&S_4\\ \hline
12\mid345\mid6&1\mid2\mid345\mid6\\
12\mid345\mid6&12\mid3\mid45\mid6
\end{array}
\tag{3}
\]
at their given \(sU_3,sU_4\) budgets. Specifically,
\[
 \boxed{\tau\le16s\ell^{1/3}.}
 \tag{4}
\]
Thus at \(s=t=2T\), these interfaces have
\(\tau/T\le32\ell^{1/3}\). Section 6 records the exact
fixed-factor transfers for the other two assigned interfaces.

The finite cross-half certificate implies \(v>0\); alternatively,
this positivity may be retained as an explicit hypothesis.
All masses stay unchanged. The entropy inequalities used below
hold at posterior endpoints and ties, with zero-label cases
handled explicitly.

## 2. Accepted entropy interfaces and their local consequences

For right-half atoms \(i\ge3\), write
\[
 z_i=m_i(1-x_i),\qquad Z_E=\sum_{i\in E}z_i.
\]
The same-half entropy envelope gives
\[
 c_0Z_E\le H_E,\qquad H_E=\sum_{i\in E}H_i\le v.
 \tag{5}
\]
If every posterior in \(A\) is at most every posterior in \(B\),
and both groups are in the right half with \(Z_B>0\), then
monotonicity of \(h(u)/u\) for zero-label fractions gives
\[
 R(A\cup B)\le
 \left(1+\frac{Z_A}{Z_B}\right)R(B).
 \tag{6}
\]
For \(E\subset G\), \(Z_E>0\), and \(a=Z_G/Z_E\ge1\), the
accepted anchored entropy envelope is
\[
 R(G)\ge aR(E)-Z_G(1+\log a).
\]
Since \(Z_G\le v/c_0\) and \(1+\log a\le a\), this implies
\[
 \frac{R(G)}v\ge
 a\left(\frac{R(E)}v-\frac1{c_0}\right).
 \tag{7}
\]
Finally the original-mass entropy bound for any right-half
group gives
\[
 R(G)\le H_G+\ell Z_G
 \le v+\frac{\ell v}{c_0}.
 \tag{8}
\]
The relevant groups here consist of original atoms, so the
mass floor in (8) is the original \(\gamma\), with no
aggregate-mass replacement.

We also use only the statement of the accepted universal
ordered three-aggregate guard:
\[
 \min\{R(A\cup B),R(B\cup C)\}
 \le5\sqrt{H_{A,B,C}\,R(A\cup B\cup C)},
 \tag{9}
\]
where the three aggregate means are ordered and
\(H_{A,B,C}=R(A)+R(B)+R(C)\).
In its application below, \(A=1,B=23,C=4\), whose means
remain ordered, and \(H_{A,B,C}\le\rho_{23}\le sv\).

## 3. A common shifted-triple failure inequality

Suppose an actual fourth layer is either
\[
 1\mid2\mid345\mid6
 \quad\hbox{or}\quad
 12\mid3\mid45\mid6
\]
at risk at most \(sU_4\). Define
\[
 Q'_4=1\mid23\mid45\mid6.
\]
In the first case, refining 345 into 3 and 45 and then inserting
23 shows \(R(Q'_4)\le R(S_4)+d_{23}\).
In the second case the exact difference is \(d_{23}-d_{12}\).
Consequently
\[
 R(Q'_4)\le s(U_4+v)\le2sU_4.
 \tag{10}
\]
This construction also applies directly if the actual fourth
layer is already \(Q'_4\).

Write \(D=R(456)\). Consider the single compatible chain
\[
 123\mid456
 \ \longrightarrow\ 1\mid23\mid456
 \ \longrightarrow\ Q'_4
 \ \longrightarrow\ S_{23}.
 \tag{11}
\]
Since \(R(123)\le R(1234)\le sU_2\), if
\(D\le q sU_3\), its four ratios are bounded by
\[
 \frac{sU_2+q sU_3}{U_2},\quad
 \frac{sv+q sU_3}{U_3},\quad 2s,\quad s,
\]
hence by \(rs,rs,2s,s\). Thus, for \(r\ge2\),
\[
 \boxed{\tau>rs\ \Longrightarrow\
       D>q sU_3.}
 \tag{12}
\]
The new coarse layer in (11) is a tested candidate, not an
assumed actual low-price ancestor. This is why (12) is valid
with the right parent in (1).

## 4. A right-half cascade from \(D\) and \(R(34)\)

Assume \(r\ge16\), \(\tau>rs\), and that (10) is available.
If
\[
 R(34)>rv,
 \tag{13}
\]
then
\[
 \ell>r^3/128.
 \tag{14}
\]

Here is the complete argument, including zero-label cases.
Put \(\alpha=R(34)/v>r\). Equation (12) and the matching
budget give
\[
 D>q sU_3\ge qR(56),\qquad
 D>qR(34)=q\alpha v.
 \tag{15}
\]
Necessarily \(z_4>0\): otherwise the ordered posteriors
\(x_4,x_5,x_6\) all equal one and \(D=0\).

If \(Z_{56}>0\), (6) gives
\[
 D\le(1+z_4/Z_{56})R(56),
\]
so \(z_4>(q-1)Z_{56}=(r-2)Z_{56}\).
If \(Z_{56}=0\), simply \(Z_{456}=z_4\).
In both cases,
\[
 0<Z_{456}\le2z_4.
 \tag{16}
\]
Also (6), with recipient atom 4, gives
\[
 R(34)\le(1+z_3/z_4)H_4\le(1+z_3/z_4)v.
\]
Therefore \(z_3>(\alpha-1)z_4\). For
\(G=3456\), \(E=456\),
\[
 a=\frac{Z_G}{Z_{456}}
 >\frac{\alpha-1}{2}.
\]
The anchor (7) and (15) now yield
\[
 \frac{R(G)}v>
 \frac{\alpha-1}{2}\left(q\alpha-\frac1{c_0}\right)
 >\frac{q\alpha^2}{8}
 >\frac{r^3}{16}.
 \tag{17}
\]
The last relaxed inequalities use \(r\ge16\),
\(\alpha>r\), \(c_0>1\), and \(q\ge r/2\).
Together with (8),
\[
 \ell>c_0(r^3/16-1)>r^3/128.
\]
This uses an entropy bound on \(G\), not a false assertion
that \(G\) is a cell of the actual right parent.

## 5. Closure of the two interfaces with \(S_3=12|345|6\)

Assume \(\tau>rs\) and \(r\ge16\).
Both actual fourth-layer alternatives in (3) give (10)
and hence (12). If \(R(34)>rv\), Section 4 finishes.
It remains to suppose
\[
 R(34)\le rv.
 \tag{18}
\]
Then
\[
 \rho_{34}\le v+R(34)\le(r+1)v\le rsv.
 \tag{19}
\]

### 5.1 Actual fourth layer \(12|3|45|6\)

Here \(\rho_{12}\le R(S_4)\le sU_4\). Use
\[
 P_2\ \longrightarrow\ P_3
 \ \longrightarrow\ 12\mid34\mid5\mid6
 \ \longrightarrow\ S_{34}.
 \tag{20}
\]
The third and fourth risks of this chain are
\[
 R_4=\rho_{12}+d_{34}
 \le sU_4+rv\le rsU_4,\qquad
 R_5=\rho_{34}\le rsv.
\]
Indeed \((r-1)sU_4\ge2(r-1)v\ge rv\).
The two coarse ratios are at most \(s\).
Thus (20) contradicts \(\tau>rs\).
This closure does not require the particular actual \(S_3\)
once its fourth-layer budget is given.

### 5.2 Actual fourth layer \(1|2|345|6\)

The fine partition \(S_{34}\) refines this actual \(S_4\), so
\(\rho_{34}\le sU_4\). Consider first
\[
 P_2\ \longrightarrow\ P_3
 \ \longrightarrow\ 1\mid2\mid34\mid56
 \ \longrightarrow\ S_{34}.
 \tag{21}
\]
Its fourth risk is \(\rho_{34}+d_{56}\).
Equations (19) and (21) show that failure forces
\[
 d_{56}>q sU_4,\qquad U_3>qU_4.
 \tag{22}
\]
The second implication uses
\(d_{56}\le R(P_3)\le sU_3\).

Next test the two complete chains
\[
\begin{split}
 P_2&\longrightarrow123\mid4\mid56
       \longrightarrow123\mid4\mid5\mid6
       \longrightarrow S_{23},\\
 P_2&\longrightarrow1\mid234\mid56
       \longrightarrow1\mid234\mid5\mid6
       \longrightarrow S_{23}.
\end{split}
\tag{23}
\]
For \(E=123\) or \(234\), their third risk is
\(\rho_E+d_{56}\), and their fourth risk is \(\rho_E\).
If \(\rho_E\le rsU_4\), (22) gives
\[
 R_3\le rsU_4+sU_3
 <(1+r/q)sU_3<3sU_3\le rsU_3.
\]
All other layer budgets in that chain are also at most \(rs\).
Hence both tests must fail:
\[
 \rho_{123},\rho_{234}>rsU_4.
\]
Subtracting the at-most-\(v\) outside baseline yields
\[
 R(123),R(234)>
 (rs\lambda-1)v\ge q s\lambda v.
 \tag{24}
\]
Apply (9) to \(1,23,4\), with aggregate baseline at most \(sv\):
\[
 R(1234)>
 \frac{q^2s\lambda^2v}{25}.
\]
The original actual parent (1), not a newly assumed parent,
therefore gives
\[
 \frac{U_2}{v}>\frac{q^2\lambda^2}{25}.
 \tag{25}
\]

Finally, test a different coarse ancestor of the actual
middle chain:
\[
 12\mid3456
 \ \longrightarrow\ 12\mid345\mid6
 \ \longrightarrow\ 1\mid2\mid345\mid6
 \ \longrightarrow\ S_{34}.
 \tag{26}
\]
The last three budgets are \(sU_3,sU_4,rsv\).
Thus full-chain failure forces
\(R(12)+R(3456)>rsU_2\).
Since \(R(12)\le sU_3\le sU_2\), it follows that
\[
 R(3456)>q sU_2.
 \tag{27}
\]
Using (8), (25), \(s\ge2\), and \(\lambda\ge1\),
\[
 \ell>
 c_0\left(qs\frac{U_2}{v}-1\right)
 >
 c_0\left(\frac{q^3s\lambda^2}{25}-1\right)
 >
 \frac{r^3}{128}.
 \tag{28}
\]
For the final numerical constants no computation is needed:
\(q\ge r/2\) gives the penultimate quantity greater than
\(r^3/100-1\), which exceeds \(r^3/128\) for \(r\ge16\).

Every possible failure in (3) therefore implies (14).
Taking \(r=16\ell^{1/3}\) contradicts (14) if
\(\tau>16s\ell^{1/3}\), proving (4).

## 6. The other two assigned interfaces: exact transfers

These statements are reductions to the indicated actual
pair-fourth-layer interface, not independent claims that its
remaining theorem is already proved in this note.

1. Suppose
   \[
   S_3=1\mid2345\mid6,\qquad S_4=1\mid2\mid345\mid6.
   \]
   Keep \(S_3\), replace the fourth layer by
   \(Q'_4=1\mid23\mid45\mid6\), and retain \(S_{23}\).
   Equation (10) gives \(R(Q'_4)\le2sU_4\);
   \(Q'_4\) refines the actual \(S_3\).
   The original \(P_2,P_3,\rho_{23}\) certificates also
   hold at uniform threshold \(s'=2s\).
   This is precisely the central interface
   \(S_3=1|2345|6,\ S_4=1|23|45|6\) at threshold \(s'\).

2. Suppose
   \[
   S_3=123\mid45\mid6,\qquad S_4=12\mid3\mid45\mid6.
   \]
   The same replacement has exact risk change
   \(d_{23}-d_{12}\le sv\), and refines this actual \(S_3\).
   Thus it is precisely the interface
   \(S_3=123|45|6,\ S_4=1|23|45|6\) at threshold \(s'=2s\).

Neither transfer changes any flat denominator or the actual
source value \(T\). For example, a uniform \(16s'\ell^{1/3}\)
theorem for either receiving interface would give
\(32s\ell^{1/3}\), hence \(64T\ell^{1/3}\) at \(s=2T\).

There is no imported lower family, sharp-order assertion,
left-parent identification, or claim about the general
six-state class in this note.

