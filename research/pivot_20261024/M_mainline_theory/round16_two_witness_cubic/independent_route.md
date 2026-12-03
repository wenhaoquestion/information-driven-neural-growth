# M16 independent route: the second middle bridge and coarse rigidity

Pure analysis, 2026-10-25. The current plan was checked as
CONTINUE30_TWO_WITNESS_CUBIC_ZH.md, authority RESUME10, active task
P09-M16-TWO-WITNESS-CUBIC. All three active STOP paths were absent.
Only this round directory is written. Numerical usage is zero.

This note supplies a second middle-layer bridge, a flat-two rigidity
lemma, and an independent finite check of the double-gap cubic
argument supplied by the other M16 route. It does not recalculate the
accepted M15 source.

## 1. Model and nondegeneracy

Use the actual two witness chains specified in QUESTION.md, with
t=2T, h=U_5, lambda=U_4/U_5, B=th and C=tU_4=t lambda h.
Write H_i=m_i h_binary(x_i), H_0=sum H_i, and
rho_ij=H_0+d_ij. The notation h=U_5 in this note is not the binary
entropy function. Put

    Y_12=m_1x_1+m_2x_2, B_3=m_3x_3,
    A_2=m_2(1-x_2), z_i=m_i(1-x_i) (i>=3),
    Z_G=z_3+z_4+z_5+z_6, G=3456.

The meaningful ratio domain is U_5>0; it implies U_k>0 for k=2,3,4.
In fact the stipulated finite cheap-cross-pair certificate forces this:
A_2>=m_2/2>0 and B_3>=m_3/2>0, so R_23>0 and rho_23<=tU_5 cannot
hold with finite t if U_5=0. Repeated posterior values and endpoints
are otherwise allowed. T>=1 and hence t>=2.

## 2. A second actual middle bridge

In addition to the question's bridge using d_12, take the exact chain

    12|3456 <- 12|34|56 <- 1|2|34|56 <- S_34 or S_56.

Its fourth-layer risk is exactly

    H_0+d_34+d_56 = R(S_4)+d_34-d_23.

Therefore the four actual ratios, in capacity order, are bounded by

    t, t, t+d_34/U_4, min(rho_34,rho_56)/U_5.       (2.1)

This changes neither the coarse parent nor the actual matching third
layer. Both permitted five-cell refinements are visibly contained in
the displayed fourth layer.

Suppose tau>rt, r>=2, and rho_56<=rB. The question's d_12 bridge
and (2.1) then imply simultaneously

    d_12>(r-1)C,       d_34>(r-1)C.                 (2.2)

For the first bridge the third-layer ratio is at most 2t<=rt; for
(2.1) it is at most t. Thus failure in either case really must occur
at its fourth layer. The U_5 check is supplied by the explicit
rho_56 assumption; it is not inferred from S_4's U_4 budget.

Both gaps occur in the same actual matching witness, so (2.2) gives
the stronger combined statement

    U_3>2(r-1)U_4.                                 (2.3)

Keeping only one gap loses this factor and obscures the simplest
finite constants in the cubic argument.

The rho_56 branch is enough to cover the cheap-fine alternative.
Indeed if rho_56>rB, then S_4 implies lambda>r. If rho_12<=rB,
the d_12 bridge would have d_12<=rB<(r-1)C for r>=2 and hence
would already give price at most rt. Consequently high full price
and rho_56>rB force both rho_12 and rho_56 to exceed rB, which is
the separate fine-failure branch addressed in `fine_branch.md`.

## 3. A flat-two rigidity lemma

**Lemma.** Under the actual S_3/S_4/S_23 certificates, tau>2t implies

    U_2=R(12|3456).

Thus the given old parent is itself flat optimal in the high-price
regime, even though the question only assumes its ratio is at most t.

**Proof.** A flat binary Shannon two-cell minimum can be chosen
interval. If its cut is 1 or 3, it is already an ancestor of
S_3=1|23|456, so that entire fine witness becomes a complete chain
with price at most t.

If its cut is 4 or 5, use the different parent 123|456. Its risk is
at most

    R_123+R_456 <= U_2+R(S_3) <= U_2+tU_3 <=(1+t)U_2.

It too is an ancestor of the actual S_3 and gives complete price at
most 1+t<=3t/2. A one-cell flat parent would likewise already be an
ancestor and give price at most t. These options contradict tau>2t.
Only cut 2 remains, proving the lemma.

For completeness, interval optimality here is a one-layer fact. Freeze
the two reports of a flat minimizer. Expected log loss is affine in
the binary posterior x, and the difference between the two report
losses has a single threshold. Reassignment to the smaller loss makes
an interval partition; recomputing its means cannot increase risk.
Pure reports can be obtained by a limit, or handled with extended
log-loss values. There are only finitely many partitions and cuts, so
continuity gives an interval minimizer also with repeated means and
endpoint means. This does not assert interval optimality for an entire
hierarchy.

This lemma is not required by the shorter baseline-anchoring proof
below, but is an additional finite consequence of the two witnesses.

## 4. Independent check of the coarse entropy budget

Let q=r-1 and suppose tau>rt with r>=2. The two alternative parents
123|456 and 1|23456, followed by the actual S_3/S_4/S_23 chain,
must each have risk greater than rt U_2. The monotone entropy
envelopes from the question imply

    B_3>qY_12,       A_2>qZ_G.                     (4.1)

When a receiver label mass is zero, these are read directly: its
left side is positive, so the inequality holds without division.

For any two aggregate cells of masses at least gamma, the original
mass entropy bound gives, for either choice of binary label,

    R_merge-H_input <=(L+1)(total chosen-label mass).

