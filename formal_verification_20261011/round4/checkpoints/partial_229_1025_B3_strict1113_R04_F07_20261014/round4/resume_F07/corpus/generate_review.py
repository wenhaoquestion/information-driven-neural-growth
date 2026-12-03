"""Stage a bounded full-source semantic review. Never writes canonical inventories."""
from pathlib import Path
from datetime import datetime, timezone
import json
import hashlib
import difflib
import math
import shutil

OUT = Path(__file__).resolve().parent
FORMAL = OUT.parents[2]
ROOT = FORMAL.parent
CONTROL = ROOT / 'research/continuous_20261012'

def load(p): return json.loads(p.read_text())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(s): return hashlib.sha256(s.encode()).hexdigest()
def save(name, x):
    (OUT/name).write_text(json.dumps(x, ensure_ascii=False, indent=2)+'\n')
def bind(p): return {'path': str(p.relative_to(ROOT)), 'sha256': sha(p), 'bytes': p.stat().st_size}

control=load(CONTROL/'CONTROL.json')
resume=load(CONTROL/'RESUME01.json')
assert control['mode']=='active' and resume['human_text']=='可以继续'
assert not any((CONTROL/n).exists() for n in ['STOP','STOP.json'])
assert load(CONTROL/'PAUSE_AFTER_CURRENT.json')['state']=='superseded_by_explicit_human_RESUME01'
assert next(w for w in control['workers'] if w['role']=='formal')['task_id']=='R04-F07-B3-CORPUS-01'
manual=load(FORMAL/'round4/manual_semantic_reviews.json')
registry=load(FORMAL/'audit/claim_registry.json')
claims={c['id']:c for c in registry['claims']}
known={x['id'] for s in manual['sources'] for x in s['segments'] if x.get('id')}
all_manifest=[]
for p in ['audit/frozen_source_manifest.json','round4/frozen_auxiliary_manifest.json']:
    all_manifest.extend(load(FORMAL/p)['files'])
manifest_by_path={x['original_path']:x for x in all_manifest}
targets={
 'main':'phase3/manuscript/main.tex',
 'findings':'phase3/manuscript/findings.tex',
 'neural':'phase4/new_research/evidence/manuscript/neural_experiments.tex'
}
expected={
 'main':('3c683850c9dac0efed1ead89633d70cd87d4bc60485fa25461c82f24c288f7f8',472),
 'findings':('db66015955ab20494dc1598cbd72b83ddeb00c9ebadcfe20e2ea6b38f2bf8826',227),
 'neural':('75295ab6ec2557445dfc848a3f0ffab82fdc2a49beb522412d69c0713b57d00e',233)
}
source_lines={}
for key,path in targets.items():
    assert path not in {s['path'] for s in manual['sources']}, 'Already manually covered: '+path
    entry=manifest_by_path[path]
    fp=FORMAL/entry['frozen_path']
    assert sha(fp)==entry['sha256']==expected[key][0]
    ls=fp.read_text().splitlines(keepends=True)
    assert len(ls)==expected[key][1]
    source_lines[key]=ls
    dest=OUT/'source_snapshots'/path
    dest.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(fp,dest)
assert sum(len(x) for x in source_lines.values())<=2000

segments={key:[] for key in targets}
prefix={'main':'SRC-F03-F07-main-','findings':'SRC-F03-F07-findings-','neural':'SRC-F04-F07-neural-'}
def sid(key,name): return prefix[key]+name
def e(key,a,b,name,kind,title,assertion='',deps=(),hyp='',notes='',parents=()):
    text=''.join(source_lines[key][a-1:b])
    segments[key].append({
        'id':sid(key,name),'lines':[a,b],'classification':kind,'title':title,
        'hypotheses':hyp,'complete_scoped_assertion':assertion,
        'parent_claim_ids':list(parents),'dependencies':list(deps),
        'original_passage':text,'passage_sha256':digest(text),
        'review_status':'source_context_read_only_no_kernel_credit',
        'formal_status':'not_reviewed_against_lean','scope_notes':notes,
        'dependency_roles':{d:('external_dependency_not_retrieved_or_proved_in_this_pass' if d.startswith('EXT-') else 'mathematical_definition_or_context_dependency_no_proof_transfer') for d in deps}
    })
M=lambda a,b,n,k,t,*args,**kw:e('main',a,b,n,k,t,*args,**kw)
F=lambda a,b,n,k,t,*args,**kw:e('findings',a,b,n,k,t,*args,**kw)
N=lambda a,b,n,k,t,*args,**kw:e('neural',a,b,n,k,t,*args,**kw)
mid=lambda n:sid('main',n)
fid=lambda n:sid('findings',n)
nid=lambda n:sid('neural',n)

# Full main.tex: includes are retained as independent obligations, never expanded by title.
M(1,21,'metadata','document_metadata','Document setup and title',notes='No mathematical assertion; macros fix notation, not model hypotheses.')
M(22,48,'abstract','summary_of_existing_claims','Sequence validity, testing effort and empirical findings summary',
  'Summarizes the gate, existential movement testing bounds and restricted reset-versus-reuse separation, alongside measured neural outcomes.',
  deps=['F03-main-prop-gate','F03-theory-prop-movement','F03-theory-prop-movement-upper','F03-theory-thm-movement-lower','F03-theory-thm-reset-cost','F03-theory-thm-shared-evidence','F03-betting-theory-prop-betting-gate'],
  notes='S/Delta^2 is a worst-case testing order in the stated testing domain, not a lower bound for every prediction pair or actual training history. Betting validity is separate from observed growth.')
M(49,61,'question','scope_and_model_boundary','Stationary repeated opportunities, not nonstationary learning',notes='Externally supplied opportunities; stationary task and continued history; no forced growth or semantic-specialization theorem.')
M(62,73,'earlier-phases','historical_report_and_scope','Earlier finite encoders and one-event evidence',notes='Preserves inherited empirical attribution; encoder states are not equated with neurons and earlier findings do not become universal impossibilities.')
M(74,82,'operational-question','scope_and_existing_consequence','Useful proposals, fitted benefit and adequacy are distinct',
  deps=['F06-information-prop-p7-fitting-gaps','F03-complementarity-complementary-actions-under-a-per-feature-charge','SRC-F03-neutral-action-adequacy'],
  notes='Summary relation only, not a verbatim duplicate of those later/general source assertions. More represented information alone does not prove fitted benefit; rejection has no adequacy conclusion.')
