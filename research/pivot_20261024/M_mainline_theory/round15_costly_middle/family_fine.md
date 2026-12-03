# M15: the fine-pair-containing branch admits a faster family

Independent analytic certificate. Only the current round is written;
no numerical calculations, simulations, or parameter scans are used.
All logarithms are natural and all risks are Shannon TOTAL risks.

The branch \(S_4=1\mid23\mid4\mid56\) admits a family with
\(\tau_{2345}/T=\Theta(L^{1/3})\). In particular, the proposed
\(O((1+L/\log(e+L))^{1/3})\) bound fails in the expanded M15 subclass.
The cheap middle assumption from M14 is genuinely absent here.

## 1. Original source and legality

Let \(b\to\infty\), and put
\[
 L=b^3,\qquad w=e^{-L}.
\]
Use the six original masses
\[
 m_1=e^{-L/2},\quad m_2=m_3=m_5=w,\quad
 m_4=\frac{w e^{b^2}}{b^2},\quad
 m_6=1-m_1-m_2-m_3-m_4-m_5,
\]
and the ordered binary posterior means
\[
 x_1=w^2,\quad x_2=b^{-2},\quad x_3=1-b^{-1},\quad
 x_4=1-e^{-b^2},\quad x_5=1-e^{-2b^2},\quad x_6=1-w^2.
                                                               \tag{1}
\]
For all sufficiently large \(b\), the six means are distinct interior
points in the displayed order, with \(x_2<1/2<x_3\). All masses are
positive and sum to one. The exact minimum original mass is
\[
 \gamma=w,\qquad \log(1/\gamma)=L=b^3.
\]
In particular, no aggregate mass or posterior gap is substituted for
the original minimum mass.

Write \(H_i=m_i h(x_i)\), \(H_0=\sum_iH_i\), and
\(d_{ij}=R(ij)-H_i-H_j\). The elementary expansion
\[
 h(q)=q\log(1/q)+q+O(q^2),\qquad q\downarrow0
                                                               \tag{2}
\]
gives
\[
 H_4=w(1+o(1)),\qquad
 H_2+H_3=O(w\log b/b)=o(w),\qquad
 H_1+H_5+H_6=o(w).
\]
Thus
\[
 H_0=(1+o(1))w.                                                \tag{3}
\]

## 2. All fifteen pair scales

The following table lists every pair. Entries for \(d_{ij}\) also give
the leading scale of \(R(ij)\) whenever that scale is larger than \(w\).

| Pair | Jensen gap \(d_{ij}\) |
|---|---|
| 12 | \((1/2+o(1))wb\) |
| 13 | \((1/2+o(1))wb^3\) |
| 14 | \((1/2+o(1))wb e^{b^2}\) |
| 15 | \((1/2+o(1))wb^3\) |
| 16 | \((1/2+o(1))b^3 e^{-b^3/2}\) |
| 23 | \((2\log2+o(1))w\) |
| 24 | \((1+o(1))wb^2\) |
| 25 | \((2\log2+o(1))w\) |
| 26 | \((1+o(1))wb^3\) |
| 34 | \((1+o(1))wb\) |
| 35 | \((\log2+o(1))w/b\) |
| 36 | \((1+o(1))wb^2\) |
| 45 | \(o(w)\) |
| 46 | \((1+o(1))wb\) |
| 56 | \(o(w)\) |

Here is the mass calculation behind the table. A nearly pure atom
with minority-label mass \(z\), merged with a much larger nearly pure
atom of the opposite effective label, contributes
\(z\log(M/z)+O(z)\), together with any old intrinsic entropy. Thus
pair 12 uses minority mass \(w/b^2\) and logarithmic scale \(L/2\);
pair 34 uses zero mass \(w/b\) and logarithmic scale \(b^2\); pair 46
uses zero mass \(w/b^2\) and logarithmic scale \(L\).
Pairs 13 and 15 instead use one mass \(w(1+o(1))\) against \(m_1\),
giving \(wL/2\). Pair 14 uses one mass \(m_4(1+o(1))\) against \(m_1\),
giving \(m_4(L/2-b^2+2\log b)\sim wb e^{b^2}/2\). Pair 16 uses zero
mass \(m_1(1+o(1))\) against a total mass tending to one.
The same calculation gives the other large entries.

Pairs 23 and 25 consist of two masses \(w\) tending to opposite pure
labels, giving \(2w\log2\). For 35 the combined zero mass is
\(w/b+o(w/b)\), and its total mass is \(2w\); subtracting the intrinsic
entropy of atom 3 leaves \((\log2+o(1))w/b\).
For 45 the extra nearly pure one mass \(w\) is negligible relative
to \(m_4\), and its merge gap is \(o(w)\). For 56 its zero mass is
\(w e^{-2b^2}+O(w^2)\), whose contribution after multiplication by
the logarithmic scale \(O(L)\) is still \(o(w)\).

