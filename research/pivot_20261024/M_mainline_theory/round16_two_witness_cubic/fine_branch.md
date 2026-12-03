# M16: the expensive-fine branch forces a cubic mass floor

This note proves a new entropy obstruction for the branch
\[
\min\{\rho(12),\rho(56)\}>rtU_5
\]
under the actual two witnesses in QUESTION.md and a full-chain
failure \(\tau>rt\). It handles arbitrarily large
\(\lambda=U_4/U_5\), without charging 56 to \(tU_5\) or
rescaling the threshold \(t=2T\). The proof is analytic.

## 1. Statement and nondegenerate domain

Use exactly the M16 witnesses
\[
\begin{split}
&P_2=12\mid3456,\quad P_3=12\mid34\mid56,\quad
 R(P_k)\le tU_k\quad(k=2,3),\\
&S_3=1\mid23\mid456,\quad S_4=1\mid23\mid4\mid56,\quad
 R(S_k)\le tU_k\quad(k=3,4),\\
&\rho(23)\le tU_5,\qquad x_2\le1/2\le x_3.
\end{split}
\]
All original masses are positive and at least \(\gamma\);
\(L=\log(1/\gamma)\). Posteriors may be equal or endpoints.
Write
\[
h=U_5,\quad B_0=th,\quad \lambda=U_4/U_5,\quad c_0=2\log2.
\]

Work first on the nondegenerate domain \(h>0\), so every \(U_k>0\),
all normalized prices are defined, and \(t=2T\ge2\).
Let \(K\) denote an accepted absolute constant in the already proved
general estimate
\[
\tau\le K\sqrt{L+1}.                                        \tag{1}
\]
This is an earlier input, not re-proved here. If its earlier statement
uses strict interior distinct posteriors, it extends to the present
\(h>0\) domain by continuity: keep masses fixed and approximate
\(x_i\) by \((1-\varepsilon)x_i+\varepsilon i/7\).
There are finitely many partitions and deterministic full chains,
so all risks, flat minima, and minima of normalized prices converge
as the positive denominators converge.

**Fine-branch theorem.** For every \(r\ge16\), if
\[
\tau>rt,\qquad
\rho(12)>rB_0,\qquad \rho(56)>rB_0,                         \tag{2}
\]
then
\[
\boxed{L+1\ge c_{\mathrm f}r^3,\qquad
c_{\mathrm f}=\min\{1/128,\ 1/(4K^2)\}>0.}                 \tag{3}
\]
The constant is absolute because \(K\) is absolute. No upper bound
on \(\lambda\) is assumed.

If \(h=0\), positivity of original masses implies all original means
are pure endpoints: otherwise \(H_0>0\), contradicting \(U_5=0\).
All \(U_2,\ldots,U_5\) then vanish, and grouping atoms by their two
pure labels gives a zero-risk at-most full chain. Under a convention
assigning normalized value one to a zero-risk zero benchmark,
this case is trivial. Without such a convention, (3) is explicitly
a statement on the domain \(U_5>0\), rather than an assignment to
undefined ratios.

## 2. A strengthened coarse-failure interface

Set
\[
Y=Y_{12}=m_1x_1+m_2x_2,\quad
B=B_3=m_3x_3,\quad
A=A_2=m_2(1-x_2),\quad
Z_G=\sum_{i=3}^6m_i(1-x_i).
\]
The two mass inequalities supplied in QUESTION.md are
\[
B>(r-1)Y,\qquad A>(r-1)Z_G.                                \tag{4}
\]
In the branch (2), their denominators are positive.
If \(Y=0\), ordered nonnegative means force \(x_1=x_2=0\),
so \(R(12)=0\) and \(\rho(12)\le H_0\le h\), contrary to (2).
Likewise (2) implies \(R(56)>0\), so \(Z_G>0\).
The cross-half assumption also gives \(A,B>0\).

A further consequence of the actual alternative full chain is useful.
Choose its coarse layer \(123\mid456\) and leave \(S_3,S_4,S_{23}\)
unchanged. The last three ratios are at most \(t\), so full failure
implies
\[
R(123)+R(456)>rtU_2.
\]
The actual \(S_3\) budget gives
\(R(456)\le tU_3\le tU_2\). Therefore
\[
\boxed{R(123)>(r-1)tU_2\ge(r-1)R(456).}                    \tag{5}
\]
This is a comparison of two actual aggregate risks extracted from
one failed coarse replacement, not a hypothetical shared witness.

The cross-half pair retains its full two-label entropy budget:
\[
B_0\ge\rho(23)\ge R(23)\ge F(A,B).
\]
Monotonicity of \(F\) in both label masses gives
\[
F(A,B)\ge 2\log2\min(A,B),
\]
and hence
\[
\boxed{\min(A,B)\le B_0/c_0.}                              \tag{6}
\]

## 3. New risk-to-mass amplification lemma

Suppose the actual failures (4)--(5) hold and put
\[
Q=R(456)/B_0.
\]
For \(r\ge2\) and \(Q\ge1\),
\[
\boxed{L+1\ge (c_0/8)rQ\ge rQ/8.}                         \tag{7}
\]
This eliminates the two alternative receiving-label ratios using
one actual group-risk lower bound.

To prove it, the accepted minority-sensitive mass-floor inequality
may use either selected label, even if that label is not the
minority of the final merged group:
\[
R(D)\le H(D)+(L+1)\sum_{i\in D}m_iq_i,                     \tag{8}
\]
where all \(q_i\) are the chosen original one-label fractions or
all are the zero-label fractions. All group masses remain original
and their total is at most one.

