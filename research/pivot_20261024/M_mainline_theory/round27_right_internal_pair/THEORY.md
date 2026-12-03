# M27: a cubic-root upper bound for the right parent with cheap12

## 1. Original model and main theorem

There are six indivisible original states with masses
\(m_i\ge\gamma>0\), \(\sum_i m_i=1\), and ordered binary
posteriors \(0\le x_1\le\cdots\le x_6\le1\). All logarithms
are natural. For a nonempty original-state union \(E\), let
\[
 R(E)=M_Eh(x_E),\quad H_i=m_ih(x_i),\quad H_0=\sum_iH_i,
 \quad J(A,B)=R(A\cup B)-R(A)-R(B).
\]
Partition risks sum these cell risks. Every \(U_k\) is the
same source's true deterministic at-most \(k\)-cell TOTAL-risk
minimum, including noncontiguous partitions. The full-chain
quantity \(\tau\) minimizes \(\max_{k=2,3,4,5}R(P_k)/U_k\)
over one whole nested at-most 2/3/4/5 chain.
Keep the original adjacent benchmark
\(T=\max(\tau_{23},\tau_{34},\tau_{45})\) and \(t=2T\).

Write
\[
 v=U_5>0,\quad\ell=1+\log(1/\gamma),\quad c_0=2\log2,
 \quad p=U_2/v,\quad u=U_3/v,\quad\lambda=U_4/v.
\]
Thus \(p\ge u\ge\lambda\ge1\), \(H_0\le v\).
For an original-state union \(E\), define
\(d_E=R(E)-\sum_{i\in E}H_i\), \(\rho_E=H_0+d_E\).
For a pair \(e\), \(S_e\) is its exact five-cell partition.

**Main theorem.** Assume the actual target certificates
\[
 P_2=1234|56,\quad R(P_2)\le tU_2,\qquad
 P_3=12|34|56,\quad R(P_3)\le tU_3,\qquad
 \rho_{12}\le tv.
\tag{1}
\]
There is no midpoint condition and no restriction on matching
fourth affordability or the independent adjacent witnesses.
Then
\[
                 \boxed{\tau/T\le64\ell^{1/3}.}
\tag{2}
\]
This is an upper bound only; no matching lower-family membership
or Theta assertion for this class is proved here.

The new scientific step is a common-threshold theorem for two
actual configurations. The finite shape reduction to those
configurations is checked separately in Section 7. At general
\(s\ge2\), their third/fourth budgets are explicit additional
assumptions; they are not inferred from arbitrary \(s\).

## 2. Fixed configurations and accepted analytic interfaces

Fix a common actual threshold \(s\ge2\), and assume
\[
 R(P_2)\le sU_2,\qquad R(P_3)\le sU_3,\qquad
 \rho_{12}\le sv.
\tag{3}
\]
Let the actual fourth layer be
\[
 E=12|3|45|6,\qquad R(E)\le sU_4,
\tag{4}
\]
and let its actual third ancestor be either
\[
 A=123|45|6,\quad R(A)\le sU_3,
 \qquad\text{or}\qquad
 B=12|345|6,\quad R(B)\le sU_3.
\tag{5}
\]
We prove, without any costly premise,
\[
                         \boxed{\tau\le16s\ell^{1/3}.}
\tag{6}
\]

The only entropy interfaces used in this new proof are the
accepted M20 ordered three-aggregate product
\[
 R(AB)R(BC)\le[R(A)+R(B)+R(C)]R(ABC),
\tag{7}
\]
the M21 ordered directional increment
\[
 J(A,B)\le\ell\min(Z_A,Y_B),\qquad x_A\le x_B,
\tag{8}
\]
and monotonicity of homogeneous entropy
\[
 F(a,b)=(a+b)\log(a+b)-a\log a-b\log b
                  \ge c_0\min(a,b).
\tag{9}
\]
Here \(Y_C=\sum_{i\in C}m_ix_i\) and
\(Z_C=\sum_{i\in C}m_i(1-x_i)\).
These accepted interfaces permit endpoint and tied posteriors.
All their arguments below are unions of original states.

## 3. A new complete chain supplies the missing R123 lower bound

