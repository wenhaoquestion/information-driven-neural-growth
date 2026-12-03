# Six original states are necessary: an exact Shannon counterexample to five-state domination

Authoring subagent: m1_conflict_math.
The quadratic configuration was supplied by m1_localization_math.
This note gives an analytical certificate covering every hierarchy; no
numerical process was used to derive or check this note.

## 1. Configuration and conclusion

All six masses are equal to one; common normalization to probabilities
does not change any price. Start with the quadratic generator \(q(z)=z^2\)
and locations

\[
(z_A,z_B,z_C,z_D,z_E,z_F)
=\frac1{20}(0,20,37,57,74,94).
\tag{1}
\]

The five successive gaps are \(1,17/20,1,17/20,1\).
For a subset \(T\), write
\[
Q(T)=\sum_{i\in T}(z_i-\bar z_T)^2.
\]
At six points, the capacities are \(3,4\). At a proper subset of
size five they are \(2,3\), and at size four they are \(1,2\).

We prove
\[
\rho_q(X)=\frac{400}{289},
\qquad
\max_{S\subset X,\ 4\le |S|\le5}\rho_q(S)
\le \frac{3538}{2741}.
\tag{2}
\]

For the fixed Shannon negative binary entropy
\[
\varphi(t)=t\log t+(1-t)\log(1-t),
\]
use instead the exact rational locations
\[
t_i=\frac12+\frac{z_i-47/20}{100},
\qquad
(t_A,t_B,t_C,t_D,t_E,t_F)
=\frac1{2000}(953,973,990,1010,1027,1047).
\tag{3}
\]
Let \(a=997791/1000000\). The same curvature comparison applies to
every cell and every original-mass subset. It implies
\[
\rho_\varphi(X)\ge a\frac{400}{289}
>
\frac1a\frac{3538}{2741}
\ge
\max_{S\subset X,\ 4\le |S|\le5}\rho_\varphi(S).
\tag{4}
\]
Thus the six-state upper localization bound cannot be replaced by five,
even for equal masses and Shannon posteriors strictly inside a short
interval around \(1/2\). Equation (4) compares the original source with
every eligible proper subset, not merely with a selected quartet.

## 2. Elementary quadratic cell bounds

A pair at distance \(d\) costs \(d^2/2\). The minimum pair cost is
\[
q_{\min}=\frac{289}{800},
\]
attained by \(BC\) and \(DE\). Every nonadjacent pair of original states
has distance at least \(37/20\), hence cost at least \(1369/800\).

For three ordered points with gaps \(u,v\),
\[
Q=\frac23(u^2+uv+v^2).
\]
Each consecutive triple in (1) has gaps \(1,17/20\) in one order and
therefore cost \(343/200\). Any nonconsecutive triple has one gap at
least \(37/20\) and the other at least \(17/20\); monotonicity of the
displayed polynomial makes its cost strictly larger. Consequently
\[
\min_{|T|=3}Q(T)=\frac{343}{200}.
\tag{5}
\]

Any four selected points have each successive selected-point gap at
least \(17/20\). By the pairwise identity
\[
Q(T)=\frac1{|T|}\sum_{i<j,\ i,j\in T}(z_j-z_i)^2,
\]
their cost is at least that of four equally spaced points at spacing
\(17/20\), namely
\[
5(17/20)^2=\frac{289}{80}.
\tag{6}
\]
Adding points cannot decrease a cell's cost: the merge identity adds a
nonnegative Jensen cost. Hence (6) also bounds every cell with at least
four points.

## 3. Exact full-source price, including noncontiguous hierarchies

The flat optimum at capacity four uses exactly four cells. Its
nonsingleton types are one triple or two pairs. Equation (5) and the
minimum pair bound show
\[
\operatorname{OPT}_4(X)=2\frac{289}{800}=\frac{289}{400},
\]
attained by \(A\mid BC\mid DE\mid F\).

Consider every partition with at most three cells. For exactly three
cells its size pattern is \(4+1+1\), \(3+2+1\), or \(2+2+2\).

- A \(4+1+1\) partition costs at least \(289/80\).
- A \(3+2+1\) partition costs at least
  \[
  \frac{343}{200}+\frac{289}{800}=\frac{1661}{800}.
  \]
- A perfect matching different from \(AB\mid CD\mid EF\) has a
  nonadjacent pair, because the only perfect matching of the original
  six-vertex path is \(AB,CD,EF\). Its cost is at least
  \[
  \frac{1369+289+289}{800}=\frac{1947}{800}.
  \]
- A partition into at most two cells either has a cell with at least
  four points or has size pattern \(3+3\). Its cost is at least the
  smaller of \(289/80\) and \(2(343/200)\), both larger than \(1661/800\).

These are bounds on arbitrary cells, not only contiguous cells. Thus
the unique possible coarse partition below \(1661/800\) is
\(AB\mid CD\mid EF\), of cost \(3/2\), and
\[
\operatorname{OPT}_3(X)=\frac32.
\]

If a hierarchy uses any other coarse partition, its coarse ratio is
at least
\[
\frac{1661/800}{3/2}=\frac{1661}{1200}
>
\frac{400}{289},
\tag{7}
\]
because \(1661\cdot289-1200\cdot400=29>0\).
If its coarse partition is \(AB\mid CD\mid EF\), a refinement with at
most four cells leaves at least two of those pairs intact. Its fine
cost is at least one, so its fine ratio is at least \(400/289\).
Splitting any one outer pair achieves fine cost one and coarse cost
\(3/2\), proving the exact first equality in (2).

