# M17: direct central amplification replaces the proposed transfer

Independent analytic note. The current dispatch reports that controls
passed. Only round17_shifted_witness is written. Numerical usage is
zero; no old source family is rerun.

The route to a fixed-budget transfer into M16 is not needed. A new
entropy inequality directly handles the central configuration when
\(\lambda=U_4/U_5<r\): full-chain failure forces
\[
\boxed{\frac{U_3}{U_5}>\frac{r^2\lambda}{2}.}              \tag{1}
\]
The cheap crossed pair pays the entropy error in enlarging the zero
mass of the actual central block. This is a risk-valued amplification
statement, not an assumption that the target M16 layers are affordable.

## 1. Actual budgets and nondegeneracy

Keep exactly the M17 witnesses:
\[
\begin{aligned}
&P_2=12\mid3456,\qquad P_3=12\mid34\mid56,\\
&S_3=1\mid2345\mid6,\qquad S_4=1\mid23\mid45\mid6,
\end{aligned}
\]
with each layer at its own true budget \(tU_k\), and
\(\rho_{23}\le tU_5\), \(x_2\le1/2\le x_3\), \(t=2T\).
Write
\[
 v=U_5,\quad B_0=tv,\quad\lambda=U_4/v,\quad
 A=m_2(1-x_2),\quad B=m_3x_3,\quad
 z_i=m_i(1-x_i)\quad(3\le i\le6),
\]
and \(Z_G=z_3+z_4+z_5+z_6\).
Since \(A\ge m_2/2>0\), \(B\ge m_3/2>0\), the finite cheap-pair
hypothesis implies
\[
 0<F(A,B)\le R(23)\le\rho_{23}\le tv.
\]
Thus \(v>0\), every denominator is positive, \(t\ge2\), and
\(\lambda\ge1\). Posterior endpoints and equal means are allowed.

Assume henceforth \(r\ge16\), \(\tau_{2345}>rt\), and \(\lambda<r\).
The actual complete chain with coarsest layer \(1\mid23456\) and
the original \(S_3,S_4,S_{23}\) forces
\[
 A>(r-1)Z_G.                                             \tag{2}
\]
This follows from its actual receiver risk bound, as in the given
M17 interface. If \(Z_G=0\), all posteriors \(x_3,\ldots,x_6\)
equal one; the positive central risk derived below rules that case
out before any division by \(Z_G\).

## 2. Full failure makes the actual triple 345 expensive

Use the single exact chain
\[
 S^{45}_5=1\mid2\mid3\mid45\mid6
 \prec1\mid2\mid345\mid6
 \prec12\mid345\mid6
 \prec12\mid3456.                                        \tag{3}
\]
The four risk ratios, in order \(2,3,4,5\), are bounded by
\[
 t,\qquad 2t,\qquad \rho_{345}/U_4,\qquad \rho_{45}/U_5.
\]
Here \(R(12\mid345\mid6)-R(S_3)
=d_{12}-J(2,345)\le d_{12}\le tU_3\).
Also
\[
 \rho_{45}\le R(S_4)\le tU_4=\lambda B_0<rB_0.
\]
Hence the coarsest, third, and finest layers in (3) fit below \(rt\);
the fourth must fail:
\[
 \rho_{345}>rtU_4=r\lambda B_0.
\]
Let
\[
 D=R(345),\qquad Z=z_3+z_4+z_5,\qquad Z_{45}=z_4+z_5.
\]
Since the intrinsic entropy outside 345 is at most \(H_0\le v\),
\[
 D>r\lambda B_0-v>(r\lambda-1)B_0.                       \tag{4}
\]
The actual \(S_4\) budget supplies \(R(45)\le\lambda B_0\).

If \(Z_{45}=0\), then \(Z=z_3\). Otherwise adding atom 3 to the
right-half cell 45 raises its zero fraction. Monotonicity of
\(h(q)/q\) gives
\[
 D\le(1+z_3/Z_{45})R(45).
\]
Equation (4) implies \(z_3>(r-2)Z_{45}\). Thus, in both cases,
\[
 0<Z\le2z_3\le2B.                                       \tag{5}
\]
The positivity follows because \(D>0\) while all means in 345
are in the right half. In addition, for \(c_0=2\log2>1\),
\[
 c_0 Z\le H_3+H_4+H_5\le H_0\le v.                      \tag{6}
\]

## 3. New entropy bridge: the crossed pair pays the scale-change error

For fixed \(A\ge0\), the function
\[
 f(z)=z\log(1+A/z)
\]
is increasing for \(z>0\). Indeed its derivative is
\(\log(1+A/z)-A/(A+z)\ge0\).
Whenever \(0<Z\le2B\), this gives
\[
\begin{aligned}
 Z\log(1+A/Z)
 &\le2B\log(1+A/(2B))\\
 &\le2B\log(1+A/B)\\
 &\le2F(A,B)\le2B_0.                                    \tag{7}
\end{aligned}
\]
This is the new budget-valued inequality. It controls the actual
logarithmic error even when \(A/B_0\) is arbitrarily large; no bound
on a whole-parent minority mass has been inferred from a fine cell.

