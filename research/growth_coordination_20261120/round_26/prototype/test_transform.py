"""Compare every binary label, exact adverse subset product, and root neighbor to independent arithmetic."""
from collections import Counter
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import unittest
import numpy as np

import transform_fixture as f
from transform import issue,issue_arm,subset_bound
HERE=f.HERE
COUNTS=Counter();ERROR=Counter()
def near(a,b,field,tol):
    err=float(np.max(np.abs(np.asarray(a)-np.asarray(b)),initial=0.));assert err<=tol,(field,err,tol,a,b)
    ERROR[field]=max(ERROR[field],err)
def same(a,b):assert np.array_equal(a,b,equal_nan=True),(a,b)
def joint(a):
    a=np.asarray(a);b=np.arange(len(a))%3
    p0=(b+1)/5;p1=(4-b)/5
    return np.stack(((1-a)*(1-p0),a*(1-p1),(1-a)*p0,a*p1),axis=-1)
def verify(qs,gs,mode,native,expect,j=None,exhaustive=False):
    q=list(map(f.frac,qs));g=list(map(f.frac,gs));p=list(map(f.frac,native.a_probabilities));s=[f.severity(a,b) for a,b in zip(q,g)]
    k=max(1,len(q)//10);eq=lambda x,y:np.testing.assert_equal(x,y)
    eq(native.k,k);same(native.severity_order,f.ranked(s));eq(native.binding,expect['binding'])
    for a,b,v,nr in zip(q,g,p,expect['p']):
        assert min(a,b)<=v<=max(a,b)
        if a==b:assert a==v
        allowed=[float(nr),math.nextafter(float(nr),float(a)),math.nextafter(float(nr),float(b))]
        assert float(v) in allowed,('emission',mode,float(a),float(b),float(v),nr)
        if mode=='casewise':
            assert float(v)==nr
            if v!=b:assert max(f.label_ratios(a,f.frac(math.nextafter(float(v),float(b)))))>1/f.RATIO
    if mode.startswith('common'):
        assert native.lower==expect['lower'] and native.upper==expect['upper'] and native.common_weight==native.lower
        near(native.residual,expect['residual'],'root_slack',2e-15)
        if native.lower<1.:COUNTS['binding_brackets']+=1
    else:assert native.lower is None and native.upper is None and native.residual is None
    aout=np.asarray(native.a_probabilities)
    near(native.weights,expect['weights'],'weights',1e-15)
    eff=[float((u-a)/(b-a)) if b!=a else 0 for a,b,u in zip(q,g,p)]
    near(native.effective_weights,eff,'effective_weights',1e-14)
    ratios=[f.label_ratios(a,b) for a,b in zip(q,p)];worst=[max(vals) for vals in ratios];order=f.ranked(worst)
    same(native.worst_order,order);near(native.severity,[float(x) for x in s],'severity',2e-15)
    digest=hashlib.sha256(np.asarray(f.ranked(s),'<i8').tobytes()+np.asarray(order,'<i8').tobytes()).hexdigest();eq(native.order_sha256,digest)
    zero,one=zip(*ratios) if ratios else ((),())
    for vals,column,field in [(zero,native.excess_zero,'zero_ratios'),(one,native.excess_one,'one_ratios'),(worst,native.worst_cost,'worst_ratios')]:
        near(column,[f.log_fraction(z) for z in vals],field,2e-13)
    if mode!='common_subset':assert all(x<=1/f.RATIO for x in worst)
    top=math.prod((worst[i] for i in order[:k]),start=f.F(1));assert top<=1/f.RATIO**min(k,len(q))
    near(native.top_k_cost,f.log_fraction(top),'top_k_cost',3e-13)
    if exhaustive:
        for n in range(len(q)+1):
            for sample in itertools.combinations(range(len(q)),n):
                upper=math.prod((worst[i] for i in sample),start=f.F(1));lower=math.prod((min(ratios[i]) for i in sample),start=f.F(1))
                harms=[math.prod((ratios[i][b] for i,b in zip(sample,bs)),start=f.F(1)) for bs in itertools.product(range(2),repeat=n)]
                assert max(harms)==upper and min(harms)==lower
                if n>=k:assert upper<=1/f.RATIO**n
                near(subset_bound(native,sample),f.log_fraction(upper),'subset_bound',3e-13);COUNTS['sets_enumerated']+=1;COUNTS['labelled_sets_enumerated']+=len(harms)
    elif len(q)>0:
        for n in (0,1,k-1,k,len(q)):
            ids=order[:n];up=math.prod((worst[i] for i in ids),start=f.F(1));near(subset_bound(native,ids),f.log_fraction(up),'subset_bound',3e-13)
    if j is None:assert native.probabilities is None
    else:
        lift=f.lift(qs,aout,j);near(native.probabilities,lift,'joint_lift',2e-15)
        unchanged=np.array(qs)==aout;same(native.probabilities[unchanged],j[unchanged])
    COUNTS['panels']+=1;COUNTS['outcome_rows']+=len(q)*2
class Tests(unittest.TestCase):
    def test_fixture(self):
        fixed=json.loads((HERE/'transform_fixture.json').read_text());assert f.fixture()==fixed
        for name,case in fixed.items():
            q=np.array(case['q']);g=np.array(case['g']);j=None if name=='tiny' else joint(q);outputs=issue(q,g,joint=j)
            for m,z in outputs.items():
                expect=case['arms'][m];verify(q,g,m,z,expect,j,len(q)<=6)
                mono=issue_arm(m,q,g,joint=j);same(mono.a_probabilities,z.a_probabilities);same(mono.guard_steps,z.guard_steps)
                assert expect['enumeration']['within_average'] and expect['enumeration']['labelled_subsets']==3**len(q)
                if name=='broad_subset' and m=='common_subset':
                    assert z.k==2 and z.max_cost>math.log(1.05) and 0<z.top_k_cost<=2*math.log(1.05)+1e-14
    def test_random_endpoints(self):
        rng=random.Random(731639)
        for n in (1,2,5,10,20,31,44):
            q=np.array([rng.uniform(.01,.99) for _ in range(n)]);g=np.array([rng.uniform(.001,.999) if i%4 else q[i] for i in range(n)]);j=joint(q)
            for m,z in issue(q,g,joint=j).items():verify(q,g,m,z,f.plan(q,g,m),j)
    def test_immutable(self):
        q=np.array([.4,.8,.2]);g=np.array([.65,.75,.2]);j=joint(q)
        res=issue(q,g,joint=j);prior={k:(r.a_probabilities.tobytes(),r.probabilities.tobytes()) for k,r in res.items()}
        q[:]=.6;g[:]=.9;j[:]=.25
        for k,r in res.items():
            assert prior[k]==(r.a_probabilities.tobytes(),r.probabilities.tobytes())
            assert not r.a_probabilities.flags.writeable and not r.probabilities.flags.writeable
if __name__=='__main__':
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    if result.wasSuccessful():
        files=[Path(__file__),HERE/'transform.py',HERE/'transform_fixture.py',HERE/'transform_fixture.json']
        (HERE/'verification.json').write_text(json.dumps(dict(status='PASS',counts=COUNTS,max_abs_error=ERROR,sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=2)+'\n')
    raise SystemExit(not result.wasSuccessful())
