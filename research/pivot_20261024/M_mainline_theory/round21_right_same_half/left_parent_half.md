# M21: a cheap-45 two-parent bridge

Pure analytic contribution; numerical usage is zero. QUESTION.md and the
current protocol were read. Only this round is written. The initial scope
was x4<=1/2, but the main lemma below needs no midpoint assumption. Its
construction and directional entropy calculation have been independently
checked against the root agent's proposed bridge. No claim of a new global
theorem is made in this auxiliary note.

Use the original six ordered means and positive masses, mi>=gamma,
L=log(1/gamma), ell=L+1, c0=2 log 2, v=U5>0. Let s>=2 be an actual
uniform witness threshold and set lambda=U4/v, p=U2/v. The actual
right parent and matching third layer are

    P2=1234|56,       P3=12|34|56,
    R(P2)<=s U2,     R(P3)<=s U3,     rho23<=s v.

All risks, including rho, are TOTAL risks and use the true unrestricted
flat denominators. Write ai=mi xi and zi=mi(1-xi).

## 1. Directional merge increments, including endpoints

For two ordered aggregates A,B with xA<=xB, define

    J(A,B)=R(AB)-R(A)-R(B)>=0.

If their masses are MA,MB and M=MA+MB, then

    J(A,B)<= ZA [1+log(M/MA)],
    J(A,B)<= AB [1+log(M/MB)],                         (1)

where ZA=MA(1-xA) and AB=MB xB; the second notation AB here is a
label mass, not the aggregate union. In the applications below we write
the latter quantity as aB to avoid that ambiguity. Since each aggregate
contains an original atom, MA,MB>=gamma and M<=1. Consequently

    J(A,B)<=ell min(ZA,aB).                           (2)

For completeness, take qA=1-xA>=qB=1-xB and w=MA/M. With qB fixed,
let

    j(u)=M h(wu+(1-w)qB)-MA h(u)-MB h(qB).

Then j(qB)=0 and, for interior u,

    j'(u)=MA log[u(1-wu-(1-w)qB)/((wu+(1-w)qB)(1-u))]
          <= MA [log(M/MA)-log(1-u)].

Integrating from qB to qA, and using

    integral_0^q -log(1-u) du=q+(1-q)log(1-q)<=q,

proves the first inequality in (1). Interchange the labels and the
aggregate roles to obtain the second. The endpoint integrals are finite;
continuity includes qA=1, qB=0, equal means, and zero relevant label mass.
No lower bound on a posterior or on a label mass has been used.

## 2. Two actual coarse ancestors paid by cheap45

Suppose additionally

    rho45<=s U4.                                     (3)

The actual fourth layer

    Q4=1|23|45|6

has exact risk H0+d23+d45=rho23+d45<=s v+s U4<=2s U4.
It refines the third layer

    Q3=123|45|6,

and is refined by S23, the exact five-cell partition retaining only 23.
Both

    C3=123|456,       C5=12345|6

are genuine two-cell ancestors of Q3. Thus there are two complete chains

    Cj -> Q3 -> Q4 -> S23,             j=3,5.         (4)

Fix r>=4 and q=r-1. If

    R123<=q s U3,                                    (5)

then R(Q3)=R123+R45+H6<=q s U3+rho45<=r s U3. The last
three ratios of either chain in (4) are therefore at most

    r s,       2s,       s.                          (6)

In particular, under tau>r s, both coarse risks must exceed r s U2.
This conclusion is about two tested full chains; it does not assume
that either replacement coarse parent was an actual low-price witness.

Relative to the original actual right parent, the exact differences are

    R(C3)-R(P2)=J(4,56)-J(123,4)<=ell z4,
    R(C5)-R(P2)=J(1234,5)-J(5,6)<=ell a5.           (7)

Equations (6), (7) and R(P2)<=s U2 imply

    z4>q s U2/ell,       a5>q s U2/ell.              (8)

For F(a,b)=(a+b)log(a+b)-a log a-b log b, monotonicity gives

    R45=F(z4+z5,a4+a5)>=F(z4,a5)
       >=c0 min(z4,a5).                              (9)

The last inequality follows by replacing both arguments by their
minimum, since F(u,u)=c0 u. Combining (3), (8), (9) yields the finite
necessary condition

    tau>r s and (5)  ==>  ell>c0 (r-1) U2/U4.       (10)

