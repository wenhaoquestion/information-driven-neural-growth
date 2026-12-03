# M17: a direct central-witness cubic upper bound

This note proves a cubic mass-floor obstruction for the exact
central configuration in QUESTION.md. The proof does not transfer
the source to M16, assume an affordable original matching middle,
or use an earlier general square-root upper bound. All successful
candidates are complete deterministic chains with actual TOTAL-risk
denominators. Numerical usage is zero.

## 1. Hypotheses and notation

Keep the original masses \(m_i\ge\gamma>0\), ordered posteriors,
and actual witnesses
\[
\begin{split}
&P_2=12\mid3456,\quad P_3=12\mid34\mid56,\quad
R(P_k)\le tU_k\quad(k=2,3),\\
&S_3=1\mid2345\mid6,\quad S_4=1\mid23\mid45\mid6,\quad
R(S_k)\le tU_k\quad(k=3,4),\\
&\rho(23)\le tU_5,\qquad x_2\le1/2\le x_3.
\end{split}                                                   \tag{1}
\]
Here \(t=2T\), where \(T\) is the actual same-source adjacent
denominator. All \(U_k\) are unrestricted deterministic flat
TOTAL-risk minima. Set
\[
v=U_5,\quad B_0=tv,\quad \lambda=U_4/v,\quad
\ell=L+1,\quad c_0=2\log2.
\]
Work on \(v>0\), so \(t\ge2\) and \(\lambda\ge1\).
This is the same normalized domain as M16. A finite cheap
cross-half witness in fact excludes \(v=0\): positive original
masses give \(A=m_2(1-x_2)>0\) and \(B=m_3x_3>0\), hence
\(\rho(23)\ge F(A,B)>0\). Endpoint and repeated posteriors are
otherwise allowed.

For a set \(D\), write
\[
\rho(D)=H_0+R(D)-\sum_{i\in D}H_i.
\]
Thus \(\rho(345)\) is the risk of \(1\mid2\mid345\mid6\).
On the right half use \(z_i=m_i(1-x_i)\), \(i=3,4,5,6\),
and \(Z_D=\sum_{i\in D}z_i\). Then
\[
c_0Z_{3456}\le H_3+H_4+H_5+H_6\le H_0\le v.                \tag{2}
\]

For the obstruction proof assume
\[
r\ge16,\qquad \tau>rt.                                    \tag{3}
\]

## 2. A new left-end chain gives a symmetric \(U_3\) entropy budget

The ancestor \(123\mid456\) does not coarsen the given \(S_3\).
The following different third layer repairs that actual interface:
\[
123\mid456,\qquad123\mid45\mid6,\qquad S_4,\qquad S_{23}.
                                                               \tag{4}
\]
Every level refines its predecessor. If
\(R(123)\le(r-1)tU_3\), then its third ratio is at most \(rt\),
because \(R(45)+H_6\le R(S_4)\le tU_4\le tU_3\).
Its coarse risk is bounded by
\[
R(123)+R(456)
\le(r-1)tU_3+R(3456)
\le(r-1)tU_3+tU_2\le rtU_2.
\]
The fourth and fifth ratios are at most \(t\).
Therefore failure (3) forces
\[
R(123)>(r-1)tU_3.                                         \tag{5}
\]

Let \(J(D,i)=R(D\cup\{i\})-R(D)-H_i\).
The original matching budget gives
\(R(12)+H_3\le R(P_3)\le tU_3\), so
\[
J(12,3)>(r-2)tU_3.                                        \tag{6}
\]
For an original atom of mass \(m_i\), the component-indicator
entropy bound yields
\[
J(D,i)\le F(M_D,m_i)
\le m_i\left[1+\log\frac{M_D+m_i}{m_i}\right]
\le m_i\ell.                                              \tag{7}
\]
Only the original mass floor and total mass at most one enter
the last step. No positivity of a label mass is needed.

The other actual full chain
\[
1\mid23456,\qquad S_3,\qquad S_4,\qquad S_{23}
\]
has last three ratios at most \(t\). Comparing its coarse risk
to the original \(P_2\), failure gives
\[
(r-1)tU_2
< H_1+R(23456)-R(P_2)
=J(3456,2)-d_{12}
\le m_2\ell.                                              \tag{8}
\]
Equations (6)--(8), and \(U_2\ge U_3\), imply
\[
(r-2)tU_3<\min(m_2,m_3)\ell.
\]
The cheap cross-half pair supplies
\[
tv\ge\rho(23)\ge R(23)\ge F(A,B)
\ge c_0\min(A,B),\qquad
\min(m_2,m_3)\le2\min(A,B).
\]
Consequently the new central-configuration obstruction is
\[
\boxed{\ell>(\log2)(r-2)\frac{U_3}{v}.}                    \tag{9}
\]

This is an \(U_3\) statement, not a copied \(U_2\) statement
from M16. Its second mass bound comes from the new complete
chain (4), with a changed third layer.

