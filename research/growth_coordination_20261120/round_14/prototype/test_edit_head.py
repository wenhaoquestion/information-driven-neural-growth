"""Deterministic probability-domain oracle using exhaustive small polynomial catalogs."""
from collections import Counter
from itertools import combinations,product
import hashlib
import json
import math
from pathlib import Path
import sys
import unittest

import numpy as np

HERE=Path(__file__).resolve().parent
MODES=("base","warm_anchor","warm_two","immediate","mixture","mutable_one","protected_two","mutable_two")
GATED=MODES[-3:]
EDIT=(*GATED,"immediate")
PAIR=((0,1),(2,3),(3,4))
WARM=5
OFFSETS=(-1.,-.5,.5,1.)
RESULT={}


def chronology(n,delay):
    for t in range(n):
        if t>=delay: yield "release",t-delay,False
        yield "issue",t,False
    for b in range(max(n-delay,0),n): yield "release",b,True


def rows(tie=False):
    # Pairs (2,3) and (3,4) are equal on these observations but retain distinct IDs.
    rr=[]
    for t in range(30 if tie else 39):
        q=[];z=[];y=[]
        reps=(18,24,30)[t%3]
        for k,raw in enumerate(product((-1,1),repeat=4)):
            x=(*raw,raw[2]); a=x[0]*x[1]; b=x[2]*x[3]
            h=(-.34,.12,.48)[(t+k)%3]
            if tie:
                x=(raw[0],raw[1],raw[0],raw[1],raw[0]);a=x[0]*x[1]; h=0.
                signal=(.5 if t<8 else 1.)*a
            else:
                signal=a if t<8 else a-b if t<19 else -b if t<30 else b
            p=1/(1+math.exp(-h-signal)); n=round(reps*p)
            for v in range(reps):
                q.append(1/(1+math.exp(-h))); z.append(x)
                y.append(None if not tie and (t in (8,12,27) or t%5==4 and (v+k)%23==0) else int(v<n))
        rr.append((np.array(q),np.array(z,np.int8),y))
    return rr