This proof is valid for every ordered source, including ties and pure
posteriors. In a failure case the needed positive label masses follow
from (8); they were not assumed. In particular it never asserts that
the total zero-label mass of 3456 is controlled by H0.

## 3. Combining with the actual right-parent product chain

The accepted M20 entropy product, applied to aggregates 1,23,4, supplies
one E in {123,234} with

    RE<=s sqrt(v U2),       rhoE<=v+s sqrt(v U2).

The complete chain with original P2, third E|remaining atom|56,
fourth E|remaining atom|5|6, and fine S23 has third risk rhoE+d56.
Since d56<=s U3, it proves, with no midpoint or middle-shape restriction,

    tau/s<=1+1/(s lambda)+sqrt(p)/lambda.             (11)

Consequently tau>r s, r>=4, forces

    p>(r-2)^2 lambda^2.                              (12)

Combining (10) with (12) and lambda>=1 gives

    ell>c0 (r-1)(r-2)^2 lambda>r^3/8.               (13)

The constant is deliberately loose. If Q3=123|45|6 is itself an actual
third witness of price s, condition (5) holds automatically. Thus the
formerly residual B1/C1 configurations have a cubic obstruction without
any posterior-half assumption. The same conclusion applies to a
constructed Q3 whenever (5) is verified. It does not automatically cover
the complementary case R123>(r-1)s U3.

## 4. The entire x5<=1/2 part of the six residual interfaces

This is a separate simple coarse-ancestor argument, proposed by the
root agent and checked here. Every one of the six M20 residual
interfaces has an actual third layer ending in singleton 6, and its
actual fourth layer contains 45 inside a cell. Thus rho45<=s U4,
and the actual fourth layer can be refined to S45. The common coarse
ancestor C5=12345|6 gives a real chain

    C5 -> actual S3 -> actual S4 -> S45.

Its last three ratios are at most s,s,s lambda. If lambda<=r and
tau>r s, then R(C5)>r s U2. When x5<=1/2, all atoms in 12345
are in the left half. With A=sum_{i<=5} ai, the original-mass entropy
envelope and half-chord bound give

    R(C5)<=H0+ell A<=v+ell v/c0.

Therefore ell>c0(r s p-1); equation (12) makes this a cubic
obstruction. If lambda>r instead, (12) and the universal half-partition
bound p<=1+ell/c0<=2ell already give ell>r^4/8 for r>=4.
Hence this part of all six residual interfaces is closed independently
of the last atom's half, and no right-half bound for atom 3 is invoked.

The remaining 15 interval interfaces use the already stated M20
constant-chain constructions, which have no midpoint assumption.
The affordable matching-middle branch is separately handled by the
new fourth-root argument in affordable.md. This paragraph records
the coverage dependencies, rather than re-proving all old interfaces.

## 5. A supplementary synchronous move

For a matching fourth refinement Q4 with R(Q4)<=2s U4, synchronously
move atom 3 into the cell containing atom 2 at the third and fourth
levels, keeping the original right P2 unchanged. The new third layer
is 123|4|56. The fourth is either 123|4|5|6 or 1|23|4|56,
and fine S23 refines both. If atom 3 was a singleton of Q4, its removal
temporarily leaves three cells; splitting 123 into 1|23 restores the
fourth cell with no risk increase and preserves the new third layer.

For a recipient A containing 2 at either layer, xA<=x3 and

    R(A union {3})<=(1+a3/aA) R(A),

because h(x)/x is decreasing. Thus, when a2>0, the four prices are
bounded by

    s,       (1+a3/a2)s,       2(1+a3/a2)s,       s.

If a2=a3=0 the moved cells are pure zero and no risk increase occurs.
In particular a3<=a2 gives a complete chain of price at most4s.
This is a valid additive/ratio interface, but the stronger affordable
fourth-root theorem makes it unnecessary for the current closure.
It must not be carried into a costly-middle case without a fourth
budget: the condition on Q4 is essential.

## Scope and current role

The new two-parent bridge is genuinely independent of the half of
atom 4. The same-half prefix argument closes x5<=1/2 for all six
residual shapes. For x4<=1/2<x5, the bridge closes the cases with
an affordable constructed third layer 123|45|6. The complementary
high-R123 cases are now closed by crossing_four.md and THEORY.md,
using the U3-scale obstruction and the product bound.
No faster counterexample, sharp rate, global G6 bound,
or right-class matching lower bound is claimed here. All statements
above keep the original masses, actual Uk, and same-source T.

Numerical evaluations and numerical runtime: zero.
