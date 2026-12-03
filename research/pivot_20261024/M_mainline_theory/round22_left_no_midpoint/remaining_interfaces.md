# M22: a midpoint-free internal-pair product bridge

Pure analytic note. QUESTION.md and protocol.md were read first. Only
round22_left_no_midpoint is written; numerical usage and runtime are zero.
The following is a new complete-chain lemma for the actual left parent.
It does not use the unavailable right-parent budget R1234<=sU2.

## 1. Actual assumptions and notation

Let s>=2, v=U5>0, lambda=U4/v and p=U2/v. Keep the actual certificates

    P2=12|3456,          R(P2)<=s U2,
    P3=12|34|56,        R(P3)<=s U3.

No midpoint restriction is imposed. All Uk are the original unrestricted
TOTAL flat minima; all chains below are deterministic partitions of the
original six indivisible states. The original cheap boundary pair23 is
not needed for the lemma itself; it is used by the coarse-failure
interfaces to which the lemma can be attached.

Suppose an original pair e contained in {3,4,5,6} obeys

    rho_e=H0+d_e<=s U4.                              (1)

The interval cases of immediate interest are e=34,45,56. In fact the
argument permits any internal pair e: after forming its aggregate, order
the three resulting aggregates by their means. Noncontiguous output
cells are allowed in the problem.

## 2. Product construction inside the actual four-atom parent

Compress e to one aggregate and leave the other two atoms of 3456
separate. Denote the resulting three aggregates, in mean order, by
A,B,C. Their intrinsic TOTAL input entropy is

    H*=R(A)+R(B)+R(C)
      =sum_{i=3}^6 Hi+d_e<=rho_e<=s U4.              (2)

Their merged risk is R3456<=R(P2)<=s U2. The accepted M20 ordered
three-aggregate product lemma therefore gives

    R(AB) R(BC)<=H* R3456<=s^2 U2 U4.               (3)

Choose AB or BC with risk at most s sqrt(U2 U4), and let D1,D2
be the resulting two-cell partition of 3456. This is a coarsening
of the three aggregates, so it never splits the retained pair e.
Its original-state cells are nonempty, including at endpoint or equal
means. Define the exact four-cell partition

    Q4=1|2|D1|D2.

If, for example, AB was merged, its exact risk is

    R(Q4)=H1+H2+R(AB)+R(C)
          =rho_e+[R(AB)-R(A)-R(B)].                 (4)

Consequently

    R(Q4)<=rho_e+s sqrt(U2 U4)
           <=s U4+s sqrt(U2 U4).                   (5)

The unmerged aggregate may itself be e. Thus the safe baseline in
(5) is rho_e, not H0 or v. Replacing it by v without an additional
argument would be an incorrect total-risk bound.

## 3. One complete chain and all four actual ratios

Let Q3=12|D1|D2, and let S_e be the exact five-cell partition that
retains e and splits every other original atom. Then

    P2 -> Q3 -> Q4 -> S_e                            (6)

is a single exact 2/3/4/5 chain. Its third risk is exactly

    R(Q3)=R(Q4)+d12.

The actual matching certificate, not a flat or rearranged substitute,
gives d12<=R(P3)<=s U3. Therefore the four ratios in (6) are at most

    s,
    s+s (U4/U3) [1+sqrt(p/lambda)],
    s [1+sqrt(p/lambda)],
    s lambda.                                      (7)

Since U3>=U4, this proves

    tau/s <= max{lambda, 2+sqrt(p/lambda)}.           (8)

The additive one at the third level is retained: the fourth-level
estimate alone cannot be substituted for the third. No layers from
different candidate chains have been combined.

More generally, if only rho_e<=a s U4 is known, the same construction
gives tau/s<=max{a lambda, 1+a+sqrt(a p/lambda)}. No source-dependent
a is absorbed into an absolute constant here.

## 4. Finite high-price consequence and an actual closure

Let r>=4. If tau>r s and lambda<=r, (8) implies

    p>(r-2)^2 lambda.                               (9)

The endpoint lambda=r is included: the fine ratio in (7) is at most
the tested threshold r s, so it cannot explain strict whole-chain
failure.

