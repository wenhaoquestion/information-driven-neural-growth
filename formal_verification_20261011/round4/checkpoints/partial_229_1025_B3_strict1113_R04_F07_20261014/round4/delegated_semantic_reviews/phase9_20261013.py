from pathlib import Path
import hashlib,json,datetime,difflib

ROOT=Path('formal_verification_20261011')
FROZEN=ROOT/'audit/frozen_sources'
OUT=ROOT/'round4/delegated_semantic_reviews'
sources=[]

def seg(a,b,kind,title,parents=(),deps=(),hyp='',notes='',duplicate=None):
    d={'lines':[a,b],'classification':kind,'title':title,'parent_claim_ids':list(parents),
       'dependencies':list(deps),'hypotheses':hyp,'scope_notes':notes,
       'standalone_registry_candidate':False}
    if duplicate:d['duplicate_of']=duplicate
    return d

def add(path,segments):
    p=FROZEN/path
    lines=p.read_text().splitlines()
    for k,s in enumerate(segments):s['local_review_id']=f"P9-{len(sources)+1:02d}-{k+1:02d}"
    # Structural integrity of this report only; no mathematics or program tests are executed.
    expected=1
    for s in segments:
        if s['lines'][0]!=expected:raise ValueError((path,expected,s['lines']))
        expected=s['lines'][1]+1
    if expected!=len(lines)+1:raise ValueError((path,expected,len(lines)))
    sources.append({'path':path,'frozen_path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
      'line_count':len(lines),'read_scope':'Every line read independently; contiguous inclusive classifications cover the complete file.',
      'segments':segments})

POLY='F07-all-capacity-bound-lem-poly-h-new'
INV='F07-coordinate-obstructions-the-inverse-logarithm-cannot-be-removed'
FWD='F07-coordinate-obstructions-the-forward-quadratic-loss-cannot-gain-a-logarithm'
SAME='F07-coordinate-obstructions-prop-coordinate-same-source'
SHARP='F07-weighted-four-state-upper-thm-weighted-sharp'
LOW='F07-endpoint-lower-thm-ext-weightdegenerate'
IDENT='F07-phase9-weighted-quartet-lem-identities'
FLAT='F07-phase9-weighted-quartet-lem-flat'
ROUND='F07-unequal-weights-endpoint-lem-ext-rounding'
TRIPLE='F07-weighted-triple-caution-the-two-three-point-inequalities-alone-give-no-bound'
MOM='F07-exact-polynomial-asymmetry-eq-p9-exact-lambda'
ASYM='F07-exact-polynomial-asymmetry-eq-p9-exact-asymmetry'

