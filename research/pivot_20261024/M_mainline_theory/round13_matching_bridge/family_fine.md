# M13 independent check of the unequal-mass fine-pair family

P09-M13-MATCHING-BRIDGE, 2026-10-25. Pure analytic check of the root's new unequal-mass candidate. This note recalculates the source, original baseline, all fifteen pair gaps, fine flat denominators, the actual matching witness, and the price/mass conversion. No numerical or training run is used. Only the current M13 directory is written.

**Outcome.** The candidate passes. Its actual minimum mass is w/log b, not w. The initial guess that 12|3456 was flat optimal at two cells needs correction: the flat optimum is 123|456, while 12|3456 is the required inexpensive matching ancestor. This correction does not invalidate the family. In fact

\[
T\longrightarrow2,\qquad
\tau_{2345}\sim\frac25b,\qquad
\frac{\tau_{2345}}T\sim\frac b5.
\tag{1}
\]

Writing ell=log(1/gamma), the true mass mapping is

\[
\ell\sim4b^3\log b,\qquad
b\sim\left(\frac34\right)^{1/3}
\left(\frac{\ell}{\log\ell}\right)^{1/3}.
\tag{2}
\]

Thus this lawful family disproves the proposed universal quarter-power upper bound even within the stated matching-witness subclass. The proof does not claim that the new lower rate is a matching general upper rate.

## 1. Frozen candidate and source legality

For real b tending to infinity, let

\[
q=\log b,\quad L=4b^3q,\quad w=e^{-L},
\]

and define the original masses by

\[
\begin{aligned}
m_1&=e^{-L/2}=w e^{L/2},&
m_2&=\frac{wb}{q},&
m_3&=\frac wq,\\
m_4&=\frac{w e^{2bq}}{2bq},&
m_5&=\frac{w e^{2b^2q}}{2b^2q},&
m_6&=1-\sum_{i=1}^5m_i.
\end{aligned}
\tag{3}
\]

The posterior means are

\[
x_1=w^2,\quad x_2=\frac1{2b^3},\quad x_3=\frac12,
\quad x_4=1-e^{-2bq},\quad x_5=1-e^{-2b^2q},
\quad x_6=1-w^2.
\tag{4}
\]

For sufficiently large b, these six means are strictly increasing and interior. In particular x3=1/2 is a single permitted interior value, distinct from the other five. The first five masses sum to o(1), since m1 dominates them and tends to zero; hence m6 tends to one. Their ratios to m3 are

\[
m_2/m_3=b,\quad m_4/m_3=e^{2bq}/(2b),\quad
m_5/m_3=e^{2b^2q}/(2b^2),\quad m_1/m_3=q e^{L/2},
\]

all greater than one eventually, as is m6/m3. Thus

\[
\boxed{\gamma=m_3=w/q,\qquad
\ell=\log(1/\gamma)=L+\log q.}
\tag{5}
\]

There are exactly six original states, with no duplicated or limiting zero atoms, and no renormalization of a rare subsource.

## 2. Original baseline and the entropy expansion

For a group of mass M and minority-label mass z=o(M), use

\[
Mh(z/M)=z\{\log(M/z)+1\}+O(z^2/M).
\tag{6}
\]

Let Hi=mi h(xi). The contributions are

\[
H_1=O(w^{5/2}L)=o(w),\quad H_6=O(w^2L)=o(w),
\]

\[
H_2=\frac{w}{2b^2q}(3q+\log2+1+o(1))=o(w),
\qquad H_3=\frac{w\log2}{q}=o(w),
\]

and

\[
H_4=w\left(1+\frac1{2bq}+o((bq)^{-1})\right),\qquad
H_5=w\left(1+\frac1{2b^2q}+o((b^2q)^{-1})\right).
\]

Consequently

\[
\boxed{H_0=(2+o(1))w.}
\tag{7}
\]

The central atom has a different scale from an equal-mass construction: its mass is w/q and its intrinsic entropy is w log2/q. This distinction is essential for the cheap pair 23 and the mass-floor conversion.

## 3. All fifteen pair gaps

Let dij=R(ij)-Hi-Hj. Each entry below gives the leading asymptotic of the Jensen gap, with the raw masses (3).

| Pair | Gap |
|---|---:|
| 12 | \(wb\) |
| 13 | \(wb^3\) |
| 14 | \(w e^{2bq}b^2\) |
| 15 | \(w e^{2b^2q}b\) |
| 16 | \(m_1L/2=2m_1b^3q\) |
| 23 | \(w/2\) |
| 24 | \(2wb^2\) |
| 25 | \(2wb^3\) |
| 26 | \(4wb^4\) |
| 34 | \(wb\) |
| 35 | \(wb^2\) |
| 36 | \(2wb^3\) |
| 45 | \(wb\) |
| 46 | \(2wb^2\) |
| 56 | \(2wb\) |

Some direct calculations certify the critical rows. For 12 the success mass is asymptotic to w/(2b^2q), its dominant mass is m1, and

\[
\log(M_{12}/z_{12})=L/2+\log(2b^2q)+o(1).
\]

This gives R12~wb and the same gap scale. For 23,

