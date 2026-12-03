# M24: the central two-tail product bridge

This is the completed alternative-chain contribution. QUESTION.md and
protocol.md were read first; only the present round is written. The
main product closure was obtained independently in this branch and in
the tail branch, and then checked by the root and the coarse branch.
Those checks are distinct from this author's own derivation. The
designated formal final review of the integrated main theorem remains
the coarse branch's task.

No midpoint restriction is needed by the new argument. In particular
it handles the requested x4<1/2<x5 domain. Numerical evaluations and
numerical runtime are zero.

## 1. Actual certificates and the test quantifier

Let s>=2 be a common actual threshold. Preserve the original six
atoms and the true unrestricted TOTAL minima Uk. Write

    v=U5>0,    u=U3/v,    lambda=U4/v,    p=U2/v,
    ell=1+log(1/gamma),    c0=2 log2.

The supplied certificates are

    P2=12|3456,       P3=12|34|56,
    S3=1|2345|6,      S4=1|23|45|6,
    R(Pk)<=s Uk,      R(Sk)<=s Uk,      rho23<=s v.

In particular rho45<=R(S4)<=s U4. Fix r>=16 and q=r-1, and
suppose tau>r s. The main new proof concerns lambda<=r. The
equality endpoint is harmless because its fine ratio is at most
the tested threshold. The already accepted complementary M22
central exits are not re-proved here.

A useful elementary observation is

    tau<=s u.                                         (1)

Indeed the exact chain

    P2 -> P3 -> 12|34|5|6 -> S12

has all later TOTAL risks at most R(P3)<=s U3. Its four ratios
are bounded by s,s,s U3/U4,s U3/v, whose maximum is at most s u.
Thus whole-chain failure implies u>r. No assumption about u/lambda
is required for the new small-lambda proof.

## 2. The first tail is large at the U4 scale

Set

    B=R123,    E=R345,    D=R456,    G=R3456.

Moving atom2 from the central cell to singleton1 gives the exact
third layer Q3=12|345|6. More explicitly, entropy concavity yields

    R(Q3)-R(S3)=R12+R345-H1-R2345<=d12.

Since d12<=R(P3)<=s U3, the actual chain

    P2 -> 12|345|6 -> 1|2|345|6 -> S45               (2)

has its first, third-cell, and fifth-cell ratios at most s,2s,
and s lambda<=r s. Its fourth risk is exactly rho345.
Consequently tau>r s forces

    rho345>r s U4,
    E=rho345-H1-H2-H6>r s U4-v>=q s U4.             (3)

The last step uses s U4>=v. It preserves the TOTAL baseline;
rho345 is not identified with R345.

## 3. Coarse risk versus the second tail

The accepted M22 internal-pair bridge, with actual rho45<=s U4,
gives

    tau>r s ==> p>(r-2)^2.                           (4)

There are two cases, and both have actual complete-chain evidence.

### 3.1 If B>q s U2

Because R12+H3<=R(P3)<=s U3<=s U2,

    J(12,3)=B-R12-H3>(r-2)s U2.

The accepted directional entropy increment gives

    ell Y3>(r-2)s U2.

The other complete chain

    1|23456 -> S3 -> S4 -> S23

has its last three ratios at most s. Therefore its coarse risk
exceeds r s U2. Subtract the actual P2 risk:

    H1+R23456-R(P2)=J(2,3456)-d12<=ell Z2.

It follows that ell Z2>q s U2. Cheap23 pays the two label masses:

    s v>=rho23>=F(Z2,Y3)>=c0 min(Z2,Y3).

Hence ell>c0(r-2)p. Using (4),

    ell>c0(r-2)^3>r^3/8.                            (5)

No midpoint or aggregate minority-label assertion appears here.

### 3.2 If B<=q s U2

The exact coarse partition CL=123|456 is affordable at the
tested threshold because

    R(CL)=B+D<=q s U2+s U2=r s U2,

where D<=G<=R(P2)<=s U2. It coarsens the following single chain:

    CL -> 1|23|456 -> S4 -> S23.                    (6)

The third risk is exactly rho23+d456 and is at most s v+D.
If D<=q s U3, the four ratios in (6) would therefore be at most
r s,r s,s,s. Whole-chain failure instead forces

    D>q s U3.                                      (7)

This is a U3 payment for the actual tail456. It does not claim
that 456 is a right-half group or that its zero-label mass is
controlled by H0.

## 4. The new central product lemma

The means of the three actual aggregates

    3,       45,       6

are ordered. Their intrinsic TOTAL input entropy is

    H*=H3+R45+H6<=rho45<=s U4.                     (8)

Their merged risk is G. The accepted ordered entropy-product
inequality therefore reads

    E D = R345 R456 <= H* G <= s U4 G.             (9)

This uses an upper bound on the input and lower bounds on both
factors, so the inference has the correct direction. From (3),(7),

    G>q^2 s U3.                                    (10)

The actual left-parent certificate G<=R(P2)<=s U2 then yields

    U2>q^2 U3,       p>q^2 u>q^2 r.               (11)

Here u>r follows from the complete matching chain (1). Thus the
additional M22 test-domain condition u/lambda>r is unnecessary
for this new branch.

Finally, the true flat2 half-partition bound is

    p<=1+ell/c0<=2ell.

Combining it with (11), and q>=r/2, gives

    ell>q^2 r/2>=r^3/8.                            (12)

Equations (5),(12) prove the complete finite small-lambda statement

    r>=16, lambda<=r, tau>r s ==> ell>r^3/8.       (13)

All constants are deliberately loose. Every risk is evaluated
with the actual Uk and the original source masses. No right-parent
certificate, independently stitched layer, or exact-flat rigidity
was substituted for the actual hypotheses.

## 5. Stopped tail-anchor and transfer directions

Before the product closure, this branch considered the fixed-factor
exit when d56 is at most a constant multiple of s U4. The direct
second-crossing transfer in QUESTION.md remains valid and useful,
but it is unnecessary for (13).

A tail56 anchor would have required controlling an error involving
Z56 log(Z3456/Z56). Paying that error from R345 gives an actual
U3-scale quantity; it cannot be silently compared to R56 as if
R56 had a lower U3 budget. The proof above avoids that unresolved
error comparison by using the actual45 aggregate as the input
entropy in (8), while D is correctly paid at the U3 scale.

One conditional route considered whether the right-tail positive
mass is below the zero mass of atom4. Such a condition can make
R56 comparable to the actual45 budget by the four-term F bound,
but the complementary condition is not a contradiction. This route
was stopped before any global claim and is not used by the proof.

## 6. Endpoints, scope, and review roles

All candidate partitions have exactly2,3,4,5 nonempty original-state
cells, and are therefore allowed by the at-most model. Ordered
aggregate means and the entropy product allow equal means and
endpoint posteriors. The only divisions are by positive actual
Uk, s, and v; positive label masses in Section3.1 are forced by
the failure inequalities. No endpoint approximation is required
for the new product argument.

The new lemma concerns the fixed central witness and lambda<=r.
The root combines it with the already accepted central exits to
state the complete central-class result. Nothing here settles the
other M22 interfaces, the entire left matching class, or generalG6,
and no M15 matching lower membership is asserted.

The alternative and tail branches independently reached the same
three-aggregate product. The root and coarse branch checked its
input budget and TOTAL baseline conversion. The final integrated
review is separately assigned; this note does not label its author's
self-check as that independent final review.

Numerical evaluations, numerical runtime, installations and scans:0.
