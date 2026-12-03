# M19 crossing configuration 1: coarse-parent rigidity closes the bound

Independent analytic proof for the actual configuration
\[
 P_2=12\mid3456,\quad P_3=12\mid34\mid56,\quad
 S_3=1\mid23\mid456,\quad S_4=1\mid23\mid45\mid6.
\]
Only the current round is written. The current dispatch reports the
controls passed. Numerical usage is zero.

The argument permits a general uniform witness threshold \(s\ge2\):
\[
 R(P_k)\le sU_k,\quad R(S_k)\le sU_k,\quad
 \rho_{23}\le sU_5,\quad x_2\le1/2\le x_3.
                                                               \tag{1}
\]
The original M19 application has \(s=t=2T\). We prove
\[
\boxed{\tau_{2345}\le16s(1+L)^{1/3}.}                     \tag{2}
\]
Thus this crossing configuration satisfies
\(\tau_{2345}/T\le32(1+L)^{1/3}\).

The new ingredient is that failure of low-price ancestor chains forces
the original two-cell partition to be an actual flat optimum. It is
not assumed flat in (1). This removes the loss of \(s\) when a
right-side entropy anchor is converted into a true \(U_2\) bound.

## 1. Domain and notation

Let \(v=U_5\), \(\lambda=U_4/v\), \(\ell=L+1\), and
\[
 H_i=m_i h(x_i),\quad H_0=\sum_iH_i,\quad
 d_{ij}=R(ij)-H_i-H_j,\quad \rho_{ij}=H_0+d_{ij}.
\]
Set \(z_i=m_i(1-x_i)\) for \(3\le i\le6\), and use \(Z_E\) for the
sum of these zero masses over a right-side group \(E\).
Write
\[
 D=R(456),\qquad G=R(3456),\qquad c_0=2\log2>1.
\]
The finite cheap-pair hypothesis forces \(v>0\): the positive original
masses and the cross-half assumptions imply
\[
 R(23)\ge F(m_2(1-x_2),m_3x_3)>0.
\]
Hence all denominator minima are positive and \(\lambda\ge1\).
No strict-posterior or distinct-posterior assumption is added.

For right-half atoms,
\[
 c_0Z_E\le\sum_{i\in E}H_i\le H_0\le v.                  \tag{3}
\]
We use the mass-entropy comparison
\[
 R(G_0)\ge aR(E)-Z_{G_0}(1+\log a),
 \qquad a=Z_{G_0}/Z_E\ge1,
                                                               \tag{4}
\]
when \(E\subseteq G_0\). It follows from
\(R(G_0)\ge Z_{G_0}\log(M_{G_0}/Z_{G_0})\),
\(R(E)\le Z_E[\log(M_E/Z_E)+1]\), and \(M_{G_0}\ge M_E\).
For a right-half group, (3) and \(1+\log a\le a\) yield
\[
 R(G_0)/v\ge a\bigl(R(E)/v-1/c_0\bigr).                  \tag{5}
\]
Zero minority masses are treated before dividing below.

## 2. The strong actual-ancestor entropy obstruction

Assume \(r\ge16\), \(\tau_{2345}>rs\), and put \(q=r-1\).
The partitions \(123\mid456\) and \(1\mid23456\) both genuinely
coarsen the current \(S_3\). Either may be followed by the actual
\(S_3,S_4,S_{23}\), each at price at most \(s\). Their coarse risks
must therefore exceed \(rsU_2\).

For an original atom \(j\) and a disjoint group \(E\), the component
entropy bound is
\[
 J(E,j)\le m_j[\log(1/m_j)+1]\le m_j\ell.
                                                               \tag{6}
\]
Relative to the original parent, the two risk increases are
\[
\begin{aligned}
 R(123)+D-R(P_2)&=J(12,3)-J(456,3)\le m_3\ell,\\
 H_1+R(23456)-R(P_2)&=J(3456,2)-d_{12}\le m_2\ell.
\end{aligned}
\]
Since \(R(P_2)\le sU_2\),
\[
 \min(m_2,m_3)\ell>qsU_2.
\]
Let \(A=m_2(1-x_2)\), \(B=m_3x_3\). The cheap crossed pair gives
\[
 sv\ge\rho_{23}\ge F(A,B)
 \ge2(\log2)\min(A,B)\ge(\log2)\min(m_2,m_3).
\]
Therefore
\[
\boxed{\ell>(\log2)q\,U_2/v.}                            \tag{7}
\]
This is the valid strong coarse interface: changing the four-cell
layer from M16 to the present \(S_4\) does not alter either ancestor
chain. There is no concatenation of incompatible three-cell layers.

