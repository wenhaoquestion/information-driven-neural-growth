# M16: a cubic obstruction in the expensive-middle branch

Independent pure-analysis note for P09-M16-TWO-WITNESS-CUBIC.
The current dispatch reports that controls were checked. Only the
current round is written; numerical usage is zero. All benchmarks
below are actual unrestricted Shannon TOTAL-risk minima.

The new ancestor-risk inequality is
\[
 L+1>(\log2)(r-1)\frac{U_2}{U_5}.                          \tag{1}
\]
It holds under complete-chain failure, not merely in the middle
branch. Combining it with a second actual matching refinement proves
\[
\boxed{
 r\ge16,\quad \tau_{2345}>rt,\quad d_{12}>(r-1)tU_4
 \quad\Longrightarrow\quad L+1>r^3/128 .
}                                                        \tag{2}
\]
Throughout this note \(q=r-1\).

## 1. Domain and an original-atom entropy increment

Use precisely the source and actual witnesses in QUESTION.md. Set
\[
\begin{aligned}
 A&=m_2(1-x_2),& B&=m_3x_3,& \lambda&=U_4/U_5,\\
 z_i&=m_i(1-x_i)\ (3\le i\le6),&
 Z_{56}&=z_5+z_6,& Z_{456}&=z_4+z_5+z_6,\\
 Z_G&=z_3+z_4+z_5+z_6,&
 C&=R(12),&D&=R(456),\quad G=R(3456).
\end{aligned}
\]
Because \(x_2\le1/2\le x_3\), \(A\ge m_2/2>0\) and
\(B\ge m_3/2>0\). Write
\[
 F(a,b)=(a+b)h\!\left(\frac b{a+b}\right).
\]
The finite cheap-pair hypothesis gives
\(\rho_{23}\ge R(23)\ge F(A,B)>0\), so \(U_5>0\).
Thus all denominators are positive, \(T\ge1\), \(t=2T\ge2\),
and \(\lambda\ge1\). No interior-posterior assumption is added.

If an original atom \(j\) is added to a disjoint group of mass \(M\),
let \(J(C_0,j)=R(C_0\cup\{j\})-R(C_0)-H_j\). Then
\[
 0\le J(C_0,j)\le F(M,m_j)
 \le m_j[\log(1/m_j)+1]\le m_j(L+1).                      \tag{3}
\]
The first upper bound is the entropy of the binary indicator
distinguishing the components: mutual information with the source
label cannot exceed this entropy. The next uses \(M+m_j\le1\) and
\(M\log(1+m_j/M)\le m_j\). Therefore the last bound uses the original
mass \(m_j\ge\gamma\), not an aggregate or a posterior-label mass.

## 2. Actual ancestor failure controls the true \(U_2/U_5\)

Keep the actual \(S_3,S_4,S_{23}\), each at price at most \(t\).
Both
\[
 N_L=R(123)+R(456),\qquad N_R=H_1+R(23456)
\]
are two-cell coarsenings of \(S_3=1\mid23\mid456\).
If \(\tau_{2345}>rt\), the two resulting complete chains fail only
at their coarsest layers, so
\[
 N_L>rtU_2,\qquad N_R>rtU_2.                              \tag{4}
\]
The old parent has risk \(C+G\le tU_2\). Exact identities and (3)
give
\[
\begin{aligned}
 N_L-(C+G)
 &=J(12,3)-J(456,3)
 \le m_3(L+1)\le2B(L+1),\\
 N_R-(C+G)
 &=J(3456,2)-d_{12}
 \le m_2(L+1)\le2A(L+1).
\end{aligned}
\]
Consequently
\[
 2\min(A,B)(L+1)>q\,tU_2.                                \tag{5}
\]
The zero and one masses in pair 23 are at least \(A,B\).
Monotonicity of \(F\) in each argument gives
\[
 tU_5\ge\rho_{23}\ge F(A,B)\ge2(\log2)\min(A,B).
\]
Eliminating the actual label masses and \(t\) proves (1):
\[
\boxed{L+1>(\log2)q\,U_2/U_5.}                            \tag{6}
\]
This new inequality avoids division by \(Y_{12}\) or \(Z_G\), and
has no issue when either of those quantities vanishes.

## 3. Large \(\lambda\) already closes expensive middle

Suppose \(d_{12}>qtU_4\). The original parent gives
\[
 U_2\ge R(P_2)/t\ge d_{12}/t>qU_4.
\]
Thus (6) implies
\[
 L+1>(\log2)q^2\lambda.                                  \tag{7}
\]
If \(\lambda\ge r\), this exceeds \(r^3/8\), using
\(q\ge r/2\) and \(\log2>1/2\). It remains to consider
\(\lambda<r\).

## 4. A second actual refinement forces both matching gaps

Use the exact chain
\[
 1\mid2\mid3\mid4\mid56
 \prec1\mid2\mid34\mid56
 \prec12\mid34\mid56
 \prec12\mid3456.                                        \tag{8}
\]
Its four-cell risk equals \(R(S_4)+d_{34}-d_{23}\).
Also \(\rho_{56}\le R(S_4)\le tU_4\). Its four ratios,
in order \(2,3,4,5\), therefore are at most
\[
 t,\qquad t,\qquad t+d_{34}/U_4,\qquad t\lambda.           \tag{9}
\]
The \(U_4/U_5\) factor is retained explicitly. If \(\lambda<r\),
full-chain failure forces \(d_{34}>qtU_4\). Together with the
branch hypothesis,
\[
 d_{12}>qtU_4,\qquad d_{34}>qtU_4.
\]
Since \(R(P_3)=H_0+d_{12}+d_{34}+d_{56}\le tU_3\),
\[
\boxed{U_3>2qU_4.}                                      \tag{10}
\]

