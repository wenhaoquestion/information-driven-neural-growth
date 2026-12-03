Version 1 context: this audit records primary-source checks conducted during proof development. The global arbitrary-spacing upper bound has now passed two independent internal mathematical audits and is proved in Theorem 10.1. Prospective wording below records the research sequence, not an unresolved degree-order gap in v1. Historical novelty and external peer review remain unestablished.

# Phase 8 logarithmic-gap route: primary-source audit

Checked 7 October 2026. This bounded source audit supplements, without modifying, the delivered v0 manuscript and the preceding primary-literature audit included under `previous_reviews/`. It does not establish publication priority. The new hierarchy upper bounds being developed separately are not attributed to the classical analytic sources below.

## Useful conclusion

The exact classical tool needed for an asymmetric leakage argument exists: **local analytic propagation with an exponent controlled by complex growth**, rather than ordinary global Remez. Kovrijkine's Lemma 1 and its Lp corollary directly support the emerging fixed-nondegenerate-quartet proof. A second classical route uses outer Fejér–Riesz factorization and Poisson/Jensen. Neither source states the desired Bregman/cardinality hierarchy theorem.

There is also a much closer antecedent for the delivered Chebyshev kernel than the general positive-Jacobi-kernel citation: Kroó–Szabados explicitly use the same squared-Chebyshev interior needle and choose its width proportional to log(n)/n. The localization device should be attributed accordingly; the hierarchy construction and its degree-to-price application remain separate.

## 1. Kovrijkine: the directly useful local theorem

**Oleg Kovrijkine, Some results related to the Logvinenko–Sereda theorem**, Proc. Amer. Math. Soc. 129(10) (2001), 3037–3047, DOI 10.1090/S0002-9939-01-05926-3.

Primary full text inspected: https://arxiv.org/pdf/math/0012186 (19 December 2000 version; arXiv metadata may transliterate the surname Kovrizhkin). The publisher URL returned 403; publication metadata is corroborated by the AMS bibliography at https://www.ams.org/books/surv/274/surv274-endmatter.pdf .

**Lemma 1, printed preprint pp.4–5, Eq.(8):** Let φ be analytic on D(0,5), I a real interval of length 1 containing 0, and E a positive-measure measurable subset of I. If |φ(0)|≥1 and M=max_{|z|≤4}|φ(z)|, then

sup_I |φ| ≤ (C/|E|)^{log M/log 2} sup_E |φ|.

**Following corollary, printed p.6, Eq.(9):** For 1≤p<∞,

||φ||_{Lp(I)} ≤ (C/|E|)^{log M/log 2+1/p} ||φ||_{Lp(E)}.

Here C is absolute, and I need not be centered at 0. The proof factors the zeros in D(0,2), uses Harnack/Jensen to control the remaining analytic factor and zero count, then applies ordinary polynomial Remez. This is a local lemma; the global thick-set hypothesis of Theorem 1 is not required for its application.

### Own deduction for the current proof route

Let F(θ)=Σ_{|j|≤m} c_j e^{ijθ} be nonnegative, with |c_j|≤1. Suppose J is an interval of length ℓ, θ₀∈J, F(θ₀)=H>0, and E⊂J has |E|≥γℓ. Set φ(z)=F(θ₀+ℓz)/H. Then φ is entire and, on |z|≤4,

|φ(z)| ≤ [(2m+1)/H] exp(4mℓ).

The rescaled interval (J−θ₀)/ℓ has length 1 and contains 0. Since H≤2m+1, the growth upper bound is at least 1. Kovrijkine's corollary gives

∫_E F ≥ (γ/C)^{A+1} ∫_J F,
A = [log((2m+1)/H)+4mℓ]/log 2.

This is an original specialization/deduction in this audit, not a separately quoted theorem. If ℓ=Oδ(1/R), ∫_J F≥cδ and H=max_J F≥cδR, the exponent is Oδ(1+m/R+log⁺(m/R)). If the hierarchy geometry ensures the middle-pair kernel is at least cδ/R on E, then

