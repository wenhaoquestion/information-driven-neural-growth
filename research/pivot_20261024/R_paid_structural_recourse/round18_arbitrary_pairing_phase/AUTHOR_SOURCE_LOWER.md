# R18 participating-author source constraint and lower-route disposition

Status: stable first author write; pure analytic; not independent review.
The frozen positive and negative endpoints are not established by this note.
This note proves a necessary restriction on true source geometry which is
absent from a free weighted-path model. It may be used as an auxiliary lemma;
it is not needed if the separate arbitrary-weight positive construction closes.

## 1. Frozen source, scope, and notation

Use the original uniform source, with strictly ordered interior binary
posteriors x_1<...<x_N and original masses 1/N. Write

    F(x) = x log x + (1-x) log(1-x) = -h(x),
    g(a,b) = F(a)+F(b)-2F((a+b)/2),
    T(a,b,c) = F(a)+F(b)+F(c)-3F((a+b+c)/3).

Thus w_i=g(x_i,x_(i+1))/N is exactly the frozen adjacent-pair excess, and
T/N is the original excess of a three-atom cell. All logarithms are natural.
Neither H0 nor the original U_k is replaced by matching-only excess.

Let

    kappa = log(3)/log(2),
    Kappa = 2 / (sqrt(2/kappa)-1)^2.

Then 4/3<kappa<8/5<2 and Kappa<200. These are analytic inequalities:
3^3>2^4 and 3^5<2^8; also 2/kappa>5/4>(11/10)^2.

The main conclusion is local and applies whenever an original exact optimum
contains two adjacent two-atom cells. It does not require symmetry, convexity,
monotonicity of adjacent pair costs, a lower entropy bound, or any distance
from posterior endpoints.

## 2. Scalar repeated-endpoint entropy contraction

For positive u,v define

    phi(u,v) = u log u + v log v - (u+v) log((u+v)/2),
    psi(u,v,v) = u log u + 2v log v - (u+2v) log((u+2v)/3).

Claim:

    psi(u,v,v) <= kappa phi(u,v).                         (2.1)

Proof. Homogeneity reduces this to u/v=t>0. Put

    P(t)=t log t-(t+1)log((t+1)/2),
    Q(t)=t log t-(t+2)log((t+2)/3),
    A(t)=kappa P(t)-Q(t).

Here A(1)=A'(1)=0, and

    A''(t) = ((kappa-2)t+2kappa-2) / [t(t+1)(t+2)].

Its numerator has its unique zero at

    t_* = 2(kappa-1)/(2-kappa) > 1.

Thus A'' is positive below t_* and negative above it. Also

    lim_(t->infinity) A'(t) = kappa log 2-log 3=0.

For t>=t_*, A' decreases to zero and hence is nonnegative. For
1<=t<=t_*, A' increases from zero and hence is nonnegative. For 0<t<1,
A'<0, since A''>0 and A'(1)=0. In all cases A(t)>=A(1)=0. This proves
(2.1). Swapping the names u and v covers the other repeated endpoint.

Apply (2.1) separately to the success and failure coordinates of Bernoulli
posteriors. It follows that

    T(a,b,b) <= kappa g(a,b),
    T(a,a,b) <= kappa g(a,b).                            (2.2)

This is a true binary-entropy inequality, not a generic assertion for an
arbitrary convex loss.

## 3. Triple-span contraction and a self-contained pair metric

The scalar function

    J(u_1,u_2,u_3)
       = sum_j u_j log u_j - S log(S/3),  S=sum_j u_j,

is jointly convex on positive coordinates. Its Hessian quadratic form is

    sum_j z_j^2/u_j - (sum_j z_j)^2/S >= 0

by Cauchy-Schwarz. Therefore T(a,b,c), obtained by adding J on the success
coordinates and J on the failure coordinates, is jointly convex in a,b,c.

For a<b<c put theta=(b-a)/(c-a). The vector (a,b,c) is the convex
combination

    (1-theta)(a,a,c)+theta(a,c,c).

