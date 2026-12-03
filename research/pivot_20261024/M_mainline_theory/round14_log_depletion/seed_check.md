# M14: independent bounded check of the seed

The seed passes with its stated hypotheses and constant. This check
uses the accepted M12 minority, entropy-envelope, and simultaneous
recoding interfaces; it does not re-audit their older proofs. No
numerical work is used.

Fix the actual M14 source and write
\[
B_0=tU_5,\qquad c_0=2\log2,\qquad
k=r/2-2,\qquad \ell=r/2-1=k+1,\qquad r\ge16.
\]
Since \(U_5\ge H_0\) and \(t=2T\ge2\), \(B_0\ge H_0\).
The actual matching 2/3 witness and its best four-cell refinement
give one exact interval chain \(\Pi_4\preceq P_3\preceq P_2\) with
risks bounded respectively by \(2tU_4,tU_3,tU_2\).
No independent adjacent witnesses have been pasted together.

## 1. Matching-pair insertion

Suppose \(e\in\{12,34,56\}\) has
\(\rho(e)=H_0+d_e\le(r-2)B_0\). A four-cell refinement of \(P_3\)
retains two of its matching pairs. Starting from a cheapest such
refinement, retain \(e\), if necessary replacing one retained pair.
The fourth-level risk rises by at most \(d_e\). Keep \(P_2,P_3\)
and follow this new fourth layer by the exact-five partition \(S_e\).
The four normalized risks satisfy
\[
\frac{R(P_2)}{U_2}\le t,\quad
\frac{R(P_3)}{U_3}\le t,\quad
\frac{R(P_4')}{U_4}\le2t+\frac{d_e}{U_4}
 \le2t+(r-2)t=rt,\quad
\frac{R(S_e)}{U_5}\le(r-2)t.
\]
Here \(d_e\le\rho(e)\) and \(U_5\le U_4\). Therefore
\(\tau>rt\) forces
\[
\rho(12),\rho(34),\rho(56)>(r-2)B_0>rB_0/2.                 \tag{1}
\]

## 2. Actual right receiver and logarithmic depletion

Under the seed's additional \(\rho(45)>rB_0/2\), all three
right-side consecutive merged risks satisfy
\[
R(ij)=\rho(ij)-H_0+H_i+H_j>\ell B_0.
\]
The accepted minority inequality in reflected order gives
\[
R(ij)\le B_0(1+z_i/z_j),\qquad z_i=m_i(1-x_i),\quad i<j,
\]
for these right-half pairs. Consequently
\[
z_3>kz_4,\quad z_4>kz_5,\quad z_5>kz_6,\qquad
Z_G=z_3+z_4+z_5+z_6\le2z_3.                                \tag{2}
\]
The endpoint equality \(x_3=1/2\), if present, is allowed.

In the selected four-cell matching refinement, the cell containing 3
is either \(\{3\}\) or \(\{3,4\}\). Its zero-label mass \(Z_R\)
satisfies \(z_3\le Z_R\le z_3+z_4\le2z_3\).
Atoms 2 and 3 are in different four-cells. Put
\[
A=m_2(1-x_2),\qquad B=m_3x_3.
\]
The accepted simultaneous recoding \(2\to3\) gives coarse ratios at
most \(t(1+A/Z_R),t(1+A/Z_R),2t(1+A/Z_R)\), and fifth ratio
\(\rho(23)/U_5\le t\). Thus \(\tau>rt\) implies
\[
A/Z_R>\ell\ge r/4,\qquad B\ge z_3\ge Z_R/2.
\]
This certifies this particular receiver; it does not transfer a
depletion claim from an unspecified one of two sides.

The entropy
\[
F(a,b)=a\log(1+b/a)+b\log(1+a/b)
\]
is nondecreasing in both positive masses. The zero- and one-label
masses of cell 23 are at least \(A\) and \(B\), respectively. Hence
\[
B_0\ge\rho(23)\ge R(23)\ge F(A,B)
\ge F(rZ_R/4,Z_R/2)
\ge \frac{Z_R}{2}\log(1+r/2).
\]
Combining this with (2) and \(z_3\le Z_R\) proves
\[
\frac{Z_G}{B_0}\le\frac4{\log(1+r/2)}.                       \tag{3}
\]

## 3. Product, original-mass amplification, and constant

The accepted four-cell product at budget \(B_0\ge H_G\) gives
\[
R(G)/B_0\ge\tfrac12(\ell-1)^3=\tfrac12k^3.
\]
All four group members are original atoms of mass at least \(\gamma\),
and their total mass is at most one. The amplification bound therefore
uses the actual \(L=\log(1/\gamma)\):
\[
R(G)\le H_G+(L+1)Z_G.
\]
Consequently
\[
L+1\ge
\frac{[\frac12(r/2-2)^3-1]\log(1+r/2)}4.                    \tag{4}
\]
For \(r\ge16\),
\[
r/2-2\ge r/4,\quad
\tfrac12(r/4)^3-1\ge r^3/256,\quad
\log(1+r/2)\ge\tfrac12\log r.
\]
Thus (4) implies the seed's finite constant
\[
\boxed{L+1\ge r^3\log r/2048.}                              \tag{5}
\]

The actual original mass floor, all capacity and shared-chain
interfaces, the distinction between \(\rho(ij)\) and \(R(ij)\), and
the constant in (5) pass.

## 4. Scope

The seed alone correctly leaves \(\rho(45)\le rB_0/2\) open:
matching insertion does not force \(45\) itself to be expensive.
The new proof in entropy_bridge.md obtains the missing minority
link from a target-budget \(4\to5\) recoding. It does not pretend
that \(45\) is affordable at the smaller budget \(tU_5\).