## 3. New coarse-parent rigidity under complete-chain failure

Under the weaker condition \(\tau_{2345}>2s\),
\[
\boxed{U_2=R(12\mid3456).}                               \tag{8}
\]
To see this, choose an interval flat two-cell optimizer, using the
accepted scalar flat intervalization fact. This does not constrain
arbitrary output hierarchies to intervals.

If a one-cell optimizer suffices, it is itself an at-most-two ancestor
of \(S_3\), giving a complete chain of price at most \(s\).
An optimal interval cut after atom 1 or atom 3 likewise coarsens
\(S_3\), and gives price at most \(s\).

For a flat cut after atom 4 or atom 5, use instead the ancestor
\(123\mid456\). Its left-cell risk obeys
\[
 R(123)\le R(\text{left flat cell})\le U_2,
\]
and its right-cell risk obeys
\[
 D\le R(S_3)\le sU_3\le sU_2.
\]
The resulting complete chain has four ratios at most
\[
 s+1,\qquad s,\qquad s,\qquad s,
\]
and therefore price at most \(2s\).
All these alternatives contradict the assumed failure. The remaining
interval flat cut is after atom 2, proving (8).

Only the equality (8) is needed. No uniqueness among all noncontiguous
flat optimizers is claimed. At the failure threshold \(r\ge16\),
this rigidity applies automatically.

## 4. The first actual repair and the branch split

Use the actual exact chain
\[
 P_2,\qquad 12\mid3\mid456,\qquad12\mid3\mid45\mid6,
\]
with finest pair 12 or 45. Its third- and fourth-layer risk changes
from \(S_3,S_4\) are both \(d_{12}-d_{23}\).
Since \(d_{12}\le R(P_3)\le sU_3\), its four ratios are bounded by
\[
 s,\qquad2s,\qquad s+d_{12}/U_4,\qquad
 \min(\rho_{12},\rho_{45})/v.
                                                               \tag{9}
\]
Complete-chain failure implies at least one of
\[
 \text{M: }d_{12}>qsU_4,\qquad
 \text{F: }\rho_{12}>rsv\ \text{and}\ \rho_{45}>rsv.
                                                               \tag{10}
\]
The alternatives may overlap.

If M holds and \(\lambda\ge r\), then
\[
 U_2/v\ge U_3/v>d_{12}/(sv)>q\lambda\ge qr.
\]
Equation (7) already yields \(\ell>r^3/128\).
The remaining middle part has \(\lambda<r\).

## 5. Small \(\lambda\): a new triple repair plus exact coarse risk

When \(\lambda<r\), the actual \(S_4\) gives
\(\rho_{45}\le sU_4=\lambda sv<rsv\).
Thus M necessarily holds, and
\[
 U_3>qU_4.                                               \tag{11}
\]
Consider another exact complete chain:
\[
 S^{45}_5=1\mid2\mid3\mid45\mid6
 \prec1\mid2\mid345\mid6
 \prec12\mid345\mid6
 \prec P_2.
                                                               \tag{12}
\]
If \(\rho_{345}\le rsU_4\), its third-layer risk satisfies
\[
\begin{aligned}
 R(12\mid345\mid6)
 &=R(12)+R(345)+H_6\\
 &\le R(P_3)+\rho_{345}\\
 &\le sU_3+rsU_4
 <(1+r/q)sU_3<3sU_3\le rsU_3.
\end{aligned}
\]
The other three ratios are at most \(s,rs,\lambda s\), so (12)
would meet all four test budgets. Consequently
\[
 \rho_{345}>rsU_4.                                      \tag{13}
\]

For now assume \(s\le r/4\). The actual \(S_3\), used as a flat
three-cell candidate, gives
\[
 U_3\le R(S_3)=H_1+R(23)+D\le sv+D.
\]
Together with (11),
\[
 D>(q\lambda-s)v\ge(q\lambda/2)v>2v.                     \tag{14}
\]

Let \(Z_{45}=z_4+z_5\). It is positive: otherwise ordering forces
\(x_4=x_5=x_6=1\), so \(D=0\), contradicting (14).
Adding atom 3 to cell 45 increases the zero fraction, so with
\(\alpha=1+z_3/Z_{45}\),
\[
 R(345)\le\alpha R(45).
\]
Crucially, this is promoted to a TOTAL-risk comparison before using
the threshold:
\[
\begin{aligned}
 \rho_{345}
 &=H_1+H_2+R(345)+H_6\\
 &\le\alpha[H_1+H_2+R(45)+H_6]\\
 &\le\alpha R(S_4)\le\alpha sU_4.
\end{aligned}
\]
Here \(R(23)\ge H_2+H_3\). Equation (13) therefore gives the exact
ratio
\[
 z_3>qZ_{45}.                                           \tag{15}
\]
Subtracting baselines first would lose a term; the TOTAL comparison
above is what preserves \(q=r-1\).

