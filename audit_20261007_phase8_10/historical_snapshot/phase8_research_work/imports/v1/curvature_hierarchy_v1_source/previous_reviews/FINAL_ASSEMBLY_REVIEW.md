Historical v0 record, 7 October 2026. Preserved here for the unchanged regularity and lower-construction checks. Its statements about an unresolved logarithmic degree gap are superseded by v1, Theorem 10.1, and the two v1 technical reviews. This file is not the current v1 assembly or QA report.

# Final mathematical assembly review

7 October 2026

## Verdict

The completed manuscript, *Curvature Regularity and Polynomial Degree in Optimal Cardinality Hierarchies*, passes this mathematical assembly review. The theorem statements and complete proof bodies agree with the approved mathematical development and the earlier independent proof review. No unresolved mathematical or quantifier error was identified in the assembled text.

This is an internal proof and transcription audit, separate from authorship. It is not external peer review, a certification of originality, or a claim that the degree bounds are sharp. Typesetting and visual inspection of the rendered manuscript are separate checks.

## Scope of the review

The review covered every stated lemma, proposition, theorem, and corollary, including the complete linear-degree argument for arbitrary quartet spacing; the abstract and scope table; the deterministic and stochastic lower constructions; the conclusion and provenance discussion; and the bibliography. The comparison used the complete proved development, the earlier independent mathematical review, and the bounded primary-literature audit. No new theorem or strengthening was introduced.

The principal conclusion is correctly stated as

Ω(r/log r) ≤ Cᵣˢᵗᵒᶜʰ ≤ Cᵣᵈᵉᵗ ≤ 384r + 1728,

for the supremum over nonnegative nonzero polynomial curvatures of degree at most r and arbitrary distinct four-point posterior configurations with source probabilities exactly 1/4. The lower bound already holds at the fixed posteriors (1/8, 3/8, 5/8, 7/8). The equally spaced upper bound 192r + 864 has its narrower domain stated correctly.

## Proof checks

### Distortion and hierarchy transfer

The Bregman integral orientations, centroid identity, and equality of stochastic and deterministic flat optima are consistent. The random-function-table proof of the flat optimum uses conditioning in the correct direction. Positive denominators are required for ratios, with zero-cost levels handled through the underlying cost inequalities.

The classical augmentation theorem is attributed rather than represented as a new proof. The manuscript explicitly derives the positive-real-weight Hilbert-space augmentation used for the factor 32. The oriented three-point inequality is transferred with coefficients 1 + Q and Q, giving 4Q(1 + Q) for all capacities and 1 + 2Q for two capacities.

### Fixed-generator regularity

The finite-order argument now identifies the (1 − s) kernel with Bφ(y,x) for x < y; Bφ(x,y) uses s. Both orientations are controlled, including zeros approached from either side and endpoints. The transformed-center comparison minimizes before applying the variance identity and does not assume that transformation commutes with averaging.

The analytic corollary requires analyticity on a neighborhood of the closed interval. Its constants depend on the fixed generator. Adjacent-interval comparison uses both divergence orientations and the stated constant Q = 4(A + 1)².

The monotone-curvature proof correctly uses a finite Stieltjes measure, a Hilbert feature map, and the lower bound on each individual source mass. Its treatment of conditional weights works for arbitrary positive real weights. The increasing/decreasing decomposition is restricted to the stated nonnegative components.

The endpoint compactness proof handles both possible limiting configurations. With two distinct limiting values, the separated two-cell partition is eventually optimal and a finest merged pair stays within one limiting group. With a single limiting value, either local positive curvature or endpoint monotonicity supplies the bound. The smooth necessary condition requires infinite flatness and persistent nonmonotonicity at the same endpoint. The oscillatory comparison example correctly demonstrates that these conditions are jointly insufficient.

### Polynomial upper bounds

The Markov mass estimate, first-moment estimate, and exterior-anchor projection justify Q = 64r². The resulting arbitrary-source bounds are 1 + 128r² for two capacities and O(r⁴) for all capacities. Constant curvature is handled separately.

The linear-degree proof is uniform over quartet spacing. Normalizing the quartet's own hull preserves degree and price. The nonnegative trigonometric polynomial has degree at most r + 4, yielding 2r + 9 Fourier coefficients. The excluded neighborhoods scale with distance to the hull endpoints, so the concentration argument continues to apply as inner points approach endpoints or each other. The retained curvature mass, adjacent-pair kernels, triple-kernel domination, contiguous-optimizer construction, and compatibility case distinction yield the claimed 384r + 1728 bound, including ties. No unequal-weight or larger-source linear bound is inferred.

### Polynomial lower family

The Chebyshev normalization and tail estimates give δₙ = o(εₙ³) for εₙ = 16 log(n)/n. The cutoff kernel is used only through arguments strictly inside its support throughout the entire interval required for the final binary generator. Its curvature therefore is polynomial on that whole interval, not merely near the four data points.

The exact degree is 4n for curvature and 4n + 2 for the generator. The two kernel terms have positive leading coefficients of even degree, so their leading terms cannot cancel. The reference cell costs, subset means, weighted variances, and deterministic alternatives were rechecked. The explicit stochastic channel's masses, means, and weighted variances also agree with the displayed formulas.

The stochastic lower bound conditions on independently sampled encoder and coarsener tables. This produces genuine nested deterministic partitions with the original source weights. Refining underfilled budgets preserves compatibility. The lower comparison therefore needs approximation only at deterministic subset means; it does not assume uniform approximation at arbitrary stochastic means. The explicit upper channel uses finitely many additional means separated from the hinges.

The resulting asymptotics are correctly converted to curvature degree r = 4n:

- Deterministic price is asymptotic to r/(128 log r)
- Stochastic price is asymptotic to r/(256 log r)

Taking n = floor(r/4) extends the order lower bound to every sufficiently large degree limit. The proper-loss normalization preserves ratios, gives 0 < φₙ″ ≤ 1, and yields smooth strictly proper losses in [0, 1/2].

## Assembly and provenance checks

The two earlier wording corrections are incorporated: the explicit orientation in the finite-order model ratio and the corrected degree/leading-coefficient sentence in the polynomial construction.

The abstract, scope table, global envelope display, conclusion, and provenance discussion consistently distinguish the arbitrary-spacing four-equal-mass linear bound from the broader-source quadratic and quartic bounds. They also distinguish fixed analytic generators from the degree-indexed family. No large absolute excess loss, large total-risk price, neural-training guarantee, complete regularity classification, sharpness, or publication-priority claim is made.

The bibliography contains 20 entries, all cited in the text. The assembled source has 81 distinct labels, with no duplicate label, unresolved source cross-reference, missing citation key, or unmatched theorem/display environment detected. The provenance section correctly states that the original Lin article's bibliographic record was verified while its full text was not inspected; the augmentation ingredient was checked through the cited primary restatements. The Phase 7 gadget and stochastic ingredients retain their attribution.

## Remaining limitations

The unresolved logarithmic degree gap and the absence of a proved linear bound for unequal weights or larger source counts are research limitations, not assembly defects. Historical originality remains unestablished. Publication-level assessment would still require external mathematical review and a fuller priority investigation.
