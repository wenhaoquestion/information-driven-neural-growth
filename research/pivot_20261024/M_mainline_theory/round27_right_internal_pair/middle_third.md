# M27: the actual middle third layer closes without a costly premise

This is an analytic branch, not the formal independent review.
QUESTION.md and protocol.md were read in full. Only this current
M27 note is written. Scientific numerical executions, runtime,
training and parameter scans are zero.

The final two-branch argument in Sections 3--5 was communicated
by root and independently checked here. An initially developed
internal-cheap-pair bridge is retained as a separate auxiliary
result in Section 7; it is not required by the shorter proof.

## 1. Exact assumptions and result

Keep the six original indivisible states, their positive mass floor,
ordered binary posteriors, natural-log Shannon TOTAL risk, and all
true unrestricted noncontiguous deterministic at-most minima.
Let
\[
 v=U_5>0,\quad \ell=1+\log(1/\gamma),\quad c_0=2\log2,
 \quad p=U_2/v,\quad u=U_3/v,\quad\lambda=U_4/v.
\]
Write \(H_i=m_ih(x_i)\), \(H_0=\sum_iH_i\le v\),
\(d_E=R(E)-\sum_{i\in E}H_i\), and
\(\rho_E=H_0+d_E\). For a pair \(e\), let \(S_e\)
be the exact five-cell partition retaining only that pair.

At an actual common threshold \(s\ge2\), assume
\[
\begin{gathered}
 P_2=1234|56,\quad R(P_2)\le sU_2,\qquad
 P_3=12|34|56,\quad R(P_3)\le sU_3,\\
 \rho_{12}\le sv,\\
 B_3=12|345|6,\quad R(B_3)\le sU_3,\qquad
 E_4=12|3|45|6,\quad R(E_4)\le sU_4.
\end{gathered}
\tag{1}
\]
Here \(E_4\) actually refines \(B_3\), but neither is
assumed compatible with the original \(P_2,P_3\).
No costly-matching condition or midpoint condition is imposed.

Then the fixed middle-third configuration satisfies
\[
                     \boxed{\tau\le16s\ell^{1/3}.}
\tag{2}
\]
This is a common-threshold theorem with explicitly budgeted
actual \(B_3,E_4\). The original adjacent benchmark \(T\)
is not redefined when applying it after a fixed-factor transfer.

## 2. Universal complete-chain failures at the true U4 scale

Let \(r\ge16\), \(q=r-1\), and suppose \(\tau>rs\).
The complete exact chains
\[
 P_2\to P_3\to12|34|5|6\to S_{12},\qquad
 P_2\to P_3\to12|3|4|56\to S_{12}
\tag{3}
\]
have their second, third and fifth prices at most \(s\).
Their fourth risks are exactly \(\rho_{12}+d_{34}\) and
\(\rho_{12}+d_{56}\). Thus
\[
 d_{34},d_{56}>rsU_4-\rho_{12}\ge qsU_4.
\tag{4}
\]
In particular \(R(34)>qsU_4\).

There is also the complete chain
\[
 P_2\to123|4|56\to123|4|5|6\to S_{12}.
\tag{5}
\]
Its fourth risk is \(\rho_{123}\), and its third risk
is exactly \(\rho_{123}+d_{56}\). The actual matching
third layer gives \(d_{56}\le sU_3\). If
\(\rho_{123}\le qsU_4\), the four prices in (5) are at most
\[
 s,\qquad q sU_4/U_3+s\le rs,\qquad qs,\qquad s.
\]
This contradicts whole-chain failure. Therefore
\[
 \rho_{123}>qsU_4,\qquad
 R(123)=\rho_{123}-(H_4+H_5+H_6)
       >qsU_4-v\ge(r-2)sU_4.
\tag{6}
\]
The TOTAL baseline correction is kept; \(\rho_{123}\)
is not identified with the raw risk \(R(123)\).

