Historical v0 record, 7 October 2026. Preserved here for the unchanged regularity and lower-construction checks. Its statements about an unresolved logarithmic degree gap are superseded by v1, Theorem 10.1, and the two v1 technical reviews. This file is not the current v1 assembly or QA report.

# Curvature and polynomial-degree hierarchy: primary-literature audit

Updated 7 October 2026. This is a bounded, source-located literature audit, not a certification of originality or an exhaustive priority search. Statements about the current results describe the working manuscript; mathematical proof validation remains distinct from literature verification.

## 1. Current results and the distinctions that matter

The current manuscript studies finite scalar Bregman/Jensen clustering costs and the price of a compatible hierarchy relative to separately optimal flat clusterings. The stochastic version allows degraded encoder channels. Its polynomial parameter is the degree of the curvature g=φ″, not the degree of φ itself.

The current mathematical record includes:

1. Finite-order curvature zeros, including every fixed strictly convex generator analytic on a neighborhood of the closed interval, yield a nonlinear squared-distance comparison and a generator-dependent all-capacity hierarchy bound.
2. Monotone nonnegative curvature yields a mass-dependent bound through a hinge-square/Hilbert comparison. Infinitely flat examples can satisfy this hypothesis.
3. For a fixed C² generator with positive interior curvature and eventually monotone curvature at each endpoint, the four-equal-mass hierarchy price is bounded. This is a fixed-generator statement, with a constant allowed to depend on that generator.
4. Nonnegative polynomial curvature of degree at most r gives the bound 1+128r² for any prescribed pair of capacities with arbitrary finite positive source weights, and an O(r⁴) all-capacity bound in that broader setting. The quadratic bound is superseded by the sharper result below when there are exactly four equally weighted states.
5. A reviewed explicit Chebyshev construction with curvature degree r=4n and the fixed quartet (1/8,3/8,5/8,7/8) gives deterministic price asymptotic to n/(32 log n) and stochastic price asymptotic to n/(64 log n). Hence both degree-uniform prices are Ω(r/log r). The generator changes with r.
6. The independently checked Fourier argument gives the global upper bound 384r+1728 for arbitrary distinct posterior quartets with probabilities exactly 1/4. The smaller bound 192r+864 holds for equally spaced quartets. Thus, for the supremum over all four posterior locations and polynomial curvatures of degree at most r, Ω(r/log r)≤Cᵣˢᵗᵒᶜʰ≤Cᵣᵈᵉᵗ≤O(r). The upper bound is uniform in quartet spacing, but has not been established for unequal probabilities or arbitrary source count.

The earlier beta-kernel Ω(√(r/log r)) construction and arbitrary-equal-mass-quartet O(r²) upper bound have been superseded quantitatively. They are not the current headline bounds. No sharpness claim is warranted: the remaining factor of log r is unresolved both for the fixed equally spaced quartet and for the supremum over arbitrary equal-mass quartets.

## 2. What is established hierarchy machinery

### Lin et al. and the factor-32 Euclidean framework

