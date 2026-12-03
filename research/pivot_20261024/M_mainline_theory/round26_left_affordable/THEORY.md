# M26: a cubic-root bound for every affordable left matching middle

## 1. The result uses only the four original certificates

There are six indivisible original states of masses
\(m_i\ge\gamma>0\), \(\sum_i m_i=1\), with ordered binary
posteriors \(0\le x_1\le\cdots\le x_6\le1\). All logarithms
are natural. For a nonempty original-state union \(E\), put
\[
 R(E)=M_Eh(x_E),\quad H_i=m_ih(x_i),\quad H_0=\sum_iH_i,
 \quad J(A,B)=R(A\cup B)-R(A)-R(B).
\]
Every partition risk is the sum of its cell risks. The \(U_k\)
are the same source's true deterministic at-most \(k\)-cell
TOTAL-risk minima, including all noncontiguous partitions.
Let \(\tau\) minimize the largest ratio \(R(P_k)/U_k\) over
one whole nested at-most 2/3/4/5 chain, and retain the same-source
adjacent benchmark \(T=\max(\tau_{23},\tau_{34},\tau_{45})\).

For a pair \(e\), write \(d_e=R(e)-\sum_{i\in e}H_i\),
\(\rho_e=H_0+d_e\), and let \(S_e\) be its exact five-cell
partition. Put
\[
 v=U_5>0,\quad \ell=1+\log(1/\gamma),\quad c_0=2\log2,
 \quad p=U_2/v,\quad u=U_3/v,\quad\lambda=U_4/v.
\]
Thus \(p\ge u\ge\lambda\ge1\) and \(H_0\le v\).

**Theorem.** Fix any actual common threshold \(s\ge2\).
Assume exactly the four certificates
\[
\begin{gathered}
 P_2=12|3456,\quad R(P_2)\le sU_2,\qquad
 P_3=12|34|56,\quad R(P_3)\le sU_3,\\
 \rho_{23}\le sv,\qquad
 C_4(P_3)=H_0+\min(d_{12}+d_{34},d_{12}+d_{56},d_{34}+d_{56})
       \le2sU_4.
\end{gathered}
\tag{1}
\]
Then
\[
 \boxed{\tau\le64s\ell^{1/3}.}
\tag{2}
\]
In particular, at the target \(s=2T\),
\[
 \boxed{\tau/T\le128[1+\log(1/\gamma)]^{1/3}.}
\tag{3}
\]
There is no midpoint condition. No independent \(S_3,S_4\)
input is required by this stronger general-threshold theorem.
The constant is a convenient finite constant, not an optimization.

The new proof uses the affordability certificate itself to make
all three original matching pairs expensive under full-chain
failure. A split on the raw tail risk then either forces a cubic
coarse risk directly or makes a new fourth layer affordable at
the tested threshold. No enumeration of independent fourth
witnesses is needed for (2).

## 2. Accepted inputs and their actual call conditions

Write \(Y_E=\sum_{i\in E}m_ix_i\) and
\(Z_E=\sum_{i\in E}m_i(1-x_i)\). We use the following
accepted interfaces, without rerunning their old proofs:

1. M20's ordered three-aggregate entropy product:
   \(R(AB)R(BC)\le[R(A)+R(B)+R(C)]R(ABC)\).
2. M21's directional bound for ordered original-state unions:
   \(J(A,B)\le\ell\min(Z_A,Y_B)\), and its true-flat bound
   \(p\le1+\ell/c_0\).
3. For homogeneous entropy
   \(F(a,b)=(a+b)\log(a+b)-a\log a-b\log b\),
   monotonicity gives
   \(sv\ge\rho_{23}\ge R(23)\ge F(Z_2,Y_3)
      \ge c_0\min(Z_2,Y_3)\).
4. M22's internal-pair full-chain implication: at common
   threshold \(b\ge2\), with the actual left \(P_2,P_3\)
   and some internal pair \(e\subset3456\) satisfying
   \(\rho_e\le bU_4\), failure \(\tau>Rb\), \(R\ge16\),
   forces \(p>(R-2)^2\). This is a bound on \(p\) only.