add('phase9/research_20261007/manuscript/coordinate_obstructions.tex',[
seg(1,8,'definition_and_attribution','Curvature coordinate and coefficient-uniform degree domain',[POLY],['SRC-F07-allcap-model'],
 'Integer r>=1; nonzero polynomial g>=0 on [0,1], degree<=r; phi second derivative g; h is the integral of sqrt(g).',
 'Nonzero nonnegative polynomial has positive integral on every nondegenerate subinterval; h is strictly increasing although g may have isolated zeros. Classical attribution is not newly verified.', 'SRC-F07-allcap-model'),
seg(9,22,'existing_registered_duplicate','Uniform two-orientation comparison',[POLY],hyp='x,y in [0,1], including equality; both orientations; Kr=2log(64r²)+1/4.',notes='Exact theorem occurrence already mapped to Phase8; coefficients and interval positions/lengths cannot enter the constants.',duplicate=POLY),
seg(23,41,'derived_source_duplicate','Rescaled Markov mass and first-moment inequalities',[POLY],['EXT-polynomial-markov'],
 'u<v, L=v-u, mu=integral g>0 and M=max g>0; r>=1; a anywhere in [u,v].',
 'Derivative bound 2r²M/L; one-sided segment length L/(4r²), M/2 lower value; M<=8r²mu/L and integral|t-a|g>=Lmu/(64r²).', 'SRC-F07-allcap-markov'),
seg(42,65,'derived_source_duplicate','Correct reversal for each linear Bregman kernel',[POLY],['SRC-F07-allcap-markov','EXT-fundamental-calculus'],notes='B(v,u) uses v-t; B(u,v) uses t-u. Transform from the zero-kernel endpoint. Lmu/(64r²)<=B<=Lmu and M<=512r⁴B/L².',duplicate='SRC-F07-allcap-oriented-change'),
seg(66,83,'derived_source_duplicate','Endpoint cut and weighted Cauchy-Schwarz',[POLY],['SRC-F07-allcap-oriented-change'],hyp='delta=L/(64r²) strictly between zero and L.',notes='A0²<=B/8; A1²<=B log(64r²); gives A²<=Kr B. Integrability away from zero matters.',duplicate='SRC-F07-allcap-left'),
seg(84,92,'derived_source_duplicate','Forward quadratic-degree comparison',[POLY],['SRC-F07-allcap-markov'],notes='sqrt(g)>=g/sqrt(M) yields A²>=mu²/M>=Lmu/(8r²), hence B<=8r² A².',duplicate='SRC-F07-allcap-right'),
seg(93,103,'derived_source_duplicate','Partition variance transfer by minimizing centers',[POLY],['SRC-F07-allcap-partition'],hyp='Finite positive original cell weights and locations in [0,1].',notes='The image h([0,1]) is an interval containing every transformed weighted mean; never replace it by h(original mean). D lies between Vh/Kr and 8r²Vh.',duplicate='SRC-F07-allcap-partition'),
seg(104,125,'definition_and_quantifier_contract','Separate degree envelopes Lr and Ur',[INV,FWD],hyp='Each supremum uses one common g for its h and phi, all nonzero nonnegative polynomials degree<=r, and all distinct endpoints u,v in [0,1].',notes='Oriented B and nonzero h distances are positive. Sup over degree-at-most-r is not a fixed-generator or fixed-source statement.'),
seg(126,135,'existing_registered_assertion','Logarithmic inverse obstruction',[INV],[POLY],hyp='Every integer m>=2; strictly positive curvature degree exactly 2m-2.',notes='Exact harmonic ratio, asymptotic log m, envelope Theta(log(r+2)), and rejection of a universal inverse constant are all original clauses.'),
seg(136,154,'derived_source_obligation','Geometric-sum polynomial and exact harmonic integrals',[INV],['EXT-harmonic-number-asymptotics'],hyp='m>=2; q=sum j=0..m-1 (1-t)^j with q(0)=m, g=q².',notes='q>=1, A=Hm, Bminus=2Hm-H2m; exact finite-sum integral precedes asymptotics. Degree-at-most interpolation m=floor(r/2)+1 removes even-subsequence restriction for large r. Small r requires only finite adjustments, not this m>=2 construction.'),
seg(155,166,'existing_registered_assertion','Quadratic forward obstruction and positive-curvature variant',[FWD],[POLY],hyp='m>=2; initial nonnegative polynomial degree exactly 4m-4.',notes='Bplus/A²>=m²/32768, Ur=Theta((r+1)²), proposed r²/log(r+2) improvement false, same order for everywhere-positive curvature.'),
seg(167,183,'derived_source_obligation','Chebyshev quotient polynomial and sine bounds',[FWD],['EXT-chebyshev-identity','EXT-geometric-sine-sum'],hyp='F=(1-Tm(1-2t))/(2m²t), continued by F(0)=1; theta=arcsin sqrt(t).',notes='F is polynomial degree m-1. F=(sin(m theta)/(m sin theta))² and 0<=F<=min(1,1/(m²t)); apparent division at t=0 is handled by continuation.'),
seg(184,201,'derived_source_obligation','Endpoint peak integrates to a quadratic ratio',[FWD],hyp='g=F⁴, m>=2.',notes='A<=2/m²-1/m⁴<=2/m²; on [0,1/(16m²)] F>=1/4 and 1-t>=1/2, Bplus>=1/(8192m²). Ratio m²/32768. m=floor(r/4)+1 handles all sufficiently large degree bounds.'),
seg(202,209,'derived_source_obligation','Strict positivity and curvature rescaling',[FWD],hyp='gtilde=F⁴+m^-8; positive multiplicative curvature scaling.',notes='Same degree; Atilde<=3/m² and Bplus>=1/(8192m²), ratio>=m²/73728. Scaling curvature scales B and A² equally, so both witnesses can satisfy g<=1. This is not a fixed positive lower bound on g.'),
seg(210,219,'existing_registered_assertion','Same-generator same-source product obstruction',[SAME],[INV,FWD,FLAT],hyp='m>=2, r=4m-4; strictly positive polynomial; source may depend on m.',notes='Contains BOTH pointwise comparison-constant product and best all-partition comparison condition for one three-state source, plus deterministic and stochastic hierarchy price exactly one.'),
seg(220,227,'derived_source_obligation','Combine separated endpoint obstructions',[SAME],[INV,FWD],hyp='G=m⁴F⁴+q_m(1-t)², m>=2.',notes='Positive on [0,1], exact degree 4m-4; higher-degree leading coefficient positive, including m=2. Each term alone is insufficient for the same-generator assertion.'),
seg(228,242,'derived_source_obligation','Left half gives large forward distortion',[SAME],hyp='Same G; AL=h(1/2)-h(0).',notes='AL<=2+log2<3; B(1/2,0)>=m²/16384 and B/AL²>=m²/147456. Original orientation must not be reversed.'),
seg(243,264,'derived_source_obligation','Right half gives logarithmic inverse distortion',[SAME],['EXT-harmonic-number-asymptotics'],hyp='Same G; AR=h(1)-h(1/2).',notes='AR>=Hm-log2; B(1,1/2)<=2Hm-H2m+2/m⁴<=Hm+2/m⁴, so AR²/B~at least log m. Product of the two actual ratios is Omega(m²logm).'),
seg(265,277,'derived_source_obligation','Rare-weight two-point limits used in one source',[SAME],['EXT-differentiability','EXT-two-point-weighted-variance'],hyp='Three locations 0,1/2,1, weights proportional to 1,eta,eta²; eta>0. For a generic pair, weights a,eta*a with a>0.',notes='D/(a eta)->B(y,x) and Vh/(a eta)->|h(y)-h(x)|² as eta down to zero. Applying the second pair with a=eta is justified by exact cancellation of the overall weight; a fixed-a limit alone would not justify that substitution.'),
seg(278,288,'derived_source_obligation','Derivative and quotient transfer for the two partitions',[SAME],hyp='Differentiability of phi at x and continuous coordinate; distinct chosen endpoints ensure positive limiting denominators.',notes='Differentiate the weighted Jensen gap at eta=0; exact variance formula supplies second limit. Normalize all three weights only after recognizing quotient invariance. PL merges left pair, PR merges right pair.'),
seg(289,295,'derived_source_obligation','Choose degree-dependent positive masses and force C/c',[SAME],hyp='For each m choose eta sufficiently small so both positive ratios exceed half their limits.',notes='Universal partition inequalities cVh<=D<=CVh imply C/c at least their product. No common eta and no degree-uniform minimum source mass are asserted.'),
seg(296,302,'derived_source_obligation','Actual deterministic and stochastic prices equal one',[SAME],[FLAT],hyp='This three-point source has distinct locations, positive masses, strictly convex phi, hence positive OPT2; OPT3=0.',notes='Choose the actual two-cell flat minimizer, add top/singleton levels. Stochastic equality requires flat-denominator equality and deterministic inclusion. This is not a blanket price-one assertion for every degenerate three-state law.'),
seg(303,313,'scope_and_method_consequence','Sharp comparison loss does not imply hierarchy incompatibility',[SAME],notes='Global two-sided partition comparison in this particular h coordinate cannot generally improve O(r²logr); other coordinates or added structure are not excluded. The witness has hierarchy price one, so no growing hierarchy lower bound follows.')])

