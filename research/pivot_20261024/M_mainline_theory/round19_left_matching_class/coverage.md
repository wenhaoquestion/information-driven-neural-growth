# M19 finite coverage of the left matching class

Pure analysis, 2026-10-25. Controls checked: current plan
CONTINUE33_LEFT_MATCHING_CLASS_ZH.md, authority RESUME10, active task
P09-M19-LEFT-MATCHING-CLASS; all three active STOP paths were absent.
Only this round is written. Numerical usage is zero.

This note verifies the finite coverage needed in the main M19 proof.
It replaces the two relevant old M15 auxiliary routes by a short,
current-round entropy lemma. None of the longer M15 quartic/logarithmic
arguments is assumed. After the constructions below, the only two
configurations requiring the other new M19 proofs are exactly Cross1
and Cross2 stated in QUESTION.md.

## 1. Domain and the affordable-middle reduction

Use the actual matching certificate

    P_2=12|3456, P_3=12|34|56, R(P_k)<=tU_k,
    t=2T, rho_23<=tU_5, x_2<=1/2<=x_3.

All flat U_k and the full price allow arbitrary noncontiguous
deterministic at-most partitions. Original masses are positive and
at least gamma. Write v=U_5, ell=L+1, C=tU_4.

A finite cheap cross-half certificate implies v>0, since
m_2(1-x_2)>0 and m_3x_3>0 give R_23>0. Thus all U_k>0 and t>=2.
Endpoint means and repeated means remain allowed.

If C_4(P_3)<=2tU_4, apply the accepted M14 threshold interface under
its actual matching and cheap-cross-pair hypotheses. M14 explicitly
records in its THEORY.md, Section 8, that its proof works for any
uniform threshold s>=1 supplying the matching certificates, the
condition C_4(P_3)<=2sU_4, and rho_23<=sU_5. Its conclusion is
tau<=32s[1+L/log(e+L)]^(1/3). Taking s=t gives at most
64T ell^(1/3). The extension of M14's strict-mean statement to the
present closed posterior domain is detailed in Section 9.

For all remaining work assume

    H_0+min(d_12+d_34,d_12+d_56,d_34+d_56)>2C.     (1.1)

The accepted M9 factor-two adjacent intervalization supplies actual
exact interval S_4 refining exact interval S_3 with ratios at most t.
If initially needed, adding interval boundaries exactifies these
two nested capacities without increasing risk. No full-hierarchy
intervalization is invoked.

An interval exact-four partition is either one interval triple plus
three singletons or two disjoint interval pairs plus two singletons.
Of the ten such shapes, the three retaining two of 12,34,56 refine
P_3. They cannot have risk <=C under (1.1). Thus exactly the seven
shapes listed in Section 8 remain. Each has exactly three interval
exact-three coarsenings, obtained by merging one adjacent pair of
its four cells.

## 2. A short current-round right-path lemma

**Lemma.** Let r>=16 and t>=2. If

    rho_34>rtv, rho_45>rtv, rho_56>rtv,

then

    ell>r^3/32.                                    (2.1)

Only the original mass floor and the fact that atoms 3,4,5,6 are
on the right posterior half are used. There is no hierarchy premise.

**Proof.** Put s=rt>=32, k=s-2>=s/2, c_0=2log 2>1,
z_i=m_i(1-x_i), Z_G=sum_(i=3)^6 z_i, G=3456.
The baseline correction gives each TOTAL pair risk
R_34,R_45,R_56>(s-1)v. The positive R_56 forces z_5>0 by ordering,
and therefore z_4>0 as well.

For an earlier atom i and later receiver j with z_j>0,
monotonicity of h(y)/y for zero-label mean y gives

    R_ij <=(1+z_i/z_j)H_j <=(1+z_i/z_j)v.

Consequently z_3>kz_4 and z_4>kz_5. If z_6>0, it also gives
z_5>kz_6; if z_6=0, no division is made. In either case
Z_56=z_5+z_6<=2z_5. Thus

    a=Z_G/Z_56>k^2/2.

The elementary entropy anchor at 56 is

    R_G>=aR_56-Z_G(1+log a).

Since c_0Z_G<=H_G<=H_0<=v and 1+log a<=a,

    R_G/v>=a(R_56/v-1/c_0)>k^3/2>=s^3/16.         (2.2)

The original mass floor supplies the upper bound

    R_G<=H_G+ell Z_G<=v+ell v/c_0.                 (2.3)

For clarity, (2.3) follows by using Z_G>=m_i(1-x_i) for each i,
M_G<=1 and m_i>=gamma in the entropy upper envelope; zero-label
terms with x_i=1 contribute zero. Summing gives
R_G<=ell Z_G+sum z_i log(1/(1-x_i))<=ell Z_G+H_G.

Combining (2.2)--(2.3),

    ell>c_0(s^3/16-1)>=s^3/32>=r^3/32.

