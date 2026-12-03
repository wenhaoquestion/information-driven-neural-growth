# M23: the straddling second crossing has a cubic upper bound

Pure analysis; numerical execution is zero. This note closes the
frozen M23 straddling second-crossing interface. All original
masses, true unrestricted noncontiguous at-most flat minima,
and complete deterministic 2/3/4/5 chains remain unchanged.
No accepted old proof or source family is rerun.

The six original masses satisfy \(m_i\ge\gamma>0\) and sum to one.
For a nonempty original set \(E\), write
\[
 R(E)=M_Eh(x_E),\quad H_i=m_ih(x_i),\quad
 H_E=\sum_{i\in E}H_i,\quad H_0=\sum_{i=1}^6H_i.
\]
The binary entropy uses natural logarithms. The merge gap is
\(J(A,B)=R(A\cup B)-R(A)-R(B)\). For an original pair
\(ij\), \(d_{ij}=J(i,j)\), \(\rho_{ij}=H_0+d_{ij}\), and
\(S_{ij}\) is its exact five-cell partition.
Also
\[
 F(a,b)=(a+b)\log(a+b)-a\log a-b\log b
\]
is coordinatewise increasing and obeys
\(F(a,b)\ge c_0\min(a,b)\), with the continuous endpoint convention.
The original same-source adjacent benchmark is
\(T=\max(\tau_{23},\tau_{34},\tau_{45})\); \(\tau\) optimizes one
whole nested 2/3/4/5 chain, not separate levels.

## 1. Uniform hypotheses and result

Use a common actual threshold \(s\ge2\), without redefining
the same-source adjacent price \(T\). The certificates are
\[
\begin{gathered}
 P_2=12\mid3456,\qquad P_3=12\mid34\mid56,\qquad
 R(P_k)\le sU_k,\\
 S_3=1\mid234\mid56,\qquad S_4=1\mid23\mid4\mid56,\qquad
 R(S_k)\le sU_k,\qquad \rho_{23}\le sv,\\
 v=U_5>0,\qquad x_3<\tfrac12<x_4.
\end{gathered}
\tag{1}
\]
The posteriors are ordered. Put
\[
 L=\log(1/\gamma),\quad\ell=1+L,\quad c_0=2\log2,\quad
 p=U_2/v,\quad u=U_3/v,\quad\lambda=U_4/v.
\]
Write \(B=R(123)\), \(D=R(456)\), \(G=R(3456)\).
For a group \(E\), \(Y_E,Z_E\) denote its one- and
zero-label masses. Also \(H_0\le v\).

We prove
\[
 \boxed{\tau\le16s\ell^{1/3}.}
 \tag{2}
\]
At the actual threshold \(s=t=2T\), this gives
\[
 \boxed{\tau/T\le32(1+L)^{1/3}.}
 \tag{3}
\]
There is no matching lower bound asserted for this fixed
witness subclass.

The proof uses the accepted M22 failure interfaces only at
their stated scales. In particular, for \(r\ge16\),
\(q=r-1\), and \(\tau>rs\), those interfaces give
\[
\begin{gathered}
 p>(r-2)^2,\qquad
 \ell>c_0(r-2)u,\qquad
 J(12,3)>(r-2)sU_3,\\
 \ell Y_3>(r-2)sU_3,\qquad
 \ell Z_2>qsU_2,\qquad Z_2>qZ_{3456}.
\end{gathered}
\tag{4}
\]
The true midpoint-partition flat bound is
\[
 p\le1+\ell/c_0.
 \tag{5}
\]
This is a bound on a legitimate at-most-two candidate,
not an assumption that either displayed coarse witness
is flat-optimal.

## 2. New reduction: either the coarse scale closes, or the tail is large

Assume \(r\ge16\) and \(\tau>rs\).

First suppose
\[
 B>qsU_2.
 \tag{6}
\]
Since \(R(12)+H_3\le R(P_3)\le sU_3\le sU_2\),
\[
 J(12,3)>(r-2)sU_2.
\]
The accepted directional increment gives
\(\ell Y_3>(r-2)sU_2\).
Together with \(\ell Z_2>qsU_2\) and
\[
 sv\ge\rho_{23}\ge F(Z_2,Y_3)
 \ge c_0\min(Z_2,Y_3),
\]
we obtain
\[
 \ell>c_0(r-2)p>c_0(r-2)^3>r^3/128.
 \tag{7}
\]
Here \(F\) is homogeneous binary entropy. Thus (6)
already supplies the required cubic obstruction.

