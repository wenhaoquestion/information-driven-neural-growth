# M29: all three internal fine-pair branches have a cubic-root bound

This bounded analytic branch read the current QUESTION.md and the
accepted M28 MATCHING_COROLLARY.md. It writes only this M29 note.
It is a proof contribution, not the round's formal independent review.
Scientific numerical executions, training, scans, and numerical runtime
are zero.

## 1. Actual hypotheses and theorem

Keep six indivisible original states with masses at least
\(\gamma>0\), summing to one, and ordered binary posteriors,
including ties and endpoints. Risks are natural-log Shannon TOTAL
risks. All \(U_k\) are the original unrestricted noncontiguous
deterministic at-most minima. Let
\[
 v=U_5>0,\quad \ell=1+\log(1/\gamma),\quad c_0=2\log2,
 \qquad p=U_2/v,\quad u=U_3/v,\quad\lambda=U_4/v.
\]
Thus \(p\ge u\ge\lambda\ge1\). Write
\(H_i=m_ih(x_i)\), \(H_0=\sum_iH_i\le v\),
\(d_D=R(D)-\sum_{i\in D}H_i\), and
\(\rho_D=H_0+d_D\). For an original pair \(e\),
\(S_e\) is its exact-five partition, of risk \(\rho_e\).

At a common actual threshold \(s\ge2\), assume
\[
 P_2=1234|56,\qquad R(P_2)\le sU_2,
 \qquad P_3=1234|5|6,\qquad R(P_3)\le sU_3.
\tag{1}
\]
In addition, assume one of these actual nested bottom pairs:
\[
\begin{array}{c|c|c}
 Q_4&Q_5&\text{budgets}\\\hline
 B=1|2|345|6&S_{34}&R(B)\le sU_4,\ \rho_{34}\le sv\\
 E=12|3|45|6&S_{12}&R(E)\le sU_4,\ \rho_{12}\le sv\\
 F=1|23|45|6&S_{23}&R(F)\le sU_4,\ \rho_{23}\le sv
\end{array}
\tag{2}
\]
These are the three remaining M29 cases whose actual fine pair lies
inside the original quartet1234. They are explicit inputs at general
\(s\); they are not inferred merely from (1).

**Theorem.** In every case in (2),
\[
                         \boxed{\tau\le16s\ell^{1/3}.}
\tag{3}
\]
No midpoint condition, matching-third budget, or independent 3/4
witness is needed. At the actual target \(s=t=2T\), this gives
\(\tau/T\le32\ell^{1/3}\) for all three internal-pair cases.
The same-source benchmark \(T\) is not changed.

## 2. New quartet-refinement obstruction

Let \(r\ge16\), put \(q=r-1\), and suppose strict
whole-chain failure \(\tau>rs\). Define three exact fourth
refinements of the **actual original** quartet third:
\[
 D_{123}=123|4|5|6,\qquad
 D_{234}=1|234|5|6,\qquad
 D_{12,34}=12|34|5|6.
\tag{4}
\]
The following chains all begin with the unchanged \(P_2,P_3\):

- For fine12, use fourth layers \(D_{123}\) and
  \(D_{12,34}\), then \(S_{12}\).
- For fine23, use \(D_{123}\) and \(D_{234}\), then
  \(S_{23}\).
- For fine34, use \(D_{12,34}\) and \(D_{234}\), then
  \(S_{34}\).

Each listed chain is exact and nested. Its second, third and fifth
prices are at most \(s\). Consequently its fourth risk alone
must exceed \(rsU_4\). In particular, whenever \(D_{123}\)
or \(D_{234}\) is listed,
\[
 \rho_{123}>rsU_4\quad\text{or}\quad\rho_{234}>rsU_4.
\]
The outside intrinsic entropy is at most \(H_0\le v\le sU_4\),
so the corresponding raw triple risk exceeds \(qsU_4\).

For fine12,
\(R(D_{12,34})=\rho_{12}+d_{34}\), whence
\(d_{34}>rsU_4-sv\ge qsU_4\), and hence
\(R(34)>qsU_4\). For fine34 the same calculation gives
\(R(12)>qsU_4\). The full set of forced raw lower bounds is
\[
\begin{array}{c|c}
 \text{actual fine pair}&\text{two forced raw risks}\\\hline
 12&R(123),\ R(34)>qsU_4\\
 23&R(123),\ R(234)>qsU_4\\
 34&R(12),\ R(234)>qsU_4.
\end{array}
\tag{5}
\]
Here each entry means both displayed risks exceed the threshold.
This step does not need \(R(56)\le sU_3\): the third layer
never merges5 and6. That is the distinction from the previously
accepted matching-third arguments.

Apply the accepted M20 ordered three-aggregate product, respectively,
to
\[
                 (12,3,4),\qquad(1,23,4),\qquad(1,2,34).
\tag{6}
\]
In each case the input entropy is at most \(\rho_e\le sv\),
because \(e\) is the retained cheap pair. The merged risk is
the actually paid quartet risk
\(R(1234)\le R(P_3)\le sU_3\). Thus
\[
\begin{array}{c|c}
 e&\text{actual product upper bound}\\\hline
 12&R(123)R(34)\le s^2U_3v\\
 23&R(123)R(234)\le s^2U_3v\\
 34&R(12)R(234)\le s^2U_3v.
\end{array}
\tag{7}
\]
Combining both genuine lower bounds in (5) with (7) proves the
new common obstruction
\[
                      \boxed{u>q^2\lambda^2,\qquad
                             p\ge u>q^2\lambda^2.}
\tag{8}
\]
It is stronger than a product paid only by \(U_2\). No product
is used in reverse, and no \(R(3456)\) budget has been borrowed.

