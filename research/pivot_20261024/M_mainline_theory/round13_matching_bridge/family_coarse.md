# M13: unrestricted coarse minima and the actual matching witness

This note checks the new M13 family independently. All limits are as
the real parameter \(b\to\infty\), and all logarithms are natural.
No numerical calculation or old-round certificate is used. The result
below covers all deterministic, possibly noncontiguous, at-most two-
and three-cell partitions. It also identifies the optimal adjacent
2/3 price eventually, rather than merely proposing a bounded witness.

## 1. Frozen source, legality, and notation

Write
\[
 q=\log b,\qquad \Lambda=4b^3q,\qquad w=e^{-\Lambda},
 \qquad a=2bq,\qquad c=2b^2q.
\]
The original masses and posteriors are
\[
\begin{split}
(m_1,\ldots,m_6)&=
\left(e^{-\Lambda/2},\frac{wb}{q},\frac wq,
       \frac{we^a}{a},\frac{we^c}{c},
       1-\sum_{i=1}^5m_i\right),\\
(x_1,\ldots,x_6)&=
\left(w^2,\frac1{2b^3},\frac12,1-e^{-a},1-e^{-c},1-w^2\right).
\end{split}                                                    \tag{1}
\]
In particular, \(m_1=e^{-\Lambda/2}\), not \(w/2\).
All first five masses tend to zero, so \(m_6\to1\) and is positive
eventually. The six posteriors are distinct, interior, and strictly
ordered eventually. The minimum original mass is exactly
\[
 \gamma_b=m_3=\frac wq.                                      \tag{2}
\]
Indeed the ratios of masses 1, 2, 4, 5 to \(m_3\) are respectively
\(q e^{\Lambda/2}, b, e^a/(2b), e^c/(2b^2)\), all tending to infinity;
also \(m_6/m_3\to\infty\).

For a nonempty set \(B\), put
\[
 M_B=\sum_{i\in B}m_i,\quad p_B=\sum_{i\in B}m_ix_i,
 \quad R(B)=M_Bh(p_B/M_B),\quad H_i=m_ih(x_i),
 \quad d_{ij}=R(ij)-H_i-H_j.
\]
Partition risk is the sum of its cell risks, and \(H_0=\sum_iH_i\).
The true flat \(U_k\) is the minimum TOTAL risk over at-most \(k\)
nonempty cells. Distinct posteriors imply that any partition with fewer
than \(k\le6\) cells can be strictly improved by splitting a cell at its
smallest posterior. Hence each flat optimum uses exactly \(k\) cells.

The problem's logarithmic mass parameter is
\[
 L_b=\log(1/\gamma_b)=\Lambda+\log q\sim4b^3\log b.             \tag{3}
\]
Consequently
\[
 b\sim(3/4)^{1/3}\left(\frac{L_b}{\log L_b}\right)^{1/3}.
                                                               \tag{4}
\]
This distinction between \(L_b\) and \(\Lambda\) is retained throughout.
The function \(\gamma_b\) is continuous and strictly decreasing for
\(b>1\), tending to zero; thus the family can also be indexed by every
sufficiently small prescribed minimum mass.

## 2. Entropy estimates used below

For a cell with minority mass \(z=o(M)\), use
\[
 Mh(z/M)=z\log(M/z)+z+O(z^2/M).                              \tag{5}
\]
The original minority masses most relevant to the coarse cells are
\[
 m_2x_2=\frac{w}{2b^2q},\quad
 m_3x_3=m_3(1-x_3)=\frac{w}{2q},\quad
 m_4(1-x_4)=\frac{w}{2bq},\quad
 m_5(1-x_5)=\frac{w}{2b^2q},\quad
 m_6(1-x_6)=m_6w^2.
\]
In particular
\[
 H_2\sim\frac{3w}{2b^2},\quad H_3=\frac{w\log2}{q},\quad
 H_4\sim w,\quad H_5\sim w,\quad H_1+H_6=o(w),
 \qquad H_0\sim2w.                                          \tag{6}
\]

For transparency, the pair table needed for the unrestricted exclusions
is recorded in full. Each displayed equivalent applies both to \(R(ij)\)
and to \(d_{ij}\); in the \(23\) row the subtracted entropies \(H_2+H_3\)
are still \(o(w)\).