Put
\[
 a=\frac{A+Z}{Z}=1+\frac A Z.
\]
By (2), \(Z\le Z_G\), and \(Z>0\),
\[
 a>r.                                                   \tag{8}
\]
The actual cell \(2345\) contains \(345\), and its zero mass is
\(A+Z=aZ\). The binary mass-entropy comparison gives
\[
 R(2345)\ge aD-(A+Z)(1+\log a)
          =a[D-Z(1+\log a)].                             \tag{9}
\]
For completeness, if a group has total mass \(M\), zero mass \(Z'\),
and contains a subgroup of mass \(M_D\), zero mass \(z_D\), then
\[
 R(\text{group})\ge Z'\log(M/Z'),\qquad
 R(\text{subgroup})\le z_D[\log(M_D/z_D)+1].
\]
Using \(M\ge M_D\) and \(a=Z'/z_D\) proves (9).
The enlarged group need not remain in the right half.

By (6) and (7),
\[
 Z(1+\log a)\le v/c_0+2B_0.
\]
Consequently (4) yields
\[
\begin{aligned}
 D-Z(1+\log a)
 &>r\lambda B_0-v-v/c_0-2B_0\\
 &>(r\lambda-3)B_0
 \ge(r\lambda/2)B_0.                                    \tag{10}
\end{aligned}
\]
The second line uses \(t\ge2\), \(c_0>1\), and
\(r\lambda\ge16\).
Combining (8)–(10),
\[
 R(2345)>(r^2\lambda/2)B_0.
\]
The actual central witness has
\(R(2345)\le R(S_3)\le tU_3\), proving (1):
\[
\boxed{\frac{U_3}{v}>\frac{r^2\lambda}{2}.}
\]
This proof does not need a large-\(t\) split, a cheap 56 pair, or an
affordable target M16 three-cell layer.

## 4. Coupling to the new central coarse-risk obstruction

Here is a short independent check of the coarse \(U_3\) inequality
used in the main proof of this round. If
\(R(123)\le(r-1)tU_3\), the exact chain
\[
 S_{23}\prec S_4
 \prec123\mid45\mid6
 \prec123\mid456
\]
has all four ratios at most \(rt\):
\[
\begin{aligned}
 R(123\mid45\mid6)
 &\le(r-1)tU_3+R(S_4)\le rtU_3,\\
 R(123\mid456)
 &\le(r-1)tU_3+R(3456)\le rtU_2.
\end{aligned}
\]
Therefore full failure gives \(R(123)>(r-1)tU_3\).
As \(R(12)+H_3\le R(P_3)\le tU_3\), the original-atom
increment entropy bound implies
\[
 m_3(L+1)\ge J(12,3)>(r-2)tU_3.
\]
The other coarsest repair, \(1\mid23456\), analogously gives
\[
 m_2(L+1)>(r-1)tU_2\ge(r-1)tU_3.
\]
Finally,
\[
 \rho_{23}\ge F(A,B)
 \ge2(\log2)\min(A,B)
 \ge(\log2)\min(m_2,m_3).
\]
Thus the source-specific factor \(t\) cancels, yielding
\[
\boxed{L+1>(\log2)(r-2)\frac{U_3}{v}.}                    \tag{11}
\]
This conclusion is about \(U_3/v\), not \(U_2/v\); the old M16
coarse-parent argument is not copied across incompatible ancestors.

Combining (1) and (11), the entire branch \(\lambda<r\) obeys
\[
 L+1>(\log2)(r-2)\frac{r^2\lambda}{2}>r^3/128.            \tag{12}
\]
In particular it handles the low-\(\lambda\), expensive-middle
case without a transfer to M16. The other branches are addressed
in the main round proof.

## 5. Auxiliary: what a genuine fixed-threshold transfer would permit

The proposed target pair of layers was
\[
 Q_3=1\mid23\mid456,\qquad Q_4=1\mid23\mid4\mid56.
\]
No unconditional fixed-\(a\) estimate for both of their risks is
asserted here. Controlling \(Q_4\) alone would not establish the
actual \(Q_3\) budget. The exact risk differences in QUESTION.md
therefore remain identities, not a completed transfer theorem.

If some argument did prove both
\[
 R(Q_3)\le atU_3,\qquad R(Q_4)\le atU_4
\]
for a source-independent \(a\ge1\), one could set \(s=at\).
The old original witnesses and the cheap pair would then also meet
the threshold \(s\). The M16 proof, read only at its threshold-use
points, uses the threshold through \(s\ge2\), the actual witness
budgets, and the split \(s\le r/2\) versus \(s>r/2\). It does not
need \(s=2T\) until its final normalization. Thus the same argument
would give
\[
 \tau\le16s(1+L)^{1/3},
 \qquad \tau/T\le32a(1+L)^{1/3}.
\]
This is a conditional use of an accepted proof with an explicitly
fixed threshold factor. It does not absorb a variable \(U_4/U_5\)
or an uncontrolled merge cost into the constant.

The direct amplification (7)–(10) supplies the missing science in
this round, so no further search for a fixed transfer is required.
No numerical experiment or old-family parameter modification was
performed.