For the actual crossing-I third witness

    S3=1|23|456

with S4 either 1|23|45|6 or 1|23|4|56 at price s, condition (1)
holds with e=45 or e=56 respectively. The midpoint-free directional
coarse interface stated in QUESTION.md gives, under whole-chain
failure and q=r-1,

    ell>c0 q p,              c0=2 log 2.             (10)

Combining (9), (10) and lambda>=1 yields

    lambda<=r and tau>r s
       ==> ell>c0(r-1)(r-2)^2 lambda>r^3/8.         (11)

Thus the small-lambda part of these two actual crossing-I interfaces
has a full cubic obstruction with no half assumption. This replaces
the old right-half cascade in that range; it does not merely restate
the coarse inequality (10).

The same conclusion holds for any other verified interface furnishing
ell>c0(r-1)U2/U4: divide (9) by lambda before combining. Such an
interface must itself be supplied by real complete-chain failures;
the present lemma does not manufacture a missing coarse budget.

## 5. Large-lambda completion proposed by the retained-interface agent

The retained-interface branch supplied the following completion after
the first version of this note. Its argument has been checked here.
It strengthens the high-price consequence for every interface satisfying
(1), not only the two retained-interface shapes.

Assume lambda>r and, towards contradiction, p<=(r-2)^2. Apply the
same ordered product lemma to the three original atoms 3,4,5. Their
intrinsic entropy is at most v and their merged risk is at most
R3456<=s U2. One of e=34 or e=45 therefore satisfies

    rho_e<=v+sqrt(s p) v.

Since s>=2 and p<=(r-2)^2, its actual fine ratio obeys

    rho_e/(s v)<=1/s+(r-2)/sqrt(s)<=r.

In particular rho_e<=r s v<s U4, so the internal-pair construction
applies to this newly selected e. The second, third and fourth prices
are at most s[2+sqrt(p/lambda)]<r s, while the fine price is at most
r s by the sharper displayed actual bound. This contradicts tau>r s.

Combining this argument with (9) proves the genuinely all-lambda
implication

    tau>r s and some internal rho_e<=s U4
       ==> p>(r-2)^2.                              (12)

For lambda>r the proof did not need the initially supplied e; it
selected a different internal pair and explicitly checked that pair's
fine budget. Thus the problematic s lambda upper bound was not
silently treated as affordable.

In particular, both crossing-I interfaces in Section 4 now satisfy

    tau>r s ==> ell>c0(r-1)(r-2)^2>r^3/8           (13)

without any midpoint or lambda restriction. The new internal-pair
chain was authored here; this large-lambda completion was proposed
by the retained-interface agent and independently checked here.

## 6. Precise remaining boundaries

If lambda>r, the fine ratio s lambda in (7) may exceed the threshold,
so (9) itself still cannot be inferred in that range. Section 5 instead
proves the weaker but sufficient (12), by a new internal pair whose
actual fine price is bounded directly. It never replaces that pair
by the cheap boundary pair23 across the actual left parent.

For the central interface, a coarse inequality only on the U3 scale
does not acquire a U2 factor from (9). A condition ell>=c r U2/U3
likewise retains its actual U3 denominator. Sections 7 and 8 below
record two further actual constructions, rather than suppressing
these ratios: they close M18's small-lambda range and much of M17's
central range, but leave the specified complementary cases.

There is therefore no claimed full left-class closure in this note.
Its new result is the actual internal-pair chain (6)-(8), together
with the midpoint-free crossing-I closure (13) for all lambda. It
does not invoke an unproved right-parent transfer, an aggregate
mass floor, a source-independent bound on U4/U5, or a right-side
minority-label estimate when x3<1/2.

All endpoint and tied-mean cases follow directly from the accepted
entropy-product lemma and the finite partition construction; no
division by a label mass or posterior occurs. No numerical work was
performed.

## 7. New M18 small-lambda closure, without a midpoint

Assume the actual witnesses

    S3=1|234|56,       S4=1|234|5|6,
    R(Sk)<=s Uk,      rho23<=s v.