M(83,102,'contributions','scope_and_attribution','Repeated training, sequence evidence and complementarity routes',deps=['F03-main-prop-gate','F03-theory-thm-reset-cost','F03-theory-thm-shared-evidence','F03-complementarity-complementary-actions-under-a-per-feature-charge'],notes='No re-review of the ridge extension or new attribution claim; complementarity remains a separate appendix source.')
M(103,111,'inherited-checks','historical_validation_report','Reported original-code and finite-difference checks',notes='No executable replay or numerical result certification in this source-only pass; no dependence on the singular high-order split construction is asserted.')
M(112,134,'growth-prior-art','bibliographic_scope','Existing growth, SSD and bottleneck methods',deps=['EXT-F07-neural-growth-prior-art'],notes='Historical cited claims not externally rechecked; controlled covariance/SSD mechanisms do not reproduce all original methods.')
M(135,155,'testing-prior-art','bibliographic_scope','Concentration, adaptive evaluation and narrow novelty boundary',deps=['EXT-F07-empirical-bernstein','F03-theory-thm-reset-cost','F03-theory-thm-shared-evidence'],notes='No worldwide priority certification or theorem about general representation repair.')
M(156,158,'theory-include','include_contract','Include full movement and evidence theory',deps=['SRC-F03-scope','SRC-F03-module-model','SRC-F03-fresh-interface'],notes='theory.tex already has its own full manual pass. Signed alternating-module domain, all hypotheses, upper/lower and reuse routes remain inherited; this include creates no new source count.')
M(159,168,'network','definition','Actual trainable tanh-sigmoid Brier network',
  'p_theta(x)=sigmoid(c+sum_j a_j tanh(w_j^T x+b_j)); loss=(y-p_theta(x))^2.',
  hyp='Finite real parameters, x in R^d, binary label y in {0,1}.',notes='This is the Phase3 binary sigmoid/Brier model, not the Round4 multiclass softmax/CE model or Phase6 Gaussian quadratic model.')
M(169,174,'model-bounds','derived_model_obligation','Parameter count and bounded Brier loss',
  'All k(d+2)+1 scalar parameters train; sigmoid probabilities make Brier loss lie in [0,1].',deps=[mid('network'),'EXT-F07-sigmoid-chain-rule'],hyp='d,k nonnegative integer dimensions; binary labels; finite real logits.',notes='The parameter count is allocated scalar coordinates, not nonzero count, memory, or total controller storage. The [0,1] bound supplies the actual gate assumption.')
M(175,178,'observations','definition_and_observation_contract','Centralized fitting history and fresh audit observations',deps=[mid('network')],notes='Controller sees labels and residuals; no teacher probabilities, latent directions or evaluator outputs. These source protocol claims still need code correspondence.')
M(179,181,'zero-output-birth','qualified_model_variant_obligation','Zero-output tanh birth preserves predictions and delays incoming gradient',
  'Appending any finite incoming tanh feature at output weight zero leaves the predictor unchanged; its outgoing weight may move at the first gradient step, while incoming weights can train subsequently.',
  deps=[mid('network'),'EXT-F07-sigmoid-chain-rule'],hyp='Outgoing coefficient zero; new incoming parameters finite; chain rule for the actual Brier model; fresh/reset optimizer state for interpreting a gradient step.',
  notes='Potential outgoing motion is not guaranteed. This is an analogous model specialization to Phase6 zero-output birth, not an exact duplicate. It is different from F09 B1 zero-input birth with generally nonzero outgoing weights. No Adam age0 formula is imported.',parents=['F05-p6-birth-and-direction','F06-information-prop-p7-birth'])
M(182,186,'split-model','operational_model_definition','Symmetric finite-radius split and subsequent untied training',deps=[mid('network')],notes='Duplicate/halve preserves the predictor before perturbation; the source does not assert exact preservation after a nonzero symmetric incoming perturbation. No permanent nested representation is imposed.')
M(187,204,'proposal-score','definition_and_scope','Regularized tangent residual proposal and candidate search',
  'Frozen p,r define z=p(1-p)tanh(w^T x+b) and J=(mean r z)^2/(mean z^2+10^-3); four candidates receive60 ascent updates and only one branch is fitted.',
  deps=[mid('network'),'EXT-F07-sigmoid-chain-rule'],hyp='Nonempty fitting sample; current predictions and residuals fixed while defining the score.',notes='Proxy interpretation only: no exact post-fit risk, mutual-information, scale-invariance or optimization success claim. This is unrelated to the complementarity ridge record; no ridge adjudication is repeated.')
M(205,211,'proposal-controls','empirical_protocol_and_scope','Shuffled, random and covariance controls',deps=[mid('proposal-score')],notes='Shuffled search matches work and initializations; random search costs less. Protocol descriptions are not empirical causal-isolation theorems.')
M(212,215,'covariance-order','derived_source_obligation','Square and absolute covariance have identical maximizers',
  'For a common feasible set, maximizing squared real covariance and its absolute value gives the same argmax set.',deps=['EXT-F07-nonnegative-square-order'],hyp='Common feasible candidate domain and same covariance scalar; existence of a maximizer is not separately guaranteed.',notes='Elementary monotone re-expression only; does not identify this architecture with Cascade-Correlation.')
M(216,226,'ssd-matrix','operational_model_obligation','Brier-specific SSD matrix and finite-radius action',
  'The source defines S_j as the mean of2(p-y)p(1-p)a_j tanh-second-derivative times x x^T, selects the minimum eigen-direction and uses radius0.5 with unperturbed initial biases.',
  deps=[mid('network'),'EXT-F07-neural-growth-prior-art','EXT-F07-sigmoid-chain-rule'],hyp='Frozen fitted parameters/sample; symmetric incoming split with halved outgoing coefficients; inputs x exclude the unperturbed bias coordinate.',notes='The matrix-to-splitting-curvature bridge is a distinct actual-model obligation; neither the sign of this matrix nor a cited SSD principle proves finite-radius, post-training gain. No top-level new theorem recommended from a mechanism definition alone.')
M(227,234,'branch-state','definition_and_commitment_contract','Reset branches and exact hold',
  'Continuation and growth each get100 Adam steps from the incumbent, with reset moments; only selected parameters commit and a hold preserves them exactly.',deps=[mid('network')],notes='Phase3 reset optimizer protocol differs from Phase4 persistent cloned optimizer states. Full code-level commitment correspondence remains open.')
M(235,242,'eb-bound','definition_and_source_obligation','Empirical Bernstein lower bound with range-two constants',
  'For n_A>=2, L(D)=meanD-sqrt(2s_D^2 log(2/alpha_t)/n_A)-14log(2/alpha_t)/(3(n_A-1)), where sample variance uses denominator n_A-1.',
  deps=[mid('model-bounds'),'EXT-F07-empirical-bernstein'],hyp='Each pair fixed before an independent iid audit; D in[-1,1]; alpha_t in(0,1).',notes='Known variance bound from movement theory is not silently substituted for the empirical sample variance. This cited concentration theorem is a dependency, not newly verified here.')
M(243,256,'decision','definition_and_statistical_contract','Three-comparison allocation and growth/continue/hold rule',
  'Eight opportunities allocate alpha_t=.05/(3*8); growth needs both lower gains>tau=.0005, otherwise continuation needs its incumbent lower gain>0, otherwise hold.',deps=[mid('eb-bound'),mid('branch-state')],hyp='Loss old-minus-new sign convention; same incumbent and fitted continuation; three tests may share the current block.',notes='The positive tau is explicit in the surrounding source. Generic risk-monotonicity cannot be exported for negative tau without an added premise.')
