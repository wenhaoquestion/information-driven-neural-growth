# Cheap34: bounded next-question reduction and a verified triple234 seed

This note records a new short seed proposed by the root coordinator and
checked by its `cheap34_entry` internal agent. It is not a second review
of M27, not an integration of the whole matching class, and not a claim
that the remaining cheap34 problem is solved. No scientific numerical
work was performed. Only this new note is written.

## 1. Exact intended class and old inputs

Keep the original six indivisible atoms, original mass floor gamma,
ordered binary posteriors including endpoints and ties, true unrestricted
noncontiguous deterministic at-most TOTAL flat minima Uk, and v=U5>0.
Write H0=sum Hi, rho_D=H0+R(D)-sum_{i in D}Hi, ell=1+log(1/gamma),
c0=2log2, p=U2/v, lambda=U4/v. The original target is t=2T, with T
the same-source adjacent benchmark. The left actual certificates are

    P2=12|3456,   R(P2)<=s U2,
    P3=12|34|56,  R(P3)<=s U3,
    rho34<=s v,   s>=2.

The right-parent version is the exact reflection obtained by reversing
the original atom order and swapping the binary labels. This preserves
cheap34 and the original mass floor and objectives. It does not invoke
an old cheap12 or cheap23 theorem at a different fine-pair location.

The accepted inputs used below are M20's ordered three-aggregate TOTAL
entropy product, M21's original-union directional bound
J(A,B)<=ell min(Z_A,Y_B) for ordered means, and F(a,b)>=c0 min(a,b).
All are valid at endpoints and ties. No new coordinate division occurs.

## 2. Finite target reduction, not the scientific endpoint

At t=2T, M9 gives an actual nested exact interval S4 refining S3 with
R(Sk)<=t Uk. This pair is independent of the original P2/P3. For a
general s, these independent budgets must be separately assumed.

If C4(P3)<=2t U4, choose a matching fourth refinement retaining cheap34.
Its risk is at most C4+d34<=3t U4, and P2,P3,Q4,S34 is one complete
chain of price <=3t. This is the old insertion interface.

In the costly branch C4(P3)>2t U4, both matching fourth risks

    rho34+d12,   rho34+d56

exceed 2t U4. Since rho34<=tv<=tU4, d12,d56>tU4. Any actual S4
containing original pair12 or56 would have risk at least H0+d12 or
H0+d56, respectively, and is excluded. Of the ten exact interval
fourth shapes, precisely these three remain:

    B=1|234|5|6,   C=1|2|345|6,   F=1|23|45|6.

For actual C of budget sU4, the chain

    P2 ->12|345|6 ->C ->S34

has prices at most (s,2s,s,s): its third risk is R(C)+d12 and the
matching certificate bounds d12<=sU3. This direct result does not use
the actual independent S3 or the costly condition.

## 3. Universal cheap34 failure inequalities

Assume the three original certificates at s>=2 and tau>rs, r>=16.
Put q=r-1. The two complete chains

    P2 ->P3 ->12|34|5|6 ->S34,
    P2 ->P3 ->1|2|34|56 ->S34

have only their fourth layer potentially above rs. Their exact fourth
risks are rho34+d12 and rho34+d56. Therefore

    d12,d56>q s U4.                                      (1)

The different complete chain

    P2 ->12|345|6 ->1|2|345|6 ->S34

has fourth risk rho345 and third risk rho345+d12. If rho345<=q s U4,
the actual matching budget d12<=sU3 bounds the third price by rs;
every other price also fits. Consequently

    rho345>q s U4,
    R345>=rho345-v>(r-2)s U4.                            (2)

The outside intrinsic entropy is explicitly subtracted in (2). These
are TOTAL-risk statements; rho345 is not identified with R345.

Apply M20 to the ordered original aggregates 34,5,6. Its input is

    R34+H5+H6 <= rho34 <=s v,

and its merged risk is R3456<=sU2 from the actual left parent. Thus

    R345 * R56 <=s² U2 v.

Both left factors have actual lower bounds from (1)--(2), giving

    p>(r-2)(r-1)lambda².                                (3)

No right-parent budget is borrowed. Statement (3) holds under the
original three certificates and failure, without any independent
S3/S4 or costly premise.

## 4. New B seed closes every actual third ancestor

Assume additionally only the actual B=1|234|5|6 with R(B)<=sU4.
Set Q3=1|234|56. Its exact risk is R(B)+d56<=sU4+sU3<=2sU3.
Both C4=1234|56 and C1=1|23456 are coarse ancestors of Q3, and
each of the two chains

    Cj ->Q3 ->B ->S34

