# Independent exploration C: information landscapes and secret sharing

Read `RESEARCH_TASK_EN.md` and `RESEARCH_INPUTS_EN.md` in full. This note records independent derivation, an actual novelty refutation, and a possible strengthened lemma. It does not claim a substantial original research result.

## Scientific question

Consider structural expansion as adding observable modules. A module set S admits Bayes log-loss H(Y|X_S), so its gain is I(Y;X_S). Does this information objective itself constrain the geometry of structural improvement beyond monotonicity? Is low-order instrumentation sufficient to certify absence of useful larger growth?

Simple XOR counterexamples, conditional-independence submodularity, and general greedy-feature-selection caveats are extensively known. Those facts cannot be the central contribution. The stronger question is an exact characterization of all possible gain landscapes and their observational ambiguity.

## Exact derivation: one-bit universality with bounded finite alphabets

Let N=[d]. Let F:2^N->[0,1] be monotone with F(empty)=0. We permit F(N)<1, including the zero function. Every such F is exactly I(Y;X_S) in bits for a uniform binary target Y and finite-alphabet modules.

List all distinct values of F, together with 0 and 1, as 0=v_0<v_1<...<v_L=1. Let a public selector J take values 1,...,L with P(J=j)=v_j-v_{j-1}, independently of Y. For each nonempty A subset N, construct a block of |A| bits B_A=(B_{A,i}:i in A), independently across A conditional on (Y,J):

* If F(A)>=v_J, choose B_A uniformly among binary vectors whose parity is Y.
* Otherwise, choose B_A uniformly over all binary vectors.

Define X_i=(J,(B_{A,i}:A contains i)). Every X_i consists of J and exactly D=2^(d-1) bits, regardless of F. Thus |alphabet(X_i)|<=L 2^D<=(2^d)2^D. Y is always one fair bit; there is no dependence of the alphabet bound on denominators or spacings between distinct profile values.

Fix S and j. If F(S)>=v_j, the S block itself has parity Y (when S nonempty); hence Y is a function of X_S. If F(S)<v_j, every A contained in S is unqualified by monotonicity, so its full observed block is independent uniform noise. For A not contained in S, only a proper subset of its coordinates is observed. A proper subset of a uniform parity-constrained vector is uniform, independent of its parity Y. Therefore every observed block is uniform and independent of Y, and all observed blocks are jointly independent given (Y,J=j), with a law not depending on Y. Consequently I(Y;X_S|J=j)=1{F(S)>=v_j}. Since J is included in X_S for nonempty S and independent of Y,

I(Y;X_S)=sum_j(v_j-v_{j-1})1{F(S)>=v_j}=F(S).

The empty case holds separately. This proves the assertion completely. A more economical construction only uses minimally qualified A at each level, but the redundant all-subset compiler is useful for indistinguishability.

## Strengthening: identical low-order observations, arbitrary remaining profiles

Fix r<d and a finite family of monotone profiles {F_a}, each satisfying F_a(S)=0 whenever |S|<=r. Use the UNION of all profile values to build a common selector J distribution, and use the same all-subset block indexing for every family member. The prior proof yields the requested exact profile under each distribution P_a.

For every S with |S|<=r, and every j, all blocks fully observed by S are unqualified under every F_a. All partially observed blocks have a uniform proper marginal. Thus, under every P_a, conditional on J=j, the vector (B_{A,i}: i in S, A contains i) is an independent collection of fair bits and is independent of Y. Its dimension is |S|2^(d-1), counting distinct block-coordinate slots. J appears identically in each X_i. Hence the ENTIRE joint law of (Y,X_S), not just entropies or mutual informations, is exactly the same for every a.

This proves simultaneous arbitrary r-flat information profiles with identical order-r observational laws, fixed fair binary labels, and common feature alphabets. Any algorithm whose data consist only of separately sampled order-r marginals has the same transcript distribution under all these profiles, even adaptively and with unlimited samples. This last restriction matters: overlapping observations on the SAME training record could collectively expose a higher-order sample and defeat the premise.

Potential significance: universal local diagnostics require assumptions about higher-order structure, not merely an improved entropy estimator. Limitation: module alphabets are enormous, and the operational indistinguishability result is immediate once the distributional construction is established.

## Novelty audit: central broad theorem is already known

Primary source inspected: Oriol Farras, Torben Brandt Hansen, Tarik Kaced, Carles Padro, *On the Information Ratio of Non-perfect Secret Sharing Schemes*, Algorithmica 79(4), 987–1013 (2017), DOI 10.1007/s00453-016-0217-9. Author manuscript: https://eprint.iacr.org/2014/124.pdf (September 2, 2016 version). Publication metadata corroborated by the UPC repository: https://upcommons.upc.edu/entities/publication/56bec02e-7923-43e6-9d97-443e08f7921c .

