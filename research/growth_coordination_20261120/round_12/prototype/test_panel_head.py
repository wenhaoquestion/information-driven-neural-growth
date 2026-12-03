"""Independent probability-domain delayed-panel reference, fixture and API tests."""
from collections import Counter, deque
import hashlib
from itertools import product
import json
import math
from pathlib import Path
import sys
import unittest

import numpy as np

HERE=Path(__file__).resolve().parent
MODES=("base","warm_fixed","immediate","bank","permanent","replaceable")
GATED=("permanent","replaceable")
ELIG=((0,1),(2,3))
WIDTH,WARM=4,4
SHIFT=(-1.,-.5,.5,1.)
DECAY=2**(-.25)


class Reference:
    def __init__(self,mode,allowed,warm):
        self.mode=mode
        self.entries=[None]+[(i,j,d) for i,j in sorted(allowed) for d in SHIFT]
        self.n=len(self.entries)
        self.warm=warm
        self.score=np.zeros(self.n)
        self.prior=np.ones(self.n) if self.n==1 else np.r_[.5,np.full(self.n-1,.5/(self.n-1))]
        self.weights=self.prior.copy()
        self.resident=0
        self.pending=None
        self.stopped=False
        self.last=-1
        self.panels={}
        self.events=[]

    def candidates(self,q,z):
        q=np.asarray(q)
        z=np.asarray(z)
        preds=np.empty((self.n,len(q)))
        preds[0]=q
        for i,entry in enumerate(self.entries[1:],1):
            a,b,d=entry
            # Probability-domain odds changes, independent of production logits.
            preds[i]=q/(q+(1-q)*np.exp(-d*z[:,a]*z[:,b]))
        return preds

    def issue(self,t,q,z):
        pred=self.candidates(q,z)
        top=int(np.argmax(np.round(self.score,12)))
        nominee=None
        if self.mode=="immediate" or (self.mode=="warm_fixed" and t==self.warm):
            self.resident=top
        if self.mode in GATED and t>=self.warm and self.pending is None and not self.stopped:
            if round(float(self.score[top]),12)>round(float(self.score[self.resident]),12):
                nominee=top
                self.pending=t
        incumbent=None if self.mode=="bank" else self.resident
        p=self.weights@pred if self.mode=="bank" else pred[incumbent].copy()
        shadow=None if nominee is None else pred[nominee].copy()
        self.panels[t]=(pred,p.copy(),shadow,incumbent,nominee)
        self.last=t
        return p,shadow,incumbent,nominee,self.pending

    def release(self,t,labels,terminal):
        pred,p,shadow,incumbent,nominee=self.panels.pop(t)
        y=np.array([float("nan") if v is None else float(v) for v in labels])
        keep=np.isin(y,(0.,1.))
        v=y[keep]
        loss=-np.log(np.where(v,pred[:,keep],1-pred[:,keep]))
        totals=loss.sum(axis=1)
        n=len(v)
        review=None
        if self.pending==t:
            s=float(-np.log(np.where(v,p[keep],1-p[keep])).sum())
            c=float(-np.log(np.where(v,shadow[keep],1-shadow[keep])).sum())
            gain=s-c
            qualifies=bool(n and gain>=math.log(10))
            install=qualifies and not terminal
            if install:
                self.resident=nominee
                self.stopped=self.mode=="permanent"
            action=("fill" if incumbent==0 else "delete" if nominee==0 else "swap") if install else None
            review=dict(block_id=t,incumbent_id=incumbent,nominee_id=nominee,valid_count=n,
                        incumbent_loss=s,nominee_loss=c,gain=gain,qualified=qualifies,installed=install,
                        action=action,effective_issue_id=self.last+1 if install else None,threshold=math.log(10))
            self.events.append(review)
            self.pending=None
        if self.mode=="bank" and n:
            # Normalize geometric-mean expert likelihoods from this issued panel.
            self.weights*=np.exp(-totals/n)
            self.weights/=sum(self.weights)
            self.weights=.95*self.weights+.05*self.prior
        if self.mode in (*GATED,"immediate","warm_fixed") and not self.stopped:
            if self.mode!="warm_fixed" or self.last<self.warm:
                self.score=DECAY*self.score+(totals[0]-totals)
        return dict(block_id=t,row_count=len(y),valid_count=n,terminal=terminal,review=review)


