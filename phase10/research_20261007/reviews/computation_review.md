# Independent Phase 10 computation review

**Verdict: pass for the stated finite, exact-arithmetic checks.** No defect was found in the partition enumeration, cost formulas, hierarchy minimization, branch assertions, or recorded examples. The universal reduction requires the separate analytic proof. The computations do not establish a universal theorem, a stochastic optimum, or a numerical-optimization result.

Reviewed on 7 October 2026: `check_top_capacity_reduction.py`, `find_strict_quartet_relief.py`, and `check_tiny_mass_padding.py`, together with their exact JSON results and stdout logs. This review used source inspection, mathematical derivations, and read-only checks of existing output metadata, aggregates, and hashes. None of the three scientific calculation scripts was rerun. No Phase 9 file was modified. A second independent read-only audit agreed on enumeration completeness and the minimax formula.

## Enumeration and objective

The specialized enumeration is complete for the relevant exact capacities. At capacity N−2, the deficit identity `sum(|C|−1)=2` leaves only one triple or two disjoint pairs, with all unlisted states singleton. The code lists every triple and all three pairings of every four-element subset. It therefore includes noncontiguous partitions. At capacity N−1, there is one pair, and it refines a coarse partition exactly when that pair lies inside one of its nonsingleton cells.

Restricting to exact capacities also covers the problem stated with at-most capacities. Refine the fine partition to N−1 cells, then split coarse cells into unions of these fine cells until there are N−2 coarse cells. Both operations preserve the hierarchy and cannot increase either Jensen distortion. The scripts need not enumerate unused-capacity alternatives.

For each coarse shape s, the coarse ratio is constant, so monotonicity of the maximum gives

\[
\min_{e\text{ compatible with }s}\max\{D(s)/Q,D(e)/q\}
=\max\{D(s)/Q,\min_{e\text{ compatible with }s}D(e)/q\}.
\]

Thus the compressed `price()` calculation in the main script is exactly equivalent to minimizing over every compatible pair of hierarchy partitions. The strict-relief and padding scripts explicitly evaluate those pairwise candidates instead. All three compute unrestricted deterministic prices.

The independent restricted-growth-string enumeration in the main script validates the coarse shapes for N=4,5,6. It does not run for N=7,8; the deficit argument above establishes completeness there as well. The asserted shape counts are 7,25,65,140,266. A triple has three compatible fine pairs; each two-pair coarse shape has two. Consequently the candidate count per instance is `3*C(N,3)+6*C(N,4)`, namely 18,60,150,315,588 for N=4,…,8.

## Exact arithmetic, coverage, and result counts

Every decision-bearing quantity in the main script is a `fractions.Fraction`: coordinates, masses, curvature coefficients, generator evaluations, costs, flat minima, hierarchy ratios, equality tests, and inequality tests. Floating-point conversions occur only in reported presentation fields. Each tested curvature is a polynomial square plus 1/1000, so the generator is strictly convex. The formula integrating coefficient g[j] as `g[j]*z**(j+2)/((j+1)*(j+2))` has second derivative g. The Jensen cost uses the original masses and their weighted cell mean. The two quadratic diagnostic scripts use the independent pairwise weighted-variance identity, rather than the main polynomial evaluation routine.

Read-only aggregation of the stored main-result rows confirms:

- 300 distinct parameter combinations, with 60 at each N=4,…,8: five curvatures, three grids, and four weight vectors.
- Curvature degrees 0,2,4,6,8; 100 stored rows for each grid family.
- Positive fine and coarse flat costs in every stored row.
- Exactly 49 stored instances with price greater than one.
- Maximum observed price `20000/10001`.
- 89 bridging choices recorded across the rows.
- `60*(18+60+150+315+588)=67,860` compatible global hierarchy candidates covered.

The reported 807 optimal-choice cases count the Cartesian products of **all** cheapest adjacent pairs and **all** contiguous globally optimal coarse shapes in each instance. The increment is in the correct place before case classification. This is a run-level counter; the saved rows omit individual tied-optimum counts, so 807 cannot be independently reconstructed from the row table alone without repeating the scientific calculation. The main JSON stores only the first 15 price-above-one example records, not a full hierarchy ledger.

The raw metadata name `all_hierarchy_pairs_evaluated` should be interpreted as candidate-space coverage. The main script computes the minimum fine cost for each coarse shape before applying `max`; it does not execute 67,860 separate pairwise `max` evaluations. Scientific prose should say **“67,860 compatible global hierarchy candidates covered by exact minimization over fine pairs”** or **“compatible pairs considered.”** This distinction does not change the result.

The main script obtains q from all pairs and Q from all coarse shapes, then checks that adjacent/contiguous optima attain those unrestricted values. For every selected optimal pair/coarse choice it verifies the appropriate nonbridging price-one conclusion or the consecutive-quartet bridge. In the bridge case it separately computes the restricted flat denominators and checks `(q4,Q4)==(q,Q)` before comparing prices. It also checks that every optimal choice is a bridge whenever the global price exceeds one. These are appropriate finite checks of the asserted case split.