Fix \(r\ge16\), put \(q=r-1\), and assume strict
whole-chain failure \(\tau>rs\).
The two complete matching chains
\[
\begin{split}
 P_2&\longrightarrow P_3\longrightarrow12|34|5|6
                         \longrightarrow S_{12},\\
 P_2&\longrightarrow P_3\longrightarrow12|3|4|56
                         \longrightarrow S_{12}
\end{split}
\tag{10}
\]
have second-, third-, and fifth-level prices at most \(s\).
Their fourth risks are \(\rho_{12}+d_{34}\) and
\(\rho_{12}+d_{56}\). Failure can only occur at that
fourth level, so
\[
                     d_{34},d_{56}>qsU_4.
\tag{11}
\]
The subtraction is legitimate because
\(\rho_{12}\le sv\le sU_4\). In particular
\(R(34)>qsU_4\).

Now use the different exact complete chain
\[
 P_2\longrightarrow123|4|56\longrightarrow123|4|5|6
                     \longrightarrow S_{12}.
\tag{12}
\]
Its fourth risk is \(\rho_{123}\), and its third risk
is exactly \(\rho_{123}+d_{56}\).
If \(\rho_{123}\le qsU_4\), the four prices in (12)
are at most
\[
 s,\qquad qsU_4/U_3+d_{56}/U_3\le rs,
 \qquad qs,\qquad s,
\]
where the actual matching third certificate supplies
\(d_{56}\le R(P_3)\le sU_3\). This contradicts failure.
Therefore
\[
 \rho_{123}>qsU_4,\qquad
 R(123)\ge\rho_{123}-v>(r-2)sU_4.
\tag{13}
\]
This is a lower bound forced by an entire chain, not a
reversal of the upper budget in (5).

Apply (7) to the ordered aggregates 12,3,4 inside the
actual right parent. Its input entropy and merged risk obey
\[
 R(12)+H_3+H_4\le\rho_{12}\le sv,
 \qquad R(1234)\le R(P_2)\le sU_2.
\]
Consequently
\[
 R(123)R(34)\le s^2U_2v,
\qquad
 \boxed{p>q(r-2)\lambda^2.}
\tag{14}
\]
Both factors on the product's left now have proved lower
bounds. There is no use of \(R(3456)\le sU_2\).
The new obstruction (13)--(14) holds already under (3),
without using either independent witness in (4)--(5).

## 4. Third layer A: a coarse obstruction paid at U4

Suppose the actual third witness is \(A=123|45|6\).
Both \(C_3=123|456\) and \(C_5=12345|6\) are
coarse ancestors of \(A,E,S_{12}\). Each produces one
complete chain; its three finer prices are at most \(s\).
Thus each coarse risk exceeds \(rsU_2\).

Their exact excesses over the actual right parent are
\[
\begin{split}
 R(C_3)-R(P_2)&=J(4,56)-J(123,4)\le\ell Z_4,\\
 R(C_5)-R(P_2)&=J(1234,5)-d_{56}\le\ell Y_5.
\end{split}
\tag{15}
\]
It follows that
\[
                    \ell Z_4,\ \ell Y_5>qsU_2.
\tag{16}
\]
The actual fourth witness pays
\[
 sU_4\ge R(E)\ge R(45)\ge F(Z_4,Y_5)
                              \ge c_0\min(Z_4,Y_5).
\]
Combining with (16) gives the correctly normalized obstruction
\[
                      \ell>c_0q\,p/\lambda.
\tag{17}
\]
Together with (14),
\[
 \ell>c_0q^2(r-2)\lambda>r^3/8.
\tag{18}
\]
We used \(q\ge r/2\), \(r-2\ge r/2\),
\(\lambda\ge1\), and \(c_0>1\).

## 5. Third layer B: the original coarse obstruction is at U3