Both C4=1234|56 and C1=1|23456 are two-cell ancestors of this S3,
and S23 refines this S4. Thus Cj->S3->S4->S23 is one complete
chain for each j=1,4. Under tau>r s, both coarse risks exceed r s U2.
Relative to the actual left P2, their exact risk differences are

    R(C4)-R(P2)=J(12,34)-J(34,56)<=ell (a3+a4),
    R(C1)-R(P2)=J(2,3456)-d12<=ell z2.

The directional bounds use ordered aggregate means and original
aggregate masses at least gamma; they have no half assumption.
Consequently ell min(z2,a3+a4)>q s U2. Meanwhile

    s U4>=R234>=F(z2,a3+a4)>=c0 min(z2,a3+a4).

This proves the midpoint-free group obstruction

    ell>c0 q U2/U4.                                 (14)

Its denominator remains U4. Since rho34<=R(S4)<=s U4, Section 4
applies with the original internal pair34. If lambda<=r, (9) and
(14) give

    ell>c0(r-1)(r-2)^2>r^3/8.                       (15)

This closes M18's entire small-lambda range for arbitrary ordered
posteriors. It does not use the old right-half amplification argument.
The large-lambda range is not closed by (14) and (12), because the
factor lambda in U2/U4 is then not cancelled.

If only the actual S4=1|234|5|6 is supplied, with some other actual
three-cell coarsening, the fixed replacement S3'=1|234|56 has
risk rho234+d56<=s U4+s U3<=2s U3. Thus the same result can be
used with the uniform threshold 2s. This is an explicit factor-two
transfer of actual budgets, not a statement that S3' costs s U3.

## 8. A partial central closure at the actual U3 scale

Assume the central actual witnesses

    S3=1|2345|6,       S4=1|23|45|6,
    R(Sk)<=s Uk,      rho23<=s v.

Put a=U3/v and mu=U3/U4, so a=mu lambda. Moving original atom2
from the central cell to singleton1 has additive cost at most d12:
removing it saves at least H2 and adding it to1 costs H2+d12.
Therefore

    Q3=12|345|6,       R(Q3)<=R(S3)+d12<=2s U3.

It refines the actual left P2. The fourth refinement
Q4=1|2|345|6 has risk rho345<=R(S3)<=s U3.
For original atoms3,4,5 the entropy-product input is at most v and
the total risk R345 is at most s U3. Hence one e in {34,45} has

    rho_e<=v+sqrt(s a) v.

The actual full chain P2->Q3->Q4->S_e has ratios at most

    s,       2s,       s mu,       1+sqrt(s a).       (16)

In particular, if mu<=r and a<=(r-2)^2, all four ratios are at
most r s. Thus tau>r s and mu<=r force a>(r-2)^2.
If lambda>=r and mu>r instead, a=mu lambda>r^2 directly.
Consequently

    tau>r s and [mu<=r or lambda>=r]
       ==> U3/v>(r-2)^2.                           (17)

For clarity, the central U3 coarse obstruction also extends with
no midpoint. If R123<=q s U3, the chain

    123|456 -> 123|45|6 -> S4 -> S23

has coarse risk at most q s U3+s U2<=r s U2 and third risk at
most q s U3+rho45<=r s U3. Hence failure forces R123>q s U3.
Since R12+H3<=s U3, directional J(12,3)<=ell a3 gives
ell a3>(r-2)s U3. The actual central S3 also has ancestor
C1=1|23456; its complete chain with S4,S23 fails only at the
coarse layer, so ell z2>q s U2>=(r-1)s U3. Cheap23 pays
F(z2,a3)>=c0 min(z2,a3), proving

    ell>c0(r-2) U3/v.                               (18)

Equations (17),(18) yield ell>c0(r-2)^3>=r^3/8 for r>=4.
Thus the central interface is newly closed without a midpoint in
the union of ranges mu<=r and lambda>=r. The precise remaining
central range under failure is

    lambda<r<mu,

unless another argument independently supplies U3/v>(r-2)^2.
The U2-scale internal-pair lower bound alone does not do that.

## 9. Bounded deduplication check for x3>=1/2

