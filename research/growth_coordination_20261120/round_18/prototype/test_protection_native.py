"""Portable representable boundary, log-odds recovery and warm-start/fair standalone checks."""
from decimal import Decimal, localcontext
from hashlib import sha256
import json
import math
from pathlib import Path
import unittest

import numpy as np

import protection_head as model

HERE=Path(__file__).resolve().parent
DETAIL={}


def cost_decimal(r,p,lam):
    D=Decimal.from_float;one=Decimal(1);a=D(float(lam));acc=Decimal(0)
    for rr,pp in zip(r,p):
        x,y=D(float(rr)),D(float(pp));x,y=(one-x,one-y) if y>=x else (x,y)
        mix=(one-a)*x+a*y
        acc+=x.ln()-mix.ln()
    return acc


def technical():
    rng=np.random.default_rng(993519);out=[]
    for t in range(25):
        n=37+(t%4)*5;z=(2*rng.integers(0,2,(n,5),dtype=np.int8)-1);eta=.3*z[:,4]-.21*z[:,1];q=1/(1+np.exp(-eta))
        a=z[:,0]*z[:,1];eta+=a+(-1 if t<12 else 1)*a*z[:,2];y=(rng.random(n)<1/(1+np.exp(-eta))).astype(float)
        y[::17]=-1
        if t in (6,18):y[:]=np.nan
        out.append((q,z,y))
    return out


class Boundary(unittest.TestCase):
    def test_prices(self):
        tiny=np.nextafter(0.,1.);near1=np.nextafter(1.,0.)
        r=np.array([near1,.5,.17,.17,.5,1e-300]);p=np.array([tiny,near1,.83,.83,.05,near1]);obs=[]
        with localcontext() as ctx:
            ctx.prec=420
            for b in (0.,1e-295,1e-17,.1,1.,20.,3_000.):
                head=model.WrapperHead('protected',1,0,6,budget=b);v=head.issue(0,r,p);s=v.receipt
                assert s['reservation']==math.fsum(v.row_reserves) and s['reservation']<=b*.5
                ideal=float(cost_decimal(r,p,v.exposure));actual=float(cost_decimal(r,v.probabilities,1.))
                assert actual<=s['reservation']+1e-12*max(1e-290,s['reservation'])
                assert abs(ideal-s['reservation'])<=1e-12*max(1e-290,ideal)
                if b==0: assert v.exposure==0
                elif v.exposure<1:
                    assert v.exposure>0 and float(cost_decimal(r,p,float(np.nextafter(v.exposure,1.))))>=b*.5*(1-2e-14)
                # Each valid case is adversarial; the remaining two use their original missing debit.
                y=np.where(p>=r,0.,1.);y[::3]=np.nan
                end=head.release(0,y,terminal=True);assert end['free_after']>=0 and end['outstanding_after']==0
                assert end['pessimistic_gain']>=-b-1e-12*max(1e-290,b)
                obs.append(dict(budget=b,exposure=v.exposure,charge=s['reservation'],as_issued_adverse=actual,free_after=end['free_after']))
        DETAIL['numeric_boundaries']=obs

    def test_bayes(self):
        h=model.WrapperHead('bayes',1,0,1);weights=[];lr=[]
        for t,(r,p) in enumerate([(.9,1e-300)]*3+[(1e-300,.9)]*4):
            v=h.issue(t,[r],[p]);weights.append(v.exposure);lr.append(h.release(t,[1])['log_odds_after'])
        assert 0. in weights and abs(weights[6]-.5)<1e-12 and abs(lr[-1])>600
        DETAIL['bayes_recovery']=dict(exposures=weights,final_log_odds=lr[-1])

    def test_native_stream(self):
        data=technical();observed={}
        for delay in (1,2):
            pair=model.GrowthPair(5,delay,5);ref=model.amp.AmplitudeHead(5,'warm_fitted',delay,5)
            wrap=model.WrapperHead('protected',delay,5,64);twin=model.ProtectionHead(5,'protected',delay,5,64)
            digest=sha256();cases=decisions=discard=terminal=0;captured=[]
            def release(t,tail):
                nonlocal decisions,discard,terminal
                y=data[t][2];ref.release(t,y,terminal=tail);r=pair.release(t,y,terminal=tail);g=wrap.release(t,y,terminal=tail);a=twin.release(t,y,terminal=tail)
                assert r['proposal']==a['proposal'] and r['reference']==a['reference'] and g==a['wrapper']
                if r['proposal']['review'] is not None:decisions+=1;terminal+=int(tail)
                if r['proposal']['progress'] is not None:discard+=int(r['proposal']['progress']['discarded'])
            for t,(q,z,y) in enumerate(data):
                if t>=delay:release(t-delay,False)
                fresh=ref.issue(t,q,z);v=pair.issue(t,q,z);x=wrap.issue(t,v.reference.probabilities,v.proposal.probabilities);a=twin.issue(t,q,z)
                assert np.array_equal(fresh.probabilities,v.reference.probabilities) and np.array_equal(x.probabilities,a.probabilities) and x.receipt==a.receipt
                if t==5:
                    assert (fresh.incumbent_id,fresh.incumbent_coef)==(v.proposal.incumbent_id,v.proposal.incumbent_coef)
                    assert (pair.proposal.commission_receipt['selected_residual_id'],pair.proposal.commission_receipt['selected_residual_coef'])==(fresh.incumbent_id,fresh.incumbent_coef)
                    assert v.proposal.ranking['history_block_ids']==tuple(range(5-delay-3,5-delay+1)) and fresh.incumbent_id!=0
                digest.update(x.probabilities.astype('>f8').tobytes());captured.append(x.exposure);cases+=len(q)
            for t in range(len(data)-delay,len(data)):release(t,True)
            assert pair.accounting()==twin.accounting()['pair'] and wrap.accounting()==twin.accounting()['wrapper']
            assert wrap.accounting()['pending_payload_bytes']==0 and min(captured)<1
            observed[delay]=dict(cases=cases,decisions=decisions,discarded_stages=discard,terminal_reviews=terminal,forecast_sha256=digest.hexdigest())
        DETAIL['native_warm_parity_and_standalone']=observed


if __name__=='__main__':
    if not unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(Boundary)).wasSuccessful():raise SystemExit(1)
    files=(Path(__file__),HERE/'API.md',HERE/'protection_head.py',Path(model.amp.__file__),Path(model.amp.old.__file__))
    (HERE/'native_verification.json').write_text(json.dumps(dict(status='PASS',details=DETAIL,sha256={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=2,allow_nan=False)+'\n')