Now suppose the actual third witness is \(B=12|345|6\).
Both \(C_2=12|3456\) and \(C_5=12345|6\) coarsen
\(B,E,S_{12}\). Their complete chains have finer
prices at most \(s\), so both coarse risks exceed
\(rsU_2\). Their exact comparisons are
\[
\begin{split}
 R(C_2)-R(P_2)&=J(34,56)-J(12,34)\le\ell Z_{34},\\
 R(C_5)-R(P_2)&=J(1234,5)-d_{56}\le\ell Y_5.
\end{split}
\tag{19}
\]
Thus \(\ell Z_{34},\ell Y_5>qsU_2\). Here the
actual third cell, not the fourth cell, pays the relevant
entropy:
\[
 sU_3\ge R(345)\ge F(Z_{34},Y_5)
                         \ge c_0\min(Z_{34},Y_5).
\]
The conclusion at this point is only
\[
                        \ell>c_0q\,p/u.
\tag{20}
\]
It cannot be substituted for (17). The following new split
supplies the appropriate amplification in each case.

## 6. Changing the third layer only when its test budget is paid

First suppose \(R(123)>qsU_3\). By (11),
\(R(34)>qsU_4\). The same right-parent product in (14)
therefore gives the stronger scale-sensitive lower bound
\[
                         p>q^2u\lambda.
\tag{21}
\]
Combining (20) and (21),
\[
                       \ell>c_0q^3\lambda>r^3/8.
\tag{22}
\]

