# M19: the second crossing has a direct cubic bridge

This note handles the actual configuration
\[
S_3=1\mid234\mid56,\qquad S_4=1\mid23\mid4\mid56
\]
with the old left matching witnesses and inexpensive cross-half
pair 23. It constructs a different third layer when changing
the coarse ancestor, rather than assuming that the M16 third
layer \(1\mid23\mid456\) is affordable. The proof is analytic
and makes no fine-budget assumption about 34 or 56.

## 1. A uniform certificate threshold

The result holds at any actual certificate threshold \(s\ge2\).
Assume
\[
\begin{split}
&P_2=12\mid3456,\qquad P_3=12\mid34\mid56,\qquad
R(P_k)\le sU_k\quad(k=2,3),\\
&S_3=1\mid234\mid56,\qquad S_4=1\mid23\mid4\mid56,\qquad
R(S_k)\le sU_k\quad(k=3,4),\\
&\rho(23)\le sU_5,\qquad x_2\le1/2\le x_3.
\end{split}                                                   \tag{1}
\]
All \(U_k\) remain the true unrestricted TOTAL-risk flat minima
of the original source. This is not a redefinition of its actual
adjacent price \(T\). The M19 application takes \(s=t=2T\);
the uniform formulation also permits a separately proved fixed
absolute enlargement of all the certificate budgets.

Let
\[
v=U_5>0,\quad B_0=sv,\quad
\lambda=U_4/v,\quad \ell=L+1,\quad c_0=2\log2.
\]
The finite cross-half witness excludes \(v=0\), since
\(A=m_2(1-x_2)>0\) and \(B=m_3x_3>0\) imply
\(\rho(23)\ge F(A,B)>0\). Endpoint and equal posteriors are
otherwise allowed.

**Theorem.** Every source satisfying (1) has
\[
\boxed{\tau\le16s(1+L)^{1/3}.}                             \tag{2}
\]
In particular, at \(s=2T\), \(\tau/T\le32(1+L)^{1/3}\).

We prove the finite obstruction
\[
r\ge16,\quad\tau>rs
\quad\Longrightarrow\quad
\ell>r^3/128.                                              \tag{3}
\]
Write \(q=r-1\) during this proof.

## 2. A changed third layer restores a two-sided atom budget

Consider the actual full chain
\[
123\mid456,\qquad123\mid4\mid56,\qquad S_4,\qquad S_{23}.
                                                               \tag{4}
\]
Each level refines the preceding one. In particular,
\(S_4=1\mid23\mid4\mid56\) refines the new third layer;
no claim is made that the new coarse ancestor coarsens the
original \(S_3\).

If \(R(123)\le qsU_3\), then the third risk in (4) is at most
\[
R(123)+H_4+R(56)\le qsU_3+R(S_4)
\le qsU_3+sU_4\le rsU_3.
\]
Its coarse risk is at most
\[
R(123)+R(456)
\le qsU_3+R(3456)\le qsU_3+sU_2\le rsU_2.
\]
The fourth and fifth ratios are at most \(s\).
Thus full failure in (3) forces
\[
R(123)>qsU_3.                                              \tag{5}
\]
The actual original matching budget gives
\(R(12)+H_3\le R(P_3)\le sU_3\), so
\[
J(12,3)>(r-2)sU_3.                                        \tag{6}
\]

For any disjoint original atom \(i\), its merge gap with a
group \(D\) is bounded by component entropy:
\[
J(D,i)\le F(M_D,m_i)
\le m_i\left[1+\log\frac{M_D+m_i}{m_i}\right]
\le m_i\ell.                                              \tag{7}
\]
Only \(m_i\ge\gamma\) and \(M_D+m_i\le1\) are used.
In particular \(m_3\ell>(r-2)sU_3\).