s ≥ (cδ/R) exp{-Cδ[1+m/R+log⁺(m/R)]}.

Together with s≤C/R² this forces R=Oδ(m/log(m+2)). All geometric hypotheses must be proved separately. In particular, the δ-dependence must not silently be dropped for degenerating quartet gaps or moving knots near the normalized hull endpoints.

## 2. Fejér–Riesz / outer-factor route

**Michael A. Dritschel and Hugo J. Woerdeman, Outer factorizations in one and several variables** (2004), primary preprint https://arxiv.org/pdf/math/0403099 . Introduction, printed p.1: a scalar nonnegative trigonometric polynomial q of degree n on the unit circle is |p|² there, for an analytic polynomial p of degree at most n. The factor can be chosen with no zeros in the open disk. Boundary zeros are allowed. The paper then gives a new operator-valued proof and multivariable extensions; the scalar theorem is explicitly classical.

**Michael A. Dritschel and James Rovnyak, The operator Fejér–Riesz theorem**, primary author survey https://arxiv.org/pdf/0903.3639 , printed p.2. Its displayed classical theorem has the same hypotheses, and the accompanying paragraph explains the reciprocal-conjugate root-pair proof. This is a convenient exposition, not the original scalar discovery.

### Own elementary checks for its use

If p(z)=c∏(z−a_j), |a_j|≥1, then for |ζ|=1 and 0<ρ<1,

|ρζ−a|²−ρ²|ζ−a|²
=(1−ρ)[(1+ρ)|a|²−2ρ Re(ζ ā)]≥0.

Consequently |p(ρζ)|≥ρ^{deg p}|p(ζ)|≥ρ^n|p(ζ)|.

The harmonic Poisson identity for log|p| is valid even with boundary roots: verify it factor by factor. For |a|>1 use the harmonic extension of log|a−z|. For |a|=1 pass radially to the boundary; log|e^{it}−a| is integrable. Thus log|p(ρe^{iθ})| is the Poisson average of log|p(e^{it})|. A proof invoking Jensen on a leakage arc must keep its harmonic measure and its complement separate and handle boundary zero sets through this integrability fact. These checks establish the elementary tools, not the hierarchy reduction.

## 3. Sharp global Remez: exact scope and limitation

**Sergey Tikhonov and Peter Yuditskii, Sharp Remez inequality**, Constructive Approximation 52 (2020), 233–246, DOI 10.1007/s00365-019-09473-2. Full primary preprint inspected: https://arxiv.org/pdf/1809.09726 (v2, 20 October 2018).

**Theorem 1.1, printed p.2:** A complex trigonometric polynomial Q of degree at most n, with |Q|≤1 on a measurable subset of one period having measure at least 2π−s, 0<s<2π, obeys

||Q||∞ ≤ T_{2n}(sec(s/4)).

Theorem 1.2 gives the corresponding analytic polynomial on the unit circle with T_n rather than T_{2n}. Do not confuse these two degree conventions. Equality is explicitly characterized. For small s the exponent is Θ(ns).

**Tamás Erdélyi, The sharp Remez-type inequality for even trigonometric polynomials on the period**, primary preprint https://arxiv.org/pdf/1809.07466, gives the same sharp bound for even complex trigonometric polynomials; see abstract and Theorem 2.1. The general Tikhonov–Yuditskii theorem avoids needing evenness.

### Own relevance/limitation assessment

For Q(θ)=g(cosθ), a physical gap of width ε a fixed distance from ±1 has circular measure O(ε), so suppression on its entire complement yields an exp(O(rε)) limit. In contrast, the classical algebraic Remez worst case is an endpoint gap, giving exp(O(r√ε)). Applying the endpoint exponent to an interior localization claim is a loss.

