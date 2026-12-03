# M20 bounded proof and integration review

Completed on 2026-10-25. This was a bounded analytic check of the
right-parent branch arguments and their integration in `THEORY.md`.
No numerical evaluation, source-family rerun, old-proof re-audit,
or further mathematical question was started.

## Review roles

The reviewer authored `coverage.md` and `product_bridge.md`, including
the ordered entropy product inequality. The reviewer's verification
of that lemma is therefore an AUTHOR check, not an independent
review. The root agent separately checked its mixed derivative,
canonical reduction and rectangle inequality before incorporating it
into the main draft; that is the independent product-lemma check.

The separate `lower_interface` branch also completed a bounded
independent check of the new product lemma: the mixed derivative,
rectangle orientation, the respective added w/u canonical components,
H'<=H, and the p=0/1 and l/k=0 boundary cases all passed, with
constant one. This additional check was performed by another branch's
author, not by this lemma's author, and is distinct from this reviewer's
independent check of the main branch arguments below.

The reviewer independently checked the other agents' `right_triple.md`
and `right_pair.md` arguments, the root's new central branch, and
the final main-draft integration. The product lemma's statement and
constant in the integrated draft were checked for consistency with
the saved derivation, without presenting that author check as a second
independent proof review.

**Verdict:** no blocking error or required formatting correction was
found. The main theorem is proved for its stated right matching class.

## 1. Common actual-chain conditions

The constructed fourth layer Q_4=1|23|45|6 has risk at most 2sU_4
for either shifted input shape. It genuinely refines the new third
layer 1|23|456. Thus the chain with coarse parent 123|456 forces
D=R_456>(r-1)sU_3 under full failure. Its third and coarse budgets
are each checked directly; the new parent is not assumed low-price.

The simultaneous 5-to-6 repair in an actual third layer
123|45|6 or 1|2345|6 is additive. It produces a third layer under
the original right parent with cost at most 2sU_3. Its common fourth
layer has exact risk rho_23+d_56. Hence d_56>(r-1)sU_4 follows
without any z_6 denominator. This step retains the original s and
does not silently double every certificate.

The two triple-four repairs have exact third risks rho_E+d_56,
E=123 or 234. Their affordability follows only after the proved
U_3>(r-1)U_4 gap. Both triples contain the genuinely cheap pair 23,
and each chain refines the original right parent. The resulting
rho-to-TOTAL conversion retains the at-most-U_5 outside baseline.

## 2. Use of the new product inequality

The aggregate means in the application 1,23,4 are ordered, and
their input entropy is H_1+R_23+H_4<=rho_23<=sU_5.
The new lemma's constant one therefore gives the main draft's

    U_2/U_5>(r-1)^2 (U_4/U_5)^2.

The original actual P_2 contains 1234, which is the group whose
risk is lower-bounded. This is the correct coarse certificate.
The preliminary notes' weaker bound with divisor 25 remains valid;
the stronger main estimate only improves later inequalities.

The integrated log-supermodularity rectangle has the correct
orientation. Its canonical pair risks dominate the original pair
risks, while the canonical input entropy is no larger than the
original H. The pure-middle endpoint cases are handled before any
division by p or 1-p. These statements match the saved author proof
and the root's separate check.

## 3. Independent check of the shifted matching-third cases

For the common large-R_34 case, D>(r-1)R_56 and
D>(r-1)R_34 follow from actual matching budgets. If Z_56=0,
positive D forces z_4>0 and Z_456=z_4 directly. Otherwise the
ordered entropy envelope gives Z_456<=2z_4. The anchor at 456 then
uses a legitimately positive denominator and yields a cubic lower
bound for R_3456/U_5. Its upper comparison is the original-mass
entropy bound, not a claim that 3456 is an actual parent cell.

