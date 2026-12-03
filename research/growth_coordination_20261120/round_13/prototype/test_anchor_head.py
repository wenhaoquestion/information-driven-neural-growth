"""Independent probability-domain forecasts, delayed confirmations and commissioning checks."""
from collections import Counter
import hashlib
from itertools import product
import json
import math
from pathlib import Path
import sys
import unittest

import numpy as np


HERE=Path(__file__).resolve().parent
MODES=("base","warm_anchor","warm_two","immediate","bank","single","protected")
GATED=("single","protected")
RESIDUAL=("warm_two","immediate","bank","protected")
PAIRS=((0,1),(0,4),(2,3),(3,4))
OFF=(-1.,-.5,.5,1.)
WARM=4; WIDTH=5
REPORT={}


def clocks(n,delay):
    for t in range(n):
        if t>=delay: yield "release",t-delay,False
        yield "issue",t,False
    for t in range(max(0,n-delay),n):
        yield "release",t,True


def case_rows(neutral_warm=False):
    # Distinct dictionary pairs (2,3) and (3,4) remain observational aliases.
    # The repeated cube gives stable sufficient evidence on changing correction laws.
    panels=[]
    for t in range(44):
        q=[]; z=[]; y=[]
        reps=(12,16,20)[t%3]
        for k,bits in enumerate(product((-1,1),repeat=4)):
            x=(*bits,bits[2])
            ab=x[0]*x[1]; cd=x[2]*x[3]
            q0=(.42,.5,.58)[(t+k)%3]
            correction=ab if t<8 or t>=36 else ab-cd if t<16 else -cd if t<27 else 0.
            if neutral_warm and t<WARM:
                q0=.5
                correction=0.
            eta=math.log(q0/(1-q0))+correction
            pos=round(reps/(1+math.exp(-eta)))
            for rep in range(reps):
                q.append(q0); z.append(x)
                y.append(None if t in (9,17) or t%6==4 and (k+rep)%17==0 else int(rep<pos))
        panels.append((np.array(q),np.array(z,dtype=np.int8),y))
    return panels


class Reference:
    def __init__(self,mode,allowed,warm=WARM):
        self.mode=mode; self.warm=warm
        self.entries=[None]+[(i,j,d) for i,j in allowed for d in OFF]
        self.n=len(self.entries)
        self.raw=np.zeros(self.n)
        self.scores=np.zeros(self.n)
        self.pool=list(range(self.n))
        self.weights=np.zeros(self.n)
        self.prior=self.weights.copy()
        self.pending=None; self.buffer={}; self.arrived=[]
        self.anchor=None; self.occupied=0; self.last=-1; self.events=[]

    def predictions(self,q,z,anchor):
        correction=0.
        if anchor:
            i,j,d=self.entries[anchor]
            correction=d*z[:,i]*z[:,j]
        preds=np.empty((self.n,len(q)))
        for k,e in enumerate(self.entries):
            shift=correction
            if e:
                i,j,d=e
                shift=shift + d*z[:,i]*z[:,j]
            preds[k]=q/(q+(1-q)*np.exp(-shift))
        return preds

    def observe(self,pred,y,bank=False):
        keep=np.isin(y,[0,1])
        labels=y[keep]
        total=-np.log(np.where(labels,pred[:,keep],1-pred[:,keep])).sum(axis=1)
        score=total[0]-total
        if bank and len(labels):
            ids=self.pool
            weights=self.weights[ids]*np.exp(-total[ids]/len(labels))
            self.weights[ids]=.95*weights/weights.sum()+.05*self.prior[ids]
        return score

    def commission(self):
        self.anchor=int(np.argmax(np.round(self.raw,12)))
        self.pool=[i for i,e in enumerate(self.entries)
                   if not e or not self.anchor or self.entries[self.anchor][:2]!=e[:2]]
        self.prior[self.pool]=1. if len(self.pool)==1 else .5/(len(self.pool)-1)
        if len(self.pool)>1: self.prior[0]=.5
        self.weights=self.prior.copy()
        for q,z,y in self.arrived:
            gp=self.predictions(q,z,self.anchor)
            self.scores=2**(-.25)*self.scores+self.observe(gp,y,bank=True)
        if self.mode=="single":
            self.occupied=self.anchor
        if self.mode=="warm_two":
            self.occupied=self.best(self.scores,self.pool)

    @staticmethod
    def best(scores,ids):
        return ids[int(np.argmax(np.round(scores[ids],12)))]

    def issue(self,t,q,z):
        self.last=t
        if t==self.warm:
            self.commission()
        warm=t<self.warm
        prefix=self.anchor if not warm and self.mode in ("warm_anchor",*RESIDUAL) else 0
        pred=self.predictions(q,z,prefix)
        nominee=None
        if not warm and self.mode=="immediate":
            self.occupied=self.best(self.scores,self.pool)
        if not warm and self.mode in GATED and self.pending is None:
            pool=self.pool if self.mode=="protected" else list(range(self.n))
            scores=self.scores if self.mode=="protected" else self.raw
            best=self.best(scores,pool)
            if np.round(scores[best],12)>np.round(scores[self.occupied],12):
                self.pending=t; nominee=best
        i=self.occupied
        p=self.weights@pred if self.mode=="bank" and not warm else pred[i]
        s=pred[nominee] if nominee is not None else None
        self.buffer[t]=(q.copy(),z.copy(),p.copy(),s.copy() if s is not None else None,i,nominee)
        return p,s,nominee

    def release(self,t,labels,terminal):
        q,z,p,s,old,nom=self.buffer.pop(t)
        y=np.array([np.nan if x is None else x for x in labels],dtype=float)
        valid=np.isin(y,[0,1])
        n=int(valid.sum())
        review=None
        if nom is not None:
            getloss=lambda x: float(-np.log(np.where(y[valid],x[valid],1-x[valid])).sum())
            a,b=getloss(p),getloss(s)
            qualified=n>0 and a-b>=math.log(10)
            installed=qualified and not terminal
            if installed: self.occupied=nom
            review=dict(block_id=t,incumbent_id=old,nominee_id=nom,incumbent_loss=a,nominee_loss=b,gain=a-b,
                        qualified=qualified,installed=installed,effective_issue_id=self.last+1 if installed else None,
                        action=("fill" if old==0 else "delete" if nom==0 else "swap") if installed else None,valid_count=n)
            self.events.append(review)
            self.pending=None
        if self.anchor is None:
            self.arrived.append((q,z,y))
        if self.anchor is None or self.mode=="single":
            self.raw=2**(-.25)*self.raw+self.observe(self.predictions(q,z,0),y)
        if self.anchor is not None and self.mode in ("protected","bank","immediate"):
            self.scores=2**(-.25)*self.scores+self.observe(self.predictions(q,z,self.anchor),y,bank=self.mode=="bank")
        return review


