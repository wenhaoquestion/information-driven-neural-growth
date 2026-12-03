"""Independent cached-rank and physical-removal checks on synthetic states."""
import os,sys
sys.dont_write_bytecode=True
for k in ['OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
import copy,hashlib,json,pathlib
import numpy as np
HERE=pathlib.Path(__file__).resolve().parent
CODE=HERE.parent/'stage_a/code'
sys.path.insert(0,str(CODE))
import adaptive_original as old
import cached_rank as cr

def compare(name,s,x,y):
    cfg=dict(old.DEFAULT);cfg['probation']=0
    lo,lc=old.Ledger(),old.Ledger();di=[]
    r0,b0=cr.rank_units_original_common(s,x,y,3,cfg,lo)
    r1,b1=cr.rank_units_cached(s,x,y,3,cfg,lc,di)
    meta=di[-1];tol=meta.get('tolerance',1e-12)
    by0={r[1]:r[0] for r in r0};by1={r[1]:r[0] for r in r1}
    err=max(abs(by1[k]-by0[k]) for k in by0)
    assert err<=tol,(name,err,tol)
    assert [r[1] for r in r0]==[r[1] for r in r1],name
    assert np.max(np.abs(b0-b1))<=tol,name
    assert lo.total==cr.old_common_work(s,len(x),old.width(s)),(name,lo.total)
    assert lc.total==meta.get('common_work',lc.total),(name,lc.total,meta)
    return dict(name=name,max_score_error=err,max_baseline_error=float(np.max(np.abs(b0-b1))),same_order=True,diagnostics=meta,original_work=lo.total,cached_work=lc.total)

rng=np.random.default_rng(881023);x=rng.normal(size=(113,19));y=rng.integers(0,7,len(x));base=old.init(901,12,d=19,c=7)
rows=[compare('random',base,x,y)]
s=copy.deepcopy(base)
for k in ['w','b']:s['p'][k][...,1]=s['p'][k][...,0]
s['p']['v'][1]=s['p']['v'][0]
rows.append(compare('identical_units',s,x,y));assert rows[-1]['diagnostics']['path']=='tie_fallback'
s['p']['v'][1,0]+=1e-15
rows.append(compare('near_identical_units',s,x,y));assert rows[-1]['diagnostics']['path']=='tie_fallback'
s=copy.deepcopy(base);s['p']['v'][[0,1]]=0
rows.append(compare('two_zero_contribution_units',s,x,y));assert rows[-1]['diagnostics']['path']=='tie_fallback'
s=copy.deepcopy(base);s['p']['c']+=np.array([10000.,-10000.,5000.,0.,-5000.,3333.,-3333.])
rows.append(compare('large_logits',s,x,y))
s=copy.deepcopy(base);s['p']['w'][:,1]=s['p']['w'][:,0];s['p']['b'][1]=s['p']['b'][0];s['p']['v'][0]*=1e12;s['p']['v'][1]=-s['p']['v'][0]
rows.append(compare('large_canceling_pair',s,x,y))
# Distinguishable optimizer entries test actual slices, including unchanged output bias.
s=copy.deepcopy(base)
for gi,g in enumerate(['m','v','age']):
    for ki,k in enumerate(['w','b','v','c']):s[g][k][...]=np.arange(s[g][k].size).reshape(s[g][k].shape)+100*gi+ki
before=copy.deepcopy(s);delete=[1,7,10];keep=np.setdiff1d(np.arange(12),delete);t=old.remove(s,delete)
for g in ['p','m','v','age']:
    for k,axis in [('w',1),('b',0),('v',0)]:np.testing.assert_array_equal(t[g][k],np.take(s[g][k],keep,axis=axis))
    np.testing.assert_array_equal(t[g]['c'],s[g]['c'])
    for k in ['w','b','v','c']:np.testing.assert_array_equal(s[g][k],before[g][k])
np.testing.assert_array_equal(t['ids'],s['ids'][keep]);np.testing.assert_array_equal(t['born'],s['born'][keep])
manual=copy.deepcopy(s);manual['p']['v'][delete]=0
logit_error=float(np.max(np.abs(old.forward(t,x)[0]-old.forward(manual,x)[0])))
assert logit_error<2e-14
assert old.params(t)==old.params(s)-len(delete)*(19+1+7)
# Instrument the ordinary cached ranking to prohibit model copies/removal.
original_remove=old.remove
old.remove=lambda *args,**kwargs: (_ for _ in ()).throw(AssertionError('ordinary cached path copied a model'))
di=[]
cr.rank_units_cached(base,x,y,3,old.DEFAULT,old.Ledger(),di)
old.remove=original_remove
assert di[-1]['path']=='cached'
res=dict(cases=rows,physical_slicing_verified=True,unchanged_source_verified=True,removal_logit_max_error=logit_error,ordinary_cached_no_model_copy=True,source_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in CODE.glob('*.py')})
(HERE/'cache_audit.json').write_text(json.dumps(res,indent=2))
print(json.dumps({k:v for k,v in res.items() if k not in ['source_sha256','cases']},indent=2))
print(json.dumps([dict(name=r['name'],error=r['max_score_error'],path=r['diagnostics']['path']) for r in rows],indent=2))