By convexity and (2.2),

    T(a,b,c) <= kappa g(a,c).                           (3.1)

For completeness, the square root of g satisfies its triangle inequality
without importing an unproved metric theorem. The scalar identity

    phi(u,v) = integral_0^infinity
                 [exp(-ut/2)-exp(-vt/2)]^2 / t^2 dt    (3.2)

holds for positive u,v. The integral converges at both ends. To check the
identity, fix v and differentiate twice with respect to u: both sides have
second derivative 1/u-1/(u+v), and both the value and first derivative
vanish at u=v. Differentiation is justified on each compact positive
u-interval by the exponential bound and the cancellation at zero.

Now

    g(a,b)=phi(a,b)+phi(1-a,1-b).

Formula (3.2) identifies g with a squared L2 distance: take the two
coordinates exp(-at/2) and exp(-(1-a)t/2), subtract those of any fixed
interior reference posterior, and use measure dt/t^2. The differences are
in L2 even though the unsubtracted coordinate maps need not be. The L2
triangle inequality gives

    sqrt(g(a,c)) <= sqrt(g(a,b))+sqrt(g(b,c)).          (3.3)

Combining (3.1) and (3.3),

    T(a,b,c) <= kappa [sqrt(g(a,b))+sqrt(g(b,c))]^2.    (3.4)

## 4. Necessary restriction at two adjacent optimal pairs

Suppose an original exact optimum, at any capacity, contains the two
consecutive cells

    {i,i+1} | {i+2,i+3}.

Put a=x_i, b=x_(i+1), c=x_(i+2), d=x_(i+3), and

    A=g(a,b), B=g(b,c), C=g(c,d), V=A+C.

Replacing these two cells by either

    {i,i+1,i+2} | {i+3},
    {i} | {i+1,i+2,i+3}

preserves the original number of cells and leaves every other cell
unchanged. Both are legal competitors for the original unrestricted
at-most U_k. Original exact optimality therefore implies

    V <= T(a,b,c),      V <= T(b,c,d).                 (4.1)

Using (3.4), summing (4.1), and applying sqrt(A)+sqrt(C)<=sqrt(2V),

    2V <= kappa[V+2B+2sqrt(B)(sqrt(A)+sqrt(C))]
       <= kappa[V+2B+2sqrt(2BV)]
       =  kappa V[1+sqrt(2B/V)]^2.

Strict posterior order ensures V>0. Hence

    A+C <= Kappa B < 200 B.                           (4.2)

Dividing by the original N yields the source-level constraint

    w_i+w_(i+2) <= Kappa w_(i+1) < 200 w_(i+1).       (4.3)

The first non-strict inequality is the stated theorem; the strict coarse
bound follows from Kappa<200 and w_(i+1)>0. This is a necessary condition,
not a sufficient characterization of original optimality.

The argument depends on actual triple-cell competitors. It would be
invalid to replace the original U_k by the optimum over matchings before
making comparison (4.1), because those competitors would disappear.

## 5. What the frozen minimal capacity forces, including odd N

For N=2L, the frozen k0=L representative has L cells and covers 2L atoms
with cells of size at most two. Consequently every cell has size two,
and the only possible continuous representative is

    12 | 34 | ... | (2L-1,2L).

Applying (4.3) to each adjacent pair of its cells gives, for every
j=1,...,L-1,

    w_(2j-1)+w_(2j+1) <= Kappa w_(2j) < 200w_(2j).    (5.1)

This uses exactly the newly included even-N start, N=2L+2 with
k0=L+1, as well after renaming L. No first stage is discarded.

For N=2L+1, k0=L+1. A singleton/pair representative has exactly L
pairs and one singleton. Its singleton index must be s=2r+1 for some
0<=r<=L; the selected pair edges are

    1,3,...,2r-1     and     2r+2,2r+4,...,2L.

At least one such s exists by the frozen original-optimum premise.
Within each of these two runs, (4.3) applies to each two neighboring
pair cells. No corresponding bound is asserted across the singleton.
Thus the odd-N conclusion is an existential choice of one such
two-run pattern whose internal adjacent pairs satisfy (4.3), not a
universal fixed parity and not permission to delete the singleton.