This proves the lemma. All divided label masses were proved positive,
and z_6=0 was handled directly.

This replaces the only expensive-label path consequences needed from
M15's `opposite_bridge.md`. It does not import that file wholesale.

## 3. Four-cell shape 123|4|5|6: a direct chain

For every actual S_3 coarsening of this S_4, use instead

    123|456 <- 123|4|56 <- 123|4|5|6 <- S_23.

The third risk is R(S_4)+d_56<=tU_4+tU_3<=2tU_3.
The second risk is at most R(S_4)+R_3456<=tU_4+tU_2<=2tU_2.
The four actual ratios are therefore bounded by

    2t, 2t, t, t.                                  (3.1)

The old actual S_3 is not needed.

## 4. Two fixed-factor transfers

The accepted M16, M17 and M18 proofs are uniform in the displayed
witness threshold: if their respective actual certificates hold with
one number s>=2, their proofs give tau<=16s ell^(1/3). In those
proofs, the identity t=2T is used only to conclude t>=2 and to convert
the last bound to a normalized one; it is not used in an intervening
risk or entropy comparison. Their large-threshold uses of M8 are
also valid for any such s. The present source's T is not redefined.

### 4.1 Shape 1|234|5|6, any actual S_3

Keep this S_4 and form Q_3=1|234|56. Then

    R(Q_3)=R(S_4)+d_56<=tU_4+tU_3<=2tU_3.

Use the original P_2/P_3 and cheap S_23 unchanged. These give all
M18 certificates with s=2t: the original matching ratios and the
fourth/fifth ratios are at most t<=s, and the new third ratio is
at most s. The accepted M18 theorem yields

    tau/T<=64 ell^(1/3).                           (4.1)

This works for all three actual coarsenings of S_4.

### 4.2 Shape 1|2|3|456, any actual S_3

Form the compatible M16 pair

    Q_3=1|23|456, Q_4=1|23|4|56.

Here R(Q_3)=R(S_4)+d_23<=tU_4+tU_5<=2tU_3.
Moreover Q_4 refines Q_3, and the same bound before replacing U_4
by U_3 gives R(Q_4)<=R(Q_3)<=2tU_4.
The original matching witness and cheap23 certificate still have
ratios at most t. Thus all M16 hypotheses hold with s=2t, and

    tau/T<=64 ell^(1/3).                           (4.2)

The construction verifies both new middle budgets; it does not
infer the fourth budget merely from a third-layer U_3 bound.

## 5. Shape 1|2|345|6: all three actual coarsenings

The actual S_3 is again unnecessary. Construct the actual 2/3/4 chain

    P_2 <- Q_3=12|345|6 <- S_4=1|2|345|6.

Its ratios are at most t,2t,t because
R(Q_3)=R(S_4)+d_12<=tU_4+tU_3<=2tU_3.
Both S_34 and S_45 refine this fourth layer.

If tau>rt with r>=16, either fine choice would give a successful
full chain unless its cost exceeds rtv. Therefore

    rho_34>rtv, rho_45>rtv.                       (5.1)

Refinement gives rho_34<=R(S_4)<=C. The costly-middle assumption
(1.1) includes H_0+d_34+d_56>2C, so

    d_56>2C-rho_34>=C>=rho_34>rtv.

Thus rho_56>rtv as well. The right-path lemma gives ell>r^3/32.
Taking r=16 ell^(1/3) rules out complete-chain failure and yields

    tau/T<=32 ell^(1/3).                           (5.2)

This finite argument uses only the applicable risk identities behind
the old M15 route. It neither assumes nor needs its quartic or
logarithmic strengthening, and it covers every actual S_3 here.

## 6. Shape 12|3|45|6

Its three exact interval coarsenings must be handled with their
actual ancestry.

### 6.1 Actual S_3=123|45|6

Replace the fourth layer by Q_4=1|23|45|6. Its risk changes by
d_23-d_12, so R(Q_4)<=R(S_4)+d_23<=2tU_4.
Use the complete chain

    123|456 <- S_3=123|45|6 <- Q_4 <- S_23.

The second risk is at most R(S_3)+R_3456<=tU_3+tU_2<=2tU_2.
The four ratios are bounded by

    2t, t, 2t, t.                                  (6.1)

### 6.2 Actual S_3=12|345|6 or 12|3|456

In both cases the actual S_3 refines the old P_2, and S_4 refines
S_3. Thus P_2,S_3,S_4,S_45 is a complete chain whose first three
ratios are at most t. Under tau>rt, it forces rho_45>rtv.

Here rho_12<=R(S_4)<=C. The two inequalities in (1.1) involving
d_12 imply

    d_34>C, d_56>C.

Also rho_45<=R(S_4)<=C. Hence rho_34,rho_56>rtv and all three
right-side pair conditions hold. The right-path lemma proves the
same normalized bound (5.2). This uses the ACTUAL compatible
S_3; it does not attach 123|45|6 to the old cut 2 by assertion.