Apply the accepted ordered product to aggregates \(12,3,4\).
Its input entropy and merged risk obey
\[
 R(12)+H_3+H_4\le\rho_{12}\le sv,\qquad
 R(1234)\le sU_2.
\]
Consequently
\[
 R(123)R(34)\le s^2U_2v.
\tag{7}
\]
Combining the two actual lower bounds (4),(6) yields
\[
                      p>(r-2)q\lambda^2.
\tag{8}
\]
This is a coarse-ratio necessity and is never relabeled as
a quadratic lower bound on \(u\) or \(\lambda\).

## 3. The actual middle third pays a U3 group obstruction

The two coarse layers
\[
 C_2=12|3456,\qquad C_5=12345|6
\]
both coarsen the actual \(B_3\). Thus
\(C_j\to B_3\to E_4\to S_{12}\) is a complete
chain for each \(j=2,5\), with all finer prices at most
\(s\). Both coarse risks must exceed \(rsU_2\).

Compare each coarse risk to the actual right parent:
\[
\begin{split}
 R(C_2)-R(P_2)&=J(34,56)-J(12,34)\le\ell Z_{34},\\
 R(C_5)-R(P_2)&=J(1234,5)-d_{56}\le\ell Y_5.
\end{split}
\tag{9}
\]
Here \(Z_E=\sum_{i\in E}m_i(1-x_i)\),
\(Y_E=\sum_{i\in E}m_ix_i\), and the accepted
directional increment is applied only to ordered original unions.
It follows that
\[
 \ell Z_{34}>qsU_2,\qquad \ell Y_5>qsU_2.
\tag{10}
\]
The actual \(B_3\) pays
\[
 sU_3\ge R(345)\ge F(Z_{34},Y_5)
                   \ge c_0\min(Z_{34},Y_5).
\]
Hence
\[
                       \boxed{\ell>c_0q\,p/u.}
\tag{11}
\]
This denominator is \(U_3\), not \(U_4\) or \(U_5\).
No bound on the raw left parent \(R(3456)\) is borrowed.

## 4. Large R123 cancels the actual U3 denominator

Suppose first
\[
                         R(123)>qsU_3.
\tag{12}
\]
Use this actual lower bound and \(R(34)>qsU_4\) in (7).
The result is
\[
                         p>q^2u\lambda.
\tag{13}
\]
Substitute into the correctly normalized obstruction (11):
\[
 \ell>c_0q^3\lambda\ge c_0q^3>r^3/8.
\tag{14}
\]
This cancels the \(u\) factor exactly where the product
actually supplies it. No comparison of \(p\) with \(u\)
in the opposite direction is used.

## 5. Small R123 pays a changed third layer at the test threshold

