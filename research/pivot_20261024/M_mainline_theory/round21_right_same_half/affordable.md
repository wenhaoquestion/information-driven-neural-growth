# M21: a fourth-root bound for the affordable matching middle

Independent pure-analysis note. The dispatch reports the controls
passed. Only round21_right_same_half is written. Numerical usage is
zero, and no old full proof or source family is rerun.

The affordable-middle branch has a stronger bound than requested.
In fact the argument needs no midpoint condition on pair 23.
Its essential geometric assumption is the actual right parent
\(P_2=1234\mid56\).

## 1. Statement with an actual uniform threshold

Let \(s\ge2\), \(v=U_5>0\), \(\ell=L+1\), and
\[
\lambda=U_4/v,\qquad p=U_2/v,\qquad c_0=2\log2,\qquad
D_\ell=1+\ell/c_0.
\]
Assume the actual budgets
\[
\begin{aligned}
&P_2=1234\mid56,\quad P_3=12\mid34\mid56,
&&R(P_k)\le sU_k,\\
&\rho_{23}\le sv,\qquad C_4(P_3)\le2sU_4.
\end{aligned}                                                    \tag{1}
\]
All means need only be ordered. All \(U_k\) are unrestricted TOTAL
minima, and all source masses satisfy \(m_i\ge\gamma\).

Then
\[
\boxed{
\tau_{2345}\le s\left[\frac32+p^{1/4}\right]
             \le s\left[\frac32+D_\ell^{1/4}\right].
}                                                        \tag{2}
\]
For the original \(s=t=2T\),
\[
\boxed{
\frac{\tau_{2345}}T
 \le3+2D_\ell^{1/4}
 \le6(1+L)^{1/4}.
}                                                        \tag{3}
\]
This proves the requested cubic bound on the branch, and more.
It is not a claim of a sharp rate or a matching lower bound.

A finite failure implication is also available:
\[
\boxed{
r\ge4,\quad\tau_{2345}>rs
\quad\Longrightarrow\quad \ell>r^4/32.
}                                                        \tag{4}
\]

## 2. A universal bound on the actual \(U_2/U_5\)

Partition the original atoms into the two posterior half-intervals.
An empty half is omitted, so this is an at-most-two partition.

For one half-group, write \(M\) for its mass, \(Z\) for its total
minority-label mass, and \(H\) for its original intrinsic entropy.
The elementary entropy envelope gives
\[
R(\text{group})\le Z[\log(M/Z)+1].
\]
For every original atom with minority mass \(z_i>0\),
\[
H_i\ge z_i\log(m_i/z_i)
    \ge z_i\log(\gamma/Z).
\]
Summing proves
\[
R(\text{group})-H
 \le Z[L+1+\log M]\le\ell Z.                              \tag{5}
\]
The case \(Z=0\) has zero risk and is immediate.
Since the minority fractions in this half are at most \(1/2\),
the chord inequality gives
\[
c_0 Z\le H.
\]
Apply these two bounds to both halves. With \(H_0=\sum_iH_i\),
\[
U_2\le H_0+\ell H_0/c_0
     =D_\ell H_0\le D_\ell v.
\]
Consequently
\[
\boxed{1\le\lambda\le p\le D_\ell\le2\ell.}               \tag{6}
\]
The last inequality uses \(c_0>1\) and \(\ell\ge1\).
Only original masses were used in (5); no posterior gap or aggregate
mass was substituted for \(\gamma\).

## 3. First actual chain: the cheapest retained matching pair

Let the three matching-pair gaps \(d_{12},d_{34},d_{56}\) be ordered
as \(d_{\min}\le d_{\mathrm{mid}}\le d_{\max}\).
Splitting the pair with the largest gap produces an actual optimal
exact four-cell refinement of \(P_3\):
\[
C_4(P_3)=H_0+d_{\min}+d_{\mathrm{mid}}.
\]
It retains the pair with gap \(d_{\min}\). Split the other remaining
pair to form an exact five-cell layer retaining only that cheapest
pair. The complete chain keeps the original \(P_2,P_3\).

The four risk ratios, in order \(2,3,4,5\), satisfy
\[
s,\qquad s,\qquad2s,\qquad
\frac{H_0+d_{\min}}v.
\]
As
\[
H_0+d_{\min}
 \le\frac{C_4(P_3)+H_0}{2}
 \le sU_4+v/2,
\]
this genuine single chain gives
\[
\boxed{
\frac{\tau_{2345}}s
 \le\max\left\{2,\lambda+\frac1{2s}\right\}
 \le\max\left\{2,\lambda+\frac1s\right\}.
}                                                        \tag{7}
\]
Ties and zero pair gaps cause no problem: choose any compatible
cheapest pair and an optimal matching refinement that retains it.
No assumption is made that this fine pair costs \(sU_5\).

## 4. Second actual chain: the ordered three-aggregate product

