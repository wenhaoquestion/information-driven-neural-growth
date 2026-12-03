"""Standalone direct-polynomial oracle and reproducible model-interface fixture.

Generate the portable JSON with --emit-fixture. Its inputs and expected checkpoints
are explicit. The numerical tests additionally compare every forecast, every
effective pair, gate window and shadow on the full stream.
"""
from collections import Counter
from itertools import combinations, product
import hashlib
import json
import math
from pathlib import Path
import random
import sys
import unittest

import numpy as np


HERE = Path(__file__).resolve().parent
W = 5
DC = {5: [(0,2),(0,4),(2,3),(3,4)], 9: [(1,4)], 14: [], 18: [(0,1),(2,4)]}
MODES = ("selected","blind","explicit","rank1","rank2","cut","exact","linear","full_scaled")
GATED = MODES[:3]
FILTER = (*GATED,"cut","exact")
SEARCH = (*GATED,"exact")
ARCH = (*GATED,"rank1","rank2","cut")
SEED = 781043
RESULT = {}


def logistic(x):
    return 1/(1+math.exp(-x))


class Oracle:
    def __init__(self,width,route,eligible,mode):
        self.width,self.mode,self.route=width,mode,route
        self.pairs=list(combinations(range(width),2))
        self.eligible=sorted(eligible)
        self.table=np.array(self.pairs)
        self.main=np.zeros(width+1)
        self.main_acc=1.
        self.main_step=.2 * (math.sqrt((width+1)/(width+1+len(self.pairs))) if mode=="full_scaled" else 1.)
        self.factors=[]
        self.v_acc=[]
        for seed in ([913271,914271] if mode=="rank2" else [913271] if mode in ARCH else []):
            rng=random.Random(seed+route)
            self.add_vector(np.array([rng.uniform(-.05,.05) or .025 for _ in range(width)]))
        self.coeff=np.zeros(len(self.pairs))
        self.active=list(range(len(self.pairs))) if mode=="full_scaled" else []
        self.pair_acc=1.
        self.score=np.zeros(len(self.pairs))
        self.candidate=self.eligible[0] if mode in SEARCH and self.eligible else None
        self.birth=None
        self.events=[]
        self.age=self.visits=0
        self.mass=np.ones(5)
        endpoints=sorted({i for pair in self.eligible for i in pair})
        self.blind=random.Random(915271+route).choice(endpoints) if endpoints else None
        bits=random.Random(916271+route)
        self.endpoints={p:p[bits.getrandbits(1)] for p in self.pairs}

    def add_vector(self,v):
        self.factors.append(v)
        self.v_acc.append(np.ones_like(v))

    def install(self,k):
        v=np.zeros(self.width)
        v[k]=1/math.sqrt(self.width-1)
        self.add_vector(v)

    def at_cut(self):
        if self.mode=="cut" and self.blind is not None:
            self.install(self.blind)

    def effective(self):
        theta=self.coeff.copy()
        for f in self.factors:
            theta+=f[self.table[:,0]]*f[self.table[:,1]]
        return theta

    def design(self,bits):
        z=2*np.asarray(bits,dtype=np.float64)-1
        return z,z[self.table[:,0]]*z[self.table[:,1]]

    def adjustment(self,bits):
        z,phi=self.design(bits)
        return self.main @ np.r_[1.,z] + self.effective() @ phi

    def forecast(self,q,x):
        logit=math.log(q/(1-q))+self.adjustment(x)
        p=logistic(logit)
        if self.candidate is None:
            return p,None,None
        i,j=self.candidate
        sign=1 if x[i]==x[j] else -1
        alt=np.array([logistic(logit+d*sign) for d in range(-2,3)])
        return p,float((self.mass @ alt)/sum(self.mass)),alt

    def update(self,x,y,p,alt,*,warm=False):
        z,phi=self.design(x)
        r=y-p
        self.main_acc+=r**2
        delta=self.main_step*r/math.sqrt(self.main_acc)
        self.main+=delta*np.r_[1.,z]
        G=np.outer(z,z)
        np.fill_diagonal(G,0.)
        for v,acc in zip(self.factors,self.v_acc,strict=True):
            direction=np.clip(r*(G@v)-1e-4*v,-2,2)
            acc+=direction*direction
            v+=.1*direction/np.sqrt(acc)
        if self.mode=="explicit" and self.active:
            k=self.active[0]
            g=float(np.clip(r*phi[k]-1e-4*self.coeff[k],-2,2))
            self.pair_acc+=g*g
            self.coeff[k]+=.1*g/math.sqrt(self.pair_acc)
        else:
            self.coeff[self.active]+=delta*phi[self.active]
        if warm:
            return
        self.visits+=1
        if self.candidate is None:
            return
        self.age+=1
        keep=2**(-1/256)
        self.score=keep*self.score+(1-keep)*r*phi
        self.mass *= alt/p if y else (1-alt)/(1-p)
        if self.age<64:
            return
        pair=self.candidate
        e5=math.log(sum(self.mass)/5)
        status="admitted" if e5>=math.log(10) else "rejected"
        self.events.append((self.visits,pair,status,e5))
        if status=="admitted":
            if self.mode=="exact":
                self.active.append(self.pairs.index(pair))
            else:
                anchor=self.endpoints[pair] if self.mode=="selected" else self.blind if self.mode=="blind" else None
                self.birth=dict(route=self.route,route_visit=self.visits,pair=pair,coordinate=anchor)
                if anchor is None:
                    self.active.append(self.pairs.index(pair))
                else:
                    self.install(anchor)
        self.age=0
        self.mass=np.ones(5)
        pool=[q for q in self.eligible if self.pairs.index(q) not in self.active]
        if self.birth or len(self.active)==4 or not pool:
            self.candidate=None
        else:
            if len(pool)>1 and pair in pool:
                pool.remove(pair)
            self.candidate=min(pool,key=lambda q:(-float(np.round(abs(self.score[self.pairs.index(q)]),12)),q))