If \(z_6\ge Z_{45}\), then \(z_6>0\) and
\[
 D\le(1+Z_{45}/z_6)H_6\le2v,
\]
contradicting (14). Thus \(z_6<Z_{45}\), including \(z_6=0\),
and \(Z_{456}<2Z_{45}\). For the subgroup 456 inside group 3456,
\[
 a=Z_{3456}/Z_{456}>q/2.
\]
Equations (5) and (14), with \(q\lambda\ge15\), imply
\[
 G/v>a(D/v-1/c_0)>q^2\lambda/8.
\]
Now use the new rigidity (8), not merely the old witness inequality:
\[
\boxed{U_2/v=R(P_2)/v\ge G/v>q^2\lambda/8.}              \tag{16}
\]
There is no division by \(s\) at this step. Applying (7),
\[
 \ell>(\log2)q^3\lambda/8>r^3/128.                       \tag{17}
\]

## 6. Expensive fine choices

Alternative F in (10) implies \(\lambda>r\), because
\(\rho_{45}\le R(S_4)\le sU_4\).
If \(U_3/U_4>r\), then \(U_2/v\ge U_3/v>r\lambda>r^2\),
and (7) gives the cubic obstruction directly.

Otherwise \(U_3/U_4\le r\). Use the exact old matching chain with
four-cell layer \(12\mid34\mid5\mid6\) and finest pair 34.
This four-cell layer refines \(P_3\), so its ratio is at most
\[
 R(P_3)/U_4\le sU_3/U_4\le rs.
\]
The two coarser ratios are at most \(s\). Hence full failure forces
\[
 \rho_{34}>rsv.
\]
Together with F,
\[
 R(34)>(rs-1)v,\qquad R(45)>(rs-1)v.                    \tag{18}
\]

Here \(z_4>0\), since \(z_4=0\) would force \(x_4=x_5=1\) and
\(R(45)=0\). Monotonicity of \(h(q)/q\) gives
\[
 R(34)\le(1+z_3/z_4)H_4,
 \qquad z_3>(rs-2)z_4.
\]
If \(z_5>0\), the corresponding bound for \(R(45)\) gives
\(z_4>(rs-2)z_5\). If \(z_5=0\), the ensuing bound holds directly.
In either case \(Z_{45}\le2z_4\). Thus
\[
 a=Z_{345}/Z_{45}>rs/4.
\]
Apply (5) with subgroup 45 in group 345. Since \(rs\ge32\),
\[
 R(345)/v>a(R(45)/v-1/c_0)>r^2s^2/8.
\]
Monotonicity under adding atom 6 and the actual parent budget imply
\[
 U_2/v\ge G/(sv)\ge R(345)/(sv)>r^2s/8\ge r^2/4.
\]
Equation (7) again gives \(\ell>r^3/128\).
The current \(S_3\) was never used to pay for \(R(2345)\) or
\(R(345)\); the passage is through the actual old parent.

## 7. Large thresholds and finite inversion

The preceding small-\(\lambda\) argument assumed \(s\le r/4\).
For the complementary range use only the accepted M8 bound
\[
 \tau_{2345}\le4\sqrt{\ell}.
\]
If \(s>r/4\) and \(\tau_{2345}>rs\), then
\[
 \ell>r^4/256\ge r^3/16\qquad(r\ge16).
\]
The M8 bound extends from distinct interior posteriors to the
present \(v>0\) domain by continuity of the finitely many partition
risks and positive denominator minima, keeping original masses fixed.
No old proof is rerun.

We have therefore proved, for every \(r\ge16\),
\[
 \tau_{2345}>rs\quad\Longrightarrow\quad\ell>r^3/128.
\]
Choose \(r=16\ell^{1/3}\). Failure would imply
\(\ell>32\ell\), which is impossible. This proves (2).

The theorem is for this actual crossing configuration, with arbitrary
noncontiguous at-most outputs permitted. It supplies a genuine
interface for the full M19 covering argument; it does not by itself
assert that all remaining witness shapes are covered. No numerical
experiments or old-family modifications were performed.
