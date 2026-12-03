# Adjacent-deficit localization: analytical proof draft

Authoring subagent: `m1_conflict_math`. No numerical computation was used.
This is an internally derived mathematical argument, not an originality claim.

## Statement

Let \(x_1<\cdots<x_N\) have positive weights \(p_i\), and let
\(\varphi\) be a twice continuously differentiable strictly convex generator
on an interval containing all locations. For a cell \(C\), put

\[
D\(C\)=\sum_{i\in C}p_i\varphi(x_i)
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
domination, provided each lemma below is accepted.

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
\le D(A\cup B\cup C)+D\(B\).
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

Let (f_C(s)\) be the local flat optimal distortion at deficit \(s\) on
the vertices of \(C\). The restrictions of the selected global optima
are local optima: replacing a restriction with a cheaper one at the same
deficit would improve the corresponding global flat optimum. Hence their
costs are (f_C(a_C)\), (f_C(b_C)\). By Section 2, each \(f_C\) has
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