add('phase9/research_20261007/manuscript/phase9_weighted_quartet.tex',[
seg(1,46,'document_metadata_and_provenance','Preamble and historical internal-review status',notes='Not a mathematical assurance result; no external peer-review or priority claim.'),
seg(47,67,'summary_of_existing_assertions','Abstract combines sharp quartet, coordinate, neural and asymmetry scopes',[SHARP,LOW,SAME,MOM,ASYM],notes='Four states and degree-varying arbitrary positive weights; upper r>=2, asymptotic lower large r. Restricted indicator oracle only; no arbitrary-N degree-order or learning claim.'),
seg(68,92,'summary_and_quantifier_contract','Excess-risk model and weighted degree envelope',[SHARP,LOW],['SRC-F07-curvature-model'],hyp='Strictly proper binary-loss excess Bayes risk; degree r belongs to curvature, not generator; lower bound for all sufficiently large r.',notes='Fixed/equal masses Theta(r/logr) are distinguished from arbitrary masses Theta(r²/log²r). Envelope is a supremum, not the price of each source.'),
seg(93,107,'summary_of_existing_assertions','Selected-triple argument and implicit inequality',[SHARP,TRIPLE],['SRC-F07-weighted9-selected-triple','SRC-F07-weighted9-implicit-proof'],hyp='Actual deterministic R>=128; inherited polynomial degree r>=1.',notes='R²<=16r² exp(20r/sqrt R). Original weights, selected adjacent triple, kernel replacement, and no lower bound on masses/gaps are essential.'),
seg(108,136,'scope_table_of_existing_assertions','Separate source-cardinality and capacity regimes',[SHARP,LOW,POLY],['SRC-F07-weighted9-all-capacity','SRC-F07-allcap-transfer'],notes='Four-state all-capacity equality; arbitrary finite N prescribed two-capacity prior upper 1+128r²; all-capacity prior upper 256r²Kr. General orders remain open here. No promotion of four-state proof to all N or all capacity pairs.'),
seg(137,147,'scope_and_nonimplication','Coordinate obstruction and restricted neural bridge',[SAME,'F07-finite-indicator-bridge-thm-p9-bridge','F07-finite-indicator-bridge-prop-p9-nontransfer'],notes='Unrestricted one ReLU fits one-hot posteriors; oracle bridge requires indicator constraints and exact refitting. No neural-width inference.'),
seg(148,168,'attribution_and_external_dependencies','Classical tools and limited prior-art check',notes='Markov, Chebyshev endpoint needles, quadrature, Bregman/proper-loss tools attributed. This delegated source pass does not revalidate publications or novelty. Approximating moments alone gives no partition incompatibility.'),
seg(169,177,'definition_and_derived_duplicate','Full finite-source domain and polynomial strict convexity',[],['SRC-F07-curvature-model','SRC-F07-degree10-convex-restrict'],hyp='Finite N; p_i>0,sum p=1; locations in [0,1]; differentiable strictly convex phi; polynomial branch C², g nonnegative nonzero.',notes='Nonzero polynomial cannot vanish on an interval, so integrating its nonnegative curvature gives strict convexity despite isolated zeros. Do not silently include endpoint-infinite report derivatives.',duplicate='SRC-F07-degree10-convex-restrict'),
seg(178,194,'definition_and_model_duplicate','Bregman orientation, original-weight Jensen costs and refinement',[],['SRC-F07-curvature-model'],notes='At-most-k nonempty cells; true weighted centroid; original weights never conditionally renormalized. Refinement monotonicity is a mathematical assertion with Jensen dependency.',duplicate='SRC-F07-curvature-model'),
seg(195,213,'existing_registered_assertion','Centroid identity and actual hinge kernel',[IDENT],['F07-curvature-hierarchy-lem-identities','EXT-fundamental-calculus','EXT-jensen-aggregation'],hyp='Nonempty cell, positive mass; report q in [0,1]; C² generator for the curvature integral clauses.',notes='Includes two Bregman orientations AND D(C)=integral K_C*g with K_C>=0; the additional hinge kernel makes this stronger than simply repeating the earlier centroid identity.'),
seg(214,222,'derived_source_obligation','Hinge representation, affine cancellation and kernel positivity',[IDENT],['EXT-fundamental-calculus','EXT-jensen-aggregation'],notes='phi(x)=phi(0)+phiprime(0)x+integral (x-t)+g; sum of weights times hinge minus mass times hinge of mean is nonnegative. Requires actual finite kernel and integral, not a supplied equality.'),
seg(223,242,'definition_and_model_contract','All deterministic pairs and genuine stochastic degradation',[],['SRC-F07-curvature-model'],hyp='Capacities k<ell with positive flat denominators; source finite, generator strictly convex.',notes='At-most output budgets; no contiguity restriction on hierarchy cells. Stochastic chain X->Zell->Zk with no public seed; distortion uses the actual conditional posterior mean.'),
seg(243,247,'existing_registered_semantic_duplicate','Flat deterministic/stochastic optimum equality',[FLAT],['F07-curvature-hierarchy-lem-flat'],notes='All finite output budgets; zero-probability outputs must not introduce an undefined conditional mean. Earlier Phase8 claim has the same mathematical scope; registry currently keeps both IDs.',duplicate='F07-curvature-hierarchy-lem-flat'),
seg(248,260,'derived_source_duplicate','Actual random-table representation and conditional Jensen',[FLAT],['EXT-finite-product-channel-tables','EXT-jensen-aggregation'],notes='Independent table drawn once, revelation used only in proof; deterministic minimizer supplies reverse inequality. Positive rescaling and affine changes later share prior Phase8 scope.',duplicate='SRC-F07-curvature-flat-proof'),
seg(261,262,'include_contract','Two-level rounding included', [ROUND],notes='Included file reviewed separately in this report; do not infer its whole proof from the include line.'),
seg(263,272,'derived_source_duplicate','Zero-optimum convention and four-state all-capacity extension',[],['SRC-F07-weighted-allcap-proof','SRC-F07-weighted9-all-capacity'],hyp='Four-state two/three levels, positive active flat benchmarks as defined above; endpoints governed by cost inequalities.',notes='Top constant output at one and identity at four give exact extension in both models; a zero optimum demands zero hierarchical cost. Not an all-N extension theorem.',duplicate='SRC-F07-weighted9-all-capacity'),
seg(273,281,'definition_and_invariance_duplicate','Envelope quantifiers and affine/scale invariance',[SHARP,LOW],['SRC-F07-curvature-flat-proof'],hyp='Integer r>=0, degree<=r, nonnegative nonzero polynomial g, positive p, positive OPT2/OPT3; positive scaling constant.',notes='Generators, masses and locations may all vary with r. Multiplicative generator scale preserves prices; affine additions preserve every distortion. Domain is not a fixed minimum-mass class.'),
seg(282,287,'include_contract','Upper, counterexample, coordinate, bridge and computation includes',notes='No new mathematical inference in the include directives. Only requested included files are read here; existing reports cover the other canonical files.'),
seg(288,296,'derived_consequence_and_open_boundary','Sharp four-state order excludes quadratic lower growth in this domain',[SHARP,LOW],notes='Since log r diverges, uniform O(r²/log²r) rules out an Omega(r²) envelope here. It does not rule it out for more source states or other capacity pairs; those orders remain unresolved in this source.'),
seg(297,305,'scope_duplicate','Comparison condition is not a hierarchy lower bound',[SAME],notes='Does not prove necessity of the logarithm in the general all-capacity upper bound; source and generator may be fixed only after degree is chosen.'),
seg(306,315,'scope_and_absolute_risk_boundary','Exact restricted oracle and vanishing absolute benchmarks',[],['SRC-F07-indicator-stochastic-boundary','SRC-F07-weighted9-bounded-loss'],notes='Subset indicators, arbitrary splits, exact reports and population oracle are required. No SGD/Adam/sample/generalization/efficiency theorem. Bounded-loss lower witnesses have vanishing flat excess risks, so multiplicative growth is not a nonvanishing absolute penalty.'),
seg(316,328,'provenance_and_access_limitations','Internal reviews and bounded historical literature access',notes='Internal reviews and arithmetic evidence are provenance only. Kroo originals and earlier Lin original-access limitations remain explicitly disclosed.'),
seg(329,333,'include_contract_and_document_end','Endpoint lower and asymmetry appendices',[LOW,MOM,ASYM],notes='Separate source proofs and reviewed mappings remain dependencies; the bibliography include is not proof evidence.')])