Otherwise \(B\le qsU_2\). Since \(D\le G\le sU_2\),
the coarse candidate \(123|456\) has risk at most \(rsU_2\).
If also \(D\le qsU_3\), the complete compatible chain
\[
 123\mid456
 \longrightarrow1\mid23\mid456
 \longrightarrow S_4
 \longrightarrow S_{23}
 \tag{8}
\]
has four ratios at most \(rs,rs,s,s\):
its third risk is
\[
 H_1+R(23)+D\le\rho_{23}+D\le sv+qsU_3\le rsU_3.
\]
Thus failure forces the new all-\(\lambda\) alternative
\[
 \boxed{D>qsU_3}
 \tag{9}
\]
unless (7) has already closed the argument.

This deduction uses both an actual coarse budget and a
new complete third layer. It does not infer that the
original \(S_3\) can be placed under \(123|456\).

## 3. The matching repair supplies a large actual 34 risk

The accepted M22 repair can be recalled briefly at its
correct budget:
\[
 P_2\to P_3\to1\mid2\mid34\mid56
 \to S_{34}\text{ or }S_{56}.
 \tag{10}
\]
Because \(\rho_{56}\le R(S_4)\le sU_4\), its fourth
risk is \(\rho_{56}+d_{34}\), and it is also at most
\(R(P_3)\le sU_3\).

If \(\lambda<r\), fine56 is affordable. Failure gives
\[
 d_{34}>qsU_4,\qquad R(34)>qsv.
 \tag{11}
\]
If \(\lambda\ge r\) and \(u>r\lambda\), then \(u>r^2\);
the \(U_3\)-scale obstruction in (4) immediately gives
\(\ell>r^3/128\).
In the remaining case \(u\le r\lambda\), the fourth
risk of (10) is at most \(rsU_4\).
Both possible fine risks must exceed \(rsv\), so
\[
 R(34)\ge \rho_{34}-v>rsv-v\ge qsv.
\]
Consequently, after excluding only already closed branches,
we have
\[
 \boxed{D>qsU_3,\qquad R(34)>qsv,\qquad u>q.}
 \tag{12}
\]
The last assertion follows from \(R(34)\le sU_3\).

## 4. New tail anchor whose entire logarithmic error is paid by \(R(34)\)

This is the main new entropy step. It does not bound the
zero-label mass of atom 3 by its entropy.

Write
\[
 z_i=m_i(1-x_i),\quad
 z=Z_{456}=z_4+Z_{56},\quad
 Z=Z_{3456}=z_3+z,\quad a=Z/z.
\]
The group 456 is in the right half, so
\[
 c_0z\le H_{456}\le v.
 \tag{13}
\]
It is not claimed that \(c_0Z\le H_0\).

### 4.1 The tail's zero mass is concentrated at atom 4

By (12) and the matching budget,
\[
 D>qsU_3\ge qR(56).
\]
We have \(z_4>0\): if it were zero, ordering would force
\(x_4=x_5=x_6=1\), contradicting \(D>0\).

If \(Z_{56}>0\), ordered zero fractions and monotonicity
of \(h(t)/t\) give
\[
 D\le(1+z_4/Z_{56})R(56).
\]
Thus \(z_4>(q-1)Z_{56}\). If \(Z_{56}=0\), then simply
\(z=z_4\). In either case,
\[
 0<z_4\le z\le2z_4.
 \tag{14}
\]
This treats the zero-tail-label case before dividing.

### 4.2 The 34 risk supplies the anchor's amplification

The same entropy-per-zero-label monotonicity, now adding
atom 3 to atom 4, holds for all ordered posterior means:
\[
 R(34)\le(1+z_3/z_4)H_4\le(1+z_3/z_4)v.
\]
Equation (12) therefore implies
\(z_3>(qs-1)z_4\). By (14),
\[
 a=1+z_3/z>
 1+(qs-1)/2>qs/2.
 \tag{15}
\]

The elementary entropy envelope, valid whether or not
the larger group is in one half, is
\[
 G\ge a\{D-z(1+\log a)\}.
 \tag{16}
\]
Indeed \(D\le z[\log(M_{456}/z)+1]\), while
\(G\ge Z\log(M_{3456}/Z)\) and
\(M_{3456}\ge M_{456}\). Substitution gives (16).
A possibly negative lower bound causes no problem.

