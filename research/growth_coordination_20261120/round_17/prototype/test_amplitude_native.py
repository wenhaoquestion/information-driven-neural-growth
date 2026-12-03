"""Native parity, high-cardinality bounded optimization and fixed-bank storage checks."""
import hashlib
import json
from pathlib import Path
import unittest

import numpy as np

import amplitude_head as amp
from amplitude_head import AmplitudeHead

HERE=Path(__file__).resolve().parent
RECEIPT={}


def technical_data():
    rng=np.random.default_rng(6668391);out=[]
    for t in range(32):
        n=61+5*(t%4);z=2*rng.integers(0,2,(n,6),dtype=np.int8)-1;eta=.3*z[:,5]+.2*(2*rng.integers(0,2,n)-1)
        q=1/(1+np.exp(-eta));a=z[:,0]*z[:,1];eta+=a*(1 if t<19 else .3)-a*z[:,3]*int(t>=8)
        y=(rng.random(n)<1/(1+np.exp(-eta))).astype(float);y[::19]=np.nan
        if t in (5,16,24):y[:]=np.nan
        out.append((q,z,y))
    return out


class Native(unittest.TestCase):
    def test_original_coarse_path(self):
        rows=technical_data();results={}
        for delay in (1,2):
            a=AmplitudeHead(6,'coarse_h1',delay,5);b=amp.old.GeneratorHead(6,'flat',delay,5);cases=closed=0;h=hashlib.sha256()
            def release(t,terminal):
                nonlocal closed
                y=rows[t][2];left=a.release(t,y,terminal=terminal);right=b.release(t,y,terminal=terminal)
                e,r=left['review'],right['review'];self.assertEqual(e is None,r is None)
                if e is not None:
                    self.assertEqual(e['cumulative_gain'],r['gain']);self.assertEqual(e['installed'],r['installed'])
                    self.assertEqual(e['effective_issue_id'],r['effective_issue_id']);closed+=1
            for t,(q,z,_) in enumerate(rows):
                if t>=delay:release(t-delay,False)
                x=a.issue(t,q,z);y=b.issue(t,q,z)
                self.assertTrue(np.array_equal(x.probabilities,y.probabilities));self.assertEqual(x.anchor_id,y.anchor_id)
                if x.shadow_probabilities is None:self.assertIsNone(y.shadow_probabilities)
                else:self.assertTrue(np.array_equal(x.shadow_probabilities,y.shadow_probabilities))
                h.update(x.probabilities.astype('>f8').tobytes());cases+=len(q)
            for t in range(len(rows)-delay,len(rows)):release(t,True)
            results[delay]=dict(cases=cases,reviews=closed,forecast_sha256=h.hexdigest())
        RECEIPT['round16_flat_bitwise_parity']=results

    def test_grouped_weighted_fit(self):
        # All offsets differ, requiring several bounded column batches for this wide public-like fit.
        rng=np.random.default_rng(512931);n=3200;width=10;z=2*rng.integers(0,2,(n,width),dtype=np.int8)-1
        eta=np.linspace(-6.,6.,n);q=1/(1+np.exp(-eta));y=rng.integers(0,2,n,dtype=np.int8);weights=np.exp(np.linspace(-.7,.2,n))
        head=AmplitudeHead(width,'warm_fitted',1,0);head.anchor_id=0;head._choose_terms()
        base,betas,cost,_=head._fit_options(q,z,y,weights,head._cut)
        err=der=0.
        for j,term in enumerate(head._terms):
            f=np.prod(z[:,term],axis=1);p=1/(1+np.exp(-(eta+f*betas[j])))
            direct=weights@np.logaddexp(0.,(1.-2.*y)*(eta+f*betas[j]));err=max(err,abs(float(cost[j])-direct))
            grad=float((weights*f)@(p-y));der=max(der,abs(grad))
        self.assertLess(err,1e-8);self.assertLess(der,1e-8);self.assertGreater(head._cut['fit_column_groups'],1)
        self.assertEqual(head._cut['fit_grouped_logits'],n);self.assertEqual(head._cut['fit_group_tuple_cells'],n*len(head._terms))
        self.assertAlmostEqual(base,weights@np.logaddexp(0.,(1.-2.*y)*eta),places=8)
        RECEIPT['weighted_unique_offsets']=dict(rows=n,tuples=len(betas),column_batches=head._cut['fit_column_groups'],
            max_objective_error=float(err),max_interior_derivative=float(der),max_bracket_width=2.**-40)

    def test_bank(self):
        rows=technical_data();h=AmplitudeHead(6,'bank',2,5);peak=0;curve=0.;seen=0
        for t,(q,z,y) in enumerate(rows):
            if t>=2:h.release(t-2,rows[t-2][2]);
            p=h.issue(t,q,z)
            if t<5:continue
            a=h._eta(q,z);phi=np.stack([np.prod(z[:,k],axis=1) for k in h._terms],axis=1)
            probabilities=np.c_[1/(1+np.exp(-a)),(1/(1+np.exp(-(a[:,None,None]+phi[:,:,None]*amp.FINE)))).reshape(len(q),-1)]
            ones=np.empty(probabilities.shape[1]);ones[0]=.5;ones[1:]=.5/(len(ones)-1);s=np.log(ones)
            for b in range(t-5,t-1):
                qb,zb,yb=rows[b];mask=np.isfinite(yb);ab=h._eta(qb,zb)[mask];zz=zb[mask];yb=yb[mask]
                ff=np.stack([np.prod(zz[:,k],axis=1) for k in h._terms],axis=1)
                all_eta=np.c_[ab,(ab[:,None,None]+ff[:,:,None]*amp.FINE).reshape(len(ab),len(ones)-1)]
                s-=np.logaddexp(0.,(1.-2.*yb[:,None])*all_eta).sum(axis=0)
            w=np.exp(s-s.max());w/=w.sum();curve=max(curve,float(np.max(np.abs(w-p.bank_weights))),float(np.max(np.abs(probabilities@w-p.probabilities))))
            peak=max(peak,h.accounting()['bank_vector_bytes']);seen+=len(q)
        self.assertLess(curve,1e-10);self.assertEqual(peak,4*(8*20+1)*8)
        RECEIPT['bank']=dict(case_forecasts=seen,expert_count=161,max_error=curve,score_vector_peak_bytes=peak)


if __name__=='__main__':
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(Native)
    if not unittest.TextTestRunner().run(suite).wasSuccessful():raise SystemExit(1)
    paths=[Path(__file__),HERE/'amplitude_head.py',Path(amp.old.__file__),HERE/'API.md']
    (HERE/'native_verification.json').write_text(json.dumps(dict(status='PASS',details=RECEIPT,sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2,allow_nan=False)+'\n')