def technical_rows():
    # Supply a causal base which offsets a separately trained rank-one correction.
    # Its neutral served probability makes the planted and alternating confirmations
    # deterministic while each growing arm still trains on its own forecasts.
    rng=random.Random(SEED)
    parents={r:Oracle(W,r,allowed,"rank1") for r,allowed in DC.items()}
    warm=[]
    for t in range(71):
        r=tuple(DC)[t%len(DC)]
        x=[rng.getrandbits(1) for _ in range(W)]
        q=(.35,.64)[t%2]
        y=rng.getrandbits(1)
        p,_,a=parents[r].forecast(q,x)
        parents[r].update(x,y,p,a,warm=True)
        warm.append([r,q,x,y])
    rows=[]
    for t in range(540):
        r=(5,9,18,5,14,9,5,18,9)[t%9]
        o=parents[r]
        x=[rng.getrandbits(1) for _ in range(W)]
        q=logistic(-o.adjustment(x))
        if r==5:
            y=int(x[3]==x[4])
        elif r==18:
            y=int(x[0]==x[1])
        elif r==9:
            y=int(x[1]==x[4])^(o.visits%2)
        else:
            y=rng.getrandbits(1)
        p,_,a=o.forecast(q,x)
        o.update(x,y,p,a)
        rows.append([r,q,x,y])
    return warm,rows


def fitted(mode,warm):
    refs={r:Oracle(W,r,pairs,mode) for r,pairs in DC.items()}
    for r,q,x,y in warm:
        o=refs[r]
        p,_,a=o.forecast(q,x)
        o.update(x,y,p,a,warm=True)
    for o in refs.values():
        o.at_cut()
    return refs


def fixture():
    warm,rows=technical_rows()
    d=dict(version=1,technical_seed=SEED,width=W,eligible=DC,warm_rows=warm,deployment_rows=rows,
           pair_order=list(combinations(range(W),2)),modes={})
    for mode in MODES:
        refs=fitted(mode,warm)
        events=[]
        snapshots=[]
        for step,(r,q,x,y) in enumerate(rows,1):
            o=refs[r]
            pre=o.visits+1
            candidate=o.candidate
            p,s,a=o.forecast(q,x)
            co=o.effective().tolist()
            o.update(x,y,p,a)
            if pre in (1,63,64,65,66,127,128,129,130,179,180):
                snapshots.append(dict(step=step,route=r,visit=pre,p=p,shadow=s,candidate=candidate,
                                      effective_pre=co,effective_post=o.effective().tolist(),next_candidate=o.candidate))
            if o.events and o.events[-1][0]==pre:
                _,pair,status,log_e5=o.events[-1]
                events.append(dict(step=step,route=r,route_visit=pre,pair=pair,status=status,log_e5=log_e5,
                                   coordinate=o.birth["coordinate"] if o.birth else None))
        d["modes"][mode]=dict(reviews=events,checkpoints=snapshots,
             births={r:o.birth for r,o in refs.items()},
             final_ages={r:o.age for r,o in refs.items()})
    return d


def verify_fixture(expected,actual):
    # Local math libraries can differ by a last bit. Discrete decisions are exact.
    if isinstance(expected,dict):
        assert set(expected)==set(actual)
        for key in expected:
            verify_fixture(expected[key],actual[key])
    elif isinstance(expected,list):
        assert len(expected)==len(actual)
        for a,b in zip(expected,actual,strict=True):
            verify_fixture(a,b)
    elif isinstance(expected,float):
        assert abs(expected-actual)<2e-12,(expected,actual)
    else:
        assert expected==actual,(expected,actual)


