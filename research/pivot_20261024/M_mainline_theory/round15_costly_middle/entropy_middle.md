# M15: valid costly-middle exchanges before the counterexample pivot

This note preserves the positive-route results established before the
new counterexample candidate was proposed. The route has stopped.
These are conditional risk and entropy lemmas, not a proof of the
expanded M15 upper-bound target. All computations are analytic.

Use the original M15 model and notation, including
\[
B_0=tU_5,\quad B_4=tU_4,\quad \lambda=U_4/U_5,\quad
H_i=m_ih(x_i),\quad H_0=\sum_iH_i.
\]
For a set \(D\), let
\[
\rho(D)=H_0+R(D)-\sum_{i\in D}H_i
\]
be the TOTAL risk of merging only \(D\). This agrees with the
usual \(\rho(ij)\) for a pair. On the right half put
\(z_i=m_i(1-x_i)\), \(i=3,4,5,6\).

## 1. Boundary-pair forcing without a cheap matching fourth layer

Suppose the original coarse witness is \(P_2=12\mid3456\), while
the independent interval witness has the hard coarse-alignment form
\[
S_3=1\mid2\cdots j\mid(j+1)\cdots6,\qquad 3\le j\le5,
\]
and \(S_4\preceq S_3\), \(R(S_k)\le tU_k\).
Atom 1 is singleton in both \(S_3,S_4\). Give atom 2 the labels
of atom 1 at both those levels. The new nested layers now refine the
original \(P_2\): their first cell is 12, and all other cells lie in
3456. Empty cells, if any, are allowed before exactification.

At each altered level, removing 2 decreases risk by at least \(H_2\),
while adding it to singleton 1 increases risk by \(R(12)-H_1\).
The net increase is therefore at most \(d_{12}\). The fine
partition retaining only 12 refines the recoded fourth layer.
Compatible exactification gives one full chain with ratios at most
\[
t,\quad t+d_{12}/U_3,\quad t+d_{12}/U_4,\quad \rho(12)/U_5.
\]
The old matching witness bounds \(d_{12}\le tU_3\). If \(r\ge2\)
and \(\rho(12)\le(r-1)B_0\), these four ratios are at most
\[
t,\quad2t,\quad rt,\quad(r-1)t.
\]
Consequently, without any cheap-\(C_4(P_3)\) assumption,
\[
\boxed{\tau>rt\ \Longrightarrow\ \rho(12)>(r-1)B_0.}       \tag{1}
\]
For the reflected coarse-alignment residual with
\(P_2=1234\mid56\) and
\(S_3=1\cdots j\mid(j+1)\cdots5\mid6\), moving 5 to 6 gives
the corresponding \(\rho(56)>(r-1)B_0\).

## 2. Direct coarse failure gives logarithmic endpoint depletion

Continue with the left-parent residual of Section 1, and now suppose
the actual \(S_4\) keeps 23 together. The exact-five partition \(S_{23}\)
then refines it, with price at most \(t\). The candidate full chain
with coarse layer \(1\mid23456\), and the unchanged \(S_3,S_4,S_{23}\),
has its last three ratios at most \(t\). Hence \(\tau>rt\) forces
\[
H_1+R(23456)>rtU_2.                                        \tag{2}
\]
Let
\[
A=m_2(1-x_2),\qquad Z_G=z_3+z_4+z_5+z_6.
\]
Move atom 2 from the old coarse cell 12 into its old right cell 3456.
The zero-label fraction of 2 is at least that of every right-side atom.
Monotonicity of \(h(q)/q\) therefore gives
\[
H_1+R(23456)\le(1+A/Z_G)R(12\mid3456).
\]
Using the actual old coarse budget in (2) proves
\[
\boxed{A>(r-1)Z_G.}                                        \tag{3}
\]
This denominator is the entire old right parent, not a small fine
receiver.

The cheap cross-half pair has one-label mass at least
\(m_3x_3\ge z_3\), and zero-label mass at least \(A\).
Its full two-label entropy budget thus implies
\[
\begin{split}
B_0&\ge \rho(23)\ge R(23)
 \ge F((r-1)Z_G,z_3)\\
&\ge z_3\log\!\left(1+(r-1)Z_G/z_3\right)
 \ge z_3\log r.
\end{split}
\]
For \(r>1\),
\[
\boxed{z_3\le B_0/\log r.}                                 \tag{4}
\]
No minority cascade is assumed for (3)--(4). Equation (4) alone
does not bound \(Z_G\) by a constant multiple of \(z_3\).