## 3. E and F: manufacture a paid third layer, then test two ancestors

For either \(Q_4=E\) with fine12, or \(Q_4=F\) with fine23,
construct
\[
                         A_3=123|45|6.
\]
Both actual fourth layers refine it. Its TOTAL risk satisfies
\[
 R(A_3)=R(123)+R(45)+H_6
     \le R(1234)+R(Q_4)
     \le sU_3+sU_4\le2sU_3.
\tag{9}
\]
This is a constructed third layer with its explicit factor two;
it is not assumed to be the independently given 3/4 endpoint.

Each of
\[
                   C_3=123|456,\qquad C_5=12345|6
\]
coarsens \(A_3\). Therefore both
\[
                         C_j\to A_3\to Q_4\to S_e
\tag{10}
\]
are genuine full chains, with the finer three prices at most
\((2s,s,s)\). Since \(r\ge16\), strict failure forces
\(R(C_3),R(C_5)>rsU_2\). Comparing with the actual original
right parent gives the exact identities
\[
\begin{split}
 R(C_3)-R(P_2)&=J(4,56)-J(123,4)\le\ell Z_4,\\
 R(C_5)-R(P_2)&=J(1234,5)-d_{56}\le\ell Y_5.
\end{split}
\tag{11}
\]
Consequently
\[
                          \ell Z_4,\ell Y_5>qsU_2.
\tag{12}
\]
The actual fourth layer pays the cross-label entropy:
\[
 sU_4\ge R(45)\ge F(Z_4,Y_5)
                         \ge c_0\min(Z_4,Y_5).
\]
Thus
\[
                         \ell>c_0q\,p/\lambda.
\tag{13}
\]
The denominator is the actually supplied \(U_4\) scale.

## 4. B: a different paid third and the corresponding group obstruction

For \(Q_4=B\) with fine34, construct
\[
                            A_3'=12|345|6.
\]
It is refined by \(B\), which in turn is refined by \(S_{34}\).
The actual quartet budget and actual bottom-four budget give
\[
 R(A_3')=R(12)+R(345)+H_6
       \le R(1234)+R(B)\le sU_3+sU_4\le2sU_3.
\tag{14}
\]
The coarse ancestors are now
\[
                     C_2=12|3456,\qquad C_5=12345|6.
\]
Both \(C_j\to A_3'\to B\to S_{34}\) are entire nested
chains with finer prices \((2s,s,s)\). Their coarse layers
must therefore exceed \(rsU_2\). Their exact differences
from the original parent are
\[
\begin{split}
 R(C_2)-R(P_2)&=J(34,56)-J(12,34)\le\ell Z_{34},\\
 R(C_5)-R(P_2)&=J(1234,5)-d_{56}\le\ell Y_5.
\end{split}
\tag{15}
\]
Hence \(\ell Z_{34},\ell Y_5>qsU_2\). This time it is the
actual fourth-layer triple, rather than a pair, that pays:
\[
 sU_4\ge R(345)\ge F(Z_{34},Y_5)
                           \ge c_0\min(Z_{34},Y_5).
\]
This again proves (13). No assumption that \(C_2\) is cheap
was made; its failure was precisely the source of the inequality.

## 5. Cubic closure and exact scope

In every internal-pair case, combine (8) and (13):
\[
 \ell>c_0q\,p/\lambda
        >c_0q^3\lambda>r^3/8.
\tag{16}
\]
For the last deliberately loose comparison, use
\(q=r-1\ge r/2\), \(\lambda\ge1\), and \(c_0>1\).
Taking \(r=16\ell^{1/3}\ge16\) would turn strict failure
into \(\ell>512\ell\), a contradiction. This proves (3).

All inequalities use original TOTAL risks and the original positive
\(U_k\). Each constructed cell is a nonempty union of original
states; every listed chain is exact and nested, so it is admissible
for the unrestricted noncontiguous at-most problem. Entropy products,
directional increments, and homogeneous entropy monotonicity permit
ties and endpoints. There are no divisions by posterior values or
label masses. The positive \(v\) and \(U_4\) denominators are
part of the hypotheses.

The three conclusions are conditional on the explicit actual bottom
pairs (2). They do not by themselves cover the remaining fine45
branches. They need neither a matching-third transfer nor the
independent 3/4 witness, although both remain available in the
original M29 target. No complete M29 theorem, matching lower bound,
Theta claim, or general-G6 closure is inferred from this note alone.

## 6. Attempts, provenance and cost

An initial comparison with the accepted M27 internal12 proof seemed
to require a matching-third bound on \(d_{56}\) to construct a
triple123 fourth layer and its third ancestor. That bound is absent
in M29. This route was not used. The new observation is that the
original quartet third already coarsens each fourth layer in (4),
so the original third can be retained throughout the failure tests.
This pays the entire chain without any \(U_3\) budget for56 and
also strengthens the product's merged budget from \(U_2\) to
\(U_3\).

The coarse comparison pattern is an accepted directional-entropy
interface. What is new here is the complete quartet-refinement
failure mechanism, its three internal-pair products at the actual
quartet scale, and the manufactured \(2sU_3\) ancestors for the
actual bottom edges. The supplied finite shape reduction is treated
as an input, not as the scientific endpoint.

No numerical computation, parameter search, training, installation,
payment, upload, user-chat creation/message, old-file/control edit,
or formal independent review was performed. Scientific numerical
runtime is zero. This branch stops after delivering the stated
three-case theorem and does not start another research question.