Their Definitions 2.2–2.3 define the normalized mutual-information profile as an access function. Theorem 4.2 (printed pages 8–9) proves every access function is realizable. I inspected its complete construction: it distributes nested independent secret components with specified entropies by additive perfect shares. Rational profiles admit linear schemes with secret dimension equal to the least common denominator; irrational profiles use nonuniform secret components. Remark 3.4 identifies the denominator restriction for linear schemes. Proposition 2.10 already supplies the maximum-marginal-increment share-entropy bound. Section 5 develops polymatroid compatibility and entropy linear programming. Therefore unrestricted information-profile universality, its existence via parity blocks, and those basic capacity lower bounds MUST NOT be presented as new. The fixed fair-bit target and common low-order marginals above are narrower refinements whose novelty is unestablished; they may be elementary corollaries of existing techniques.

## Adversarial cases and scientific limitations

1. If raw joint (X_1,...,X_d,Y) samples are available, a low-order observation impossibility does not apply. Hidden noiseless parity can be recovered with linear algebra from O(d) sufficiently informative samples.
2. Adding a module means making additional existing information observable. The theorem does not describe creation of information by neural splitting, training dynamics, realizable small neurons, or affordable discovery.
3. Arbitrary monotone landscapes require potentially exponential module entropy. No claim about scalar bounded-precision neurons follows.
4. J is public and shared. Suppressing J changes the information profile; one cannot silently delete that variable to improve the apparent resource count.
5. Full gain F(N)=1 is not essential for the construction, but known access functions require it. Adding an additional final revealing module embeds F(N)<1 profiles into the standard framework, so this is no substantial novelty.
6. Common r-marginals are exact for a FINITE family when using finite selector alphabets. An uncountable simultaneous family can use a continuous common threshold U, but then feature alphabets cease to be finite. Do not claim a common finite alphabet for uncountably many selectors based on this proof.
7. Negative result alone does not determine an adaptation mechanism. It shows that further distributional and resource assumptions carry the scientific content.

## Recommendation to lead researcher

Use this route as a rigorous novelty rejection and possible supporting impossibility lemma. Do not select unrestricted MI universality as the main contribution. A substantial continuation would need a sharp small-alphabet or sample-access theorem, or a genuinely stronger structural result beyond translating secret sharing into predictive modules. I have not established such a result here.

# Reassignment: adversarial audit of hard-cardinality information hierarchies

The main theorem was independently checked after the project selected the four-state route. Full proofs, including a matching stochastic extension developed during this audit, are in `research/stochastic_audit.md`. The important corrected scale is rare mass w=exp(-L) and anchor posterior e=exp(-2L). The earlier reverse relation w=e^2 had irreducible label entropy dominating all distortion, so unbounded excess-loss ratios did not imply unbounded total-loss ratios. This audit identified that defect and supplied the corrected scale.

## Closest primary prior and precise novelty boundary

**Assaf Kartowsky and Ido Tal, Greedy-Merge Degrading has Optimal Power-Law, IEEE Transactions on Information Theory 65(2):917–934 (2019), DOI 10.1109/TIT.2018.2879802.** Primary full manuscript: https://webee.technion.ac.il/people/idotal/papers/journal/DegradingUpgrading.pdf . Bibliographic verification: https://cris.technion.ac.il/en/publications/greedy-merge-degrading-has-optimal-power-law/ . The full paper, not merely its abstract, was inspected. Section III-A, Example 1 (PDF page 3) gives a binary-input channel with four equally likely output letters and posteriors 0, 1/3, 2/3, 1. Greedy merging selects the middle pair; its two-output solution loses about 0.16 bits, whereas the two adjacent pairs lose about 0.13 bits. Thus the four-point pattern and failure of binary greedy information clustering are already known. Theorem 1 concerns worst-channel additive information-loss scaling as output budget grows, rather than a simultaneous instancewise ratio against each cardinality optimum. The present additional mathematical content is an unbounded all-hierarchy obstruction with full support, total Bayes risk, minimal source size, and matching deterministic/stochastic asymptotics; neither greedy failure nor nonnested optima is a novelty claim.

