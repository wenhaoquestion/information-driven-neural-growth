# M17 independent central amplification lemma

Pure analysis, 2026-10-25. The current plan was checked as
CONTINUE31_SHIFTED_WITNESS_ZH.md, authority RESUME10, active task
P09-M17-SHIFTED-WITNESS. All three active STOP paths were absent.
Only this round is written. Numerical usage is zero.

The principal new result below is a cross-half amplification lemma.
It converts failure of the two concrete central repairs into a
quadratic lower bound for the actual U_3/U_5 ratio. The central cell
need not be on one posterior half. Its large zero-label mass is not
bounded by its intrinsic entropy; the cheap 23 certificate instead
controls the logarithmic error in the entropy comparison.

## 1. Notation and nondegenerate domain

All quantities are on the original six masses. Write

    v=U_5, lambda=U_4/U_5, B=tv, C=tU_4=lambda B,
    H_i=m_i h(x_i), H_0=sum H_i,
    A=m_2(1-x_2), z_i=m_i(1-x_i), i=3,4,5,6,
    Z=z_3+z_4+z_5, Z_45=z_4+z_5, Z_G=Z+z_6,
    R=R_345, V=R_2345.

The binary entropy function h is used only inside H_i. Since
x_2<=1/2<=x_3, the positive masses give A>0 and m_3x_3>0.
The finite certificate rho_23<=tU_5 therefore forces U_5>0.
All other U_k are positive, T>=1, t=2T>=2 and lambda>=1.
Endpoints and repeated posterior values remain allowed.

## 2. Actual chains whose failure is used

The first coarse alternative retains all three central fine layers:

    1|23456 <- 1|2345|6 <- 1|23|45|6 <- S_23.      (2.1)

Moving atom 2 from the old left parent 12 into the old right parent
3456 gives the coarse ratio at most t(1+A/Z_G) when Z_G>0.
The other three ratios are at most t. Consequently tau>rt implies

    A>(r-1)Z_G.                                   (2.2)

If Z_G=0, this inequality is automatic because A>0; no division
is required.

Suppose rho_45<=rtU_5. The second repair is the exact chain

    12|3456 <- 12|345|6 <- 1|2|345|6 <- S_45.      (2.3)

The third risk is at most R(S_3)+d_12<=2tU_3, since separating
2 from 2345 only reduces its risk before it is merged into 1.
The fourth risk is

    rho(345)=H_0-H_3-H_4-H_5+R.

Thus the four ratios are at most t,2t,rho(345)/U_4,rt. If r>=2
and tau>rt, this forces rho(345)>rtU_4, and hence

    R>rtU_4-H_0 >=(r-1)C.                         (2.4)

The last inequality uses H_0<=U_5<=C; it keeps the intrinsic
entropy correction rather than replacing rho(345) by R.

Finally the actual S_4 certificate gives R_45<=C. The cheap pair
certificate gives R_23<=rho_23<=B.

## 3. Cross-half anchor lemma

**Lemma.** Suppose r>=16 and the actual M17 source satisfies

    A>(r-1)Z_G,       R>(r-1)C,
    R_45<=C,          R_23<=B,       C>=B.

Then

    V > r(r-1)C/2,
    U_3/U_5 > r(r-1)lambda/2 >=r^2/4.             (3.1)

The second assertion uses the actual central witness
V<=R(S_3)<=tU_3. It is not a lower bound inferred from a restricted
flat optimum.

**Proof.** Set q=r-1. Since atoms 3,4,5 are on the right posterior
half, the entropy ratio envelope gives, when Z_45>0,

    R <=(1+z_3/Z_45)R_45.

Together with R>qC and R_45<=C, this implies
z_3>(q-1)Z_45 and hence Z<2z_3. If Z_45=0, atoms 4 and 5 are
pure ones. R>0 then forces z_3>0, and Z=z_3. Thus in all cases

    z_3>0,       0<Z<=2z_3.                       (3.2)

Let

    a=1+A/Z.

Equation (2.2) gives a>r. The total zero-label mass in the central
cell 2345 is exactly A+Z=aZ. The masses of 345 and 2345 satisfy
M_2345>=M_345. Elementary entropy envelopes, valid on either side
of the half point, therefore imply

    V >=aR-aZ(1+log a).                            (3.3)

Indeed R<=Z[log(M_345/Z)+1], whereas
V>=(aZ)log(M_2345/(aZ))>=(aZ)log(M_345/(aZ)).
The latter lower bound is still valid if its displayed logarithm is
negative; no same-half assumption on 2345 was used.

To control the error in (3.3), let

    F(u,v)=(u+v)log(u+v)-u log u-v log v.

The pair 23 has zero-label mass at least A and one-label mass at
least m_3x_3>=z_3. Monotonicity in both arguments gives

    B>=R_23>=F(A,z_3)>=z_3 log(1+A/z_3).            (3.4)

The function u log(1+A/u) is increasing for u>0. By (3.2),

    Z log a <=2z_3 log(1+A/(2z_3))
             <=2z_3 log(1+A/z_3)<=2B.             (3.5)

