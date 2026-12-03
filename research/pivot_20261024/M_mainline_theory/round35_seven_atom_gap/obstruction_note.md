# M35 author note: a valid bottom witness can have an unbounded quotient denominator

P09-M35-SEVEN-ATOM-GAP. Analytic author contribution, not the independent
formal review. Scientific numerical work: zero. Only this file is written.

## Claim and exact limitation

There are legal, strictly ordered interior seven-atom sources and actual
exact interval 5/6 witnesses with both original TOTAL-risk ratios at most
\(s=2T_7\), for which contraction of the retained adjacent pair \(e=23\)
has

\[
 \frac{V_2}{U_2}\sim\frac b2\longrightarrow\infty,\qquad
 T_{\rm quotient}\longrightarrow1.
 \tag{O1}
\]

Here \(V_k\) are the true unrestricted at-most flat minima of the six
aggregate source obtained by enforcing \(2,3\) together. Thus an arbitrary
actual affordable bottom witness cannot be contracted with a universal
constant change of all flat denominators. This example isolates the
denominator problem even when the quotient adjacent price is harmless.

This does **not** disprove the seven-atom cube-root upper bound and does
not exclude selecting a different retained pair. The scale in (O1) is
exactly cube root, not faster. The new conclusion is about a failed
universal contraction interface, not the already supplied copying lower
bound for the full-chain objective.

## 1. Source and accepted scalar inputs

Use the M15 source with \(b\to\infty\), \(w=e^{-b^3}\), retaining its
first five atoms:

| atom | mass | posterior |
|---|---|---|
| 1 | \(\sqrt w\) | \(w^2\) |
| 2 | \(w\) | \(b^{-2}\) |
| 3 | \(w\) | \(1-b^{-1}\) |
| 4 | \(we^{b^2}/b^2\) | \(1-e^{-b^2}\) |
| 5 | \(w\) | \(1-e^{-2b^2}\) |
| 6 | \(M/2\) | \(1-w^2\) |
| 7 | \(M/2\) | \(1-w^2\) |

where \(M=1-\sum_{i=1}^5m_i\). Initially atoms 6 and 7 have equal
posteriors; they are still seven distinct indivisible original states.
Their masses tend to \(1/2\). The exact minimum original mass is \(w\).
Set \(c_0=1+2\log2<3\).

The accepted copying identity from M34's seed and M15's true flat
calculations give, for this temporary tied source,

\[
 H_0\sim w,\quad U_2\sim wb^2,\quad U_3\sim wb,\quad
 U_4\sim c_0w,\quad U_5\sim w,\quad U_6=H_0.
 \tag{O2}
\]

The necessary M15 block estimates, with its old atom 6 replaced by 67,
are

\[
 \begin{split}
 d_{23}&\sim 2(\log2)w,\qquad d_{45}=o(w),\qquad d_{67}=0,\\
 R(12)&\sim\tfrac12wb,\qquad R(123)\sim\tfrac12wb^3,\\
 R(4567)&\sim wb,\quad R(34567)\sim wb^2,\quad
 R(234567)\sim wb^3 .
 \end{split}
 \tag{O3}
\]

Replacing the old large atom by either one half changes the leading
logarithm only by \(O(1)\). In particular, for \(j=6,7\),

\[
 R(2j)\sim wb^3,\quad R(3j)\sim wb^2,\quad
 R(1j)\asymp b^3\sqrt w.
 \tag{O4}
\]

Also \(R(13)\sim R(15)\sim wb^3/2\) and
\(R(14)\sim wb e^{b^2}/2\).
These follow directly from
\(F(a,c)=c\log(a/c)+c+O(c^2/a)\) when \(c/a\to0\).
In \(R(123)\), for example, the smaller label mass is \(w(1+o(1))\)
and the larger is \(\sqrt w(1+o(1))\).
Every displayed estimate is for unnormalized original label masses.

## 2. All four true adjacent prices, in particular the actual threshold

The accepted lift of each old adjacent edge gives
\(\limsup\tau_{23}\le3/2\) and
\(\tau_{34},\tau_{45}\to1\).
The new 5/6 price is exactly one: lift an old optimal five-cell
partition, then refine to \(1|2|3|4|5|67\), whose risk is \(H_0=U_6\).

For the lower bound on \(\tau_{23}\), consider any bounded-price
at-most 2/3 edge. By (O2), its two-cell risk is \(O(wb^2)\).
Monotonicity under merging implies that a cell containing \(i,j\)
has total partition risk at least \(R(ij)\). Estimates (O3)--(O4)
therefore prohibit atom 1 from sharing its cell with any of
\(3,4,5,6,7\). If 1 were alone, the other cell would contain 2 and 6,
which is also prohibited. Thus the only possible two-cell layer is

\[
 P_2=12|34567 .
 \tag{O5}
\]

Compatibility and exactification permit an exact three-cell refinement.
Splitting 12 leaves \(34567\), of risk asymptotic to \(wb^2\), so it
does not have bounded three-layer price. If 12 is retained, the
remaining five states must be split into two cells of total risk
\(O(wb)\). Neither 6 nor 7 can share with 3 by (O4); hence both 6 and 7
lie in the cell opposite 3. There are precisely four remaining
possibilities:

\[
 3|4567,\quad34|567,\quad35|467,\quad345|67 .
 \tag{O6}
\]

Their total tail risks are all \((1+o(1))wb\), by the corresponding
M15 estimates. Adding \(R(12)\sim wb/2\) gives a three-layer ratio
at least \(3/2-o(1)\). This reasoning includes noncontiguous partitions;
no interval restriction was imposed. Therefore

