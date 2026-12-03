# Exact localization of adjacent-capacity hierarchy conflicts

P09-M1, 2026-10-25. Integrated proof, independently checked against the separate deficit-3 classification in `localization_draft.md`. The localization proof is analytical; the sharpness section below additionally supplies an exact finite certificate. This is not an originality claim.

## Statement

Write F_d(X)=min D(P) over all partitions with at most N−d nonempty cells. For 2≤r≤N−1 define

\[
\rho_{r,r-1}(X)=\min_{Q\text{ refines }P,\ |P|\le N-r,\ |Q|\le N-r+1}
\max\left\{\frac{D(P)}{F_r(X)},\frac{D(Q)}{F_{r-1}(X)}\right\}.
\]

Both levels belong to the same deterministic hierarchy; cells in this minimum are unrestricted. The source restriction S always retains the original masses and uses its own capacities |S|−r and |S|−r+1. A common normalization of all retained masses is harmless.

Let \(x_1<\cdots<x_N\) have positive weights \(p_i\), and let
\(\varphi\) be a twice continuously differentiable strictly convex generator
on an interval containing all locations. For a cell \(C\), put

\[
D(C)=\sum_{i\in C}p_i\varphi(x_i)
-\Big(\sum_{i\in C}p_i\Big)\varphi
 \left(\frac{\sum_{i\in C}p_ix_i}{\sum_{i\in C}p_i}\right).
\]

Fix an integer \(2\le r\le N-1\). Each flat partition optimum has a
contiguous representative, as proved in Section 0 below.
There are flat optimal partitions at capacities \(N-r\) and \(N-r+1\)
whose combined nonsingleton support has size at most \(2r\).

Consequently there is an original-mass subset \(S\), with

\[
r+1\le |S|\le\min(N,2r),
\]

whose flat optimum excess distortions at capacities \(|S|-r\) and

\(|S|-r+1\) are exactly the two corresponding full-source values.
Every unrestricted deterministic hierarchy on \(S\) lifts by exterior
singletons; therefore the full-source hierarchy price is at most the price
on \(S\). For \(r=3\), this proves the proposed \(4\)-through-\(6\)-point
domination. The complete proof follows.

The argument does not claim equality of the individual prices, contiguity
of hierarchy minimizers, or exact embedding of every small source into a
larger one.

## 0. Flat contiguity and exact capacities