Consequently the graph of pairs with \(d_{ij}=O(w)\) consists exactly of
\[
 \{23,25,35,45,56\}:                                      \tag{4}
\]
the triangle on \(\{2,3,5\}\), together with edges 45 and 56.
The additional cheap edges are retained in every census below.

Useful group risks, again directly from their label masses, are
\[
\begin{aligned}
 R(456)&=(1+o(1))wb, &
 R(345)&=(1+o(1))wb,\\
 R(3456)&=(1+o(1))wb^2, &
 R(23456)&=(1+o(1))wb^3,\\
 R(235)&=(3\log3-2\log2+o(1))w.
\end{aligned}                                                    \tag{5}
\]
For example, \(456\) has total mass tending to one and zero mass
\((1+o(1))w/b^2\), while \(3456\) has zero mass
\((1+o(1))w/b\). The group \(235\) has total mass \(3w\) and tends
to label masses \(w,2w\).

## 3. True flat minima, including noncontiguous competitors

Let \(c_0=1+2\log2\). The actual flat benchmarks are
\[
 \boxed{\quad
 U_5=(1+o(1))w,\quad U_4=(c_0+o(1))w,\quad
 U_3=(1+o(1))wb,\quad U_2=(1+o(1))wb^2.
 \quad}                                                        \tag{6}
\]

These are unrestricted minima. The proofs use pair containment:
the risk of a cell is at least the risk of any pair it contains.
Every partition with fewer than its capacity can be strictly improved
by splitting a heterogeneous cell; the means in (1) are all distinct.
Thus it suffices to check exact capacities. The same estimates also
exclude smaller capacities directly.

For \(U_5\), every risk is at least \(H_0\), while the five-cell
partition retaining 56 has risk \(H_0+d_{56}=(1+o(1))w\).

For \(U_4\), a partition with any pair outside (4) has risk at least
\((1/2+o(1))wb\). An exact four-cell partition uses either two disjoint
pairs or one triple. The only disjoint pairs in (4) are
\(\{23,45\}\) and \(\{23,56\}\); the only triple whose three pairs
all lie in (4) is \(235\). The first two partitions have risk
\((c_0+o(1))w\). The third has risk
\[
 (1+3\log3-2\log2+o(1))w,
\]
which is strictly larger because \(3\log3-4\log2=\log(27/16)>0\).
This proves the claimed \(U_4\).

For \(U_3\), any cell containing one of
\[
 13,\ 14,\ 15,\ 16,\ 24,\ 26,\ 36
                                                               \tag{7}
\]
has risk \(\gg wb\). Avoid those pairs. Atom 1 must then be either
a singleton or in cell \(12\).

If its cell is \(12\), the remaining four atoms must be split into
two cells. Avoidance of 36 leaves exactly the following possibilities,
where the cell containing atom 3 is listed first:
\[
 3\mid456,\quad34\mid56,\quad35\mid46,\quad345\mid6.
                                                               \tag{8}
\]
Each remaining risk is \((1+o(1))wb\), and \(R(12)\sim wb/2\).
All four three-cell partitions therefore have risk
\((3/2+o(1))wb\).

If atom 1 is alone, the remaining five atoms occupy two cells. The
cell containing atom 2 cannot contain 4 or 6. The other cell cannot
contain both 3 and 6. Thus the only possibilities are
\[
 1\mid23\mid456,\qquad1\mid235\mid46.                       \tag{9}
\]
Both have risk \((1+o(1))wb\). This proves \(U_3\) and covers every
noncontiguous partition at that scale.

For \(U_2\), a partition of risk \(O(wb^2)\) cannot contain
\[
 13,\ 14,\ 15,\ 16,\ 26.
                                                               \tag{10}
\]
Atom 1 is consequently alone or paired only with atom 2. If it is
alone, the other cell contains 26, a contradiction. Therefore the
only possible partition at this scale is
\[
 P_2=12\mid3456,
\]
with risk \((1+o(1))wb^2\) by (5). Every competitor has risk at least
\((1/2+o(1))wb^3\), so \(P_2\) is eventually the unique flat optimum.

## 4. The actual adjacent denominator and M15 hypotheses

The same source satisfies
\[
 \tau_{34}\to1,\qquad\tau_{45}\to1,\qquad
 \tau_{23}\to3/2,\qquad T\to3/2,\qquad t=2T\to3.           \tag{11}
\]

For \(3/4\), use the actual interval chain
\[
 S_4=1\mid23\mid4\mid56
 \ \prec\
 S_3=1\mid23\mid456.
                                                               \tag{12}
\]
Its two ratios tend to one by (6). For \(4/5\), refine the same
\(S_4\) to the five-cell partition retaining 56; both ratios again
tend to one.

