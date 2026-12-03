# M28: cheap34 closes at the actual adjacent benchmark

## 1. Main result and the distinction between two statements

Keep six indivisible original states of masses
\(m_i\ge\gamma>0\), \(\sum_i m_i=1\), and ordered binary
posteriors \(0\le x_1\le\cdots\le x_6\le1\). Entropy
uses natural logarithms. Write
\[
 R(D)=M_Dh(x_D),\quad H_i=m_ih(x_i),\quad H_0=\sum_iH_i,
 \quad d_D=R(D)-\sum_{i\in D}H_i,\quad \rho_D=H_0+d_D.
\]
For a pair \(e\), \(S_e\) is its exact five-cell partition.
Every \(U_k\) is the same source's true deterministic at-most
\(k\)-cell TOTAL-risk minimum, including noncontiguous cells.
Let \(v=U_5>0\), \(\ell=1+\log(1/\gamma)\),
\(c_0=2\log2\), and \(p=U_2/v,u=U_3/v,\lambda=U_4/v\).
Thus \(p\ge u\ge\lambda\ge1\), \(H_0\le v\).

The quantity \(\tau\) optimizes one full nested at-most
2/3/4/5 chain with ratios \(R(P_k)/U_k\). Retain the original
same-source adjacent benchmark
\(T=\max(\tau_{23},\tau_{34},\tau_{45})\) and \(t=2T\).

**Target theorem.** Under the actual certificates
\[
 P_2=12|3456,\quad R(P_2)\le tU_2,\qquad
 P_3=12|34|56,\quad R(P_3)\le tU_3,\qquad
 \rho_{34}\le tv,
\tag{1}
\]
there is no midpoint or additional shape/affordability condition,
and
\[
                \boxed{\tau/T\le128\ell^{1/3}.}
\tag{2}
\]
The accurately reflected right-parent/cheap34 class has the
same upper bound. No lower-family membership or Theta statement
for either cheap34 class is asserted.

The new main argument selects the actual low-price **4/5 edge**
guaranteed by \(T\). Its five-cell pair either supplies a new
actual cheap23/cheap45 certificate or forces a compatible
triple234/triple345 fourth layer. It never appends cheap34 to
the incompatible crossing fourth layer \(1|23|45|6\).

Separately, this round proves two new general-common-threshold
results, where actual third/fourth budgets are explicitly assumed:
the left third \(123|45|6\) has a fourth-root bound, and the
central third \(1|2345|6\) has a \(2/5\)-power bound. The
central cubic bound from those weaker general-\(s\) assumptions
alone is not proved. This does not leave the target (2) open:
its actual \(T\) supplies the additional independent 4/5 edge.

## 2. Inputs, provenance, and exact hypotheses

The accepted M9 Theorem 2 states, for each \(k=2,3,4\),
that an unrestricted adjacent optimum has a jointly interval,
exact-capacity witness of price at most \(2\tau_{k,k+1}\).
In particular, at the current \(t=2T\) there is a nested pair
\[
 Q_5\text{ refines }Q_4,\qquad
 R(Q_4)\le tU_4,\quad R(Q_5)\le tv,
\tag{3}
\]
with both partitions exact and interval. No relationship with
the original \(P_2,P_3\) is inferred.

The original distinct-interior presentation extends to ties
and endpoints by the accepted M27 finite-partition argument:
keep the six masses fixed, perturb posteriors to strictly ordered
interior values, and use \(v>0\) to keep the finitely many
normalized partition objectives continuous. All \(U_k\) and
adjacent minima, hence \(T\), converge. From the finite set of
exact interval 4/5 pairs choose a constant subsequence; its limit
preserves (3) and nesting. The special certificates (1) need not
hold on the perturbing sources, since M9 supplies a global pair.

Two already accepted target theorems will be used only if (3)
actually provides their cheap-pair certificate:

- M26's coordinated whole-left corollary: actual left \(P_2\),
  matching \(P_3\), \(\rho_{23}\le tv\) and \(v>0\) imply
  \(\tau/T\le128\ell^{1/3}\), with no midpoint or
  affordability premise.
- M21, Section 1: actual right \(P_2=1234|56\), matching
  \(P_3\), \(\rho_{23}\le tv\) and \(v>0\) imply
  \(\tau/T\le32\ell^{1/3}\), again without those premises.