The requested check read only the relevant coarse and entropy
interfaces of M14, M16-M19, not their full old proofs or source
families. Its conclusion is affirmative: with v>0 stated explicitly,
the accepted M19 whole left-class upper bound extends directly from
x2<=1/2<=x3 to x3>=1/2, with x2 merely ordered below x3.
The accepted constant64 is unchanged. This is a deduction from old
proofs, not a newly explored half-class or a new global theorem.

The exact replacements are as follows.

* In the M16/M19 crossing-I coarse calculation, replace m3 ell and
  m2 ell by a3 ell and z2 ell. The original cheap pair dominates
  F(z2,a3), giving ell>c0(r-1)U2/v. No midpoint is needed for
  this coarse calculation; all subsequent old right-side estimates
  require only x3>=1/2.
* In M17 and M19 crossing-II, the same directional replacement gives
  ell>c0(r-2)U3/v. M17's later logarithmic-error bound uses
  z3<=m3 x3 and c0 Z3456<=H0, both consequences solely of
  x3>=1/2. Its entropy F(z2,m3 x3) bound does not require
  x2<=1/2, and receiver ordering follows from x2<=x3.
* In M18, the replacements are exactly (14): use a3+a4 and z2,
  and pay for F(z2,a3+a4) from the actual R234<=s U4.
  Its remaining group entropy arguments concern only subsets of
  3456, so x3>=1/2 is their sufficient midpoint condition.
* The M19 three-expensive-pair path lemma uses only the fact that
  all four atoms3456 lie on the right half. Its proof contains no
  use of x2<=1/2. The constant-chain coverage and the stated
  fixed-factor transfers have no midpoint assumption.
* M14's synchronous recipient estimate needs only the mean order
  x2<=x3. Its depletion step uses B3=m3 x3>=z3, again solely
  x3>=1/2. All other half budgets concern3456. The explicit v>0
  hypothesis replaces the old shortcut that inferred v>0 from a
  cross-half pair. Positive recipient denominators are forced in
  the high-price branches, so a pure atom2 causes no gap.

Combining these finite interface checks with the already accepted
finite M19 coverage proves the advertised x3>=1/2 deduction. It
does not extend the half-baseline argument to x3<1/2. In that
remaining half, this note establishes (13), (15), and (17)-(18),
and leaves the complementary costly-middle/central ranges and
any unhandled affordable branch to the other current-round work.

## 10. New midpoint-free replacements for the old three-pair path

This section records a new route proposed by the root agent and
independently checked here. It closes the two indicated families
without any midpoint assumption. Keep r>=4, s>=2, q=r-1 and
u=U3/v, and assume tau>r s. The failure lower bounds below are
strict because the tested whole-chain price is strictly greater
than r s; the certificate upper bounds remain non-strict.

### 10.1 Actual fourth layer C=1|2|345|6

Assume R(C)<=s U4; its independent actual S3 can be arbitrary.
Set Q3^0=12|345|6. Its exact risk is

    R(Q3^0)=R(C)+d12<=s U4+s U3<=2s U3.

For either e=34 or e=45, the chain

    P2 -> Q3^0 -> C -> S_e

has its first three ratios at most s,2s,s. Thus full-chain failure
forces rho34,rho45>r s v. Removing their outside intrinsic
entropies gives

    R34,R45>(r s-1)v.

The ordered original-atom product, whose input entropy H3+H4+H5
is at most v, now implies

    R345>(r s-1)^2 v.

Because R345<=R(C)<=s U4, this gives the actual quadratic bound

    u>=lambda>(r s-1)^2/s.                          (19)

For the coarse constraints, construct

    W4=1|23|45|6.

Its risk is at most R(C)+d23<=s U4+s v<=2s U4, since
R345>=H3+R45. Use the two complete chains

    CL=123|456 -> Q3L=123|45|6 -> W4 -> S23,
    CR=1|23456 -> Q3R=1|2345|6 -> W4 -> S23.         (20)

The exact risk differences relative to the actual parent and Q3^0
are

    R(CL)-R(P2)=J(12,3)-J(3,456)<=ell a3,
    R(Q3L)-R(Q3^0)=J(12,3)-J(3,45)<=ell a3,
    R(CR)-R(P2)=J(2,3456)-d12<=ell z2,
    R(Q3R)-R(Q3^0)=J(2,345)-d12<=ell z2.            (21)