**Noam Slonim and Naftali Tishby, Agglomerative Information Bottleneck, Advances in Neural Information Processing Systems 12, 617–623 (1999 conference; volume publication year should follow the proceedings record).** Primary proceedings: https://proceedings.neurips.cc/paper_files/paper/1999/file/be3e9d3f7d70537357c67bb3f4086846-Paper.pdf . Extended manuscript: https://www.cise.ufl.edu/~anand/sp06/ib.pdf . The proceedings fixed-cardinality information objective and weighted Jensen–Shannon merger rule are direct predecessors. Section 3.1 of the EXTENDED manuscript explicitly notes that cardinality optima need not nest; it also discusses a tentative binary-label conjecture. That section is absent from the shorter proceedings paper, so a precise quotation/location must identify the extended version. Kartowsky–Tal provides the cleaner verified binary counterexample above. No novelty is claimed for using conditional entropy, identifying a Bregman distortion, or observing nonnested optima.

**Anna Arutyunova and Heiko Röglin, The Price of Hierarchical Clustering, Algorithmica (2025), DOI 10.1007/s00453-025-01327-7.** Primary full article: https://link.springer.com/article/10.1007/s00453-025-01327-7 ; earlier ESA 2022 paper: https://drops.dagstuhl.de/storage/00lipics/lipics-vol244-esa2022/LIPIcs.ESA.2022.10/LIPIcs.ESA.2022.10.pdf . Definitions 1–2 already formalize simultaneous approximation of all flat cardinality optima and its worst-instance price. Their objectives are metric diameter, radius, and discrete radius, with finite exact constants. Consequently the hierarchy-price formulation is inherited. The information-loss result addresses a different, nonmetric centroid cost; it does not invent the simultaneous hierarchy benchmark.

**Matus Telgarsky and Sanjoy Dasgupta, Agglomerative Bregman Clustering, ICML 2012.** Primary full paper: https://cseweb.ucsd.edu/~dasgupta/papers/relabreg.pdf . Definition 3.2 defines cluster cost, Lemma 3.5 gives the Bregman bias–variance decomposition, and Proposition 3.8 supplies the centroid merger formula. These calculations precede the present work. The inspected paper does not give an all-hierarchy instancewise approximation-ratio obstruction. A textual search and reading of its main results found no equivalent theorem, which is evidence of scope rather than proof of originality.

## Successive refinement results checked for apparent contradictions

**Albert No, Universality of Logarithmic Loss in Successive Refinement, Entropy 21(2):158 (2019), DOI 10.3390/e21020158.** Primary full text: https://pmc.ncbi.nlm.nih.gov/articles/PMC7514640/ . Theorem 2 in Section 3 concerns asymptotic source coding with direct-source logarithmic loss at the weaker decoder and arbitrary distortion at the stronger decoder. Hard two/three-state remote-label prediction is a different feasible set. Its positive refinement theorem therefore does not contradict the obstruction proved here; the manuscript must identify the different resource and target conventions explicitly.

**Hippolyte Charvin, Nicola Catenacci Volpi, Daniel Polani, Exact and Soft Successive Refinement of the Information Bottleneck, Entropy 25(9):1355 (2023), DOI 10.3390/e25091355.** Primary full manuscript: https://uhra.herts.ac.uk/id/eprint/10690/1/entropy-25-01355.pdf ; verified metadata: https://pubmed.ncbi.nlm.nih.gov/37761653/ . Definition 5 studies refinement on the I(X;T)/I(Y;T) tradeoff; Proposition 1 gives a Markov formulation; Proposition 5 concerns a binary source as well as binary relevant variable. This work makes clear that information-bottleneck refinability and its failure are established questions. Our source has four states and our budget is alphabet cardinality, not mutual-information rate. No broad novelty claim for questioning successive refinement is justified.

## Further search scope and limitations

Searches included hierarchical KL/Bregman approximation, entropy hierarchy price, cardinality-constrained logarithmic-loss refinement, and binary channel degradation/quantization. The exact source pattern in Kartowsky–Tal was actively sought and reported to the lead researcher immediately when found. The 2021 recursive binary-channel quantizer paper of Dabirnia, Martinez, and Guillén i Fàbregas (DOI 10.1109/TCOMM.2021.3076174) was located and its repository abstract inspected, but not its complete proofs; no unverified theorem claim is based on it. No exact previous theorem equivalent to the present all-hierarchy and matching stochastic divergence has been found in the primary papers inspected. This is a bounded literature audit, not a proof that none exists.

## Additional mathematical audit

The general-loss endpoint-slope theorem in `manuscript/general_losses.tex` was independently checked. Its adaptive choice of rare mass correctly avoids assuming a uniform Taylor remainder near an endpoint. Differentiability yields a uniform o(w) remainder over the shrinking interval, and convexity gives epsilon times minus phi-prime(epsilon) tending to zero. All six cluster asymptotics and seven two-block/six three-block partition enumeration checks pass. The claim must remain an excess-risk claim for general generators; the separate explicit Shannon scaling is what establishes total logarithmic-risk divergence.