## Strict N=7 inequality example

The diagnostic uses points `(0,1/36,1/9,1/4,4/9,25/36,1)`, masses `(1,1,1,2,1/100,1/10000,1)`, and generator φ(x)=x²/2. Its direct formula

\[
D(C)=\frac{\sum_{i<j\in C}p_i p_j(x_i-x_j)^2}{2\sum_{i\in C}p_i}
\]

is the correct weighted Jensen gap. The main script's degree-zero generator has curvature 1001/1000 instead of 1; this multiplies all distortions by one common constant and leaves every price unchanged. The diagnostic correctly compares prices, not the differently scaled raw costs.

Using the JSON's zero-based indices, the bridge is `{4,5}` and the selected coarse flat optimum is `{3,4}|{5,6}`. Direct substitution gives

\[
D(45)=\frac1{323200}=q,\quad
D(34)=\frac{49}{260496},\quad
D(56)=\frac{121}{25922592},\quad
Q=D(34)+D(56)=\frac{1004419}{5210440992}.
\]

The winning global hierarchy uses coarse `{0,1}|{4,5}` and fine `{4,5}`. Here

\[
D(01)=\frac1{5184},\qquad
D(01)+D(45)=\frac{5131}{26179200},\qquad
R_7=\frac{10314341331}{10144631900}.
\]

On quartet `{3,4,5,6}`, the winning hierarchy uses coarse triple `{3,4,5}` and fine `{4,5}`. Its triple distortion and price are

\[
D(345)=\frac{1031281}{5210179200},\qquad
R_4=\frac{2073082097481}{2018982631900}.
\]

These expressions agree algebraically with the stored fractions; exhaustive compatible-candidate enumeration in the diagnostic certifies the respective minima. Both fine ratios are one. The prices are approximately 1.016729 and 1.026795, with

\[
\frac{R_4}{R_7}=\frac{104159381}{103138231}>1.
\]

The global winning coarse hierarchy uses states outside the selected quartet, explaining the strict inequality. Reusing global q,Q for the diagnostic's restricted candidates is valid: the quartet contains the globally cheapest pair and both pairs of the globally optimal coarse partition. Any strictly cheaper local partition would extend by outside singletons to contradict one of those global optima. This example refutes per-instance equality, not quartet domination or an equality of suprema. The diagnostic checked 32 degree-zero cases with N>4 before finding this example.

## Tiny-mass padding diagnostic

This script consistently uses φ(x)=x², so its weighted-variance formula correctly lacks the factor 1/2 used by the strict-relief script. For the unweighted core `(0,2,3,5)`, the fine value is 1/2, the coarse value is 4, and the price is 7/6. A hierarchy retaining the middle pair has optimal triple distortion 14/3. Any different fine pair costs at least 2 and already has fine ratio at least 4.

After adding −1 with mass ε, the five recorded rational values `1/10000,1/100,1/10,1/2,99/100` all have

\[
q_5=\frac{\varepsilon}{1+\varepsilon},\qquad
Q_5=\frac{\varepsilon}{1+\varepsilon}+\frac12,\qquad R_5=1.
\]

The feasible compatible flat hierarchy merges `{-1,0}` at the fine level and also merges `{2,3}` at the coarse level. The additional triple check uses states `{-1,2,3}` with distortion `(25ε+1)/(ε+2)`; subtracting Q5 gives exactly

\[
\frac{\varepsilon(47\varepsilon+45)}{2(\varepsilon+1)(\varepsilon+2)}>0.
\]

The saved script supports these five values only. The accompanying adversarial note separately proves the full interval 0<ε<1 by exhausting triple and two-pair possibilities. The finite diagnostic is not a limit calculation or a general padding theorem. Common weight normalization preserves all ratios; affine coordinate changes do so here because the generator is quadratic.

## Artifact provenance and limits

Each current source hash exactly matches the `code_sha256` stored in its JSON result:

| Script | SHA-256 |
| --- | --- |
| `check_top_capacity_reduction.py` | `324c549af8c568e20d1d0724c82eca736ce5d53c8443f896831f0c2bc33909c9` |
| `find_strict_quartet_relief.py` | `8f23a315b58a6fa7dd19ad66055ca8cbf71d699c0c07d6067a11080be604a9d0` |
| `check_tiny_mass_padding.py` | `9970001decdda6dc4b593692eff03027619a128dc830acacd118013655af5a8b` |

All three JSON artifacts record `status: pass`. Each stdout log exactly matches its JSON payload; the main log intentionally excludes the `rows` and `examples` fields. The strict-example ratio also agrees with the main run's maximum observed quartet/global ratio. These checks establish consistency of the saved source/results/log set without rerunning the experiments.

The test grid is finite and structured. It does not cover arbitrary N, all positive weight vectors, arbitrary strictly convex generators, stochastic hierarchy optimization, the polynomial asymptotic lower construction, or any neural or training experiment. The exact computations are suitable supporting evidence for the separate analytic arguments. No remaining computational blocker was found.