Only the RIGHT input cell 345 is used for intrinsic-entropy control:

    2log(2)Z<=H_3+H_4+H_5<=H_0<=U_5=B/t.

As t>=2 and 2log 2>1, this gives Z<B/2. Therefore

    Z(1+log a)<5B/2.

Since R>qC>=qB and q>=15, the error is smaller than R/2.
Equation (3.3) yields

    V>aR/2>r q C/2.

Dividing the actual upper bound V<=tU_3 by t proves (3.1).

This proof does not assert that A+Z is a minority mass in 2345,
does not infer A+Z<=H_2345/(2log 2), and does not need either
assertion. The logarithmic penalty for its large zero mass is paid
by the genuinely cheap original pair 23 in (3.4).

## 4. Independent check of the coarse/third-layer entropy bridge

The following bridge was also derived in the parallel M17 work and
is checked here to make the use of (3.1) explicit.

Suppose tau>rt, r>2. Consider the same actual fine layers S_4,S_23,
but choose the different third and second layers

    123|456 <- 123|45|6 <- S_4 <- S_23.            (4.1)

This is a valid chain: S_4's cells 1 and 23 combine into 123;
then its cells 45 and 6 combine into 456. It does not claim that
123|456 is an ancestor of the old central S_3.

If R_123<=(r-1)tU_3, its coarse risk is at most

    R_123+R_456 <=(r-1)tU_3+tU_2<=rtU_2,

since R_456<=R_3456<=R(P_2)<=tU_2. Its third risk is at most
R_123+R(S_4)<=rtU_3, and its fourth and fifth ratios are at most t.
Hence high full price forces

    R_123>(r-1)tU_3.

The old matching witness contains R_12 and H_3, so
R_12+H_3<=R(P_3)<=tU_3. Thus

    J(12,3)>(r-2)tU_3.                            (4.2)

The generic binary mixing-entropy bound, on original masses, is

    J(A,B)<=m_B[1+log(1/m_B)]<=m_B(L+1)

when B is a single original atom and the total source mass is one.
For clarity, J(A,B) is at most the entropy of the group indicator;
the term from group A is at most m_B, and the term from B is at
most m_B log(1/m_B). Therefore (4.2) implies

    m_3(L+1)>(r-2)tU_3.                           (4.3)

The alternative parent (2.1), compared with the given P_2, has risk
increase J(2,3456)-d_12<=J(2,3456)<=m_2(L+1). Its failure gives

    m_2(L+1)>(r-1)tU_2>=(r-1)tU_3.               (4.4)

Finally A>=m_2/2 and m_3x_3>=m_3/2. The entropy chord gives

    R_23>=log(2)min(m_2,m_3).

Together with R_23<=tU_5, equations (4.3)--(4.4) imply

    L+1>log(2)(r-2)U_3/U_5.                       (4.5)

Every risk inequality in this argument refers to an explicit single
chain or the original actual witnesses. The denominator is U_3,
as required by the changed central configuration, not the U_2
denominator available in M16.

## 5. A finite cubic consequence in the cheap-45 branch

If r>=16, tau>rt and rho_45<=rtU_5, the chains in Section 2 force
all hypotheses of the amplification lemma. Combining (3.1) and
(4.5) yields

    L+1 > [log(2)/2] r(r-1)(r-2)lambda
         > r^3/16.                                (5.1)

The final constant is deliberately loose: lambda>=1,
r-1>=r/2, r-2>=r/2, and log 2>1/2 suffice.

In particular, this branch does not need an additional condition
d_12>(r-1)tU_4, does not need lambda<r, and does not transfer its
middle witness to M16. Failure of the triple-345 repair itself is
enough once the central budget is used through (3.3).

The complementary expensive-45/fine-failure branch is handled by
the parallel route. No full M17 upper theorem is claimed solely
from the present conditional statement.

## 6. Boundary audit and rejected moves

The quantities A and m_3x_3 are strictly positive even at endpoint
posteriors. The proof establishes z_3>0 and Z>0 before introducing
a=1+A/Z. The only possibly vanishing Z_45 denominator is handled
in a separate case in Section 3. If x_3=x_4=x_5=1, then R=0,
contradicting the branch hypothesis. Other repeated means cause no
difficulty.

All entropy envelope inequalities use the usual continuous values
0 log 0=0. Original masses stay positive, and group masses stay at
least gamma, so the mixing-entropy bound has no zero-mass issue.

The following tempting shortcuts were explicitly avoided:

* 123|456 is not an ancestor of the stipulated central S_3. It is
  used only with the NEW third layer 123|45|6 in (4.1).
* The central zero mass A+Z is not assumed to be entropy-controlled.
* R_45<=tU_4 does not imply rho_45<=tU_5. The fine threshold in
  Section 5 is an explicit branch condition.
* The original M15 family is not asserted to satisfy this new central
  S_3 certificate and is not used as a lower bound here.

No numerical scans, new parameter family claims, or old-round
recalculations were performed. This note concerns only the stipulated
central witness configuration.