If ell a3<=(r-2)s U3, the four ratios of the first chain in
(20) are at most

    s+(r-2)s U3/U2<= (r-1)s,       r s,       2s,       s.

The same statement with z2 holds for the second chain. Therefore
failure forces both

    ell a3>(r-2)s U3,       ell z2>(r-2)s U3.

Since rho23>=F(z2,a3)>=c0 min(z2,a3), and rho23<=s v,

    ell>c0(r-2)u.                                   (22)

Combining (19),(22) proves

    ell>c0(r-2)(r s-1)^2/s>r^3/8.                  (23)

For the final loose constant, use r-2>=r/2, rs-1>=rs/2,
s>=2 and c0>1. This proof covers every actual S3 coarsening
of C, requires no costly-middle assumption, and contains no
same-half minority budget.

### 10.2 Actual fourth layer E=12|3|45|6

Assume R(E)<=s U4 and the costly matching condition

    C4(P3)>2s U4.

The two matching fourth candidates that retain12 have risks
rho12+d34 and rho12+d56. Each exceeds 2s U4, while

    rho12<=R(E)<=s U4,       rho45<=R(E)<=s U4.

Consequently the required comparisons are strict and correctly
retain their TOTAL baseline:

    d34,d56>2s U4-rho12>=s U4>=rho45.               (24)

First consider either actual third layer

    SA=12|345|6,       SB=12|3|456,
    R(SA)<=s U3 or R(SB)<=s U3, respectively.

Each refines the actual left P2, each is refined by E, and S45
refines E. The resulting full chain forces rho45>r s v. Hence
R45>(rs-1)v, while (24) gives R34,R56>r s v. Apply the ordered
original-atom product to 3,4,5 in case SA and to4,5,6 in case SB.
Since the chosen triple's TOTAL risk is part of the actual S3,

    u>(r s-1)^2/s                                   (25)

holds in either case.

The same W4=1|23|45|6 now satisfies

    R(W4)=R(E)+d23-d12<=R(E)+d23<=2s U4.            (26)

For SA, use the two chains (20). The third-level differences in
(21) are now measured from the actual SA, whose risk is at most
s U3; thus the weaker threshold (r-2)s U3 is certainly sufficient
to pay each tested third and coarse level. The fourth and fifth
ratios remain at most2s ands. This proves (22) again.

For SB, use the left chain from (20) and instead the right chain

    CR=1|23456 -> 1|23|456 -> W4 -> S23.             (27)

The left third risk obeys

    R(123|45|6)-R(SB)
       =J(12,3)+R45+H6-R456<=ell a3,

and the right third risk obeys

    R(1|23|456)-R(SB)=d23-d12<=d23<=s v<=s U3.

Thus the right third ratio is at most2s. The coarse differences
are the same as in (21). If either ell a3 or ell z2 is at most
(r-2)s U3, the corresponding complete chain has all four ratios
at most r s. Hence failure again forces (22). Combining it with
(25) proves the same cubic bound (23).

The remaining actual third coarsening of E is 123|45|6. In that
case there is directly the complete chain

    123|456 -> 123|45|6 -> W4 -> S23.

Its coarse risk is at most s U3+s U2<=2s U2, since R123 is
part of the actual third witness and R456<=R3456<=s U2.
Its other ratios are at most s,2s,s by (26). This is an actual
constant-price closure and needs no costly-middle condition.

### 10.3 Scope of this addition

Sections 10.1 and 10.2 replace the old right-half three-expensive-
pair path for these C and E configurations. The first covers all
third witnesses using only its actual fourth budget; the second
covers all three actual third coarsenings, using costly C4 only
for the two stated nontrivial coarsenings. The direction increments
and F(z2,a3) bound are valid at endpoints and ties. Positive a3,z2
are forced by the failure inequalities, rather than assumed.

This addition does not close the still-specified central
lambda<r<mu interface, M18's large-lambda interface, or an
unhandled affordable matching-middle branch. It does not claim
the entire left class has been settled. Numerical usage remains0.