Suppose instead \(R(123)\le qsU_3\). Define
\[
                         A'_3=123|45|6.
\]
This new third layer is not claimed to have price \(s\).
Its actual risk satisfies
\[
 R(A'_3)=R(123)+R(45)+H_6
        \le qsU_3+R(E_4)\le rsU_3.
\tag{15}
\]
Both of the following are complete exact nested chains:
\[
\begin{split}
 123|456&\to A'_3\to E_4\to S_{12},\\
 12345|6&\to A'_3\to E_4\to S_{12}.
\end{split}
\tag{16}
\]
Their third prices are at most \(rs\) and their fourth/fifth
prices at most \(s\). Whole-chain failure therefore forces
both coarse risks above \(rsU_2\). For \(C_3=123|456\),
the exact comparison is
\[
 R(C_3)-R(P_2)=J(4,56)-J(123,4)\le\ell Z_4.
\tag{17}
\]
For \(C_5\), use the second line of (9). Thus
\[
                    \ell Z_4,\ell Y_5>qsU_2.
\tag{18}
\]
The actual fourth witness now pays the smaller group entropy:
\[
 sU_4\ge R(45)\ge F(Z_4,Y_5)
                  \ge c_0\min(Z_4,Y_5).
\]
This proves the stronger, but separately justified, obstruction
\[
                       \boxed{\ell>c_0q\,p/\lambda.}
\tag{19}
\]
Combine (19) with (8):
\[
 \ell>c_0(r-2)q^2\lambda
        \ge c_0(r-2)q^2>r^3/8.
\tag{20}
\]
The changed third layer is used only inside a test at \(rs\).
It is not passed to a fixed-price theorem as if it cost \(sU_3\).

## 6. Finite theorem and endpoints

The two raw-risk alternatives (12) and its complement exhaust
the actual middle-third configuration. They prove
\[
 \tau>rs,\quad r\ge16
       \quad\Longrightarrow\quad\ell>r^3/8.
\tag{21}
\]
For the loose comparisons, \(q\ge r/2\),
\(r-2\ge r/2\), \(\lambda\ge1\), and \(c_0>1\)
suffice. Set \(r=16\ell^{1/3}\) to contradict (21),
proving (2).

Every output cell is a nonempty union of original states and
every tested output is a single exact 2/3/4/5 chain. All ratios
use the same original true \(U_k\), which are positive because
\(U_k\ge v>0\). The product, directional and homogeneous
entropy interfaces allow ties and endpoints. There is no division
by a label mass; any zero coordinate that appears in a strict
failure obstruction simply rules out that failure. No midpoint
perturbation or added source atom is needed.

## 7. Auxiliary internal cheap12 bridge

An independent initial route supplied an explicit complete-chain
upper bound using only the original \(P_2,P_3\) and cheap12.
It needs neither actual \(B_3,E_4\) nor any costly condition.

Compress12 in the actual right parent and use the ordered
aggregates \(12,3,4\). The product in (7) selects either
123 or34 with raw risk at most \(s\sqrt{U_2v}\).
If it selects123, choose \(Q_4=123|4|5|6\); if it selects34,
choose \(Q_4=12|34|5|6\). In either case
\[
 R(Q_4)\le\rho_{12}+s\sqrt{U_2v}
          \le s(v+\sqrt{U_2v}).
\tag{22}
\]
This keeps the correct TOTAL baseline even if the unmerged
aggregate is12. Let \(Q_3\) join the two singleton cells5 and6
in the chosen \(Q_4\). Then
\[
 P_2\to Q_3\to Q_4\to S_{12}
\]
is a full exact chain and
\(R(Q_3)=R(Q_4)+d_{56}\le R(Q_4)+sU_3\).
Its four prices are at most
\[
 s,\quad s+s(1+\sqrt p)/u,\quad
 s(1+\sqrt p)/\lambda,\quad s.
\]
Therefore
\[
 \boxed{\tau/s\le1+\frac{1+\sqrt p}{\lambda}.}
\tag{23}
\]
In particular strict failure implies
\[
                   p>[(r-1)\lambda-1]^2.
\tag{24}
\]
This is useful additional information but was not needed once
the simpler two explicit fourth-layer failures gave (8).
Neither (23) nor (24) alone is a cubic theorem: a genuine
group-entropy obstruction is still needed to control the
coarse ratio at its appropriate denominator.

## 8. Failed routes and scope

The initial product \(R(123)R(34)\le s^2U_2v\) only
gives an upper bound for \(R(123)\) when combined with
expensive34. It was not inverted to claim a missing lower bound.
The actual original middle third \(12|345|6\) likewise gives
no raw123 budget. Attempting a fixed-price replacement by
\(123|45|6\) therefore left an unsupported step.

The successful replacement is the dichotomy at \(qsU_3\).
Above it, the product supplies the needed \(u\) factor for
the actual middle-third obstruction. Below it, the replacement
third is genuinely affordable at the tested price \(rs\),
and two complete chains supply a different U4 obstruction.
This distinguishes the two denominators rather than conflating
them or hiding a source-dependent threshold multiplier.

No numerical source search, parameter scan, installation, training,
paid computation, upload, user-chat creation or user-chat message
occurred. This note proves the explicitly budgeted middle-third
configuration only. It makes no lower-bound membership, Theta,
full M27 shape-cover, general-G6, external originality or actual
neural quality/scale/total-cost claim on its own.
