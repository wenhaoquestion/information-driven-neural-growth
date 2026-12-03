"""F19 stdlib-only audit of published frozen scalar records; no array/data/model reads."""
import csv, datetime, hashlib, json, math, shutil, time
from pathlib import Path

START = time.monotonic()
OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
EXP = ROOT / 'experiment_line_20261011/round4'
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
def write(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')
control = ROOT / 'research/continuous_20261012'
assert read(control/'CONTROL.json')['mode'] == 'active'
assert not any((control/n).exists() for n in ('STOP', 'STOP.json'))
manifest = read(EXP/'FINAL_MANIFEST.json')
names = ['REPORT.md','PROTOCOL.md','COMPUTE_LEDGER.json','EVALUATION_LOCK.json',
         'TEST_EXPOSURE_HISTORY.json','results/analysis/summary.json',
         'results/analysis/seed_records.json','results/analysis/seed_metrics.csv',
         'results/analysis/scenarios.json','results/analysis/completion.json',
         'review/RESULT_REVIEW_BINDING.json','review/RESULT_REVIEW.md',
         'review/REPORT_PRESENTATION_REVIEW.json','review/ALL_STAGE_AUDIT.json',
         'review/TEST_AUDIT.json','review/TEST_AUDIT_RUN.json','review/EVALUATION_LOCK_AUDIT.json',
         'code/analyze.py','results/select_fixed/completion.json']
bindings = []
for n in names:
    p=EXP/n; relative=str(p.relative_to(ROOT)); digest=sha(p)
    assert manifest['files'][relative] == digest, relative
    q=OUT/'snapshots'/n; q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
    bindings.append(dict(path=relative,sha256=digest,bytes=p.stat().st_size,
                         snapshot=str(q.relative_to(OUT))))
p=EXP/'FINAL_MANIFEST.json';q=OUT/'snapshots/FINAL_MANIFEST.json';shutil.copyfile(p,q)
bindings.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size,
                     snapshot=str(q.relative_to(OUT)),role='immutable root manifest, selected entries only rechecked'))
S=read(EXP/'results/analysis/summary.json');records=read(EXP/'results/analysis/seed_records.json')
scenarios=read(EXP/'results/analysis/scenarios.json');ledger=read(EXP/'COMPUTE_LEDGER.json')
rows=list(csv.DictReader((EXP/'results/analysis/seed_metrics.csv').open()))
seeds=list(range(20114200,20114208)); labels=list(S['methods'])
by={(r['label'],int(r['seed'])):r for r in rows}
assert len(rows)==len(by)==56 and len(records)==46 and len(labels)==7
assert set(by)=={(a,s) for a in labels for s in seeds}
stems={r['stem']:r for r in records};assert len(stems)==46
def close(a,b):
    assert math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12),(a,b)
for row in rows:
    rec=stems[row['stem']];assert row['label'] in rec['labels']
    for key in ('width','params','fit_work','selected_epoch','terminal_epoch','terminal_width','gate_calls','gate_rows'):
        assert int(row[key])==rec[key],(row['stem'],key)
    for key in ('ce','accuracy'):
        close(float(row[key]),rec['probability'][key])
    assert rec['params']==43*rec['width']+6 and rec['terminal_params']==43*rec['terminal_width']+6
    assert rec['terminal_epoch']==120 and rec['selected_epoch'] in range(0,121,5)
    assert rec['fit_work']==rec['learner_work']+rec['outer_development_work']
def values(label,key):return [float(by[label,s][key]) for s in seeds]
def mean(values):return math.fsum(values)/len(values)
def contrast(left,right,key):
    diffs=[a-b for a,b in zip(values(left,key),values(right,key))]
    avg=mean(diffs);sd=math.sqrt(math.fsum((x-avg)**2 for x in diffs)/7)
    se=sd/math.sqrt(8);critical=2.364624251592784;half=critical*se
    return dict(n=8,df=7,mean=avg,sd=sd,se=se,critical=critical,
                lower=avg-half,upper=avg+half,seed_values=diffs,
                critical_source='frozen two-sided95% t(7) constant; no newly fitted distribution')
