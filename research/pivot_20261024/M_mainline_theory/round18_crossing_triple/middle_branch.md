# M18: the small-\(\lambda\) branch closes through a new triple chain

Independent pure-analysis note. The current dispatch reports controls
passed and authorizes work only in round18_crossing_triple. There are
no numerical runs or old-round edits.

For the actual M18 configuration, let \(v=U_5\), \(\lambda=U_4/v\),
\(\ell=L+1\), \(t=2T\), and \(q=r-1\). This note proves
\[
\boxed{
 r\ge16,\quad \lambda<r,\quad \tau_{2345}>rt
 \quad\Longrightarrow\quad \ell>r^3/128 .
}                                                        \tag{1}
\]
The new step is a complete chain retaining fine pair 34 and using
triple 345 at the four-cell layer. Its three-cell budget is controlled
by the true \(U_3/U_4\) gap forced by the first two failed repairs.
Neither \(R(234)\) nor the cost of pair 34 is treated as an \(U_5\)
budget.

## 1. Domain and actual budgets

Use the prescribed actual witnesses
\[
\begin{aligned}
 &P_2=12\mid3456,\qquad P_3=12\mid34\mid56,\\
 &S_3=1\mid234\mid56,\qquad S_4=1\mid234\mid5\mid6,
\end{aligned}
\]
with their respective \(tU_k\) budgets, and
\(\rho_{23}\le tv\), \(x_2\le1/2\le x_3\).

Let \(H_i=m_i h(x_i)\), \(H_0=\sum_iH_i\),
\(d_{ij}=R(ij)-H_i-H_j\), and \(\rho_{ij}=H_0+d_{ij}\).
The finite cheap-pair hypothesis forces \(v>0\): the zero mass from
atom 2 and the one mass from atom 3 are both positive, at least
\(m_2/2\) and \(m_3/2\), so \(R(23)>0\).
Consequently all benchmark denominators are positive,
\(t\ge2\), and \(\lambda\ge1\). Ordered endpoint or repeated
posteriors are allowed.

Refining the central cell of \(S_4\) gives
\[
 \rho_{34}\le R(S_4)\le tU_4=t\lambda v.
                                                               \tag{2}
\]
Thus, when \(\lambda<r\), fine pair 34 fits the test budget \(rtU_5\).
This is an \(r\)-dependent statement and is never replaced by
\(\rho_{34}\le tU_5\).

## 2. The two known matching repairs force a true flat-risk gap

The two exact chains through the original \(P_2,P_3\), with respective
four-cell layers \(12\mid34\mid5\mid6\) and
\(1\mid2\mid34\mid56\), can both use the finest pair 34.
Their four actual ratios are bounded by
\[
 t,\quad t,\quad t+d_{12}/U_4,\quad t\lambda
\]
and
\[
 t,\quad t,\quad t+d_{56}/U_4,\quad t\lambda.
\]
Under complete-chain failure and \(\lambda<r\), they imply
\[
 d_{12}>qtU_4,\qquad d_{56}>qtU_4.                        \tag{3}
\]
The actual matching witness then gives
\[
 tU_3\ge R(P_3)=H_0+d_{12}+d_{34}+d_{56}>2qtU_4.
\]
In particular,
\[
\boxed{U_3>2qU_4.}                                      \tag{4}
\]
The role of (4) is not simply to classify flat ratios: it supplies
the missing three-cell budget for the following new chain.

## 3. A new complete chain forces triple 345 to be expensive

Consider the exact nested chain
\[
 S^{34}_5=1\mid2\mid34\mid5\mid6
 \prec Q_4=1\mid2\mid345\mid6
 \prec Q_3=12\mid345\mid6
 \prec P_2=12\mid3456.                                   \tag{5}
\]
Write
\[
 \rho_{345}=H_1+H_2+R(345)+H_6=R(Q_4).
\]
Suppose for contradiction that \(\rho_{345}\le rtU_4\).
The three-cell risk is genuinely bounded:
\[
\begin{aligned}
 R(Q_3)
 &=R(12)+R(345)+H_6\\
 &\le R(P_3)+\rho_{345}\\
 &\le tU_3+rtU_4
 <\left(1+\frac{r}{2q}\right)tU_3
 \le2tU_3.
\end{aligned}                                                   \tag{6}
\]
The last step uses \(r\ge2\), and \(2t\le rt\).
Thus the four risk ratios of (5), in order \(2,3,4,5\), satisfy
\[
 t,\qquad <2t,\qquad \le rt,\qquad \le t\lambda<rt.
                                                               \tag{7}
\]
They are all ratios of this one actual chain.
Complete-chain failure therefore forces the new risk inequality
\[
\boxed{\rho_{345}>rtU_4.}                                \tag{8}
\]
This conclusion is the new structural input beyond the two matching
repairs and the supplied coarse-entropy interface.

## 4. The two expensive right blocks force quadratic coarse risk