For S_4=12|3|45|6 and R_34<=rU_5, the matching fourth repair
retaining 12 and 34 costs at most sU_4+rU_5<=rsU_4. The finest
pair 34 costs at most (r+1)U_5<=rsU_5. Thus this small-R_34 case
really is an immediate complete-chain contradiction, independent
of the supplied third-layer shape.

For S_3=12|345|6 and S_4=1|2|345|6, the tested matching repair
forces d_56 large, so the two triple repairs and the product bridge
apply. The subsequently tested left parent 12|3456 has the ACTUAL
S_3/S_4 as its descendants. Its failure forces
R_3456>(r-1)sU_2. This is a new candidate-parent test; no left-class
coarse inequality is imported. All four risk denominators remain
the original unrestricted U_k.

## 4. Independent check of the pair and central cases

For actual S_3=123|45|6, the parent 123|456 is a true ancestor.
The third/fourth/fifth prices are s,2s,s, so full failure makes
D>(r-1)sU_2. The product-based coarse lower bound and the right-side
mass-floor estimate immediately give the required cubic obstruction.

For actual S_3=1|2345|6, the four-layer resource and pair resource
are correctly kept separate:

    R(Q_4)<=2sU_4,       rho_45<=sU_4.

Both hold for actual 1|2|345|6 as well as for actual 1|23|45|6.
Consequently the two central residuals are treated at the ORIGINAL
uniform threshold s, with no source-dependent or fixed factor hidden
in the final constant.

When R_34<=rU_5, fine 34 is affordable because r+1<=rs. Moving
2 to singleton 1 produces 12|345|6 at cost at most 2sU_3. If
rho_345<=rsU_4, its actual triple-four chain under the newly tested
left parent has all finer budgets checked; coarse failure gives
R_3456>(r-1)sU_2 and closes the branch.

In the remaining central tail branch, put q=r-1 and E=R_345.
The main draft correctly obtains

    E>qs lambda U_5,       D>qE>q^2 s lambda U_5.

It does not transfer a budget from the other actual third-layer
configuration. Z_45=0 would force all of 456 pure one and D=0,
so Z_45>0. The actual rho_45 budget then gives
z_3>(q-1)Z_45. Since D>2U_5, the entropy envelope at atom 6
excludes z_6>=Z_45; this reasoning includes the z_6=0 case.
Thus Z_456<2Z_45 and the anchor factor is greater than (q-1)/2.

For r>=16, q-1>=r/2, q>=r/2 and s lambda>=2 give

    [(q-1)/2][q^2 s lambda-1/c_0]>r^3/32.

The mass-floor bound then yields ell>r^3/128. The relaxed constant
has ample margin; no separate large-s case is required.

## 5. Class cover, constants, and boundaries

The 21 exact interval interfaces in the main table agree with the
verified preliminary coverage. Fifteen have direct constant-price
chains, and all six previously residual entries are supplied by the
new branch proofs. The two transfers that originally suggested a
doubled threshold need only a constructed fourth risk 2sU_4; every
test has r>=16, so that price already fits rs.

All costly-middle cases consequently obey

    tau<=16t ell^(1/3)=32T ell^(1/3).

The accepted M14 affordable-middle right-parent theorem supplies
the final common constant 64. The inversion with r=16 ell^(1/3)
and obstruction ell>r^3/128 is correct: it would otherwise imply
ell>32ell.

The main-draft endpoint extension of M9 selects a fixed interval
witness subsequence from finitely many possibilities. Its M14
extension fixes original masses, uses the stated cross-half-preserving
strict posterior perturbation, and adds a fixed positive threshold
slack before taking the two limits. This preserves the original
mass floor and final constants, including equality cases in the
unperturbed certificate. The new branch arguments handle their zero
label masses directly and do not need that perturbation.

The proof makes no right-class lower-bound or Theta-order assertion,
does not assign M15 membership to this class, and does not claim a
general G6 upper bound. It does not identify the right class with a
reflection of the left class. No change to source masses, actual
flat minima, or same-source adjacent denominator occurs.

Numerical runs and runtime: zero. All writes remained in M20.