5. M8's global full-chain statement gives
   \(\tau\le(1+\sqrt\ell)/\log2\le4\sqrt\ell\).
   Its accepted finite-partition continuity extension covers
   endpoints and ties when \(v>0\), with original masses fixed.
6. The finite tail entropy calculation of M23 is used in
   Section 7 only after supplying its actual risk hypotheses.
   We spell out the calculation to show its parameter and
   zero-label scope; we do not invoke the whole M23 theorem.

Define throughout
\[
 B=R(123),\quad D=R(456),\quad G=R(3456),\quad W=R(56).
\]
The actual parent and matching third layer give
\[
 D\le G\le sU_2,\qquad R(34),W\le sU_3,
 \qquad R(12)+H_3\le sU_3.
\tag{4}
\]
No right-parent budget is assumed.

## 3. Consequences of strict whole-chain failure

Fix \(r\ge64\), let \(a=r/4\ge16\), and assume
\(\tau>rs\). We prove the finite obstruction
\[
                         \ell>r^3/256.
\tag{5}
\]
Choose one affordable matching fourth refinement \(Q_4\) from
(1). For any \(e\in\{12,34,56\}\), a matching fourth
refinement retaining \(e\) has risk at most
\(R(Q_4)+d_e\le2sU_4+d_e\). Inserting this fourth layer
between the unchanged \(P_3\) and \(S_e\) is a complete
chain with the unchanged \(P_2\). If
\(\rho_e\le(r-2)sv\), its four prices are at most
\[
             s,\quad s,\quad2s+(r-2)sv/U_4\le rs,
             \quad(r-2)s.
\]
Therefore, simultaneously,
\[
 \rho_{12},\rho_{34},\rho_{56}>(r-2)sv.
\tag{6}
\]
If \(i,j\) are the two pairs retained by \(Q_4\), then
\(\rho_i+\rho_j=R(Q_4)+H_0\le2sU_4+v\). Hence
\[
 \lambda>r-2-\frac1{2s}>\frac{3r}{4}.
\tag{7}
\]
Also every matching \(Q_4\) contains 34 or 56. Thus an
internal pair has \(\rho_e\le2sU_4\). Apply the accepted
M22 implication with common threshold \(b=2s\) and
failure parameter \(R=r/2\). Its actual parent budgets
are satisfied by (1), and \(R\ge32\). This gives
\[
                 p>(r/2-2)^2\ge r^2/16.
\tag{8}
\]
This factor-two call leaves the original \(T\) unchanged.
It is not a quadratic bound on \(u\) or \(\lambda\).

The TOTAL baseline correction in (6) is retained:
\[
 R(34)>[(r-2)s-1]v>asv,\qquad u>a,
\tag{9}
\]
where the last implication uses \(R(34)\le sU_3\).

If \(s>r/4\), the global M8 bound and strict failure give
\[
 \ell>r^2s^2/16>r^4/256\ge r^3/4>r^3/256.
\tag{10}
\]
Thus it remains to assume \(s\le r/4\).

## 4. Large raw tail risk already forces a cubic coarse risk

Suppose \(W>asU_4\). The exact-four competitor
\(1|23|45|6\) is admissible for the true unrestricted
\(U_4\), so
\[
 U_4\le\rho_{23}+d_{45}\le sv+d_{45},\qquad
 R(45)\ge d_{45}\ge(\lambda-s)v>rv/2.
\tag{11}
\]
The last inequality uses (7) and \(s\le r/4\).
The ordered product on original atoms456 gives
\[
 R(45)W\le(H_4+H_5+H_6)D\le vD.
\]
Both factors on the left have lower bounds. Consequently
\[
 D>\frac r2\,as\lambda v>
       \frac{3r^3}{32}\,sv,\qquad
 p>3r^3/32.
\tag{12}
\]
Together with \(p\le1+\ell/c_0\), this proves (5).
The split uses raw \(W\); it never infers a large gap
\(d_{56}\) from a large raw cell risk.