add('phase9/research_20261007/manuscript/random_table_rounding.tex',[
seg(1,9,'existing_registered_verbatim_duplicate','Factor-two comparison for two finite capacities',[ROUND],hyp='Any finite source; strictly convex generator; two capacities with positive flat distortions.',notes='Not an all-capacity factor-two result, and not a theorem for arbitrary real ratio arrays without their channel realization.',duplicate=ROUND),
seg(10,18,'derived_source_verbatim_duplicate','Independent encoder/coarsener tables and revealed Jensen cost',[ROUND],['EXT-finite-product-channel-tables','EXT-jensen-aggregation'],notes='The pair of independent tables reproduces the joint chain, not just separate marginals. Conditional pair is nested and respects both output budgets.',duplicate='SRC-F07-weighted-rounding-proof'),
seg(19,27,'derived_source_verbatim_duplicate','Favorable table, sum bound and infimum transfer',[ROUND],['SRC-F07-weighted-rounding-proof'],notes='Nonnegative distortions and positive flat denominators give max<=sum. Some table has sum<=2R from its expected sum; then take inf over all actual stochastic chains. Deterministic inclusion gives the reverse bound; no revealed seed in the predictor.',duplicate='SRC-F07-weighted-rounding-proof')])

add('phase9/research_20261007/manuscript/weighted_triple_caution.tex',[
seg(1,7,'definition_and_scope','Original-weight pair/triple costs and selection warning',[TRIPLE],[SHARP],notes='P_UV and T_UVW retain original weights, not renormalized cell probabilities. The actual four-state upper proof selects between two triples.'),
seg(8,16,'existing_registered_assertion','No degree-only bound from two isolated triple inequalities',[TRIPLE],hyp='Arbitrary positive triple weights; fixed locations; g=1 is already a witness.',notes='R is a free parameter satisfying q<=T/R² and S<=2T/R. It is not asserted to equal a hierarchy price.'),
seg(17,27,'derived_source_obligation','Exact positive-weight quadratic counterexample costs',[TRIPLE],['EXT-weighted-variance-identity'],hyp='phi=x²/2; locations (0,1/2,1); unnormalized weights (1,epsilon²,epsilon), 0<epsilon<=1.',notes='P_AB=epsilon²/[8(1+epsilon²)], q=epsilon²/[8(1+epsilon)], T=[epsilon+(epsilon²+epsilon³)/4]/[2(1+epsilon+epsilon²)]. Common normalization scales every cost and preserves the inequalities.'),
seg(28,35,'derived_source_obligation','Verify the two inequalities for unbounded formal R',[TRIPLE],hyp='Same source; R=epsilon^-1/2.',notes='q<=epsilon²/8, S<=epsilon²/4, T>=epsilon/6; the displayed epsilon-power chain uses epsilon<=1. Retain the constants and both inequalities, not just informal orders.'),
seg(36,38,'derived_source_obligation','Divergence while geometry and degree remain fixed',[TRIPLE],hyp='epsilon tends down to zero through positive values.',notes='R tends to infinity; degree zero and locations fixed. Every individual weight remains positive although no uniform minimum mass remains.'),
seg(39,44,'scope_and_nonimplication','Counterexample does not refute the selected-quartet upper theorem',[TRIPLE,SHARP],['SRC-F07-weighted9-selected-triple'],notes='Only isolated three-point inference fails. Four-state proof uses common denominator Q and selects the triple with u<=v. Never reinterpret this R as a four-state price.')])