Define the Bregman divergence
\[
d_\varphi(x,\mu)=\varphi(x)-\varphi(\mu)-\varphi'(\mu)(x-\mu).
\]
The cost of a cell is the weighted sum of its point divergences to its
weighted mean. For fixed candidate reports \(\mu<\nu\),
\[
d_\varphi(x,\mu)-d_\varphi(x,\nu)
=x[\varphi'(\nu)-\varphi'(\mu)]+
\{\mu\varphi'(\mu)-\varphi(\mu)
-\nu\varphi'(\nu)+\varphi(\nu)\},
\]
which is increasing in \(x\). Thus assigning each ordered point to a
closest report yields contiguous report cells, with ties broken in report
order. Duplicate reports may be treated as one report. Starting with any
flat optimum, fix its cell means, perform this reassignment, and refit
each resulting cell to its weighted mean. Neither step increases cost,
and the resulting nonempty cells are contiguous and number at most the
original capacity.

If fewer than the allowed \(k\le N\) cells remain, split any nonsingleton
interval into two nonempty intervals and refit. Their distinct ordered
means and strict convexity make this a strict cost reduction. Repeating
until exactly \(k\) cells contradicts original optimality unless there
were already \(k\) cells. Hence an optimum exists with exactly \(k\)
contiguous cells. This also equates the at-most and exact flat optima.

## 1. Monge inequality for interval Jensen costs

For positive masses \(a,b\), define

\[
J(a,x;b,y)=a\varphi(x)+b\varphi(y)
 -(a+b)\varphi\left(\frac{ax+by}{a+b}\right).
\]

Write \(z=(ax+by)/(a+b)\). For \(x\le y\),

\[
\partial_aJ=\varphi(x)-\varphi(z)-\varphi'(z)(x-z)\ge0,
\qquad
\partial_xJ=a[\varphi'(x)-\varphi'(z)]\le0.
\]

Thus increasing the mass of the left group or moving its location left
cannot decrease the merge cost with a fixed right group. Let \(A,B,C\)
be three consecutive nonempty blocks. Their means satisfy
\(\mu_A<\mu_B<\mu_C\). Adding \(A\) to \(B\) increases its mass and
decreases its mean, so

\[
J(m_A+m_B,\mu_{A\cup B};m_C,\mu_C)
\ge J(m_B,\mu_B;m_C,\mu_C).
\]

Expanding the two merge identities gives

\[
D(A\cup B)+D(B\cup C)
\le D(A\cup B\cup C)+D(B).
\tag{M}
\]

Empty outer blocks give equality. With boundary indices, put
\(w(u,v)=D(\{u+1,\ldots,v\})\), for \(u<v\).
Equation (M) is

\[
w(a,c)+w(b,d)\le w(a,d)+w(b,c),
\qquad a\le b<c\le d.
\tag{M'}
\]

## 2. Convexity in the number of cells

Let \(V_k\) be the minimum distortion of a contiguous partition into
exactly \(k\) nonempty cells. Then

\[
2V_k\le V_{k-1}+V_{k+1},\qquad 2\le k\le N-1.
\tag{C}
\]

Take optimal boundary paths
\(0=p_0<\cdots<p_{k-1}=N\) and
\(0=q_0<\cdots<q_{k+1}=N\).
Let \(i\) be the first index in \(\{0,\ldots,k-2\}\) such that
\(q_{i+2}\le p_{i+1}\). Such an index exists since
\(q_k<N=p_{k-1}\). For \(i=0\), \(p_i=0<q_{i+1}\); for \(i>0\),
minimality gives \(p_i<q_{i+1}\). Therefore

\[
p_i\le q_{i+1}<q_{i+2}\le p_{i+1}.
\]

Replace the nested path edges
\((p_i,p_{i+1})\) and \((q_{i+1},q_{i+2})\)
by the crossing edges
\((p_i,q_{i+2})\) and \((q_{i+1},p_{i+1})\), swapping suffixes.
The first new path uses \(i+1+(k-i-1)=k\) edges; the second uses
\((i+1)+1+(k-i-2)=k\). Both edges have positive length.
By (M'), the combined path cost does not increase. Each new path costs
at least \(V_k\), proving \(C\).

Equivalently, for a fixed source of \(L\) points, its optimal
deficit-cost function
\(f(s)=V_{L-s}\), \(0\le s\le L-1\), is discretely convex:

\[
\Delta(s):=f(s)-f(s-1)
\quad\text{is nondecreasing in }s.
\tag{D}
\]

## 3. Aligning allocation across union components

A contiguous partition of the ordered source is represented by its set
of removed adjacent boundaries. A partition with \(N-r\) cells has
exactly \(r\) removed edges of the path on \(N\) vertices.

Among all pairs of contiguous flat optima, choose one, with removed-edge
sets \(E,F\) of cardinalities \(r,r-1\), minimizing lexicographically

1. \(|E\cup F|\);
2. \(\sum_C|a_C-b_C|\), where \(C\) ranges over the nontrivial connected
   components of the path subgraph with edges \(E\cup F\), and
   \(a_C=|E\cap C|\), \(b_C=|F\cap C|\).

The candidate family is finite, so the choice exists. Every component
is an interval, and all internal adjacent edges of that interval belong
to \(E\cup F\).

Let \(f_C(s)\) be the local flat optimal distortion at deficit \(s\) on
the vertices of \(C\). The restrictions of the selected global optima
are local optima: replacing a restriction with a cheaper one at the same
deficit would improve the corresponding global flat optimum. Hence their
costs are \(f_C(a_C)\), \(f_C(b_C)\). By Section 2, each \(f_C\) has
nondecreasing increments \(\Delta_C\).

Suppose two components satisfy \(a_I>b_I\) and \(a_J<b_J\).
Transfer one coarse deficit from \(I\) to \(J\). The resulting allocation
is feasible, and coarse optimality implies

\[
\Delta_I(a_I)\le\Delta_J(a_J+1).
\]

Transfer one fine deficit from \(J\) to \(I\). Fine optimality implies

\[
\Delta_J(b_J)\le\Delta_I(b_I+1).
\]

Together with (D), these inequalities give

\[
\Delta_I(a_I)
\le\Delta_J(a_J+1)
\le\Delta_J(b_J)
\le\Delta_I(b_I+1)
\le\Delta_I(a_I).
\]

All inequalities are equalities. Perform the coarse transfer and choose
local contiguous optimal restrictions at the new counts. This preserves
global optimality. Every new removed edge is internal to an old union
component, hence belongs to the old \(E\cup F\). The new union is a
subset of the old union. If it is a proper subset, criterion 1 improves.
If it is unchanged, the component intervals are unchanged while
criterion 2 decreases by exactly \(2\). Both conclusions contradict the
lexicographic choice.

It follows that there cannot be both a positive and a negative
component difference. Since
\(\sum_C(a_C-b_C)=r-(r-1)=1\), all differences are nonnegative and
exactly one component, called \(C_*\), has difference \(1\).

For every other component \(C\), \(a_C=b_C\). If the two local
partitions differed, replace the coarse restriction by the fine one.
It has the same locally optimal cost and deficit, and removes at least
one edge from the union (equal cardinality but unequal edge sets).
This contradicts criterion 1. Thus the partitions coincide on every
component other than \(C_*\).

## 4. Support count and exact flat denominators

Write \(a_*=a_{C_*}\), \(b_*=a_*-1\). The active union component has
at most \(a_*+b_*=2a_*-1\) edges and hence at most \(2a_*\) vertices.

On a common component, the identical removed-edge set is connected,
so it is one merged interval with \(a_C\ge1\) edges and
\(a_C+1\le2a_C\) vertices. Therefore the union \(S\) of the nontrivial
component vertex sets satisfies

\[
|S|\le2a_*+\sum_{C\ne C_*}2a_C=2r.
\]

All outside states are singletons at both selected optima. Restricting
the selected partitions to \(S\) gives feasible partitions with deficits

\(r,r-1\) and exactly the original distortion values. Conversely, any
partition on \(S\) at either corresponding capacity lifts to the full
source by singleton extension, without changing its excess distortion.
This proves equality of both flat optimum values. In particular
\(|S|\ge r+1\), since the coarse restricted partition has at least one
cell.

Every two-level hierarchy on \(S\), including hierarchies with
noncontiguous cells, lifts by the same extension and preserves nesting,
capacity, numerator, and both exact denominators. Strict convexity and
distinct locations make the two denominators positive for \(r\ge2\).
Thus taking the minimum over unrestricted restricted hierarchies proves
the stated hierarchy-price domination.

## Audit points

- Flat scalar-Bregman contiguity is proved in Section 0 rather than assumed.
- Exact capacities suffice because a non-singleton cell containing
  distinct positive-weight locations can be split with a strict decrease
  in distortion; thus each at-most-capacity flat optimum uses all cells.
- The hierarchy-price lift itself does not require contiguous hierarchies
  or any simultaneous-optimum assertion.
- All local sources keep their original masses. Common normalization
  scales every distortion by the same factor and preserves every ratio.
- For Shannon log loss, \(D\) is excess conditional entropy, so exterior
  singleton distortion is zero. The statement is not a theorem with
  total conditional entropy in the denominators.

## 5. Six states are necessary even for fixed Shannon entropy

The six-state conclusion for r=3 cannot be replaced by five states. This is a statement about hierarchy **prices**, not just the size needed to preserve a chosen flat optimizer.

Take six equally weighted states with posterior probabilities

\[
(t_A,t_B,t_C,t_D,t_E,t_F)
=\frac1{2000}(953,973,990,1010,1027,1047).
\tag{S}
\]

Weights may all be 1 or all be 1/6. Let phi(t)=t log t+(1−t)log(1−t). Then

\[
\rho_{3,2}^{\phi}(X)\ \ge\ \frac{997791}{722500},
\qquad
\max_{S\subset X,\ 4\le |S|\le5}\rho_{3,2}^{\phi}(S)
\ \le\ \frac{3538000000}{2734945131}.
\tag{S1}
\]

The first bound is strictly larger; their exact difference is

\[
\frac{172698637205621}{1975997857147500}>0.
\tag{S2}
\]

Thus the proposed six-state domination is true, and six is the smallest uniform subset-size cap for this pointwise retained-mass statement.

### Quadratic certificate underlying (S1)

Use the auxiliary quadratic generator psi(z)=z² and equal masses at

\[
z=(0,1,37/20,57/20,37/10,47/10).
\]

For a cell C its cost is exactly sum_{i in C}(z_i−mean_C z)². The following table uses all partitions and all compatible two-level hierarchies, without a contiguity restriction.

| Source | F_3 | F_2 | rho_{3,2} |
|---|---:|---:|---:|
| ABCDEF | 3/2 | 289/400 | 400/289 |
| omit A or F | 1661/800 | 289/400 | 1 |
| omit B or E | 2741/800 | 1 | 3538/2741 |
| omit C or D | 443/200 | 689/800 | 1 |
| any four-state subset | positive | positive | 1 |

Here is an analytic certificate sufficient for the strict comparison, independent of the program. Write x=17/20. A pair at distance h costs h²/2. Every triple has both ordered gaps at least x and at least one gap at least 1, so its cost is at least 2(1+x+x²)/3=343/200. Thus the fine full-source optimum is x²=289/400, attained by BC and DE. The coarse partition P*=AB|CD|EF costs 3/2. Every other coarse partition with exactly three cells costs at least T=1661/800:

- A triple plus a pair costs at least 343/200+289/800=T.
- A nonstandard perfect matching has a nonadjacent pair of distance at least 1+x; its two remaining pairs have distances at least x. Its cost is at least (1+x)²/2+x²=1947/800>T.
- A cell with four or more states costs at least 5x²=289/80>T. Indeed, for m points separated by at least x, D=(1/m)sum_{i<j}(z_i−z_j)²≥x²m(m²−1)/12, whose m≥4 minimum is 5x².

These are all deficit-three types. P* can refine once by splitting a pair, giving minimum fine cost 1 and price 400/289. Every competing coarse partition has normalized cost at least 1661/1200, which exceeds 400/289 by exactly 29/346800. Hence the full-source price is exactly 400/289.

For five-state restrictions, flat contiguity reduces the coarse optimum to four single cuts. In left-to-right cut order their exact costs are

\[
\begin{array}{c|rrrr}
\text{omit }A &1769/400&1661/800&443/200&829/200\\
\text{omit }B &1769/400&2741/800&2809/600&1519/200\\
\text{omit }C &11819/1600&443/200&2809/600&13699/1600.
\end{array}
\]

Reflection gives the other three restrictions. Every fine partition consists of a triple or two pairs; the triple lower bound above is larger than each candidate fine value. Enumerating the disjoint adjacent pairs gives minima 289/400, 1, and 689/800 respectively. Upon omitting A, the nested pair BC|DEF and BC|DE|F attains both optima. Upon omitting C, AB|DEF and AB|DE|F does the same. Upon omitting B, use A|CDEF and A|CD|EF: its coarse cost is 1769/400 and its fine cost is 1, giving price at most 3538/2741. This upper bound suffices; no optimality assertion about that hierarchy is needed for the Shannon separation. For four states the coarse capacity is one, so a fine optimum always nests it.

As an independent finite verification, `certify_sharpness.py` uses a recursive Bell-partition generator to enumerate all partitions, filters coarse and fine cell counts and tests refinement by set containment. Every cost and comparison is a Python `Fraction`. It also verifies equality for the two nontrivial five-state prices displayed in the table. `sharpness_certificate.json` saves every compatible pair and its rational score: 390 on the full source, 75 for each of six five-state restrictions, and seven for each of fifteen four-state restrictions, totaling 945.

Completeness is elementary. In the recursive partition generator, the least remaining element is either a singleton or is inserted into exactly one block of a unique partition of the remaining elements. These cases are disjoint and exhaustive. Refinement is exactly the condition that every fine block is contained in a coarse block. At the adjacent exact capacities a fine partition is one binary split of a coarse partition, but the certificate does not rely on the diagnostic runner's special block-type enumerator.

The at-most convention introduces no missing competitors: first refine the fine partition inside its coarse cells to exactly N−2 cells; then split coarse cells along unions of fine cells until N−3 coarse cells are reached. Each step preserves nesting and weakly lowers both relevant costs. Therefore the finite exact-capacity minimum equals the at-most-capacity minimum.

### Analytic transfer to Shannon; no floating logarithms

The transformation from z to (S) is t=1/2+(z−47/20)/100. Throughout the convex hull of these posteriors,

\[
4\le\phi''(t)\le4\kappa,
\qquad\kappa=\frac{1000000}{997791}.
\]

Let g(z)=phi(1/2+(z−47/20)/100). Then g'' lies between 4/10000 and 4kappa/10000. Both g−(2/10000)psi and (2kappa/10000)psi−g are convex. Applying Jensen to each proves for **every** cell, hence every partition on every retained subset,

\[
\frac{2}{10000}D_{\psi}(P)
\le D_{\phi}(P)
\le\frac{2\kappa}{10000}D_{\psi}(P).
\]

The same inequalities hold for each flat optimum. Taking the min-max over arbitrary compatible hierarchies gives

\[
\kappa^{-1}\rho^{\psi}_{3,2}(S)
\le\rho^{\phi}_{3,2}(S)
\le\kappa\rho^{\psi}_{3,2}(S)
\]

for the full source and every subset. Substituting the exact quadratic table proves (S1)–(S2). No decimal logarithm, floating minimum or numerical error assumption enters the strict Shannon comparison.

## 6. Known tools, actual increment, and remaining boundary

Weighted one-dimensional Bregman quantization and interval flat optima are established: see Nielsen–Nock, [§§2.5–3 and Lemma 2](https://arxiv.org/pdf/1403.2485). The interval Monge property is also established; see Grønlund et al., [§4.1.1, Lemma 4](https://cs.au.dk/~larsen/papers/1dkmeans.pdf). The link-count convexity and path-swap argument used in Section 2 are classical Monge machinery, explicitly treated by Aggarwal–Schieber–Tokuyama, [§2, Lemmas 4 and 6, Corollary 7](https://link.springer.com/content/pdf/10.1007/BF02574380.pdf). They are proved here to expose the assumptions, not claimed as new.

The increment of this batch is the exact original-state support localization deduced by the component exchange argument, together with a fixed-Shannon example showing that six is necessary at deficits 3/2. The source reading in `SOURCES.md` is bounded and does not certify priority of this deduction or the example.

This result concerns adjacent capacities and a fixed coarse deficit r. It does not give the sharp numerical Shannon hierarchy envelope, equality of individual source prices with a selected restriction, a full multi-level hierarchy theorem, or a training/width theorem for unrestricted neural networks. The 2r cap for general r is an upper bound; this batch proves its optimality only for r=3. The next concrete question is the six-state Shannon extremal price under a source-mass floor, now that source-size localization and its minimality are resolved.