is complete. Their last three prices are at most (2s,s,s). Thus strict
failure for r>=16 forces each coarse risk above rsU2. Relative to the
actual left parent, their exact excesses satisfy

    R(C4)-R(P2)=J(12,34)-J(34,56)<=ell Y34,
    R(C1)-R(P2)=J(2,3456)-d12<=ell Z2.

Hence ell Y34,ell Z2>q s U2. The actual B budget pays

    s U4>=R234>=F(Z2,Y34)>=c0 min(Z2,Y34),

so the correct group-entropy obstruction is

    ell>c0 q U2/U4 = c0 q p/lambda.                      (4)

Combining (3)--(4) and lambda>=1 gives

    ell>c0(r-1)²(r-2)lambda>r³/8.                        (5)

For the last relaxed bound r>=16 suffices: r-1,r-2>=r/2 and c0>1.
Taking r=16ell^(1/3) contradicts (5) under strict failure and proves

    tau<=16s ell^(1/3).                                 (6)

This B theorem has no midpoint condition, does not use the actual S3,
and has no costly premise. All output cells are nonempty original-state
unions; positive v keeps the original normalized risks defined. Entropy
monotonicity, the directional bound, and the product allow ties/endpoints,
and no division by a label mass was introduced. At s=t=2T, (6) gives
tau/T<=32ell^(1/3) for this specified fourth shape.

## 5. A bounded F exit and the precise remaining interface

After the target costly reduction and the B/C results above, only

    F=1|23|45|6

remains initially, with one of the actual third ancestors

    123|45|6,   1|2345|6,   1|23|456.

The cheap five-cell S34 does not refine F. Appending S34 to an old
cheap23/cheap12 fixed-witness theorem is therefore illegal. Moving3
into the cell45 or moving4 into23 does not automatically cost d34:
the receiver is a larger cell and its posterior changed. A proposed
relabel must have its full actual risk paid.

The internal `f_interfaces` agent found the following short additional
exit during its bounded check; the `cheap34_entry` agent checked the
whole chains and normalization here. No further F exploration is made.

First, the accepted true flat2 inequality p<=1+ell/c0 and (3) already
give, for r>=16,

    lambda>=sqrt(r) ==> ell>c0[(r-1)(r-2)r-1]>r³/8.      (7)

Thus all F branches may be restricted, under failure below the cubic
threshold, to lambda<sqrt(r). This is a failure-test range, not a
new source class or a source-independent bound on lambda.

For the actual third S3=1|23|456, there is a complete cubic exit without
any new entropy lemma. If lambda<=r, the exact fine partition S23 has
rho23<=R(F)<=sU4=s lambda v<=rs v. It is affordable at the tested
fine price, although not necessarily at the fixed common price s.
Each of the two actual whole chains

    123|456 ->S3 ->F ->S23,
    1|23456 ->S3 ->F ->S23

has its three finer prices at most (s,s,rs). Their coarse risks must
therefore exceed rsU2. Relative to the original left P2, their increases
are bounded by ell Y3 and ell Z2, respectively. Thus

    ell Y3,ell Z2>(r-1)sU2.

The actual R23<=R(F)<=sU4 pays F(Z2,Y3)>=c0 min(Z2,Y3), proving

    ell>c0(r-1)p/lambda
       >c0(r-1)²(r-2)lambda>r³/8.                       (8)

If lambda>r, (7) applies. Hence this actual retained23 third ancestor
also satisfies tau<=16s ell^(1/3), without declaring 23 cheap at fixed s.
No layer of one candidate chain is combined with another candidate.

The two genuinely unclosed actual F configurations after this finite
check are therefore

    S3=123|45|6,       S4=1|23|45|6,
    S3=1|2345|6,      S4=1|23|45|6.

For the central third, the M9 pair-insertion attempt is exactly the
4+1+1 exception: 34 touches both old pairs23 and45. For the first
third, 34 crosses two third-layer cells. These are missing sufficient
repairs, not lower bounds or evidence of a faster legal source family.
At lambda<sqrt(r), rho23 and rho45 are both within the rs v test
budget, so either can serve as a fine output only when all coarser
layers of the same candidate chain have actually been paid.

The next task still needs a true compatible chain or entropy argument
for those two configurations (or a legal faster counterexample).
This bounded reduction makes that task concrete; it does not claim
the whole cheap34 or matching class is solved.

General G6, cheap34 matching lower families, external originality, and
the old full mathematical and neural quality/scale/total-cost obligations
remain open. Scientific numerical executions and runtime: zero.
