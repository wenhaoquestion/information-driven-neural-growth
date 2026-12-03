# M11 final bounded analytic check

P09-M11-POLYNOMIAL-SEPARATION, 2026-10-25. This is a final narrow review of the completed THEORY.md and its stated interfaces. It does not re-audit older rounds, run numerical diagnostics, or change the frozen source. Numerical/training runs and runtime: zero.

**Outcome: passed, with no mathematical blocking issue.** One LaTeX spacing typo in THEORY.md equation (12), a missing backslash before qquad, was reported and then confirmed corrected in the saved main file. The theorem's source, unrestricted benchmarks, every-chain lower bound, explicit upper chain, mass-floor quantifier, and scope statements all pass the checks below.

## 1. Source and actual mass floor

The source uses L=2b^4, w=exp(-L), and exactly the masses and means frozen in QUESTION.md. In particular m1=exp(-b^4)=sqrt(w), while m2=m3=w. For all sufficiently large b, m4/w=exp(b^2)/b^2>1, m5/w=exp(b^3)/b^2>1, and m6 tends to one. Thus all six original masses are positive, sum to one, and have minimum exactly gamma=w.

All six means are strictly ordered and interior for sufficiently large b. The right endpoint check is exp(-4b^4)=w^2=o(exp(-b^3)/b), so x5<x6; the remaining comparisons follow directly from their displayed scales. No limiting zero posterior, repeated mean, renormalized subsource, or extra atom is used. H0 is positive and asymptotic to 2w, so all normalized risks have positive TOTAL denominators.

## 2. Changed pair scales

The atom-6 rows use their new logarithms. For pair 16 the minority mass is asymptotic to m1 and log(1/m1)=b^4=L/2, giving

\[
d_{16}\sim m_1b^4=m_1L/2.
\]

For pairs 26,36,46,56 the minority masses are asymptotic to w,w/b,w/b^2,w/b^3 and their logarithms are asymptotic to 2b^4. Hence their gaps are respectively

\[
2wb^4,\qquad2wb^3,\qquad2wb^2,\qquad2wb.
\]

In particular 56 has the same order wb as the other inexpensive path edges, with coefficient two. The manuscript correctly abandons the old rule that state 6 must remain singleton. The non-6 table is evaluated with the raw new masses; its baseline subtraction is lower order on all displayed scales. The central pair 23 is evaluated directly near mean one half, giving d23~2w log2 and U5~(2+2 log2)w after including H0.

## 3. All actual flat denominators, including noncontiguous competitors

The four asserted optima and totals are correct for all sufficiently large b:

| Capacity | Unique flat partition | TOTAL risk |
|---|---|---:|
| 2 | 12 \| 3456 | \(U_2\sim2wb^3\) |
| 3 | 12 \| 34 \| 56 | \(U_3\sim4wb\) |
| 4 | 1 \| 23 \| 45 \| 6 | \(U_4\sim wb\) |
| 5 | 1 \| 23 \| 4 \| 5 \| 6 | \(U_5\sim C_0w,\ C_0=2+2\log2\) |

At capacity five, the unique least pair is 23. At capacity four, every triple contains a non-path pair and hence costs at least order wb^2; a two-pair matching without 23 costs at least (2-o(1))wb. With 23, the disjoint pair 45 has gap asymptotic to wb, strictly below the alternative 56 of scale 2wb and all other disjoint alternatives. This proves both the value and eventual uniqueness at four.

For capacity three, every cell of size at least three contains a non-path pair, whose gap is at least (1-o(1))wb^2. Among pair-only partitions, a non-path edge has that same larger cost. The path 12,23,34,45,56 has exactly one perfect matching, namely 12,34,56. Its gap sum is (4+o(1))wb. This exhausts all cell shapes and all noncontiguous pairings.

For capacity two, the cell containing 1 cannot contain 4,5,6 in a competitive partition, since the corresponding pair risks are all much larger than wb^3. The four remaining memberships of that cell are exactly 1,12,13,123. Their complete two-cell risks are respectively

\[
(2+o(1))wb^4,\quad(2+o(1))wb^3,\quad
(3+o(1))wb^4,\quad(1+o(1))wb^4.
\]

The noncontiguous competitor 13|2456 is explicitly included. These strict scale separations establish eventual uniqueness without assuming interval optimality. At-most minima equal the exact values: any partition using fewer than k<6 cells can split an extreme-posterior atom from a nonsingleton cell and strictly decrease entropy. Thus none of these denominators is a restricted or excess-risk benchmark.

## 4. Retaining pair 23: every three-cell possibility is checked

If an exact-three partition retains 23 but does not isolate atom 1, the cell of 1 contains one of 13,14,15,16 and costs at least order wb^4. This exceeds the candidate order wb^2. With 1 isolated, the remaining four indivisible units are G=23,4,5,6. Their seven unordered bipartitions are exhaustive, including noncontiguous assignments:

