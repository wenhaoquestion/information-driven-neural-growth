"""Small-catalog independent gate oracle with sampled rows and explicit three-way decisions."""
from collections import Counter
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import random
import sys
import unittest

import numpy as np

HERE=Path(__file__).resolve().parent
PREVIOUS=HERE.parents[1]/"round_14/prototype/test_edit_head.py"
spec=importlib.util.spec_from_file_location("independent_small_edit_oracle",PREVIOUS)
r14=importlib.util.module_from_spec(spec);spec.loader.exec_module(r14)
MODES=("base","warm_anchor","warm_two","immediate","mixture","mutable_one","protected_two","joint","strict_joint","separate_no_fallback","separate")
GATED=MODES[5:]
NEW=MODES[7:]
PAIRS=((0,1),(2,3),(3,4))
WARM=r14.WARM
L10,L20=math.log(10),math.log(20)
RESULT={}


def decision(mode,edit,n,st,sk,kt):
    if not n:return "S"
    if edit!="replace" or mode in ("joint","protected_two","mutable_one"):
        return "T" if st>=L10 else "S"
    if mode=="strict_joint":return "T" if st>=L20 else "S"
    if st>=L20 and kt>=L10:return "T"
    if mode=="separate" and sk>=L20:return "K"
    return "S"