This exhausts all partitions with the allowed capacities and all their
possible refinements. No restriction to contiguous hierarchy cells was
made.

## 4. Every proper eligible subset

Four-point subsets have coarse capacity one, so their coarse partition
is compatible with a flat optimum at capacity two. Their prices are
exactly one.

Reflection \(z\mapsto47/10-z\) preserves all quadratic costs and maps
\(A\leftrightarrow F\), \(B\leftrightarrow E\), \(C\leftrightarrow D\).
It therefore suffices to treat deletion of \(A,B,C\).

The exact two-cell contiguous costs, ordered by the four possible cut
positions, are:

| Deleted state | First cut | Second cut | Third cut | Fourth cut |
|---|---:|---:|---:|---:|
| \(A\) | \(1769/400\) | \(1661/800\) | \(443/200\) | \(829/200\) |
| \(B\) | \(1769/400\) | \(2741/800\) | \(2809/600\) | \(1519/200\) |
| \(C\) | \(11819/1600\) | \(443/200\) | \(2809/600\) | \(13699/1600\) |

These follow directly from \(Q(T)=\sum z_i^2-(\sum z_i)^2/|T|\).
The scalar quadratic flat-contiguity lemma ensures these minima are
also the unrestricted flat minima. Its proof is supplied in
GENERAL_LOCALIZATION_PROOF.md, Section 0.

For capacity three on five points, the contiguous nonsingleton types
are a triple or two disjoint adjacent pairs. Every triple costs at least
\(343/200\) by (5). The three possible two-pair costs are:

| Deleted state | Pairs at gap indices \(1,3\) | Indices \(1,4\) | Indices \(2,4\) | Flat optimum |
|---|---:|---:|---:|---:|
| \(A\) | \(289/400\) | \(689/800\) | \(1\) | \(289/400\) |
| \(B\) | \(829/400\) | \(1769/800\) | \(1\) | \(1\) |
| \(C\) | \(689/800\) | \(1\) | \(1769/800\) | \(689/800\) |

Here the gap indices refer to the four gaps of the remaining ordered
five-point source, not to original-state indices.

After deleting \(A\), the coarse flat optimum \(BC\mid DEF\) is
refined by the fine flat optimum \(BC\mid DE\mid F\); the price is one.
After deleting \(C\), \(AB\mid DEF\) is refined by \(AB\mid DE\mid F\),
again giving price one.

After deleting \(B\), the two flat values are \(2741/800\) and one.
Use the feasible hierarchy
\[
A\mid CDEF
\quad\longrightarrow\quad
A\mid CD\mid EF.
\]
Its coarse cost is \(1769/400=3538/800\) and its fine cost is one, so
its price is \(3538/2741\). This proves an upper bound on the optimum,
which is all that the counterexample requires. Reflection covers the
other three deletions, proving the second assertion of (2).

## 5. Rigorous transfer to the fixed Shannon generator

Every point in (3), and every weighted mean of a nonempty subset, lies
in the interval \([953/2000,1047/2000]\). On this entire interval,
\[
4\le\varphi''(t)=\frac1{t(1-t)}
\le \frac4{1-(47/1000)^2}
=\frac4a.
\tag{8}
\]
Consequently \(\varphi(t)-2t^2\) and \((2/a)t^2-\varphi(t)\) are
convex there. Applying Jensen's inequality to each gives, for every
cell and hence every partition,
\[
2D_{t^2}\le D_\varphi\le\frac2a D_{t^2}.
\]
Translation does not affect quadratic Jensen costs, and the coordinate
scale in (3) is \(1/100\), so \(D_{t^2}=D_q/10000\). Therefore
\[
\frac1{5000}D_q(P)\le D_\varphi(P)
\le\frac1{5000a}D_q(P).
\tag{9}
\]

The same bounds hold after minimizing each flat cost. Dividing a
partition bound by the opposite flat bound gives, at both capacities,
\[
a\frac{D_q(P)}{\operatorname{OPT}_{q,k}}
\le
\frac{D_\varphi(P)}{\operatorname{OPT}_{\varphi,k}}
\le
\frac1a\frac{D_q(P)}{\operatorname{OPT}_{q,k}}.
\]
Taking the maximum over levels and then minimum over all unrestricted
hierarchies preserves both inequalities:
\[
a\rho_q(S)\le\rho_\varphi(S)\le a^{-1}\rho_q(S).
\tag{10}
\]
This holds uniformly for the full source and every original-mass subset.

Finally \(a>99/100\), and
\[
\left(\frac{99}{100}\right)^2\frac{400}{289}
=\frac{9801}{7225}
>
\frac{3538}{2741},
\]
because
\[
9801\cdot2741-3538\cdot7225=1302491>0.
\tag{11}
\]
Equations (2), (10), and (11) prove the strict Shannon separation (4).
No approximate logarithm evaluation or floating-point consistency check
is required.

## Interpretation and limits

This is a sharpness result for the number of original states needed in
pointwise domination at deficits \(3,2\). Together with the six-state
localization theorem it establishes that six is the smallest universal
support bound of this form. It does not identify the exact Shannon
price of this source, the maximal possible Shannon price, sharp bounds
for other deficits, or a new neural-network training algorithm.
All denominators here are Jensen excess risks. The reasoning does not
replace them by total conditional entropies.