| Pair | \(R(ij)\sim d_{ij}\sim\) |
| --- | --- |
| \(12\) | \(wb\) |
| \(13\) | \(wb^3\) |
| \(14\) | \(we^{2bq}b^2\) |
| \(15\) | \(we^{2b^2q}b\) |
| \(16\) | \(2e^{-\Lambda/2}b^3q\) |
| \(23\) | \(w/2\) |
| \(24\) | \(2wb^2\) |
| \(25\) | \(2wb^3\) |
| \(26\) | \(4wb^4\) |
| \(34\) | \(wb\) |
| \(35\) | \(wb^2\) |
| \(36\) | \(2wb^3\) |
| \(45\) | \(wb\) |
| \(46\) | \(2wb^2\) |
| \(56\) | \(2wb\) |

Here are the minority-mass/log pairs behind every row; they also give
direct independent checks on constants. For \(12,13,14,15\), the total
cell mass is asymptotic to \(m_1\), the minority mass is respectively
\(w/(2b^2q),w/(2q),m_4,m_5\), and the logarithm in (5) is asymptotic
to \(\Lambda/2\). For \(16\), the minority mass is \(m_1\) and the
logarithm is \(\Lambda/2\). For \(23\), the minority mass is
\(w/(2q)\), the total mass is \(wb/q\), and the logarithm is
\(q+O(1)\). For \(24,34\), the minority masses are \(wb/q,w/(2q)\)
and the logarithm is asymptotic to \(a\). For \(25,35,45\), the
minority masses are \(wb/q,w/(2q),w/(2bq)\) and the logarithm is
asymptotic to \(c\). For \(26,36,46,56\), the minority masses are
\(wb/q,w/(2q),w/(2bq),w/(2b^2q)\) and the logarithm is asymptotic
to \(\Lambda\). The errors in these statements tend to zero for all
the finitely many rows simultaneously.

In particular every pair outside the path
\[
 E=\{12,23,34,45,56\}
\]
has gap at least \((1-o(1))wb^2\). Also \(R(14),R(15),R(16)\)
are all \(\gg wb^3\).

Two elementary monotonicities will be used: a cell containing \(ij\)
has risk at least \(R(ij)\), and its Jensen excess over the singleton
baseline is at least \(d_{ij}\). Both follow by merging the other
singleton atoms only after first merging \(i,j\).

## 3. Exact unrestricted two-cell optimum

Consider the cell containing atom 1 in any exact two-cell partition.
If it contains 4, 5, or 6, the preceding pair bounds make the partition
risk \(\gg wb^3\). Otherwise that cell is one of
\(1,12,13,123\). This leaves exactly the following four possibilities,
including the noncontiguous one:
\[
\begin{array}{c|c}
\text{partition}&\text{total risk equivalent}\\ \hline
1\mid23456&4wb^4\\
12\mid3456&2wb^3\\
13\mid2456&4wb^4\\
123\mid456&wb^3.
\end{array}                                                   \tag{7}
\]
To verify them directly, all cells containing 6 have total mass tending
to one. Their zero-label masses are
\[
\begin{split}
 z_{23456}&=\frac wq\left(b+\frac12+\frac1{2b}\right)+m_6w^2
                  \sim\frac{wb}{q},\\
 z_{3456}&=\frac w{2q}(1+b^{-1}+b^{-2})+m_6w^2
                  \sim\frac w{2q},\\
 z_{2456}&=\frac wq\left(b+\frac1{2b}\right)+m_6w^2
                  \sim\frac{wb}{q},\\
 z_{456}&=\frac w{2bq}(1+b^{-1})+m_6w^2
                  \sim\frac w{2bq}.
\end{split}                                                   \tag{8}
\]
Their entropy logarithms are all asymptotic to \(\Lambda\).
Meanwhile \(M_{123}\sim m_1\) and its positive-label mass is
\[
 p_{123}=m_1w^2+\frac w{2q}(1+b^{-2})\sim\frac w{2q};
\]
its logarithm in (5) is asymptotic to \(\Lambda/2\). Thus
\[
 R(123)\sim wb^3,\qquad R(456)\sim2wb^2,\qquad
 R(3456)\sim2wb^3.                                           \tag{9}
\]
Together with the pair table these prove (7).

It follows, for every sufficiently large \(b\), that the unique flat
two-cell minimizer is
\[
 P_2^*=123\mid456,\qquad U_2\sim wb^3.                        \tag{10}
\]
The proof has exhausted all noncontiguous two-cell partitions, not
just the interval cuts.