def observed(seed=4111):
    gen=random.Random(seed)
    regimes=((1,0,0),(-.5,0,0),(-1,1,0),(0,1,0),(0,0,0),(1,.5,0),(-1,0,0),(0,0,0),(0,-1,0))
    panels=[]
    for t in range(9*len(regimes)):
        co=regimes[t//9];base=[];signs=[];labels=[]
        for i in range(56+8*(t%3)):
            z=[2*gen.getrandbits(1)-1 for _ in range(5)]
            h=gen.choice((-.7,-.2,.2,.7))
            q=1/(1+math.exp(-h))
            eta=h+sum(v*z[a]*z[b] for (a,b),v in zip(PAIRS,co))
            yy=int(gen.random()<1/(1+math.exp(-eta)))
            base.append(q);signs.append(z)
            labels.append(None if t in (7,15,39,46) or (t+i)%41==6 else yy)
        panels.append((np.array(base),np.array(signs,dtype=np.int8),labels))
    return panels


class GateOracle(r14.Oracle):
    def __init__(self,mode):
        self.gate=mode
        super().__init__("mutable_two" if mode in NEW else mode,PAIRS)
        if mode=="mixture":self.children=[GateOracle(m) for m in ("protected_two","mutable_one")]

    def release(self,t,y,terminal=False):
        if self.mode=="mixture":
            for child in self.children:child.release(t,y,terminal)
            return None
        vals,S,T=self.issued[t]
        rec=super().release(t,y,terminal)
        if T is None:return
        K=tuple(sorted(set(S)&set(T)))
        mask=np.array([v in (0,1) for v in y]);target=np.asarray(y,dtype=float)[mask]
        def nll(s):
            p=vals[self.idx[s],mask]
            return float(-np.log(np.where(target==1,p,1-p)).sum())
        ls,lk,lt=map(nll,(S,K,T));st,sk,kt=ls-lt,ls-lk,lk-lt
        edit="replace" if S!=K and T!=K else "delete" if T==K else "insert"
        branch=decision(self.gate,edit,int(mask.sum()),st,sk,kt)
        result={"S":S,"K":K,"T":T}[branch] if not terminal else S
        self.res=result
        installed=not terminal and branch!="S"
        ev=dict(block=t,S=S,K=K,T=T,losses=[ls,lk,lt],gains=[st,sk,kt],valid=int(mask.sum()),
                kind=edit,same_pair=edit=="replace" and self.cat[next(iter(set(S)-set(K)))][:2]==self.cat[next(iter(set(T)-set(K)))][:2],
                branch=branch,qualified=branch!="S",installed=installed,result=result,
                effective=self.last+1 if installed else None,terminal=terminal)
        self.events[-1]=ev
        return ev


def oracle_path(mode,delay,rows):
    h=GateOracle(mode);samples=[]
    for op,t,tail in r14.chronology(len(rows),delay):
        q,z,y=rows[t]
        if op=="issue":
            p,sh,T=h.issue(t,q,z);K=None;c=None
            if T is not None:
                K=tuple(sorted(set(h.res)&set(T)));c=h.issued[t][0][h.idx[K]]
            samples.append(dict(block=t,S=None if mode=="mixture" else h.res,K=K,T=T,
                               sample=[float(p[0]),float(p[-1])],cut=None if c is None else [float(c[0]),float(c[-1])]))
        else:h.release(t,y,tail)
    return h,samples


def fixture():
    rows=observed();doc=dict(schema=1,seed=4111,warm=WARM,pairs=PAIRS,events={},samples={})
    for delay in (2,1):
        events,samples={},{}
        for mode in GATED:
            h,obs=oracle_path(mode,delay,rows)
            events[mode]=h.events
            samples[mode]=[r for r in obs if r["T"] is not None][:5]
        doc["events"][str(delay)]=events;doc["samples"][str(delay)]=samples
    return doc


def approx(actual,expected):
    np.testing.assert_allclose(actual,expected,atol=4e-12,rtol=0)


def check_panel(h,panel,t,p,s,T):
    assert panel.block_id==t and panel.challenger_state==T and panel.pending_review_block==h.pending
    approx(panel.probabilities,p);assert not panel.probabilities.flags.writeable
    if h.mode=="mixture":
        for name,child in zip(("protected_two","mutable_one"),h.children,strict=True):
            vals,state,cand=child.issued[t]
            sub=panel.components[name]
            check_panel(child,sub,t,vals[child.idx[state]],None if cand is None else vals[child.idx[cand]],cand)
        return
    assert panel.served_state==h.res
    if T is None:
        assert panel.cut_state is None and panel.cut_probabilities is None and panel.shadow_probabilities is None
    else:
        K=tuple(sorted(set(h.res)&set(T)))
        assert panel.cut_state==K and not panel.shadow_probabilities.flags.writeable and not panel.cut_probabilities.flags.writeable
        approx(panel.shadow_probabilities,s);approx(panel.cut_probabilities,h.issued[t][0][h.idx[K]])
    rank=panel.ranking
    if rank is not None:
        ours=h.ranks[-1];assert ours["issue"]==t and list(rank["history_block_ids"])==ours["history"]
        assert tuple(rank["winner_state"])==ours["winner"] and rank["strict"]==ours["strict"]


def check_review(native,expected):
    if expected is None:
        assert native is None;return
    S,K,T=expected["S"],expected["K"],expected["T"]
    branch=expected["branch"];target={"S":S,"K":K,"T":T}[branch]
    for key,val in dict(block_id=expected["block"],incumbent_state=S,cut_state=K,challenger_state=T,valid_count=expected["valid"],
            decision_branch=branch,decision_state=target,qualified=expected["qualified"],installed=expected["installed"],
            result_state=expected["result"],effective_issue_id=expected["effective"],terminal=expected["terminal"],
            installed_state=expected["result"] if expected["installed"] else None,proposed_action=expected["kind"]).items():
        assert native[key]==val,(key,native[key],val)
    approx([native[k] for k in ("incumbent_loss","cut_loss","challenger_loss")],expected["losses"])
    approx([native[k] for k in ("gain_st","gain_sk","gain_kt")],expected["gains"])
    assert abs(native["gain_st"]-native["gain_sk"]-native["gain_kt"])<2e-12


def run_path(mode,delay,rows):
    from gate_head import GateHead
    h=GateOracle(mode);native=GateHead(5,mode,delay,WARM,allowed_pairs=PAIRS)
    outstanding={}
    for op,t,tail in r14.chronology(len(rows),delay):
        q,z,y=rows[t]
        if op=="issue":
            qq,zz=q.copy(),z.copy()
            p,s,T=h.issue(t,q,z)
            panel=native.issue(t,qq,zz);check_panel(h,panel,t,p,s,T)
            values=(panel.probabilities,panel.shadow_probabilities,panel.cut_probabilities)
            outstanding[t]=[(a,a.copy()) for a in values if a is not None]
            qq[:]=.911;zz[:]=-1
        else:
            for v,saved in outstanding.pop(t):assert np.array_equal(v,saved)
            expected=h.release(t,y,tail);r=native.release(t,y,terminal=tail)
            check_review(r["review"],expected)
            if mode=="mixture":
                for child in h.children:
                    ev=child.events[-1] if child.events and child.events[-1]["block"]==t else None
                    check_review(r["components"][child.gate]["review"],ev)
    return h


class Technical(unittest.TestCase):
    def test_issued_branches(self):
        expected=json.loads((HERE/"gate_fixture.json").read_text());current=json.loads(json.dumps(fixture()))
        r14.same(expected,current)
        data=observed()
        for d in (1,2):
            tallies={}
            for mode in MODES:
                h=run_path(mode,d,data)
                if mode not in GATED:continue
                tally=Counter(e["branch"] for e in h.events)
                tally["same_pair"]=sum(e["same_pair"] for e in h.events)
                tally["no_valid"]=sum(e["valid"]==0 for e in h.events)
                tallies[mode]=dict(tally)
            self.assertGreater(tallies["separate"]["K"],0)
            self.assertGreater(tallies["separate"]["S"],0)
            self.assertGreater(tallies["separate"]["T"],0)
            self.assertGreater(tallies["separate"]["same_pair"],0)
            RESULT[f"delay_{d}"]=tallies

    def test_terminal_and_empty(self):
        data=observed()
        for d in (1,2):
            full,_=oracle_path("separate",d,data)
            for b in ("K","T"):
                hit=next(e for e in full.events if e["branch"]==b and e["kind"]=="replace")
                h=run_path("separate",d,data[:hit["block"]+1])
                ev=h.events[-1]
                self.assertEqual((ev["branch"],ev["terminal"],ev["result"],ev["installed"]),(b,True,ev["S"],False))
            # Preserve issue-time proposal and three predictions, then erase
            # every outcome on its designated review panel.
            hit=next(e for e in full.events if e["kind"]=="replace")
            stop=hit["block"];r=list(data[:stop+1]);q,z,y=r[stop];r[stop]=(q,z,[None]*len(y))
            last=run_path("separate",d,r).events[-1]
            self.assertEqual((last["valid"],last["branch"],last["gains"]),(0,"S",[0,0,0]))
        RESULT["terminal_T_and_K_per_clock"]=True;RESULT["zero_valid_replacement_per_clock"]=True

    def test_threshold_contacts(self):
        from gate_head import gate_branch
        edges=(L10,L20)
        vals=[float(s) for v in edges for s in (np.nextafter(v,-np.inf),v,np.nextafter(v,np.inf))]+[0.]
        n=0
        for m in GATED:
            for action in ("insert","delete","replace"):
                for st in vals:
                    for sk in vals:
                        for kt in vals:
                            for count in (0,1):
                                ans=gate_branch(m,action,count,st,sk,kt)[0]
                                self.assertEqual(ans,decision(m,action,count,st,sk,kt))
                                n+=1
        RESULT["scalar_branch_contacts"]=n


if __name__=="__main__":
    if sys.argv[1:]==["--emit-fixture"]:
        (HERE/"gate_fixture.json").write_text(json.dumps(fixture(),separators=(",",":"),allow_nan=False)+"\n")
    else:
        run=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Technical))
        if not run.wasSuccessful():raise SystemExit(1)
        files=[Path(__file__),HERE/"gate_fixture.json",HERE/"gate_head.py",PREVIOUS]
        (HERE/"verification.json").write_text(json.dumps(dict(status="PASS",details=RESULT,sha256={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=2)+"\n")