For \(2/3\), use the actual matching chain
\[
 P_3=12\mid34\mid56\prec P_2=12\mid3456.
                                                               \tag{13}
\]
Its ratios tend to \(3/2\) and one. Conversely any three-cell partition
with a pair from (7) has ratio diverging. The remaining possibilities
are precisely (8), of ratio \(3/2+o(1)\), and (9), of ratio \(1+o(1)\).
Each partition in (9) has three cells with atom 1 alone. Every
two-cell coarsening either joins atom 1 to a cell containing atom 3,
4, or 6, or joins the other two cells, which then contain pair 26.
Its risk is at least \((1/2+o(1))wb^3\). The two-cell ratio therefore
diverges. This proves the lower half of \(\tau_{23}\to3/2\).

The actual certificates (12) and (13) eventually obey the required
threshold \(t=2T\), with a fixed margin. Moreover
\[
 \frac{\rho_{23}}{U_5}\to c_0<3=\lim t,
                                                               \tag{14}
\]
where \(c_0<3\) follows from \(\log2<1\). Hence pair 23 is genuinely
cheap at the prescribed \(tU_5\) threshold, not merely at some
unrelated constant multiple. Its means are on opposite sides of
\(1/2\), as required.

The restricted matching middle has
\[
\begin{aligned}
 C_4(P_3)
 &=H_0+\min\{d_{12}+d_{34},\,d_{12}+d_{56},\,d_{34}+d_{56}\}\\
 &=(1/2+o(1))wb.
\end{aligned}
\]
Thus
\[
 C_4(P_3)>2tU_4
                                                               \tag{15}
\]
eventually. This is precisely the costly-middle branch left out of
M14. No hypothesis of that accepted theorem is contradicted.

## 5. Every full chain costs order \(b\)

For all sufficiently large \(b\),
\[
 \boxed{\qquad \tau_{2345}\ge b/16. \qquad}                 \tag{16}
\]
Suppose otherwise that a deterministic, possibly noncontiguous,
at-most 2/3/4/5 chain had all four ratios below \(b/16\).

Its four-cell risk would be less than
\[
 (c_0/16+o(1))wb<wb/4,
\]
since \(c_0<3\). All pairs outside (4) have risk at least
\((1/2+o(1))wb\), so none may occur in a four-layer cell. A layer with
at most three cells has risk at least \(U_3\sim wb\), so this layer
has exactly four cells. The exhaustive cheap graph census gives
exactly
\[
 1\mid23\mid45\mid6,\qquad
 1\mid23\mid4\mid56,\qquad
 1\mid235\mid4\mid6.                                     \tag{17}
\]

Now inspect any two-cell ancestor of any partition in (17), with no
assumption on the intervening three-cell layer. If atom 1 remains a
singleton, the other cell is \(23456\), of risk \((1+o(1))wb^3\).
If atom 1 is not a singleton, it must join a whole cell of (17).
That cell contains at least one of 3, 4, 5, or 6: its partner cannot
be atom 2 alone, because 2 already shares a cell with 3. Consequently
the new cell contains one of pairs 13, 14, 15, or 16 and has risk at
least \((1/2+o(1))wb^3\). A one-cell ancestor is no cheaper.

Thus every allowable two-cell ancestor has ratio to \(U_2\sim wb^2\)
at least \((1/2+o(1))b\), contradicting the presumed \(b/16\) bound.
This proves (16) without any restriction on the three-cell layer,
five-cell layer, fine pair, or contiguity of any output. Only the
actual four-cell risk and its actual coarse ancestor were used.

For a matching upper bound on this family, use the single exact chain
\[
 1\mid2\mid3\mid4\mid56
 \prec12\mid3\mid4\mid56
 \prec12\mid34\mid56
 \prec12\mid3456.
                                                               \tag{18}
\]
Its four ratios in the order \(2,3,4,5\) are
\[
 1+o(1),\quad3/2+o(1),\quad
 \left(\frac1{2c_0}+o(1)\right)b,\quad
 1+o(1).
                                                               \tag{19}
\]
Consequently \(\tau_{2345}=\Theta(b)\), and, by (11),
\[
 \frac{\tau_{2345}}{T}=\Theta(b)=\Theta(L^{1/3}).            \tag{20}
\]
Since
\[
 \frac{L^{1/3}}
 {[1+L/\log(e+L)]^{1/3}}\longrightarrow\infty,
\]
no universal constant in the proposed M15 upper bound can exist.
This is a negative result inside the stated matching subclass; it is
not a proof of a matching global upper bound or a sharp constant.

No numerical experiments were performed. No old-round file was
modified, and no conclusion about neural-network quality or external
originality is made.
