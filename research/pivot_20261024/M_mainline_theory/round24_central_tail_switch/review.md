# M24 bounded independent key review

**Disposition: accepted.** The current main proof establishes
\[
 \tau\le16s\ell^{1/3},
 \qquad
 \tau/T\le32[1+\log(1/\gamma)]^{1/3}
 \quad\text{at }s=2T
\]
for the frozen actual central configuration, without a midpoint
condition. I found no mathematical blocker and request no correction.

This is the round's one formal bounded independent key check.
I checked THEORY.md and the main argument in tail56_anchor.md
Sections 1--5. The accepted M22 central threshold exits, its
internal-pair and coarse-failure interfaces, and the M20/M21
entropy interfaces were used at their accepted statement-level
scopes. Their old proofs were not reopened.

I authored direct_exits.md; it is not independently reviewed here
and is unnecessary for the main theorem. The superseded tail-anchor
attempt and additional alternative-route notes are not needed for
this acceptance. Scientific numerical executions: zero.

## 1. Accepted threshold exits retain their actual quantifiers

For \(r\ge16\), \(q=r-1\), and full failure \(\tau>rs\),
the actual fourth witness supplies \(\rho_{45}\le sU_4\).
Thus the accepted internal-pair implication
\(p>(r-2)^2\) applies to this source.

The accepted central interfaces
\[
 \ell>c_0(r-2)u,\qquad \ell Z_2>qsU_2
\]
are used on their respective \(U_3/v\) and \(U_2\) scales.
No denominator is upgraded.

The accepted exits for \(\lambda\ge r\) or
\(u/\lambda\le r\) are correctly expressed as failure-test
implications. They already supply the required cubic
obstruction and are not imposed as source assumptions.
The new proof covers all of \(\lambda<r\), without requiring
\(u/\lambda>r\). Equality at a threshold is accounted for by
a price at most \(rs\), which contradicts strict full failure.

## 2. The coarse dichotomy uses one compatible central chain

Set \(B=R(123)\), \(D=R(456)\), and \(G=R(3456)\).

If \(B>qsU_2\), the actual matching budget gives
\[
 R(12)+H_3\le sU_3\le sU_2,\qquad
 J(12,3)>(r-2)sU_2.
\]
The directional bound and the accepted coarse \(Z_2\)
failure therefore put both label coordinates above the
required coarse scale. Cheap23 pays
\(F(Z_2,Y_3)\), giving
\[
 \ell>c_0(r-2)p>c_0(r-2)^3>r^3/128.
\]
This branch closes at the genuine coarse denominator.

Otherwise \(B\le qsU_2\). The displayed chain
\[
 123|456\ \longrightarrow\
 1|23|456\ \longrightarrow\
 1|23|45|6\ \longrightarrow S_{23}
\]
is exact and nested. In particular, the original central
fourth layer refines the new third layer.
Its coarse risk is at most
\(B+D\le qsU_2+G\le rsU_2\).
If \(D\le qsU_3\), its third risk is at most
\(\rho_{23}+D\le sv+qsU_3\le rsU_3\).
The fourth and fifth prices are the actual \(s,s\).

Thus failure forces \(D>qsU_3\). The original incompatible
central third layer is never placed under cut 3.
The conclusion is a full-chain necessity, not an inference
from the flat candidate \(U_3\le sv+D\).

## 3. The second chain pays fine45 and converts TOTAL to raw risk

In \(\lambda<r\), the exact chain
\[
 P_2\to12|345|6\to1|2|345|6\to S_{45}
\]
has coarse price at most \(s\).
Its third risk differs from the actual central third risk
by
\[
 d_{12}-J(2,345)\le d_{12}\le sU_3,
\]
so that price is at most \(2s\).
Its actual fine risk is
\(\rho_{45}\le sU_4=s\lambda v<rsv\).

For \(r\ge16\), only its fourth layer can explain full
failure. The fourth risk is exactly \(\rho_{345}\), so
\[
 \rho_{345}>rsU_4.
\]
The raw risk conversion is correctly
\[
 R(345)\ge\rho_{345}-v>rsU_4-v\ge qsU_4.
\]
Here the outside intrinsic entropy is at most \(H_0\le v\),
and \(sU_4\ge v\). The proof neither drops that baseline
nor treats \(sU_4\) as a constant-price fine budget.

