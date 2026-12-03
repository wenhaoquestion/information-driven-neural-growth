# Opposite-side middle witnesses: complete-chain bounds

Pure analysis, 2026-10-25. Only this M15 directory is written. The
M12 product/entropy interfaces and M14 directed-recoding interface are
used as accepted statements, not re-audited. All risks below are TOTAL
Shannon risks on the original six masses; all denominators are the
actual unrestricted U_k.

## 1. Notation and proved scope

Write H_i=m_i h(x_i), H_0=sum H_i, R_I for a merged cell, and
d_ij=R_ij-H_i-H_j. Thus rho_ij=H_0+d_ij is the exact-five risk.
Set B=t U_5 and, on the right half, z_i=m_i(1-x_i), i=3,4,5,6.
The M15 hypotheses include rho_23<=B, x_2<=1/2<=x_3,
the matching 2/3 witness at price t, and C_4(P_3)>2t U_4.

Denote the three four-cell shapes addressed here by

* A: 1|2|345|6;
* B: 1|2|3|456;
* C: 12|3|45|6.

The following is proved.

1. With old parent 12|3456, shapes A and B satisfy
   tau>rt, r>=16 => L+1 >= r^4 log(r)/1024.
   Their normalized full price is at most
   32[1+L/log(e+L)]^(1/4).
2. With old parent 12|3456, shape C either has a full chain of price
   2t, or satisfies tau>rt, r>=16 => L+1 >= r^3 log(r)/32.
   Consequently tau/T <=32[1+L/log(e+L)]^(1/3).
3. With old parent 1234|56, shape B has a full chain of price 2t.
   Shapes A and C also have a full chain of price 2t whenever their
   actual S_3 contains 456 within one cell.
4. For shape A with old parent 1234|56, a new cross-witness construction
   gives tau <=t[1+m_2(1-x_2)/(z_3+z_4)]. This is a finite risk bound,
   not yet a closure of every remaining old-cut-four case.

No conclusion for the whole M15 subclass is asserted in this note.

## 2. Accepted interfaces and exact bookkeeping

For ordered right-half cells, the directed gap bound is

    d_ij <= (z_i/z_j) H_j,       i<j.

For a same-half triple with intrinsic entropy at most B, if both
adjacent TOTAL pair risks exceed vB, v>=2, then

    R_triple/B >= (v-1)^2/2.                         (2.1)

For G=3456, Z=sum_(i in G) z_i, c_0=2 log 2>1, and a=Z/(z_5+z_6),
the accepted anchored entropy envelope is

    R_G/B >= a [R_56/B-1/c_0],                      (2.2)

because H_G<=H_0<=B and c_0 Z<=H_G. The mass-sensitive upper bound is

    R_G <= H_G+(L+1)Z <= B+(L+1)Z.                  (2.3)

Recoding atom 2 into a cell lying entirely to its right multiplies
the whole partition risk by at most 1+A_2/Z_receiver, where
A_2=m_2(1-x_2). This follows from monotonicity of h(q)/q for the
zero-label mean q. Removing atom 2 from its old cell only reduces
risk. Applying one recoding at all layers preserves ancestry; splitting
a resulting cell further reduces risk.

We also use monotonicity in both variables of

    F(a,b)=(a+b)log(a+b)-a log a-b log b.

The cheap pair gives R_23<=rho_23<=B. In particular, if
A_2>=alpha Z_* and m_3 x_3>=beta Z_*, then

    B >= F(alpha Z_*,beta Z_*)
      >= beta Z_* log(1+alpha/beta).                (2.4)

The H_0 correction is never discarded: rho_ij>rB implies
d_ij>(r-1)B, and hence R_ij>(r-1)B and z_i/z_j>r-1.

All explicit candidates below are chains with at most the respective
capacities. Those with fewer cells after a recoding are already legal.
If exact counts are wanted, retain the exact-five partition and split
coarser cells along its blocks successively; costs cannot increase.

## 3. Old parent 12|3456, shape A

Use the following actual 2/3/4 chain, whether or not its third layer
equals the independently supplied S_3:

    12|3456  <-  12|345|6  <-  1|2|345|6.

The third-layer risk obeys

    H_0+d_12+(R_345-H_3-H_4-H_5)
    <= R(P_3)+R(S_4) <= tU_3+tU_4 <=2tU_3.

The other two ratios are at most t. Any fine pair 34 or 45 is already
inside its fourth layer. Therefore, if tau>rt and r>=16, both
rho_34 and rho_45 exceed rB. Equation (2.1) gives

    R_345/B > (r-2)^2/2 >= r^2/4.                  (3.1)