**Guolong Lin, Chandrashekhar Nagarajan, Rajmohan Rajaraman, David P. Williamson (2010).** *A General Approach for Incremental Approximation and Hierarchical Clustering*. SIAM J. Comput. 39(8), 3633–3669. DOI: [10.1137/070698257](https://epubs.siam.org/doi/10.1137/070698257). [Author publication record](https://www.davidpwilliamson.net/work/publication/lin-nrw-10/).

**Verification boundary:** the original full text was not retrieved in this audit. Its bibliographic record was verified; the needed theorem was checked in the following primary thesis and later primary article. The original Lin proof was not inspected.

**Anna-Klara Großwendt (2020).** *Theoretical Analysis of Hierarchical Clustering and the Shadow Vertex Algorithm*, doctoral thesis, University of Bonn. [Primary PDF](https://d-nb.info/121830152X/34).

Section 2.3.2, printed pp. 29–31: Theorem 2.11 identifies itself as Theorem 2.3 of Lin et al.; a (δ,γ)-augmentation with γ,δ≥1 yields a 4γδ hierarchy approximation. Lemma 2.13 gives min_i Δ(M,c_i)≤4Δ(M)+2Δ(M,C), and Corollary 2.14 sums this over a fine clustering. This is the source of the (4,2) Euclidean augmentation and factor 32. The manuscript supplies its own positive-real-weight argument and handles zero-cost levels through cost inequalities; those extensions are not attributed to the displayed unweighted thesis lemma. PDF page indices differ from printed pagination.

**Anna Arutyunova and Heiko Röglin (2025).** *The Price of Hierarchical Clustering*. Algorithmica 87, 1420–1452. [Primary full text](https://link.springer.com/article/10.1007/s00453-025-01327-7). Earlier [ESA 2022 version](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ESA.2022.10).

Section 4, Definition 4 and Theorem 1, restates the nesting framework and 4γδ transfer. Its principal sharp results concern maximum radius and diameter objectives. Those constants do not directly apply to the scalar Bregman sum-cost problem. The simultaneous-hierarchy framework is established prior work, not a new consequence of the present loss construction.

### A superficially similar use of “hierarchical”

**Stefanie Jegelka, Suvrit Sra, Arindam Banerjee (2009 manuscript).** *Approximation Algorithms for Bregman Co-clustering and Tensor Clustering*. [Primary PDF, arXiv:0812.0389v4](https://arxiv.org/pdf/0812.0389).

Section 3.4, Eq. (3.11), assumes two-sided comparison with squared Euclidean distance over the convex hull of the tensor entries. Its hierarchy combines dimensions in tensor co-clustering, rather than requiring good clusterings simultaneously at every cardinality. The remark following Eq. (3.13) that curvature bounds “seem to be necessary” is not a proved necessity theorem for optimal hierarchy price. The present monotone-curvature result does not refute such a theorem.

## 3. Existing Bregman geometry versus the new scalar steps

**Erika Gomes-Gonçalves, Henryk Gzyl, Frank Nielsen (2018).** *Geometry and clustering with metrics derived from separable Bregman divergences*. [Primary full text, arXiv:1810.10770](https://arxiv.org/html/1810.10770).

Section 1.1, Eq. (1.1), gives the Hessian-coordinate metric dφ(x,y)²=|h(x)−h(y)|² with h=∫√φ″. Theorem 1.1 gives the transformed centroid, and Section 3, Theorems 3.1–3.2, treats fixed-rate quantization for this metric. Sections 5–6 discuss hierarchical-clustering experiments. These are results for the derived Riemannian metric, not an automatic two-sided comparison for the original Bregman divergence or its arithmetic centroids. The embedding is established; finite-order comparison and hierarchy transfer need their own argument and attribution.

**Stefan Kindermann (2019; preprint 2018).** *A Note on the Approximate Symmetry of Bregman Distances*. J. Convex Anal. 26(3), 991–999. [Primary PDF](https://arxiv.org/pdf/1808.06790); [journal record](https://journalofconvexanalysis.com/articles/jca26053/).

Theorem 1 proves approximate symmetry for p-powers of ℓp/Lp norms, with constant 2 max{p−1,1/(p−1)}. Theorem 2 uses strong monotonicity and Lipschitz continuity. This is relevant prior work for power-type/finite-order degeneracies, but neither statement is an endpoint-monotonic four-point hierarchy theorem. Approximate symmetry alone does not imply the needed simultaneous clustering bound.

Additional source checks already recorded in the working manuscript concern Ackermann–Blömer's μ-similarity to a fixed Mahalanobis squared distance, Gzyl's one-sided Hessian-geodesic comparisons, and doubling/engulfing geometry of convex functions. Those are appropriate antecedents, with the following boundaries: nonlinear h-coordinates are not original-coordinate μ-similarity; one-sided comparison is insufficient for automatic two-sided transfer; and doubling is not being proved necessary for fixed-four-state hierarchy boundedness.

## 4. Successive-refinement results and their exact scope

**Hippolyte Charvin, Nicola Catenacci Volpi, Daniel Polani (2023).** *Exact and Soft Successive Refinement of the Information Bottleneck*. Entropy 25, 1355. DOI [10.3390/e25091355](https://doi.org/10.3390/e25091355); [institutional primary PDF](https://uhra.herts.ac.uk/id/eprint/10690/1/entropy-25-01355.pdf).

Equation (1) constrains I(X;T)≤λ. Proposition 4, Section 2.2, gives a posterior-convex-hull characterization with an injectivity qualification. Proposition 5, printed p. 13, proves two-stage refinement when both X and Y are binary. Section 3 measures soft failure using unique information. These differ from the present cardinality constraint, four-state source, and multiplicative excess-risk criterion. The paper is important conceptual prior work; its binary result neither proves the proposed endpoint theorem nor contradicts Phase 7.

**Albert No (2019).** *Universality of Logarithmic Loss in Successive Refinement*. Entropy 21(2), 158. DOI [10.3390/e21020158](https://doi.org/10.3390/e21020158); [primary article](https://www.mdpi.com/1099-4300/21/2/158).

Section 3, Theorem 2, concerns discrete memoryless sources, logarithmic loss at the weaker decoder, arbitrary distortion at the stronger decoder, and asymptotic rate-distortion optimality of block codes. It is not a finite-cardinality simultaneous-hierarchy theorem. The similarly named “all sources are nearly successively refinable” literature has squared-error and additive-rate-loss assumptions that require separate scope checks.

## 5. Polynomial concentration: established tools, not new inequalities

### A direct primary source for interior L¹ control

**Eli Levin and Doron S. Lubinsky (2015).** *Lp Christoffel Functions, Lp Universality, and Paley–Wiener Spaces*. J. Anal. Math. 125, 243–283. DOI [10.1007/s11854-015-0008-2](https://doi.org/10.1007/s11854-015-0008-2); [author-hosted primary manuscript](https://lubinsky.math.gatech.edu/Research%20papers/LevLuLpChristoffelMar2013.pdf).

Theorem 1.3(a), manuscript p. 5, states nλ_{n,p}(μ,ξ)→π√(1−ξ²) E_p μ′(ξ), for p>0, regular μ supported on [−1,1], and an interior Lebesgue point where the absolutely continuous density is lower-semicontinuous. Here λ minimizes ∫|P|^p/|P(ξ)|^p over degree≤n−1. For p=1 and Lebesgue measure this gives |P(ξ)|≤Cξ n∫|P|. The introduction immediately before the theorem also records classical compact-interior bounds C₁≤nλ_{n,p}≤C₂ under local density upper/lower bounds. These provide direct context for O(r) interior concentration; no nonnegative-polynomial factorization is needed for the fixed-point L¹ conclusion.

**András Kroó and Doron S. Lubinsky (2013).** *Christoffel Functions and Universality in the Bulk for Multivariate Orthogonal Polynomials*. Canad. J. Math. 65(3), 600–620. DOI [10.4153/CJM-2012-016-x](https://doi.org/10.4153/CJM-2012-016-x); [author PDF](https://lubinsky.math.gatech.edu/Research%20papers/KrooLubMultFeb2012.pdf).

Lemma 5.2, manuscript p. 12, gives compact-interior Christoffel bounds for measures with density bounded above and below in a ball. The paper's developed setting is multivariate; cite it as related concentration geometry, and use Levin–Lubinsky for a clean explicitly univariate L¹ statement. The manuscript and final publication use different equation numbering around this lemma.

### Markov–Lukács factorization

**Jiawang Nie and Linghao Zhang (2025; online 2024).** *Polynomial Optimization Over Unions of Sets*. Vietnam J. Math. 53, 835–857. [Primary full text, DOI 10.1007/s10013-024-00700-3](https://link.springer.com/article/10.1007/s10013-024-00700-3).

Section 4, Eqs. (4.2)–(4.3), explicitly restates and attributes the classical interval factorization. For degree≤2m, a nonnegative polynomial is p²+(x−a)(b−x)q² with deg p≤m and deg q≤m−1. For degree≤2m+1 it is (x−a)p²+(b−x)q² with deg p,deg q≤m. This is a verified modern primary-paper restatement, not a claim that the result originated with Nie–Zhang. Combined with the appropriate weighted L² evaluation bounds, it gives an alternative route to interior L¹ control. The current elementary Fourier proof avoids this additional machinery.

**Victoria Powers and Bruce Reznick (2000).** *Polynomials that are positive on an interval*. Trans. Amer. Math. Soc. 352(10), 4677–4692. [Verified DOI](https://doi.org/10.1090/S0002-9947-00-02595-2); [author-institution bibliographic record](https://experts.illinois.edu/en/publications/polynomials-that-are-positive-on-an-interval/).

This is an important historical/constructive positivity reference. Its metadata and abstract were verified, but its complete text was not retrieved in this audit. No unverified internal theorem number is assigned to it. The exact degree-controlled factorization above was instead checked in Nie–Zhang.

### Positive kernels and localization

**I. O. Raikov and Y. M. Beltukov (2025; preprint 2024).** *The kernel polynomial method based on Jacobi polynomials*. Applied Mathematics and Computation 490, 129207. [Publisher article](https://www.sciencedirect.com/science/article/pii/S0096300324006684); [primary preprint](https://arxiv.org/html/2407.03328v1).

Sections 3–4, Eqs. (28)–(29), (49), and (52)–(55), construct positive degree-N−1 polynomial kernels, analyze resolution, and give mean/variance formulas. At α=β=0 these are polynomial densities; interior variance is O(N⁻²). This confirms that positive polynomial localization is established machinery. It does not give a Bregman hierarchy lower bound or the present stochastic asymptotics. The current Chebyshev Ω(r/log r) construction supersedes the earlier beta-based proposal; this source is context, not an objection to a sharpness claim that the manuscript does not make.

## 6. What the polynomial construction adds beyond approximation

The following is a deduction from Phase 7 and elementary approximation, not a theorem located in the preceding literature. For each fixed four-point smooth gadget, approximate its positive continuous curvature uniformly by a polynomial that remains positive, then integrate twice. Uniform generator error δ changes any Jensen clustering cost by at most 2δ. This holds for arbitrary stochastic encoders as well as deterministic partitions. Since a fixed gadget has positive flat denominators, sufficiently accurate approximation preserves any prescribed finite hierarchy-price lower bound.

Consequently, qualitative unboundedness over the union of polynomial degrees already follows from Phase 7 plus approximation. The quantitative degree requirement is not supplied by that argument. The current construction adds an explicit degree-versus-price lower bound, fixed posterior locations, deterministic and stochastic leading terms, and a concrete mechanism controlling stochastic refinement. Its random-function-table lower bound and separated explicit upper-channel means are actual proof ingredients; uniform approximation at every possible stochastic centroid is neither needed nor asserted.

## 7. Claim boundaries and remaining uncertainty

- The finite-order and monotone-curvature results are scalar comparison results combined with existing hierarchy machinery.
- The eventual-endpoint-monotonicity result is a useful structural consequence: under its stated positive-interior-curvature hypotheses, endpoint flatness alone cannot produce the Phase 7 fixed-four-state divergence. Its compactness argument uses four states; an extension to arbitrary source count has not been proved.
- The fixed-generator analytic statement differs from a degree-uniform supremum in which the polynomial changes with r.
- The current equal-mass four-state bounds are Ω(r/log r)≤Cᵣˢᵗᵒᶜʰ≤Cᵣᵈᵉᵗ≤O(r), with the supremum including arbitrary quartet spacing. The lower bound already uses one fixed equally spaced quartet. The general upper constant is 384r+1728; equal spacing improves it to 192r+864. Only the broader arbitrary-weight/arbitrary-source-count setting retains the established O(r²) two-capacity and O(r⁴) all-capacity bounds. The four-equal-mass linear bound has not been extended to that broader setting.
- Markov bounds, Chebyshev identities/localization, polynomial positivity factorization, and interior Nikolskii/Christoffel concentration belong to classical analysis. The possible contribution is their particular hierarchy application and stochastic construction.
- No directly matching primary theorem for the endpoint-monotone four-state statement or the polynomial-degree Bregman hierarchy gap was identified in the sources examined. This is a bounded negative search result, not evidence establishing priority. A publication-level novelty assessment still requires targeted citation-chain work and inspection of the original Lin article.
- No claim is supported here of a necessary-and-sufficient doubling classification, a uniform bound across all analytic generators, large total-risk price, nonvanishing absolute loss, or sharp degree dependence.

The hierarchy-transfer and geometric tools used here have established antecedents. The manuscript gives explicit scalar comparisons and degree-controlled constructions for this finite cardinality-constrained problem; priority and sharpness are not claimed.
