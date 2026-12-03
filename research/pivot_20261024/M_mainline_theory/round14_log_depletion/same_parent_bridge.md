# M14: a same-chain bridge through the second fine pair

Independent analytic note for P09-M14-LOG-DEPLETION. Only this round is
written. No numerical runs are used. The conclusion concerns exactly the
matching, cheap-middle, cross-half subclass in `QUESTION.md`.

## 1. The actual certificate and the new exchange

Write \(H_i=m_i h(x_i)\), \(H_0=\sum_iH_i\), and
\(\rho_{ij}=H_0+d_{ij}\), where \(d_{ij}=R(ij)-H_i-H_j\).
The flat benchmarks \(U_k\) are the actual unrestricted TOTAL-risk minima.
Let \(T=\max(\tau_{23},\tau_{34},\tau_{45})\), \(t=2T\), and \(B_0=tU_5\).
Use the assumed actual interval certificate

\[
 P_3=12\mid34\mid56\prec P_2,
 \qquad P_2\in\{12\mid3456,\;1234\mid56\},
\]

with respective risk ratios at most \(t,t\). Its best four-cell
refinement \(Q_4\) has ratio at most \(2t\). It is one of

\[
1\mid2\mid34\mid56,\qquad
12\mid3\mid4\mid56,\qquad
12\mid34\mid5\mid6.
\]

Set \(z_i=m_i(1-x_i)\) for \(i=3,4,5,6\). In this subclass all four
means are at least \(1/2\). The following bound is the new bridge:

\[
\boxed{\quad
\tau_{2345}\le
\max\left\{2t\left(1+\frac{z_4}{z_5}\right),
                 \frac{\rho_{45}}{U_5}\right\}.
\quad}                                                    \tag{1}
\]

It keeps the actual budget of pair \(45\); no constant-\(t\) bound on
\(\rho_{45}/U_5\) is assumed.

To prove (1), simultaneously change atom 4's label to atom 5's label
at every level of the given 2/3/4 chain. If those labels were already
equal, the cell and its risk do not change. Otherwise the receiving
cell consists of atoms at least as far right as atom 5. Its zero
fraction \(q\) is at most \(1-x_4\), and its zero mass \(Z\) is at least
\(z_5\). Adding atom 4 raises the receiver's zero fraction. Since
\(h(q)/q\) is decreasing for \(0<q<1\),

\[
 R(C\cup\{4\})
 \le \left(1+\frac{z_4}{Z}\right)R(C)
 \le \left(1+\frac{z_4}{z_5}\right)R(C).                  \tag{2}
\]

Deleting atom 4 from its former cell does not increase that cell's
risk: the binary mass entropy is increasing in both of its label
masses. Therefore each recoded layer has risk at most
\((1+z_4/z_5)\) times its original risk. This is a simultaneous change
of one actual chain, not a splice of independent optimizers.