contrasts={}
for name,old in [('primary',S['primary'])]+list(S['secondary'].items()):
    result={key:contrast(old['left'],old['right'],key) for key in ('ce','accuracy')}
    ratio=mean(values(old['left'],'fit_work'))/mean(values(old['right'],'fit_work'))
    close(ratio,old['work_ratio_of_means'])
    for key in ('ce','accuracy'):
        for field in ('mean','sd','se','lower','upper'):close(result[key][field],old[key][field])
    result.update(left=old['left'],right=old['right'],work_ratio_of_means=ratio)
    contrasts[name]=result
methods={}
for label in labels:
    m={k:mean(values(label,k)) for k in ('ce','accuracy','width','params','fit_work','terminal_width','gate_calls')}
    for k in ('ce','accuracy'):close(m[k],S['methods'][label]['probability_means'][k])
    for k in ('width','params','fit_work','terminal_width','gate_calls'):close(m[k],S['methods'][label]['means'][k])
    m['selected_epochs']=[int(by[label,s]['selected_epoch']) for s in seeds]
    m['selected_widths']=[int(by[label,s]['width']) for s in seeds]
    m['terminal_widths']=[int(by[label,s]['terminal_width']) for s in seeds]
    methods[label]=m
assert S['complete_failure_free_primary_cohort'] and S['failures']==[]
primary=contrasts['primary'];ratio=primary['work_ratio_of_means']
scratch_route=primary['ce']['upper']<=.005 and ratio<=.85
dynamic_route=primary['ce']['lower']>.005 and 1/ratio<=1.15
assert not scratch_route and not dynamic_route
assert S['primary']['classification']['outcome']=='unresolved_or_quality_cost_tradeoff'
assert sum(ledger['categories'].values())==ledger['partial_metered_subtotal']==540884530697
assert sum(x['work'] for x in ledger['stages'])==527967990994
assert sum(ledger['pretest_breakdown'].values())==527967990994
assert sum(x['trials'] for x in ledger['stages'])==190
assert ledger['unknown_cost_is_not_zero']
assert read(EXP/'EVALUATION_LOCK.json')['all_pretest_work']==527967990994
grid_selection_charge=12*30*math.ceil(math.log2(30))
assert grid_selection_charge==1800
assert sum(scenarios['fixed_hpo_by_width'][str(w)] for w in (8,12,16,24,32))+grid_selection_charge==scenarios['grid_hpo']
assert len(scenarios['fixed_hpo_by_width'])*216+grid_selection_charge==read(EXP/'results/select_fixed/completion.json')['selection_work']
assert sum(scenarios['fixed_hpo_by_width'][str(w)] for w in scenarios['requested_conditional_widths'])==scenarios['conditional_hpo_all_requested']
assert sum(scenarios['fixed_hpo_by_width'][str(w)] for w in scenarios['new_conditional_widths'])==scenarios['conditional_hpo_incremental_new']
scenario_results=[]
assert len(scenarios['scenarios'])==27
for row in scenarios['scenarios']:
    m=row['delivered_fits'];assert m in (1,10,100)
    if 'hpo_work' in row:expected=row['hpo_work']+m*row['mean_complete_fit_work']
    elif row['label']=='scratch_conservative_independent_discovery':
        expected=row['dynamic_tuning_work']+row['conditional_width_hpo_work']+m*(row['mean_dynamic_width_discovery_work']+row['mean_scratch_fit_work'])
    else:expected=row['incremental_conditional_width_hpo_work']+m*row['mean_scratch_fit_work']
    close(expected,row['total_work']);scenario_results.append(dict(label=row['label'],M=m,recomputed_total=expected))
