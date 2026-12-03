"""Independent round3 checkpoint, ledger, allocation and train-side selection audit."""
import os
for k in ['OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
import hashlib,json,math,pathlib
import numpy as np
ROOT=pathlib.Path(__file__).resolve().parents[1];OLD=ROOT.parent/'round2'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def pcount(h):return 27*h+10
def forward(h,n):return 2*n*(16*h+10*h)+n*(5*h+50)
def metric(h,n):return 2*forward(h,n)+43*n
def epoch_work(h):return sum(3*forward(h,min(128,5242-i))+30*pcount(h)+4*min(128,5242-i) for i in range(0,5242,128))
def model_hash(p):return hashlib.sha256(b''.join(np.ascontiguousarray(p[k]).tobytes() for k in sorted(p))).hexdigest()
def metrics(p,x,y):
 z=np.tanh(x@p['w']+p['b'])@p['v']+p['c'];v=z-z.max(1,keepdims=True)
 return float((np.log(np.exp(v).sum(1))-v[np.arange(len(y)),y]).mean()),float(np.mean(z.argmax(1)==y))
def state(f,prefix=''):return {k:f[prefix+'p_'+k] for k in ['w','b','v','c']}
split=read(OLD/'configs/pendigits_split.json');raw=np.loadtxt(OLD/'data_provenance/pendigits.tra',delimiter=',');ids=split['parts'][2];x=raw[ids,:-1]/100;y=raw[ids,-1].astype(int)
assert sha(OLD/'data_provenance/pendigits.tra')==split['source_sha256']
assert len(set(sum(split['parts'],[])))==7494 and sum(map(len,split['parts']))==7494
stream={};checked=0;checkpoints=0;stages={};max_ce_error=0;max_accuracy_error=0;resumed=0
for folder in sorted((ROOT/'results').iterdir()):
 if not folder.is_dir() or not (folder/'completion.json').exists():continue
 freeze=read(folder/'freeze.json');completion=read(folder/'completion.json');rows=read(folder/'summary.json')
 assert sha(ROOT/'PROTOCOL.md')==freeze['protocol_sha256'];assert sha(OLD/'configs/pendigits_split.json')==freeze['split_sha256']
 for i,(p,h) in enumerate(freeze['sources'].items()):
  snapshot=folder/'sources'/f'{i}_{pathlib.Path(p).name}'
  assert sha(snapshot)==h
  if sha(pathlib.Path(p))!=h:
   assert folder.name=='smoke' and pathlib.Path(p).name=='study.py'
   assert snapshot.read_text().replace("OLD/'stage_a/code/cached_rank.py']", "OLD/'stage_a/code/cached_rank.py',OLD/'stage_a/code/adaptive_original.py']")==pathlib.Path(p).read_text()
 stage_work=0
 for r in rows:
  checked+=1;p=folder/(r['stem']+'.json');assert read(p)==r
  c=r['config'];h=c['width'];seed=r['seed'];begin,end=r['begin_epoch'],r['end_epoch'];assert len(r['epochs'])==end
  epoch_cost=epoch_work(h);assert r['cost']['work']['fit']==end*epoch_cost
  assert r['cost']['work']['initialization']==8*pcount(h)
  assert r['cost']['work']['development_checkpoint']==len(r['history'])*metric(h,1132)
  expected=sum(r['cost']['work'].values());assert expected==r['cost']['total_work']
  assert r['cost']['example_visits']['fit']==end*5242
  assert r['cost']['example_visits']['development_checkpoint']==2*1132*len(r['history'])
  assert set(r['cost']['work'])=={'initialization','fit','development_checkpoint'}
  for e in r['epochs']:
   i=e['epoch']-1;expected_lr=c['lr'] if c['schedule']=='constant' else c['lr']*(.1+.9*(1+math.cos(math.pi*i/119))/2)
   assert e['lr']==expected_lr and e['work']==epoch_cost and e['updates']==41
   key=(seed,i)
   if key not in stream:stream[key]=digest(np.random.default_rng(np.random.SeedSequence([seed,2,i])).permutation(5242))
   assert e['stream_sha256']==stream[key]
  with np.load(folder/(r['stem']+'.npz')) as f, np.load(folder/(r['stem']+'_checkpoints.npz')) as cp:
   pstate=state(f);assert pstate['w'].shape==(16,h) and pstate['v'].shape==(h,10) and pstate['b'].shape==(h,) and pstate['c'].shape==(10,)
   assert pcount(h)==r['allocated_params']==sum(v.size for v in pstate.values())
   assert sum(np.count_nonzero(v) for v in pstate.values())==r['nonzero_params']
   assert model_hash(pstate)==r['final_model_sha256'];assert r['state_bytes']==32*pcount(h)+16*h
   assert r['dense_forward_proxy_per_row']==forward(h,1)
   assert int(f['step'])==r['step']==41*end and int(f['next_id'])==h
   assert np.array_equal(f['ids'],np.arange(h)) and not np.any(f['born'])
   for group in ['p','m','v','age']:
    for k,v in pstate.items():
     assert f[group+'_'+k].shape==v.shape and np.isfinite(f[group+'_'+k]).all()
     if group=='age':assert np.all(f[group+'_'+k]==41*end)
   for hist in r['history']:
    checkpoints+=1;e=hist['epoch'];prefix=f'e{e}_';sp=state(cp,prefix);ce,acc=metrics(sp,x,y)
    ceerr=abs(ce-hist['ce']);ae=abs(acc-hist['accuracy']);max_ce_error=max(max_ce_error,ceerr);max_accuracy_error=max(max_accuracy_error,ae)
    assert ceerr<1e-12 and ae==0 and model_hash(sp)==hist['model_sha256']
    assert hist['total_work']==8*pcount(h)+e*epoch_cost+sum(v['epoch']<=e for v in r['history'])*metric(h,1132)
   for k in f.files:assert np.array_equal(f[k],cp[f'e{end}_{k}'])
  if r['previous']:
   resumed+=1;oldpath=pathlib.Path(r['previous']);old=read(oldpath);assert old['end_epoch']==begin
   assert old['config']==c and old['seed']==seed
   assert old['final_model_sha256']==r['initial_model_sha256']
   assert r['epochs'][:begin]==old['epochs'] and r['history'][:len(old['history'])]==old['history']
   assert r['segment_work']==expected-old['cost']['total_work']
   with np.load(oldpath.with_name(oldpath.stem+'_checkpoints.npz')) as oldcp,np.load(folder/(r['stem']+'_checkpoints.npz')) as cp:
    for k in oldcp.files:assert np.array_equal(oldcp[k],cp[k])
  else:assert begin==0 and r['segment_work']==expected
  stage_work+=r['segment_work']
 assert completion['executed_segments']==len(rows) and completion['executed_work']==stage_work+completion['selection_work'] and not completion['failures']
 stages[folder.name]={'segments':len(rows),'work':completion['executed_work'],'seconds':completion['seconds']}
# Explicit reconstruct Q2 initial pair ranking, all promotions, paired candidate CE and decisions.
bfolder=ROOT/'results/budget_search'
if (bfolder/'completion.json').exists():
 rows=read(bfolder/'summary.json');d=read(bfolder/'search_decisions.json');initial={}
 for r in rows:
  if r['end_epoch']==30:initial.setdefault((r['width'],r['config']['lr']),[]).append(r)
 assert set(initial)=={(h,lr) for h in [8,12,16,24,32] for lr in [.003,.01,.03]}
 assert all(sorted(r['seed'] for r in pair)==[20112100,20112101] for pair in initial.values())
 ranked=sorted(initial,key=lambda k:(np.mean([r['history'][-1]['ce'] for r in initial[k]]),k))
 assert d['initial_ranking']==list(map(list,ranked)) and d['survivors']==list(map(list,ranked[:2]))
 used=sum(r['segment_work'] for r in rows if r['end_epoch']==30);latest={k:30 for k in initial};offset=0
 for end in [60,90,120]:
  for h,lr in ranked[:2]:
   req=2*(30*epoch_work(h)+metric(h,1132));ok=latest[(h,lr)]==end-30 and used+req<=22309159085-100000
   z=d['promotions'][offset];offset+=1
   assert z=={'config_key':[h,lr],'target':end,'required_work':req,'used_before':used,'affordable':ok}
   matches=[r for r in rows if r['width']==h and r['config']['lr']==lr and r['end_epoch']==end]
   assert len(matches)==(2 if ok else 0)
   if ok:used+=req;latest[(h,lr)]=end
 candidates=[]
 for key,end in latest.items():
  pair=[r for r in rows if (r['width'],r['config']['lr'])==key and r['end_epoch']==end]
  for i,hist in enumerate(pair[0]['history']):candidates.append({'config':pair[0]['config'],'epoch':hist['epoch'],'mean_development_ce':float(np.mean([r['history'][i]['ce'] for r in pair])),'source_stems':[r['stem'] for r in pair]})
 assert candidates==d['candidates'];best=min(candidates,key=lambda v:(v['mean_development_ce'],v['config']['width'],v['epoch'],v['config']['lr']))
 compact=min([v for v in candidates if v['mean_development_ce']<=best['mean_development_ce']+.005],key=lambda v:(v['config']['width'],v['mean_development_ce'],v['epoch'],v['config']['lr']))
 assert d['primary']==compact and d['secondary']==best
 assert d['selection_work']==6*15*4+12*len(candidates)*math.ceil(math.log2(len(candidates)))
 assert d['unused_budget']==22309159085-used-d['selection_work']
# Reconstruct Q1 global checkpoint/config choices independently.
selection_path=ROOT/'selections.json'
if selection_path.exists():
 chosen=read(selection_path);rows=read(ROOT/'results/scratch_tuning/summary.json');assert len(rows)==72
 for h in [13,14,15,16,17,20]:
  options=[]
  for lr in [.003,.01,.03]:
   for schedule in ['constant','cosine']:
    pair=[r for r in rows if r['width']==h and r['config']['lr']==lr and r['config']['schedule']==schedule]
    assert sorted(r['seed'] for r in pair)==[20112100,20112101]
    for i,hist in enumerate(pair[0]['history']):options.append({'config':pair[0]['config'],'epoch':hist['epoch'],'mean_development_ce':float(np.mean([r['history'][i]['ce'] for r in pair])),'source_stems':[r['stem'] for r in pair]})
  best=min(options,key=lambda v:(v['mean_development_ce'],v['epoch'],v['config']['lr'],v['config']['schedule']))
  result=chosen['same_width'][str(h)];assert result['options']==options and result['selected']==best
  assert result['tuning_work']==sum(r['segment_work'] for r in rows if r['width']==h)
 assert chosen['grid_primary']==d['primary'] and chosen['grid_secondary']==d['secondary']
 assert chosen['scratch_tuning_selection_work']==8640
# Pilot aliases must use exact frozen choices and explicit dynamic width dependencies.
pilotfreeze=ROOT/'results/pilot/freeze.json'
if pilotfreeze.exists() and (pilotfreeze.parent/'completion.json').exists():
 pf=read(pilotfreeze);pilot=read(pilotfreeze.parent/'summary.json');by_stem={r['stem']:r for r in pilot};seen=set()
 assert len(pf['requests'])==48 and len(by_stem)==pf['unique_models']
 assert pf['selections_sha256']==sha(ROOT/'selections.json')
 for alias in pf['requests']:
  label,seed=alias['label'],alias['seed'];assert (label,seed) not in seen;seen.add((label,seed));r=by_stem[alias['stem']]
  assert r['seed']==seed and seed in range(20112200,20112208)
  if label.startswith('scratch_'):
   arm=label[len('scratch_'):];assert arm in ['cached','screened','grow_only'];dep=alias['width_dependency'];archive=pathlib.Path(dep['run']);old=read(archive)
   assert sha(archive)==dep['sha256'] and old['arm']==arm and old['seed']==seed
   assert dep['width']==old['width']==r['width'] and dep['discovery_work']==old['cost']['total_work']+old['development_evaluation']['work']
   choice=chosen['same_width'][str(old['width'])]['selected']
  elif label=='fixed16':choice=chosen['same_width']['16']['selected'];assert alias['width_dependency'] is None
  else:assert label in ['grid_primary','grid_secondary'];choice=chosen[label];assert alias['width_dependency'] is None
  assert r['config']==choice['config'] and r['end_epoch']==choice['epoch']
 assert seen=={(label,seed) for label in ['scratch_cached','scratch_screened','scratch_grow_only','fixed16','grid_primary','grid_secondary'] for seed in range(20112200,20112208)}
 assert set(by_stem)=={z['stem'] for z in pf['requests']}
# Source/input/model locks are inspected if present, without accessing official test arrays.
lockfile=ROOT/'results/pilot/evaluation_lock.json'
if lockfile.exists():
 lock=read(lockfile)
 for name,h in lock['files'].items():assert sha(lockfile.parent/name)==h
 for p,h in lock['sources'].items():assert sha(pathlib.Path(p))==h
 assert sha(ROOT/'selections.json')==lock['selections_sha256'] and sha(ROOT/'PROTOCOL.md')==lock['protocol_sha256']
out={'records_checked':checked,'checkpoint_metrics_checked':checkpoints,'resumed_segments_checked':resumed,'max_development_ce_error':max_ce_error,'max_development_accuracy_error':max_accuracy_error,'stages':stages,'unique_epoch_streams_checked':len(stream),'test_data_read':False}
(ROOT/'review/training_audit.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
