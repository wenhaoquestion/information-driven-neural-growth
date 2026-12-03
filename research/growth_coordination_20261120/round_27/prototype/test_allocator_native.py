"""Native fixture for exact reduction, bound validity, menu ties and conservative repair."""
from decimal import Decimal, localcontext
from fractions import Fraction as F
import hashlib
from itertools import product
import json
import math
from pathlib import Path
import unittest

import numpy as np
import allocator as h

HERE=Path(__file__).resolve().parent
CHECK={}


def feasible(q,p,k):
    risk=[]
    for x,y in zip(q,p):
        x,y=F(float(x)),F(float(y));risk.append(max(x/y,(1-x)/(1-y)))
    return math.prod(sorted(risk,reverse=True)[:k],start=F(1))<=F(21,20)**min(len(q),k)


def obj(p,t):
    with localcontext() as ctx:
        ctx.prec=65
        total=Decimal(0)
        for a,v in zip(p,t):
            a,v=map(lambda x:Decimal.from_float(float(x)),(a,v))
            total-=v*a.ln()+(1-v)*(1-a).ln()
        return total


class Tests(unittest.TestCase):
    def test_endpoint_and_native_menu(self):
        q=np.array([.25,.72,.65,.4]);g=q.copy();joint=np.column_stack(((1-q)*.3,q*.7,(1-q)*.7,q*.3))
        for r in h.issue(q,g,joint=joint).values():
            self.assertEqual(r.a_probabilities.tobytes(),q.tobytes())
            self.assertEqual(r.probabilities.tobytes(),joint.tobytes())
        self.assertEqual(h.menu(q,g).menu_choice,'casewise')
        g=q+np.array([.001,-.001,.001,-.002]);r=h.allocate(q,g)
        self.assertEqual(r.path,'unconstrained');self.assertEqual(r.a_probabilities.tobytes(),g.tobytes());self.assertEqual(r.gap_bound,0.)
        reverse=np.clip(q-(g-q),0,1)
        self.assertEqual(h.oracle(q,g,reverse).a_probabilities.tobytes(),q.tobytes())
        # Symmetric but differently ordered prices have an exactly tied total.
        t=np.array([.5,.5]);x=np.array([.3,.8]);y=x[::-1]
        self.assertEqual(h._difference(x,y,t,h.Counter()),(0,0.,0.))
        y=y.copy();y[0]=math.nextafter(y[0],1.)
        sign,lo,hi=h._difference(x,y,t,h.Counter());true=obj(x,t)-obj(y,t)
        self.assertEqual(sign,-1);self.assertLessEqual(Decimal.from_float(lo),true);self.assertGreaterEqual(Decimal.from_float(hi),true)
        CHECK['endpoints']=dict(neutral_bank_joint_bits=True,feasible_growth_bits=True,oracle_reversed_bank_bits=True,
                                exact_symmetric_menu_tie=True,next_float_distinct_score=True)

    def test_global_bound_and_paths(self):
        q=np.full(20,.5);equal=np.full(20,.86);rare=np.full(20,.5);rare[0]=.99;rare[1:]=.51
        opts=[]
        for g in (equal,rare):
            v=h.allocate(q,g);forced=h.allocate(q,g,force_general=True);m=h.menu(q,g)
            self.assertTrue(feasible(q,v.a_probabilities,2));self.assertTrue(feasible(q,forced.a_probabilities,2))
            self.assertLess(v.gap_bound,2e-9);self.assertLess(forced.gap_bound,2e-9)
            for r in (v,forced):
                self.assertLessEqual(r.certificate['primal_lower'],float(obj(r.a_probabilities,g)))
                self.assertGreaterEqual(r.certificate['primal_upper'],float(obj(r.a_probabilities,g)))
                self.assertLessEqual(r.certificate['lower_bound'],min(x.objective for x in (v,forced,m))+2e-12)
            self.assertLessEqual(forced.objective,m.objective+1e-12)
            opts.append(v.path)
        self.assertEqual(opts,['equal_cap','general'])
        # Enumerate a deterministic grid of feasible prices in original p space
        # and require the reported real global lower bound to cover every price.
        q=np.array([.38,.69,.46]);g=np.array([.6,.24,.49]);theta=np.array([.8,.19,.1])
        result=h.oracle(q,g,theta,k=2)
        choices=[np.linspace(a,b,17) for a,b in zip(q,g)]
        examples=0;best=math.inf
        for p in product(*choices):
            if feasible(q,p,2):
                examples+=1;best=min(best,h._cost(np.array(p),theta))
        self.assertLessEqual(result.certificate['lower_bound'],best)
        CHECK['global']=dict(equal_path=opts[0],rare_path=opts[1],technical_k=2,feasible_mesh_points=examples,
                             reported_dual_gap=result.gap_bound,verified_feasible_mesh_best=best)

    def test_plateau_and_random_oracles(self):
        rng=np.random.default_rng(7792);worst=0.;nn=0;alternates=0
        for i in range(310):
            n=int(rng.integers(2,18));k=int(rng.integers(1,n+1))
            q=rng.uniform(.002,.998,n);g=rng.uniform(.001,.999,n);t=rng.choice([0.,1.,.1,.4,.8],n)
            if i not in (25,32,283) and i%13:continue
            v=h.oracle(q,g,t,k=k,force_general=True)
            self.assertTrue(feasible(q,v.a_probabilities,k))
            self.assertTrue(v.certificate['tolerance_met']);worst=max(worst,v.gap_bound);nn+=1
            alternates+=v.work.get('alternate_dual_certificates',0)
        self.assertGreater(alternates,0)
        CHECK['cap_kinks']=dict(random_panels=nn,max_attained_gap=worst,alternative_duals=alternates,
                                generating_probabilities_including_zero_and_one=True)

    def test_repair_extreme_and_invalid(self):
        q=np.array([.5]*20);p=np.array([.99]*20);w=h.Counter()
        v,order,steps=h._repair(q,p,2,w)
        self.assertTrue(feasible(q,v,2));self.assertGreater(steps,3)
        self.assertTrue(np.all((q<=v)&(v<=p)))
        tiny=math.ulp(0.);top=math.nextafter(1.,0.)
        q=np.array([tiny,2*tiny,top,.6,.9]*4);g=np.array([.91,tiny,.02,.59,.9]*4)
        for x in [h.allocate(q,g),h.allocate(q,g,force_general=True),h.oracle(q,g,1-g)]:
            self.assertTrue(feasible(q,x.a_probabilities,2));self.assertTrue(np.all(np.isfinite(x.worst_cost)))
            self.assertTrue(np.isfinite(x.gap_bound))
        for k in (0,-1,21,1.2,True):self.assertRaises(ValueError,h.allocate,q,g,k=k)
        for v in (h.allocate([],[]),h.menu([],[]),h.oracle([],[],[])):self.assertEqual(v.k,1)
        CHECK['repair']=dict(forced_conservative_repair_iterations=steps,exact_product_feasible=True,
                             accepts_all_empty_defaults=True,rejects_invalid_k=5,extreme_panels_priced=3)


if __name__=='__main__':
    r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    if not r.wasSuccessful():raise SystemExit(1)
    paths=[HERE/'allocator.py',HERE/'API.md',Path(__file__),Path(h.prior.__file__)]
    receipt=dict(status='PASS',sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},checks=CHECK)
    (HERE/'native_verification.json').write_text(json.dumps(receipt,indent=2)+'\n')