\[
M_{23}=\frac{w(b+1)}q,
\qquad z_{23}=\frac w{2q}(1+b^{-2}).
\]

Their ratio has logarithm q+log2+o(1), so R23~w/2. Subtracting H2+H3=o(w) yields d23~w/2, not 2w log2.

For 34 and 45 the minority masses are respectively

\[
z_{34}=\frac w{2q}(1+b^{-1}),\qquad
z_{45}=\frac w{2bq}(1+b^{-1}),
\]

with dominant masses m4,m5 and logarithms asymptotic to 2bq,2b^2q. Both merged risks and gaps therefore have scale wb. For 56, the minority mass is asymptotic to w/(2b^2q) against mass tending to one; its logarithm is asymptotic to L=4b^3q, yielding 2wb.

For the other atom-6 rows, the minority masses are asymptotic to m1,wb/q,w/(2q),w/(2bq). Their logarithms are L/2,L,L,L, respectively, giving 16,26,36,46. For 13, the success mass w/(2q) is merged into m1, so its logarithm L/2 gives wb^3. The rows 14 and 15 follow from minority/success masses asymptotic to m4 and m5 merged into m1. The remaining rows 24,25,35 follow directly from (6), with minority masses asymptotic to wb/q,wb/q,w/(2q) and dominant masses m4,m5,m5.

All non-23 pair risks dominate their O(w) intrinsic baseline terms. The total R23 has the same leading w/2 as its gap because its own intrinsic baseline is o(w). Uniformity over this finite table is sufficient for every subsequent partition comparison.

## 4. Fine flat denominators and the cheap-middle branch

The only pairs of order at most wb form the path

\[
12,\quad23,\quad34,\quad45,\quad56.
\]

Every non-path pair has gap at least (1-o(1))wb^2. A cell containing a triple necessarily contains a non-path pair, and its excess is at least that pair gap. These facts cover noncontiguous cells as well.

An exact-five partition retains one pair. Hence 23 is eventually uniquely optimal and

\[
Q_5=1\mid23\mid4\mid5\mid6,
\qquad U_5=H_0+d_{23}\sim\frac52w.
\tag{8}
\]

At capacity four, a triple costs at least order wb^2. A two-pair partition without 23 costs at least (2-o(1))wb. With 23, the cheapest disjoint pair is 45; pair 56 has coefficient two and all other disjoint alternatives are larger. Thus the eventually unique optimum is

\[
Q_4=1\mid23\mid45\mid6,
\qquad U_4=H_0+d_{23}+d_{45}\sim wb.
\tag{9}
\]

At capacity three, any cell of size at least three costs at least order wb^2. A perfect matching containing a non-path edge does also. The path has exactly one perfect matching, giving the eventually unique optimum

\[
P_3=12\mid34\mid56,
\qquad U_3=H_0+d_{12}+d_{34}+d_{56}\sim4wb.
\tag{10}
\]

For this matching, the exact four-refinement cost is

\[
C_4(P_3)=H_0+\min\{d_{12}+d_{34},d_{12}+d_{56},d_{34}+d_{56}\}
\sim2wb.
\tag{11}
\]

The minimizer eventually splits 56 and is 12|34|5|6. Since t=2T>=2, equations (9) and (11) imply C4(P3)<=2tU4 for all sufficiently large b, with a strict asymptotic margin. The candidate therefore lies in the cheap-middle branch explicitly targeted by M13.

## 5. Coarse correction and the literal matching-witness condition

The initial prediction U2~2wb^3 with optimum 12|3456 is not correct. The same frozen source gives

\[
R(123)\sim wb^3,\qquad R(456)\sim2wb^2,
\]

so 123|456 is cheaper, with risk asymptotic to wb^3. This is a correction of the flat benchmark calculation, not a parameter change.

It is also the actual unique optimum eventually. If the cell containing 1 contains 4,5,6, the pair table makes its risk much larger than wb^3. The only remaining possible cells containing 1 are 1,12,13,123. Their full two-cell totals are respectively

\[
\begin{array}{c|c}
1\mid23456&(4+o(1))wb^4\\
12\mid3456&(2+o(1))wb^3\\
13\mid2456&(4+o(1))wb^4\\
123\mid456&(1+o(1))wb^3.
\end{array}
\tag{12}
\]

The cells containing 6 in the first three rows have minority masses asymptotic to wb/q,w/(2q),wb/q; their risks follow by multiplying their leading masses by L. For the last row the minority mass in 456 is w/(2bq)(1+1/b)+o(w/(bq)), giving 2wb^2. Thus

\[
U_2\sim wb^3,\qquad P_2^{\rm flat}=123\mid456.
\tag{13}
\]

The required matching ancestor is instead

\[
P_2=12\mid3456,
\qquad R(P_2)/U_2\longrightarrow2.
\tag{14}
\]

This remains fully compatible with the M13 hypothesis, which asks for a low-price actual witness, not a flat parent. The parent P2 in (14) is nested above the matching P3 in (10).