def data():
    panels=[]
    for t in range(40):
        # Balanced full-cube cases; unequal block lengths, row-level omissions,
        # and one all-missing pending review after each clock's cut.
        qs=[]; signs=[]; labels=[]
        for rep in range((4,6,8,10)[t%4]):
            for k,z in enumerate(product((-1,1),repeat=WIDTH)):
                qs.append((.42,.55,.59,.47)[(t+k//4)%4])
                signs.append(z)
                if t<9:
                    y=int(z[0]==z[1])
                elif t<20:
                    y=int(z[2]!=z[3])
                else:
                    y=rep%2
                if t in (4,13) or (t%5==1 and (len(qs)+t)%11==0):
                    y=None
                labels.append(y)
        panels.append((qs,signs,labels))
    return panels


def clocks(rows,delay):
    for t in range(len(rows)):
        if t>=delay:
            yield "release",t-delay,False
        yield "issue",t,False
    for t in range(max(0,len(rows)-delay),len(rows)):
        yield "release",t,True


def signature(panel):
    p,s,i,n,pending=panel
    return dict(incumbent_id=i,nominee_id=n,pending_review_block=pending,
                served=[float(p[0]),float(p[-1])],shadow=[float(s[0]),float(s[-1])] if s is not None else None)


def fixture():
    rows=data()
    doc=dict(version=1,width=WIDTH,warm_blocks=WARM,allowed_pairs=ELIG,
             input_generator="test_panel_head.data",case_sha256=hashlib.sha256(json.dumps(rows,separators=(",",":")).encode()).hexdigest(),
             block_rows=[len(r[0]) for r in rows],valid_rows=[sum(y is not None for y in r[2]) for r in rows],
             clocks={},terminal={},warm_boundary={})
    for delay in (1,2):
        modes={}
        for mode in MODES:
            h=Reference(mode,ELIG,WARM)
            sampled=[]
            for op,t,terminal in clocks(rows,delay):
                q,z,y=rows[t]
                if op=="issue":
                    p=h.issue(t,q,z)
                    if t in (0,2,3,4,5,6,7,9,10,11,13,19,20,21,27,31,39) or p[3] is not None:
                        sampled.append(dict(block_id=t,**signature(p)))
                else:
                    h.release(t,y,terminal)
            modes[mode]=dict(issues=sampled,reviews=h.events,final_weights=h.weights.tolist() if mode=="bank" else None)
        doc["clocks"][str(delay)]=modes
        ref=Reference("replaceable",ELIG,WARM)
        for op,t,terminal in clocks(rows[:WARM+1],delay):
            q,z,y=rows[t]
            if op=="issue":
                ref.issue(t,q,z)
            else:
                labels=[int(a[0]==a[1]) for a in z] if t==WARM else y
                ref.release(t,labels,terminal)
        doc["terminal"][str(delay)]=ref.events[-1]
        ref=Reference("warm_fixed",ELIG,2)
        issued=[]
        for op,t,terminal in clocks(boundary_rows(),delay):
            q,z,y=boundary_rows()[t]
            if op=="issue":
                issued.append(ref.issue(t,q,z)[2])
            else:
                ref.release(t,y,terminal)
        doc["warm_boundary"][str(delay)]=issued
    return doc


def boundary_rows():
    cube=list(product((-1,1),repeat=WIDTH))
    rows=[]
    for t,n in enumerate((1,12,3,2)):
        z=cube*n
        y=[int(a[0]==a[1]) if t==0 else int(a[2]!=a[3]) for a in z]
        rows.append(([.5]*len(z),z,y))
    return rows


def same(expected,actual):
    if isinstance(expected,dict):
        for key,v in expected.items():
            same(v,actual[key])
    elif isinstance(expected,list):
        assert len(expected)==len(actual)
        for x,y in zip(expected,actual,strict=True):
            same(x,y)
    elif isinstance(expected,(float,np.floating)):
        assert math.isclose(expected,actual,abs_tol=2e-10,rel_tol=1e-12),(expected,actual)
    else:
        assert expected==actual,(expected,actual)


def make(mode,delay,dictionary=ELIG,warm=WARM):
    from panel_head import PanelHead
    return PanelHead(WIDTH,mode,delay,warm,allowed_pairs=dictionary)


class PanelTest(unittest.TestCase):
    def test_cut_with_overturning_unreleased_warm_panel(self):
        winners={}
        rows=boundary_rows()
        for delay in (1,2):
            h=make("warm_fixed",delay,warm=2)
            issued=[]
            for op,t,terminal in clocks(rows,delay):
                q,z,y=rows[t]
                if op=="issue":
                    issued.append(h.issue(t,q,z).incumbent_id)
                else:
                    h.release(t,y,terminal=terminal)
            winners[delay]=issued[2]
            self.assertEqual(issued[:2],[0,0])
            self.assertEqual(issued[2],issued[3])
        self.assertEqual(winners,{1:5,2:4})
        RESULTS["warm_winner_by_delay"]=winners

    def test_interleaved_clocks_and_trajectories(self):
        doc=json.loads((HERE/"panel_fixture.json").read_text())
        same(doc,json.loads(json.dumps(fixture())))
        rows=data()
        info={}
        for delay in (1,2):
            for mode in MODES:
                o=Reference(mode,ELIG,WARM)
                h=make(mode,delay)
                live={}
                err=0.
                action=Counter()
                for op,t,terminal in clocks(rows,delay):
                    q,z,y=rows[t]
                    if op=="issue":
                        qq=np.array(q); zz=np.array(z)
                        p,s,i,n,pending=o.issue(t,q,z)
                        panel=h.issue(t,qq,zz)
                        self.assertEqual((i,n,pending),(panel.incumbent_id,panel.nominee_id,panel.pending_review_block))
                        err=max(err,float(max(abs(p-panel.probabilities))))
                        self.assertEqual(s is None,panel.shadow_probabilities is None)
                        if s is not None:
                            err=max(err,float(max(abs(s-panel.shadow_probabilities))))
                        self.assertFalse(panel.probabilities.flags.writeable)
                        qq[:]=.01
                        zz[:]=1
                        live[t]=(panel,p.copy(),None if s is None else s.copy())
                    else:
                        panel,p,s=live.pop(t)
                        np.testing.assert_allclose(p,panel.probabilities,rtol=0,atol=2e-14)
                        if s is not None:
                            np.testing.assert_allclose(s,panel.shadow_probabilities,rtol=0,atol=2e-14)
                        target=[(np.nan if i%2 else -1) if v is None else v for i,v in enumerate(y)]
                        expected=o.release(t,y,terminal)
                        result=h.release(t,target,terminal=terminal)
                        same(expected,result)
                        if expected["review"]:
                            e=expected["review"]
                            action[str(e["action"])]+=1
                            if e["valid_count"]==0:
                                self.assertFalse(e["qualified"])
                        if mode=="bank":
                            np.testing.assert_allclose(o.weights,h.weights,rtol=0,atol=4e-14)
                        if mode in (*GATED,"warm_fixed","immediate") and h.scores is not None:
                            np.testing.assert_allclose(o.score,h.scores,rtol=0,atol=5e-11)
                self.assertEqual(live,{})
                self.assertLess(err,2e-14)
                if mode=="replaceable":
                    self.assertGreaterEqual(action["fill"],1)
                    self.assertGreaterEqual(action["swap"],1)
                    self.assertGreaterEqual(action["delete"],1)
                if mode=="permanent":
                    self.assertEqual(sum(action[k] for k in ("fill","swap","delete")),1)
                info[f"{delay}_{mode}"]=dict(max_probability_error=err,reviews=dict(action))
        RESULTS["streams"]=info

    def test_terminal_qualifies_without_installing_and_fifo_barrier(self):
        rows=data()
        for delay in (1,2):
            # Provide a fresh, valid first scored review then stop issuing before its
            # release. The intervening warm or scored issues remain immutable.
            subset=rows[:WARM+1]
            h=make("replaceable",delay)
            o=Reference("replaceable",ELIG,WARM)
            qualified=False
            for op,t,terminal in clocks(subset,delay):
                q,z,y=subset[t]
                if t==WARM:
                    y=[int(a[0]==a[1]) for a in z]
                if op=="issue":
                    o.issue(t,q,z)
                    h.issue(t,q,z)
                    if t+1>=delay and t+1<len(subset):
                        with self.assertRaises(ValueError):
                            h.issue(t+1,q,z)
                else:
                    if len(o.panels)>1:
                        with self.assertRaises(ValueError):
                            h.release(t+1,subset[t+1][2],terminal=terminal)
                    expect=o.release(t,y,terminal)
                    receipt=h.release(t,y,terminal=terminal)
                    same(expect,receipt)
                    if receipt["review"]:
                        self.assertTrue(receipt["review"]["qualified"])
                        self.assertFalse(receipt["review"]["installed"])
                        qualified=True
            self.assertTrue(qualified)
            with self.assertRaises(ValueError):
                h.issue(len(subset),rows[0][0],rows[0][1])
            with self.assertRaises(ValueError):
                h.release(WARM,rows[WARM][2],terminal=True)
        RESULTS["terminal_qualified_clocks"]=[1,2]

    def test_empty_table_bank_and_test_censor(self):
        rows=data()[:8]
        for mode in MODES:
            h=make(mode,2,())
            for op,t,term in clocks(rows,2):
                q,z,y=rows[t]
                if op=="issue":
                    p=h.issue(t,q,z)
                    np.testing.assert_array_equal(p.probabilities,np.asarray(q))
                    self.assertIsNone(p.nominee_id)
                else:
                    self.assertIsNone(h.release(t,y,terminal=term)["review"])
            if mode=="bank":
                np.testing.assert_array_equal(h.weights,[1.])
        RESULTS["empty_dictionary_arms"]=list(MODES)


RESULTS={}
if __name__=="__main__":
    if sys.argv[1:]==["--emit-fixture"]:
        (HERE/"panel_fixture.json").write_text(json.dumps(fixture(),separators=(",",":"),allow_nan=False)+"\n")
    else:
        result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(PanelTest))
        if not result.wasSuccessful():
            raise SystemExit(1)
        doc=dict(status="PASS",details=RESULTS,sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                      (Path(__file__),HERE/"panel_fixture.json",HERE/"panel_head.py")})
        (HERE/"verification.json").write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")
