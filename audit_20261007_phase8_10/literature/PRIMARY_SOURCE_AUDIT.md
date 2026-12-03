# Independent primary-source audit

Audit date: 2026-10-07. Scope: external dependencies and nearest identified antecedents for C01–C11 in `packets/DEFINITIONS_AND_CLAIMS.md`. Earlier ledgers supplied retrieval pointers only. Conclusions below come from the indicated primary text and fresh calculations. No author response or earlier positive review was used. This is a bounded literature audit, not a priority certification or a re-audit of every manuscript proof.

## Principal findings

1. **The classical all-capacity transfer dependency is substantively supported.** The author-hosted Lin–Nagarajan–Rajaraman–Williamson PDF was recovered, but it is a 10-page **author manuscript of the SODA 2006 conference version**, whose transfer result is **Theorem 2.1**, not the 2010 journal Theorem 2.3. Final proceedings pagination was not authenticated. The latter journal original text was **not obtained or read**. Grosswendt independently states the needed theorem as Definition 2.10 / Theorem 2.11, printed p.29, and attributes it to journal Theorem 2.3.
2. **The factor-32 claim does not fail because of weighting or Hilbert-space scope.** Grosswendt's k-means statement itself is unweighted and finite-dimensional. The manuscript supplies a valid independent weighted centroid argument, sufficient for the same augmentation parameters. These extensions should be attributed to that argument, not quoted as the literal scope of the thesis.
3. **Two inspected source passages need care.** Grosswendt's printed Lemma 2.13 proof contains an invalid scalar norm bound. Gzyl's inspected arXiv v1 Theorem 6.1 omits an orientation condition needed for its displayed comparison. Neither issue refutes C04: the manuscript proves the relevant weighted augmentation and oriented polynomial comparison independently. Reproducible exact checks are in [source_issue_check.py](source_issue_check.py) and [source_issue_check.json](source_issue_check.json).
4. **The identities and construction tools are established.** Bregman centroid/merge identities, agglomerative Bregman hierarchies, the square-root-curvature coordinate, Chebyshev needles, and first-moment spectral formulations all have direct antecedents below. Those antecedents do not themselves imply the claimed uniform quartet prices, last-two-capacity reduction, or degree-dependent hierarchy envelopes.
5. **Priority remains unconfirmed.** The bounded searches did not identify an inspected theorem with those same conclusions and quantifiers. Several searches returned irrelevant results. This provides no evidence that an earlier result does not exist.

## C03/C04: the exact transfer dependency

### Original Lin author text recovered, journal text still unavailable