There is also the actual chain
\[
1\mid23456,\qquad S_3,\qquad S_4,\qquad S_{23}.
\]
Its last three ratios are at most \(s\). Its coarse risk
difference from the old \(P_2\) is
\[
H_1+R(23456)-R(P_2)=J(3456,2)-d_{12}\le m_2\ell.
\]
Failure therefore gives
\[
m_2\ell>qsU_2\ge qsU_3.
\]
Together with (6)--(7),
\[
\min(m_2,m_3)\ell>(r-2)sU_3.                               \tag{8}
\]

The cross-half pair provides the correct original-atom budget:
\[
B_0\ge \rho(23)\ge R(23)\ge F(A,B)\ge c_0\min(A,B),
\qquad
\min(m_2,m_3)\le2\min(A,B).
\]
Eliminating these masses from (8) proves the new obstruction
\[
\boxed{\ell>(\log2)(r-2)U_3/v.}                           \tag{9}
\]
Its scale is \(U_3\). It does not charge the entire 234 cell
to \(U_5\), nor assume an inexpensive transferred M16 third
layer.

## 3. One matching repair separates the budget cases

Use the full chain
\[
P_2,\qquad P_3,\qquad Q_4=1\mid2\mid34\mid56,
\qquad S_{34}\ \hbox{or}\ S_{56}.                          \tag{10}
\]
Both fine choices refine \(Q_4\), and \(Q_4\) refines the
actual \(P_3\). Its fourth risk is
\[
R(Q_4)=H_0+d_{34}+d_{56}
=R(S_4)+d_{34}-d_{23}.
\]
Thus it has the two useful simultaneous bounds
\[
R(Q_4)\le sU_4+d_{34},\qquad R(Q_4)\le R(P_3)\le sU_3.
                                                               \tag{11}
\]

If \(\lambda<r\), the actual \(S_4\) contains pair 56, so
\[
\rho(56)\le R(S_4)\le sU_4<rsv.
\]
The fine choice \(S_{56}\) in (10) is affordable at the test
threshold. Failure forces
\[
d_{34}>qsU_4=q\lambda B_0\ge qB_0.                         \tag{12}
\]

If \(\lambda\ge r\) and \(U_3>rU_4\), then directly
\[
U_3/v>r\lambda\ge r^2.                                    \tag{13}
\]
This case already has the desired quadratic benchmark.

For the remaining case \(\lambda\ge r\), \(U_3\le rU_4\),
the second bound in (11) puts the fourth risk of (10)
below \(rsU_4\). If \(\rho(34)\le rsv\), taking fine layer
\(S_{34}\) would make (10) a successful full chain.
Hence failure forces \(\rho(34)>rsv\), so
\[
R(34)=\rho(34)-H_0+H_3+H_4
>(r-1/s)B_0>qB_0.                                        \tag{14}
\]
The cases (12) and (14) therefore have the common consequence
\[
\boxed{R(34)>qB_0.}                                       \tag{15}
\]
Every source under consideration either already satisfies
(13), or satisfies (15). In particular the argument never
identifies the \(sU_4\) cost of 56 with an \(sU_5\) cost.

## 4. The inexpensive 23 pair pays a cross-half anchor error

Assume (15). Put
\[
z_i=m_i(1-x_i),\quad
Z=z_3+z_4,\quad Z_G=z_3+z_4+z_5+z_6.
\]
All these original right-side zero fractions are at most
\(1/2\), and
\[
c_0Z\le H_3+H_4\le H_0\le v.                              \tag{16}
\]
Equation (15) implies \(R(34)>0\), hence \(Z>0\).

If \(z_4>0\), adding the leftward atom 3 to 4 increases
the zero fraction. Monotonicity of \(h(u)/u\) gives
\[
R(34)\le(1+z_3/z_4)H_4\le(1+z_3/z_4)v.
\]
Together with (15), \(s\ge2\), and \(q\ge15\), this yields
\[
z_3/z_4>qs-1\ge q,
\]
and therefore \(Z\le2z_3\).
If \(z_4=0\), the same conclusion is immediate:
\(Z=z_3>0\). In both cases the cross-half condition gives
\[
Z\le2z_3\le2m_3x_3=2B.                                   \tag{17}
\]