The coordinator's M28 seed, recorded in M27's
NEXT_CHEAP34_SEED.md and supplied QUESTION.md, establishes
the universal failure inequalities and the B theorem below.
They were already boundedly checked before this task. We retain
their source and exact scope rather than present them as a new
discovery. Their analytic inputs are M20's ordered product,
M21's directional bound and true-flat2 bound:
\[
\begin{gathered}
 R(AB)R(BC)\le[R(A)+R(B)+R(C)]R(ABC),\\
 J(A,B)\le\ell\min(Z_A,Y_B)\quad(x_A\le x_B),
 \qquad p\le1+\ell/c_0,\\
 F(a,b)=(a+b)\log(a+b)-a\log a-b\log b
                       \ge c_0\min(a,b).
\end{gathered}
\tag{4}
\]
Here \(Y_D=\sum_{i\in D}m_ix_i\) and
\(Z_D=\sum_{i\in D}m_i(1-x_i)\).

## 3. Supplied cheap34 seed, with its actual budgets retained

At any \(s\ge2\), assume the three certificates in (1)
with \(t\) replaced by \(s\). For \(r\ge16\), let
\(q=r-1\), and suppose \(\tau>rs\). The matching chains
ending at \(S_{34}\), with fourth layers
\(12|34|5|6\) and \(1|2|34|56\), force
\[
                        d_{12},d_{56}>qsU_4.
\tag{5}
\]
The different complete chain
\[
 P_2\to12|345|6\to1|2|345|6\to S_{34}
\tag{6}
\]
has third/fourth risks \(\rho_{345}+d_{12}\) and
\(\rho_{345}\). Since \(d_{12}\le sU_3\), failure
implies \(\rho_{345}>qsU_4\), hence
\[
 R(345)>(r-2)sU_4.
\]
The product for ordered aggregates34,5,6 has input at most
\(\rho_{34}\le sv\) and merged risk
\(R(3456)\le sU_2\). Consequently
\[
 R(345)R(56)\le s^2U_2v,\qquad
                    p>q(r-2)\lambda^2.
\tag{7}
\]
The outside intrinsic baseline was subtracted before using
raw \(R(345)\). No right-parent risk budget occurs.

The supplied B theorem requires only the additional actual
fourth budget
\[
 B_4=1|234|5|6,\qquad R(B_4)\le sU_4.
\]
Construct \(V_3=1|234|56\), whose risk is
\(R(B_4)+d_{56}\le2sU_3\). Each of
\(1234|56\) and \(1|23456\), followed by
\(V_3,B_4,S_{34}\), is a full chain. Their coarse failures
give \(\ell Y_{34},\ell Z_2>qsU_2\), by comparison
with the actual left parent. The actual \(R(234)\le sU_4\)
pays \(F(Z_2,Y_{34})\), so
\[
 \ell>c_0q p/\lambda
       >c_0q^2(r-2)\lambda>r^3/8.
\]
Thus the supplied theorem is
\[
                    R(B_4)\le sU_4
                    \quad\Longrightarrow\quad
                    \tau\le16s\ell^{1/3}.
\tag{8}
\]
It needs no actual independent third layer or costly premise.
For \(C_4^*=1|2|345|6\) of risk at most \(sU_4\),
the chain (6) directly has prices at most \((s,2s,s,s)\).

## 4. New target proof: select the actual bottom edge

Let
\[
 C_4(P_3)=H_0+\min(d_{12}+d_{34},d_{12}+d_{56},d_{34}+d_{56}).
\]
If \(C_4(P_3)\le2tU_4\), insert34 into a minimizing
matching fourth refinement if needed. The new risk is at most
\(C_4(P_3)+d_{34}\le3tU_4\). With the original
\(P_2,P_3\) and \(S_{34}\), this gives \(\tau\le3t\).

Otherwise \(C_4(P_3)>2tU_4\). The two matching candidates
retaining34 imply
\[
 d_{12},d_{56}>2tU_4-\rho_{34}\ge tU_4.
\tag{9}
\]
Any partition with12 or56 in a cell has TOTAL risk at least
\(\rho_{12}\) or \(\rho_{56}\), respectively, by
refinement monotonicity. Both exceed \(tU_4\ge tv\).