def fixture():
    d=dict(version=1,width=WIDTH,warm_blocks=WARM,allowed_pairs=PAIRS,input_generator="case_rows",
           alias_pairs=[[2,3],[3,4]],fixtures={})
    for neutral in (False,True):
        rows=case_rows(neutral)
        for lag in (1,2):
            key=f"{'empty' if neutral else 'nonempty'}_warm_lag{lag}"
            modes={}
            for mode in MODES:
                ref=Reference(mode,PAIRS)
                snaps=[]
                for op,t,terminal in clocks(len(rows),lag):
                    q,z,y=rows[t]
                    if op=="release":
                        ref.release(t,y,terminal)
                    else:
                        p,s,nom=ref.issue(t,q,z)
                        if t in (0,2,4,5,6,15,27,43) or nom is not None:
                            snaps.append(dict(block=t,anchor=ref.anchor,occupied=ref.occupied,nominee=nom,
                                pending=ref.pending,p=[float(p[0]),float(p[-1])],
                                shadow=None if s is None else [float(s[0]),float(s[-1])]))
                modes[mode]=dict(anchor=ref.anchor,original_residual_ids=ref.pool,issues=snaps,reviews=ref.events)
            d["fixtures"][key]=modes
    return d


def close(actual,expected):
    for key,value in expected.items():
        if isinstance(value,float):
            assert abs(value-actual[key])<2e-10,(key,value,actual[key])
        else:
            assert actual[key]==value,(key,value,actual[key])


def make(mode,delay,allowed=PAIRS):
    from anchor_head import AnchorHead
    return AnchorHead(WIDTH,mode,delay,WARM,allowed_pairs=allowed)


def check_fixture(actual,expected):
    if isinstance(expected,dict):
        assert set(actual)==set(expected)
        for key,v in expected.items():
            check_fixture(actual[key],v)
    elif isinstance(expected,list):
        assert len(actual)==len(expected)
        for a,b in zip(actual,expected,strict=True):
            check_fixture(a,b)
    elif isinstance(expected,float):
        assert abs(actual-expected)<2e-10
    else:
        assert actual==expected