In fact tau23 tends to 2. Any nonmatching exact-three partition has price at least order b at level three. For the matching P3, its three possible exact-two coarsenings are 12|3456, 1234|56, and 1256|34. The last two contain pairs 14 and 16 and cost much more than U2; the first has ratio tending to 2. Thus the indicated matching chain is the optimal adjacent 2/3 choice for all sufficiently large b.

For 3/4, retain P3 and use 12|34|5|6, whose level-four ratio tends to 2. For 4/5 retain the nested flat optima Q4,Q5, giving price one. Therefore

\[
T\longrightarrow2,\qquad t=2T\longrightarrow4.
\tag{15}
\]

In particular the actual matching 2/3 witness satisfies both required t bounds, the independent 3/4 witness has ratios tending to 1 and 2 and also satisfies t, and Q4,Q5 have ratios exactly one. The fine pair is e=23, crosses the matching parent 12|3456, and satisfies x2<1/2=x3. Every literal M13 hypothesis holds for all sufficiently large b.

## 6. Retaining 23 and all unrestricted full chains

For completeness, the new retained-pair scale is also independently checked. Any competitive three-cell partition retaining 23 isolates atom 1: otherwise its cell contains one of 13,14,15,16, costing at least order wb^3. With 1 isolated, let G=23 and partition the four units G,4,5,6 into two cells. The exhaustive leading risks are

| Bipartition | Leading total |
|---|---:|
| G \| 456 | \(2wb^2\) |
| 4 \| G56 | \(4wb^4\) |
| 5 \| G46 | \(4wb^4\) |
| 6 \| G45 | \(2wb^3\) |
| G4 \| 56 | \(2wb^2\) |
| G5 \| 46 | \(2wb^3\) |
| G6 \| 45 | \(4wb^4\) |

The two order-wb^2 rows have the same leading coefficient. Therefore these leading asymptotics prove

\[
V_3(23)\sim2wb^2,
\tag{16}
\]

but do not by themselves prove uniqueness between those two rows. No such uniqueness is needed or asserted here.

The accepted compatible exactification allows one to lower-bound all exact full chains and hence all at-most full chains. If the fifth layer retains a pair other than 23, its normalized risk is at least (2/5-o(1))b. If it retains 23, its three-cell ancestor has normalized risk at least

\[
V_3(23)/U_3\sim b/2.
\]

These cases exhaust all fine pairs and all noncontiguous ancestors, giving a lower bound (2/5-o(1))b for the full price.

The complete exact chain

\[
\begin{aligned}
F_2&=12\mid3456,\\
F_3&=12\mid34\mid56,\\
F_4&=12\mid34\mid5\mid6,\\
F_5&=1\mid2\mid34\mid5\mid6
\end{aligned}
\]

has actual normalized risks tending to 2,1,2 and asymptotic to (2/5)b at the fifth layer. Thus

\[
\tau_{2345}\sim\frac25b,
\qquad\frac{\tau_{2345}}T\sim\frac b5.
\tag{17}
\]

All actual Uk are TOTAL-risk denominators; H0 is retained throughout. Exact flat capacities also equal the at-most minima because the six original means are distinct and a suitable split strictly lowers entropy below full capacity.

## 7. True gamma mapping and the failure of the quarter-power target

By (5), ell=4b^3 log b+log log b. Consequently

\[
\log\ell\sim3\log b,
\qquad\frac\ell{\log\ell}\sim\frac43b^3.
\]

This proves (2). The function b maps continuously and strictly increasingly to ell for sufficiently large b, since

\[
\frac{d\ell}{db}=4b^2(3\log b+1)+\frac1{b\log b}>0.
\]

It therefore realizes every sufficiently small gamma, not merely a sequence. Taking the supremum over legal sources yields a lower bound of order

\[
\boxed{G_6(\gamma)\ \geq\ c
\left(\frac{\log(1/\gamma)}{\log\log(1/\gamma)}\right)^{1/3}}
\]

for some absolute c>0 and all sufficiently small gamma. Most directly,

\[
\frac{\tau_{2345}}{T(1+\ell)^{1/4}}
\sim\frac{1}{5\,4^{1/4}}
\left(\frac b{\log b}\right)^{1/4}
\longrightarrow\infty.
\tag{18}
\]

Hence the proposed M12 normalized quarter-power upper bound fails, and it already fails in the M13 matching, cheap-middle, cross-half-23 branch. The construction does not impose a common parent on the independent outer witnesses, nor does it claim a matching universal upper bound at the new rate.

## 8. Check status and retained correction

Source legality, the actual minimum mass, H0, all fifteen pair scales, U3/U4/U5, the corrected U2, the matching-witness budget, C4(P3), every retained-23 bipartition, and a complete upper chain were checked analytically. No blocking issue remains.

Two precision points are retained: gamma is w/q rather than w; and the flat two-cell optimum is 123|456 rather than the inexpensive matching ancestor 12|3456. Also the equal leading scales of two retained-pair rows do not establish a unique retained-pair minimizer. None of these points is hidden by retuning the family.

Numerical/training usage is zero. No source or mass-floor rescaling, parameter scan, old-certificate rerun, installation, upload, other-line write, or new/contacted user chat was used. This is an internal analytic check, not an assertion of external originality or neural-network benefit.