M(257,270,'gate-statement','existing_registered_assertion','Complete conditional validity proposition and risk budget',
  'Predictable summable errors over finite/countable opportunities give simultaneous true accepted inequalities, monotone incumbent risk and a bounded sum of accepted growth gains.',
  deps=[mid('model-bounds'),mid('branch-state'),mid('eb-bound'),mid('decision')],hyp='Complete source context: finite/countable opportunities; pre-audit fitting/proposal/audit-size selection; independent iid blocks with n>=2; losses[0,1]; predictable nonnegative comparison errors sum<=delta; fixed source tau=.0005.',notes='Exact registered theorem text. Both incumbent and continuation comparisons and exact holds are required. No power or architectural adequacy consequence.',parents=['F03-main-prop-gate'])
M(271,278,'eb-rescaling','derived_source_obligation','Conditional freezing and empirical Bernstein rescaling',
  'Conditioning on complete pre-audit history makes pairs fixed; applying the cited unit-range theorem to(1-D)/2 gives P(L(D)>E[D]|history)<=alpha_t.',deps=[mid('eb-bound'),'EXT-F07-empirical-bernstein'],hyp='Independent iid current block; sample variance defined for n>=2.',notes='Variance scales by1/4 and mean by1/2; this route yields the displayed square-root and14/3 constants. An arbitrary asserted lower-confidence oracle would omit this explicit source dependency.',parents=['F03-main-prop-gate'])
M(279,282,'conditional-union','derived_source_obligation','Shared-block and countable-history union',
  'Integrate conditional errors and sum predictable budgets; increasing finite unions cover countably many opportunities.',deps=[mid('eb-rescaling'),'EXT-conditional-union'],hyp='Almost-sure total allocated error<=delta; no independence among comparisons required.',parents=['F03-main-prop-gate'])
M(283,286,'risk-budget','derived_source_obligation','Accepted-risk inequalities telescope',
  'On simultaneous coverage, decision inequalities give positive continuation decreases, growth decreases>tau, exact hold equality; nonnegative risk bounds the sum of growth decrements by initial risk.',deps=[mid('decision'),mid('conditional-union')],hyp='The source positive tau, population risks>=0, exact commits and holds.',notes='Countable sum means supremum of finite partial sums. This is a consequence under the actual source margin, not a claim about arbitrary signed margins.',parents=['F03-main-prop-gate'])
M(287,296,'gate-scope','scope_and_model_boundary','Trajectory guarantee and paired-only lower-bound exclusion',deps=['F03-main-prop-gate','F03-theory-thm-reset-cost'],notes='One specified trajectory only; not all seeds/methods, trial fits, ungated warmup/tails or independent fixed-width learners. Historical supervised labels violate the lower-bound interface.')
M(297,317,'tasks-training','empirical_protocol_and_model','Four synthetic tasks, ordinary initialization and fitting schedule',deps=[mid('network')],notes='Binary posterior .05+.9sigmoid(g), Gaussian six-dimensional inputs, explicit tasks, initialization and rates; these define the experiment, not a universal theorem or a source-code reproduction.')
M(318,328,'fresh-data','empirical_protocol_and_statistical_contract','Frozen confirmation and disjoint current audits',deps=['F03-main-prop-gate'],notes='Separate exploration seeds,16 new seeds, two budgets with independently drawn rather than nested audits, no return to fitting. Earlier outcomes enter subsequent history; freshness is conditional.')
M(329,335,'mean-ablation','empirical_protocol_and_scope','Empirical mean gate is heuristic',deps=[mid('decision')],notes='Replacing lower bounds with means has no sequence-validity certificate; retained unfavorable results are a reported protocol property.')
M(336,340,'conditional-noise','derived_model_obligation_and_evaluation_protocol','Conditional Bernoulli Brier decomposition',
  'Conditional expected squared loss equals(p-eta)^2+eta(1-eta); averaging on independent inputs integrates labels exactly but remains Monte Carlo in X.',deps=['F03-theory-prop-movement','EXT-conditional-expectation-projection'],hyp='Y|X is Bernoulli eta(X); frozen predictor p(X); independent evaluation inputs.',notes='No access to eta is granted to the learner. The identity does not make finite-input evaluation exact population risk.')
M(341,344,'intervals','empirical_reporting_scope','Independent-run descriptive intervals',notes='16 seeds are replication units; Student-t intervals are descriptive, unadjusted for multiplicity; inclusion of zero is not equivalence.')
M(345,355,'work-proxy','operational_assertion_pending_algorithm_correspondence','Parameter-example and SSD arithmetic proxies',
  'At d=6 retained size is8k+1; fitting proxy=steps*examples*parameters; candidate work=4*60*7*n_F; dense SSD outer products/eigendecompositions use O(n_F*k*d^2+k*d^3).',deps=[mid('model-bounds'),mid('proposal-score'),mid('ssd-matrix'),'EXT-F07-dense-matrix-work'],hyp='Four60-step incoming candidates with d+1=7 coordinates; every attempted branch charged.',notes='Declaration of distinct proxies, not measured FLOPs, actual runtime, peak memory or the later Round4 cost contract. Stage as an operational obligation pending algorithm correspondence; do not collapse into F10 source formulas from a different implementation.')
M(356,363,'runtime-limit','empirical_resource_scope','Prediction work, instrumentation and memory exclusions',deps=[mid('work-proxy')],notes='Recorded times include diagnostic forwards but exclude final evaluation/fixed controls; concurrent local processes and kernels preclude matched-hardware claims; no peak-memory measurement.')
M(364,376,'capacity-controls','empirical_protocol_and_scope','Matched final width and ungated tails',deps=['F03-main-prop-gate'],notes='Retrospective final width is diagnostic information; discarded trial updates are not embodied in holds;600-step tails are outside protected checkpoints.')
M(377,389,'pool-control','empirical_protocol_and_resource_scope','Full label pool offline comparator',
  'Total observed labels are2048+8*4096=34816 and2048+8*16384=133120; offline fixed learners receive full pools at outset.',deps=[mid('fresh-data'),mid('work-proxy')],notes='Different minibatch/optimizer schedule, offline future-label access and matched proxy do not isolate labels alone or establish online dominance.')
