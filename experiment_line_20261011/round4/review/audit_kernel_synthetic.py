"""Small generated-data kernel audit; execute only in parent-approved test slot."""
import os
for k in ['OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
import sys,json,pathlib,hashlib,math,time
sys.dont_write_bytecode=True
import numpy as np
ROOT=pathlib.Path(__file__).resolve().parents[1];CONTROL=ROOT.parents[1]/'research/continuous_20261012';sys.path.insert(0,str(ROOT/'code'))
import kernel as k
assert not (CONTROL/'STOP.json').exists() and json.loads((CONTROL/'CONTROL.json').read_text())['mode']=='active'
def write(p,v):p.write_text(json.dumps(v,indent=2))
def digest(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def train_work(s,n):
 d,h=s['p']['w'].shape;c=len(s['p']['c']);p=(d+c+1)*h+c
 return 3*(2*n*(d*h+h*c)+n*(5*h+5*c))+30*p+4*n
rng=np.random.default_rng(20114998);x=rng.normal(0,.25,(129,36));y=np.zeros(129,dtype=int);xg=rng.normal(0,.25,(37,36));yg=np.full(37,5,dtype=int)
seed=20114990;lr=.01;epochs=10;dest=ROOT/'review/synthetic_kernel';dest.mkdir(exist_ok=False)
original_train=k.legacy.train;original_gradients=k.legacy.gradients;contexts={};gradient_queue=[];current_schedule=None;train_cost={};calls=0

def traced_gradients(s,xb,yb):
 global calls
 assert gradient_queue,'Unexpected gradient call'
 ex,ey=gradient_queue.pop(0);assert np.array_equal(xb,ex) and np.array_equal(yb,ey);calls+=1
 return original_gradients(s,xb,yb)
def traced_train(s,xf,yf,batches,eta,cfg,ledger,key='fit',cap=None):
 assert not gradient_queue;assert cap is None
 assert np.array_equal(xf,x) and np.array_equal(yf,y)
 e=s['step']//2;assert s['step']==2*e
 expected=np.random.default_rng(np.random.SeedSequence([seed,2,e])).permutation(129)
 assert np.array_equal(np.concatenate(batches),expected) and list(map(len,batches))==[128,1]
 target=lr if current_schedule=='constant' else lr*(.1+.9*(1+math.cos(math.pi*e/119))/2)
 assert eta==target
 gradient_queue.extend((x[idx],y[idx]) for idx in batches)
 cost=sum(train_work(s,len(idx)) for idx in batches);train_cost[key]=train_cost.get(key,0)+cost
 out=original_train(s,xf,yf,batches,eta,cfg,ledger,key,cap)
 assert not gradient_queue and out[0]==2
 return out
k.legacy.train=traced_train;k.legacy.gradients=traced_gradients;rows=[];tic=time.perf_counter();total_work=0;returned_early=0
try:
 for schedule in ['constant','cosine']:
  current_schedule=schedule
  for arm in ['fixed','cached','screened','grow_only']:
   assert not (CONTROL/'STOP.json').exists() and json.loads((CONTROL/'CONTROL.json').read_text())['mode']=='active'
   train_cost={};before_calls=calls
   r,s,cp=k.run(seed,arm,lr,schedule,x,y,xg,yg,initial_width=8,epochs=epochs)
   assert r['output_classes']==6 and r['config']['growth']==[4,5]
   assert s['p']['c'].shape==(6,) and s['p']['v'].shape[1]==6
   assert r['terminal_epoch']==epochs and r['terminal']['step']==20
   best=min(r['history'],key=lambda z:(z['ce'],z['epoch']));assert r['selected_epoch']==best['epoch']
   restored=k.load_checkpoint(cp,best['epoch']);assert k.full_state_digest(restored)==k.full_state_digest(s)==r['final_state_sha256']==best['state_sha256']
   assert r['selected_gate_ce']==best['ce'];returned_early+=r['selected_epoch']<epochs
   assert sorted(z['epoch'] for z in r['history'])==[0,5,10]
   for hist in r['history']:
    state=k.load_checkpoint(cp,hist['epoch']);z=np.tanh(xg@state['p']['w']+state['p']['b'])@state['p']['v']+state['p']['c'];shift=z-z.max(1,keepdims=True);loss=np.log(np.exp(shift).sum(1))-shift[np.arange(37),yg]
    assert np.array_equal(loss,np.asarray(hist['gate_losses'])) and float(loss.mean())==hist['ce'] and float((z.argmax(1)==yg).mean())==hist['accuracy']
   for e,row in enumerate(r['epoch_streams']):
    ids=np.random.default_rng(np.random.SeedSequence([seed,2,e])).permutation(129);assert np.array_equal(cp[f'stream_e{e}_ids'],ids) and row['minibatch_sha256']==digest(ids)
   for category,value in train_cost.items():assert r['cost']['work'][category]==value
   expected_queries={'checkpoint':3}
   for event in r['events']:
    e0=event['epoch']-2;rows_initial=event['screen']['midpoint'] if arm=='screened' else event['candidates']
    assert event['proposal']['amounts']==[4,5]
    assert np.asarray(event['proposal']['outgoing_directions']).shape==(5,6)
    expected_queries['candidate_initial']=expected_queries.get('candidate_initial',0)+len(rows_initial)
    if arm=='screened':expected_queries['screen_midpoint']=expected_queries.get('screen_midpoint',0)+len(rows_initial)
    expected_queries['candidate_final']=expected_queries.get('candidate_final',0)+len(event['candidates'])
    for row in rows_initial:
     if row['kind']=='grow':assert row['width']-event['width_before']==row['amount']==len(row['changed_ids']) and row['amount'] in [4,5]
    for row in event['candidates']:
     assert row['refit_epochs']==[e0,e0+1] and row['updates']==4
     expected=[lr if schedule=='constant' else lr*(.1+.9*(1+math.cos(math.pi*e/119))/2) for e in [e0,e0+1]]
     assert row['learning_rates']==expected
     assert row['epoch_minibatch_sha256']==[digest(cp[f'stream_e{e}_ids']) for e in [e0,e0+1]]
    cands=event['candidates'];base=np.asarray(cands[0]['losses']);eligible=[]
    for row in cands:
     loss=np.asarray(row['losses']);gain=base-loss;g=float(gain.mean());se=float(gain.std(ddof=1)/np.sqrt(len(gain)));kind=row['kind'];ok=kind=='continue' or kind=='grow' and g>.002+.5*se or kind=='delete' and -g<=.002
     score=float(loss.mean())+.001*row['width'];assert row['eligible']==ok and row['score']==score
     if ok:eligible.append(row)
    winner=min(eligible,key=lambda z:(z['score'],z['width'],z['order']));assert winner['order']==event['selected_order']
   assert set(expected_queries)==set(r['gate_queries']['by_purpose'])
   for purpose,n in expected_queries.items():
    q=r['gate_queries']['by_purpose'][purpose];assert q['calls']==n and q['rows']==37*n and q['forward_calls']==n*(2 if purpose=='checkpoint' else 1)
   assert r['gate_queries']['calls']==sum(expected_queries.values()) and r['gate_queries']['rows']==37*sum(expected_queries.values())
   assert r['cost']['total_work']==sum(r['cost']['work'].values());total_work+=r['cost']['total_work']
   stem=arm+'_'+schedule;write(dest/(stem+'.json'),r);np.savez_compressed(dest/(stem+'.npz'),**cp)
   rows.append({'arm':arm,'schedule':schedule,'selected_epoch':r['selected_epoch'],'terminal_epoch':r['terminal_epoch'],'actual_gradient_inputs_checked':calls-before_calls,'work':r['cost']['total_work'],'full_state_restoration_verified':True})
finally:k.legacy.train=original_train;k.legacy.gradients=original_gradients
assert returned_early>0,'Adversarial gate should exercise restoring earlier state'
out={'kernel_sha256':hashlib.sha256((ROOT/'code/kernel.py').read_bytes()).hexdigest(),'data':'generated 129 fit /37 gate rows; no public task data','training_runs':len(rows),'actual_gradient_inputs_checked':calls,'early_return_states_exercised':returned_early,'rows':rows,'executed_proxy_work':total_work,'seconds':time.perf_counter()-tic,'test_access':False}
write(ROOT/'review/synthetic_kernel_audit.json',out);print(json.dumps(out,indent=2))