## 5. When \(t\le r/2\), the actual flat competitor supplies an anchor

Assume \(r\ge16\), \(\lambda<r\), and \(t\le r/2\).
The actual partition \(S_3\), as a candidate for the true flat minimum,
gives the inequality in the required direction:
\[
 U_3\le R(S_3)=H_1+R(23)+D\le\rho_{23}+D.
\]
Using (10) and \(\rho_{23}\le tU_5\),
\[
 D>2qU_4-tU_5.
\]
In particular,
\[
 D/U_5>q\lambda,\qquad D>2tU_4\ge2R(56).                 \tag{11}
\]
The first follows from \(t\le r/2\le q\lambda\).
For the second, \(2q-t/\lambda\ge3r/2-2>r\ge2t\).

Necessarily \(z_4>0\): if \(z_4=0\), the ordered means
\(x_4,x_5,x_6\) all equal one and \(D=0\), contradicting (11).
If \(Z_{56}=0\), then \(Z_{456}=z_4<2z_4\) directly.
If \(Z_{56}>0\), adding atom 4 raises the zero fraction of cell 56,
so monotonicity of \(h(q)/q\) gives
\[
 D\le(1+z_4/Z_{56})R(56).
\]
By (11), \(z_4>Z_{56}\). Thus in both cases
\[
 Z_{456}<2z_4.                                          \tag{12}
\]
Applying the same monotonicity to addition of atom 3 to atom 4 gives
\[
 R(34)\le(1+z_3/z_4)H_4\le(1+z_3/z_4)U_5.
\]
As \(R(34)>qtU_4\), we have \(z_3/z_4>qt\lambda-1\).
Define \(a=Z_G/Z_{456}\). Since \(qt\lambda\ge2\), (12) yields
\[
 a>\frac{z_3}{2z_4}>
       \frac{qt\lambda-1}{2}
       \ge\frac{qt\lambda}{4}.                           \tag{13}
\]

For a group of mass \(M\), zero mass \(Z\), and a subgroup of mass
\(M_D\), zero mass \(z_D\), put \(a=Z/z_D\ge1\). The elementary
mass-entropy comparison is
\[
 R(\text{group})\ge
 aR(\text{subgroup})-Z(1+\log a).                         \tag{14}
\]
Indeed the left side is at least \(Z\log(M/Z)\), while the subgroup
risk is at most \(z_D[\log(M_D/z_D)+1]\), and \(M\ge M_D\).

All four means in \(3456\) are in the right half. Hence, with
\(c_0=2\log2>1\),
\[
 c_0Z_G\le H_3+H_4+H_5+H_6\le H_0\le U_5.
\]
Apply (14) to group \(3456\), subgroup \(456\), and use
\(1+\log a\le a\). Equations (11) and (13) give
\[
 \frac G{U_5}
 \ge a\left(\frac D{U_5}-\frac1{c_0}\right)
 >a\frac{q\lambda}{2}
 >\frac{q^2t\lambda^2}{8}.                               \tag{15}
\]
Here \(q\lambda\ge15\). The actual old parent then supplies
\[
\boxed{\frac{U_2}{U_5}\ge\frac{G}{tU_5}>
             \frac{q^2\lambda^2}{8}.}                    \tag{16}
\]
Combining (16) with the new ancestor obstruction (6),
\[
 L+1>(\log2)\frac{q^3\lambda^2}{8}>r^3/128.               \tag{17}
\]
This proves (2) in this range. The extra power comes from the true
flat competitor \(S_3\) together with both large matching gaps;
transfer ratios alone would not supply it.

## 6. When \(t>r/2\), use the accepted global bound

The exact read-only reference is M8, round8_all_levels/THEORY.md,
Section 1, equations (2)–(3), lines 45–57:
\[
 \tau_{2345}\le\frac{1+\sqrt{L+1}}{\log2}
              \le4\sqrt{L+1}.                           \tag{18}
\]
No M8 proof is rerun. The bound extends to posterior endpoints and
ties on the present \(U_5>0\) domain by continuity: there are only
finitely many partitions and chains, their risk functions are
continuous, and all denominators remain positive under small
perturbations. Keep the original masses fixed during this limit.

If \(t>r/2\) and \(\tau_{2345}>rt\), (18) implies
\[
 L+1>r^4/64\ge r^3/4\qquad(r\ge16),
\]
which is stronger than (2).

## 7. Scope of the result

Sections 3, 5, and 6 cover all \(\lambda,t\) in the expensive-middle
branch and prove (2), including posterior endpoints and ties.
The direct ancestor obstruction (6) is also available independently
to the fine-pair branch. This note does not claim that the latter
branch, or the general six-state source class, is settled here.

Every constructive step uses one actual chain with four specified
risk ratios. The new inequalities (6), (10), and (16) concern true
unrestricted flat minima. Numerical experiments: zero.