At larger capacities the same local theorem applies to every two
neighboring pair cells in any chosen original exact representative.
The theorem alone does not control the numerous regions separated by
singletons, does not prove compatibility across capacities, and does
not produce a physical E/S history.

## 6. Lower-route disposition and failures retained

No true-source family satisfying all frozen premises, and no divergent
lower bound for the frozen nu(D,epsilon), has been obtained here.

1. A free weighted-path construction can prescribe two expensive outer
   pair edges with an arbitrarily cheap middle edge. If those outer
   pairs are both forced into the even-N k0 representative, (4.3)
   rules out the construction as a member of the frozen source class.
   Realizing edge weights alone does not solve this: the actual
   triple+singleton competitors must still be beaten for the original
   U_k. This closes that unchecked transfer, not every possible lower
   construction.
2. The constraints above are necessary only. They do not prove that
   every edge sequence satisfying them comes from binary posteriors,
   that its matchings attain all original U_k, or that it produces a
   difficult optimal-history problem.
3. A switching obstruction for exact matchings starting from one exact
   k0 state would not be the frozen negative endpoint. The frozen
   infimum also ranges over all inherited qualified approximate k0
   states, approximate outputs with larger cells, and every original
   complete history. No lower statement here silently removes any
   of those quantifiers.
4. The scalar repeated-endpoint factor is specific to u log u and its
   Bernoulli sum. A generic convex Jensen functional can have factor
   arbitrarily close to 2, so substituting a generic convexity claim
   would lose the strict gap needed by (4.2). Joint convexity alone
   supplies (3.1) only after the proved contraction (2.1).
5. No conclusions about M, J, transient risks, resident objects, or
   exact complete-class nonemptiness follow from this local necessary
   condition. In particular, the local repartition competitors in
   (4.1) are variational comparisons, not purported free physical
   transitions.

After notice of the separate authors' prospective arbitrary-weight
positive construction, no further lower-family search was undertaken.
That notice is not used as a proof or an accepted endpoint in this note.

## 7. Bounded source bindings and resource statement

Scientific source files read in full, all under
research/pivot_20261024/R_paid_structural_recourse/:

1. round18_arbitrary_pairing_phase/QUESTION.md
2. round18_arbitrary_pairing_phase/OPERATION_PROTOCOL.md
3. round18_arbitrary_pairing_phase/QUALITY_ADDENDUM.md
4. round18_arbitrary_pairing_phase/DISPATCH.json
5. round18_arbitrary_pairing_phase/DISPATCH_MESSAGE.md
6. round17_uniform_arbitrary_geometry/COORDINATOR_ACCEPTANCE.json
7. round17_uniform_arbitrary_geometry/COORDINATOR_ACCEPTANCE.md

No earlier scientific author note, unrelated round, M68 file, external
source, or another chat was used. The new inequalities above are proved
in this note; the R17 tail bound and conditional suffix are read-only
accepted context and are not reproved or promoted to new results.

Administrative actions: checked the specified live STOP.json path before
work and again immediately before this write; it was absent. Initial
read-only path discovery included shallow inventories, an absent root
AGENTS.md check, one absent guessed R17 directory, and a CONTROL.json
read whose tool output was truncated. The latter was only an initial
continuation-state check and supplied no scientific premise. No global
or frozen file was changed. This author writes only this file; the root
author is responsible for preserving the actual first-write bytes and
the eventual unique independent review.

Scientific numerical runs, scientific candidate evaluations, scientific
enumeration/scans, simulation, training, external search, installs, paid
services, and uploads are all zero. The derivation is analytic and does
not assert a finite-precision algorithm. File reads, algebraic reasoning,
document production, and administrative byte/hash operations remain
separate from M, J, source-evaluation complexity, route selection,
physical risk reports, token storage, and routing/logging costs. There
is no claim that any of those separate resources is free or bounded by
the necessary source inequality.
