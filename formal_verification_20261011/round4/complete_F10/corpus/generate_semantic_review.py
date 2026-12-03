#!/usr/bin/env python3
"""Generate staged semantic metadata from explicitly reviewed source spans only."""
import time
START = time.monotonic()
import datetime, difflib, hashlib, json, re
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
B = ROOT / 'formal_verification_20261011'
LEDGER = OUT / 'COMMAND_LEDGER.jsonl'
prior = [json.loads(line) for line in LEDGER.read_text().splitlines()]
assert sum(x['elapsed_monotonic_seconds'] for x in prior) < 30
control_dir = ROOT / 'research/continuous_20261012'
control = json.loads((control_dir / 'CONTROL.json').read_text())
assert control['mode'] == 'active'
assert not any((control_dir / name).exists() for name in ('STOP', 'STOP.json', 'STOP.md'))
manual_path = B / 'round4/manual_semantic_reviews.json'
coverage_path = B / 'round4/corpus_coverage.json'
registry_path = B / 'audit/claim_registry.json'
manual = json.loads(manual_path.read_text())
coverage = json.loads(coverage_path.read_text())
registry = json.loads(registry_path.read_text())
assert len(manual['sources']) == 87

def digest(raw): return hashlib.sha256(raw).hexdigest()
def write(name, obj): (OUT / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')
def S(a,b,key,title,kind='scope_and_nonclaim',deps=(),parents=(),hyp='',note='',assertion=''):
    return {'lines':[a,b], 'suffix':key, 'title':title, 'classification':kind,
            'dependencies':list(deps), 'parent_claim_ids':list(parents),
            'hypotheses':hyp, 'scope_notes':note, 'complete_scoped_assertion':assertion}

specs=[]
specs.append(('phase4/new_research/evidence/manuscript/neural_table.tex','29894272c3cf227469acefe6967411c19b48b8a7805b29a4af4e7bf874f1266f','SRC-F04-F10-neural-table',[
 S(1,5,'columns','Generated seven-arm table and column definitions','empirical_generated_table_definition',
   ['SRC-F04-F07-neural-complete-table','SRC-F04-F07-neural-network-data','SRC-F04-F07-neural-optimizer-state'],
   note='Final and tail columns are mean Brier risks, not changes or confidence limits; width is mean retained hidden width, not parameter count. Tail follows an additional ungated budget. Actual generation formats risk to five decimals and width to two; the same per-run rows are written to run_summary.csv and aggregated in memory, not read back from the CSV.'),
 *[S(i,i,'row-'+str(i-5),'Reported task/method mean outcome','empirical_component_no_theorem_credit',
       ['SRC-F04-F07-neural-complete-table','SRC-F04-F10-neural-table-columns'],
       parents=['SRC-F04-F07-neural-complete-table'],
       note='Preserve all five printed cells literally. A rounded seed mean is not a confidence statement, theorem, equivalence conclusion, or fresh numerical rerun.') for i in range(6,34)],
 S(34,35,'closing','Table closing structure','layout')]))

p3=lambda key:'SRC-F03-F07-main-'+key
gate='F03-main-prop-gate'
specs.append(('phase4/publication/evidence/manuscript/main.tex','ea6b0bb38f5f167c2bbf61968bdeaf6c91318b7724cb13372f511f7c6414d7c0','SRC-F04-F10-evidence-main',[
 S(1,21,'metadata','Document metadata and author include','document_metadata'),
 S(22,43,'abstract','Restricted-interface theory and historical experimental summary','summary_of_existing_claims',[gate,'F03-theory-thm-reset-cost','F03-theory-thm-shared-evidence']),
 S(44,60,'question','Fitted benefit, evidence, and observation-interface separation','scope_and_model_boundary',[p3('operational-question')]),
 S(61,70,'restricted-scope','Classical tools and no encoder-width identification','scope_and_model_boundary',[p3('contributions')]),
 S(71,92,'growth-literature','Existing growth, SSD, and attainable-direction literature','bibliographic_scope',[p3('growth-prior-art')],note='Inventory of historical attributions only; no new literature validation or novelty claim.'),
 S(93,109,'testing-literature','Concentration, adaptive evaluation, and versioned external comparisons','bibliographic_scope',[p3('testing-prior-art')],note='Preserve the explicit version-2 and no-black-box-dependency caveats; source attribution is not silently converted into a verified theorem.'),
 S(110,118,'novelty','Restricted theoretical unit and limited empirical attribution','scope_and_nonclaim'),
 S(119,120,'theory-include','Include existing movement and restricted-interface theory','include_contract',['F03-theory-prop-movement','F03-theory-thm-reset-cost','F03-theory-thm-shared-evidence']),
 S(121,136,'network','Actual tanh-sigmoid/Brier model, parameter count, and bounded loss','definition_and_derived_model_obligation',[p3('network'),p3('model-bounds')],note='Same binary sigmoid/Brier model as Phase 3; never identify with six-class tanh/softmax CE.'),
 S(137,140,'observations','Centralized fitting data and fresh audit observation interface','definition_and_observation_contract',[p3('observations')]),
 S(141,147,'birth-split','Zero-output birth and finite untied symmetric split','qualified_model_variant_obligation',[p3('zero-output-birth'),p3('split-model')],parents=['F05-p6-birth-and-direction','F06-information-prop-p7-birth'],note='Zero outgoing weight preserves the predictor; incoming training follows outgoing movement. Finite perturbation is not claimed function preserving; quadratic/CE birth proofs do not transfer automatically.'),
 S(148,165,'proposal','Regularized tangent score and all four candidate searches','definition_and_operational_scope',[p3('proposal-score')],note='Sigmoid derivative and denominator are material; not mutual information or a post-training improvement guarantee.'),
 S(166,176,'proposal-controls','Shuffled/random/covariance controls and monotone square ordering','empirical_protocol_and_derived_consequence',[p3('proposal-controls'),p3('covariance-order')]),
 S(177,188,'ssd','Brier-specific SSD matrix and finite-radius gate','operational_model_obligation',[p3('ssd-matrix')],note='Radius .5, biases not perturbed, full subsequent training; retain exact model bridge and no reproduction claim.'),
 S(189,196,'branch-state','Reset branch optimizer states and exact incumbent hold','definition_and_commitment_contract',[p3('branch-state')],note='Moments reset in this historical full-batch protocol; this differs from later persistent/cloned optimizer protocols.'),
 S(197,204,'eb','Empirical-Bernstein lower bound with range-two constants','definition_and_source_obligation',[p3('eb-bound')]),
 S(205,218,'decision','Eight-event allocation and growth/continuation/hold decision','definition_and_statistical_contract',[p3('decision')]),
 S(219,232,'gate','Complete conditional validity and risk-budget proposition','existing_registered_assertion',[p3('gate-statement')],parents=[gate],hyp='Predictors and audit size fixed before independent iid audit, n>=2, bounded loss, predictable total allocation<=delta; finite or countable opportunities.'),
 S(233,247,'gate-proof','Conditional freezing, affine rescaling, union, and telescoping','derived_source_obligation',[p3('eb-rescaling'),p3('conditional-union'),p3('risk-budget')],parents=[gate],note='Shared-block comparisons need no mutual independence; countable history uses increasing union; telescope nonnegative risk decrements.'),
 S(248,258,'gate-scope','Trajectory-only checkpoint guarantee and lower-bound exclusion','scope_and_model_boundary',[p3('gate-scope'),gate]),
 S(259,279,'tasks','Synthetic task laws, initialization, and full-batch training schedule','empirical_protocol_and_model',[p3('tasks-training')]),
 S(280,290,'fresh-data','Separate pilot/confirmation seeds and disjoint audit pools','empirical_protocol_and_statistical_contract',[p3('fresh-data')]),
 S(291,297,'mean-ablation','Empirical-mean gate remains heuristic','empirical_protocol_and_scope',[p3('mean-ablation')]),
 S(298,306,'evaluation','Conditional Bernoulli integration and Monte Carlo over inputs','derived_model_obligation_and_empirical_scope',[p3('conditional-noise'),p3('intervals')],note='Descriptive 95% Student-t across 16 seeds; no multiplicity adjustment and no equivalence from zero-containing intervals.'),
 S(307,317,'work','Parameter-example and separately charged SSD work proxies','operational_assertion_pending_algorithm_correspondence',[p3('work-proxy')],note='Inherited source-local obligation, not a duplicate of later checked-operation cost contracts.'),
 S(318,325,'runtime','Audit prediction, instrumentation, timing, and memory boundaries','empirical_resource_scope',[p3('runtime-limit')]),
 S(326,338,'fixed-controls','Fixed widths, hindsight final capacity, and unprotected tails','empirical_protocol_and_scope',[p3('capacity-controls')]),
 S(339,349,'pool-control','Full-label-pool offline control and noncausal attribution','empirical_protocol_and_resource_scope',[p3('pool-control')]),
 S(350,356,'findings-includes','Measured findings and established betting components','include_contract',[p3('findings-include'),p3('betting-includes'),'F03-betting-theory-prop-betting-gate']),
 S(357,366,'interpretation','Observed repeated growth without learned opportunity schedule','empirical_scope_and_nonclaim',[p3('interpretation')]),
 S(367,377,'theory-summary','Movement and discarded-evidence cost are interface-specific','summary_of_existing_claims',[p3('theory-summary')]),
 S(378,386,'conservatism','Sufficient gate constants do not imply lower-bound necessity','scope_and_existing_consequence',[p3('conservative-bound')]),
 S(387,390,'adequacy','No-growth does not establish architectural adequacy','scope_and_existing_consequence',['SRC-F03-neutral-action-adequacy']),
 S(391,399,'limits','Open nonlinear discovery and resource-frontier questions','scope_and_nonclaim'),
 S(400,408,'reproduction','Historical software and saved-run integrity reports','historical_validation_report',note='No validation or replay was rerun in this semantic pass.'),
 S(409,417,'release','Completed labels may train later candidates without carrying certificates','existing_consequence_and_model_boundary',['F04-main-standard-conditional-validity-corollary'],note='Future current comparison must be frozen before a fresh independent audit; adaptive reuse as current evidence needs an additional argument.'),
 S(418,420,'bibliography','Bibliography and document closing','include_contract')]))

specs.append(('phase5/manuscript/main.tex','be6e75e4dfc484eadaa7bb5563b6807d3da39512dd501ebdacbfc2987175f444','SRC-F05-F10-main',[
 S(1,22,'metadata','Document metadata and author include','document_metadata'),
 S(23,46,'abstract','Quadratic residual, variance, spectral, and experimental summary','summary_of_existing_claims',['F05-theory-thm-spectral-collapse','F05-theory-thm-false-growth','F05-theory-thm-residual-variance','F05-theory-cor-fresh-contraction','F05-theory-thm-threshold-oracle']),
 S(47,62,'discovery','Value recovery versus finding trainable actions; fixed-class uniformity','scope_and_model_boundary',note='Discovery optimization and its cost remain separate; adaptive identities within a fixed uniformly covered class are not a new guarantee.'),
 S(63,73,'baseline','Earlier artifacts and audit-release findings','historical_report_and_scope',['SRC-F04-F07-neural-release-results','SRC-F04-F07-neural-fixed-controls']),
 S(74,87,'target','Concrete finite-sample residual question and novelty boundary','scope_and_model_boundary',['SRC-F05-quadratic-empirical-operator']),
 S(88,96,'optimal-recovery','Supremum-linear retained value and external recovery attribution','bibliographic_scope',note='External attribution inventoried, not newly browsed or accepted as proof; finding a neural maximizer remains additional.'),
 S(97,109,'uniform-objective','Uniform objective approximation gives 2epsilon+eta regret','new_source_assertion_pending_global_dedup',hyp='A fixed nonempty function class, real objectives, a common uniform error event <=epsilon, and an eta-approximate minimizer of the retained objective in that class.',note='Elementary deterministic transfer on the stated common event. Stage separately for global semantic dedup; do not identify with a finite-menu coupled-Adam theorem or with existence of an approximate optimizer.',assertion='If sup_{f in F}|F(f)-Ftilde(f)|<=epsilon and Ftilde(fhat)<=inf_F Ftilde+eta, then F(fhat)<=inf_F F+2epsilon+eta.'),
 S(110,119,'uniform-score','Uniform score error gives an approximate feature oracle; gradient-retention literature','derived_consequence_and_bibliographic_scope',['SRC-F05-F10-main-uniform-objective'],note='Maximization-sign variant of the same transfer; approximate search existence, cost, and changing embedding accumulation are not supplied.'),
 S(120,129,'rank-atoms','Quadratic neurons are signed symmetric rank-one atoms','existing_model_and_bibliographic_scope',['SRC-F05-quadratic-rank-width'],note='No guarantee that the factor optimizer performs exact GECO correction; cited rate retains its directional-smoothness premise.'),
 S(130,137,'rip','Low-rank recovery precedents and invalid automatic RIP transfer','bibliographic_scope_and_model_boundary',note='The text denies ordinary Frobenius RIP transfer from raw Gaussian outer products; no new RIP theorem is extracted.'),
 S(138,147,'stochastic','Residual correction, projected update, and historical spectral analogues','existing_model_and_bibliographic_scope',['SRC-F05-quadratic-empirical-operator','F05-theory-cor-fresh-contraction']),
 S(148,172,'comparison-table','Seven explicit theorem/method/empirical comparison rows','summary_of_existing_claims',['F05-theory-thm-spectral-collapse','F05-theory-thm-false-growth','F05-theory-cor-fresh-contraction','F05-theory-thm-threshold-oracle'],note='Each row retains its missing construction, optimization, rate, or resource premise; no new theorem-count units.'),
 S(173,181,'source-version','Versioned literature comparisons and counterexample include','bibliographic_scope',['F05-source-counterexample-prop-source-constant-preprocessing']),
 S(182,187,'includes','Theory and four empirical-component includes','include_contract',['F05-theory-thm-quadratic-geometry'],note='theory is already fully read; adaptive/fullbatch components are read in this tranche. moment_experiments and experiments remain pending and are not silently covered by this parent pass.'),
 S(188,199,'residual-interpretation','Population inverse versus current empirical residual operator','existing_consequence_and_model_boundary',['SRC-F05-quadratic-empirical-operator','F05-theory-rem-adaptive-counterexample']),
 S(200,210,'formal-limits','No hidden-weight Adam or heuristic-gate guarantee','scope_and_nonclaim',['F05-theory-cor-fresh-contraction'],note='Matrix correction differs from trained factor Adam; main direction experiment uses scheduled widths, unlike separate adaptive extension.'),
 S(211,219,'resource-limits','Named storage and proxy budgets do not equal hardware resources','empirical_resource_and_uncertainty_scope'),
 S(220,230,'next-theorem','Open unknown-rank/memory-work frontier','open_question_not_assertion'),
 S(231,242,'reproduction','Saved observations, source versions, and confirmatory timing','historical_validation_report',note='No numerical reconstruction is performed here.'),
 S(243,248,'appendix-includes','Existing source counterexample and nonlinear floor appendices','include_contract',['F05-source-counterexample-prop-source-constant-preprocessing','F05-nonlinear-projection-a-width-independent-approximation-obstruction'])]))

specs.append(('phase5/manuscript/adaptive_experiments.tex','c06a2b516b3e9ea014c61b1605eb40bd61b79e646788569638dc649b7748a1fb','SRC-F05-F10-adaptive',[
 S(1,9,'scope','Exploratory adaptive-width extension after main study','empirical_protocol_and_scope'),
 S(10,18,'data','Seven arrivals, 768/256 split, release after commitment, reservoir138','empirical_protocol_and_observation_contract',note='Current validation inaccessible during candidate fitting; warmup ungated. Inherited task/optimizer definitions remain in the unread experiments component; do not assume binary Brier from the earlier phase.'),
 S(19,26,'arms','Five arms and cloned optimizer-state continuation/growth','empirical_protocol_and_model',note='Growing width1 through7, equal remaining event-budget allocation, all rejected branches charged; optimizer state cloned, not reset as in the Phase4 historical protocol.'),
 S(27,40,'heuristic','SE threshold and penalized empirical-gain selection','definition_and_explicit_non_guarantee',hyp='Old-minus-new unbounded squared losses on256 validation points; r=0 or1.',assertion='Qualify iff mean D > 2 sampleSE(D)+.002+.001r; choose qualifying mean gain minus penalty, otherwise hold.',note='No population safety/adequacy theorem; neither fresh labels alone nor the earlier bounded-loss theorem validates this heuristic.'),
 S(41,50,'execution','Frozen source, twelve fresh seeds,240 trajectories and1680 events','empirical_and_historical_validation_report',note='Reported runtime and perturbation checks are historical; no rerun. Intervals descriptive and unadjusted.'),
 S(51,60,'table','Adaptive mean MSE and committed-width table include','include_contract_and_empirical_caption',note='New seeds distinct from main study; parentheses are mean committed widths. The separately reviewed adaptive_table.tex supplies the child cells.'),
 S(61,69,'widths','Actual accepted additions and learned widths for residual/random','empirical_component_no_theorem_credit'),
 S(70,76,'residual-random','One favorable indefinite-task descriptive contrast','empirical_component_no_theorem_credit',note='Other three contrast intervals include zero; no universal proposal advantage or equivalence follows.'),
 S(77,87,'fixed-controls','No resolved indefinite advantage over fixed7; adverse rank2 result','empirical_component_no_theorem_credit',note='Preserve unfavorable fixed-wide comparison and variable fixed2 control.'),
 S(88,95,'null','Many holds do not remove warmup/model error','empirical_scope_and_nonclaim',['F05-nonlinear-projection-a-width-independent-approximation-obstruction']),
 S(96,104,'risk-increases','Observed accepted and ungated evaluator-risk increases','empirical_component_no_theorem_credit',note='No observed adaptive increase is not coverage; two accepted fixed2 increases are retained, nonlinear evaluator is Monte Carlo.'),
 S(105,112,'figure','Adaptive risk/width trajectories and one-SE bands','empirical_caption_and_scope'),
 S(113,122,'cost','Charged rejected work and separate persistent/branch storage','empirical_resource_scope',note='No equal physical memory or wall time inferred from proxy budget.'),
 S(123,128,'limits','Adverse outcomes and limited exploratory inference','scope_and_nonclaim')]))

specs.append(('phase5/manuscript/adaptive_table.tex','e901ad3e660d29b78f8ec712eb1613a180a3354b83c3e3d80ca7ae5dafab6cf5','SRC-F05-F10-adaptive-table',[
 S(1,4,'columns','Five-arm/four-task MSE and width columns','empirical_table_definition',['SRC-F05-F10-adaptive-table'],note='Use adaptive_experiments lines51-60: each cell is mean final MSE followed by mean committed width in parentheses.'),
 *[S(i,i,'row-'+str(i-4),'Reported four-task arm outcome','empirical_component_no_theorem_credit',['SRC-F05-F10-adaptive-table-columns'],parents=['SRC-F05-F10-adaptive-table'],note='Four printed MSE/width pairs preserved literally; rounded means without cellwise intervals.') for i in range(5,10)],
 S(10,11,'closing','Table closing structure','layout')]))

specs.append(('phase5/manuscript/fullbatch_experiments.tex','8e779b515ba8731297e06e54c21715e2bb8afebbc4b750c2b523dc3713f779cf','SRC-F05-F10-fullbatch',[
 S(1,13,'batching','New-permutation filling removes ordinary epoch-tail minibatches','empirical_protocol_and_scope',note='Only final arithmetic-budget remainder may be short; a post-hoc follow-up preserves original experiment.'),
 S(14,25,'execution','Fresh twelve-seed four-arm follow-up and matched replay updates','empirical_and_operational_report',note='192 trajectories/1344 events; random128 and random138 each975 updates/124285 accesses with matched size sequences. Retained samples may differ; historical moments892 and fixed7 392 updates are separate workloads.'),
 S(26,34,'table','Separate final-MSE table include','include_contract_and_empirical_caption',note='Original quadratic-results table is not overwritten; nonlinear evaluation remains Monte Carlo. The separately reviewed fullbatch_table.tex supplies the child cells.'),
 S(35,46,'contrasts','Original adverse replay-size comparison does not persist','empirical_component_no_theorem_credit',note='All listed intervals include zero; no equivalence proof or resolved general moment advantage.'),
 S(47,56,'causal-scope','New seeds prevent a paired causal batching-correction interpretation','empirical_scope_and_nonclaim',note='Matched schedules weaken original attribution; no causal estimate from the difference of unpaired old/new point estimates.'),
 S(57,64,'figure','Descriptive paired intervals across twelve new seeds','empirical_caption_and_scope',note='95% Student-t, no multiplicity adjustment.'),
 S(65,70,'aggregate','Historical total trajectory/branch volume and novelty limitation','empirical_report_and_nonclaim',note='768 trajectories plus1440 checkpoint-trained branches are reported totals, not rerun or theorem credit.')]))

specs.append(('phase5/manuscript/fullbatch_table.tex','94114190f2699cfa415c7098738ee47cb2636327dd65c2c90f9ddcf3483a8526','SRC-F05-F10-fullbatch-table',[
 S(1,4,'columns','Four-arm/four-task final MSE columns','empirical_table_definition',['SRC-F05-F10-fullbatch-table'],note='Parent caption fixes final population MSE with nonlinear Monte Carlo exception; these are new seeds, not replacements for main outcomes.'),
 *[S(i,i,'row-'+str(i-4),'Reported four-task final MSE','empirical_component_no_theorem_credit',['SRC-F05-F10-fullbatch-table-columns'],parents=['SRC-F05-F10-fullbatch-table'],note='All four printed risks retained; no new statistical inference.') for i in range(5,9)],
 S(9,10,'closing','Table closing structure','layout')]))

sources=[]; bindings=[]; comparisons=[]; source_rows=[]
manual_by_path={s['path']:s for s in manual['sources']}
groups_by_sha={g['sha256']:g for g in coverage['frozen_groups']}
for path, expected, prefix, segments in specs:
    raw=(ROOT/path).read_bytes(); assert digest(raw)==expected, path
    lines=raw.decode().splitlines(keepends=True)
    group=groups_by_sha[expected]; assert group['status']=='pending_individual_pass'
    assert not any(s['sha256']==expected for s in manual['sources'])
    duplicates=[]
    for alias in group['paths']:
        alias_raw=(ROOT/alias).read_bytes(); assert alias_raw==raw
        duplicates.append({'path':alias,'sha256':digest(alias_raw),'mapping':'exact_bytes_same_group'})
    snap=OUT/'source_snapshots'/path; snap.parent.mkdir(parents=True,exist_ok=True); snap.write_bytes(raw)
    cursor=1
    for segment in segments:
        a,b=segment['lines']; assert a==cursor and a<=b<=len(lines), (path,a,b,cursor)
        cursor=b+1
        suffix=segment.pop('suffix'); segment['id']=prefix+'-'+suffix
        passage=''.join(lines[a-1:b]); segment['original_passage']=passage
        segment['passage_sha256']=digest(passage.encode())
        segment['review_status']='full_source_context_read_only_no_kernel_credit'
        segment['formal_status']='not_reviewed_against_lean'
        segment['dependency_roles']={dep:'source_definition_or_component_dependency_no_proof_transfer' for dep in segment['dependencies']}
        if 'row-' in suffix and path.endswith('_table.tex'):
            cells=[x.strip() for x in passage.rstrip().removesuffix('\\\\').split('&')]
            segment['empirical_cells_verbatim']=cells
            source_rows.append({'source':path,'line':a,'segment_id':segment['id'],'cells_verbatim':cells,'passage_sha256':segment['passage_sha256']})
    assert cursor==len(lines)+1
    source={'path':path,'sha256':expected,'line_count':len(lines),'read_scope':'Every original line read, including model, complete statements/proof connections, empirical cells, includes, and explicit exclusions; no execution.',
            'exact_byte_paths':duplicates,'segments':segments,'source_record_credit':0,'proof_credit':0}
    sources.append(source)
    bindings.append({'path':path,'sha256':expected,'bytes':len(raw),'line_count':len(lines),'snapshot':str(snap.relative_to(OUT)),'frozen_group_status_before':group['status'],'exact_byte_paths':duplicates})

# Compare the newly completed historical parent to its previously read source.
new_path='phase4/publication/evidence/manuscript/main.tex'
old_path='phase3/manuscript/main.tex'
new_lines=(ROOT/new_path).read_text().splitlines(keepends=True)
old_raw=(ROOT/old_path).read_bytes(); assert digest(old_raw)==manual_by_path[old_path]['sha256']
old_lines=old_raw.decode().splitlines(keepends=True)
for match in difflib.SequenceMatcher(a=new_lines,b=old_lines,autojunk=False).get_matching_blocks():
    if match.size<3: continue
    passage=''.join(new_lines[match.a:match.a+match.size]); assert passage==''.join(old_lines[match.b:match.b+match.size])
    comparisons.append({'kind':'exact_contiguous_passage','reviewed_path':new_path,'reviewed_lines':[match.a+1,match.a+match.size],
                        'comparison_path':old_path,'comparison_lines':[match.b+1,match.b+match.size],
                        'passage_sha256':digest(passage.encode()),'line_count':match.size,
                        'finding':'Exact bytes only within this span; entire files differ. Existing source obligations retained, with no additional original proof.'})

# Source-schema matching uses existing registered statements, not numerical execution.
registered_ids={c['id'] for c in registry['claims']}
old_segment_ids={seg.get('id') for s in manual['sources'] for seg in s['segments']}
new_segment_ids={seg['id'] for s in sources for seg in s['segments']}
allowed=registered_ids|old_segment_ids|new_segment_ids|set(manual.get('external_dependency_nodes',{}))
unresolved=[]
for source in sources:
    for seg in source['segments']:
        for dep in seg['dependencies']+seg['parent_claim_ids']:
            if dep not in allowed: unresolved.append({'segment':seg['id'],'dependency':dep})

provenance={
 'phase4/experiments/code/summarize.py':set(range(100,129))|set(range(43,56))|set(range(59,70)),
 'phase4/code/build_research_report.py':set(range(20,31)),
}
for row in json.loads((OUT/'PROVENANCE_SEARCH_ROWS.json').read_text()): provenance[row['path']].add(row['line'])
provenance_spans=[]
for path, selected in provenance.items():
    raw=(ROOT/path).read_bytes(); rows=raw.decode().splitlines(keepends=True)
    ordered=sorted(selected); runs=[]
    for number in ordered:
        if runs and number==runs[-1][-1]+1:runs[-1].append(number)
        else:runs.append([number])
    for run in runs:
        passage=''.join(rows[run[0]-1:run[-1]])
        provenance_spans.append({'path':path,'source_sha256':digest(raw),'lines':[run[0],run[-1]],'original_passage':passage,'passage_sha256':digest(passage.encode()),'role':'read_only_table_generation_provenance_no_full_file_pass'})
full_lines=sum(s['line_count'] for s in sources)
provenance_lines=sum(len(v) for v in provenance.values())
assert full_lines==922 and provenance_lines==73
assert full_lines+provenance_lines<=1000

# Parent raw context was already included in the accepted 87-group baseline.
parent=manual_by_path['phase4/new_research/evidence/manuscript/neural_experiments.tex']
parent_seg=next(seg for seg in parent['segments'] if seg['id']=='SRC-F04-F07-neural-complete-table')
parent_raw=(ROOT/parent['path']).read_bytes(); assert digest(parent_raw)==parent['sha256']
parent_passage=''.join(parent_raw.decode().splitlines(keepends=True)[225:233])
assert digest(parent_passage.encode())==parent_seg['passage_sha256']
context={'path':parent['path'],'sha256':parent['sha256'],'lines':[226,233],'segment_id':parent_seg['id'],
         'original_passage':parent_passage,'passage_sha256':parent_seg['passage_sha256'],'new_line_credit':0,
         'role':'existing_parent_include_caption; generated child table now independently fully read'}

# Inspect registered titles/statements for the staged elementary transfer; do not force equivalence.
transfer_matches=[]
for claim in registry['claims']:
    content=(claim.get('title','')+' '+claim.get('original_statement','')).lower()
    if any(term in content for term in ('uniform objective','uniform score','approximate minim','coreset','surrogate-score','score regret')):
        transfer_matches.append({'id':claim['id'],'title':claim.get('title'),'statement_sha256':claim.get('statement_sha256')})

next_path='phase5/manuscript/moment_experiments.tex'
next_group=next(g for g in coverage['frozen_groups'] if next_path in g['paths'])
assert next_group['status']=='pending_individual_pass'
next_raw=(ROOT/next_path).read_bytes(); assert digest(next_raw)==next_group['sha256']
next_boundary={'path':next_path,'sha256':next_group['sha256'],'line_start':1,'line_end':len(next_raw.splitlines()),
               'status':'pending_individual_pass','read_in_this_tranche':False,
               'reason':'First unresolved empirical include in the newly completed Phase5 parent; then experiments.tex and its quadratic table.'}

proposal={
 'schema_version':1,'proposal_only':True,'sources':sources,'external_dependency_nodes':{},
 'comparison_evidence':comparisons,'existing_parent_context':[context],
 'generated_table_provenance':{'source_spans':provenance_spans,'code_executed':False,'statistics_recomputed':False,
   'finding':'summarize.py writes perrun to run_summary.csv, aggregates those same in-memory rows by task/method, formats risks to5dp and width to2dp into results_table.tex. build_research_report.py copies that file to neural_table.tex. Raw per-run numerical inputs were not independently revalidated.'},
 'qualified_variants':[
   {'id':'VAR-F10-historical-evidence-parent','source':'phase4/publication/evidence/manuscript/main.tex','related_source':old_path,
    'disposition':'Complete the previously pending whole-file pass; retain existing Phase3 actual-model/gate routes and changed historical framing. No duplicate top-level theorem.'},
   {'id':'VAR-F10-adaptive-heuristic','source':'phase5/manuscript/adaptive_experiments.tex','disposition':'Separate unbounded squared-loss heuristic, cloned moments, validation release and learned widths; no transfer of bounded-loss gate theorem or scheduled-width guarantees.'},
   {'id':'VAR-F10-fullbatch-followup','source':'phase5/manuscript/fullbatch_experiments.tex','disposition':'Separate new-seed batch-schedule control; preserve old results and refuse paired causal interpretation across seed cohorts.'}],
 'standalone_candidate_obligations':[
   {'id':'CAND-F10-uniform-objective-transfer','source_segment':'SRC-F05-F10-main-uniform-objective',
    'related_maximization_segment':'SRC-F05-F10-main-uniform-score','disposition':'Retain the literal elementary common-event transfer as a source obligation pending global dedup; no immediate canonical record requested. The historical text itself attributes the surrounding uniform-objective meaning to coresets.',
    'registry_keyword_candidates':transfer_matches,'global_dedup_complete':False}],
 'empirical_table_components':{'neural_rows':28,'adaptive_rows':5,'fullbatch_rows':4,'row_records_file':'EMPIRICAL_ROWS.json','new_theorem_credit':0,
    'registration_recommendation':'Preserve each raw row as a component of its source/caption protocol, not 37 independent mathematical originals. No immediate top-level empirical source record requested; parent may adjudicate aggregate empirical documentation separately.'},
 'recommended_immediate_new_canonical_records':[],
 'historical_baseline':{'full_read_groups':87,'full_read_paths':131,'full_read_lines':22682,'immutable':True,'manual_sha256':digest(manual_path.read_bytes())},
 'proposed_added_full_reads':{'groups':len(sources),'paths':sum(len(s['exact_byte_paths']) for s in sources),'lines':full_lines},
 'proposed_totals_after_intake':{'groups':94,'paths':140,'lines':23604},
 'new_line_accounting':{'full_source_lines':full_lines,'unique_supporting_provenance_code_lines':provenance_lines,'primary_total':full_lines+provenance_lines,
    'incidental_historical_provenance_search_lines_max':3,'conservative_total_max':998,'cap':1000,'existing_parent_context_lines':8,'existing_parent_new_credit':0,
    'note':'Authorization, inventory/registry metadata, generator code, and rereads of already included spans are not new scientific source lines. Search results on three historical review lines are conservatively reserved separately.'},
 'live_priority_replacement':{'old_paths_already_complete':manual['next_priority_paths'],'new_paths':[next_path,'phase5/manuscript/experiments.tex','phase5/manuscript/quadratic_table.tex'],
    'next_precise_unread_boundary':next_boundary,'do_not_edit_historical_snapshots':True},
 'remaining_frozen_pending_groups_after_proposed_intake':sum(g['status']=='pending_individual_pass' for g in coverage['frozen_groups'])-len(sources),
 'unfrozen_initial_text_files_still_unresolved':len(coverage['unfrozen_initial_text_files']),
 'changed_original_source_hashes':[], 'source_record_credit_applied':0,'proof_credit_applied':0,'canonical_mutations':False,'semantic_denominator_complete':False,
 'dependency_validation':{'unresolved_references':unresolved,'status':'passed' if not unresolved else 'requires_metadata_repair_before_intake'},
 'parent_intake_requirements':['Recheck CONTROL/STOP and exact source/baseline hashes.','Preserve all87 historical source records and snapshots unchanged; append these7 passes only after review.','Reconcile the staged uniform-transfer obligation without unsupported global-dedup claims.','Replace live priorities only, preserving historical metadata and both unmet global gates.','No proof or empirical replication credit follows from this source inventory.']}
write('STAGED_MANUAL_SOURCES.json',proposal)
write('EMPIRICAL_ROWS.json',{'rows':source_rows,'count':len(source_rows),'raw_values_only':True,'recomputed':False})
write('COMPARISON_EVIDENCE.json',{'spans':comparisons,'whole_file_groups':[{'path':s['path'],'aliases':s['exact_byte_paths']} for s in sources]})
write('INPUT_BINDINGS.json',{'manual_sha256':digest(manual_path.read_bytes()),'corpus_coverage_sha256':digest(coverage_path.read_bytes()),'claim_registry_sha256':digest(registry_path.read_bytes()),'claim_registry_records':len(registry['claims']),'sources':bindings,'existing_parent':context})
write('CHECKS.json',{'source_hashes_pass':True,'contiguous_full_coverage_pass':True,'rows_28_5_4_pass':len(source_rows)==37,'exact_duplicate_groups_pass':True,'source_line_cap_pass':True,'dependencies':proposal['dependency_validation'],'no_compiler_or_experiment':True})
elapsed=time.monotonic()-START
row={'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'command':['python3',str(Path(__file__).resolve())],
     'elapsed_monotonic_seconds':elapsed,'cumulative_monotonic_seconds':sum(x['elapsed_monotonic_seconds'] for x in prior)+elapsed,
     'result':'staged_metadata_generated','compiler_checker_build_training_experiment_commands':0,'local_compute_threads':1}
assert row['cumulative_monotonic_seconds']<30
with LEDGER.open('a') as stream:stream.write(json.dumps(row)+'\n')
print(json.dumps({'sources':len(sources),'source_lines':full_lines,'provenance_lines':provenance_lines,'segments':sum(len(s['segments']) for s in sources),'empirical_rows':len(source_rows),'comparison_spans':len(comparisons),'unresolved_dependencies':unresolved,'remaining_pending_groups':proposal['remaining_frozen_pending_groups_after_proposed_intake'],'next_unread_boundary':next_boundary,'command_accounting':row},indent=2))