## 5. Small raw tail risk supplies a tested fourth layer

For the rest assume \(W\le asU_4\). Define the exact
fourth layer
\[
 Q_4^*=1|23|4|56.
\]
Its TOTAL risk obeys
\[
 R(Q_4^*)=\rho_{23}+d_{56}\le sv+W
                         \le(a+1)sU_4<rsU_4.
\tag{13}
\]
This is a budget at the tested threshold, not a new
\(sU_4\) certificate. The fine refinement \(S_{23}\)
has price at most \(s\).

## 6. Left-half case: the new chain forces the correct U3 scale

Suppose \(x_4\le1/2\), including equality. Test the one
complete chain
\[
 123|456\longrightarrow123|4|56\longrightarrow Q_4^*
                  \longrightarrow S_{23}.
\tag{14}
\]
If \(B\le asU_3\), its second risk is at most
\(B+D\le(a+1)sU_2\). Its third risk is at most
\[
 B+H_4+W\le B+R(P_3)\le(a+1)sU_3.
\]
Together with (13), all four prices are at most
\(((a+1)s,(a+1)s,(a+1)s,s)\), which contradicts
\(\tau>rs\). Thus
\[
 B>asU_3,\qquad
 \ell Y_3\ge J(12,3)>(a-1)sU_3.
\tag{15}
\]
In particular \(Y_3>0\). Monotonicity of \(h(x)/x\)
on positive arguments and ordered means imply
\[
 R(34)\le(1+Y_4/Y_3)H_3\le(1+Y_4/Y_3)v.
\]
Since \(x_4\le1/2\), the binary entropy chord gives
\(c_0Y_4\le H_4\le v\). Combining with (9) yields
\[
                    Y_3<\frac{v}{c_0(as-1)}.
\tag{16}
\]
Equations (9), (15), and (16) therefore give
\[
 \ell>c_0(a-1)s(as-1)u
       >c_0a^3s^2/4\ge c_0r^3/64>r^3/256.
\tag{17}
\]
Here \(a-1\ge a/2\), \(as-1\ge as/2\), and
\(u>a\). This proves (5) on the entire left-half case.

## 7. Right-half tail: either a coarse obstruction or tail amplification

Now suppose \(x_4>1/2\). First assume \(D\le asU_3\).
Test
\[
 123|456\longrightarrow1|23|456\longrightarrow Q_4^*
                 \longrightarrow S_{23}.
\tag{18}
\]
The third risk is at most \(\rho_{23}+D\le(a+1)sU_3\).
If also \(B\le asU_2\), the second risk is at most
\(B+D\le(a+1)sU_2\), using \(D\le sU_2\).
The remaining prices are paid by (13) and cheap23. Hence full
failure forces \(B>asU_2\), and then
\[
                 \ell Y_3>(a-1)sU_2.
\tag{19}
\]
Use also the different complete chain
\[
 1|23456\longrightarrow1|23|456\longrightarrow Q_4^*
                \longrightarrow S_{23}.
\tag{20}
\]
Its last three prices are already at most \((a+1)s\).
Thus its coarse layer must exceed \(rsU_2\). Relative
to the actual left parent its risk increase is
\(J(2,3456)-d_{12}\le\ell Z_2\), giving
\[
                    \ell Z_2>(r-1)sU_2.
\tag{21}
\]
The cheap23 bound and (19)--(21) imply
\[
 \ell>c_0(a-1)p>c_0r^3/128>r^3/256,
\tag{22}
\]
using (8) and \(a-1\ge r/8\).