Use the accepted M20 ordered entropy-product inequality on the
actual aggregates \(1,23,4\):
\[
R(123)R(234)
 \le[H_1+R(23)+H_4]\,R(1234).
\]
The first factor is at most \(\rho_{23}\le sv\), while the second
is at most \(R(P_2)\le sU_2\). Thus one of the triples
\(E=123\) or \(E=234\) obeys
\[
R(E)\le s\sqrt{vU_2},\qquad
\rho_E\le v+s\sqrt{vU_2}.                                \tag{8}
\]
The ordered aggregate means are valid because the mean of 23 lies
between \(x_2\) and \(x_3\). No midpoint assumption occurs.

If \(E=123\), output
\[
S_{23}\prec123\mid4\mid5\mid6
       \prec123\mid4\mid56\prec1234\mid56.
\]
If \(E=234\), output
\[
S_{23}\prec1\mid234\mid5\mid6
       \prec1\mid234\mid56\prec1234\mid56.
\]
Every displayed sequence is one exact nested chain. In either case,
the third risk is \(\rho_E+d_{56}\), the fourth is \(\rho_E\),
and the fifth is \(\rho_{23}\). Since \(d_{56}\le R(P_3)\le sU_3\),
the four actual ratios are at most
\[
s,\qquad s+\rho_E/U_3,\qquad \rho_E/U_4,\qquad s.
\]
Using \(U_3\ge U_4\), (8) gives
\[
\boxed{
\frac{\tau_{2345}}s
 \le1+\frac1{s\lambda}+\frac{\sqrt p}{\lambda}.
}                                                        \tag{9}
\]
This second chain does not require \(C_4(P_3)\le2sU_4\).
The right parent matters: it contains both triples 123 and 234
within its first cell.

## 5. Combining the two real chains

The choice is between two complete chains, not between incompatible
individual layers. Equations (7) and (9) give
\[
\frac{\tau_{2345}}s\le
\min\left\{
\max(2,\lambda+1/s),\
1+\frac1{s\lambda}+\frac{\sqrt p}{\lambda}
\right\}.                                               \tag{10}
\]
Let \(u=p^{1/4}\ge1\).
If \(\lambda\le u\), the first bound is at most \(u+1\).
If \(\lambda>u\), the second is at most \(u+3/2\), because
\(s\lambda\ge2\). Therefore (2) follows.

For \(s=2T\), (6) gives (3):
\[
3+2D_\ell^{1/4}
 \le3+2(2\ell)^{1/4}
 \le6\ell^{1/4}.
\]
This last constant is deliberately not optimized.

For the finite obstruction (4), assume \(r\ge4\) and
\(\tau_{2345}>rs\). The first chain forces
\(\lambda>r-1/s\ge r/2\). The second forces
\[
\sqrt p>
\left(r-1-\frac1{s\lambda}\right)\lambda
\ge(r/2)\lambda>r^2/4.
\]
Hence \(p>r^4/16\). Since \(p\le2\ell\), this gives
\(\ell>r^4/32\).

## 6. A useful reduction outside the affordable branch

Even without the middle assumption in (1), the product chain (9)
and the universal mass bound (6) remain valid:
\[
\frac{\tau_{2345}}s
 \le\frac32+\frac{\sqrt{D_\ell}}{\lambda}.                \tag{11}
\]
Thus every source with the actual right \(P_2,P_3\) and cheap 23,
regardless of midpoint or independent-witness shape, satisfies the
desired cubic order whenever
\(\lambda\ge\ell^{1/6}\). Indeed, for \(s=2T\),
\[
\frac{\tau_{2345}}T
 \le3+2\sqrt2\,\ell^{1/3}
 \le6\ell^{1/3}.
\]
This is a sufficient quantitative branch, not a claim that all
remaining costly-middle sources have that ratio.

The accepted global bound \(\tau_{2345}\le4\sqrt\ell\) also makes
\(s\ge\ell^{1/6}\) an immediate cubic-order range. These reductions
can focus further work on costly-middle instances with both
\(s<\ell^{1/6}\) and \(U_4/U_5<\ell^{1/6}\), if useful.

## 7. Boundary and scope

All constructive outputs above are exact and therefore admissible
for the unrestricted at-most problem. The proof allows endpoint and
equal posteriors, under the explicit \(U_5>0\) assumption. It never
uses a right-half bound on atom 3 when \(x_3\le1/2\).

The fourth-root result depends on the affordable matching middle and
the right parent. It is not a new theorem for the left-parent lower
families, for a nonmatching witness, or for the general six-state
class. No matching lower bound or sharp-rate claim is made here.
The remaining costly-middle, small-\(\lambda\) range is not settled
by this note. Numerical usage: zero.

The completed THEORY.md settles that remaining range with new
directional coarse obstructions. This affordable note retains
its stronger fourth-root result and the exact scope of its
own two-chain argument.