class Oracle:
    def __init__(self,mode,pairs=PAIR):
        self.mode=mode
        self.cat=(None,)+tuple((i,j,d) for i,j in pairs for d in OFFSETS)
        self.models=[()]+[(i,) for i in range(1,len(self.cat))]
        self.models.extend((i,j) for i,j in combinations(range(1,len(self.cat)),2) if self.cat[i][:2]!=self.cat[j][:2])
        self.idx={s:i for i,s in enumerate(self.models)}
        self.single=list(range(len(self.cat)))
        self.anchor=None;self.res=();self.pending=None;self.issued={};self.hist=[];self.warmgain=np.zeros(len(self.cat))
        self.nom=None;self.ranks=[];self.events=[];self.last=-1
        if mode=="mixture":
            self.children=[Oracle(m,pairs) for m in ("protected_two","mutable_one")]

    def expression(self,q,z):
        term=[np.zeros(len(q))]+[d*z[:,i]*z[:,j] for i,j,d in self.cat[1:]]
        result=[]
        for S in self.models:
            if not S:
                result.append(q)
            else:
                delta=sum((term[i] for i in S))
                result.append(q/(q+(1-q)*np.exp(-delta)))
        return np.asarray(result)

    def cut(self):
        self.anchor=int(np.argmax(np.round(self.warmgain,12)))
        self.res=(self.anchor,) if self.anchor else ()
        if self.mode=="base": self.res=()
        if self.mode=="warm_two":
            eligible=[s for s in self.models if (self.anchor in s if self.anchor else len(s)<=1)]
            gains={s:0. for s in eligible}
            for t,loss in self.hist:
                for s in eligible:
                    gains[s]=2**(-.25)*gains[s]+loss[self.idx[self.res]]-loss[self.idx[s]]
            self.res=min(eligible,key=lambda s:(-float(np.round(gains[s],12)),len(s),s))

    def neighbors(self):
        S=set(self.res)
        maxlen=1 if self.mode=="mutable_one" or self.mode=="protected_two" and not self.anchor else 2
        return [s for s in self.models if len(s)<=maxlen and (self.mode!="protected_two" or not self.anchor or self.anchor in s)
                and max(len(S-set(s)),len(set(s)-S))<=1]

    def issue(self,t,q,z):
        if self.mode=="mixture":
            left,right=(h.issue(t,q,z)[0] for h in self.children)
            return .5*(left+right),None,None
        self.last=t
        if t==WARM: self.cut()
        vals=self.expression(q,z)
        nom=None
        if t>=WARM and self.mode in EDIT and self.pending is None:
            states=self.neighbors()
            costs=sum((v for _,v in self.hist[-4:]),start=np.zeros(len(self.models)))
            ordered=sorted(states,key=lambda s:(float(np.round(costs[self.idx[s]],10)),len(s),s))
            best=ordered[0]
            strict=np.round(costs[self.idx[best]],10)<np.round(costs[self.idx[self.res]],10)
            val=np.round(costs[self.idx[best]],10)
            self.ranks.append(dict(issue=t,history=[j for j,_ in self.hist[-4:]],old=self.res,winner=best,
                count=len(states),strict=bool(strict),cost=float(val),
                tied_sizes=sorted({len(s) for s in states if np.round(costs[self.idx[s]],10)==val})))
            if strict:
                if self.mode=="immediate": self.res=best
                else:
                    self.pending=t; nom=best
        p=vals[self.idx[self.res]]
        sh=vals[self.idx[nom]] if nom is not None else None
        self.issued[t]=(vals,self.res,nom)
        return p,sh,nom

    def release(self,t,y,terminal=False):
        if self.mode=="mixture":
            for h in self.children: h.release(t,y,terminal)
            return None
        vals,old,nom=self.issued.pop(t)
        yy=np.array([np.nan if v is None else v for v in y])
        v=np.isin(yy,(0,1)); n=int(v.sum())
        loss=-np.log(np.where(yy[v],vals[:,v],1-vals[:,v])).sum(axis=1)
        self.hist.append((t,loss))
        if self.anchor is None:
            self.warmgain=2**(-.25)*self.warmgain+loss[0]-loss[self.single]
        if nom is None: return
        L1,L2=loss[self.idx[old]],loss[self.idx[nom]]
        gain=float(L1-L2); qualifies=bool(n and gain>=math.log(10)); installed=qualifies and not terminal
        self.pending=None
        if installed: self.res=nom
        rec=dict(block_id=t,incumbent=old,challenger=nom,gain=gain,valid_count=n,
                 qualified=qualifies,installed=installed,effective=self.last+1 if installed else None)
        self.events.append(rec)
        return rec


def fixture():
    doc=dict(version=1,width=5,warm_blocks=WARM,allowed_pairs=PAIR,source="test_edit_head.rows",clocks={})
    for tie in (False,True):
        data=rows(tie)
        for delay in (1,2):
            modes={}
            for m in MODES:
                o=Oracle(m)
                sample=[]
                for op,t,terminal in chronology(len(data),delay):
                    q,z,y=data[t]
                    if op=="release": o.release(t,y,terminal)
                    else:
                        p,sh,nom=o.issue(t,q,z)
                        if t in (0,4,5,6,8,12,15,18,22,28,34,38) or nom is not None:
                            sample.append(dict(block=t,p0=float(p[0]),plast=float(p[-1]),challenge=nom,
                                shadow=None if sh is None else [float(sh[0]),float(sh[-1])]))
                modes[m]=dict(checkpoints=sample,events=o.events,ranks=o.ranks if m in EDIT else [])
            doc["clocks"][f"{'tie' if tie else 'stage'}_{delay}"]=modes
    return doc


