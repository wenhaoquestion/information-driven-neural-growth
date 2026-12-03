"""Exhaustive small-dictionary, original-odds oracle for the generated libraries."""
from itertools import combinations, product
import json
import math
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
MODES=("base","warm_anchor","warm_two","warm_child","warm_flat","immediate","served_parent","flat","shifted_parent","ranked_generator","pair_residual")
GATED=MODES[-5:]; W=4; J=5; OFF=(-1.,-.5,.5,1.)
PAIRS=tuple(combinations(range(J),2)); TRIPLES=tuple(combinations(range(J),3))
CAT=(None,)+tuple((*c,d) for c in (*PAIRS,*TRIPLES) for d in OFF)
DECAY=2**(-.25)


def make_blocks():
    cube=tuple(product((-1,1),repeat=J))
    rows=[]
    for t in range(25):
        qs=[];zs=[];ys=[]
        for n,latent in enumerate(cube):
            # Collapse physical coordinates 2,3 and reverse coordinate 4 on
            # alternate observed panels; all their full cube functions stay distinct.
            x=latent if t<4 or t%4==1 else (*latent[:3],latent[2],-latent[2])
            a=x[0]*x[1];u=x[0]*x[1]*x[2];v=x[2]*x[3]*x[4]
            h=0. if t<4 else (.27 if (t+n)%3==0 else -.31)
            q=1/(1+math.exp(-h))
            signal=(-u if t<12 else v if t<19 else u)+(.3*a if t>=4 else 0)
            copies=8 if t!=3 else 16
            hits=copies//2 if t<3 else (copies if a==1 else 0) if t==3 else round(copies/(1+math.exp(-h-signal)))
            for j in range(copies):
                qs.append(q);zs.append(x)
                ys.append(None if t in (6,16) or t%5==4 and (n+j)%13==0 else int(j<hits))
        rows.append((np.array(qs),np.asarray(zs,np.int8),ys))
    return rows


def sig(q,n):
    return q/(q+(1-q)*np.exp(-n))


def offsets(z):
    return np.array([np.zeros(len(z))]+[e[-1]*np.prod(z[:,e[:-1]],axis=1) for e in CAT[1:]])


def library(mode,a,p):
    anchor=CAT[a][:-1] if a else None
    gen=anchor if mode in ("served_parent","warm_child") else CAT[p][:-1] if mode=="ranked_generator" and p else None
    if mode=="shifted_parent" and anchor:gen=tuple(sorted((i+1)%J for i in anchor))
    if mode in ("base","warm_anchor"): allowed=[]
    elif mode in ("warm_two","pair_residual"):allowed=[c for c in PAIRS if c!=anchor]
    elif mode in ("flat","immediate","warm_flat"):allowed=TRIPLES
    else:allowed=[c for c in TRIPLES if gen and set(gen)<=set(c)]
    ids=[0]+[CAT.index((*c,d)) for c in allowed for d in OFF]
    return gen,ids


