# M18 auxiliary: internal-pair control from a failed coarse repair

Pure analysis, 2026-10-25. Controls checked: current plan
CONTINUE32_CROSSING_TRIPLE_ZH.md, active task
P09-M18-CROSSING-TRIPLE, authority RESUME10. All three active STOP
paths were absent. Only this round is written; numerical usage is zero.

This note proves a new finite bound connecting the inexpensive
original pair 23 with the internal pair 34 of the four-layer cell
234. The bound retains both U_4 and U_5 explicitly. It is auxiliary
to the full M18 upper proof developed in parallel.

## 1. Actual hypotheses and notation

Use the source and actual witnesses from QUESTION.md. In particular,

    P_2=12|3456, P_3=12|34|56,
    S_3=1|234|56, S_4=1|234|5|6,
    R(P_k)<=tU_k, R(S_k)<=tU_k, rho_23<=tU_5,
    x_2<=1/2<=x_3, t=2T.

Set

    v=U_5, B=tv, C=tU_4, lambda=U_4/v,
    A=m_2(1-x_2), z_i=m_i(1-x_i) for i=3,4,5,6,
    Z=z_3+z_4, Z_G=z_3+z_4+z_5+z_6,
    R=R_34, V=R_234.

Positive original masses and the cross-half condition give
A>0 and m_3x_3>0. Since rho_23>=F(A,m_3x_3)>0, a finite cheap
pair certificate forces v>0. Hence all denominators are positive,
t>=2 and lambda>=1. Endpoint and repeated means are allowed.

## 2. A genuine full-chain failure condition

The coarse alternative

    1|23456 <- S_3 <- S_4 <- S_23

is a complete chain. If Z_G>0, adding atom 2 raises the old right
parent's zero fraction, so the entropy-ratio envelope gives

    H_1+R_23456 <=(1+A/Z_G)R(P_2).

The four ratios are therefore at most

    t(1+A/Z_G), t, t, t.

Consequently tau>rt implies

    A>(r-1)Z_G.                                  (2.1)

If Z_G=0 this inequality already holds because A>0; its use below
will establish a positive subgroup zero mass before division.

## 3. New internal-pair bound

**Lemma.** Under the M18 hypotheses, if r>=16 and tau>rt, then

    R_34 <= max(6tU_5, 2tU_4/r),                  (3.1)
    rho_34 <= U_5+max(6tU_5, 2tU_4/r).            (3.2)

Thus a large four-layer budget is not silently treated as a fine
budget: the residual term 2tU_4/r is displayed.

**Proof.** If R<=6B, (3.1) holds directly. Suppose R>6B.

If z_4>0, monotonicity of h(y)/y for the zero label gives

    R_34 <=(1+z_3/z_4)H_4 <=(1+z_3/z_4)v.

Since B=tv and t>=2, R>6B forces z_3>z_4, so Z<2z_3.
If z_4=0, ordering makes x_4=1. The positivity of R then forces
z_3>0, and Z=z_3. Thus in every case

    0<Z<=2z_3.                                   (3.3)

Equation (2.1) and Z_G>=Z give, with a=1+A/Z,

    a>r.

The general entropy envelope for E=34 inside G=234 is

    V >=aR-aZ(1+log a).                           (3.4)

This uses the same zero label and M_234>=M_34; it does not require
the central cell 234 to be in a single posterior half.

The original pair 23 contains zero mass at least A and one mass
at least m_3x_3>=z_3. Therefore

    B>=R_23>=F(A,z_3)>=z_3 log(1+A/z_3).

The function u log(1+A/u) is increasing on u>0. By (3.3),

    Z log a <=2z_3 log(1+A/(2z_3))<=2B.            (3.5)

Only the same-half INPUT group 34 is used for the baseline bound:

    2log(2)Z<=H_3+H_4<=H_0<=v.

Thus Z<=B/[2log(2)t]<B/2, and

    Z(1+log a)<5B/2<R/2.

Equation (3.4) gives V>aR/2>rR/2. The actual four-layer
certificate gives V<=R(S_4)<=C, so R<2C/r. This proves (3.1).
Finally rho_34=H_0+R_34-H_3-H_4<=v+R_34 gives (3.2).

In particular, the proof never bounds the full central zero mass
A+Z by H_234. Its logarithmic error is paid by cheap original 23,
while only the right-side input entropy controls Z.

## 4. A larger regime where fine pair 34 is affordable

If lambda<=r^2/4, (3.2) gives, for r>=16,

    rho_34/B <=1/t+max(6,2lambda/r)
              <=1/2+r/2<r.

Thus high full price implies that 34 is affordable at the test
fine threshold throughout the enlarged range lambda<=r^2/4,
not merely lambda<r.

Use the two exact chains

    P_2 <- P_3 <- 12|34|5|6 <- S_34,
    P_2 <- P_3 <- 1|2|34|56 <- S_34.

Their four ratios are respectively bounded by

    t, t, t+d_12/U_4, rho_34/U_5,
    t, t, t+d_56/U_4, rho_34/U_5.

Failure therefore forces

    d_12>(r-1)tU_4, d_56>(r-1)tU_4,
    U_3>2(r-1)U_4.                               (4.1)

The last statement follows because both gaps occur in the same
actual matching risk R(P_3)<=tU_3. This is a conditional structural
consequence, not by itself the full cubic bound.

## 5. A separate flat-two location restriction

A flat binary Shannon two-cell optimum can be chosen interval,
also with endpoint means and ties. Under tau>2t, no such minimizer
can cut at 1, 4, or 5. Hence at least one interval optimum cuts at
2 or 3; this does not assert that the old cut 2 is flat optimal.

Cuts 1 and 4 are already ancestors of the actual S_3, so each would
give a complete chain of price at most t. If an interval flat optimum
cuts at 5, use instead the actual ancestor 1234|56. Its coarse risk
is at most

    R_1234+R_56 <=U_2+R(S_3)<=U_2+tU_3<=(1+t)U_2.

The following S_3/S_4/S_23 ratios are at most t, so full price is
at most t+1<=3t/2. A one-cell flat optimum is itself an ancestor
and also gives price at most t. This proves the restriction.

Interval flat optimality here is only a one-layer statement: freezing
two reports makes their expected log-loss difference affine in the
binary posterior, hence reassignment to the better report has one
threshold, and recomputing reports can only lower cost. Endpoint
versions follow with the continuous entropy conventions. No full
hierarchy intervalization is assumed.

## 6. Scope and boundary audit

The cases z_4=0 and Z_G=0 have been handled before using any relevant
ratio. The proof establishes z_3>0 and Z>0 whenever it introduces
a=1+A/Z. Repeated means are harmless; if x_3=x_4, the large-R case
cannot be produced by a positive gap, but the total-risk bound is
still valid. All entropy expressions use continuous values at pure
labels and positive original masses.

These auxiliary results do not alone prove the cubic upper bound,
do not transfer the source to M16 or M17, and do not supply a lower
family. In particular, no M15 source is claimed to meet the new
234-cell witness. Further branch analysis is supplied by the parallel
main proof; the present route stopped after these proved statements.

Numerical runs and runtime: zero. No old-source recalculation or
write outside M18 was performed.