## 7. The two shapes already retaining 23

### 7.1 S_4=1|23|45|6

* If S_3=123|45|6, the complete chain
  123|456 <- S_3 <- S_4 <- S_23 has four ratios at most
  2t,t,t,t, since R_123+R_456<=R(S_3)+R_3456.
* If S_3=1|2345|6, this is precisely the accepted M17 configuration
  with threshold t, giving tau/T<=32 ell^(1/3).
* If S_3=1|23|456, this is precisely the new M19 Cross1 configuration.
  It requires the separate new Cross1 proof; no M16/M17 stitching is
  asserted here.

### 7.2 S_4=1|23|4|56

* If S_3=123|4|56, use 123|456 <- S_3 <- S_4 <- S_23.
  The four ratios are at most 2t,t,t,t by the same subset-risk bound.
* If S_3=1|234|56, this is precisely the new M19 Cross2 configuration.
  It requires the separate new Cross2 proof.
* If S_3=1|23|456, this is precisely the accepted M16 configuration
  with threshold t, giving tau/T<=32 ell^(1/3).

All fine layers in this section retain 23 inside the displayed
four-cell layer, so their actual ratio is at most t.

## 8. Exhaustive interval-interface table

This table records the results above, rather than serving as their
proof. Every row lists all three exact interval S_3 coarsenings.

| Actual S_4 | Actual S_3 | Verified interface |
|---|---|---|
| 123\|4\|5\|6 | 1234\|5\|6; 123\|45\|6; 123\|4\|56 | Direct full chain (3.1), independent of S_3 |
| 1\|234\|5\|6 | 1234\|5\|6; 1\|2345\|6; 1\|234\|56 | M18 with s=2t, (4.1) |
| 1\|2\|345\|6 | 12\|345\|6; 1\|2345\|6; 1\|2\|3456 | New right-path argument, (5.2), independent of S_3 |
| 1\|2\|3\|456 | 12\|3\|456; 1\|23\|456; 1\|2\|3456 | M16 with s=2t, (4.2) |
| 12\|3\|45\|6 | 123\|45\|6 | Direct full chain (6.1) |
| 12\|3\|45\|6 | 12\|345\|6; 12\|3\|456 | Actual old-parent chain and right-path argument, §6.2 |
| 1\|23\|45\|6 | 123\|45\|6 | Direct full chain, §7.1 |
| 1\|23\|45\|6 | 1\|2345\|6 | Exact M17 hypotheses |
| 1\|23\|45\|6 | 1\|23\|456 | New Cross1, and no other residual |
| 1\|23\|4\|56 | 123\|4\|56 | Direct full chain, §7.2 |
| 1\|23\|4\|56 | 1\|234\|56 | New Cross2, and no other residual |
| 1\|23\|4\|56 | 1\|23\|456 | Exact M16 hypotheses |

The displayed mathematical vertical bars are cell separators. The
seven S_4 shapes and their three coarsenings account for all 21
actual interval interfaces after the affordable-middle reduction.

## 9. Coverage conclusion and boundaries

All cases except the two explicitly named new Cross1/Cross2
configurations are proved here or satisfy an accepted theorem with
every actual certificate checked. Their common normalized upper
constant can be taken as 64. If the two new cross configurations
have constants C_1,C_2, the entire left matching class consequently
has constant max(64,C_1,C_2). This statement does not presuppose
those new proofs; they are the only remaining mathematical input.

The table and constructions permit endpoint means and repeated means.
The right-path lemma proves the positive denominators it uses, while
the accepted M16--M18 proofs already include these boundary cases.

For the M14 strict-mean formulation only, fix the original masses and
let x_i(epsilon)=(1-epsilon)x_i+epsilon y_i with
y=(.1,.2,.6,.7,.8,.9). These approximants are strictly ordered,
interior, and retain x_2(epsilon)<1/2<x_3(epsilon). The original mass
floor and L are unchanged. On U_5>0, finiteness of the partition,
adjacent-chain and full-chain sets gives continuity of every U_k,
T, tau and C_4(P_3). Write t_epsilon=2T_epsilon. For each fixed
delta>0, the enlarged uniform threshold

    s_epsilon=(1+delta)t_epsilon

eventually has positive slack for every required matching witness,
rho_23, and C_4(P_3)<=2s_epsilon U_4. Apply the accepted uniform M14
interface, then let epsilon tend to zero and finally delta tend to
zero. This preserves the constant 32s, and hence the original
normalized constant 64. It does not presume that equality-constrained
certificates survive a perturbation at their unexpanded threshold.

Exactification of the selected interval pair of witnesses never
restricts the globally optimized output. No old source was rerun,
and no right-parent, nonmatching, or same-half-fine configuration
was silently included.

Numerical executions and runtime: zero. No old-round file was edited.
