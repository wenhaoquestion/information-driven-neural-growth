"""Independent read-only audit of frozen R04 training stages; no test reader.

Only already completed stages are accepted. Outputs are new files under review/.
No experimental numerical implementation is imported. All data access is the
training table plus archived fit/gate/dev records, state and stream arrays.
"""
import os
for key in ['OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[key]='1'
import sys,pathlib,json,hashlib,math,time,collections,argparse
sys.dont_write_bytecode=True
import numpy as np
from audit_lineage import lineage_evidence,verify_lock_lineage
ROOT=pathlib.Path(__file__).resolve().parents[1];PROJECT=ROOT.parents[1];CONTROL=PROJECT/'research/continuous_20261012'
STAGES=['tune_cached','tune_screened','tune_grow_only','tune_fixed','select_dynamic','pilot_dynamic','tune_conditional','select_fixed','pilot_fixed']
TUNE=[20114100,20114101];SEEDS=list(range(20114200,20114208));RATES=[.003,.01,.03];SCHEDULES=['constant','cosine'];GRID=[8,12,16,24,32]
N,NG,ND=3102,662,671

def guard():
 assert not (CONTROL/'STOP.json').exists(),'STOP'
 c=json.loads((CONTROL/'CONTROL.json').read_text());assert c['mode']=='active' and c['round']=='round04'
def safe(p):
 p=pathlib.Path(p);assert p.suffix not in ['.tes','.tst'] and 'evaluation' not in p.parts and 'analysis' not in p.parts,('held-out path forbidden in pretest audit',p);return p
def read(p):return json.loads(safe(p).read_text())
def sha(p):return hashlib.sha256(safe(p).read_bytes()).hexdigest()
def digest(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def eq(a,b):assert a==b,(a,b)
def close(a,b):assert abs(a-b)<1e-12,(a,b)
def P(h):return 43*h+6
def B(h):return 32*P(h)+16*h
def F(h,n):return n*(89*h+30)
def L(h,n):return F(h,n)+27*n
def E(h):return N*(267*h+94)+25*30*P(h)
def M(h,n):return 2*F(h,n)+27*n+8*n+3
def copywork(h,t):return (B(h)+B(t))//2+16

def state_hash(a):
 seq=[a[g+'_'+v] for g in ['p','m','v','age'] for v in ['b','c','v','w']]+[a[v] for v in ['ids','born','next_id','step']]
 return hashlib.sha256(b''.join(np.ascontiguousarray(v).tobytes() for v in seq)).hexdigest()
def model_hash(a):return hashlib.sha256(b''.join(np.ascontiguousarray(a['p_'+v]).tobytes() for v in ['b','c','v','w'])).hexdigest()
def canonical(a):
 out=hashlib.sha256()
 for name,v in sorted(a.items()):
  header=json.dumps([name,v.dtype.str,list(v.shape)],separators=(',',':')).encode();out.update(len(header).to_bytes(8,'big'));out.update(header);out.update(np.ascontiguousarray(v).tobytes())
 return out.hexdigest()
def load_arrays(path):
 with np.load(safe(path),allow_pickle=False) as f:return {n:f[n].copy() for n in f.files}
def state_at(cp,e):return {key[len(f'e{e}_'):]:val for key,val in cp.items() if key.startswith(f'e{e}_')}
def predict(a,x,y):
 h=np.tanh(x@a['p_w']+a['p_b']);z=h@a['p_v']+a['p_c'];v=z-z.max(1,keepdims=True);loss=np.log(np.exp(v).sum(1))-v[np.arange(len(y)),y]
 return loss,float((z.argmax(1)==y).mean())
def metric_proxy(h,n):return F(h,n)+27*n+n*8+3

def verify_signature():
 c=read(ROOT/'REVIEW_CLEARANCE.json');eq(c['decision'],'cleared');assert c['reviewer_role'] in ['theory','coordinator']
 eq(sha(PROJECT/c['review_artifact']),c['review_sha256']);eq(sha(PROJECT/c['reviewed_manifest_path']),c['reviewed_manifest_sha256'])
 sig=c['signature'];eq(read(PROJECT/c['reviewed_manifest_path'])['signature'],sig)
 for name,h in sig['sources'].items():eq(sha(PROJECT/name),h)
 eq(sha(ROOT/'PROTOCOL.md'),sig['protocol_sha256']);eq(sha(ROOT/'configs/satellite_split.json'),sig['split_sha256'])
 c['_independent_lineage']=lineage_evidence(ROOT,sig,read,sha)
 assert not list((ROOT/'results').glob('failure_*.json')) and not list((ROOT/'results').glob('*/partial_*.json'))
 return c

def data():
 split=read(ROOT/'configs/satellite_split.json');p=ROOT/'data_provenance/sat.trn';eq(sha(p),split['source_sha256'])
 raw=np.loadtxt(safe(p));y=np.array([split['labels'].index(int(v)) for v in raw[:,-1]]);x=(raw[:,:-1]-split['mean'])/split['std']
 eq([len(v) for v in split['parts']],[N,NG,ND]);eq(sorted(sum(split['parts'],[])),list(range(len(raw))))
 return tuple((x[v],y[v]) for v in split['parts'])

def rank_formula(h,e):
 sort=e*(2*N+1)+6*e*math.ceil(math.log2(max(2,e)))
 cache=2*N*42*h+N*5*h+N*6+27*N+e*(12*N+27*N)+sort+N*h+6*h+12*N*h+18*N+10+2*max(0,e-1)
 extra=(e+1)*33*N+sort
 legacy=F(h,N)+e*(F(h-1,N)+(B(h)+B(h-1))//2)
 return cache,legacy,extra

def audit_trial(r,d,arrays):
 guard();z=r['result'];c=r['request'];seed=r['seed'];arm=c['arm'];stem=r['stem'];model=d/(stem+'.npz');checkpoints=d/(stem+'_checkpoints.npz')
 eq(sha(model),r['state_file_sha256']);eq(sha(checkpoints),r['checkpoint_file_sha256']);a=load_arrays(model);cp=load_arrays(checkpoints)
 eq(z['terminal_epoch'],120);eq(z['output_classes'],6);eq(z['outer_development_access'],False);eq(z['test_access'],False);eq(z['config']['growth'],[4,5])
 hist=z['history'];eq([v['epoch'] for v in hist],list(range(0,121,5)));best=min(hist,key=lambda v:(v['ce'],v['epoch']));eq(z['selected_epoch'],best['epoch'])
 selected=state_at(cp,best['epoch']);eq(sorted(a),sorted(selected));assert all(np.array_equal(a[k],selected[k]) for k in a)
 eq(state_hash(a),z['final_state_sha256']);eq(model_hash(a),r['model_sha256']);eq(canonical(a),canonical(selected))
 expected=collections.defaultdict(int);queries=collections.defaultdict(lambda:collections.defaultdict(int));audit_work=0
 def add(k,v):expected[k]+=v
 def query(purpose,h,accuracy=False):
  q=queries[purpose];q['calls']+=1;q['rows']+=NG;q['forward_calls']+=2 if accuracy else 1;q['forward_rows']+=NG*(2 if accuracy else 1)
  add('checkpoint_gate' if accuracy else 'candidate_screen' if purpose=='screen_midpoint' else 'validation',L(h,NG)+(F(h,NG) if accuracy else 0))
  add('checkpoint_arithmetic' if accuracy else 'gate_loss_reduction',NG+1+(NG*7+2 if accuracy else 0))
 add('initialization',8*P(c['width']));add('epoch_stream_setup',120*(5*N+(1 if c['schedule']=='constant' else 12)))
 for row in hist:
  e=row['epoch'];b=state_at(cp,e);h=len(b['ids']);eq(row['width'],h);eq(row['params'],P(h));eq(int(b['step']),25*e);eq(row['step'],25*e)
  eq(state_hash(b),row['state_sha256']);eq(model_hash(b),row['model_sha256']);eq(row['state_bytes'],B(h)+16)
  eq(b['p_w'].shape,(36,h));eq(b['p_v'].shape,(h,6));eq(b['p_c'].shape,(6,));eq(b['ids'].tolist(),row['unit_ids']);eq(b['born'].tolist(),row['unit_birth_events'])
  age=np.array([25*(e if born==0 else e-(5*int(born)-2)) for born in b['born']]);assert np.all(age>=0)
  eq(b['age_b'].tolist(),age.tolist());assert np.array_equal(b['age_w'],np.broadcast_to(age,(36,h))) and np.array_equal(b['age_v'],np.broadcast_to(age[:,None],(h,6))) and np.all(b['age_c']==25*e)
  loss,acc=predict(b,*arrays[1]);audit_work+=metric_proxy(h,NG);assert np.array_equal(loss,row['gate_losses']);close(float(loss.mean()),row['ce']);close(acc,row['accuracy'])
  query('checkpoint',h,True);add('checkpoint_copy',copywork(h,h));add('checkpoint_selection',2)
 eq(z['terminal_state_sha256'],state_hash(state_at(cp,120)));eq(z['terminal_width'],hist[-1]['width']);eq(r['width'],best['width']);eq(r['params'],P(best['width']))
 eq(r['nonzero_params'],sum(int(np.count_nonzero(a['p_'+v])) for v in ['w','b','v','c']))
 for e,row in enumerate(z['epoch_streams']):
  eq(row['epoch'],e);ids=np.random.default_rng(np.random.SeedSequence([seed,2,e])).permutation(N);assert np.array_equal(cp[f'stream_e{e}_ids'],ids);eq(row['minibatch_sha256'],digest(ids));eq(row['batch_lengths'],[128]*24+[30])
  eta=c['lr'] if c['schedule']=='constant' else c['lr']*(.1+.9*(1+math.cos(math.pi*e/119))/2);eq(row['learning_rate'],eta)
 eq(len(z['epoch_streams']),120)
 if arm=='fixed':eq(z['events'],[]);add('fit',120*E(c['width']))
 else:
  eq(len(z['events']),24)
  for index,event in enumerate(z['events']):
   e=index+1;h=event['width_before'];eq(event['event'],e);eq(event['epoch'],5*e);eq(h,hist[index]['width']);eq(event['width_after'],hist[index+1]['width']);eq(event['start_step'],25*(5*e-2));eq(event['end_step'],125*e)
   add('fit',3*E(h));initial=event['screen']['midpoint'] if arm=='screened' else event['candidates'];final=event['candidates'];eq(initial[0]['kind'],'continue')
   amounts=sorted(set(min(v,5,48-h) for v in [4,8])-{0});eq([v['amount'] for v in initial if v['kind']=='grow'],amounts)
   if amounts:
    eq(event['proposal']['amounts'],amounts);eq(np.asarray(event['proposal']['outgoing_directions']).shape,(max(amounts),6));add('proposal',F(h,N)+2*N*36*6+10*6*6*36+4*6*max(amounts)**2)
   else:eq(event['proposal'],None)
   prior=hist[index];eligible=sum(e-v>=2 for v in prior['unit_birth_events']);counts=sorted(set(min(v,eligible,h-4) for v in [1,4])-{0}) if arm in ['cached','screened'] and h>4 else []
   eq([-v['amount'] for v in initial if v['kind']=='delete'],counts)
   eq(event['start_unit_ids'],prior['unit_ids'])
   if arm in ['cached','screened'] and h>4:
    rank=next(v for v in z['rank_diagnostics'] if v['event']==e);eq(rank['width'],h);eq(rank['eligible'],eligible)
    ranking=event['ablation_ranking'];eq(len(ranking),eligible);eq([(v['gain'],v['index'],v['id']) for v in ranking],sorted((v['gain'],v['index'],v['id']) for v in ranking))
    eq(sorted(v['id'] for v in ranking),sorted(uid for uid,born in zip(prior['unit_ids'],prior['unit_birth_events']) if e-born>=2))
   else:eq(event['ablation_ranking'],[])
   for row in initial:
    amount=row['amount'];changed=row['changed_ids'];ids=prior['unit_ids'];born=prior['unit_birth_events']
    if row['kind']=='grow':
     eq(changed,list(range(prior['next_id'],prior['next_id']+amount)));eq(row['unit_ids'],ids+changed);eq(row['unit_birth_events'],born+[e]*amount)
    elif row['kind']=='delete':
     eq(changed,[v['id'] for v in event['ablation_ranking'][:-amount]]);eq(row['unit_ids'],[v for v in ids if v not in changed]);eq(row['unit_birth_events'],[b for v,b in zip(ids,born) if v not in changed])
    else:eq(changed,[]);eq(row['unit_ids'],ids);eq(row['unit_birth_events'],born)
   for row in final:
    before=next(v for v in initial if v['order']==row['order']);eq(row['unit_ids'],before['unit_ids']);eq(row['unit_birth_events'],before['unit_birth_events'])
   for row in initial:
    t=row['width'];eq(t,h+row['amount']);eq(row['params'],P(t));add('structure_copy',copywork(h,t));query('candidate_initial',t)
    query('screen_midpoint' if arm=='screened' else 'candidate_final',t);epochs=1 if arm=='screened' else 2;eq(row['fit_work'],epochs*E(t));eq(row['updates'],25*epochs);add('branch_'+row['kind'],epochs*E(t))
    close(float(np.mean(row['initial_losses'])),row['initial_ce']);close(float(np.mean(row['losses'])),row['ce'])
   if arm=='screened':
    ranking=sorted(initial[1:],key=lambda v:(v['ce']+.001*v['width'],v['width'],v['order']));survivors=[0]+[v['order'] for v in ranking[:1]];eq(event['screen']['survivor_orders'],survivors);eq(event['screen']['ranking_orders'],[v['order'] for v in ranking]);eq([v['order'] for v in final],sorted(survivors));m=len(ranking);add('screening_selection',3*m+6*m*math.ceil(math.log2(max(2,m))))
    for row in final:query('candidate_final',row['width']);add('branch_'+row['kind'],E(row['width']));eq(row['fit_work'],2*E(row['width']));eq(row['updates'],50)
   base=np.array(final[0]['losses']);ok=[]
   for row in final:
    gain=base-np.array(row['losses']);mean=float(gain.mean());se=float(gain.std(ddof=1)/math.sqrt(NG));valid=row['kind']=='continue' or row['kind']=='grow' and mean>.002+.5*se or row['kind']=='delete' and -mean<=.002
    eq(row['eligible'],valid);close(mean,row['mean_gain']);close(se,row['empirical_se']);eq(row['score'],float(np.mean(row['losses']))+.001*row['width'])
    eq(row['refit_epochs'],[5*e-2,5*e-1]);eq(row['learning_rates'],[z['epoch_streams'][q]['learning_rate'] for q in row['refit_epochs']]);eq(row['epoch_minibatch_sha256'],[z['epoch_streams'][q]['minibatch_sha256'] for q in row['refit_epochs']])
    if valid:ok.append(row)
   winner=min(ok,key=lambda v:(v['score'],v['width'],v['order']));eq(event['selected_order'],winner['order']);eq(event['action'],winner['kind']);eq(event['end_unit_ids'],winner['unit_ids']);eq(winner['state_sha256'],hist[index+1]['state_sha256'])
   m=len(final);add('candidate_selection',m*(6*NG+14)+3*max(0,m-1))
  for rank in z['rank_diagnostics']:
   h,e=rank['width'],rank['eligible'];cache,legacy,extra=rank_formula(h,e);eq(rank['cached_work'],cache);eq(rank['original_common_work'],legacy+extra);add('ablation',cache)
   if rank['fallback_work']:eq(rank['fallback_work'],legacy+extra);add('ablation',legacy);add('ablation_common_correction',extra)
   eq(rank['common_work'],cache+rank['fallback_work'])
 add('selected_restore_copy',copywork(r['width'],r['width']))
 eq(dict(expected),z['cost']['work']);eq(sum(expected.values()),z['cost']['total_work'])
 eq({p:dict(v) for p,v in queries.items()},z['gate_queries']['by_purpose'])
 for key in ['calls','rows','forward_calls','forward_rows']:eq(sum(v[key] for v in queries.values()),z['gate_queries'][key])
 loss,acc=predict(a,*arrays[2]);audit_work+=metric_proxy(r['width'],ND);close(float(loss.mean()),r['development']['ce']);close(acc,r['development']['accuracy'])
 eq(r['development_work'],M(r['width'],ND));eq(r['segment_work'],sum(expected.values())+r['development_work'])
 nonstruct={'fit','initialization','checkpoint_gate','checkpoint_arithmetic','checkpoint_copy','checkpoint_selection','selected_restore_copy','epoch_stream_setup'};eq(z['structural_work'],sum(v for k,v in expected.items() if k not in nonstruct))
 return {'stem':stem,'parameter_sha256':model_hash(a),'canonical_full_state_sha256':canonical(a),'selected_epoch':best['epoch'],'width':r['width'],'reconstructed_work':r['segment_work'],'audit_forward_proxy_work':audit_work,'checkpoints':len(hist),'rank_fallbacks':sum(v['fallback_work']>0 for v in z['rank_diagnostics'])}

def config(arm,lr,sch,h=8):return {'arm':arm,'lr':lr,'schedule':sch,'width':h}
def ident(c,seed):return f"{c['arm']}_h{c['width']}_lr{c['lr']}_{c['schedule']}_s{seed}"
def audit_stage(stage,clearance,arrays,reuse_prior=False):
 d=ROOT/'results'/stage;comp=read(d/'completion.json');freeze=read(d/'freeze.json');eq(freeze['signature'],clearance['_independent_lineage']['stage_signatures'][stage]);eq(freeze['stage'],stage)
 eq(set(p.name for p in d.iterdir() if p.is_file()),set(comp['files'])|{'completion.json'})
 for name,h in comp['files'].items():eq(sha(d/name),h)
 rows=read(d/'summary.json');eq(len(rows),comp['trials']);eq(comp['failures'],[])
 assert comp['batch_seconds_this_invocation']<=1800 and all(r['seconds']<=300 for r in rows)
 stage_bytes=sum(p.stat().st_size for p in d.rglob('*') if p.is_file());assert stage_bytes<=1024**3
 categories=collections.defaultdict(int)
 for r in rows:
  for name,value in r['result']['cost']['work'].items():categories[name]+=value
  categories['outer_development_scoring']+=r['development_work']
 categories['hyperparameter_selection']+=comp['selection_work'];eq(sum(categories.values()),comp['executed_work'])
 stage_metadata={'work_by_category':dict(categories),'seconds':comp['batch_seconds_this_invocation'],'artifact_bytes':stage_bytes,'maximum_trial_seconds':max((r['seconds'] for r in rows),default=0)}
 if 'requests' in freeze['metadata']:
  eq(sorted(r['stem'] for r in rows),sorted(ident(v['config'],v['seed']) for v in freeze['metadata']['requests']))
  requests={(ident(v['config'],v['seed'])):v for v in freeze['metadata']['requests']};eq(len(requests),len(rows))
  intents=read(d/'budget_reservations.json') if rows else [];eq([v['stem'] for v in intents],[r['stem'] for r in rows]);running=0
  bystem={r['stem']:r for r in rows}
  for intent in intents:
   r=bystem[intent['stem']];eq(intent['request'],r['request']);eq(intent['seed'],r['seed']);assert intent['affordable'];eq(intent['actual_stage_work_before'],running);assert running+intent['reserved_upper_work']<=intent['stage_cap'];assert intent['actual_total_work_before']+intent['reserved_upper_work']<=intent['total_cap'];assert 0<r['segment_work']<=intent['reserved_upper_work'];running+=r['segment_work']
  if stage.startswith('tune_'):
   widths=GRID if stage=='tune_fixed' else freeze['metadata']['new_widths'] if stage=='tune_conditional' else [8];arm='fixed' if stage in ['tune_fixed','tune_conditional'] else stage.removeprefix('tune_');expected=[ident(config(arm,lr,sch,h),seed) for h in widths for lr in RATES for sch in SCHEDULES for seed in TUNE];eq(sorted(bystem),sorted(expected))
  assert sum(r['segment_work'] for r in rows)<=comp['cap'];eq(comp['unused_budget'],comp['cap']-sum(r['segment_work'] for r in rows))
 else:
  intent=read(d/'selection_reservation.json');assert intent['affordable'];eq(intent['reserved_work'],comp['selection_work']);assert intent['actual_total_work_before']+intent['reserved_work']<=intent['cap']
 eq(comp['executed_work'],sum(r['segment_work'] for r in rows)+comp['selection_work'])
 prior_hashes={'tune_cached': 'f559f7179e6a8cfaa61201b9818e8d7e4886a75b809b9360fd8702706dc530c2', 'tune_screened': 'f5984c8f97ab1a3d78b2b62dc4d2b9a32e316b3ee29219db5b39d3a26be169ab', 'tune_grow_only': 'c25a6adcb919aea8b0df460442c273a4f2b6a6d91204f410e9b3bc42d7fd6178', 'tune_fixed': '8f233ab6e482de0f35e823a83539b2dba8ff86e0498cb436fd3bcb83c065f67f', 'pilot_dynamic': '5ed71be9d34e4b66f6dcae7086585fb84a58d860636711d30233bc90bdc7bcca'}
 if reuse_prior and stage in prior_hashes:
  p=ROOT/'review'/('audit_'+stage+'.json');eq(sha(p),prior_hashes[stage]);prior=read(p);eq(prior['status'],'passed');record=prior['stages'][0];eq(record['completion_sha256'],sha(d/'completion.json'));eq(record['executed_work'],comp['executed_work']);eq(record['trials'],len(rows));record['reused_prior_audit_sha256']=sha(p);record['prior_audit_forward_proxy_work']=record['audit_forward_proxy_work'];record['audit_forward_proxy_work']=0;record.update(stage_metadata);return record
 checks=[audit_trial(r,d,arrays) for r in rows]
 return {'stage':stage,'completion_sha256':sha(d/'completion.json'),'trials':len(rows),'executed_work':comp['executed_work'],'selection_work':comp['selection_work'],'checks':checks,'audit_forward_proxy_work':sum(v['audit_forward_proxy_work'] for v in checks)}|stage_metadata

def choices(rows,arm,h=None):
 out=[]
 for lr in RATES:
  for sch in SCHEDULES:
   pair=[r for r in rows if r['request']['arm']==arm and r['request']['lr']==lr and r['request']['schedule']==sch and (h is None or r['request']['width']==h)];eq(sorted(r['seed'] for r in pair),TUNE)
   out.append({'config':pair[0]['request'],'mean_development_ce':float(np.mean([r['development']['ce'] for r in pair])),'source_stems':[r['stem'] for r in pair],'tuning_trial_work':sum(r['segment_work'] for r in pair)})
 return sorted(out,key=lambda v:(v['mean_development_ce'],v['config']['lr'],v['config']['schedule']))

def audit_selections():
 trials={st:read(ROOT/'results'/st/'summary.json') for st in STAGES};dynsel=read(ROOT/'results/select_dynamic/selections.json')
 for arm in ['cached','screened','grow_only']:
  opts=choices(trials['tune_'+arm],arm);eq(dynsel[arm],{'selected':opts[0],'options':opts})
 pilot=trials['pilot_dynamic'];eq(sorted(r['stem'] for r in pilot),sorted(ident(dynsel[a]['selected']['config'],s) for a in ['cached','screened','grow_only'] for s in SEEDS))
 widths=sorted({r['width'] for r in pilot if r['request']['arm']=='screened'});meta=read(ROOT/'results/tune_conditional/freeze.json')['metadata'];eq(meta['requested_widths'],widths);eq(meta['new_widths'],sorted(set(widths)-set(GRID)));eq(meta['reused_widths'],sorted(set(widths)&set(GRID)))
 fixed=trials['tune_fixed']+trials['tune_conditional'];bywidth={str(h):{'selected':choices(fixed,'fixed',h)[0],'options':choices(fixed,'fixed',h)} for h in sorted({r['request']['width'] for r in fixed})}
 candidates=[v for h in GRID for v in bywidth[str(h)]['options']];best=min(candidates,key=lambda v:(v['mean_development_ce'],v['config']['width'],v['config']['lr'],v['config']['schedule']));compact=min([v for v in candidates if v['mean_development_ce']<=best['mean_development_ce']+.005],key=lambda v:(v['config']['width'],v['mean_development_ce'],v['config']['lr'],v['config']['schedule']))
 selection={'bywidth':bywidth,'grid_best':best,'grid_compact':compact,'fixed16':bywidth['16']['selected']};eq(read(ROOT/'results/select_fixed/selections.json'),selection)
 aliases=[]
 for seed in SEEDS:
  d=next(r for r in pilot if r['seed']==seed and r['request']['arm']=='screened')
  for label,v in [('scratch_same_width',bywidth[str(d['width'])]['selected']),('fixed16',selection['fixed16']),('grid_compact',compact),('grid_best',best)]:aliases.append({'label':label,'seed':seed,'stem':ident(v['config'],seed),'width_discovery_stem':d['stem'] if label=='scratch_same_width' else None})
 eq(read(ROOT/'results/pilot_fixed/freeze.json')['metadata']['aliases'],aliases);eq(sorted({v['stem'] for v in aliases}),sorted(r['stem'] for r in trials['pilot_fixed']))
 return {'dynamic_selected':{a:v['selected']['config'] for a,v in dynsel.items()},'fixed_selected':{label:selection[label]['config'] for label in ['fixed16','grid_compact','grid_best']},'screened_requested_widths':widths,'fixed_alias_count':len(aliases),'fixed_checkpoint_path_count':len(trials['pilot_fixed'])}

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--stage',choices=STAGES);parser.add_argument('--output',required=True);parser.add_argument('--reuse-prior-audits',action='store_true');args=parser.parse_args();guard();tic=time.perf_counter();out=ROOT/'review'/args.output;assert out.parent==ROOT/'review' and not out.exists()
 clearance=verify_signature();arrays=data();stages=[args.stage] if args.stage else STAGES;records=[audit_stage(st,clearance,arrays,args.reuse_prior_audits) for st in stages]
 result={'status':'passed','scope':'training-side only; no test reader','clearance_sha256':sha(ROOT/'REVIEW_CLEARANCE.json'),'stages':records,'audit_forward_proxy_work':sum(r['audit_forward_proxy_work'] for r in records),'audit_proxy_scope':'One stable-logit forward+CE/accuracy reduction per checkpoint and selected-state outer-development score; hashing, reductions of stored evidence, permutations and archive I/O excluded. No fit updates.','training_updates':0,'test_access':False}
 if not args.stage:
  cumulative=0;categories=collections.defaultdict(int)
  for stage in records:
   d=ROOT/'results'/stage['stage'];local=0
   if (d/'budget_reservations.json').exists():
    work={r['stem']:r['reconstructed_work'] for r in stage['checks']}
    for intent in read(d/'budget_reservations.json'):
     eq(intent['actual_total_work_before'],cumulative+local);local+=work[intent['stem']]
   else:eq(read(d/'selection_reservation.json')['actual_total_work_before'],cumulative)
   cumulative+=stage['executed_work']
   for name,value in stage['work_by_category'].items():categories[name]+=value
  assert cumulative<=1_500_000_000_000;eq(sum(categories.values()),cumulative);result['all_pretest_work']=cumulative;result['work_by_category']=dict(categories)
  result['retained_round4_artifact_bytes']=sum(p.stat().st_size for p in ROOT.rglob('*') if p.is_file());assert result['retained_round4_artifact_bytes']<=2*1024**3
  result['selections']=audit_selections();allchecks=[v for stage in records for v in stage['checks']];pilotchecks=[v for stage in records if stage['stage'].startswith('pilot_') for v in stage['checks']]
  result['identity_counts']={scope:{'checkpoint_paths':len(rows),'distinct_parameter_states':len({r['parameter_sha256'] for r in rows}),'distinct_full_states':len({r['canonical_full_state_sha256'] for r in rows})} for scope,rows in [('all_trials',allchecks),('pilot',pilotchecks)]}
  if (ROOT/'EVALUATION_LOCK.json').exists():
   lock=read(ROOT/'EVALUATION_LOCK.json');verify_lock_lineage(lock,clearance['_independent_lineage']);eq(lock['signature'],clearance['signature']);eq(lock['clearance_sha256'],sha(ROOT/'REVIEW_CLEARANCE.json'));eq(lock['test_sha256'],clearance['signature']['declared_test_sha256'])
   for name,h in lock['files'].items():eq(sha(ROOT/name),h)
   eq(lock['all_pretest_work'],sum(r['executed_work'] for r in records));result['evaluation_lock_sha256']=sha(ROOT/'EVALUATION_LOCK.json')
 result['seconds']=time.perf_counter()-tic;result['audit_script_sha256']=sha(__file__);result['independent_lineage_helper_sha256']=sha(ROOT/'review/audit_lineage.py');out.write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items() if k!='stages'},indent=2))
if __name__=='__main__':main()