## 3. A tail-dominance escape

Assume \(P_2=12\mid3456\), as above, and put \(Z_{45}=z_4+z_5\).
If \(z_6\ge Z_{45}\), adding the aggregate 45 to singleton 6
increases its zero fraction, so
\[
R(456)\le(1+Z_{45}/z_6)H_6.
\]
Therefore
\[
\rho(456)\le H_0-H_4-H_5+(Z_{45}/z_6)H_6\le2H_0.
\]
Use the single exact chain
\[
12\mid3456,\quad12\mid3\mid456,\quad1\mid2\mid3\mid456,
\quad1\mid2\mid3\mid4\mid56.
\]
Its ratios are at most \(t,t+2,2,2\): the third-layer risk is
\(\rho(456)+d_{12}\), and the fifth-layer risk is at most
\(\rho(456)\). Since \(t=2T\ge2\), this is a full-price \(2t\)
chain. Hence
\[
\boxed{\tau>rt,\ r\ge2\quad\Longrightarrow\quad z_6<Z_{45}.} \tag{5}
\]

## 4. A central-case triple escape supplies another minority link

Suppose, more specifically,
\[
S_4=1\mid23\mid45\mid6,\qquad
S_3=1\mid2345\mid6,\qquad P_2=12\mid3456,
\]
with the stated actual \(t\) budgets. Consider the alternative chain
\[
12\mid3456,\quad12\mid345\mid6,\quad1\mid2\mid345\mid6,
\quad S_{45}.
\]
Its third-layer risk is at most \(2tU_3\), because
\(R(12)+H_6\le R(P_3)\) and \(R(345)\le R(2345)\le R(S_3)\).
Its fourth and fifth risks are \(\rho(345)\) and \(\rho(45)\).
The actual \(S_4\) budget gives \(\rho(45)\le B_4=\lambda B_0\).

If \(r\ge2\), \(\lambda\le r\), and \(\rho(345)\le rB_4\),
all four ratios are at most \(rt\). Consequently, in this branch,
\[
\tau>rt\quad\Longrightarrow\quad \rho(345)>rB_4.             \tag{6}
\]
Since the zero fraction of 3 is at least that of aggregate 45,
\[
R(345)\le(1+z_3/Z_{45})R(45).
\]
Keeping the outside baseline rather than discarding it yields
\[
\rho(345)
\le \rho(45)-H_3+(z_3/Z_{45})R(45)
\le(1+z_3/Z_{45})\rho(45).
\]
Thus (6) and \(\rho(45)\le B_4\) give the additional necessary link
\[
\boxed{z_3>(r-1)(z_4+z_5).}                                \tag{7}
\]
Also \(S_3\) coarsens the single-triple partition defining
\(\rho(345)\). Therefore (6) implies \(tU_3>rtU_4\), or
\[
U_3>rU_4.                                                  \tag{8}
\]

For \(r\ge3\), combine (4), (5), and (7):
\[
Z_G<z_3+2Z_{45}
\le\left(1+\frac2{r-1}\right)z_3\le2z_3
\le\frac{2B_0}{\log r}.                                    \tag{9}
\]
This is a whole-right-side logarithmic depletion result in the
specified central case with \(\lambda\le r\), despite the absence
of an affordable matching 2/3/4 chain.

## 5. Precise limit of the paused route

The new interfaces are (1), the entire-parent receiver ratio (3),
the endpoint bound (4), the explicit \(2t\) escape (5), and the
central-case necessary conditions (7)--(9). Their successful
constructions are individual nested deterministic chains; allowed
noncontiguity and at-most intermediate capacities do not weaken
any conclusion.

The argument does not yet supply a cubic lower bound for
\(R(3456)/B_0\). In particular, (7) controls \(z_4+z_5\) jointly,
not the separate links \(z_4/z_5\) and \(z_5/z_6\), so the M14
four-atom product cannot be imported without additional evidence.
The branch \(\lambda>r\) also cannot treat 45 as affordable at price
\(rt\). No expanded-subclass upper theorem is asserted here.

The coordinator requested a pivot to a new fixed candidate after
these lemmas were obtained. That independent coarse verification
is recorded separately; this note preserves the valid positive-route
work without continuing the abandoned argument.