M(390,392,'findings-include','include_contract','Include measured outcomes',deps=[fid('counts')],notes='findings.tex is fully reviewed in this batch; nested result/paired tables and images are separate artifacts not read here.')
M(393,396,'betting-includes','include_contract','Include existing betting proof and follow-up findings',deps=['F03-betting-theory-prop-betting-gate','SRC-F03-betting-definition','SRC-F03-betting-restart-scope'],notes='Both included files already have their own manual reviews; no new proof or empirical credit from include statements.')
M(397,407,'interpretation','empirical_scope_and_nonclaim','Measured repeated adaptation and unlearned design choices',notes='No generally superior growth principle, learned schedule/action family or risk threshold follows.')
M(408,418,'theory-summary','summary_of_existing_claims','Movement, serial cost and escaped interface',deps=['F03-theory-prop-movement','F03-theory-thm-reset-cost','F03-theory-thm-shared-evidence','SRC-F03-input-screening-label-cost'],notes='Targeted labeling changes the charged resource/interface; shared precommitted tests do not license arbitrary adaptive holdout reuse. The actual fitting history is outside paired-only assumptions.')
M(419,427,'conservative-bound','scope_and_existing_consequence','A sufficient gate can be conservative',deps=[mid('eb-bound'),'F03-theory-thm-movement-lower'],notes='Empirical rejection of evaluator-positive candidates is not an achieved minimax lower bound. The range term and movement-dependent worst-case order are separate.')
M(428,436,'complementarity','summary_of_existing_claims','Useful joint changes versus rejected singleton actions',deps=['F03-complementarity-complementary-actions-under-a-per-feature-charge'],notes='References already reviewed appendix; full observations and convex fitting are different from trained tanh network optimization. Ridge variant remains coordinator-owned and is not adjudicated here.')
M(437,445,'open-science','scope_and_nonclaim','Unresolved nonlinear learning and efficiency questions',notes='No guarantee for semantic units, online MI estimation, all-architecture stopping, module discovery or real-world deep learning.')
M(446,458,'reproducibility','historical_validation_report','Saved results, regeneration and code-audit reports',notes='Claims about saved data, manifests and script correctness are retained as reported implementation evidence; no replay/training in this pass.')
M(459,466,'provenance','provenance_and_access_limitations','Evidence ledger and resource provenance',notes='Source ledger/references/status are separate documents; this pass does not certify all their contents.')
M(467,472,'appendix-include','include_contract','Complementarity appendix and bibliography',deps=['F03-complementarity-complementary-actions-under-a-per-feature-charge'],notes='Complementarity full pass exists; no ridge repeat, no inferred completion of bibliography or appendix from this include.')

# Full findings.tex: distinguish arithmetic and theory references from observations.
F(1,8,'counts','empirical_or_computational_report','192 configurations,832 trajectories and6656 opportunities',notes='832*8=6656 is arithmetic; completed-history reconstruction and risk consistency remain historical validation reports, not reproduced evidence.')
F(9,19,'table','include_contract_and_empirical_caption','Main result table and 16-seed interpretation',notes='results_table is an included separate artifact; this source pass preserves but does not read/recalculate its cells.')
F(20,30,'learning-figure','empirical_caption_and_scope','Retained-risk and width trajectories',deps=[mid('conditional-noise'),'F03-main-prop-gate'],notes='Pointwise95% intervals, input Monte Carlo and trial costs remain explicit; hold equality follows exact predictor retention, not figure appearance.')
F(31,43,'growth-outcomes','empirical_report_with_model_reference','Repeated growth, retained warmup and null Bayes floor',deps=[mid('network'),mid('conditional-noise'),mid('branch-state')],notes='Counts, widths and risks are observed reports. At null eta=.5, Bayes Brier risk=.25 follows the conditional decomposition; holding cannot repair ungated warmup error. No claim about unseen population monotonicity from estimated risk.')
F(44,51,'budget-outcome','empirical_protocol_comparison','Audit budget changes evidence and induced histories',notes='Same fitting data/proposal rule but different audit draws and subsequent histories; fourfold label cost is charged. No pure variance reduction or free training-efficiency conclusion.')
F(52,61,'decision-figure','empirical_caption_and_scope','Prespecified seeds and data-dependent commitments',notes='External eight-opportunity schedule is not learned; action count and final width can depend on data.')
F(62,78,'proposal-attribution','empirical_report_and_scope','Residual, shuffled, random, covariance and SSD contrasts',notes='Descriptive paired intervals do not establish universal superiority, covariance equivalence or causal information advantage; SSD has a restricted action family.')
F(79,91,'paired-table','include_contract_and_empirical_caption','Paired comparisons and protocol differences',notes='paired_table is a separate source artifact not expanded in this batch; tails, retrospective width and offline full-pool controls remain distinct.')
F(92,100,'attribution-figure','empirical_caption_and_scope','Unadjusted intervals and ungated tails',deps=['F03-main-prop-gate'],notes='No monotonicity guarantee for tail training.')
F(101,114,'capacity-optimization','empirical_report_and_scope','Matched final capacity and optimization weaken attribution',notes='Reported means and intervals only; finite-sample no resolved advantage is not a theorem of equality. Ungated tails and deployed checkpoints differ.')
F(115,126,'full-pool','empirical_report_and_resource_scope','Offline width-ten full-label control',notes='Alternative end-of-lifetime resource allocation changes labels/schedule; lower mean risk has larger inference width, so no joint capacity dominance or online theorem.')
F(127,140,'posthoc-pool','empirical_report_and_scope','Post-hoc retrospective same-width full-pool diagnostic',notes='Not preregistered; retrospective final width and offline label timing remain even after matching deployed width. All numerical intervals remain observations.')
F(141,151,'resource-figure','empirical_caption_and_resource_scope','Proxy work omits other real costs',deps=[mid('work-proxy')],notes='No matched-FLOP comparison: audit forwards, matrix work, optimizer constants and memory are excluded from this axis.')
F(152,159,'rejection-counts','empirical_diagnostic_and_scope','Evaluator-positive proposal counts',notes='253/237 and168/90 refer to different induced histories; input Monte Carlo criteria do not establish exact population-positive pools.')
F(160,168,'linear-floor','derived_bound_and_empirical_diagnostic','Empirical Bernstein linear floor and rejection interpretation',
  'For alpha=.05/(3*8),2/alpha=960; the nonnegative radius is at least14log(960)/(3(n_A-1)), about.007825 at4096 and.001956 at16384.',deps=[mid('eb-bound'),mid('decision')],hyp='n_A>1 and nonnegative sample variance; growth additionally requires tau=.0005.',notes='The numerical floor can explain conservatism of this sufficient bound;124/116 counts are empirical and do not validate a minimax lower bound.')