[Lin et al., author PDF](https://www.ccs.neu.edu/home/rraj/Pubs/incremental.pdf), §2.1–2.2, PDF pp.4–5, Definition 2.1, Remark 2.1 and Theorem 2.1, gives a general ordered-solution framework: cost and benefit are monotone along the partial order; augmentation extends a solution to a requested benefit while costing at most a linear combination of current cost and the corresponding optimum. Its deterministic bound is (4\gamma\delta), for (\gamma\ge1,\delta>0). Remark 2.1 permits filling a chain to a maximal chain in the ranked-poset setting. I read the rendered theorem and its proof after OCR; the PDF's embedded text encoding is unusable. Its 10-page format and conference result numbering distinguish it from the 37-page SIAM article. [The SIAM journal record](https://epubs.siam.org/doi/10.1137/070698257) establishes DOI and publication identity, but the full journal theorem was not read.

[Grosswendt, thesis](https://d-nb.info/121830152X/34), Definition 2.10 / Theorem 2.11, printed p.29 (PDF p.35), specializes augmentation to coarsening a (k')-clustering to (k<k'), with

\[
 D(P')\le\gamma D(P)+\delta\operatorname{OPT}_k.
\]

It states the (4\gamma\delta) conclusion for (\gamma,\delta\ge1). Its abstract statement adds no Euclidean geometry, unweightedness, or merge-cost subadditivity premise. Its underlying clustering convention is **exactly** (k) nonempty cells (printed p.2), and its initialization explicitly starts with a zero-cost clustering. The text following Algorithm 1 discusses filling omitted capacities. The thesis identifies this as Lin journal Theorem 2.3. Lemma 2.13, printed pp.30–31, Corollary 2.14 and Theorem 1.2, p.32, give the unweighted Euclidean factor 32.

### Translation to the manuscript's finite partition setting

The following is an independent check, not additional wording attributed to either source.

- On the finite partition lattice, order partitions by coarsening and put benefit (N-|P|). Refinement monotonicity makes cost monotone in this order. No other subadditivity condition is necessary.
- If augmentation returns fewer than (k) cells, split its merged groups along the original fine cells until there are (k). This keeps it a coarsening of the original partition and cannot increase cost. At-most and exact flat optima agree under refinement monotonicity for (1\le k\le N).
- For completeness, let (a_k=\operatorname{OPT}_k), and start from an optimal zero-cost partition of the smallest zero-optimum capacity. All its refinements have zero cost. Set (b=2\gamma) and choose (t_0>0) below (2\delta\min\{a_k:a_k>0\}). At thresholds (t_j=b^jt_0), let (k_j) be the smallest capacity with (\delta a_{k_j}\le t_j/2). Coarsen toward (k_j), or retain the current partition if it already has at most (k_j) cells. Inductively the cost is at most (\gamma t_{j-1}+t_j/2=t_j). For each positive (a_k), the first qualifying threshold satisfies (t_j<2b\delta a_k=4\gamma\delta a_k). Take the first retained partition of size at most (k). These choices form one nested sequence. Filling intermediate capacities by refinement preserves the bound. The all-zero case is immediate.

Thus zero optima and at-most budgets pose no theorem gap here. The abstract implication remains valid even if one avoids the source pseudocode's terse normalization conventions.

### Source-proof defect in Grosswendt, and why it does not propagate

The final displayed norm inequality on printed p.31 would require

\[
 (2a+b)^2\le4a^2+2b^2,
\]

which fails at (a=b=1). The rendered page confirms this is present in the PDF, not text-extraction noise. There are also indexing/partition typos earlier on that page. This challenges that proof step, **not the lemma's conclusion**.

The manuscript's separate argument is stronger. For a weighted cell with mean (m), mass (W), and variance (V), assign each point to a closest target center (c_{a(i)}). Then

\[
 W\min_j\|m-c_j\|^2
 \le2V+2\sum_i p_i\|x_i-c_{a(i)}\|^2,
\]

so the centroid identity bounds assignment of the whole cell by (3V+2\sum_i p_i\|x_i-c_{a(i)}\|^2). Weakening 3 to 4 gives the claimed augmentation. This uses arbitrary positive real weights and works in the finite-dimensional affine span of any finite Hilbert-space sample. Consequently the imported factor 32 is justified despite the printed source-proof defect. This audit does not propose changing the manuscript constant.

## Current hierarchy-price literature

[Arutyunova–Röglin, Algorithmica 87 (2025)](https://link.springer.com/article/10.1007/s00453-025-01327-7), Definition 4, p.1426 (PDF p.7), and Theorem 1, p.1427 (PDF p.8), restate the nesting framework for diameter, radius, and discrete radius. Theorem 4, p.1430, and Theorem 5, p.1431, with its proof completed p.1446, yield exact prices (3+2\sqrt2) for radius/diameter and 4 for discrete radius. The text defines a (k)-clustering using at most (k) nonempty clusters. These are maximum-distance objectives. Their sharp constants cannot be substituted for a Bregman **sum** cost, nor do they imply C02, C06, or C08. The 2025 final article was read, rather than relying only on its 2022 abstract.

## Closest Bregman identities and hierarchy antecedents

| Primary source and inspected location | What it supplies; what does not follow |
|---|---|
| [Banerjee–Merugu–Dhillon–Ghosh, *Clustering with Bregman Divergences* (2005)](https://jmlr.org/papers/volume6/banerjee05b/banerjee05b.pdf), Proposition 1 pp.1710–1711; Theorem 1 p.1714 | Positive-probability weighted centroid minimization and within/between Bregman-information decomposition. These directly precede the Jensen-cost representation and exact population refit identities. The inspected statements do not contain a uniform simultaneous-cardinality approximation bound. Soft mixture-model fitting in this paper should not be identified with the audit packet's restricted-output degradation-channel problem. |
| [Telgarsky–Dasgupta, *Agglomerative Bregman Clustering* (2012)](https://cseweb.ucsd.edu/~dasgupta/papers/relabreg.pdf), §3 Definition 3.2, Lemma 3.5, Corollary 3.6, Proposition 3.8, PDF p.4; §6 Algorithm 1, PDF p.7 | Cluster cost, weighted bias/variance identity, centroid minimization and the merge-cost identity, followed by a greedy agglomerative tree. This is direct antecedent work for Bregman hierarchies. The inspected results are not degree-dependent optimal hierarchy prices or a theorem that every level of that greedy tree approximates its flat optimum by a uniform factor. |
| [Garcia–Nielsen, *Simplification and hierarchical representations of mixtures of exponential families* (2010)](https://www.lix.polytechnique.fr/~nielsen/simplificationGMMs%28SIGPRO%29-2010.pdf), author proof, §3.3 pp.6–7, Eqs.(35)–(36) | Now recovered despite earlier access failures. It builds a Bregman agglomerative hierarchy of weighted exponential-family components and obtains mixtures at each resolution using centroids. The size-selection discussion uses a prescribed KL quality threshold. It does not state a worst-level ratio to every unrestricted flat optimum or the packet's curvature-degree envelope. The retained file is an author-hosted journal proof with placeholder pagination, not asserted to be the final typeset issue. |

The existence of Bregman trees and the merge algebra are prior art. A proof combining them with new quantitative polynomial estimates could still establish a new theorem; identifying familiar ingredients alone neither proves nor disproves originality of the resulting bound.

## The curvature coordinate and its limitations

[Gomes-Gonçalves–Gzyl–Nielsen (2018)](https://arxiv.org/pdf/1810.10770), §1.1 Eq.(1.1), p.2, explicitly uses (h=\int\sqrt{\varphi''}) to turn a separable Hessian metric into Euclidean distance. Theorem 1.1, p.6, gives (h^{-1}(\operatorname{mean}h(x_i))) as the centroid for that **metric squared**; §§5–6, pp.16–20, discuss hierarchical clustering. This transformed centroid is generally different from the right Bregman centroid (\operatorname{mean}(x_i)). The formula after Theorem 1.1 suggesting agreement with a left Bregman centroid must not be read as a general same-generator identity. For example, for (\varphi(t)=t^4/12) on positive (t), the two coordinates are proportional to (t^2) and (t^3), respectively. The coordinate itself is established; oriented comparison uniform over polynomial zeros and degrees requires the manuscript's further work.

[Gzyl, *From generalized arithmetic means to geodesics to Hamilton dynamics to Bregman divergences* (2020)](https://arxiv.org/pdf/2007.15473), §3 Eq.(3.2), p.5, supplies the pullback metric identity. Theorem 6.1, pp.13–14, imposes (C^3) convexity, a (C^2) diffeomorphism (U) factoring the Hessian, and a fixed sign for derivative products. This is not a theorem for arbitrary nonnegative polynomial curvature with zeros. Moreover, the following exact calculation shows that its unrestricted endpoint statement requires an orientation repair.

### Exact check of the Gzyl orientation issue

Version examined: **arXiv:2007.15473v1, 29 July 2020**. SHA-256: `7bff45f19d276bbff79aa664a6759422fff576bcb397b267e3a1a84491ceafe9`.

Definition 6.1, Eq.(6.1), p.11 defines 

\[
\delta_\Phi^2(x,y)=\Phi(x)-\Phi(y)-\langle x-y,\nabla\Phi(y)\rangle=B_\Phi(x,y).
\]

The setup on p.12 allows arbitrary endpoints with (\gamma(0)=x,\gamma(1)=y); p.13 selects (\gamma(t)=x+t(y-x)). I found no endpoint order or positive-velocity hypothesis in this setup or in Theorem 6.1. Equation (6.7), p.14, gives (\delta_\Phi^2(y,x)\le d_U(x,y)^2/2) when (K\ge0).

Take (M=(0,\infty)), (\Phi(t)=t^4/12), (U(t)=t^2/2). The map is a smooth diffeomorphism onto (U(M)), 

\[
 \Phi''(t)=t^2=(U'(t))^2>0,\qquad U''(t)U'(t)=t>0.
\]

For the source's (x=2,y=1), however,

\[
 \delta_\Phi^2(y,x)=B_\Phi(1,2)=17/12,
 \quad \tfrac12 d_U(2,1)^2=9/8,
 \quad 17/12-9/8=7/24>0.
\]

The forward orientation is (B_\Phi(2,1)=11/12<9/8). In Eq.(6.6)'s one-dimensional remainder, the factor (dU(\gamma(s))=U'(\gamma(s))(y-x)\,ds) contributes a third directional sign. Assuming only (U''U'\ge0) does not control this sign for both orientations. The plus sign in Eq.(6.4) also conflicts with Definition 6.1, but the counterexample uses the explicit original definition and does not rely on that apparent typo.

Classification: **counterexample to the unrestricted statement as printed in this inspected preprint**, with a missing orientation premise explaining it. No claim is made about uninspected corrected or published versions. C04 cites this literature as coordinate antecedent and supplies its own two-orientation proof; therefore this is not a counterexample to C04 and not a surviving proof dependency failure.

## Polynomial tools: antecedents, not hierarchy-price theorems

| Primary source and inspected location | Verified role and scope |
|---|---|
| [Dritschel–Woerdeman, *Outer factorizations in one and several variables* (2004)](https://arxiv.org/pdf/math/0403099), Introduction p.1 | States the classical scalar Fejér–Riesz factorization, degree at most (n), with an outer factor having no roots in the **open** disk. Boundary roots are allowed. It is a valid modern primary exposition, not the historical original of the scalar theorem. |
| [Kovrijkine/Kovrizhkin, *Some results related to the Logvinenko–Sereda theorem*](https://arxiv.org/pdf/math/0012186), Lemma 1 pp.4–5 Eq.(8), following corollary p.6 Eq.(9) | Analyticity on (D(0,5)), unit interval containing 0, positive-measure subset, normalization at 0, and complex growth on radius 4 give a propagation exponent (log M/log2); the (L^p) form adds (1/p). The local lemma has no global thick-set premise. The quartet's rescaling and growth estimates remain a separate application. |
| [Kroó–Szabados, *Polynomial inequalities with asymmetric weights*](https://real.mtak.hu/102404/1/asym.new.pdf), Proposition 1 and proof pp.6–7 | Gives the degree-(4n) squared-Chebyshev interior needle (T_n(1+h^2-x^2)^2/T_n(1+h^2)^2), with logarithmic-over-degree window selection. Its printed Eq.(12) claims a positive lower tail throughout a region containing Chebyshev zeros, so that lower bound cannot be used literally. This supports construction attribution; the manuscript's needed estimates are independently proved. Only the repository manuscript was inspected. |
| [Slot–Laurent, *Improved convergence analysis of Lasserre's measure-based upper bounds for polynomial minimization on compact sets*](https://arxiv.org/pdf/1905.08142), §4.1 Definition 5 / Theorem 12 pp.18–19; Lemmas 11–13 and Corollary 4 | Explicit interior and endpoint squared-Chebyshev needles with degree (4r), interior tail (4e^{-rh/2}) and endpoint tail (4e^{-r\sqrt h/2}), plus Markov-based local lower estimates. The supplied proofs establish the relevant localization mechanism. Different affine polynomial arguments and integral normalization in C05 still require the manuscript calculations. |
| [Slot–Laurent, *Near-optimal analysis of Lasserre's univariate measure-based bounds for multivariate polynomial optimization*](https://arxiv.org/pdf/2001.11289), Theorem 1 in introduction; §2 Lemma 1, PDF p.8; discussion PDF p.17 | Uses endpoint needles and normalized SOS densities to obtain a logarithm-squared-over-degree-squared rate under support conditions. This is a polynomial-minimization hierarchy, not a hierarchy of partitions. The rate's visual resemblance to C05/C06 neither proves the same bound nor proves its sharpness. The fetched arXiv file contains a publisher-layout version; locators here are PDF pages. |
| [de Klerk–Laurent, *Worst-case examples for Lasserre's measure-based hierarchy for polynomial optimization on the hypercube*](https://arxiv.org/pdf/1804.05524), Lemma 1.2 p.3; Corollary 2.3 p.7; Theorem 3.1 / Corollary 3.2 p.8 | Connects normalized SOS first moments to the smallest orthogonal-polynomial zero and establishes endpoint distance of order (d^{-2}) for fixed Jacobi weights. This is direct antecedent for the first-moment spectral calculation. Passing from its SOS statement to all nonnegative polynomials and the odd-degree Radau formula requires the separate argument supplied in the project. Moment asymmetry alone is not a hierarchy-price lower bound. |

Kroó's 2015 original *Multivariate “needle” polynomials with application to norming sets and cubature formulas*, DOI [10.1007/s10474-015-0507-8](https://link.springer.com/article/10.1007/s10474-015-0507-8), remained subscription-only in the attempted routes. **Its full text was not read.** Kroó–Swetits 1992 was not retrieved or read. Attributions to those earlier works are reported through the independently read Slot–Laurent reference chain, not as first-hand theorem verification.

## Claim-level interpretation and unresolved access

| Finding | Claim linkage / exact location | Classification and impact |
|---|---|---|
| LIT01 | C03/C04; Lin journal Theorem 2.3 | **Incomplete original-version access, low residual severity.** Exact journal wording unverified; original-author conference Theorem 2.1 and explicit finite-partition translation supply the needed theorem. Do not claim journal full-text inspection. |
| LIT02 | C03/C04; Grosswendt Lemma 2.13 proof, p.31 | **Refuted source proof step, medium source-level severity; no surviving project gap.** The displayed scalar inequality fails, while the manuscript's independent stronger weighted proof establishes the conclusion needed. |
| LIT03 | C04; Gzyl arXiv v1 Theorem 6.1 Eq.(6.7), p.14 | **Refuted unrestricted source statement / missing orientation premise, substantial source-level severity; no surviving project gap.** Explicit rational counterexample satisfies the printed regularity assumptions. The manuscript does not use this comparison as its bound. |
| LIT04 | C02/C05; Kroó–Szabados repository manuscript Eq.(12), p.7 | **Refuted literal positive-tail lower bound, source-only concern.** Squared Chebyshev roots preclude the stated pointwise positive lower bound throughout the tail. Attribution remains appropriate; independent kernel estimates are necessary and present. |
| LIT05 | C02–C09; historical-priority interpretation | **Unverified priority, not a mathematical allegation.** The inspected sources establish ingredients and neighboring results. Bounded and sometimes poor-quality retrieval does not settle whether the final combinations appeared earlier. |

| Claims | Literature conclusion |
|---|---|
| C01, C10 | Conditional Jensen and centroid decompositions are classical tools; the exact independent-function-table/hidden-randomness hierarchy comparison is a separate argument. The inspected clustering sources do not certify the packet's stochastic factor 2. |
| C02 | Outer factorization, analytic propagation, and interior needles are established. Their combination with the four-state compatibility analysis is separate. No priority conclusion follows. |
| C03, C04 | The augmentation implication is independently verified from an original author text and a thesis restatement, with the scope translation checked above. The (h)-coordinate is established; the uniform degree-dependent oriented estimate and resulting bound are additional calculations. |
| C05, C06 | Endpoint needles and logarithmic window tuning are established. The mass/gap choice, incompatible-partition lower bound, and uniform arbitrary-weight quartet upper bound are not supplied by those polynomial theorems. |
| C07 | First-moment asymmetry and coordinate comparisons do not by themselves force hierarchy cost. An obstruction to a fixed comparison method must remain distinct from an all-capacity price lower bound. |
| C08, C09 | No inspected source gives the exact original-weight four-state reduction or uniform-in-(N) anchor embedding. The bounded search does not establish their historical priority. |
| C11 | Affine/rescaling invariance is an algebraic tool; neither novelty nor a fixed absolute-risk scale follows from the cited hierarchy literature. |

Remaining source-access limitations: the exact original **2010 Lin Theorem 2.3** and the **2015 Kroó full paper** were not read. Neither currently leaves C03/C04/C05 without a mathematical support route: the original conference theorem plus explicit translation cover the transfer, and inspected Slot–Laurent proofs plus the project's calculations cover the localization. No contact with authors, purchase, installation, external publication, or modification of earlier project files occurred.

See [ACCESS_LOG.md](ACCESS_LOG.md) for retrieval limits and [sources/SOURCE_MANIFEST.json](sources/SOURCE_MANIFEST.json) for retained-file hashes.