Global Remez alone does not solve the hierarchy question: its complement includes both sides of a deleted gap. The hierarchy conflict allows substantially more weighted leakage outward than inward. A lower bound on the sum of both tails cannot be reinterpreted as a bound on the inward tail. Nor does a small weighted L1 tail automatically bound its supremum without an additional step. Kovrijkine's local growth lemma resolves this particular obstruction when the geometry supplies local mass and a nearby inward arc.

## 4. A direct antecedent for the precise Chebyshev needle

**András Kroó and József Szabados, Polynomial inequalities with asymmetric weights**, Jaén Journal on Approximation 10 (2018), 81–100. Primary repository record: https://real.mtak.hu/102404/ . Primary manuscript inspected: https://real.mtak.hu/102404/1/asym.new.pdf (dated 9 December 2018).

**Proposition 1 and its proof, printed pp.6–7:** The manuscript introduces

q_{n,h}(x)=T_n(1+h²−x²)² / T_n(1+h²)²,

a degree-4n nonnegative needle. It gives Gaussian-type core estimates for |x|≤h and selects h=9β log(n)/n in an asymmetric-weight example. This is the same algebraic localization mechanism as the delivered construction, up to scaling and normalization. Its reference [3] is Kroó–Swetits (1992), on interpolation-point density and Saff's contamination principle.

**Verification caution:** The repository PDF is a draft with visible placeholders and typographical errors, including an asserted positive lower tail bound incompatible with zeros of T_n. We do not rely on that lower bound, or promote every displayed draft estimate to a verified theorem. The publisher PDF URL http://www.ujaen.es/revista/jja/pdf/pre/jja-0010-01-18-5.pdf could not be retrieved. Attribution to its explicit kernel construction is safe; citing precise sharp constants requires the final version or an independent proof.

## 5. Closest hierarchy sources and bounded negative search

The previous audit's Lin–Nagarajan–Rajaraman–Williamson augmentation framework remains the closest directly relevant approximation framework. This pass again verified its author publication record but did not retrieve the original full text. Do not upgrade the previous source-access claim: the augmentation theorem was checked through the primary Großwendt thesis and Arutyunova–Röglin paper, not through the original Lin article itself.

New primary check: **Vincent Garcia and Frank Nielsen, Simplification and hierarchical representations of mixtures of exponential families**, Signal Processing 90 (2010), 3197–3212, DOI 10.1016/j.sigpro.2010.05.024. Author manuscript URL: https://www.lix.polytechnique.fr/~nielsen/simplificationGMMs%28SIGPRO%29-2010.pdf . A search-indexed primary excerpt from Section 3.3 gives an agglomerative Bregman hierarchy for weighted mixture components and discusses sided/symmetric linkages; direct opening returned 403. The publisher abstract was accessible at https://www.sciencedirect.com/science/article/abs/pii/S0165168410002264 . No polynomial-curvature envelope or multiplicative simultaneous-cardinality theorem was verified in these accessible portions. Because the full manuscript could not be inspected, this is a scope observation rather than a categorical claim about every theorem in the paper.

Searches specifically combined Bregman/Jensen/cardinality/quantization/successive-refinement/hierarchy/degree and approximation-price terms. No directly matching primary degree-dependent four-state hierarchy theorem was identified. This is a bounded negative search result, not evidence proving novelty. Likewise, no primary one-sided first-moment theorem was found in exactly the requested formulation; the local analytic lemma supplies a usable reduction instead.

## Recommended attribution and claim boundaries

- Cite Kovrijkine for local analytic propagation if that route is used; it need not be presented as a new polynomial uncertainty theorem.
- Cite Fejér–Riesz as classical; if using it, give the elementary radial and Poisson details so boundary zeros are harmless.
- Add the closer Kroó–Szabados squared-Chebyshev needle antecedent while warning internally about the draft's errors; prove all needed tail estimates independently.
- A fixed-separated-quartet Oδ(r/log r) result, once fully checked, does not itself settle the global arbitrary-spacing envelope.
- Keep all delivered v0 files unchanged until the new geometry, constants and scope are independently reviewed.
