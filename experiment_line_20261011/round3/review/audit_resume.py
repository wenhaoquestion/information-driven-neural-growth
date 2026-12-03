"""Small synthetic execution test: exact resume and actual minibatch input arrays."""
import os,sys,json,pathlib,time
for k in ['OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
sys.dont_write_bytecode=True
import numpy as np
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'code'))
import study
folder=ROOT/'review/resume_test';folder.mkdir(exist_ok=True)
# Unique first input values identify examples; no official test access.
rng=np.random.default_rng(736145);x=rng.normal(0,.1,(137,16));x[:,0]=np.arange(137)/137;y=np.arange(137)%10
xd=rng.normal(0,.1,(17,16));yd=np.arange(17)%10
seed=20113999;c=study.config(13,.01,'cosine');observed=[];original=study.a.gradients

def trace(state,xb,yb):
 observed.append((xb.copy(),yb.copy()))
 return original(state,xb,yb)
study.a.gradients=trace
start=time.perf_counter()
full=folder/'full';split=folder/'split'
full.mkdir(exist_ok=True);split.mkdir(exist_ok=True)
for dest in [full,split]:
 if list(dest.iterdir()):raise RuntimeError('Audit must run in a new directory; preserved previous execution')
r=study.trial(full,c,seed,60,(x,y),(xd,yd));expected=[]
for e in range(60):
 order=np.random.default_rng(np.random.SeedSequence([seed,2,e])).permutation(len(y))
 expected.extend((x[order[i:i+128]],y[order[i:i+128]]) for i in range(0,len(y),128))
assert len(expected)==len(observed)
for (xa,ya),(xb,yb) in zip(expected,observed):assert np.array_equal(xa,xb) and np.array_equal(ya,yb)
observed.clear();a=study.trial(split,c,seed,30,(x,y),(xd,yd));b=study.trial(split,c,seed,60,(x,y),(xd,yd),split/(a['stem']+'.json'))
for (xa,ya),(xb,yb) in zip(expected,observed):assert np.array_equal(xa,xb) and np.array_equal(ya,yb)
with np.load(full/(r['stem']+'.npz')) as f,np.load(split/(b['stem']+'.npz')) as g:
 assert f.files==g.files
 for k in f.files:assert np.array_equal(f[k],g[k]),k
with np.load(full/(r['stem']+'_checkpoints.npz')) as f,np.load(split/(b['stem']+'_checkpoints.npz')) as g:
 assert f.files==g.files
 for k in f.files:assert np.array_equal(f[k],g[k]),k
assert r['cost']==b['cost'] and r['epochs']==b['epochs']
assert r['cost']['total_work']==a['segment_work']+b['segment_work']
study.a.gradients=original
with np.load(ROOT/'results/smoke/h32_lr0.01_constant_s20112200_e60.npz') as f,np.load(study.OLD/'results/transfer_pilot/fixed32_20112200_lr0.01.npz') as g:
 assert set(f.files)==set(g.files)
 for k in f.files:assert np.array_equal(f[k],g[k]),k
out={'synthetic_rows':137,'epochs':60,'actual_minibatch_arrays_checked':len(expected)*2,'direct_resumed_full_states_bitwise_equal':True,'all_checkpoint_states_bitwise_equal':True,'resumed_ledger_exact':True,'archived_fixed32_smoke_full_state_bitwise_equal':True,'seconds':time.perf_counter()-start,'executed_work':r['segment_work']+a['segment_work']+b['segment_work'],'official_test_accessed':False}
(ROOT/'review/resume_audit.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