Here is an explicit exact chain, so no empty-cell convention is needed.
Put \(P'_3=12\mid3\mid456\), and put

\[
 P'_2=
 \begin{cases}
 12\mid3456,&P_2=12\mid3456,\\
 123\mid456,&P_2=1234\mid56.
 \end{cases}
\]

The first coarse layer is unchanged. For the second coarse layer,
the receiving cell is the old cell \(56\), so (2) still applies.
Choose \(Q'_4\) according to the original \(Q_4\):

| Original \(Q_4\) | Recoded exact \(Q'_4\) |
|---|---|
| \(1\mid2\mid34\mid56\) | \(1\mid2\mid3\mid456\) |
| \(12\mid3\mid4\mid56\) | \(12\mid3\mid45\mid6\) |
| \(12\mid34\mid5\mid6\) | \(12\mid3\mid45\mid6\) |

In the middle row the simultaneous recoding first gives
\(12\mid3\mid456\); splitting \(456\) into \(45\mid6\) only decreases
risk. The exact five-cell partition is

\[
 S^{45}_5=1\mid2\mid3\mid45\mid6.
\]

Every row gives the single nested chain
\(S^{45}_5\prec Q'_4\prec P'_3\prec P'_2\). Its four actual risk
ratios, with \(u=z_4/z_5\), satisfy

\[
 \frac{R(P'_2)}{U_2}\le t(1+u),\qquad
 \frac{R(P'_3)}{U_3}\le t(1+u),\qquad
 \frac{R(Q'_4)}{U_4}\le2t(1+u),\qquad
 \frac{R(S^{45}_5)}{U_5}=\frac{\rho_{45}}{U_5}.            \tag{3}
\]

For \(P_2=12\mid3456\), the first bound improves to \(t\).
All denominators in (3) are the given source's actual \(U_k\).

In particular, if \(r\ge16\),

\[
 \rho_{45}\le \frac r2 B_0,
 \qquad \frac{z_4}{z_5}\le\frac r2-1,
\]

the four ratios in (3) are at most

\[
 rt/2,\qquad rt/2,\qquad rt,\qquad rt/2.                \tag{4}
\]

Consequently full-chain failure \(\tau_{2345}>rt\), in this branch,
forces the missing middle minority ratio

\[
\boxed{\quad \frac{z_4}{z_5}>\frac r2-1.\quad}           \tag{5}
\]

The proof applies to both allowed coarse parents. In particular, pair
45 need not lie inside the original coarse parent for the construction
to work.

## 2. Completion of the minority cascade

Assume now \(\tau_{2345}>rt\), \(r\ge16\), and set

\[
 k=r/2-2\ge6.
\]

The seed's accepted matching-pair insertion construction forces
\(\rho_{34},\rho_{56}>(r-2)B_0>rB_0/2\). Since

\[
 R(ij)=\rho_{ij}-H_0+H_i+H_j,
 \qquad H_0\le U_5\le B_0,
\]

we have

\[
 R(34),R(56)>(k+1)B_0.
\]

The accepted same-half minority-ratio inequality, applied in reflected
order, gives

\[
 z_3>kz_4,\qquad z_5>kz_6.                              \tag{6}
\]

There are two cases for the middle pair, with the same conclusion:

* If \(\rho_{45}>rB_0/2\), its pair-risk inequality gives \(z_4>kz_5\).
* If \(\rho_{45}\le rB_0/2\), (5) gives the stronger
  \(z_4>(k+1)z_5\).

Thus in every case

\[
\boxed{\quad z_3>kz_4,\qquad z_4>kz_5,\qquad z_5>kz_6.\quad} \tag{7}
\]

This is the bridge beyond the seed: full failure enforces (7) even
when pair 45 has risk below the seed's expensive-edge threshold.

## 3. A mixed risk/mass anchor, without an expensive 45 hypothesis

Let \(G=3456\), \(Z=z_3+z_4+z_5+z_6\), and \(S=56\). Put

\[
 a=\frac{Z}{z_5+z_6},\qquad c_0=2\log2>1.
\]

From (7), \(z_3>k^2z_5\) and \(z_4>k^2z_6\), hence

\[
 a>1+k^2.                                               \tag{8}
\]

For clarity, the mass-entropy comparison needed here is recorded
explicitly. If a group with total mass \(M\) and zero mass \(Z\)
contains a subgroup of total mass \(M_S\) and zero mass \(z_S\), and
\(a=Z/z_S\ge1\), then

\[
 R(G)\ge aR(S)-Z(1+\log a).                             \tag{9}
\]

Indeed \(R(G)\ge Z\log(M/Z)\), whereas
\(R(S)\le z_S[\log(M_S/z_S)+1]\); using \(M\ge M_S\) proves (9).
For the present same-half atoms,

\[
 c_0 Z\le H_G\le H_0\le B_0.
\]

Since \(1+\log a\le a\), (9) implies

\[
 \frac{R(G)}{B_0}
 \ge a\left(\frac{R(56)}{B_0}-\frac1{c_0}\right)
 >(1+k^2)\left(k+1-\frac1{c_0}\right)
 >k^3.                                                 \tag{10}
\]

Only pair 56 supplies an expensive risk in this anchor; the other
two steps are minority-mass inequalities. In particular (10) is valid
in the cheap-45 branch, where the three-expensive-edges hypothesis
would be false.

## 4. Logarithmic depletion from the actual 23 chain

Here the seed's logarithmic argument is checked against the certificate
used above. Let \(C_R\) be the cell containing atom 3 in the original
chosen \(Q_4\). It is either \(3\) or \(34\). Its zero mass \(Z_R\)
satisfies, by (7),

\[
 z_3\le Z_R\le z_3+z_4\le2z_3,
 \qquad Z\le2z_3\le2Z_R.                               \tag{11}
\]

Put \(A=m_2(1-x_2)\), \(B=m_3x_3\). Simultaneously relabel atom 2 to
atom 3 on the original actual 2/3/4 chain. Every changed receiver is
to the right of atom 2 and contains \(C_R\); layers at which 2 and 3
were already together remain unchanged. The same entropy calculation
as (2) bounds the three risk ratios by

\[
 t(1+A/Z_R),\quad t(1+A/Z_R),\quad2t(1+A/Z_R).
\]

The finest exact partition retains pair 23 and has risk
\(\rho_{23}\le B_0\). The recoding has an exact chain completion:
its three-cell layer is \(1\mid234\mid56\); if its four-cell layer
has only three cells, split \(234\) into \(23\mid4\). Therefore
full-chain failure forces

\[
 A/Z_R>r/2-1\ge r/4.                                   \tag{12}
\]

The assumption \(x_3\ge1/2\) gives \(B\ge z_3\ge Z_R/2\).
Write \(F(a,b)=(a+b)h(b/(a+b))\), which is increasing in both
coordinates. The zero and one masses of pair 23 are respectively at
least \(A\) and \(B\), so

\[
 B_0\ge\rho_{23}\ge R(23)\ge F(A,B)
 \ge F(rZ_R/4,Z_R/2)
 \ge \frac{Z_R}{2}\log(1+r/2).
\]

Together with (11), this yields the required specified-side depletion

\[
\boxed{\quad \frac{Z}{B_0}\le
               \frac4{\log(1+r/2)}.\quad}               \tag{13}
\]

No assertion that “one of two sides is depleted” is substituted for
the right-side estimate (13).

## 5. Finite obstruction and scope

Apply the accepted original-mass entropy amplification bound to
the four original atoms in \(G\):

\[
 \frac{R(G)}{B_0}
 \le\frac{H_G}{B_0}+(L+1)\frac{Z}{B_0}
 \le1+\frac{4(L+1)}{\log(1+r/2)}.
\]

Equations (10) and (13) imply, for every \(r\ge16\) such that
\(\tau_{2345}>rt\),

\[
\boxed{\quad
 L+1>\frac{[(r/2-2)^3-1]\log(1+r/2)}4
       \ge\frac{r^3\log r}{2048}.
\quad}                                                 \tag{14}
\]

The final constant has slack: \(k\ge r/4\), \(k^3-1\ge k^3/2\),
and \(\log(1+r/2)\ge(\log r)/2\) already suffice. Equation (14)
holds for both possible values of \(\rho_{45}\), so the seed's
remaining branch is closed.

Monotone inversion of \(r^3\log r\), with the bounded \(r<16\) range
absorbed into the constant and \(t=2T\), gives a universal \(C\) such
that this specified subclass satisfies

\[
 \frac{\tau_{2345}}{T}
 \le C\left(1+\frac{L}{\log(e+L)}\right)^{1/3}.
\]

Every constructive step above provides a single exact 2/3/4/5 chain,
which is in particular admissible for the unrestricted at-most
problem. Allowing noncontiguous outputs does not weaken this upper
bound. The proof does not claim that arbitrary sources have the
assumed interval matching certificate, cheap middle refinement, or
cross-half fine pair. It is not an upper bound for the full global
class without those hypotheses.

New content relative to the seed is (1)–(5), which replace the missing
middle risk by a forced minority ratio, and the mixed anchor (8)–(10),
which does not require three expensive adjacent pairs. Zero numerical
experiments, no old-family retuning, and no claim of a sharp constant.