**Correction retained.** The original proposal \(U_2\sim2wb^3\) at
\(12\mid3456\) is false. Equation (10) is the corrected flat optimum.
This does not invalidate the actual matching witness proved below.

## 4. Exact unrestricted three-cell optimum

If an exact three-cell partition has a cell of size at least three,
choose three atoms in that cell. The path \(E\) has no triangle, so
two of those atoms form a nonpath pair. The whole partition risk is
therefore at least \(H_0+(1-o(1))wb^2\).

If every cell has size at most two, the three cells must form a perfect
matching. Any nonpath pair gives the same lower bound. The only perfect
matching using path edges alone is \(12,34,56\): atom 1 first forces
\(12\), then atom 3 forces \(34\), and then \(56\) remains. Its risk is
\[
 R(12\mid34\mid56)=H_0+d_{12}+d_{34}+d_{56}\sim4wb.             \tag{11}
\]
Consequently the unique flat three-cell minimizer eventually is
\[
 P_3^*=12\mid34\mid56,\qquad U_3\sim4wb,                       \tag{12}
\]
and every other exact three-cell partition has risk at least
\((1-o(1))wb^2\). This covers all noncontiguous matchings and all
cell-size patterns.

## 5. Optimal adjacent 2/3 price and the exact M13 quantifiers

The three possible exact two-cell parents of \(P_3^*\) are
\[
 12\mid3456,\qquad1234\mid56,\qquad1256\mid34.
\]
The first has risk asymptotic to \(2wb^3\). The other two contain
\(14\) and \(16\), respectively, and have risk \(\gg wb^3\).
Thus the unique best parent of the matching is eventually
\[
 P_2^m=12\mid3456.
\]
Set
\[
 g_b=\frac{R(P_2^m)}{U_2}\longrightarrow2.                    \tag{13}
\]
The matching's three-cell ratio is exactly one, so this actual exact
interval 2/3 chain has price \(g_b\). Any other exact three-cell layer
has normalized risk at least
\[
 \frac{(1-o(1))wb^2}{(4+o(1))wb}
       = (1-o(1))\frac b4\longrightarrow\infty.                \tag{14}
\]
Hence after a common finite \(b_0\), no such layer can improve the
matching chain. It follows that
\[
 \tau_{23}=g_b\longrightarrow2                               \tag{15}
\]
and the displayed matching chain attains the adjacent minimum for
all \(b\ge b_0\).

This conclusion uses the actual at-most adjacent definition as well.
For completeness, a compatible at-most 2/3 chain can be exactified
without increasing either risk: first split fine cells, retaining their
coarse labels, until there are three fine cells; if the coarse layer has
only one cell, split its three fine cells into two nonempty collections.
The resulting exact chain has no larger risks. Thus restricting the
adjacent minimization to exact 2/3 layers does not raise its value.

By the definition \(T=\max(\tau_{23},\tau_{34},\tau_{45})\) and
\(t=2T\), the very same witness satisfies, literally and eventually,
\[
 \max\left\{\frac{R(P_2^m)}{U_2},\frac{R(P_3^*)}{U_3}\right\}
     =\tau_{23}\le T\le t.                                  \tag{16}
\]
Thus this family belongs to the M13 matching-witness subclass.
It is not necessary that its displayed coarse parent be flat optimal;
indeed (10) shows that it is not. No shared optimum between different
adjacent problems, or common ancestor for independently chosen
witnesses, is being assumed.

## 6. Uniformity and scope

All estimates above concern finitely many analytic expressions. Choose
one \(b_0\) after the source legality, pair exclusions, four two-cell
comparisons, three-cell gap, and adjacent comparison have all become
strict. All claims about uniqueness and exact adjacent attainment then
hold simultaneously for every real \(b\ge b_0\), not just a selected
subsequence.

This note proves the source legality, exact minimum-mass parameter,
unrestricted coarse minima, and actual M13 matching membership. The
fine-level adjacent prices and the all-full-chain obstruction are
separate new-family checks. If those checks yield a normalized full
price of order \(b\), (3)--(4) translate it to order
\((L_b/\log L_b)^{1/3}\), which grows faster than \(L_b^{1/4}\).
The coarse computation alone is not asserted to prove that full-chain
claim.