class Verification(unittest.TestCase):
    def test_issued_path_and_pair_coefficients(self):
        from birth_head import commission
        doc=json.loads((HERE/"birth_fixture.json").read_text())
        verify_fixture(doc,json.loads(json.dumps(fixture())))
        warm,rows=doc["warm_rows"],doc["deployment_rows"]
        forecasts={}
        for mode in MODES:
            refs=fitted(mode,warm)
            h=commission(W,tuple(DC),iter(warm),mode,allowed_pairs=DC if mode in FILTER else None)
            predictions=[]
            max_error=Counter()
            births={}
            for step,(r,q,x,y) in enumerate(rows,1):
                o=refs[r]
                actual,ticket=h.forecast(r,q,x)
                p,s,a=o.forecast(q,x)
                predictions.append(actual)
                max_error["forecast"]=max(max_error["forecast"],abs(actual-p))
                expected=o.effective()
                before=np.array([h.effective_pair(r,i,j) for i,j in o.pairs])
                max_error["effective_pair"]=max(max_error["effective_pair"],float(max(abs(before-expected))))
                if mode in SEARCH:
                    self.assertEqual(o.candidate,ticket.candidate_pair)
                    if s is not None:
                        max_error["shadow"]=max(max_error["shadow"],abs(s-ticket.shadow_probability))
                    else:
                        self.assertIsNone(ticket.shadow_probability)
                h.update(r,q,x,y,ticket)
                o.update(x,y,p,a)
                if mode in SEARCH:
                    event=h.last_test
                    ref_event=o.events[-1] if o.events and o.events[-1][0]==o.visits else None
                    self.assertEqual(bool(event and event["step"]==step),ref_event is not None)
                    if ref_event:
                        v,pair,status,value=ref_event
                        self.assertEqual((r,v,pair,status,64),(event["route"],event["route_visit"],tuple(event["pair"]),event["status"],event["age"]))
                        max_error["review_evidence"]=max(max_error["review_evidence"],abs(value-event["log_e5"]))
                    w=h.window(r)
                    self.assertEqual((o.candidate,o.age,o.visits),(w["candidate_pair"],w["age"],w["route_visit"]))
                if o.birth and o.birth["route_visit"]==o.visits:
                    event=h.last_birth
                    self.assertEqual((event["step"],event["route"],event["route_visit"],tuple(event["pair"]),event["coordinate"]),
                                     (step,r,o.visits,o.birth["pair"],o.birth["coordinate"]))
                    births[r]=step
                after=np.array([h.effective_pair(r,i,j) for i,j in o.pairs])
                max_error["effective_pair"]=max(max_error["effective_pair"],float(max(abs(after-o.effective()))))
            self.assertLess(max(max_error.values()),2e-11)
            if mode in GATED:
                self.assertEqual(set(births),{5,18})
            forecasts[mode]=np.asarray(predictions)
            RESULT[mode]=dict(maximum_errors=max_error,birth_steps=births,scored_rows=len(rows))
        for route in DC:
            ix=[k for k,row in enumerate(rows) if row[0]==route]
            b=doc["modes"]["selected"]["births"][str(route)]
            prefix=ix[:b["route_visit"]+1] if b else ix
            for arm in GATED:
                np.testing.assert_array_equal(forecasts[arm][prefix],forecasts["rank1"][prefix])
            if b:
                self.assertTrue(any(np.any(forecasts[arm][ix[len(prefix):]]!=forecasts["rank1"][ix[len(prefix):]]) for arm in GATED))
        self.assertEqual(doc["modes"]["selected"]["births"]["5"]["coordinate"],3)
        self.assertEqual(doc["modes"]["blind"]["births"]["5"]["coordinate"],2)

    def test_cube_at_actual_boundary_and_next_gradient(self):
        from birth_head import commission
        doc=json.loads((HERE/"birth_fixture.json").read_text())
        hs={m:commission(W,tuple(DC),iter(doc["warm_rows"]),m,allowed_pairs=DC if m in FILTER else None)
            for m in (*GATED,"rank1")}
        clock=Counter()
        cube=list(product(range(2),repeat=W))
        birth=doc["modes"]["selected"]["births"]["5"]["route_visit"]
        checked=0
        for r,q,x,y in doc["deployment_rows"]:
            for h in hs.values():
                _,t=h.forecast(r,q,x)
                h.update(r,q,x,y,t)
            clock[r]+=1
            if r!=5 or clock[r] not in (birth,birth+1):
                continue
            by_mode={m:np.array([h.forecast(5,.4,xx)[0] for xx in cube]) for m,h in hs.items()}
            for mode in GATED:
                if clock[r]==birth:
                    np.testing.assert_array_equal(by_mode[mode],by_mode["rank1"])
                else:
                    self.assertGreater(max(abs(by_mode[mode]-by_mode["rank1"])),1e-6)
            checked+=1
        self.assertEqual(checked,2)
        RESULT["cube"]=dict(inputs=len(cube),route=5,qualifying_visit=birth,at_birth_bit_exact=True,
                            all_three_diverge_after_one_trained_label=True)


if __name__=="__main__":
    if sys.argv[1:]==["--emit-fixture"]:
        (HERE/"birth_fixture.json").write_text(json.dumps(fixture(),separators=(",",":"),allow_nan=False)+"\n")
    else:
        result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Verification))
        if not result.wasSuccessful():
            raise SystemExit(1)
        receipt=dict(status="PASS",tests=result.testsRun,details=RESULT,
            sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                    (Path(__file__),HERE/"birth_fixture.json",HERE/"birth_head.py")})
        (HERE/"verification.json").write_text(json.dumps(receipt,indent=2,allow_nan=False)+"\n")