F(169,177,'movement-diagnostic','empirical_report_with_qualified_theory_reference','Observed movement ratios and Bayes-refit identity',deps=['F03-theory-prop-movement','SRC-F03-nested-projection-orthogonality'],notes='Delta=S requires exact conditional Bayes predictions under nested sigma fields; no transplant to arbitrary finitely trained neural candidates. Observed ratios and evaluator gains remain estimates.')
F(178,190,'evidence-figure','empirical_caption_and_scope','Movement, radius and heuristic risk plot',deps=[fid('movement-diagnostic'),mid('mean-ablation')],notes='Dashed Bayes identity is a reference, not a fitted-neural law; audit labels and evaluator input Monte Carlo are separate.')
F(191,198,'heuristic-outcomes','empirical_report_and_scope','Mean-gate changes and observed risk increases',deps=[mid('mean-ablation'),'F03-main-prop-gate'],notes='No observed finite-bound evaluator increase is neither proof of population coverage nor exact coverage testing; heuristic outcomes remain uncertified.')
F(199,209,'module-protocol','empirical_protocol_and_theorem_interface','Supplied-module Monte Carlo model',deps=['F03-theory-thm-reset-cost','F03-theory-thm-shared-evidence','SRC-F03-module-model','SRC-F03-fresh-interface'],notes='Given knots/amplitudes, no hidden training; signed canonical module model inherited. Negative-binomial, multinomial and binomial sufficient-statistic simulations represent ordinary iid sampling, a distributional code-correspondence obligation not executed here.')
F(210,218,'module-results','empirical_or_computational_report','Finite module costs, correctness counts and identity checks',deps=['F03-theory-thm-reset-cost','F03-theory-thm-shared-evidence'],notes='K16 andK2 outcomes show finite constants, not asymptotic proof. Zero observed errors do not imply zero error probability;5.6e-17 numerical checks are not exact real-arithmetic certification.')
F(219,227,'module-figure','empirical_caption_and_theorem_scope','Precommitted sharing versus withheld off-action observations',deps=['F03-theory-thm-reset-cost','F03-theory-thm-shared-evidence'],notes='Observed means differ from theoretical expectations/lower bounds; valid shared testing depends on precommitment, not arbitrary reuse.')

# Full neural_experiments.tex: exactly the later fixed-block/persistent-state protocol.
N(1,6,'metadata','document_metadata','Self-contained experimental section setup',notes='Macros and section label only.')
N(7,13,'question','scope_and_model_boundary','Release completed audits for fitting without transferring certificates',deps=['F04-main-standard-conditional-validity-corollary'],notes='No new testing theorem, changed-pair certificate transfer or assumed residual-proposal success.')
N(14,25,'betting-definition','definition_and_context_specialization','Fixed-history fresh-block five-product betting statistic',
  'Full H includes past fitting/audit data, decisions, parameters,optimizer state and proposal randomness; current pair/margin fixed; E_n is the five-product mean with tau in{0,.0005}.',
  deps=['SRC-F03-betting-definition','SRC-F03-betting-grid-and-mixture'],hyp='Independent iid current block; D in[-1,1].',notes='Same mathematical statistic as Phase3 but different horizon and data-release protocol. At these two margins the five set entries are distinct; not the unsupported generic tau=1 set interpretation.')
N(26,30,'betting-accept','definition_and_bibliographic_scope','Threshold acceptance and established attribution',deps=[nid('betting-definition'),'EXT-F03-bounded-mean-betting'],hyp='Positive comparison alpha; null conditional meanD<=tau.',notes='Cited Section4/AppendixA.3 provenance is a source report; no external paper retrieval or novelty adjudication.')
N(31,36,'betting-proof','derived_source_obligation_and_scope','Nonnegative null product expectation and restart',
  'Each factor nonnegative, each product has conditional null expectation<=1; fixed average plus Markov gives the required conditional error bound. New pair restarts; current use has fixed blocks.',
  deps=[nid('betting-definition'),'SRC-F03-betting-supermartingale','SRC-F03-betting-stopped-bound','F04-main-standard-conditional-validity-corollary'],hyp='Conditional iid null; fractions in[0,1/(1+tau)]; bounded fixed-block factors.',notes='The wording refers to product expectation, not a claim that every factor is<=1. This implementation does not claim uncorrected within-block repeated looks or carrying old products after changing pairs.')
N(37,45,'execution','empirical_protocol_and_historical_validation','Frozen twelve-seed seven-arm experiment and earlier replay',notes='48 configurations*7=336 trajectories;336*24=8064events. Freeze time,330.7seconds and earlier replay are preserved historical reports, not new execution.')
N(46,57,'tasks','empirical_protocol_and_model','Gaussian synthetic tasks including radial boundary',notes='Radial task is not a supplied-module theorem instance; nuisance coordinates and posterior floor remain experimental definitions.')
N(58,65,'network-data','definition_and_evaluation_protocol','Actual sigmoid/Brier model and 24 fresh label blocks',
  'Same finite tanh-sigmoid predictor;2048+24*4096=100352 unique observed labels; conditional Bernoulli noise integrated over32768 input draws.',deps=[mid('network'),mid('model-bounds'),mid('conditional-noise')],notes='Evaluation is called after the entire action sequence and remains Monte Carlo in X; no teacher probabilities enter learning.')
N(66,73,'proposal-birth','qualified_model_variant_obligation','Residual/random proposals and zero-output preservation',
  'Four candidates receive40 minibatch ascent updates using at most4096 historical fitting points; selected new unit has outgoing coefficient zero and preserves the predictor before branch fitting.',deps=[mid('proposal-score'),mid('zero-output-birth')],notes='Score/model is analogous to Phase3 but search steps and historical pool differ. Exact algebraic preservation is not code-level proof and does not make finite fitting a nested-Bayes refit.')
N(74,78,'decision','definition_and_commitment_contract','Growth, positive continuation and exact hold',deps=[nid('betting-proof'),'F04-main-standard-conditional-validity-corollary'],notes='Requires certified gains over both incumbent and continuation>.0005, otherwise positive continuation or exact incumbent hold; no hidden installed refit.')
N(79,87,'allocation','derived_protocol_specialization','Twenty-four-event and one-comparison fixed-control allocations',
  'Adaptive comparisons get.05/(3*24); fixed-gate comparisons get.05/24; both sum to.05 for one trajectory. Fixed maximum width26=2+24.',deps=['F03-betting-theory-prop-betting-gate','F04-main-standard-conditional-validity-corollary','EXT-conditional-union',nid('decision')],hyp='Fresh current blocks; frozen pairs; every changed pair restarts; exactly the stated finite horizon.',notes='A specialization of conditional testing and budget union, not an exact copy of the eight-opportunity theorem or a guarantee across methods/seeds. Ungated fixed controls are outside checkpoint monotonicity.')
N(88,95,'optimizer-state','empirical_protocol_and_model_boundary','Persistent cloned Adam, global step and zero newborn moments',
  'All arms use persistent Adam; branches clone incumbent state; selected branch commits; newborn moments are zero while existing step counter is retained.',deps=[nid('decision'),mid('branch-state')],notes='Do not rewrite this source to coordinate-local ages. It differs from Phase3 full-batch/reset training and Round4 fresh local-age B1; zero moments with retained global counter do not imply fresh age0 bias corrections. Random saved search work goes to fitting.')