def same(a,b):
    if isinstance(b,dict):
        assert a.keys()==b.keys()
        for k in b: same(a[k],b[k])
    elif isinstance(b,list):
        assert len(a)==len(b)
        for u,v in zip(a,b,strict=True):same(u,v)
    elif isinstance(b,float): assert math.isclose(a,b,abs_tol=3e-10,rel_tol=1e-13),(a,b)
    else: assert a==b,(a,b)


if __name__=="__main__" and sys.argv[1:]==["--emit-fixture"]:
    (HERE/"edit_fixture.json").write_text(json.dumps(fixture(),separators=(",",":"),allow_nan=False)+"\n")


def model(mode,delay,pairs=PAIR):
    from edit_head import EditHead
    return EditHead(5,mode,delay,WARM,allowed_pairs=pairs)


class Technical(unittest.TestCase):
    def test_full_forecasts_and_fresh_edits(self):
        fixture_doc=json.loads((HERE/"edit_fixture.json").read_text())
        same(fixture_doc,json.loads(json.dumps(fixture())))
        for tie in (False,True):
            data=rows(tie)
            for delay in (1,2):
                trajectories={}
                for mode in MODES:
                    h=model(mode,delay);o=Oracle(mode)
                    maximum=0.;stored={}; changes=[]
                    for op,t,tail in chronology(len(data),delay):
                        q,z,y=data[t]
                        if op=="issue":
                            q_copy,z_copy=q.copy(),z.copy()
                            p,s,nom=o.issue(t,q,z)
                            panel=h.issue(t,q_copy,z_copy)
                            self.assertEqual(nom,panel.challenger_state)
                            self.assertEqual(o.pending,panel.pending_review_block)
                            if mode!="mixture":self.assertEqual(o.res,panel.served_state)
                            maximum=max(maximum,float(max(abs(p-panel.probabilities))))
                            self.assertFalse(panel.probabilities.flags.writeable)
                            if s is not None: maximum=max(maximum,float(max(abs(s-panel.shadow_probabilities))))
                            else:self.assertIsNone(panel.shadow_probabilities)
                            if mode=="mixture":
                                for branch in o.children:
                                    sub=panel.components[branch.mode]
                                    self.assertEqual(branch.res,sub.served_state)
                                    pp=branch.issued[t][0][branch.idx[branch.res]]
                                    maximum=max(maximum,float(max(abs(pp-sub.probabilities))))
                            expected=o.ranks[-1] if o.ranks and o.ranks[-1]["issue"]==t else None
                            actual=panel.ranking
                            self.assertEqual(expected is None,actual is None)
                            if expected:
                                costs=sum((v for _,v in o.hist[-4:]),start=np.zeros(len(o.models)))
                                saved=o.res
                                o.res=expected["old"]
                                alternatives=o.neighbors()
                                o.res=saved
                                native_losses=h.neighborhood_losses(expected["old"])
                                self.assertEqual(set(alternatives),set(native_losses))
                                for S in alternatives:
                                    self.assertAlmostEqual(native_losses[S],costs[o.idx[S]],places=8)
                                self.assertEqual(expected["count"],actual["neighborhood_size"])
                                self.assertEqual(expected["history"],list(actual["history_block_ids"]))
                                self.assertEqual(expected["winner"],tuple(actual["winner_state"]))
                                self.assertEqual(expected["old"],tuple(actual["incumbent_state"]))
                                self.assertEqual(expected["strict"],actual["strict"])
                                self.assertAlmostEqual(expected["cost"],actual["winner_rounded_loss"],places=8)
                                self.assertEqual(actual["history_valid_rows"],sum(sum(v is not None for v in data[b][2]) for b in expected["history"]))
                            stored[t]=(panel,p.copy(),s.copy() if s is not None else None)
                            q_copy[:]=.026;z_copy[:]=1
                        else:
                            panel,p,s=stored.pop(t)
                            np.testing.assert_allclose(panel.probabilities,p,rtol=0,atol=1e-13)
                            if s is not None:np.testing.assert_allclose(panel.shadow_probabilities,s,rtol=0,atol=1e-13)
                            ans=o.release(t,y,tail)
                            rec=h.release(t,y,terminal=tail)
                            actual=rec["review"]
                            self.assertEqual(ans is None,actual is None)
                            if ans:
                                self.assertEqual(ans["incumbent"],tuple(actual["incumbent_state"]))
                                self.assertEqual(ans["challenger"],tuple(actual["challenger_state"]))
                                self.assertAlmostEqual(ans["gain"],actual["gain"],places=9)
                                self.assertEqual(ans["installed"],actual["installed"])
                                self.assertEqual(ans["qualified"],actual["qualified"])
                                self.assertEqual(ans["effective"],actual["effective_issue_id"])
                                if ans["installed"]:changes.append((ans["incumbent"],ans["challenger"]))
                    self.assertLess(maximum,1e-13)
                    if mode=="mutable_two" and not tie:
                        self.assertTrue(any({1,2,3,4}&set(a) and set(b)=={5} for a,b in changes))
                        self.assertTrue(any(len(a)==2 and set(a)&set(b) and len(b)==1 for a,b in changes))
                    if mode=="mutable_two" and tie:
                        self.assertTrue(any(r["strict"] and r["tied_sizes"]==[1,2] and r["winner"]==(4,) for r in o.ranks))
                        self.assertTrue(any(not r["strict"] for r in o.ranks))
                    trajectories[mode]=dict(maximum_probability_error=maximum,installed=len(changes))
                RESULT[f"{'tie' if tie else 'staged'}_delay{delay}"]=trajectories

    def test_qualifying_terminal_and_barriers(self):
        rr=rows(False)
        for delay in (1,2):
            for name in GATED:
                ref=Oracle(name); stop=None
                for op,t,tail in chronology(len(rr),delay):
                    q,z,y=rr[t]
                    if op=="issue":ref.issue(t,q,z)
                    else:
                        r=ref.release(t,y,tail)
                        if r and r["qualified"]:
                            stop=t+1;break
                self.assertIsNotNone(stop)
                h=model(name,delay)
                qualifying=0
                for op,t,tail in chronology(stop,delay):
                    q,z,y=rr[t]
                    if op=="issue":
                        h.issue(t,q,z)
                        if t>=delay-1 and t+1<stop:
                            with self.assertRaises(ValueError):h.issue(t+1,q,z)
                    else:
                        r=h.release(t,y,terminal=tail)["review"]
                        if r and tail and r["qualified"]:
                            qualifying+=1;self.assertFalse(r["installed"]);self.assertIsNone(r["effective_issue_id"])
                self.assertEqual(qualifying,1)
                with self.assertRaises(ValueError):h.issue(stop,rr[0][0],rr[0][1])
        RESULT["terminal_qualified_without_install"]=6

    def test_empty_and_absent_outcomes(self):
        rr=rows()[:10]
        for pairs in ((),PAIR):
            for name in MODES:
                h=model(name,2,pairs)
                for op,t,tail in chronology(len(rr),2):
                    q,z,y=rr[t]
                    if op=="issue":
                        panel=h.issue(t,q,z)
                        np.testing.assert_allclose(q,panel.probabilities,rtol=0,atol=1e-14)
                        self.assertIsNone(panel.challenger_state)
                    else:
                        rec=h.release(t,[None]*len(q),terminal=tail)
                        self.assertIsNone(rec["review"])
        RESULT["empty_and_all_missing"]=16


if __name__=="__main__" and sys.argv[1:]!=["--emit-fixture"]:
    run=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Technical))
    if not run.wasSuccessful():raise SystemExit(1)
    files=(Path(__file__),HERE/"edit_fixture.json",HERE/"edit_head.py")
    (HERE/"verification.json").write_text(json.dumps(dict(status="PASS",details=RESULT,
         sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=2,allow_nan=False)+"\n")