add('phase9/research_20261007/research/prior_art/exact_polynomial_asymmetry.tex',[
seg(1,3,'research_metadata','Include-ready note comments',notes='Research copy, not a byte-identical alias of the canonical manuscript version.'),
seg(4,15,'attribution_semantic_duplicate','Classical quadrature scope and explicit arXiv attribution',[],['SRC-F07-exact-moment-scope'],notes='Citation spelling differs from canonical. No new mathematical novelty or hierarchy-price claim. External references were not opened in this source-only review.',duplicate='SRC-F07-exact-moment-scope'),
seg(16,26,'definition_semantic_duplicate','Full nonnegative polynomial cone and Jacobi orientation',[],['SRC-F07-exact-moment-definition'],hyp='Integer r>=0; nonnegative nonzero polynomial on [0,1]; Jacobi alpha,beta>-1 with weight (1-x)^alpha(1+x)^beta.',notes='Not restricted to globally SOS polynomials; integral g positive. Degree-j smallest zero convention matters.',duplicate='SRC-F07-exact-moment-definition'),
seg(27,37,'existing_registered_semantic_duplicate','Exact parity moments and attainment',[MOM],hyp='Every integer m>=0, including empty-product case.',notes='Even: shifted smallest degree-(m+1) Legendre zero. Odd: Jacobi (1,0), not (0,1). Attainment and Theta((r+1)^-2) both retained.',duplicate=MOM),
seg(38,46,'derived_source_semantic_duplicate','Even Gauss-Legendre lower moment bound',[MOM],['EXT-gauss-legendre-quadrature'],notes='Positive m+1-node rule exact through 2m+1 integrates both g and tg. Citation line omitted relative to canonical, mathematics unchanged.',duplicate='SRC-F07-exact-moment-even-lower'),
seg(47,50,'derived_source_semantic_duplicate','Even explicit extremizer',[MOM],['SRC-F07-exact-moment-even-lower'],notes='Product j=2..m+1 (t-tj)², exact degree 2m, nonnegative and nonzero. m=0 empty product one.',duplicate='SRC-F07-exact-moment-even-attainment'),
seg(51,64,'derived_source_semantic_duplicate','Odd Radau rule constructed with positive weights',[MOM],['EXT-jacobi-orthogonality-zeros','EXT-polynomial-interpolation'],notes='Weight 1-t; simple interior zeros plus endpoint 1. Polynomial division proves exactness through 2m+2. Exactness on cardinal L_j² derives every quadrature weight as a strictly positive integral.',duplicate='SRC-F07-exact-moment-odd-rule'),
seg(65,72,'derived_source_semantic_duplicate','Odd lower bound and endpoint extremizer',[MOM],['SRC-F07-exact-moment-odd-rule'],notes='Extremizer (1-t) product j>=2(t-tj)² of degree 2m+1; shifted Jacobi parameters (1,0). Empty product m=0 retained.',duplicate='SRC-F07-exact-moment-odd-attainment'),
seg(73,77,'derived_source_semantic_duplicate','External extreme-zero asymptotics',[MOM],['EXT-jacobi-extreme-zero'],notes='For fixed parameter pairs, smallest zero=-1+Theta((m+1)^-2). This external asymptotic is not proved merely by finite quadrature identities.',duplicate='SRC-F07-exact-moment-order'),
seg(78,90,'existing_registered_semantic_duplicate','Sharp oriented asymmetry and strict-positive supremum',[ASYM],[MOM],hyp='Any u<v; g nonnegative nonzero polynomial of degree<=r on whole interval.',notes='Bound (1-lambda)/lambda attained in nonnegative class, supremum in everywhere-positive class, order Theta((r+1)²). Supremum wording does not assert nonattainment for every r.',duplicate=ASYM),
seg(91,97,'derived_source_semantic_duplicate','Affine rescaling and two actual Bregman moments',[ASYM],['EXT-fundamental-calculus'],notes='mu>0 and a=integral(tg)/mu; B(0,1)=a mu and B(1,0)=(1-a)mu. Common rescaling factors cancel.',duplicate='SRC-F07-exact-asymmetry-integrals'),
seg(98,101,'derived_source_semantic_duplicate','Reflection and attained ratio',[ASYM],[MOM],notes='Reflection gives lambda<=a<=1-lambda. Extremizing curvature remains strictly convex after integration because no nonempty zero interval exists.',duplicate='SRC-F07-exact-asymmetry-attainment'),
seg(102,106,'derived_source_semantic_duplicate','Positive perturbation and order',[ASYM],['SRC-F07-exact-asymmetry-attainment','SRC-F07-exact-moment-order'],notes='Add epsilon>0, then epsilon->0 with fixed degree and positive oriented denominators. No uniform positive curvature floor.',duplicate='SRC-F07-exact-asymmetry-positive'),
seg(107,118,'historical_scope_variant','Moment-tail consequence and outdated main-paper reference',[MOM,ASYM],['SRC-F07-exact-moment-leakage-boundary'],hyp='Normalize integral g=1, 0<d<=1, first moment O(r^-2).',notes='Same tail<=firstmoment/d gives only O(1) when d~r^-2; not enough leakage or partition incompatibility. Unlike canonical lines105-117, this research copy calls O(r²) the bound in the main paper and omits the later sharp four-state kernel result. Preserve as historical context, not a contradictory new sharp-order assertion.',duplicate='SRC-F07-exact-moment-leakage-boundary')])