N(96,101,'proxy-budget','operational_assertion_pending_algorithm_correspondence','198-million-update horizon and separate32-million tail',
  'Warmup6million plus24events*8million=198million parameter-example updates; ungated tail32million.',deps=[nid('optimizer-state'),mid('work-proxy')],notes='Small integer remainders are recorded; this proxy does not equate FLOPs, optimizer steps, memory or elapsed time. Release comparison is within the new persistent-minibatch protocol.')
N(102,107,'intervals','empirical_reporting_scope','Twelve-seed paired intervals',notes='Descriptive95% Student-t intervals, no multiplicity adjustment; events/proposals are not independent replications.')
N(108,126,'release-table','empirical_or_computational_report','Reported paired release and proposal contrasts',notes='Cells and intervals are preserved raw source observations; no recalculation or new inference. Four release-by-proposal interaction intervals contain zero, not equivalence.')
N(127,135,'release-results','empirical_report_and_scope','Release benefits without necessarily greater width',notes='Measured risk means and width comparisons; no universal release-gain theorem or resolved residual-versus-random advantage.')
N(136,146,'fixed-controls','empirical_report_and_scope','Online and gated fixed26 controls',notes='Different width and resource allocation; ungating alone does not explain all observed fixed-model performance. No all-resource dominance claim.')
N(147,155,'tail-results','empirical_report_and_scope','Ungated post-training results',deps=['F04-main-standard-conditional-validity-corollary'],notes='Task-specific favorable/adverse tail contrasts retained; tails are outside the commitment guarantee.')
N(156,165,'trajectory-figure','empirical_caption_and_scope','Twenty-four-event mean trajectories',notes='Bands are one standard error here, not95% intervals; proxy budgets and arrival timing shared, no equality of actual accesses or FLOPs.')
N(166,175,'access-ledger','empirical_resource_report_with_arithmetic','Available versus actually fitted labels',
  'Before the final decision only2048+23*4096=96256 labels are available for fitting; final audit is released afterward.',deps=['F04-main-standard-conditional-validity-corollary',nid('network-data')],notes='Distinct fitted label ranges and repeated fit accesses remain measured reports. Pool availability does not equal actual usage; withheld arms keep2048labels.')
N(176,181,'factor-ledger','operational_assertion_and_empirical_report','Candidate, rejected-fit, prediction and betting-factor counts',
  'Adaptive factor count=24*3*5*4096=1474560; fixed gated count=24*5*4096=491520.',deps=['SRC-F03-betting-factor-cost',nid('allocation'),nid('network-data')],notes='The other million-update and prediction totals are empirical ledger reports; factor counts alone do not measure all gate runtime, stable-log arithmetic or memory.')
N(182,185,'capacity-scope','scope_and_nonclaim','Lower inference width prevents blanket dominance',notes='Fixed26 lower measured risk and adaptive lower capacity are different resource outcomes.')
N(186,197,'reconstruction','historical_validation_report','Saved-event replay, hashes, perturbations and observed risk',notes='Numerical tolerances/log-e discrepancies and current/future-label checks are reported implementation evidence, not rerun. No observed evaluator risk increase is not the conditional proof.')
N(198,205,'paired-figure','empirical_caption_and_scope','Prespecified paired contrasts',notes='Descriptive95% intervals over independent seeds, scale10^-3, no multiplicity correction.')
N(206,214,'capacity-figure','empirical_caption_and_scope','Retained versus ungated-tail risk and capacity',notes='Final committed means and post-training crosses remain separate; no protected tail updates.')
N(215,225,'scientific-scope','scope_and_nonclaim','Scientific limits of the release diagnostic',notes='No new information score, retained certificate, optimized allocation or deep-learning advantage. Synthetic tasks,finite horizon,constant rates and proxy matching are explicit limits.')
N(226,233,'complete-table','include_contract_and_empirical_caption','Separate seven-arm generated outcome table',notes='neural_table.tex is an external include not expanded here; tail outcomes remain outside checkpoint guarantee.')

external=[
 {'id':'EXT-F07-empirical-bernstein','source_citation':'Maurer and Pontil, theorem4, maurer2009 in frozen source','scope':'Unit-range empirical Bernstein one-sided deviation with sample variance denominator n-1, n>=2 and confidence alpha; rescale(1-D)/2 to range-two loss differences. Cited theorem not externally retrieved or formalized in this source pass.'},
 {'id':'EXT-F07-sigmoid-chain-rule','scope':'For finite real logits, sigmoid lies in(0,1), derivative sigma*(1-sigma); tanh/logit chain rule yields the probability tangent and zero-output incoming-gradient factor. No code correspondence or optimizer-state inference supplied.'},
 {'id':'EXT-F07-nonnegative-square-order','scope':'Squaring is strictly increasing on nonnegative reals, so squared and absolute values of the same real objective have the same maximizer set on a common domain.'},
 {'id':'EXT-F07-neural-growth-prior-art','scope':'Frozen-source attributions to Cascade-Correlation, AdaNet, SSD and Growing Tiny Networks. Sources not retrieved; specific Brier matrix-to-curvature correspondence remains an actual-model obligation.'},
 {'id':'EXT-F07-dense-matrix-work','scope':'Declared dense outer-product formation O(n*k*d^2) and full eigendecomposition O(k*d^3) arithmetic model. No wall-time, sparse, accelerator, total-controller or memory equivalence.'}
]

sources=[]
new_ids=set()
for key,path in targets.items():
    coverage=[]
    for s in segments[key]:
        a,b=s['lines'];coverage.extend(range(a,b+1))
        assert s['id'] not in known|set(claims)|new_ids
        new_ids.add(s['id'])
        assert s['original_passage']==''.join(source_lines[key][a-1:b])
    assert coverage==list(range(1,len(source_lines[key])+1)),path
    sources.append({'path':path,'sha256':expected[key][0],'line_count':len(source_lines[key]),
       'frozen_path':manifest_by_path[path]['frozen_path'],
       'read_scope':'Every raw line in the exact frozen source, including preamble, full model/context, numbered and unnumbered assertions, all local proof lines, includes, captions, empirical qualifiers and limitations. Includes retain their own obligations; no code, experiment or kernel proof credit.',
       'segments':segments[key]})

allowed=known|set(claims)|set(manual['external_dependency_nodes'])|new_ids|{x['id'] for x in external}
unresolved={d for source in sources for s in source['segments'] for d in s['dependencies']+s['parent_claim_ids'] if d not in allowed}
assert not unresolved,sorted(unresolved)

def excerpt(path,a,b):
    row=manifest_by_path[path];fp=FORMAL/row['frozen_path'];assert sha(fp)==row['sha256']
    text=''.join(fp.read_text().splitlines(keepends=True)[a-1:b])
    return {'path':path,'source_sha256':row['sha256'],'lines':[a,b],'passage':text,'passage_sha256':digest(text)}

