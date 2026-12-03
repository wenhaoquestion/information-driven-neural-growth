"""Synthetic numerical properties of the four issue transforms, independent of outcomes."""
from decimal import Decimal, localcontext
from fractions import Fraction as F
import hashlib
from itertools import combinations, product
import json
import math
from pathlib import Path
import random
import unittest

import numpy as np
import transform as native

HERE=Path(__file__).resolve().parent
CHECKS={}


def fq(x):
    return F(float(x))


def ratios(q,p):
    q,p=fq(q),fq(p)
    return (1-q)/(1-p),q/p


def logratio(v):
    if v==1:return 0.
    with localcontext() as ctx:
        ctx.prec=100
        return float((Decimal(v.numerator)/Decimal(v.denominator)).ln())


def feasible(qs,gs,u,limit):
    costs=[]
    for q,g in zip(qs,gs):
        a,b=fq(q),fq(g)
        p=a+fq(u)*(b-a)
        costs.append(max((1-a)/(1-p),a/p))
    return math.prod(sorted(costs,reverse=True)[:limit],start=F(1))<=F(21,20)**min(len(costs),limit)


class NativeTransforms(unittest.TestCase):
    def test_price_contract(self):
        q=np.array([.3,.4,.42,.7,.84,.97])
        g=np.array([.8,.01,.42,.2,.2,.98])
        j=np.stack(((1-q)*.3,q*.8,(1-q)*.7,q*.2),axis=1)
        full=native.issue(q,g,joint=j)
        sets=labels=0; max_error=0.
        for m,r in full.items():
            solo=native.issue_arm(m,q,g,joint=j)
            for key in ('a_probabilities','probabilities','severity','severity_order','worst_order','guard_steps','weights','effective_weights','excess_zero','excess_one'):
                a,b=getattr(r,key),getattr(solo,key)
                self.assertEqual(a.tobytes(),b.tobytes());self.assertFalse(a.flags.writeable)
            self.assertEqual(r.work,solo.work)
            rr=[ratios(a,b) for a,b in zip(q,r.a_probabilities)]
            for idx,x in enumerate(rr):
                for v,val in zip(x,(r.excess_zero[idx],r.excess_one[idx])):
                    max_error=max(max_error,abs(logratio(v)-val))
            for n in range(len(q)+1):
                for subset in combinations(range(len(q)),n):
                    M=max(math.prod((rr[i][y] for i,y in zip(subset,ys)),start=F(1)) for ys in product((0,1),repeat=n))
                    self.assertEqual(M,math.prod((max(rr[i]) for i in subset),start=F(1)))
                    self.assertAlmostEqual(native.subset_bound(r,subset),logratio(M),places=12)
                    self.assertLessEqual(M,F(21,20)**n)
                    labels+=2**n; sets+=1
            p=r.a_probabilities
            for j0,j1,mass in ((0,2,1-p),(1,3,p)):
                np.testing.assert_allclose(r.probabilities[:,j0]+r.probabilities[:,j1],mass,rtol=0,atol=2e-16)
                np.testing.assert_allclose(r.probabilities[:,j0],mass*j[:,j0]/(j[:,j0]+j[:,j1]),rtol=0,atol=2e-16)
            self.assertEqual(r.probabilities[2].tobytes(),j[2].tobytes())
            self.assertEqual(r.work['post_issue_state_bytes'],0)
        self.assertEqual(full['common_hour'].a_probabilities.tobytes(),full['common_subset'].a_probabilities.tobytes())
        self.assertLess(max_error,1e-14)
        CHECKS['labels_and_sets']=dict(sets=sets,assignments=labels,max_signed_log_error=max_error,
                                       singleton_subset_equal_to_hourly=True,standalone_bitwise_identity=True)

    def test_exact_interior_and_root(self):
        tiny=math.ulp(0.);top=math.nextafter(1.,0.)
        q=np.array([tiny,2*tiny,2**-1022,.5,.5,top,top,21/32,11/32,.01]*4)
        g=np.array([.87,tiny,tiny,.99,.48,.05,top,20/32,12/32,.94]*4)
        guarded=0;price_error=0.;num_brackets=0
        for m,r in native.issue(q,g).items():
            worst=[max(ratios(a,p)) for a,p in zip(q,r.a_probabilities)]
            order=sorted(range(len(q)),key=worst.__getitem__,reverse=True)
            self.assertEqual(r.worst_order.tolist(),order)
            for i,(a,b,p) in enumerate(zip(q,g,r.a_probabilities)):
                self.assertTrue(0<p<1 and min(a,b)<=p<=max(a,b))
                for exact,actual in zip(ratios(a,p),(r.excess_zero[i],r.excess_one[i])):
                    price_error=max(price_error,abs(logratio(exact)-actual))
                if m=='casewise' and p!=b:
                    self.assertGreater(max(ratios(a, math.nextafter(p,b))),F(21,20))
            if m.startswith('common'):
                k=r.k if m=='common_subset' else 1
                self.assertTrue(feasible(q,g,r.lower,k))
                self.assertEqual(r.upper,math.nextafter(r.lower,1.))
                self.assertFalse(feasible(q,g,r.upper,k))
                self.assertGreaterEqual(r.residual,0.)
                self.assertEqual(r.bracket_width,r.upper-r.lower)
                num_brackets+=1
            if m!='common_subset':
                self.assertLessEqual(max(worst),F(21,20))
            self.assertLessEqual(math.prod((worst[i] for i in order[:r.k]),start=F(1)),F(21,20)**r.k)
            guarded+=int(r.guard_steps.sum())
        self.assertLess(price_error,1.5e-13)
        # Closest representable protected point can be q itself, even with growth.
        self.assertEqual(native.issue_arm('casewise',[2*tiny],[tiny]).a_probabilities[0],2*tiny)
        r=native.issue_arm('casewise',[top],[tiny])
        self.assertLessEqual(max(ratios(top,r.a_probabilities[0])),F(21,20))
        qs=np.array([21/32,11/32]);gs=np.array([20/32,12/32])
        same=native.issue(qs,gs)
        for m in ('casewise','common_hour','common_subset'):
            self.assertEqual(same[m].a_probabilities.tobytes(),gs.tobytes())
        CHECKS['finite_boundaries']=dict(smallest_subnormal=tiny,largest_interior=top,max_signed_log_error=price_error,
                                          guarded_rows=guarded,exact_brackets=num_brackets,exact_cap_endpoint_preserved=True)

    def test_binding_subset_and_emission_guard(self):
        # One high-risk row can exceed the hourly envelope if other rows in the
        # worst-K collection pay sufficiently less.
        q=np.full(20,.5);g=q.copy();g[0]=.99;g[1]=.55
        a=native.issue(q,g)
        hour,sub=a['common_hour'],a['common_subset']
        self.assertGreater(sub.lower,hour.lower)
        self.assertGreater(sub.max_cost,native.EPSILON)
        self.assertLessEqual(sub.top_k_cost,2*native.EPSILON+1e-15)
        seed=random.Random(391672);guards=0;panels=0
        for _ in range(30):
            qs=[seed.uniform(.01,.99) for _ in range(20)]
            gs=[seed.uniform(.001,.999) for _ in qs]
            r=native.issue_arm('common_subset',qs,gs)
            rr=sorted([max(ratios(q,p)) for q,p in zip(qs,r.a_probabilities)],reverse=True)
            self.assertLessEqual(rr[0]*rr[1],F(21,20)**2)
            guards+=int(r.guard_steps.sum());panels+=1
        self.assertGreater(guards,0)
        CHECKS['subset']=dict(random_guard_panels=panels,guarded_row_steps=guards,individual_harm_exceeds_hourly=True,
                              member_counts_below_k_checked=[0,1],worst_k=2)

    def test_input_order_and_identity(self):
        n=41;q=np.linspace(.05,.95,n);g=q.copy()
        raw=native.issue(q,g)
        self.assertEqual(raw['common_subset'].residual,4*native.EPSILON)
        for m,r in raw.items():
            self.assertEqual(r.a_probabilities.tobytes(),q.tobytes())
            self.assertEqual(r.excess_zero.tobytes(),np.zeros(n).tobytes())
            self.assertEqual(r.severity_order.tolist(),list(range(n)))
            self.assertEqual(r.order_sha256,hashlib.sha256(np.arange(n,dtype='<i8').tobytes()*2).hexdigest())
            self.assertEqual(r.work['ranked_severity_rows'],0)
            self.assertEqual(r.work['identity_issue_fast_path'],1)
            self.assertEqual(native.subset_bound(r,[]),0)
            for bad in ([-1],[n],[0,0],[.5]):self.assertRaises(ValueError,native.subset_bound,r,bad)
        q[:]=.2
        self.assertNotEqual(raw['uniform'].a_probabilities.tobytes(),q.tobytes())
        for r in native.issue([],[]).values():self.assertEqual((r.k,r.top_k_cost,r.max_cost),(1,0.,0.))
        for a,b in (([0],[.5]),([1],[.5]),([.5],[math.nan]),([.5],[.1,.2])):
            self.assertRaises(ValueError,native.issue,a,b)
        CHECKS['neutral']=dict(neutral_rows=n,empty_k=1,persistent_bytes=0,ties_in_original_order=True,
                               outcome_blind_signature=True)


if __name__=='__main__':
    res=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(NativeTransforms))
    if not res.wasSuccessful():raise SystemExit(1)
    def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
    (HERE/'native_verification.json').write_text(json.dumps(dict(status='PASS',model_sha256=sha(native.__file__),
        test_sha256=sha(__file__),api_sha256=sha(HERE/'API.md'),checks=CHECKS),indent=2)+'\n')
