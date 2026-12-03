# M23: fixed right-parent exits and a pointwise label-mass bridge

Pure analytic auxiliary note. QUESTION.md and protocol.md were read
before work. Only this round is written; numerical usage and runtime
are zero. The root agent subsequently found a full closing route,
so no further exploratory branch is pursued here. The completed
lemmas below are retained with their exact scopes.

Use the current actual certificates at a common threshold s>=2:

    P2=12|3456,        P3=12|34|56,
    S3=1|234|56,       S4=1|23|4|56,
    R(Pk)<=s Uk,       R(Sk)<=s Uk,       rho23<=s v,

where v=U5>0 and x3<1/2<x4. All Uk are the true unrestricted
TOTAL minima. Put ell=1+log(1/gamma), c0=2 log2, u=U3/v,
lambda=U4/v and p=U2/v. The original masses are never changed.

## 1. Genuine fixed-factor transfers from flat2 optimizers

Suppose a true flat2 minimizer is the interval cut5 partition
C5=12345|6. The alternate right parent P2R=1234|56 satisfies

    R(P2R)=R1234+R56
       <=R12345+R56
       <=U2+R56
       <=U2+s U4
       <=(s+1)U2<=(3/2)s U2.                       (1)

Here R56<=R(S4)<=s U4 is an actual budget. No inference about
a fine cell's mass or about R1234 from the old left parent is used.
Keep the original matching P3 and original cheap23, and take the
common actual threshold s'=(3/2)s. They now satisfy all hypotheses
of the accepted M21 right-parent theorem. That theorem provides
one complete output chain with price at most

    16 s' ell^(1/3)=24s ell^(1/3).                 (2)

This is a fixed-factor theorem transfer, not a new construction
obtained by stitching an independent coarse layer to S3.

If a true flat2 minimizer is instead cut4=1234|56, the same transfer
uses s'=s and gives 16s ell^(1/3).

If cut1=1|23456 is a true flat2 minimizer, no transfer is needed:

    1|23456 -> 1|234|56 -> 1|23|4|56 -> S23

is one exact chain with the four ratios bounded by 1,s,s,s.
Thus its price is at most s.

Binary Shannon flat quantization admits an interval optimizer; the
accepted flat intervalization also covers tied means and endpoints.
If an at-most optimum initially has one cell, splitting at an
original boundary cannot increase risk and supplies an exact
interval two-cell optimum. Consequently any family that escapes
all the fixed-factor exits above must have every interval flat2
optimizer among cut2 and cut3. This restricts the actual flat
denominator, not merely the displayed left-parent certificate.
It neither asserts uniqueness nor bounds a nonoptimal cut3 risk.

## 2. A source-dependent right-parent transfer at cut3

For completeness, if cut3=123|456 is a true flat2 minimizer and
a4<=K a3 for an absolute fixed K, where ai=mi xi and a3>0,
then positive-label entropy monotonicity gives

    R1234<=(1+a4/A123)R123<=(1+K)R123,

where A123=a1+a2+a3. Hence

    R(P2R)<= (1+K)U2+s U4<=(1+K+s)U2.             (3)

For fixed K this is another genuine fixed-factor M21 transfer.
If K depends on r, u, p, lambda, or source mass ratios, it must
remain in the threshold; (3) then is not an absolute-constant
exit. No use of (3) is required by the root's full closing route.

## 3. A pointwise entropy obstruction when atom4 is not nearly pure

This is a separate completed conditional lemma. Suppose r>=16,
q=r-1 and tau>r s. Use the accepted M22 dichotomy: either
u>r^2/2, already giving a cubic obstruction through
ell>c0(r-2)u, or the remaining branch has

    R34>q s v,
    ell a3>(r-2)s U3.                              (4)

The second inequality forces a3>0. Let zi=mi(1-xi). Straddling
the midpoint gives z3>a3 and z4<a4. With k=a4/a3, monotonicity
and homogeneity of F show

    R34=F(z3+z4,a3+a4)
       <=F((1+k)z3,(1+k)a3)
       =(1+k)H3<=(1+k)v.

Thus (4) forces

    a4/a3>q s-1.                                   (5)

Define eta4=h(x4)/x4. This is well-defined since x4>1/2;
eta4 may vanish at x4=1. Since H4=eta4 a4<=v, inequalities
(4),(5) imply, when eta4>0,

    ell>eta4(q s-1)(r-2)s u.                        (6)

Also R234>=R34 and the actual S3 bound give u>q. Therefore

    ell>eta4(q s-1)(r-2)s q
         >=eta4 r^3 s^2/8.                         (7)

This condition can be useful even when the aggregate3456 has
mean arbitrarily close to one. For instance, if x4<=3/4, the
half-chord entropy bound gives

    eta4>=c0(1-x4)/x4>=c0/3,

so (7) gives a uniform cubic obstruction. The argument uses only
the entropy of atom4; it never treats the whole group3456 as
having a minority-label budget when atom3 is left of the midpoint.

The preceding large-u branch has
ell>c0(r-2)r^2/2, so it also closes with an absolute cubic
constant. Thus atom4 bounded away from one is a valid complete
conditional exit, not merely a posterior classification.

If eta4 tends to zero, its factor in (6),(7) cannot be suppressed.
In particular the endpoint x4=1 does not yield a conclusion from
this conditional lemma. The root's later global proof uses the
actual right tail and a different entropy-error payment to handle
that remaining behavior.

## 4. Stopped directions and provenance

An attempted direct fixed bound for R1234 from the supplied left
parent failed: R1234<=s U2 is not an available certificate. The
proved exits in Sections1 and2 state explicitly the extra true-flat
or fixed-label-ratio condition that permits such a transfer.

The internal-pair product can lower-bound U2/v in a high-price
instance, but it does not alone replace the actual U3 denominator
in the crossing-II coarse obstruction. No such substitution was
used here. Likewise the right-tail product was not inverted to
turn a lower bound on one factor into a lower bound on the other.

The flat2 exits and the pointwise lemma were derived in this
alternative-method branch. A parallel branch independently found
the cut5 exit. The root's full closing proof and its designated
independent review are separate from this auxiliary note; this
file does not present an author self-check as that formal review.
No flat3 classification or unverified family is asserted here.

Numerical evaluations, scans, installations, and numerical runtime:0.