comparisons=[]
other='phase4/publication/evidence/manuscript/main.tex'
a=source_lines['main'];b=(FORMAL/manifest_by_path[other]['frozen_path']).read_text().splitlines(keepends=True)
blocks=[]
for m in difflib.SequenceMatcher(a=a,b=b,autojunk=False).get_matching_blocks():
    if m.size>=5:
        assert a[m.a:m.a+m.size]==b[m.b:m.b+m.size]
        blocks.append({'reviewed_lines':[m.a+1,m.a+m.size],'comparison_lines':[m.b+1,m.b+m.size],
                       'passage_sha256':digest(''.join(a[m.a:m.a+m.size]))})
comparisons.append({'reviewed_source':targets['main'],'reviewed_sha256':expected['main'][0],
 'comparison_source':other,'comparison_sha256':manifest_by_path[other]['sha256'],
 'exact_matching_blocks_at_least_five_lines':blocks,
 'finding':'Lines156-385 exactly match publication lines118-347, including full local actual model, gate decision, theorem and proof. Whole files are not identical. No whole-file semantic completion is transferred to the publication source; all its other routes require their own read.'})
gate=''.join(a[256:270]).rstrip('\n')
assert gate==claims['F03-main-prop-gate']['original_statement']
comparison_evidence=[{
 'id':'CMP-F07-gate-exact','reviewed':excerpt(targets['main'],257,270),
 'registered_claim_id':'F03-main-prop-gate','registered_statement_sha256':claims['F03-main-prop-gate']['statement_sha256'],
 'exact_registered_statement_after_terminal_newline_removal':True,
 'context':excerpt(targets['main'],235,256),
 'finding':'Exact theorem duplicate with explicit local positive tau=.0005, n>=2, error allocation, loss sign and decision rule retained. Context does not license unrestricted signed tau.'
},{
 'id':'CMP-F07-zero-output-model','reviewed':excerpt(targets['main'],162,185),
 'comparison':excerpt('phase6/manuscript/theory.tex',81,91),
 'relation':'qualified_analogous_model_variant_not_exact_duplicate',
 'finding':'Both append output coefficient zero, but Phase3 composes tanh with sigmoid and Brier loss; Phase6 is Gaussian quadratic output. Shared algebraic intuition does not transfer the full Phase6 risk/direction theorem. Round4 B1 zero-input,nonzero-output,softmax-CE birth is yet another model.'
},{
 'id':'CMP-F07-betting-horizon','reviewed':excerpt(targets['neural'],14,35),
 'comparison':excerpt('phase3/manuscript/betting_theory.tex',11,64),
 'relation':'same_statistic_and_proof_route_with_new_protocol_instantiation_not_verbatim',
 'horizon_context':excerpt(targets['neural'],79,100),
 'release_parent':excerpt('phase4/new_research/evidence/manuscript/main.tex',69,98),
 'finding':'Fixed five-product statistic/implemented margins and null product proof agree. Phase3 has8opportunities, Phase4 has24 and post-decision label release, persistent state and fixed blocks. Conditional union and the separate release corollary supply the proper route; no changed-pair evidence reuse.'
},{
 'id':'CMP-F07-optimizer-state','reviewed':excerpt(targets['neural'],88,100),
 'comparison':excerpt(targets['main'],227,234),
 'relation':'distinct_optimizer_and_fitting_protocol',
 'finding':'Phase3 resets both branch moments. Phase4 clones persistent incumbent state and preserves existing step counter while newborn moments arezero. This is not newborn coordinate-local-age0 Adam; do not import B1 update ratios.'
},{
 'id':'CMP-F07-bayes-reference','reviewed':excerpt(targets['findings'],170,187),
 'comparison':excerpt('phase3/manuscript/theory.tex',30,61),
 'relation':'qualified_reference_to_existing_theorem_not_neural_identity',
 'finding':'The dashed Delta=S line requires nested sigma-fields and exact Bayes conditional expectations. Finitely fitted neural proposals are not asserted to satisfy it.'
}]
for c in comparison_evidence:
    if 'comparison' in c:
        c['passages_byte_equal']=c['reviewed']['passage']==c['comparison']['passage']
        c['passages_whitespace_normalized_equal']=''.join(c['reviewed']['passage'].split())==''.join(c['comparison']['passage'].split())

qualified=[
 {'id':'VAR-F07-sigmoid-zero-output-birth','source_segments':[mid('zero-output-birth'),nid('proposal-birth')],
  'related_claims':['F05-p6-birth-and-direction','F06-information-prop-p7-birth'],
  'disposition':'Retain a concrete tanh-sigmoid/Brier model obligation and its initial-gradient scope under the existing birth theme; do not classify as an exact duplicate or infer the full quadratic theorem. No immediate top-level record addition recommended.',
  'preserved_differences':['tanh hidden and sigmoid scalar probability','Brier risk','zero outgoing coefficient at birth','fresh/reset versus persistent/global-counter optimizer semantics kept separate','finite split perturbation not asserted function-preserving']},
 {'id':'VAR-F07-24event-betting-release','source_segments':[nid('betting-proof'),nid('allocation'),nid('optimizer-state')],
  'related_claims':['F03-betting-theory-prop-betting-gate','F04-main-standard-conditional-validity-corollary'],
  'disposition':'Protocol specialization via existing fixed-pair betting proof plus conditional union/release corollary. Preserve24-versus8 horizon and allocation; no new standalone testing theorem or proof credit.'}
]
candidate_obligations=[
 {'id':'CAND-F07-phase3-work-proxies','source_segments':[mid('work-proxy')],
  'classification':'operational_source_assertion_pending_algorithm_correspondence_and_global_dedup',
  'exact_scope':'The specific Phase3 parameter-example and dense SSD arithmetic proxies, including all attempted branch fits and four60-step incoming candidate searches.',
  'disposition':'Keep source-local operational obligation. Do not identify with later F10 cost contracts or count as a new canonical source record during this staging pass.'},
 {'id':'CAND-F07-brier-ssd-correspondence','source_segments':[mid('ssd-matrix')],
  'classification':'actual_model_bridge_obligation_not_a_new_proved_theorem',
  'exact_scope':'Relate the displayed Brier/tanh/sigmoid matrix to symmetric splitting curvature if later mathematical or code correspondence is claimed; preserve no initial bias perturbation and radius0.5 distinction.',
  'disposition':'The passage defines an implemented control and cites an external principle. No independent new canonical theorem is recommended without a separate model/algorithm-source adjudication.'}
]

