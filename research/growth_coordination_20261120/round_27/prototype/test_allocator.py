"""Live native predictions versus explicit subset optimization and an exact-arithmetic supporting-plane bound."""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import random
import sys
import unittest
import numpy as np
from allocator_oracle import check,independent_solve,price,both_losses,EPS

HERE=Path(__file__).resolve().parent;R26=HERE.parents[1]/'round_26/prototype';sys.path.insert(0,str(R26))
from transform import issue as prior_issue
from allocator import allocate,oracle,menu
F=json.loads((HERE/'allocator_fixture.json').read_text())
COUNTS=Counter();ERROR=Counter()
def column(v):return np.asarray(v,dtype=float)
def retained(name,v):ERROR[name]=max(ERROR[name],float(v))
def check_one(q,g,v,target,k):
    p=v.a_probabilities;gap,order=check(q,g,target,p,k,v.certificate.get('dual_lambda'))
    assert gap<2e-8,(v.path,'independent gap',gap,q,g,p,target)
    assert v.gap_bound>=0 and v.gap_bound<=2e-8,(v.path,'reported bound',v.gap_bound)
    i=price(p,target);err=abs(i-v.objective);assert err<3e-11
    same=np.array_equal;assert same(v.worst_order,order)
    z,o=both_losses(q,p);err0=float(np.max(np.abs(z-v.excess_zero),initial=0));err1=float(np.max(np.abs(o-v.excess_one),initial=0))
    assert max(err0,err1)<3e-12;(retained('zero_cost',err0),retained('one_cost',err1),retained('objective',err),retained('global_upper_bound',gap))
    if len(p)<=6:
        from itertools import product,combinations
        for n in range(1,len(p)+1):
            for rows in combinations(range(len(p)),n):
                highest=sum(max(z[r],o[r]) for r in rows);seen=max(sum((z,o)[b][r] for r,b in zip(rows,bits)) for bits in product((0,1),repeat=n))
                assert abs(highest-seen)<3e-12
                if n>=k:assert highest<=n*EPS+3e-12
                COUNTS['subset_bounds']+=1
    assert same(p[g==q],q[g==q]);assert v.k==k
    COUNTS['independent_certificates']+=1
    return gap
def small_random():
    plan=F['random_small'];r=random.Random(plan['seed'])
    for i in range(plan['count']):
        n=plan['N_pattern'][i%len(plan['N_pattern'])]
        vv=[np.array([r.uniform(*plan[name+'_range']) for _ in range(n)]) for name in ('q','g','truth')]
        yield *vv,1+i%n
class Tests(unittest.TestCase):
    def test_full_literal(self):
        records=[(*(column(row[n]) for n in ('q','g','truth')),row['K']) for row in F['small']+F['stress']]
        for q,g,t,k in [*records,*small_random()]:
            for fn,valuation,args in ((allocate,g,()),(oracle,t,(t,))):
                v=fn(q,g,*args,k=k);u=fn(q,g,*args,k=k,force_general=True)
                for obj in (v,u):check_one(q,g,obj,valuation,k)
                other=independent_solve(q,g,valuation,k)
                delta=abs(price(other,valuation)-price(v.a_probabilities,valuation));retained('explicit_subset_solver_objective_difference',delta)
                assert delta<2e-7,(delta,q,g,t,k,v.path,other,v.a_probabilities)
                diff=abs(v.objective-u.objective);assert diff<3e-8;retained('forced_general_objective_difference',diff)
                COUNTS['complete_small_or_stress_SLSQP']+=1
    def test_menu_joint(self):
        outputs=[]
        for src in F['stress']:
            q,g,t=(column(src[x]) for x in ('q','g','truth'));j=np.stack((.37*(1-q),.23*q,.63*(1-q),.77*q),axis=-1)
            prior=prior_issue(q,g,joint=j);a=allocate(q,g,joint=j);m=menu(q,g,joint=j);truth=oracle(q,g,t,joint=j)
            cases,subset=prior['casewise'],prior['common_subset']
            mc='casewise' if price(cases.a_probabilities,g)<=price(subset.a_probabilities,g) else 'common_subset'
            assert m.menu_choice==mc and np.array_equal(m.a_probabilities,prior[mc].a_probabilities)
            assert price(a.a_probabilities,g)<=price(m.a_probabilities,g)+2e-8;assert price(truth.a_probabilities,t)<=price(a.a_probabilities,t)+2e-8
            assert np.max(abs(a.probabilities[:,1]+a.probabilities[:,3]-a.a_probabilities))<2e-15
            for ix,iy in ((0,2),(1,3)):
                assert np.max(abs(a.probabilities[:,ix]/(a.probabilities[:,ix]+a.probabilities[:,iy])-j[:,ix]/(j[:,ix]+j[:,iy])))<2e-15
            outputs.append(a.a_probabilities.copy())
        assert np.array_equal(outputs[1],outputs[2])
    def test_invalid(self):
        for r in F['invalid']:
            q=np.array([.33,.4,.7]);g=np.array([.8,.2,.9]);kw={}
            if r['kind']=='K':kw['k']=r['K']
            elif r['kind']=='g':g=column(r['values'])
            else:q=column(r['values'])
            with self.assertRaises(ValueError):allocate(q,g,**kw)
            COUNTS['rejected_inputs']+=1
        for fn in (allocate,lambda q,g:oracle(q,g,q),menu):
            a=fn(column([]),column([]));assert len(a.a_probabilities)==0 and a.k==1
if __name__=='__main__':
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    if result.wasSuccessful():
        paths=[HERE/n for n in ('allocator.py','allocator_fixture.json','allocator_oracle.py','test_allocator.py')]+[R26/'transform.py']
        from scipy import __version__ as scipy_version
        row=dict(status='PASS',counts=COUNTS,maximum=ERROR,technical_solver='scipy.optimize.SLSQP explicit K-subset constraints',scipy_version=scipy_version,
                 sha256={str(p.relative_to(HERE.parents[1])):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
        (HERE/'verification.json').write_text(json.dumps(row,indent=2,allow_nan=False)+'\n')
    raise SystemExit(not result.wasSuccessful())