## 4. The independent matching-chain necessity is valid

The actual matching \(P_3\) has compatible exact-four and
exact-five refinements with risks no larger than \(R(P_3)\).
For the explicit chain in the main text, its four prices
are bounded by
\[
 s,\quad s,\quad sU_3/U_4,\quad sU_3/v.
\]
All are at most \(su\), since \(u\ge\lambda\ge1\).
Therefore
\[
                         \tau>rs\quad\Longrightarrow\quad u>r.
\]
This needs no assumption about a particular middle-risk ratio
and no specially inexpensive matching fine pair.

## 5. The aggregate product has the required fourth-scale input

The aggregate means of \(3,45,6\) are ordered, including
when original means are tied or 45 crosses the midpoint.
Its adjacent unions are exactly 345 and 456, and the
total union is the actual parent cell 3456.

The input entropy is
\[
 H_*=H_3+R(45)+H_6
       \le\rho_{45}\le R(S_4)\le sU_4.
\]
The TOTAL baseline is correct. The input includes the
merged risk \(R(45)\), not only \(H_4+H_5\), and it is
paid by the actual fourth-layer budget.

Consequently the accepted ordered product gives
\[
 R(345)R(456)\le H_*G\le sU_4G.
\]
Both factors now have independently justified simultaneous
lower bounds under the same full-chain failure:
\[
 R(345)>qsU_4,\qquad R(456)>qsU_3.
\]
These come from two legal tested whole chains. Their
combination uses no spliced output chain and does not
reverse a product upper bound from only one lower bound.

Combining with the actual parent budget gives
\[
 q^2s^2U_4U_3
 <R(345)R(456)
 \le sU_4G\le s^2U_4U_2.
\]
Since \(sU_4>0\), the stated cancellation is legitimate:
\[
                     U_2>q^2U_3,\qquad p>q^2u>q^2r.
\]
There is no remaining factor of \(s\), \(u/\lambda\), a
label-mass ratio, or another source-dependent quantity
hidden in the constant.

## 6. Universal flat2 comparison and finite constant

The accepted true-flat bound \(p\le1+\ell/c_0\) is
applied to the same original source. Together with the
last display it yields
\[
 \ell>c_0(q^2r-1)>r^3/128
 \qquad(r\ge16).
\]
The relaxed last inequality is valid using \(q\ge r/2\)
and \(c_0>1\).
The accepted threshold exits and the large-\(B\) branch
give at least the same displayed finite obstruction.

Because \(\ell\ge1\), \(r=16\ell^{1/3}\) lies in the
permitted range. Strict failure would imply
\(\ell>32\ell\). Thus the constant \(16s\), and hence
\(32T\) at \(s=2T\), follows as stated.

## 7. Endpoints, at-most scope, and nonclaims

The new proof has no midpoint premise and no division
by any label mass. The only canceled quantities are
positive risk denominators and \(sU_4\), which are
positive because \(v=U_5>0\).
Zero coordinates and pure or tied posteriors are therefore
covered by the continuous accepted entropy interfaces.
Every constructed cell is a nonempty union of original
states, and every displayed chain is exact and nested.
It is consequently admissible for the original unrestricted
at-most objective.

The actual \(U_k\) are never replaced by interval-restricted
minima. There is no right-parent \(R(1234)\) budget,
flat-optimality assumption for \(P_2\), atom splitting,
or promotion of a fine-cell minority mass to an ancestor.
The main argument needs neither a 56 anchor nor either
of the direct half-domain exits.

The accepted conclusion is the midpoint-free upper
bound for this fixed central witness class.
No matching lower family or \(\Theta\) statement is
asserted for it, and no M15 membership is imported.
The affordable left class and crossing-triple residual,
the full left class, and general \(G_6\) remain outside
the theorem.

No old result is independently certified anew, and no
external originality or neural quality, scale, or
total-cost advantage is claimed. No numerical work or
additional research/review round was started.