Now select (3), rather than a separate low 3/4 pair. An exact
interval five-cell partition retains exactly one adjacent
original pair. By (9), that pair in \(Q_5\) cannot be12 or56.
The remaining three possibilities are exhaustive:

**Fine pair23.** The actual bottom witness gives
\(\rho_{23}=R(Q_5)\le tv\). Together with the unchanged
original \(P_2,P_3\), this is exactly the accepted whole-left
cheap23 class. Its theorem yields the bound (2). This is a new
actual certificate obtained from the source's bottom edge, not
a substitution of34 by23 at a tested price.

**Fine pair45.** Now \(\rho_{45}\le tv\). Define the exact
reflection
\[
                m'_i=m_{7-i},\qquad x'_i=1-x_{7-i}.
\tag{10}
\]
The ordered posteriors, original mass floor, all partition risks,
true \(U_k\), \(v,\tau\), and each adjacent price and \(T\)
are preserved by relabeling cells. The original left parent
becomes \(1234|56\), the matching third remains matching,
and original pair45 becomes new pair23. M21 therefore applies
at the same actual \(t=2T\), giving \(\tau/T\le32\ell^{1/3}\).

**Fine pair34.** Here \(Q_5=S_{34}\). Since \(Q_4\) is
an exact interval coarsening of this five-cell partition, it is
one of precisely
\[
 12|34|5|6,\qquad1|234|5|6,\qquad
 1|2|345|6,\qquad1|2|34|56.
\tag{11}
\]
The first and last contain12 or56 and contradict the actual
\(tU_4\) budget by (9). The remaining B and C shapes are
covered by (8) at \(s=t\), or by the direct chain (6).
Their prices are at most \(16t\ell^{1/3}\) and \(2t\).
The B construction manufactures its own third layer; neither
case requires a third layer from the selected 4/5 edge.

The largest normalized bound across these cases is 128,
proving (2). No independent layers are spliced. The proof
extracts a real certificate or a compatible fourth shape from
one actual bottom pair, then applies a theorem with precisely
those inputs. The benchmark \(T\) is never enlarged.

Applying (10) to a source with right parent and cheap34
preserves the central pair34 while turning the parent into the
left one. This proves the stated reflected cheap34 conclusion.

## 5. New auxiliary left-third result at a general threshold

Assume the three original common-\(s\) certificates and actual
\[
 A_3=123|45|6,\quad F_4=1|23|45|6,
 \qquad R(A_3)\le sU_3,\quad R(F_4)\le sU_4.
\]
The complete chain
\[
          123|456\to A_3\to F_4\to S_{23}
\tag{12}
\]
has coarse risk at most \(sU_3+sU_2\), because
\(R(123)\le R(A_3)\) and \(R(456)\le R(3456)\).
Its other prices are at most \(s,s,s\lambda\).
Therefore
\[
                         \tau/s\le\max\{2,\lambda\}.
\tag{13}
\]
Under \(\tau>rs\), \(r\ge16\), this forces \(\lambda>r\).
Combining (7) with the true-flat2 bound in (4) yields
\(\ell>c_0[q(r-2)r^2-1]>r^4/8\). Taking
\(r=16\ell^{1/4}\) gives the new auxiliary theorem
\[
                             \tau\le16s\ell^{1/4}.
\tag{14}
\]
The fifth layer in (12) has its actual price \(s\lambda\);
no fixed-\(s\) cheap23 certificate is assumed.

## 6. New auxiliary central theorem: exponent 2/5

At a general \(s\ge2\), assume instead actual nested
\[
 K_3=1|2345|6,\quad F_4=1|23|45|6,
 \qquad R(K_3)\le sU_3,\quad R(F_4)\le sU_4,
\tag{15}
\]
in addition to the three original certificates. We prove
\[
                             \tau\le16s\ell^{2/5}.
\tag{16}
\]
This proof does not assume a low 4/5 edge at threshold \(s\).

Again suppose \(\tau>rs\), \(r\ge16\), \(q=r-1\).
If \(\lambda\ge\sqrt r\), the supplied bound (7) and
true-flat2 give \(\ell>r^3/8\). Otherwise
\(\lambda<\sqrt r<r\), so \(\rho_{23}\le R(F_4)
\le sU_4<rsv\) is available at the test price only.