The full chain with coarse layer \(1\mid23456\) fails.
The original coarse layer \(12\mid3456\) has budget \(sU_2\).
Since \(Z_G\ge Z>0\), moving atom 2 to its old right
receiver and using ordered zero fractions gives
\[
H_1+R(23456)\le(1+A/Z_G)R(P_2).
\]
Consequently
\[
A>qZ_G\ge qZ.                                             \tag{18}
\]
Define \(a=(A+Z)/Z>r\).

For the actual group \(234\) anchored at its subgroup 34,
the elementary entropy envelope is
\[
R(234)\ge a\{R(34)-Z(1+\log a)\}.                          \tag{19}
\]
To see its scope, \(R(234)\) is at least its zero mass
times the logarithm of total mass divided by zero mass;
\(R(34)\le Z[\log(M_{34}/Z)+1]\), and
\(M_{234}\ge M_{34}\). These imply (19).
The group 234 need not have its mean in the right half.

The logarithmic error in (19) is controlled by the full
entropy budget of 23, rather than by a false same-half
assumption for 234. Equations (17)--(18) imply
\[
\begin{split}
B_0&\ge F(A,B)\ge F(A,Z/2)\\
&\ge (Z/2)\log(1+2A/Z)\ge (Z/2)\log a.
\end{split}
\]
Thus
\[
Z\log a\le2B_0,\qquad Z\le v/c_0.                         \tag{20}
\]
Combining (15), (19), and (20),
\[
R(34)-Z(1+\log a)
>\left(q-2-\frac1{sc_0}\right)B_0
>\frac r2 B_0
\]
for \(r\ge16\), \(s\ge2\), and \(c_0>1\).
Since \(a>r\),
\[
R(234)>\frac{r^2}{2}B_0.
\]
The actual \(S_3\) contains 234 and satisfies its original
budget, so
\[
\boxed{U_3/v\ge R(234)/(sv)>r^2/2.}                       \tag{21}
\]

No label-zero denominator has been suppressed:
\(Z>0\) follows from (15); \(Z_G>0\) follows from \(Z>0\);
\(z_4=0\) is handled directly. Posterior ties are harmless
except where a strictly positive forced risk rules them out.
The entropy chord is applied only to the original subgroup
34, not to the cross-half parent 234.

## 5. Finite conclusion and use within the full left-matching class

Either (13) or (21) holds, so every failure \(\tau>rs\),
\(r\ge16\), gives \(U_3/v>r^2/2\). The new entropy
obstruction (9) therefore implies
\[
\ell>(\log2)(r-2)\frac{r^2}{2}>r^3/128.
\]
This proves (3).

Choose \(r=16\ell^{1/3}\ge16\). Failure would imply
\(\ell>r^3/128=32\ell\), which is impossible. Thus
\[
\tau\le16s(1+L)^{1/3}.
\]
At \(s=t=2T\), this is the desired cubic upper bound for
the second crossing. If a separate part of the class-cover
argument supplies all the witnesses (1) at a fixed multiple
of \(t\), the same fixed multiple can be inserted for \(s\);
the proof uses only the displayed budgets and \(s\ge2\).

The new scientific content is the changed-third-layer full
chain (4), the resulting \(U_3/U_5\) entropy obstruction (9),
and the cross-half anchor (19)--(20). The single matching
repair (10) makes them applicable without buying 34 or 56
at the wrong budget. No M16 third-layer transfer, old
general square-root upper bound, or source recalculation
is used.

This note settles the second crossing only. It does not
by itself certify the entire seven-shape class cover,
a matching lower family for this specific crossing, or a
general six-state cubic upper bound. Numerical usage and
writes outside M19 are zero.