comparisons=[]
for left,right in [
('phase9/research_20261007/manuscript/coordinate_obstructions.tex','phase8/research_20261007_v2/manuscript/all_capacity_bound.tex'),
('phase9/research_20261007/manuscript/random_table_rounding.tex','phase8/research_20261007_v2/manuscript/unequal_weights_endpoint.tex'),
('phase9/research_20261007/research/prior_art/exact_polynomial_asymmetry.tex','phase9/research_20261007/manuscript/exact_polynomial_asymmetry.tex')]:
    a=(FROZEN/left).read_text().splitlines();b=(FROZEN/right).read_text().splitlines()
    comparisons.append({'reviewed_source':left,'comparison_source':right,
      'comparison_sha256':hashlib.sha256((FROZEN/right).read_bytes()).hexdigest(),
      'exact_matching_blocks_at_least_five_lines':[{'reviewed_lines':[m.a+1,m.a+m.size],
        'comparison_lines':[m.b+1,m.b+m.size]} for m in difflib.SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks() if m.size>=5],
      'whole_file_alias_claimed':False})

data={'schema_version':1,'reviewer':'unified_paper','requested_by':'corpus_registry',
 'updated_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'scope':'Read-only delegated semantic review of exactly five Phase9 canonical/research source files.',
 'control_checked':{'mode':'active','STOP_absent':True,'observed_control_updated_utc':'2026-10-13T07:28:01.401890+00:00'},
 'methods':['Read every line of all five frozen copies.','Compared existing registry and manual semantic entries plus bounded frozen-source passages.','Recorded exact line-match blocks and the research/canonical Jacobi note diff.'],
 'not_performed':['No Lean edits, compiler or mathematical tests.','No experiments or external literature verification.','No canonical registry, global semantic-review or paper changes.'],
 'registry_observed':{'path':'audit/claim_registry.json','records':224,'auxiliary_declarations':993,'scope_complete_claimed':False},
 'sources':sources,'comparisons':comparisons,
 'candidate_standalone_obligations':[],
 'candidate_disposition':'No independent new top-level theorem is proposed from this pass. Newly itemized proof steps stay attached to existing parent propositions; summaries and genuine earlier occurrences are not duplicated. This does not resolve their proof obligations.',
 'consequential_findings':[
  {'kind':'same_source_quantifier','source':sources[0]['path'],'lines':[265,295],'finding':'The pair limit must factor out its original base weight before applying it to the eta,eta² pair; eta may then depend on degree. No fixed mass lower bound is supplied.'},
  {'kind':'orientation_and_price_boundary','source':sources[0]['path'],'lines':[104,125],'finding':'The two oriented endpoint Bregman ratios use the same generator but distinct intervals in the combined construction. Comparison condition Omega(r²logr) coexists with actual hierarchy price one.'},
  {'kind':'stronger_registered_kernel_clause','source':sources[1]['path'],'lines':[195,222],'finding':'Phase9 centroid lemma also asserts the actual nonnegative hinge-kernel integral. Do not close it with only the earlier centroid and oriented-integral identities.'},
  {'kind':'two_capacity_only','source':sources[2]['path'],'lines':[1,27],'finding':'The factor-two random-table result is an exact older passage for two capacities with positive benchmarks. It is not an all-capacity factor-two theorem.'},
  {'kind':'counterexample_scope','source':sources[3]['path'],'lines':[28,44],'finding':'Unbounded R in the constant-curvature triple is a formal parameter, not a four-state hierarchy price. It does not refute the selected-triple theorem.'},
  {'kind':'historical_variant','source':sources[4]['path'],'lines':[107,118],'finding':'Research note has an older main-paper O(r²) scope sentence; canonical manuscript explicitly identifies the general-source Phase8 bound and the later direct four-state argument. Not a whole-file duplicate.'}],
 'acceptance_boundary':'This is source classification only. It asserts neither complete semantic denominator nor any new full formal proof credit.'}
(OUT/'phase9_20261013.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'sources':len(sources),'read_lines':sum(x['line_count'] for x in sources),
 'segments':sum(len(x['segments']) for x in sources),'output':str(OUT/'phase9_20261013.json')},ensure_ascii=False))
