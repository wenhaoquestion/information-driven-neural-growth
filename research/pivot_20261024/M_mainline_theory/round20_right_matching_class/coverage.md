# M20 coverage and a common additive repair

Pure analysis, 2026-10-25. QUESTION.md and protocol.md were read.
Live controls confirmed CONTINUE34_RIGHT_MATCHING_CLASS_ZH.md,
RESUME10, active M20, and absence of all three active STOP files.
Only this round is written. Numerical usage is zero.

The six supplied direct entrances are valid and cover 15 of the
21 exact interval S_3/S_4 interfaces. The remaining six are exactly
those stated in QUESTION.md. A new additive repair below gives a
common necessary inequality for four of these six; it does not by
itself close the whole class.

## 1. Domain and finite list

Keep the actual right parent and matching witness

    P_2=1234|56, P_3=12|34|56, R(P_k)<=tU_k,
    t=2T, rho_23<=tU_5, x_2<=1/2<=x_3.

The actual M9 interval witnesses satisfy S_4 refining S_3 and
R(S_k)<=tU_k. Positive original masses and the finite cheap-cross-half
certificate imply U_5>0; consequently all U_k>0 and t>=2.
Endpoint and repeated posterior means are otherwise permitted.

The affordable matching-middle branch C_4(P_3)<=2tU_4 is covered
by the accepted M14 right-parent interface. Its uniform-threshold
form and boundary extension were recorded in M19 coverage, and no
old proof is rerun here. The remaining branch is

    H_0+min(d_12+d_34,d_12+d_56,d_34+d_56)>2tU_4.  (1.1)

The exact interval S_4 cannot refine the matching P_3 in this branch.
Of the ten exact-four interval partitions, precisely three are such
refinements: those retaining two of 12,34,56. The other seven each
have three exact interval S_3 coarsenings, obtained by merging one
adjacent pair of their four cells. Exactification of the selected
interval pair of witnesses is allowed and decreases risk; it is not
an interval restriction on the globally optimized full hierarchy.

## 2. Verified direct entrances, with four actual ratios

### 2.1 S_4=123|4|5|6 or 1|234|5|6

For the first shape take Q_3=123|4|56, and for the second take
Q_3=1|234|56. In both cases use

    P_2 <- Q_3 <- S_4 <- S_23.

All displayed third cells lie inside the original right parent.
The exact third risk is R(S_4)+d_56<=tU_4+tU_3<=2tU_3.
The four ratios are therefore

    <=t, <=2t, <=t, <=t.                           (2.1)

This does not depend on the supplied S_3. Both shapes' three
coarsenings are covered.

### 2.2 S_4=1|2|3|456

Use the single chain

    123|456 <- 1|23|456 <- 1|23|4|56 <- S_23.

The coarse risk is at most R_1234+R(S_4)<=tU_2+tU_4<=2tU_2.
The third risk is exactly R(S_4)+d_23<=tU_4+tU_5<=2tU_4.
The fourth layer refines that third layer, so its risk is also at
most 2tU_4. The four actual ratios are at most

    2t, 2t, 2t, t.                                (2.2)

The fourth budget is thus checked at its own U_4 scale, not inferred
from a looser third-layer U_3 bound. All actual S_3 choices are covered.

### 2.3 S_4=1|23|4|56

If S_3=123|4|56 or 1|234|56, it refines the original right parent.
The actual P_2,S_3,S_4,S_23 chain has all ratios at most t.

If S_3=1|23|456, use instead the parent 123|456. Its risk is at
most R_1234+R(S_3)<=tU_2+tU_3<=2tU_2. The other three actual
layers are unchanged, giving ratios

    2t, t, t, t.                                  (2.3)

### 2.4 S_4=1|2|345|6 and actual S_3=1|2|3456

Use

    123|456 <- 1|23|456 <- 1|23|45|6 <- S_23.       (2.4)

The coarse risk is at most R_1234+R(S_3)<=2tU_2.
Since R_3456>=H_3+R_456, the new third risk is at most
R(S_3)+d_23<=2tU_3. Since R_345>=H_3+R_45, the new fourth
risk is at most R(S_4)+d_23<=2tU_4. The fifth risk is rho_23.
Thus all four ratios in (2.4) are at most 2t, with the last at most t.

### 2.5 S_4=12|3|45|6 and actual S_3=12|3|456

Use exactly the chain (2.4). Its third and fourth risk differences
from the supplied S_3 and S_4 are both d_23-d_12<=d_23.
The coarse risk is again at most R_1234+R(S_3)<=2tU_2.
The four ratios are bounded by 2t,2t,2t,t.

### 2.6 S_4=1|23|45|6 and actual S_3=1|23|456

Keep these actual third/fourth layers and S_23, and use parent
123|456. Its risk is at most R_1234+R(S_3)<=2tU_2.
The four ratios are bounded by 2t,t,t,t.

All subset-risk comparisons above use TOTAL Shannon entropy:
adding positive-mass atoms cannot decrease a cell's total risk.
No unproved entropy inequality for overlapping groups is used.

## 3. New common additive repair for four residual interfaces

Consider an actual residual S_3 of either form

    L: 123|45|6,       or       M: 1|2345|6.