exposure=read(EXP/'TEST_EXPOSURE_HISTORY.json')
assert exposure['completed_raw_test_decodes']==sum(x['raw_test_decode_count'] for x in exposure['events'])==2
assert exposure['current_status']=='exposed'
review=read(EXP/'review/RESULT_REVIEW_BINDING.json')
assert review['evaluation_lock_sha256']==sha(EXP/'EVALUATION_LOCK.json')
selected_review_bindings=[]
for n,digest in review['files'].items():
    if n in names:
        assert sha(EXP/n)==digest;selected_review_bindings.append(n)
assert read(EXP/'review/REPORT_PRESENTATION_REVIEW.json')['report_sha256']==sha(EXP/'REPORT.md')
write('SCALAR_RECOMPUTATION.json',dict(passed=True,methods=methods,contrasts=contrasts,
      routes=dict(useful_scratch=scratch_route,useful_dynamic=dynamic_route),scenario_arithmetic=scenario_results,
      executed_fit_paths=190,final_labeled_records=56,final_checkpoint_paths=46,
      pretest_proxy=527967990994,partial_metered_subtotal=540884530697,
      no_grand_total_certified=True,selected_review_bindings_verified=selected_review_bindings,
      elapsed_seconds=time.monotonic()-START))
write('SOURCE_BINDINGS.json',dict(bindings=bindings,selected_manifest_entries_verified=len(names),
      full_old_manifest_reaudit=False,no_raw_or_prediction_arrays_read=True))
write('HISTORICAL_AUDIT.json',dict(passed=True,task_id='R04-F19-FAIR-CLAIM-AUDIT01',
      audited_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
      evidence_scope='Frozen scalar reports/seed aggregates/manifest/lock/review/ledger only; no new data, arrays, models, RNG or scientific validator executions.',
      source_bindings_sha256=sha(OUT/'SOURCE_BINDINGS.json'),scalar_result_sha256=sha(OUT/'SCALAR_RECOMPUTATION.json'),
      audit_script_sha256=sha(Path(__file__)),conclusion='No prespecified overall dynamic or conditional-scratch advantage; historical quality-cost tradeoff remains.',
      primary_scratch_minus_screened=primary,screened_minus_fixed16=contrasts['screened_minus_fixed16'],
      selected_size_versus_terminal='Allocated parameters43h+6 and selected restored checkpoints determine deployment size; selected and terminal widths differ for cached/grow_only. All120epochs remain charged.',
      new_candidate_distinction='Historical screened controller/HPO/schedules/cost instrumentation differ from current single-challenger candidate; no transfer of old outcomes to E14.',
      fairness_limits=['Fixed16 uses prior-development selected cosine; screened .003constant; scratch per-width tuning differs.',
        'Same fit/gate labels but screened309 mean gate-loss calls versus fixed/scratch25; adaptive information differs.',
        'Eight optimizer seeds on one fixed dataset/split, not independent tasks; rows/units do not enlarge n.',
        'All secondary comparisons descriptive, no favorable comparator/metric replaces primaryCE.',
        'One-off/M10/M100 scenarios reuse known width pool; overlapping scenarios cannot be added to actual study totals.',
        'Conditional scratch excludes paid architecture discovery; discover-then-refit includes it.',
        'Partial metered subtotal540884530697 is not complete research cost; prior development/hash/IO/audit overhead remains unknown.',
        'Historic timing endpoints and instrumentation differ; operation proxy is not walltime or hardwareFLOPs.',
        'Landsat test already exposed by two original raw decodes; this audit adds zero; no newseed/split restores pristine status.'],
      independent_original_credit=0,new_model_runs=0,new_rng_runs=0,new_raw_test_reads=0,
      numerical_execution_admission=False))
print(json.dumps({'passed':True,'primary_mean':primary['ce']['mean'],'interval':[primary['ce']['lower'],primary['ce']['upper']],
      'scratch_screened_fit_ratio':ratio,'scenario_checks':len(scenario_results),'selected_bindings':len(bindings),'seconds':time.monotonic()-START}))