If \(A\le B_0/c_0\), apply (8) with zero labels to 456 and use
(4):
\[
Q\le\frac1t+
\frac{L+1}{c_0(r-1)}.
\]
Since \(t\ge2\) and \(Q\ge1\), this gives
\[
L+1\ge c_0(r-1)(Q-1/t)\ge c_0rQ/4.
\]

If instead \(B\le B_0/c_0\), the one-label mass of 123 is
\[
Y+B<\frac r{r-1}B.
\]
Apply (8) to 123 and use (5):
\[
(r-1)Q<\frac1t+\frac{(L+1)r}{c_0(r-1)}.
\]
Consequently
\[
L+1>
\frac{c_0(r-1)}r\bigl((r-1)Q-1/t\bigr)
\ge c_0rQ/8.
\]
The last step uses \((r-1)/r\ge1/2\),
\((r-1)Q-1/t\ge(r-1)Q/2\), and \(r-1\ge r/2\).
At least one of these two cases holds by (6), proving (7).

## 4. Large \(U_4/U_5\) supplies the missing same-half edge

Assume for now
\[
t\le r/2.                                                  \tag{9}
\]
Since the actual \(S_4\) retains 56,
\[
rB_0<\rho(56)\le R(S_4)\le tU_4.
\]
Thus \(\lambda>r\); this large denominator ratio is a necessary
feature of the fine branch, not a term to hide in a constant.

The unrestricted flat-four minimization permits the particular
partition \(1\mid23\mid45\mid6\). Its risk is
\(\rho(23)+d_{45}\), giving
\[
U_4\le\rho(23)+d_{45}\le th+d_{45}.
\]
Therefore
\[
\boxed{d_{45}\ge(\lambda-t)h>(r-t)h\ge rh/2.}               \tag{10}
\]
This uses a legal comparison partition and the actual fine entropy
budget \(h=U_5\), rather than charging 45 to \(B_0\).

Put \(z_i=m_i(1-x_i)\) for \(i=4,5,6\). These three original
atoms lie in the same right half. The fine failure at 56 yields
\[
R(56)=\rho(56)-H_0+H_5+H_6>(rt-1)h.                        \tag{11}
\]
It also implies \(z_5>0\): if \(x_5=1\), ordering forces
\(x_6=1\), contradicting \(R(56)>0\).
The accepted reflected minority bound, with budget \(h\ge H_0\),
gives from (10)
\[
R(45)\le h(1+z_4/z_5),\qquad
z_4>(r/2-1)z_5\ge(r/4)z_5.                                \tag{12}
\]
If \(z_6>0\), the same inequality and (11) give
\(z_5>(rt-2)z_6\), so in particular \(z_5>z_6\).
If \(z_6=0\), the fraction below is directly one.
In either case
\[
\frac{z_5}{z_5+z_6}\ge\frac12.
\]

Let
\[
Z=z_4+z_5+z_6,\qquad a=Z/(z_5+z_6).
\]
Then (12) yields
\[
a>r/8.                                                     \tag{13}
\]
The entropy envelope anchored at pair 56 is
\[
R(456)\ge aR(56)-Z(1+\log a).
\]
It uses the actual pair and group masses, with \(a\ge1\).
Since \(c_0Z\le H_4+H_5+H_6\le H_0\le h\) and
\(1+\log a\le a\), (11)--(13) imply
\[
\begin{split}
\frac{R(456)}h
&\ge a\left(\frac{R(56)}h-\frac1{c_0}\right)\\
&>a(rt-1-1/c_0)
>\frac r8\cdot\frac{rt}{2}
=\frac{r^2t}{16}.
\end{split}
\]
Here \(c_0>1\) and \(rt\ge32\). Thus the required actual-risk
amplification is
\[
\boxed{Q=R(456)/B_0>r^2/16.}                               \tag{14}
\]
In particular \(Q>1\). Applying (7) proves
\[
\boxed{L+1>r^3/128\qquad(t\le r/2).}                       \tag{15}
\]

The role of the potentially large \(\lambda\) is explicit:
it forces \(d_{45}\) through the legal flat-four comparison (10).
No assumption \(\rho(56)\le tU_5\) or
\(\rho(45)\le tU_5\) has entered this argument.

## 5. Large \(t\) is covered by the accepted general bound

If \(t>r/2\), use only the accepted absolute bound (1) and
the actual full-price failure:
\[
K\sqrt{L+1}\ge\tau>rt>r^2/2.
\]
Therefore
\[
L+1>\frac{r^4}{4K^2}\ge\frac{r^3}{4K^2}.                  \tag{16}
\]
This is a read-only use of an earlier general upper theorem.
No old proof, parameter family, or numerical certificate is rerun.
Together (15) and (16) prove (3).

## 6. Scope of the new result

The new steps are the genuine group-risk comparison (5), its
risk-to-mass consequence (7), and the \(U_5\)-budget argument
(10)--(14) that converts large \(U_4/U_5\) into a quadratic
\(R(456)/(tU_5)\) obstruction. They resolve the expensive-fine
alternative in the first-chain failure dichotomy.

This note does not by itself resolve the other alternative
\(d_{12}>(r-1)tU_4\) when one of the two fine pairs is affordable.
It makes no general six-state cubic upper-bound claim. All chains
used to infer (4)--(5) are the actual complete chains from the
specified witnesses, with their original capacities and true
denominators. Numerical usage is zero.