It remains that \(D>asU_3\). All actual hypotheses of
the accepted M23 finite tail estimate now hold with its
parameter \(q=a\) (and \(r_{\rm tail}=a+1\ge17\)):
\[
 x_4>1/2,\quad H_0\le v,\quad D>asU_3,\quad
 R(34)>asv,\quad R(34),W\le sU_3,\quad G\le sU_2.
\tag{23}
\]
For clarity, here is the actual calculation at those inputs.
Let \(z_i=m_i(1-x_i)\), \(z=Z_{456}\), and
\(A=Z_{3456}/z\). The condition \(D>0\) and ordering
force \(z_4>0\). If \(Z_{56}>0\), entropy per zero-label
mass gives
\[
 D\le(1+z_4/Z_{56})W,\qquad D>aW,
\]
so \(z_4>(a-1)Z_{56}\). If \(Z_{56}=0\), simply
\(z=z_4\). In both cases \(0<z\le2z_4\). Also
\[
 R(34)\le(1+z_3/z_4)H_4\le(1+z_3/z_4)v,
\]
so \(z_3>(as-1)z_4\) and \(A>as/2\).

Only the true right-half tail456 receives the minority
bound \(c_0z\le H_4+H_5+H_6\le v\). Since
\(Y_4\ge z_4\),
\[
 R(34)\ge F(z_3,Y_4)\ge F(z_3,z_4)
                 \ge z_4\log(1+z_3/z_4).
\]
Thus
\[
 z\log A\le2R(34)\le2sU_3,\qquad
 z(1+\log A)\le v/c_0+2sU_3<asU_3/2<D/2.
\tag{24}
\]
The accepted tail anchor therefore gives
\[
 G\ge A\{D-z(1+\log A)\}
          >\frac{a^2s^2U_3}{4},\qquad
 p>\frac{a^2su}{4}>\frac{a^3s}{4}\ge\frac{r^3}{128}.
\tag{25}
\]
Finally,
\[
 \ell\ge c_0(p-1)>c_0(r^3/128-1)>r^3/256,
\tag{26}
\]
as \(r\ge64\). No bound on \(Z_3\) or \(Z_{3456}\)
by intrinsic entropy has been used. No actual \(sU_4\)
witness is invented when calling this finite estimate.

## 8. Conclusion, endpoints, and scope

The large-\(s\) case, the large-\(W\) case, and both
posterior halves in the small-\(W\) case exhaust every
source satisfying (1). They prove (5) for all \(r\ge64\).
Taking \(r=64\ell^{1/3}\), which is allowed since
\(\ell\ge1\), strict failure would imply
\(\ell>1024\ell\). This proves (2) and (3).

All newly constructed outputs are exact nested partitions
of the six original states, hence valid competitors for the
unrestricted noncontiguous at-most objective. Ties in the
affordable matching minimum allow any minimizing \(Q_4\);
every such \(Q_4\) retains an internal pair. Entropy bounds
are continuous at endpoints. The left-case division by \(Y_3\)
is preceded by (15); the right-case zero-label denominators
are checked before use. Positive \(v\) keeps all four
normalizing denominators positive.

The proof does not assume exact flat optimality of any actual
witness, split an original atom, promote an original mass floor
to a parent entropy bound, or hide a source-dependent multiplier
in an accepted theorem call. It does not need an independent
\(S_3,S_4\), so the three matching fourth shapes have never
been discarded by a costly-branch exclusion.

[matching_shapes.md](matching_shapes.md) records the parallel
tail derivation and its initial shape-based route.
[affordable_amplification.md](affordable_amplification.md)
records the left-half chain calculation and its endpoint check.
[nonmatching_transfer.md](nonmatching_transfer.md) preserves
the separate new pair12/pair45 repair and the bounded transfers
using explicitly budgeted independent witnesses. That auxiliary
coverage is not needed for the four-certificate theorem above.

This completes the M26 affordable class upper-bound question.
It does not assert matching lower-family membership or a Theta
result for this class, and it does not perform the separately
reserved whole-left-class integration. General G6 and the old
full mathematical and actual neural quality/scale/total-cost
obligations remain outside this result. Scientific numerical
executions, training runs, and parameter scans are all zero.