Otherwise \(R(123)\le qsU_3\). Construct the new
third layer \(A'=123|45|6\). Its actual TOTAL risk is
\[
 R(A')=R(123)+R(45)+H_6
             \le qsU_3+R(E)\le qsU_3+sU_4\le rsU_3.
\tag{23}
\]
It is a tested \(rsU_3\) layer, not an actual \(sU_3\)
witness. The complete chain
\[
                C_3\longrightarrow A'\longrightarrow E
                         \longrightarrow S_{12}
\tag{24}
\]
has its three finer prices at most \((rs,s,s)\).
Strict whole-chain failure thus forces \(R(C_3)>rsU_2\).
The first identity in (15) yields \(\ell Z_4>qsU_2\).
The actual chain with \(C_5,B,E,S_{12}\), already
checked in Section 5, still gives \(\ell Y_5>qsU_2\).
Using the actual \(R(45)\le sU_4\) now proves (17),
and the universal product bound (14) proves (18).

The split on raw \(R(123)\) exhausts all possibilities.
No fixed-configuration theorem is called after a
source-dependent enlargement of its witness threshold.
The changed third layer is used directly inside one
complete failure test.

For both actual configurations, we have proved
\[
                  \tau>rs,\ r\ge16
                     \quad\Longrightarrow\quad\ell>r^3/8.
\tag{25}
\]
Taking \(r=16\ell^{1/3}\ge16\) would make strict failure
imply \(\ell>512\ell\). This establishes the fixed
configuration theorem (6).

## 7. Finite integration at the original target t=2T

At \(t=2T\), the accepted M9 adjacent simultaneous
interval reduction supplies exact interval witnesses
\(S_4\) refining \(S_3\), with risks at most
\(tU_4,tU_3\). They are independent of the actual
\(P_2,P_3\). We use their nesting only where explicitly
checked below.

The original M9 statement is presented for distinct interior
posteriors. Its use here at endpoints and ties follows by a
finite-partition continuity argument. Keep all original masses
fixed and perturb the ordered posteriors to strictly ordered
interior values. Since \(v>0\), the finitely many partition
risks, their positive flat denominators, and the finitely
optimized adjacent prices are continuous near the original
source; in particular \(U_k\) and \(T\) converge. There are
only finitely many exact interval pairs \(S_3,S_4\), so choose
a subsequence on which the pair supplied by M9 is constant.
Its limit remains nested and satisfies \(R(S_k)\le2TU_k\).
The current special \(P_2,P_3\) and cheap12 certificates need
not hold on the perturbing sources: M9 is used there only to
obtain this global independent witness pair.

Let
\[
 C_4(P_3)=H_0+\min(d_{12}+d_{34},d_{12}+d_{56},d_{34}+d_{56}).
\]
If \(C_4(P_3)\le2tU_4\), a matching fourth refinement
retaining12 has risk at most \(C_4(P_3)+d_{12}\le3tU_4\).
The unchanged \(P_2,P_3\), that fourth layer, and
\(S_{12}\) form a complete chain with price at most \(3t\).

Otherwise \(C_4(P_3)>2tU_4\). The matching candidates
retaining12 show
\[
 d_{34},d_{56}>2tU_4-\rho_{12}\ge tU_4.
\tag{26}
\]
An actual fourth cell containing34 or56 would make the
TOTAL partition risk at least \(\rho_{34}\) or
\(\rho_{56}\), contradicting its \(tU_4\) budget.
An exact interval four-cell partition of six original states
has one triple or two pairs. Excluding a cell containing34
or56 leaves exactly
\[
 123|4|5|6,\qquad E=12|3|45|6,
 \qquad F=1|23|45|6.
\tag{27}
\]
This exclusion uses the actual risk (26), not an old cheap23
shape list.

For \(S_4=123|4|5|6\), use
\[
 P_2\longrightarrow123|4|56\longrightarrow S_4
                        \longrightarrow S_{12}.
\]
Its third risk is at most
\(R(S_4)+d_{56}\le tU_4+tU_3\le2tU_3\), and
the other prices are at most \(t\). This gives \(\tau\le2t\).

For \(S_4=E\), its three interval third ancestors are
\(123|45|6\), \(12|345|6\), and \(12|3|456\).
The first two are the new theorem (6) at \(s=t\).
For the third, use the complete chain
\[
 123|456\longrightarrow12|3|456\longrightarrow E
                       \longrightarrow S_{12}.
\]
The coarse risk is at most \(2tU_2\), since
\(R(123)\le R(1234)\le tU_2\) and
\(R(456)\le R(S_3)\le tU_3\). The other three
prices are at most \(t\), giving \(\tau\le2t\).

For \(S_4=F\), move original atom2 from23 to1, producing
\(E\). The exact fourth-risk increment is
\(d_{12}-d_{23}\le d_{12}\le tv\), so \(R(E)\le2tU_4\).
Its possible actual third ancestors and chosen new thirds are
\[
\begin{array}{c|c}
\text{actual third of F}&\text{new third of E}\\ \hline
123|45|6&123|45|6\\
1|2345|6&12|345|6\\
1|23|456&12|3|456.
\end{array}
\tag{28}
\]
The first is unchanged. The second increases risk by at most
\(d_{12}\): removing2 saves at least \(H_2\), and adding
it to1 costs \(H_2+d_{12}\). The third has exact change
\(d_{12}-d_{23}\). Hence every new third is paid by
\(2tU_3\), and each is refined by \(E\).
All original certificates also fit the common threshold
\(s=2t\). Apply the fixed theorem (6), or the direct
third case, at that threshold. No costly premise is needed
after this factor-two transfer.

Every case now has
\[
                    \tau\le32t\ell^{1/3}=64T\ell^{1/3},
\]
which proves (2) while leaving the original \(T\) unchanged.

## 8. Endpoint validity, supplementary work, and nonclaims

All displayed chains are exact, nested, and composed of nonempty
unions of the six original states. They are therefore admissible
for the original unrestricted noncontiguous at-most objective.
No source atom is split. Every use of the mass floor is inside
the accepted directional bound on original unions; it is not
promoted to a parent entropy budget.

The main proof divides only by positive \(s,v,U_k\) and
ratios built from them. It never divides by a label mass or a
posterior. If a required label coordinate vanishes, the relevant
strict coarse-failure inequality is impossible. Accepted entropy
products, directional estimates and monotonicity extend directly
to tied and endpoint posteriors. Equality in a test budget or
the split \(R(123)=qsU_3\) is included in the affordable test
side; strict failure remains at \(\tau>rs\).

The parallel derivations are retained in
[left_third.md](left_third.md) and
[middle_third.md](middle_third.md). The latter also records a
separate internal-cheap-pair product upper bound; it is not needed
by the shorter main proof. The bounded integration and its scope
are recorded in [global_route.md](global_route.md).

This closes the specified right-parent/cheap12 class upper-bound
question. It does not identify a matching lower family, assert
Theta for this class, resolve cheap34 or nonmatching-P3 cases,
or close general G6. The old full mathematical and actual neural
quality/scale/total-cost obligations are unchanged. No external
originality or practical training advantage is certified.
Scientific numerical executions, training and parameter scans
are all zero. No automatic next task is initiated.