input_bindings={
 'task_id':'R04-F07-B3-CORPUS-01','reviewer':'/root/source_delta_review',
 'control':bind(CONTROL/'CONTROL.json'),'authorization':bind(CONTROL/'AUTHORIZATION.md'),'resume':bind(CONTROL/'RESUME01.json'),
 'pause_state':'superseded_by_explicit_human_RESUME01','STOP_absent':True,'STOP_json_absent':True,
 'inventory':bind(FORMAL/'round4/manual_semantic_reviews.json'),'manual_source_count_before':len(manual['sources']),
 'all_three_requested_paths_absent_from_inventory':True,
 'registry':bind(FORMAL/'audit/claim_registry.json'),'source_record_count_observed':len(claims),
 'registry_status_counts':{s:sum(c['status']==s for c in registry['claims']) for s in sorted({c['status']for c in registry['claims']})},
 'frozen_manifests':[bind(FORMAL/p) for p in ['audit/frozen_source_manifest.json','round4/frozen_auxiliary_manifest.json']],
 'source_bindings':[dict(manifest_by_path[p],live_source_same_hash=sha(ROOT/p)==manifest_by_path[p]['sha256']) for p in targets.values()],
 'no_identical_full_file_hash_peers':{p:[x['original_path'] for x in all_manifest if x['sha256']==manifest_by_path[p]['sha256'] and x['original_path']!=p] for p in targets.values()}
}
save('INPUT_BINDINGS.json',input_bindings)
save('COMPARISON_EVIDENCE.json',{'comparisons':comparisons,'context_comparisons':comparison_evidence})
report={
 'schema_version':1,'review_id':'R04-F07-CORPUS-BATCH01','created_utc':datetime.now(timezone.utc).isoformat(),
 'task_id':'R04-F07-B3-CORPUS-01','reviewer':'/root/source_delta_review',
 'read_scope':'Three entire exact frozen sources;932lines; current schema full contiguous segments. Source-only, no canonical edits, proof credit or empirical validation.',
 'sources':sources,'external_dependency_nodes_proposed':external,'comparisons':comparisons,
 'qualified_variants':qualified,'standalone_candidate_obligations':candidate_obligations,
 'recommended_immediate_new_canonical_records':[],
 'preserve_existing_routes':['Conditional empirical-Bernstein rescaling, predictable/countable union and nonnegative-risk telescoping are separate obligations.','Keep signed supplied-module reset/share hypotheses; actual supervised neural histories remain outside the restricted lower-bound interface.','Keep zero-output tanh-sigmoid birth separate from quadratic birth and zero-input softmax birth.','Keep fixed-time betting, restart on changed pairs, and release for future fitting distinct from certificate transfer.','Retain conditional Bernoulli evaluation identity and exact nested-Bayes movement identity with their own domains.','Preserve optimizer reset versus persistent/global-counter contexts; no inferred fresh local-age1 bias correction.'],
 'include_boundaries':[{'from':targets['main'],'includes':['theory.tex','findings.tex','betting_theory.tex','betting_findings.tex','complementarity.tex'],'note':'Existing manual reviews used as dependency routes;findings fully read here. No ridge re-review.'},
 {'from':targets['findings'],'includes':['results_table','paired_table','figure PDFs'],'note':'References/captions read; table/figure contents not expanded or validated.'},
 {'from':targets['neural'],'includes':['neural_table.tex','figure PDFs'],'note':'References/captions read; separate artifacts not claimed complete.'}],
 'source_record_credit_applied':0,'proof_credit_applied':0,'canonical_mutations':False,'semantic_denominator_complete':False,
 'parent_intake_requirements':['Recheck current CONTROL/STOP and exact input hashes.','Check paths still absent or explicitly reconcile a concurrent intake.','Validate contiguous spans, exact raw passages, referenced IDs and exact duplicate ranges before appending staged source entries.','Keep local variants/operational candidates unresolved unless separately adjudicated; do not assign theorem or experiment credit.','Preserve existing ridge/coordinator ownership; no ridge record change in this package.']
}
save('STAGED_MANUAL_SOURCES.json',report)
checks={
 'all_source_hashes_match_frozen_manifests':True,'full_contiguous_nonoverlapping_coverage':True,
 'all_raw_passage_hashes_match':True,'all_new_ids_unique_against_manual_and_registry':True,
 'all_dependency_references_resolved_or_explicit_external_nodes':True,
 'source_count':len(sources),'line_count':sum(s['line_count'] for s in sources),
 'segment_counts':{s['path']:len(s['segments']) for s in sources},
 'exact_matching_blocks':len(blocks),'exact_matching_lines':sum(b['reviewed_lines'][1]-b['reviewed_lines'][0]+1 for b in blocks),
 'arithmetic_checks':{
    'phase3_gate_2_over_alpha':2/(.05/(3*8)),
    'eb_linear_floor_4096':14*math.log(960)/(3*(4096-1)),
    'eb_linear_floor_16384':14*math.log(960)/(3*(16384-1)),
    'phase3_observed_labels':[2048+8*4096,2048+8*16384],
    'phase4_observed_labels':2048+24*4096,'phase4_before_final_audit_release':2048+23*4096,
    'phase4_horizon_proxy':6000000+24*8000000,
    'phase4_adaptive_factors':24*3*5*4096,'phase4_fixed_factors':24*5*4096,
    'phase4_trajectories':4*12*7,'phase4_events':4*12*7*24},
 'empirical_data_or_code_replay_performed':False,
 'compiler_processes':0,'training_runs':0,'external_messages':0,
 'canonical_writes':0,'source_record_credit':0,'proof_credit':0,
 'staged_report':bind(OUT/'STAGED_MANUAL_SOURCES.json')
}
save('CHECKS.json',checks)
save('RECEIPT.json',{'review_id':report['review_id'],'created_utc':report['created_utc'],
 'status':'STAGED_FULL_SOURCE_READ_READY_FOR_PARENT_INTAKE','source_count':3,'line_count':932,
 'segment_count':sum(len(s['segments']) for s in sources),'proof_credit':0,'source_record_credit':0,
 'canonical_mutations':False,'semantic_denominator_complete':False,
 'checks':bind(OUT/'CHECKS.json'),'report':bind(OUT/'STAGED_MANUAL_SOURCES.json'),
 'prior_F06_changed':False,'ridge_review_repeated':False,'B3_review_started':False})

# Recheck inputs and stop state before freezing output metadata.
assert load(CONTROL/'CONTROL.json')['mode']=='active'
assert not any((CONTROL/n).exists() for n in ['STOP','STOP.json'])
assert sha(FORMAL/'round4/manual_semantic_reviews.json')==input_bindings['inventory']['sha256']
assert sha(FORMAL/'audit/claim_registry.json')==input_bindings['registry']['sha256']
files=[p for p in sorted(OUT.rglob('*')) if p.is_file() and p.name!='MANIFEST.json']
total=sum(p.stat().st_size for p in files)
assert total<512*1024*1024
save('MANIFEST.json',{'schema_version':1,'review_id':report['review_id'],'created_utc':report['created_utc'],
 'files':[bind(p) for p in files],'new_output_bytes':total,'budget_bytes':512*1024*1024,
 'no_canonical_mutations':True,'no_source_or_proof_credit':True,'immutable_after_delivery':True})
print(json.dumps({'report':bind(OUT/'STAGED_MANUAL_SOURCES.json'),'manifest':bind(OUT/'MANIFEST.json'),
                  'sources':3,'lines':932,'segments':sum(len(x) for x in segments.values()),'output_bytes':total},ensure_ascii=False,indent=2))