## 3. Two right-side candidates and a general entropy envelope

The supplied simultaneous \(2\to1\) candidate is
\[
P_2,\quad12\mid345\mid6,\quad12\mid3\mid45\mid6,
\quad S_{12}\ \hbox{or}\ S_{45}.
\]
Its four ratios are at most
\[
t,\quad2t,\quad t+d_{12}/U_4,\quad
\min(\rho(12),\rho(45))/v.                                 \tag{10}
\]
In particular, failure implies
\[
d_{12}>(r-1)tU_4
\quad\hbox{or}\quad
\rho(12)>rtv\ \hbox{and}\ \rho(45)>rtv.                     \tag{11}
\]

A second candidate, allowing either indicated fine pair, is
\[
P_2,\quad12\mid345\mid6,\quad1\mid2\mid345\mid6,
\quad S_{34}\ \hbox{or}\ S_{45}.                           \tag{12}
\]
The first two ratios are at most \(t,2t\). Indeed moving 2
from 2345 to singleton 1 increases the given \(S_3\) risk
by at most \(d_{12}\le tU_3\). The fourth-layer risk is
\(\rho(345)\); each indicated fine layer refines its triple.
Also
\[
\rho(345)\le R(S_3)\le tU_3,                               \tag{13}
\]
because the given \(S_3\) coarsens \(1\mid2\mid345\mid6\).

We will use the elementary zero-fraction addition inequality
\[
R(D\cup E)\le(1+Z_D/Z_E)R(E)                               \tag{14}
\]
when \(Z_E>0\) and the added group's zero fraction is at
least the receiver's. It follows from monotonicity of \(h(q)/q\).
All its uses below follow the posterior order; zero denominators
are handled separately.

For any subgroup \(E\subseteq G\) with zero mass \(Z_E>0\),
put \(a=Z_G/Z_E\ge1\). The entropy upper and lower bounds give
\[
\boxed{R(G)\ge aR(E)-Z_G(1+\log a).}                       \tag{15}
\]
This inequality does not require \(G\) to lie in one half.
It uses \(M_G\ge M_E\) and the same selected zero label.
If \(G\subseteq3456\), (2) and \(1+\log a\le a\) further give
\[
R(G)/v\ge a\{R(E)/v-1/c_0\}.                              \tag{16}
\]

## 4. Small \(\lambda\): the cheap crossing pair pays for the log error

Suppose
\[
\lambda<r.
\]
The actual \(S_4\) budget gives \(\rho(45)\le tU_4<rtv\).
Candidate (12) with fine pair 45 would meet every budget if
\(\rho(345)\le rtU_4\). Hence
\[
\rho(345)>rtU_4.                                          \tag{17}
\]

Put \(Z_{45}=z_4+z_5\) and \(Z=Z_{345}\).
Equation (17) implies \(R(345)>0\), so \(Z>0\).
If \(Z_{45}>0\), applying (14) to 3 and 45 while retaining
the outside baseline gives
\[
\begin{split}
\rho(345)
&\le \rho(45)-H_3+(z_3/Z_{45})R(45)\\
&\le(1+z_3/Z_{45})\rho(45).
\end{split}
\]
Together with \(\rho(45)\le tU_4\), this yields
\(z_3>(r-1)Z_{45}\), and hence \(Z\le2z_3\).
If \(Z_{45}=0\), the latter conclusion holds directly:
\(Z=z_3>0\). Thus in every case
\[
Z\le2z_3\le2B.                                            \tag{18}
\]

The coarse chain \(1\mid23456,S_3,S_4,S_{23}\) also fails.
Its risk can be bounded by moving original atom 2 from the
old left parent into 3456. Since \(Z_G=Z_{3456}\ge Z>0\),
the ordered zero-fraction addition bound gives
\[
H_1+R(23456)\le(1+A/Z_G)R(P_2).
\]
Therefore actual failure forces
\[
A>(r-1)Z_G\ge(r-1)Z.                                     \tag{19}
\]
Define \(a=(A+Z)/Z>r\), the zero-mass ratio between 2345 and 345.

Apply the general envelope (15) to \(G=2345,E=345\):
\[
R(2345)\ge a\{R(345)-Z(1+\log a)\}.                        \tag{20}
\]
It is important that 2345 is not assumed to be a same-half group.
The error in (20) is instead paid by the actual cheap pair:
by (18), monotonicity of \(F\), and \(a=1+A/Z\),
\[
\begin{split}
B_0&\ge F(A,B)\ge F(A,Z/2)\\
&\ge (Z/2)\log(1+2A/Z)\ge (Z/2)\log a.
\end{split}
\]
Thus
\[
Z\log a\le2B_0,\qquad Z\le v/c_0.                         \tag{21}
\]
The second bound only uses the same-half original subgroup 345.

