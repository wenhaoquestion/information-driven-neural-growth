# M13 final bounded independent analytic check

Reviewed THEORY.md against the fixed source and the independently derived chain calculations in family_chain.md. This was one bounded analytical review, with no numerical computation, parameter change, old-proof rerun, or write outside M13. No mathematical blocker was found.

## 1. Source, scales, and actual flat denominators

The main text correctly separates its outer scale Lambda=4b³ log b from the task's actual L=log(1/gamma)=Lambda+log log b. It also uses m1=exp(−Lambda/2), not exp(−Lambda)/2. All masses are positive for sufficiently large b, m6 tends to one, the actual minimum is m3=w/log b, and the six posteriors are distinct interior values. In particular x3=1/2 is legal.

The baseline H0~2w and all fifteen pair scales match direct entropy expansion. The exceptional small gap is d23~w/2; the other inexpensive path gaps are d12~d34~d45~wb and d56~2wb. Every nonpath pair is at least (1−o(1))wb². These facts justify the noncontiguous triple exclusion and the unique inexpensive perfect matching.

All four actual flat minima were checked:

| Capacity | Actual optimum for sufficiently large b | Total risk |
|---|---|---:|
| 5 | 1 / 23 / 4 / 5 / 6 | (5/2+o(1))w |
| 4 | 1 / 23 / 45 / 6 | (1+o(1))wb |
| 3 | 12 / 34 / 56 | (4+o(1))wb |
| 2 | 123 / 456 | (1+o(1))wb³ |

The corrected U2 is essential. The competing partition 12|3456 has risk (2+o(1))wb³. The four possible competitive memberships of the cell containing 1 are exhaustively 1,12,13,123, after excluding membership with 4,5,6 by pair lower bounds. In the 13 case, the complementary cell 2456 costs (4+o(1))wb⁴; R13 alone would not suffice to exclude that case. The main proof includes this required complementary-cell calculation.

The proofs use arbitrary cell membership, not a restriction to contiguous optima. The accepted exact-capacity conversion also covers the stated at-most flat capacities.

## 2. The actual matching adjacent optimum and cheap-middle branch

The matching 12|34|56 is the unique exact-three partition at O(wb) risk. Every other exact-three partition contains a triple or a nonpath matching edge, giving a third-level ratio at least (1−o(1))b/4. Since the displayed 2/3 chain has bounded price, an eventually optimal exact adjacent chain must use this matching.

Its three two-cell ancestors are exactly 12|3456, 34|1256, and 56|1234. The last two contain pair 16 or pair 14, respectively, and are much more expensive. Hence the first is the actual adjacent optimum for all sufficiently large b. Its price tends to two and is exactly tau23, so the specified M13 witness has price <=T<=t. The fact that this parent is not flat-two optimal does not weaken the witness requirement.

The independent middle witness 12|34|5|6 refining the matching has fourth-level ratio tending to two. The flat 4/5 witness is nested and has price one. Together with tau23 tending to two, these establish T tending to two; no unsupported lower bound for tau34 is needed.

Within the matching, d56 is eventually larger than each of d12,d34. Therefore C4(P3)=H0+d12+d34~2wb, and C4(P3)<=2tU4 follows because t=2T tends to four. The fine pair 23 has rho23=U5 and crosses both this matching and its selected parent 12|3456. The construction does not require a strict crossing of posterior 1/2.

## 3. Retained-pair minimum and exhaustive seven-way check

At O(wb²) risk, a three-cell partition retaining 23 must isolate atom 1: otherwise its cell contains the unit 23, or one of 4,5,6, and its risk is at least order wb³. The remaining four units are G=23,4,5,6. Their seven unordered bipartitions have the leading risks stated in THEORY.md:

\[
2wb^2,\quad4wb^4,\quad4wb^4,\quad2wb^3,
\quad2wb^2,\quad2wb^3,\quad4wb^4.
\]

The two O(wb²) choices are G|456 and G4|56. Both have leading coefficient two. The main text correctly concludes V3(23)~2wb² and makes no false uniqueness claim. Because all seven unit bipartitions are present, the check includes noncontiguous ancestors.

## 4. Every full chain and all four upper-chain ratios

Whole-chain exactification weakly lowers every layer's risk and preserves compatibility. Bounding every exact chain therefore bounds the original unrestricted at-most objective. An exact-five partition retains a single pair, so the following dichotomy is exhaustive:

- retaining a pair other than 23 gives a fifth-level ratio at least (2/5−o(1))b;
- retaining 23 forces a third-level ratio at least (1/2−o(1))b.

No fixed-flat-layer or continuity restriction enters this lower bound. Uniformity is justified by the finite set of pairs and partitions.

The proposed upper chain is genuinely nested: merge 1 and 2 to pass from F5 to F4, then merge 5 and 6 to pass to F3, then merge 34 and 56 to pass to F2. Its actual ratios at capacities 2,3,4,5 are respectively

\[
2+o(1),\qquad1,\qquad2+o(1),\qquad(2/5+o(1))b.
\]

In particular the corrected U2 is used in the first ratio. The conservative conclusions tau>=b/8 and tau<=b for all sufficiently large b follow. No optimal leading constant is needed.

## 5. Every sufficiently small mass floor and the finite lower constant

The map b -> L=4b³ log b+log log b is continuous, strictly increasing for b>e, and unbounded. Its inverse therefore realizes every sufficiently small prescribed gamma=e^(−L), with the source's actual minimum mass exactly gamma.

The equivalence log L~3 log b gives b~[3L/(4 log L)]^(1/3). In particular L<=2b³ log L for all sufficiently large b. Combining this with tau>=b/8 and T<=3 gives exactly

\[
\frac\tau T\ge\frac b{24}
\ge\frac1{24\,2^{1/3}}
\left(\frac L{\log L}\right)^{1/3}.
\]

The constant and inequality direction in the main theorem are correct. Dividing by (1+L)^(1/4) leaves a lower bound of order L^(1/12)/(log L)^(1/3), which diverges. Thus this is a strict counterexample to the proposed universal fourth-root upper bound, already within the required matching-witness subclass. It is not merely a failed local repair or a fixed-witness restriction.

## 6. Scope of this check

The explanatory discussion of minority-label depletion is consistent with the construction: Z3456/H3456~1/(4 log b), rather than order 1/b. It is not used in place of the exhaustive full-chain lower bound. The accepted conditional depletion theorem is not contradicted or silently strengthened.

The checked result is the new lower bound and the refutation of the fourth-root candidate. The gap to the accepted O(sqrt L) universal upper bound remains; no sharp general growth rate, external originality certification, or neural-network training/compute implication was verified here. Numerical runs and runtime: zero.