Compare each new parent with the old P_2, whose risk is at most tU_2.
Moving atom 3 from the right parent to the left increases total risk
by at most the merge gap between 12 and 3, hence at most
(L+1)(Y_12+B_3)<=2(L+1)B_3 by (4.1).
Moving atom 2 from the left parent to the right analogously increases
risk by at most (L+1)(A_2+Z_G)<=2(L+1)A_2.
Therefore

    q t U_2 < 2(L+1) min(A_2,B_3).                 (4.2)

The pair 23 has zero-label mass at least A_2 and one-label mass at
least B_3. Monotonicity of the homogeneous binary entropy F and the
entropy chord yield

    rho_23>=R_23>=2 log(2) min(A_2,B_3).

Using rho_23<=th in (4.2) gives the finite bound

    L+1 > log(2) q U_2/h.                          (4.3)

This calculation retains the given t approximation to P_2. The
rigidity lemma could strengthen it slightly, but is unnecessary.

## 5. Finite independent verification of the cubic double-gap branch

Assume r>=16, tau>rt and rho_56<=rB, so (2.2) holds. First suppose
t<=r/2. Write

    D=R_456, Z_56=z_5+z_6, Z_456=z_4+Z_56,
    H_G=H_3+H_4+H_5+H_6<=H_0<=h.

The actual unrestricted U_3 is no greater than R(S_3), and
R(S_3)=H_1+R_23+D<=rho_23+D<=th+D. Combining this with (2.3),

    D/h>2q lambda-t>q lambda.                     (5.1)

Here q lambda>t because q=r-1>r/2>=t and lambda>=1.
Moreover D>2tU_4=2C: indeed

    (2q-2t)lambda-t >= r/2-2>0.

If Z_56>0, monotonicity of h_binary(y)/y for zero-label mean y gives

    D <=(1+z_4/Z_56)R_56.

Since R_56<=R(S_4)<=C, D>2C forces z_4>Z_56. If Z_56=0, then
x_5=x_6=1; D>0 forces z_4>0, so the same strict inequality follows
directly. Thus in all cases

    z_4>0,       Z_456<2z_4.                      (5.2)

The total pair envelope is

    R_34 <=(1+z_3/z_4)H_4.

It includes the contribution of atom 3: this is the direct entropy
ratio envelope for the merged cell, not an omission of H_3. Since
H_4<=h and R_34>d_34>q t lambda h,

    z_3/z_4>q t lambda-1.

Put a=Z_G/Z_456. Equations (5.2) and q t lambda>=30 give

    a>q t lambda/4.                               (5.3)

Apply the accepted anchored entropy envelope to the group G and its
subcell 456. Its proof uses only M_G>=M_456, H_G<=h and
2log(2)Z_G<=H_G:

    R_G/h >=a[D/h-1/(2log 2)].

Equations (5.1)--(5.3) imply

    R_G/h>q^2 t lambda^2/8.

The original actual P_2 budget, without any flat optimality claim,
gives R_G<=R(P_2)<=tU_2. Therefore

    U_2/h>q^2 lambda^2/8.

Insert this into (4.3):

    L+1>log(2)q^3 lambda^2/8>r^3/128,              (5.4)

using lambda>=1, q>=r/2 and log 2>1/2.

For the complementary range t>r/2, the accepted M8 total-risk bound
is

    tau <=[1+sqrt(L+1)]/log 2 <=4sqrt(L+1).

Together with tau>rt>r^2/2 it implies

    L+1>r^4/64>=r^3/4,

which is stronger than (5.4). Thus the double-gap branch has the
unconditional finite implication

    tau>rt, r>=16, rho_56<=rtU_5
       => L+1>r^3/128.                            (5.5)

The key additional power comes from the two gaps entering the same
matching U_3 certificate, then the actual S_3 forcing a large 456
cell. The amplification is measured against h=U_5, not against the
larger fourth-layer budget C. This is why lambda never gets hidden
inside an alleged absolute constant.

## 6. Endpoint and repeated-posterior audit

The proof's only divisions by right-side minority masses occur after
(5.2), which has shown z_4>0 and Z_456>0. Z_56=0 has been treated
separately and is allowed. It would be incorrect to infer D=0 from
Z_56=0 alone; only Z_56=z_4=0 implies D=0.

The zero-label envelope for R_34 is valid with x_3=1/2 or repeated
x_3=x_4. If x_3=x_4 then d_34=0, which is incompatible with the
strict double-gap hypothesis, so that degeneration cannot occur in
this branch. Repetitions elsewhere cause no problem.

The anchored entropy inequality is continuous at pure means and
uses strictly positive total group masses. H_G<=h is automatic even
at endpoints. The general M8 bound extends to this nondegenerate
closed posterior domain by continuity: there are finitely many
partitions and deterministic chains, their total risks are continuous,
and all denominators remain positive in a sufficiently small
neighborhood of any source with U_5>0.

## 7. Failed shortcut retained

A scale sketch with only the d_12 bridge can suggest a fictitious
sqrt(L) normalized example: make d_12 large while reducing the
opposite-side minority parameter. The sketch simultaneously makes
d_34 small, allowing the chain (2.1) to use 34 and 56. Thus one
cannot treat d_12 as the sole middle obstruction. This was a
symbolic parameter observation, not a constructed counterexample or
numerical search.

The general normalized upper bound still requires the separate
fine-failure branch. This note verifies the double-gap branch and the
additional rigidity lemma only; it does not claim a result for
unrestricted six-state sources or for other matching configurations.