Its appropriate actual S_4 can be any of the residual shapes listed
in Section 4. Transfer atom 5 from its old third-layer cell to the
singleton 6. Removing it reduces risk by at least H_5, while joining
it to 6 increases risk by exactly H_5+d_56. Thus the new third risk
is at most R(S_3)+d_56. The new third layers are respectively

    Q_3(L)=123|4|56,
    Q_3(M)=1|234|56.

Both refine the original P_2=1234|56. Since d_56<=R(P_3)<=tU_3,
both new third risks are at most 2tU_3.

Use the COMMON fourth layer

    Q_4=1|23|4|56,

which refines either displayed Q_3. Its exact risk is

    R(Q_4)=rho_23+d_56.

The exact-five S_23 refines Q_4. Therefore the single full chain

    P_2 <- Q_3(L or M) <- Q_4 <- S_23              (3.1)

has four actual ratios bounded by

    t, 2t, (rho_23+d_56)/U_4, t.

This proves the finite source-dependent upper bound

    tau <=max{2t,(rho_23+d_56)/U_4}
         <=max{2t,t+d_56/U_4}.                    (3.2)

In particular, if tau>rt with r>=2, then

    d_56>rtU_4-rho_23>=(r-1)tU_4.                (3.3)

This is an actual middle-risk necessary condition, stronger than a
mere z_5/z_6 transfer-ratio condition. It has no label-mass division
and holds without change when x_6=1 or other means coincide.
The original S_4 is not needed in this lemma; its role in identifying
the residual interface does not disguise an extra budget assumption.

The four covered residual interfaces are:

* S_4=1|2|345|6, S_3=1|2345|6;
* S_4=12|3|45|6, S_3=123|45|6;
* S_4=1|23|45|6, S_3=123|45|6;
* S_4=1|23|45|6, S_3=1|2345|6.

For the other two residuals, the actual S_3 is 12|345|6. Transferring
5 to 6 gives the matching P_3=12|34|56, which does not contain 23
inside one cell. Consequently (3.1) is not valid for those two cases;
the cheap fine pair cannot simply be inserted without another budget.

## 4. Complete interface table

The table lists all 21 actual interval interfaces. The word
"residual" means that the direct entrances alone do not settle it;
for four such entries, the new condition (3.3) is additionally proved.

| Actual S_4 | Actual S_3 | Verified status |
|---|---|---|
| 123\|4\|5\|6 | 1234\|5\|6; 123\|45\|6; 123\|4\|56 | Direct (2.1), all three |
| 1\|234\|5\|6 | 1234\|5\|6; 1\|2345\|6; 1\|234\|56 | Direct (2.1), all three |
| 1\|2\|345\|6 | 12\|345\|6 | Residual A1; not covered by (3.3) |
| 1\|2\|345\|6 | 1\|2345\|6 | Residual A2; condition (3.3) |
| 1\|2\|345\|6 | 1\|2\|3456 | Direct (2.4) |
| 1\|2\|3\|456 | 12\|3\|456; 1\|23\|456; 1\|2\|3456 | Direct (2.2), all three |
| 12\|3\|45\|6 | 123\|45\|6 | Residual B1; condition (3.3) |
| 12\|3\|45\|6 | 12\|345\|6 | Residual B2; not covered by (3.3) |
| 12\|3\|45\|6 | 12\|3\|456 | Direct §2.5 |
| 1\|23\|45\|6 | 123\|45\|6 | Residual C1; condition (3.3) |
| 1\|23\|45\|6 | 1\|2345\|6 | Residual C2; condition (3.3) |
| 1\|23\|45\|6 | 1\|23\|456 | Direct §2.6 |
| 1\|23\|4\|56 | 123\|4\|56; 1\|234\|56 | Direct actual right-parent chain |
| 1\|23\|4\|56 | 1\|23\|456 | Direct (2.3) |

The count is 15 directly solved interfaces and exactly six residuals.
No additional residual is hidden in a different coarsening. The
residuals are not claimed solved merely because the finite list is
complete; their new analytic work must come from the other current
notes or further risk arguments.

## 5. What is and is not imported

The accepted M14 affordable-middle theorem explicitly includes the
right parent. M19's full left-class theorem is not applied here.
Reflection would turn cheap 23 into cheap 45 and would not satisfy
M19's hypotheses. No old left-parent m_2/m_3 coarse failure bound is
imported, and no M15 lower family is asserted to satisfy this class.

The direct chains and the additive repair use no positive minority
mass assumption. The original mass floor, actual U_k denominators,
actual same-source T, and freedom of the final noncontiguous at-most
optimization are retained. This coverage note alone does not prove a
cubic rate, a constant rate, or a matching lower bound for the entire
right class.

Numerical executions and runtime: zero. No old file was edited and
no source family was rerun.

## 6. Integration completion

The residual labels above preserve what the direct-budget stage
alone established. The completed THEORY.md now closes all six:
Section5.1 handles both shifted-pair residuals, Section5.2 the
matching-third/triple-fourth case, Section5.3 the left-merged
23/45 case, and Section5.4 both central-third cases. Their uniform
bound is16s(1+L)^(1/3). The independent right_triple.md and
right_pair.md notes record the detailed proofs. No unresolved
interface in the specified right class remains after integration;
its matching lower bound and sharp order are still open.