Finally, (17) retains the outside baseline correctly:
\[
R(345)=\rho(345)-H_0+H_3+H_4+H_5
>r tU_4-v=(r\lambda-1/t)B_0.
\]
Using (21),
\[
R(345)-Z(1+\log a)
>\left[r\lambda-2-\frac{1+1/c_0}{t}\right]B_0
>\frac{r\lambda}{2}B_0,
\]
where \(t\ge2\), \(c_0>1\), \(r\ge16\), and \(\lambda\ge1\).
Equations (20) and \(a>r\) therefore give
\[
R(2345)>\frac{r^2\lambda}{2}B_0.
\]
The actual central \(S_3\) budget now implies
\[
\boxed{U_3/v>r^2\lambda/2\ge r^2/2.}                      \tag{22}
\]

This branch does not require the first alternative in (11).
The two explicit failed candidates, together with the cheap
cross-half entropy budget, already imply (22). In particular,
no statement about 56's \(U_5\) affordability is needed.

## 5. Large \(\lambda\): middle failure or two right-side fine risks

Suppose \(\lambda\ge r\). If the middle alternative in (11)
holds, the actual matching budget gives
\[
tU_3\ge R(P_3)\ge d_{12}>(r-1)tU_4,
\]
hence
\[
\boxed{U_3/v>(r-1)\lambda\ge r^2/2.}                      \tag{23}
\]

Otherwise (11) gives, in particular, \(\rho(45)>rtv\).
If \(U_3/U_4>r\), then immediately \(U_3/v>r\lambda\ge r^2\).
It remains to treat
\[
U_3/U_4\le r.
\]
By (13), the fourth ratio of candidate (12) is then at most
\(rt\). Choosing its fine pair 34 would succeed if
\(\rho(34)\le rtv\). Therefore failure forces
\[
\rho(34)>rtv,\qquad \rho(45)>rtv.                          \tag{24}
\]
The merged pair TOTAL risks consequently satisfy
\[
R(34),R(45)>(rt-1)v.                                     \tag{25}
\]

Here \(z_4>0\): if \(z_4=0\), ordering makes \(x_4=x_5=1\),
contradicting \(R(45)>0\). Applying (14) to 3 and 4 gives
\[
R(34)\le(1+z_3/z_4)H_4\le(1+z_3/z_4)v,
\qquad z_3>(rt-2)z_4.
\]
If \(z_5>0\), applying (14) to 4 and 5 gives
\(z_4>(rt-2)z_5\). If \(z_5=0\), the fraction below is one.
In either case
\[
\frac{z_4}{z_4+z_5}\ge\frac12,\qquad
a=\frac{Z_{345}}{Z_{45}}>\frac{rt-2}{2}.
\]
Use (16), anchored at 45 inside 345, and (25):
\[
\frac{R(345)}v
\ge a\left(\frac{R(45)}v-\frac1{c_0}\right)
>\frac{(rt-2)^2}{2}
\ge\frac{r^2t^2}{8}.
\]
The actual central witness contains 345 within its large cell, so
\(R(345)\le R(2345)\le tU_3\). Thus
\[
\boxed{U_3/v>r^2t/8\ge r^2/4.}                            \tag{26}
\]
This direct anchor proof requires no older product theorem and no
56 budget.

## 6. Uniform necessity and the resulting central upper bound

Sections 4--5 exhaust all \(\lambda\) and both alternatives (11).
Every full-chain failure (3) therefore implies
\[
U_3/v>r^2/4.
\]
Combining this with the new coarse entropy lemma (9),
\[
\ell>(\log2)(r-2)\frac{r^2}{4}>r^3/128,\qquad r\ge16.      \tag{27}
\]
The stated constant is conservative.

For a fixed source take \(r=16\ell^{1/3}\ge16\).
If \(\tau>rt\), (27) would give
\(\ell>r^3/128=32\ell\), an impossibility. Hence
\[
\boxed{\tau/T\le32(1+L)^{1/3}}.                            \tag{28}
\]
All small-\(\lambda\), large-\(\lambda\), middle, and fine
possibilities are covered without a separate large-\(t\) branch.
The proof only used the actual same-source \(t\) in the specified
witnesses; it was neither enlarged nor charged to a different
denominator.

The genuinely new ingredients are the changed-third-layer chain
(4), producing the \(U_3/U_5\) entropy obstruction (9), and the
cross-half anchor (20)--(21), where the cheap pair pays for a
logarithmic envelope error over a group that need not lie in one
half. The alternative fine choice \(S_{34}\) in (12) closes the
remaining large-\(\lambda\) fine case.

This proves an upper bound for precisely the stated central
configuration. There is no accepted matching lower family for
this class in the current task, so no \(\Theta\)-order statement
is inferred. No claim is made for the reflected parent, all
seven fourth-layer shapes, or the general six-state class.
Numerical work, old-family reruns, and writes outside M17 are zero.