The costly-middle assumption contains
H_0+d_34+d_56>2tU_4, whereas
H_0+d_34<=R(S_4)<=tU_4. Consequently

    d_56>tU_4>=R_345>r^2B/4.                      (3.2)

Thus

    z_3>(r-1)z_4,  z_4>(r-1)z_5,  z_5>(r^2/4)z_6.

Put Z_345=z_3+z_4+z_5. These inequalities give
Z_345<=2z_3 and Z<=2Z_345. They also give

    a=Z/(z_5+z_6) > (r-1)^2/(1+4/r^2) >r^2/8.

Together with R_56/B>r^2/4 and (2.2),

    R_G/B > r^4/64.                               (3.3)

The simultaneous recoding of atom 2 into the cell containing 3
produces the explicit complete chain

    1|23456 <- 1|2345|6 <- 1|23|45|6 <- S_23.

The new fourth layer is obtained by first recoding in S_4 and then
splitting 2345 into 23 and 45. The receiver zero masses at the old
second, third, fourth layers are at least Z_345. Its four actual
ratios are at most

    t(1+A_2/Z_345), 2t(1+A_2/Z_345),
    t(1+A_2/Z_345), t.

Failure forces A_2/Z_345>r/2-1. Since m_3x_3>=z_3>=Z_345/2,
(2.4) gives

    B >= (Z_345/2) log(r-1) >= (Z_345/4)log r,
    Z/B <=8/log r.                                (3.4)

Equations (2.3), (3.3), (3.4) imply

    L+1 > (r^4/64-1)log(r)/8
        >= r^4 log(r)/1024,                       (3.5)

where r>=16 is more than sufficient for the last step.

## 4. Old parent 12|3456, shape B

Start from the actual chain

    12|3456 <- 12|3|456 <- 1|2|3|456.

The third risk is at most R(P_3)+R(S_4)<=2tU_3, so the 2/3/4
ratios are t,2t,t. If tau>rt, each of rho_45,rho_56 is greater
than rB. The triple guard yields R_456/B>r^2/4. Costly middle,
now using H_0+d_56<=R(S_4)<=tU_4, forces

    d_34>tU_4>=R_456>r^2B/4.

Hence

    z_3>(r^2/4)z_4, z_4>(r-1)z_5, z_5>(r-1)z_6,
    Z<=2z_3,
    a=Z/(z_5+z_6)>r(r-1)^2/4>=r^3/16.

Also R_56/B>r-1, and therefore R_56/B-1/c_0>r/4.
The anchor again yields R_G/B>r^4/64.

Recode atom 2 into 3 at all layers. The resulting at-most chain is

    1|23456 <- 1|23|456 <- 1|23|456 <- S_23.

The coincident third and fourth partitions are legal at capacities
three and four. Alternatively, split 456 into 4|56 at capacity four.
The old receiver zero masses are all at least z_3, so the actual
ratios are at most t(1+A_2/z_3), 2t(1+A_2/z_3),
t(1+A_2/z_3), t. Failure forces A_2/z_3>r/2-1.
Since m_3x_3>=z_3, (2.4) gives

    B>=z_3 log(r/2)>=(z_3/2)log r,
    Z/B<=4/log r<=8/log r.

The proof of (3.5) now applies unchanged. Notice that none of this
requires the independently supplied S_3 to be the constructed one.

## 5. Old parent 12|3456, shape C

There are three interval coarsenings S_3 of 12|3|45|6.

If S_3=123|45|6, use the chain

    123|456 <- 123|45|6 <- 1|23|45|6 <- S_23.

Its second-layer cost is at most R_123+R_3456<=tU_3+tU_2;
its third layer is the actual S_3; its fourth-layer increase over
S_4 is d_23-d_12<=d_23. Thus its four ratios are at most
2t,t,2t,t.

Otherwise S_3 is 12|345|6 or 12|3|456. It already refines the old
parent, giving an actual 2/3/4 chain with all ratios at most t.
Its fine pair 45 would work whenever rho_45<=rB. Thus failure gives
rho_45>rB and d_45>(r-1)B.

Here H_0+d_12<=R(S_4)<=tU_4. The costly-middle inequalities force

    d_34>tU_4>=rho_45>rB,
    d_56>tU_4>=rho_45>rB.

Consequently, with k=r-1,

    z_3>kz_4, z_4>kz_5, z_5>kz_6,
    Z<=2z_3, a=Z/(z_5+z_6)>1+k^2.