class Oracle:
    def __init__(self,mode,warm=W):
        self.mode=mode;self.w=warm;self.a=None;self.p=None;self.ids=[0];self.gen=None;self.r=0
        self.ts=[];self.latched={};self.pending=None;self.reviews=[];self.ranks=[]
        self.snapshot=None;self.started=-1;self.candidates={}

    def issue(self,t,q,z):
        self.started=t
        if t==self.w and self.mode!="base":
            def table(a):
                score=np.zeros(len(CAT))
                for _,can,base,target in self.ts:
                    losses=self.losses(can,base,target,a)
                    score=DECAY*score+losses[0]-losses
                return score
            scores=table(0)[:1+len(PAIRS)*4]
            self.a=int(np.argmax(np.round(scores,12)))
            self.p=int(np.argmax(np.round(scores[1:],12)))+1
            self.gen,self.ids=library(self.mode,self.a,self.p)
            warm=None
            if self.mode in ("warm_two","warm_child","warm_flat"):
                warm=table(self.a)[self.ids]
                self.r=self.ids[int(np.argmax(np.round(warm,12)))]
            self.snapshot=dict(a=self.a,p=self.p,generator=self.gen,eligible=self.ids,warm_residual=self.r if warm is not None else None,
                               arrived=[j for j,*_ in self.ts],raw=scores,residual=warm)
        can=offsets(z);target=None;score=None
        allowed=self.ids;old=self.r
        if self.mode in (*GATED,"immediate") and t>=self.w and self.pending is None:
            score=sum((self.losses(mat,base,y,self.a) for _,mat,base,y in self.ts[-4:]),start=np.zeros(len(CAT)))
            dec=np.round(score[allowed],10);winner=allowed[int(np.argmin(dec))]
            strict=np.round(score[self.r],10)>np.round(score[winner],10)
            self.ranks.append(dict(t=t,history=[j for j,*_ in self.ts[-4:]],old=self.r,best=winner,
                        cost=float(score[winner]),strict=bool(strict),size=len(allowed)))
            self.candidates={i:float(score[i]) for i in allowed}
            if strict:
                if self.mode=="immediate":self.r=winner
                else:target=winner;self.pending=t
        a=(self.a or 0);p=sig(q,can[a]+can[self.r]);sh=sig(q,can[a]+can[target]) if target is not None else None
        self.latched[t]=(can,q.copy(),old,target,p,sh)
        return p,sh,target

    @staticmethod
    def losses(mat,q,y,a):
        keep=np.isin(y,(0,1));truth=y[keep]
        p=sig(q[keep],mat[a,keep][None,:]+mat[:,keep])
        return -np.log(np.where(truth,p,1-p)).sum(axis=1)

    def release(self,t,labels,terminal):
        mat,q,old,target,p,sh=self.latched.pop(t)
        y=np.array([np.nan if v is None else v for v in labels])
        self.ts.append((t,mat,q,y))
        if target is not None:
            valid=np.isin(y,(0,1)); ls=-np.log(np.where(y[valid],p[valid],1-p[valid])).sum()
            lt=-np.log(np.where(y[valid],sh[valid],1-sh[valid])).sum()
            gain=float(ls-lt);qualified=bool(valid.any() and gain>=math.log(10))
            installed=qualified and not terminal
            if installed:self.r=target
            self.pending=None
            event=dict(issue=t,old=old,new=target,gain=gain,qualified=qualified,installed=installed,
                  terminal=terminal,effective=self.started+1 if installed else None,valid=int(valid.sum()))
            self.reviews.append(event)
            return event
        return None


def schedule(n,d):
    for t in range(n):
        if t>=d:yield "release",t-d,False
        yield "issue",t,False
    for i in range(max(n-d,0),n):yield "release",i,True


def tables():
    data=make_blocks();doc=dict(version=1,warm=W,width=J,coordinates=list(range(J)),clocks={})
    full=np.asarray(tuple(product((-1,1),repeat=J)),np.int8)
    for d in (2,1):
        arms={}
        for mode in MODES:
            o=Oracle(mode);cut={};issued=[]
            for op,t,tail in schedule(len(data),d):
                q,z,y=data[t]
                if op=="release":o.release(t,y,tail);continue
                p,sh,nom=o.issue(t,q,z)
                if t==W and mode!="base":
                    cut=dict(anchor=o.a,ranked=o.p,generator=o.gen,eligible=o.ids,selected=o.snapshot["warm_residual"],
                         arrived=o.snapshot["arrived"],full_cube_functions=len(np.unique(offsets(full)[o.ids],axis=0)),
                         issue_panel_functions=len(np.unique(offsets(z)[o.ids],axis=0)))
                if t in (W,W+1,W+3,len(data)-1) or nom is not None:
                    issued.append(dict(t=t,served=o.r,nominee=nom,sample=float(p[0]),shadow=None if sh is None else float(sh[0])))
            arms[mode]=dict(cut=cut,issued=issued,events=o.reviews)
        doc["clocks"][str(d)]=arms
    return doc


if __name__=="__main__":
    (HERE/"generator_fixture.json").write_text(json.dumps(tables(),separators=(",",":"),allow_nan=False)+"\n")