Let
\[
\begin{aligned}
 z_i&=m_i(1-x_i)\quad(3\le i\le6),&
 Z_{34}&=z_3+z_4,& Z_{56}&=z_5+z_6,\\
 Z_G&=z_3+z_4+z_5+z_6,&
 D&=R(345),& W&=R(56),\qquad G=R(3456).
\end{aligned}
\]
All these atoms lie in the right posterior half. From (8) and
\(H_0\le v\),
\[
 D>(rt\lambda-1)v.                                      \tag{9}
\]
From (3),
\[
 W>qt\lambda v.                                         \tag{10}
\]

Necessarily \(z_5>0\): if \(z_5=0\), ordering forces
\(x_5=x_6=1\), contradicting (10). Adding the group 34 to atom 5
increases its zero fraction. Since \(h(q)/q\) decreases,
\[
 D\le\left(1+\frac{Z_{34}}{z_5}\right)H_5
       \le\left(1+\frac{Z_{34}}{z_5}\right)v.
\]
Equation (9) implies
\[
 Z_{34}/z_5>rt\lambda-2.                                 \tag{11}
\]

If \(z_6>0\), the same entropy monotonicity gives
\[
 W\le(1+z_5/z_6)H_6\le(1+z_5/z_6)v.
\]
Since \(qt\lambda\ge30\), (10) implies \(z_6<z_5\).
If \(z_6=0\), that conclusion for the combined mass is immediate.
Thus in both cases
\[
 Z_{56}\le2z_5.
\]
For \(a=Z_G/Z_{56}\), (11) and \(rt\lambda\ge32\) yield
\[
 a>\frac{rt\lambda-2}{2}\ge\frac{rt\lambda}{4}.            \tag{12}
\]

Use the mass-entropy comparison with subgroup 56 inside group 3456:
\[
 G\ge aW-Z_G(1+\log a).                                  \tag{13}
\]
For clarity, (13) follows from
\[
 G\ge Z_G\log(M_G/Z_G),\qquad
 W\le Z_{56}[\log(M_{56}/Z_{56})+1],\qquad M_G\ge M_{56}.
\]
It does not require group mass or minority mass to be small relative
to the subgroup's total mass.

Set \(c_0=2\log2>1\). Since the four means are in the right half,
\[
 c_0Z_G\le H_3+H_4+H_5+H_6\le H_0\le v.
\]
Applying this and \(1+\log a\le a\) in (13), then using (10)–(12),
\[
\begin{aligned}
 \frac Gv
 &\ge a\left(\frac Wv-\frac1{c_0}\right)\\
 &>\frac{rt\lambda}{4}\cdot\frac{qt\lambda}{2}
 =\frac{rq\,t^2\lambda^2}{8}.
\end{aligned}                                                   \tag{14}
\]
The actual original parent has \(G\le R(P_2)\le tU_2\).
Thus the new coarse-risk conclusion is
\[
\boxed{\frac{U_2}{U_4}>
                 \frac{rq\,t\lambda}{8}.}                \tag{15}
\]
The denominator is still \(U_4\). Nothing here charges the entire
234 cell to the cheap-pair \(U_5\) budget.

## 5. Cubic necessity from the group-level coarse interface

Both \(1234\mid56\) and \(1\mid23456\) coarsen the actual \(S_3\),
so they can each be followed by \(S_3,S_4,S_{23}\).
For completeness, their risk increments relative to the old parent
are respectively at most \(J(12,34)\) and \(J(3456,2)\).
The component-entropy bound gives
\[
 J(12,34)\le m_{34}\ell,\qquad
 J(3456,2)\le m_2\ell,
\]
using \(m_{34}\ge\gamma\), \(m_2\ge\gamma\).
Hence full failure gives
\[
 qtU_2<\min(m_2,m_{34})\ell.
\]
Let \(A=m_2(1-x_2)\), \(B_{34}=m_3x_3+m_4x_4\).
The cross-half ordering and the actual central-cell budget imply
\[
\begin{aligned}
 \min(m_2,m_{34})&\le2\min(A,B_{34}),\\
 2(\log2)\min(A,B_{34})
 &\le F(A,B_{34})\le R(234)\le tU_4.
\end{aligned}
\]
This is precisely the supplied, correctly normalized group interface:
\[
 \ell>(\log2)q\,U_2/U_4.                                 \tag{16}
\]
Combining it with the new actual-risk inequality (15),
\[
 \ell>(\log2)\frac{r q^2 t\lambda}{8}>r^3/128.             \tag{17}
\]
Indeed \(q\ge r/2\), \(t\lambda\ge2\), and \(\log2>1/2\).
This proves (1) with slack in the constant and without a large-\(t\)
split.

## 6. Scope and unresolved work outside this note

The entire \(\lambda<r\) branch is covered. The argument allows
posterior endpoints and ties; the only divided minority masses,
\(z_5\) and \(Z_{56}\), were proved positive, and \(z_6=0\) was
handled directly. It does not assume any actual witness is flat.

The complementary \(\lambda\ge r\) branch is not asserted here;
it is a separate contribution to the main round proof. This note
does not claim a theorem for all matching configurations or for the
global six-state class. No lower-bound family was rerun or claimed
to satisfy this configuration. Numerical usage: zero.