class Technical(unittest.TestCase):
    def test_issued_and_frozen_reviews(self):
        doc=json.loads((HERE/"anchor_fixture.json").read_text())
        check_fixture(doc,json.loads(json.dumps(fixture())))
        for neutral in (False,True):
            rows=case_rows(neutral)
            for lag in (1,2):
                outcomes={}
                for mode in MODES:
                    native=make(mode,lag)
                    ref=Reference(mode,PAIRS)
                    error=0.
                    types=Counter()
                    for op,t,term in clocks(len(rows),lag):
                        q,z,y=rows[t]
                        if op=="issue":
                            bc,zc=q.copy(),z.copy()
                            panel=native.issue(t,bc,zc)
                            expected,shadow,nom=ref.issue(t,q,z)
                            self.assertEqual(nom,panel.nominee_id)
                            self.assertEqual(ref.pending,panel.pending_review_block)
                            self.assertEqual(ref.anchor if mode!="base" else None,panel.anchor_id)
                            if t>=WARM and mode!="base":
                                self.assertEqual(tuple(ref.pool),native.residual_ids)
                                if mode=="bank":
                                    np.testing.assert_allclose(native.weights,ref.weights,rtol=0,atol=3e-13)
                                if mode in ("protected","immediate","warm_two"):
                                    self.assertEqual(ref.occupied,panel.incumbent_id)
                                    self.assertEqual(tuple(i for i in (ref.anchor,ref.occupied) if i),panel.served_ids)
                                if mode=="single":
                                    self.assertEqual(ref.occupied,panel.incumbent_id)
                            if t==WARM and mode!="base":
                                rec=native.commission_receipt
                                self.assertEqual(rec["anchor_id"],ref.anchor)
                                self.assertEqual(list(rec["arrived_warm_block_ids"]),list(range(WARM-lag+1)))
                                self.assertEqual(list(rec["pending_warm_block_ids"]),list(range(WARM-lag+1,WARM)))
                            error=max(error,float(max(abs(expected-panel.probabilities))))
                            if shadow is None:
                                self.assertIsNone(panel.shadow_probabilities)
                            else:
                                error=max(error,float(max(abs(shadow-panel.shadow_probabilities))))
                            self.assertFalse(panel.probabilities.flags.writeable)
                            bc[:]=.013; zc[:]=1
                        else:
                            expected=ref.release(t,y,term)
                            received=native.release(t,y,terminal=term)
                            self.assertEqual(received["valid_count"],sum(v is not None for v in y))
                            self.assertEqual(expected is None,received["review"] is None)
                            if expected:
                                close(received["review"],expected)
                                if expected["installed"]: types[expected["action"]]+=1
                    self.assertLess(error,1e-12)
                    if mode in GATED:
                        self.assertGreater(sum(types.values()),0)
                    if mode=="protected":
                        self.assertGreater(types["fill"],0);self.assertGreater(types["delete"],0)
                    self.assertEqual(ref.anchor,0 if neutral else 4)
                    outcomes[mode]=dict(error=error,changes=dict(types),anchor=ref.anchor)
                REPORT[f"{neutral=}_lag{lag}"]=outcomes

    def test_no_terminal_installation_after_qualified_opening(self):
        rows=case_rows()
        for delay in (1,2):
            for mode in GATED:
                reference=Reference(mode,PAIRS)
                for op,t,terminal in clocks(len(rows),delay):
                    q,z,y=rows[t]
                    if op=="issue":
                        reference.issue(t,q,z)
                    else:
                        rev=reference.release(t,y,terminal)
                        if rev and rev["qualified"]:
                            break
                end=rev["block_id"]+1
                h=make(mode,delay); ref=Reference(mode,PAIRS)
                terminal_n=0
                for op,t,terminal in clocks(end,delay):
                    q,z,y=rows[t]
                    if op=="issue":
                        ref.issue(t,q,z); h.issue(t,q,z)
                        if t>=delay-1 and t+1<end:
                            with self.assertRaises(ValueError):
                                h.issue(t+1,q,z)
                    else:
                        expect=ref.release(t,y,terminal)
                        receipt=h.release(t,y,terminal=terminal)
                        if expect and terminal:
                            self.assertTrue(receipt["review"]["qualified"])
                            self.assertFalse(receipt["review"]["installed"])
                            self.assertIsNone(receipt["review"]["effective_issue_id"])
                            terminal_n+=1
                self.assertEqual(terminal_n,1)
                with self.assertRaises(ValueError):
                    h.issue(end,rows[0][0],rows[0][1])
        REPORT["terminal_cases"]=4

    def test_empty_catalog_and_empty_only_residual(self):
        for allowed in ((),((0,1),)):
            for mode in MODES:
                rows=case_rows()[:10]
                h=make(mode,2,allowed); o=Reference(mode,allowed)
                for op,t,terminal in clocks(len(rows),2):
                    q,z,y=rows[t]
                    if op=="issue":
                        panel=h.issue(t,q,z); p,s,n=o.issue(t,q,z)
                        np.testing.assert_allclose(p,panel.probabilities,atol=2e-14,rtol=0)
                        self.assertEqual(n,panel.nominee_id)
                    else:
                        o.release(t,y,terminal); h.release(t,y,terminal=terminal)
                self.assertEqual(o.pool,[0])
        REPORT["empty_residual_cases"]=14


if __name__=="__main__":
    if sys.argv[1:]==["--emit-fixture"]:
        (HERE/"anchor_fixture.json").write_text(json.dumps(fixture(),separators=(",",":"),allow_nan=False)+"\n")
    else:
        result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Technical))
        if not result.wasSuccessful(): raise SystemExit(1)
        paths=(Path(__file__),HERE/"anchor_fixture.json",HERE/"anchor_head.py")
        (HERE/"verification.json").write_text(json.dumps(dict(status="PASS",details=REPORT,
                sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2,allow_nan=False)+"\n")