### 4.3 Paying the error with the actual adjacent cell

The condition \(x_4>1/2\) gives \(Y_4\ge z_4\).
Coordinatewise monotonicity of \(F\) implies
\[
 R(34)\ge F(z_3,Y_4)\ge F(z_3,z_4)
 \ge z_4\log(1+z_3/z_4).
 \tag{17}
\]
Because \(z\ge z_4\),
\(a=1+z_3/z\le1+z_3/z_4\).
Using also \(z\le2z_4\), we get
\[
 z\log a
 \le2z_4\log(1+z_3/z_4)
 \le2R(34)\le2sU_3.
 \tag{18}
\]
Moreover \(z\le v/c_0\le U_3/c_0\). Hence
\[
 z(1+\log a)
 \le2sU_3+U_3/c_0
 <qsU_3/2<D/2,
 \tag{19}
\]
where \(q\ge15\), \(s\ge2\), and \(c_0>1\) suffice.

Thus the error is paid entirely by the actual \(34\)
budget and the genuine minority mass of 456. No small
mass is promoted to the mixed ancestor 3456.

Combining (15)--(19),
\[
 G>\frac{aD}{2}>
 \frac{q^2s^2U_3}{4}.
 \tag{20}
\]
The original actual parent gives \(G\le sU_2\), so
\[
 \boxed{p>\frac{q^2su}{4}>
            \frac{q^3s}{4}\ge\frac{q^3}{2}.}
 \tag{21}
\]
Finally (5) yields
\[
 \ell>c_0(q^3/2-1)>r^3/128.
 \tag{22}
\]
For example \(q\ge r/2\) gives the weaker
\(\ell>r^3/16-1>r^3/128\) for \(r\ge16\).
No numerical computation is used for this relaxed constant.

## 5. Finite conclusion

Every possible branch of \(\tau>rs\), \(r\ge16\), gives
\(\ell>r^3/128\): either the new coarse-scale branch (7),
the accepted large-\(u\) exit, or the tail amplification
(22).

Take \(r=16\ell^{1/3}\ge16\). Failure would imply
\(\ell>32\ell\), an impossibility. This proves (2)--(3).

The result does not require \(P_2\) to be exactly flat,
does not use \(R(1234)\le sU_2\), and covers all original
ordered endpoints and ties compatible with
\(x_3<1/2<x_4\) and \(v>0\). In the argument above,
every required zero-label denominator was shown positive
or handled separately. The final chains are legitimate
exact chains, hence admissible in the original at-most
optimization.


## 6. What is new and what remains outside the theorem

The new work is the coarse dichotomy in Section 2 and the tail
error payment in Section 4. A true-flat inequality such as
\(U_3\le sv+D\) is insufficient by itself. The compatible
complete-chain test instead forces \(D>qsU_3\), which makes
\(2R(34)\) a small enough error budget in the entropy anchor.
The resulting lower bound is cubic in \(p=U_2/v\). No unjustified
quadratic lower bound on \(u=U_3/v\) is assumed.

Only the accepted M22 failure interfaces, M21 directional entropy
bound and universal true-flat2 bound are required inputs. The
accepted internal-pair bridge is used only on its all-lambda
\(p>(r-2)^2\) scale. The ordered-product upper bound on
\(R(34)R(456)\) is not reversed or used in the main proof.

Combining this theorem with the already accepted two half-domain
results closes this fixed second-crossing configuration for all
ordered posteriors. That combination is a direct corollary, not a
rerun of those old arguments. It does not close the other three
M22 interfaces: the affordable left class, the central residual,
and the crossing-triple large-lambda residual remain outside this
round. The general nonmatching problem and \(G_6\) are unchanged.

No matching lower bound is established for the M23 subclass.
In particular, the M15 witness membership is not imported here.
No external originality or actual neural-network quality, scale,
or total-cost benefit is certified.

The supplementary [tail note](tail_transfer.md) retains the correct
small-lambda product route and an independently derived error
backup. [Flat candidate transfers](flat_candidates.md) and
[alternative conditional bridges](alternative_bridge.md) preserve
additional analytic results found during the parallel work; none
is needed to patch a gap in the main proof. The formal bounded
independent check is recorded in [review.md](review.md).
Scientific numerical executions and runtime: zero.
