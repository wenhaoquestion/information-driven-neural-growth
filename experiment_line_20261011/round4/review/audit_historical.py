"""Independent historical diagnostics reconstruction; never access official tests."""
import os
for k in ['OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
import hashlib,json,math,pathlib,time
import numpy as np
ROOT=pathlib.Path(__file__).resolve().parents[1];LINE=ROOT.parent;D=ROOT/'historical_diagnostics';RAW=D/'raw';CONTROL=LINE.parent/'research/continuous_20261012'
def read(p):
 p=pathlib.Path(p);assert p.suffix!='.tes' and p.name!='test_metrics.json';return json.loads(p.read_text())
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def guard():assert not (CONTROL/'STOP.json').exists() and read(CONTROL/'CONTROL.json')['mode']=='active'
def params(h,d=16,c=10):return (d+c+1)*h+c
def byte(h):return 32*params(h)+16*h
def lwork(h,n):return 2*n*(16*h+h*10)+2*n*h+n*10
def cwork(h,n):return lwork(h,n)+n*(5*10+4)
def copywork(h,k):return 4*(byte(h)+byte(k))//8
def trainwork(h,n):return 3*(2*n*(16*h+h*10)+n*(5*h+50))+30*params(h)+4*n
def phash(s):return hashlib.sha256(b''.join(np.ascontiguousarray(s[k]).tobytes() for k in sorted(s))).hexdigest()
def getp(f):return {k:f['p_'+k].copy() for k in ['w','b','v','c']}
def remove(p,j):return {'w':np.delete(p['w'],j,axis=1),'b':np.delete(p['b'],j),'v':np.delete(p['v'],j,axis=0),'c':p['c']}
def predict(p,x,y):
 z=np.tanh(x@p['w']+p['b'])@p['v']+p['c'];shift=z-z.max(1,keepdims=True);e=np.exp(shift);pr=e/e.sum(1,keepdims=True);loss=np.log(e.sum(1))-shift[np.arange(len(y)),y];correct=z.argmax(1)==y
 return z,pr,loss,correct
def stats(p,x,y):
 z,pr,loss,correct=predict(p,x,y);n=len(y);conf=pr.max(1);br=((pr-np.eye(10)[y])**2).sum(1);order=np.sort(z,axis=1);pm=order[:,-1]-order[:,-2];other=z.copy();other[np.arange(n),y]=-np.inf;tm=z[np.arange(n),y]-other.max(1);bins=np.minimum((conf*10).astype(int),9)
 reliability=[]
 for i in range(10):
  sel=bins==i;cnt=int(sel.sum());reliability.append({'bin':i,'lower':i/10,'upper':(i+1)/10,'count':cnt,'accuracy':float(correct[sel].mean()) if cnt else None,'confidence':float(conf[sel].mean()) if cnt else None,'ce':float(loss[sel].mean()) if cnt else None})
 out={'n':n,'ce':float(loss.mean()),'accuracy':float(correct.mean()),'brier':float(br.mean()),'confidence':float(conf.mean()),'predicted_logit_margin':float(pm.mean()),'true_logit_margin':float(tm.mean()),'ece_10':sum(b['count']/n*abs(b['accuracy']-b['confidence']) for b in reliability if b['count']),'reliability':reliability}
 for name,sel in [('correct',correct),('error',~correct)]:out[name]={'count':int(sel.sum()),'ce':float(loss[sel].mean()) if sel.any() else None,'confidence':float(conf[sel].mean()) if sel.any() else None,'mean_true_logit_margin':float(tm[sel].mean()) if sel.any() else None}
 arrays={'logits':z,'probabilities':pr,'ce':loss,'correct':correct,'confidence':conf,'brier':br,'predicted_logit_margin':pm,'true_logit_margin':tm,'labels':y}
 return out,arrays
guard();tic=time.perf_counter();freeze=read(RAW/'freeze.json')
for group in ['sources','input_hashes']:
 for p,h in freeze[group].items():assert sha(p)==h
split=read(LINE/'round2/configs/pendigits_split.json');raw=np.loadtxt(LINE/'round2/data_provenance/pendigits.tra',delimiter=',');x=raw[:,:-1]/100;y=raw[:,-1].astype(int);fit=(x[split['parts'][0]],y[split['parts'][0]]);dev=(x[split['parts'][2]],y[split['parts'][2]])
cohort={z['id']:z for z in freeze['cohort']};assert len(cohort)==48 and sum(len(z['labels']) for z in cohort.values())==64
actual_labels={(label,z['seed']) for z in cohort.values() for label in z['labels']};assert actual_labels=={(label,seed) for label in ['screened','cached','grow_only','scratch_screened','scratch_cached','scratch_grow_only','fixed16','grid_primary'] for seed in range(20112200,20112208)}
rows=read(RAW/'forward_records.json');assert len(rows)==48;deletions=0;maxerr=0;work={};survival={}
for r in rows:
 guard();row=cohort[r['id']];run=read(row['run']);assert sha(row['run'])==row['run_sha256'] and sha(row['model'])==row['model_sha256']
 with np.load(row['model']) as f:p=getp(f);ids=f['ids'].copy();born=f['born'].copy()
 h=len(p['b']);assert h==row['width']==r['width'];assert phash(p)==r['model_parameter_sha256']==row['final_model_sha256']
 assert r['labels']==row['labels'] and r['allocated_params']==params(h) and r['nonzero_params']==sum(np.count_nonzero(v) for v in p.values())
 for name,data in [('fit',fit),('development',dev)]:
  s,arrays=stats(p,*data);assert s==r[name],(r['id'],name)
  if name=='development':
   with np.load(RAW/(r['id']+'_development_arrays.npz')) as saved:
    assert set(arrays)==set(saved.files)
    for key,value in arrays.items():assert np.array_equal(value,saved[key]),(r['id'],key)
 for key,v in r['development_minus_fit'].items():assert v==r['development'][key]-r['fit'][key]
 baseline=predict(p,*dev)[2];assert len(r['unit_ablations'])==h
 for j,z in enumerate(r['unit_ablations']):
  deletions+=1;t=remove(p,j);_,_,loss,correct=predict(t,*dev);delta=float((loss-baseline).mean());maxerr=max(maxerr,abs(delta-z['delta_ce']))
  assert delta==z['delta_ce'] and float(loss.mean())==z['deleted_ce'] and float(correct.mean())==z['deleted_accuracy']
  assert z['index']==j and z['unit_id']==int(ids[j]) and z['born_event']==int(born[j]);assert phash(t)==z['deleted_model_sha256'];assert z['allocated_after']==params(h-1)
 # Independently reconstruct committed birth/death identities and conservation.
 initial=8 if row['dynamic'] else h;active=set(range(initial));units={i:[0,0,None,None] for i in active};new=dead=0
 for event in run.get('events',[]):
  chosen=next(v for v in event['candidates'] if v['order']==event['selected_order']);kind=chosen['kind'];changed=chosen['changed_ids']
  if kind=='grow':
   new+=len(changed)
   for j in changed:assert j not in units;units[j]=[event['event'],event['epoch'],None,None];active.add(j)
  elif kind=='delete':
   dead+=len(changed)
   for j in changed:assert j in active;active.remove(j);units[j][2:]=[event['event'],event['epoch']]
  assert len(active)==event['width_after']
 life=r['life_history'];assert initial+new-dead==h and life['accepted_new_units']==new and life['deleted_units']==dead and life['final_units']==h and active==set(ids)
 for u in life['units']:
  b,be,d,de=units[u['id']];assert [u['born_event'],u['born_selected_epoch'],u['death_event'],u['death_selected_epoch']]==[b,be,d,de];assert u['survives']==(u['id'] in active);assert u['lifetime_events']==(len(run.get('events',[])) if d is None else d)-b
 survival[r['id']]={'initial':initial,'births':new,'deaths':dead,'final':h}
 expected={}
 for name,data in [('fit',fit),('development',dev)]:
  n=len(data[1]);expected[name+'_forward_probability']=lwork(h,n)+50*n+3*n;expected[name+'_statistics']=120*n+4*n*10*4+50*n
 expected.update(removal_copy=h*copywork(h,h-1),unit_deletion_evaluation=h*cwork(h-1,1132),unit_difference_reduction=h*(2*1132+1))
 assert expected==r['cost']['work'] and sum(expected.values())==r['cost']['total_work']
 for k,v in expected.items():work[k]=work.get(k,0)+v
fc=read(RAW/'forward_completion.json');assert fc['models']==48 and fc['physical_unit_deletions']==deletions==812 and fc['cost']['work']==work and fc['cost']['total_work']==sum(work.values()) and not fc['failures']
recovery_checked=0;recovery_work={};missing=0
if (RAW/'recovery_completion.json').exists():
 recovery=read(RAW/'recovery_records.json');assert len(recovery)==4 and {r['id'] for r in recovery}==set(freeze['recovery_model_ids'])
 for r in recovery:
  guard();row=cohort[r['id']];h=row['width'];run=read(row['run']);pfile=np.load(row['model']);source=getp(pfile);source_loss=predict(source,*dev)[2];e0=row['end_epoch'];epoch_ids=[np.random.default_rng(np.random.SeedSequence([row['seed'],2,e])).permutation(5242) for e in [e0,e0+1]];flat=np.concatenate(epoch_ids);stream=hashlib.sha256(np.ascontiguousarray(flat).tobytes()).hexdigest();lossfile=np.load(RAW/(r['id']+'_recovery_losses.npz'))
  assert np.array_equal(source_loss,lossfile['source']) and stream==r['stream_sha256'] and r['absolute_epoch_streams']==[e0,e0+1]
  with np.load(RAW/(r['id']+'_recovery_stream.npz')) as saved:assert np.array_equal(saved['indices'],flat) and np.array_equal(saved['offsets'],np.cumsum([0]+[min(128,5242-i) for _ in range(2) for i in range(0,5242,128)]))
  expected={'source_evaluation':cwork(h,1132)};cont=None
  for branch in r['branches']:
   recovery_checked+=1;j=branch['unit_index'];hp=h if j is None else h-1;initial=source if j is None else remove(source,j);initial_loss=predict(initial,*dev)[2];assert phash(initial)==branch['initial_model_sha256']
   with np.load(RAW/(r['id']+'_'+branch['branch']+'_recovered.npz')) as f:
    p=getp(f);assert phash(p)==branch['final_model_sha256'];after=predict(p,*dev);assert int(f['step'])-int(pfile['step'])==82
    for key in ['w','b','v','c']:
     age=pfile['age_'+key]
     if j is not None and key!='c':age=np.delete(age,j,axis=1 if key=='w' else 0)
     assert np.array_equal(f['age_'+key],age+82)
    assert len(p['b'])==hp and sum(v.size for v in p.values())==branch['allocated_params']
   if j is None:cont=after[2]
   assert np.array_equal(lossfile[branch['branch']+'_before'],initial_loss) and np.array_equal(lossfile[branch['branch']+'_after'],after[2])
   assert branch['immediate_delta_ce']==float((initial_loss-source_loss).mean()) and branch['recovered_delta_ce']==float((after[2]-cont).mean())
   assert branch['before']=={'ce':float(initial_loss.mean()),'accuracy':float(predict(initial,*dev)[3].mean())} and branch['after']=={'ce':float(after[2].mean()),'accuracy':float(after[3].mean())}
   assert branch['updates']==82 and branch['stream_sha256']==stream and branch['terminal_lr']==row['terminal_lr']
   copy=copywork(h,hp);train=2*sum(trainwork(hp,min(128,5242-i)) for i in range(0,5242,128));evalwork=cwork(hp,1132);diff=2*1132+1
   assert branch['work']==copy+train+2*evalwork+diff
   for k,v in {('continuation_copy' if j is None else 'removal_copy'):copy,('continuation_refit' if j is None else 'deletion_refit'):train,'branch_before_evaluation':evalwork,'branch_after_evaluation':evalwork,'recovery_difference_reduction':diff}.items():expected[k]=expected.get(k,0)+v
   missing+=diff
  expected.update(proposal=0,shadow=0);assert expected==r['cost']['work'] and sum(expected.values())==r['cost']['total_work']
  for k,v in expected.items():recovery_work[k]=recovery_work.get(k,0)+v
  pfile.close();lossfile.close()
 rc=read(RAW/'recovery_completion.json');assert recovery_checked==68==rc['branches'] and rc['cost']['work']==recovery_work and rc['cost']['total_work']==sum(recovery_work.values()) and not rc['failures']
correction_verified=False
if recovery_checked and (RAW/'accounting_addendum.json').exists():
 add=read(RAW/'accounting_addendum.json');assert add['missing_work']==missing and add['raw_recovery_work']==sum(recovery_work.values()) and add['corrected_recovery_work']==sum(recovery_work.values())+missing and add['corrected_combined_work']==sum(work.values())+sum(recovery_work.values())+missing
 byid={r['id']:r for r in recovery}
 for z in add['source_corrections']:
  r=byid[z['id']];assert z['branches']==len(r['branches']) and z['missing_immediate_difference_reduction']==len(r['branches'])*(2*1132+1) and z['raw_work']==r['cost']['total_work'] and z['corrected_work']==z['raw_work']+z['missing_immediate_difference_reduction']
 correction_verified=True
out={'frozen_source_and_input_hashes_match':True,'unique_saved_models':len(rows),'labelled_records':64,'probability_summary_sets_checked':2*len(rows),'development_array_sets_checked':len(rows),'physical_unit_deletions_checked':deletions,'max_immediate_delta_error':maxerr,'survival_conservation_checked':len(survival),'raw_forward_work_reconstructed':sum(work.values()),'recovery_branches_checked':recovery_checked,'raw_recovery_work_reconstructed':sum(recovery_work.values()),'missing_immediate_difference_reduction_work':missing,'accounting_addendum_verified':correction_verified,'corrected_combined_work':sum(work.values())+sum(recovery_work.values())+missing,'no_official_test_access':True,'review_seconds':time.perf_counter()-tic}
(ROOT/'review/historical_audit.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