The receiver of atom 2 at capacity four is the singleton 3. Recode
2 into 3 simultaneously. The output fourth layer is 1|23|45|6;
the third layer is respectively 1|2345|6 or 1|23|456; the second
layer is 1|23456; the fine layer is S_23. All first-three ratios
are at most t(1+A_2/z_3). Failure forces A_2/z_3>r-1.
Then (2.4), with m_3x_3>=z_3, yields

    B>=z_3 log r,       Z/B<=2/log r.

Since R_56/B>r=k+1, the anchor gives R_G/B>k^3. Therefore

    L+1 > [(r-1)^3-1]log(r)/2 >= r^3 log(r)/32,
                                                         (5.1)

for r>=16. This proof retains the actual S_3, using it only when
it has verified ancestry under the old parent.

## 6. Explicit normalized bounds

Put D=1+L/log(e+L), Y=L+1 and s=tau/t. In either quartic case,
if s>16, taking r up to s gives s^4 log s<=1024Y. Necessarily
Y>e. If s<=Y^(1/8), then s^4<=sqrt Y<=2D. Otherwise

    s^4 <=8192Y/log Y <=16384D <16^4D.

Here the elementary inequalities sqrt Y<=Y/log Y and
Y/log Y<=2D hold in this range. The case s<=16 is immediate.
Thus tau/T=2s<=32D^(1/4).

For (5.1), the same argument with the split s=Y^(1/6) gives
s^3<=384D<16^3D, or the immediate s<=16 case. Hence
tau/T<=32D^(1/3). The separate constant-price case obeys this too.

## 7. Old parent 1234|56: constant-price cases

For shape B, use

    123|456 <- 1|23|456 <- 1|23|4|56 <- S_23.

The second risk is at most R_1234+R_456<=tU_2+tU_4.
The third risk is exactly H_0+d_23+(R_456-H_4-H_5-H_6),
and hence at most rho_23+R(S_4)<=tU_5+tU_4.
The fourth layer further splits 456, so it has the same 2tU_4
bound. Thus all four actual ratios are at most 2t,2t,2t,t.

For shape A with actual S_3=1|2|3456, or shape C with actual
S_3=12|3|456, use

    123|456 <- 1|23|456 <- 1|23|45|6 <- S_23.

Now R_456<=R(S_3)<=tU_3, giving the second and third ratios
at most 2t. The fourth risk is at most R(S_4)+d_23<=2tU_4:
for A, remove 3 from 345 and join it to singleton 2; for C,
remove 2 from 12 and join it to singleton 3. The fifth ratio is t.

## 8. Cross-witness bridge for shape A under old cut four

For old P_2=1234|56, construct

    1234|56 <- 1|234|56 <- 1|234|5|6 <- S_23.       (8.1)

The third layer follows by recoding 2 into the old matching cell 34.
Its risk is at most (1+A_2/Z_34)R(P_3), Z_34=z_3+z_4.
Independently, recode 2 into the actual S_4 cell 345 and then split
off 5. This produces exactly the fourth layer displayed in (8.1),
whose risk is at most (1+A_2/Z_345)R(S_4).
Since Z_345>=Z_34, the four ratios are at most

    t, t(1+A_2/Z_34), t(1+A_2/Z_34), t.

Their ancestry is visible in (8.1); this is not an assertion that
the old independent S_3 can be joined to the matching witness.
It follows that tau>rt forces A_2/Z_34>r-1.

If rho_34 is known to exceed rB, then z_3>(r-1)z_4, so
Z_34<=2z_3 and the cheap 23 pair converts this failure to the
genuine logarithmic depletion Z_34/B=O(1/log r). Without that
extra condition, posterior order alone does not compare z_3 and z_4.

## 9. Exact remaining branch and rejected shortcut

For the three shapes treated here, every old-cut-two case is closed.
The unresolved old-cut-four cases have actual S_3 ending in singleton
6 and crossing the old cut inside its preceding cell:

* shape A with S_3=12|345|6 or 1|2345|6;
* shape C with S_3=123|45|6 or 12|345|6.

The bridge (8.1) gives an additional genuine failure condition for A,
but does not by itself close these cases. In particular, it would be
invalid to replace Z_34 by z_3 in its receiver budget without an
expensive-34 argument, or to assume 12|345|6 refines 1234|56.

A discarded counterexample sketch made the triple 345 inexpensive
and hoped that all fine alternatives remained costly. For old cut two,
the actual 12|345|6 ancestor and the triple's internal-pair guard defeat
that sketch. Equations (3.1)--(3.5) make this obstruction quantitative.

Numerical executions: zero. No claim of an unrestricted-source upper
bound, external originality, or neural training advantage is made.