If \(R(123)\le qsU_3\), the chain (12), with its changed
third \(A'_3=123|45|6\), would be paid at \(rs\): its
coarse risk is at most \(qsU_3+sU_2\), its third risk
at most \(qsU_3+R(F_4)\le rsU_3\), and its fourth/fifth
prices are at most \(s,rs\). Therefore
\[
 R(123)>qsU_3,\qquad \ell Y_3>(r-2)sU_3.
\]
The actual chain \(1|23456\to K_3\to F_4\to S_{23}\)
also has all finer prices paid, giving \(\ell Z_2>qsU_2\).
The actual \(R(23)\le sU_4\) pays \(F(Z_2,Y_3)\), so
\[
                         \ell>c_0(r-2)u/\lambda.
\tag{17}
\]
Let \(\beta=R(234)/(sv)\). It is positive: the two strict
coordinate inequalities force \(Z_2,Y_3>0\).
The central ordered product on2,34,5 is now legitimate:
\[
 R(234)R(345)\le[H_2+R(34)+H_5]R(2345)
                         \le s^2U_3v.
\]
Using the supplied lower bound on \(R(345)\), this gives
\[
 u>(r-2)\lambda\beta,
 \qquad \ell>c_0(r-2)^2\beta.
\tag{18}
\]

If \(\rho_{234}>qsU_4\), then
\(\beta>(r-2)\lambda\), and (18) already gives
\(\ell>c_0(r-2)^3\lambda>r^3/8\).
Otherwise \(\rho_{234}\le qsU_4\). For each coarse
\(C_1=1|23456\) and \(C_4=1234|56\), test
\[
 C_j\to1|234|56\to1|234|5|6\to S_{34}.
\tag{19}
\]
The third risk is \(\rho_{234}+d_{56}\le qsU_4+sU_3
\le rsU_3\); the last two prices are at most \(qs,s\).
Thus both coarse layers must fail. Their increases over the
actual left parent are bounded by \(\ell Z_2\) and
\(\ell Y_{34}\), so \(\ell Z_2,\ell Y_{34}>qsU_2\).
The raw \(R(234)=s\beta v\) pays their joint entropy,
yielding
\[
 \ell>c_0q p/\beta>
                  \frac{c_0q^2(r-2)\lambda^2}{\beta}.
\tag{20}
\]
Multiplying (18) and (20) gives
\[
 \ell>c_0q(r-2)^{3/2}\lambda>r^{5/2}/8.
\tag{21}
\]
The other branches gave the stronger \(r^3/8\), so every
failure satisfies the last bound. With \(r=16\ell^{2/5}\),
strict failure would imply \(\ell>128\ell\), proving (16).
The two distinct scales \(u/\lambda\) and \(p/\beta\)
are retained throughout. They are not a cubic proof from (15)
alone. The target cubic conclusion instead uses Section 4.

## 7. Endpoint scope, retained work, and exact boundaries

All constructed cells are nonempty unions of the six original
states. All displayed output chains are exact and nested,
hence admissible for the unrestricted noncontiguous at-most
objective. The actual denominators remain the original positive
\(U_k\). Entropy products, directional bounds and monotonicity
permit endpoints and ties. The only new auxiliary division by
\(\beta\) is preceded by its forced positivity. The target
4/5 witness at endpoints is justified in Section 2.

The new target proof, left-third chain, and coverage accounting
are also recorded in [left_and_cover.md](left_and_cover.md).
The general-\(s\) central theorem and its remaining ratio gap
are in [central.md](central.md). Further conditional cubic
exits are preserved in [central_alternative.md](central_alternative.md).
These auxiliary limitations do not qualify the target theorem,
whose extra actual adjacent-edge input is explicit.

The M28 target class and its exact reflection are now bounded
above as in (2). No all-matching-class integration, nonmatching-P3
result, general G6 closure, matching lower bound or Theta claim
is included. The old full mathematical and actual neural quality,
scale and total-cost obligations remain. No external originality
or practical training benefit is certified. Scientific numerical
executions, training and parameter scans are all zero.