| Bipartition | Leading total, excluding negligible H1 |
|---|---:|
| G \| 456 | \(2wb^2\) |
| 4 \| G56 | \(2wb^4\) |
| 5 \| G46 | \(2wb^4\) |
| 6 \| G45 | \(wb^3\) |
| G4 \| 56 | \(wb^2\) |
| G5 \| 46 | \(wb^3\) |
| G6 \| 45 | \(2wb^4\) |

Each row follows from the minority-mass expansion in the main proof. In particular R234~wb^2, R235~R2345~wb^3, and cells G56,G46,G6 have minority mass asymptotic to w against mass tending to one, hence risk asymptotic to 2wb^4. R456~2wb^2 and R56~2wb are retained at their new scales. The coefficient-one wb^2 row is strictly cheaper than the coefficient-two row and every larger scale, proving

\[
V_3(23)\sim wb^2,
\]

with eventual minimizer 1|234|56. The old retained-pair scale wb^3 is not used.

## 5. Every full chain and the finite lower constant

The main proof invokes the accepted compatible at-most/exact conversion for the whole hierarchy. Refining the finest layer and then choosing exact coarser layers along its whole cells decreases each original evaluated risk while preserving nesting. Hence a lower bound for all exact chains also bounds the at-most objective; levels are not independently chosen.

For an exact full chain, its fifth layer has one retained pair. If that pair differs from 23, the exhaustive pair table gives fine ratio at least (1-o(1))b/C0. If it is 23, its three-cell ancestor retains 23, so the ratio is at least (1-o(1))b/4. This dichotomy covers all fine choices and all noncontiguous ancestors.

The finite inequality tau2345>=b/16 is safe. For an explicit conservative check, choose b sufficiently large that every non-23 pair gap is at least wb/2, U5<=2C0w, V3(23)>=wb^2/2, and U3<=8wb. The first branch gives at least b/(4C0)>b/16 because C0<4; the second gives at least b/16. All these inequalities hold simultaneously beyond one finite threshold, since the comparison tables are finite and their asymptotics have been proved.

## 6. One actual upper chain and the adjacent prices

The upper construction is genuinely one hierarchy:

\[
1\mid2\mid34\mid5\mid6
\preceq12\mid34\mid5\mid6
\preceq12\mid34\mid56
\preceq12\mid3456.
\]

The successive coarsenings merge 1 with 2, then 5 with 6, then the blocks 34 and 56. Its normalized TOTAL risks in capacity order 2,3,4,5 are correctly

\[
1,\qquad1,\qquad2+o(1),\qquad(1+o(1))b/C_0.
\]

It proves an O(b) full price on this family. With the lower bound above, tau2345=Theta(b) follows. The optional eventual inequality tau2345<=b is also valid because C0>1 and the bounded other ratios are eventually below b.

The actual flat three-cell partition refines the actual flat two-cell partition, and the actual flat five-cell partition refines the actual flat four-cell partition. Thus tau23=tau45=1. The middle witness consisting of P3 and 12|34|5|6 gives tau34<=2+o(1). Hence 1<=T<=2+o(1), and in particular T<=3 eventually. No exact leading constant for tau34 is required or claimed.

## 7. Every sufficiently small gamma and the coefficient in G6

The parameter b is real, not restricted to an integer sequence. For each sufficiently small gamma, setting

\[
b=\left[\log(1/\gamma)/2\right]^{1/4}
\]

gives w=gamma exactly and puts the source beyond all the finite thresholds above. Thus the construction covers every sufficiently small mass floor, not merely a subsequence.

Combining tau2345>=b/16 and T<=3 gives

\[
\frac{\tau_{2345}}T\geq\frac b{48}
=\frac{1}{48\,2^{1/4}}
[\log(1/\gamma)]^{1/4}.
\]

Taking the supremum defining G6 is valid because the source has exactly six atoms with original masses at least the specified gamma. Therefore the explicit nonoptimized c=1/(48*2^(1/4)) and the eventual quantifier in THEORY.md are correct. The family also has an O(b) ratio because T>=1, so its own separation order is Theta([log(1/gamma)]^(1/4)).

## 8. Scope and final correction record

The manuscript correctly treats M11 as a general M9-model construction. It does not assert the M10 shared-optimal-ancestor condition: the unique flat four-cell partition retains 23 across the cut of the new unique flat two-cell partition. It also avoids asserting absence of every possible approximate shared ancestor, which is unnecessary here.

The matching-order upper chain is explicitly restricted to this family. The global upper bound on G6 remains the accepted M8 order O(sqrt(log(1/gamma))) via T>=1. The main theorem does not claim a matching universal fourth-root upper bound, a sharp exponent, an optimal coefficient, external originality, or a neural-network training/compute benefit.

The only detected correction was typographical: equation (12) initially lacked the backslash in qquad. The saved THEORY.md now contains the corrected LaTeX expression with the proper spacing command. No mathematical correction, parameter modification, fallback family, or numerical run was required. The reviewed M11 main statement passes this bounded final check.