\[
 \tau_{23}\to3/2,\quad \tau_{34}\to1,\quad
 \tau_{45}\to1,\quad\tau_{56}=1,\quad T_7\to3/2.
 \tag{O7}
\]

In particular, the exact value \(s=2T_7\), rather than an assigned
threshold, tends to 3.

## 3. An actual affordable interval bottom edge

Take the single exact interval edge

\[
 S_6=1|23|4|5|6|7\ \preceq\
 S_5=1|23|45|6|7 .
 \tag{O8}
\]

Its risks are

\[
 R(S_6)=H_0+d_{23}\sim c_0w,\qquad
 R(S_5)=H_0+d_{23}+d_{45}\sim c_0w .
 \tag{O9}
\]

Since \(U_5\sim U_6\sim w\) and \(c_0<3=\lim2T_7\),
both ratios are strictly below \(s=2T_7\) for all sufficiently large
\(b\). Thus (O8) satisfies exactly the actual bottom-edge budget used
in the proposed contraction entrance. Its retained original adjacent
pair is \(e=23\).

## 4. The quotient's flat denominator really grows by a cube-root factor

Contract 23, without renormalizing any mass. The six aggregate atoms
are \(1,(23),4,5,6,7\). The quotient flat minimum \(V_k\) is precisely
the original seven-source minimum over partitions with 2 and 3 in the
same cell. Its intrinsic baseline is \(H'_0=H_0+d_{23}\sim c_0w\).

We claim

\[
 V_2\sim\tfrac12wb^3,\quad V_3\sim wb,\quad
 V_4\sim c_0w,\quad V_5\sim c_0w.
 \tag{O10}
\]

For \(V_2\), if atom 1 is a singleton, the other cell is \(234567\)
and costs \((1+o(1))wb^3\). Otherwise its cell joins at least one
whole quotient atom. Joining \(23\) brings atom 3 and costs at least
\(R(13)\sim wb^3/2\); joining 5 costs \(R(15)\sim wb^3/2\);
joining 4, 6 or 7 costs more. This also covers a one-cell partition.
The legal partition \(123|4567\) has risk
\((1/2+o(1))wb^3\), proving the first statement for all noncontiguous
competitors.

For \(V_3\), the general lower bound \(V_3\ge U_3\) and the feasible
partition \(1|23|4567\) give \(V_3\sim wb\). For \(V_4\), its intrinsic
baseline \(H'_0\) is a lower bound, while \(1|23|45|67\) costs
\(H'_0+d_{45}+d_{67}\sim c_0w\). Finally,
\(1|23|4|5|67\) attains exactly \(H'_0\), so \(V_5=H'_0\).
This proves (O10), without changing the original source denominators.

It follows from (O2) and (O10) that

\[
 V_2/U_2\sim b/2,\quad V_3/U_3\to1,\quad
 V_4/U_4\to1,\quad V_5/U_5\to c_0 .
 \tag{O11}
\]

The first factor is unbounded even though the retained original pair
was affordable at the true bottom threshold.

## 5. This is not an expensive quotient-adjacency example

The quotient has the single full chain

\[
 \begin{split}
 1|23|4|5|67
 &\preceq1|23|45|67\\
 &\preceq1|23|4567\\
 &\preceq123|4567.
 \end{split}
 \tag{O12}
\]

In capacity order 2 through 5, its risks are asymptotic to the four
corresponding values in (O10). All four quotient ratios therefore
tend to one. Every normalized quotient ratio is at least one, so
both its full-chain price and each of its three true adjacent
prices tend to one. In particular \(T_{\rm quotient}\to1\).

Lifting (O12) and appending \(S_6\) gives a legal original full
five-layer chain, but its original two-layer ratio is
\((1/2+o(1))b\). A small quotient price alone has not paid the lost
original two-layer budget.

## 6. Strict ordering and interiority can be retained

Replace the two large posteriors by \(1-w^2-w^4\) and \(1-w^2+w^4\).
For large \(b\), all seven original posteriors are strictly ordered
and interior; the exact minimum original mass stays \(w\).
The seed's uniform partition perturbation estimate is

\[
 |R^{\rm pert}(P)-R(P)|\le
 E_b=(2b^3+\log2)w^4=o(w).
 \tag{O13}
\]

It applies to every original partition, hence also to every
23-retaining partition and to each candidate chain above. Because
all original and quotient denominators are bounded below by a
positive constant times \(w\), (O2), (O7), (O9)--(O12) retain all
their displayed asymptotics. For normalized adjacent optima this
also follows directly by taking finite minima of chain objectives:
the uniform additive error divided by the smallest denominator is
\(o(1)\), and bounded witnesses give bounded optima.
The strict \(c_0<3\) margin preserves (O8) as an actual \(2T_7\)
bottom witness after perturbation.

Thus (O1) holds on legal strictly ordered interior seven-source
families, not just at a repeated-posterior boundary.

## 7. Consequence for the research route

The implication

> “retain the pair of any actual \(2T_7\)-affordable bottom edge,
> then all \(V_k/U_k\) are bounded by an absolute constant”

is false. An upper proof using contraction must select a suitable
pair with extra evidence, keep the quotient denominator factors
explicit, or repair the original chain by a different argument.
This result provides no faster-than-cube-root family and does not
by itself answer the frozen M35 question.

Dependencies: accepted M15 scalar entropy asymptotics and true flat
values; accepted M34 seed's duplicate flat identity and uniform
perturbation bound. New here are the true seven-source adjacent
lower calculation, the specific affordable bottom edge, the
all-partition constrained \(V_2\) calculation, and the asymptotically
optimal quotient full chain. No old files were changed; no numeric
scans, training, installations, paid calls, or uploads were used.
