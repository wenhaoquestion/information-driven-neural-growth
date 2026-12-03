"""Direct-row probability oracle for the delayed amplitude fixture."""
from itertools import combinations,product
import json
import math
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
MODES=('base','warm_anchor','warm_fitted','immediate_fitted','bank','coarse_h1','coarse_h8','fitted_h1','fitted_h8','fine_h8','pair_fitted_h8','named_h1','named_h8')
GATES=set(MODES[5:])
COARSE=(-1.,-.5,.5,1.); FINE=(-1.,-.5,-.25,-.125,.125,.25,.5,1.)
PAIRS=((0,1),(2,3)); TRIS=((0,1,2),(0,1,3))
PHYS=(None,*PAIRS,*TRIS); ZERO=(0,0.);W=4;C=math.log(10)


def data(profile='mixed'):
    rows=[]
    for t in range(33):
        qs=[];zs=[];ys=[]
        for j,latent in enumerate(product((-1,1),repeat=4)):
            z=(*latent[:3],latent[2]) if t in (0,1,2,3,4,12,13) else latent
            phi=z[0]*z[1]*z[2]
            h=(-.33,.17,.46)[(t+j)%3]
            q=1/(1+math.exp(-h))
            m=8+(t%2)*4
            weight=-1. if t<7 else .35 if t<14 else 1. if t<23 else -.65
            count=int(round(m/(1+math.exp(-h-weight*phi))))
            if t in (0,1,2,3):
                # Every valid incidence has an endpoint optimum on the aliased triples.
                count=m if phi<0 else 0
            for k in range(m):
                qs.append(q);zs.append(z)
                missing=(t in (10,21) or profile=='missing' and 4<=t<17 or (t+j+k)%91==11)
                ys.append(None if missing else int(k<count))
        rows.append((np.array(qs),np.asarray(zs,np.int8),ys))
    return rows


def schedule(n,d):
    for t in range(n):
        if t>=d:yield 'release',t-d,False
        yield 'issue',t,False
    for b in range(max(0,n-d),n):yield 'release',b,True


def signs(z):
    return np.column_stack([np.zeros(len(z))]+[np.prod(z[:,s],axis=1) for s in PHYS[1:]])


def pred(q,phi,S,anchor):
    i,c=S;j,w=anchor
    delta=phi[:,i]*c+phi[:,j]*w
    return q/(q+(1-q)*np.exp(-delta))


def nll(p,y,w):return float(np.sum(w*(-np.log(np.where(y,p,1-p)))))


def optimize(i,q,x,y,w,a):
    def grad(c):return np.sum(w*x[:,i]*(pred(q,x,(i,c),a)-y))
    if grad(-1.)>=0:return -1.
    if grad(1.)<=0:return 1.
    if abs(grad(0))<1e-14:return 0.
    lo,hi=-1.,1.
    for _ in range(47):
        mid=(lo+hi)*.5
        if grad(mid)>0:hi=mid
        else:lo=mid
    return .5*(lo+hi)


class Oracle:
    def __init__(self,mode,horizon=None):
        self.m=mode;self.H=horizon or (8 if mode.endswith('h8') else 1)
        self.A=ZERO;self.aid=None;self.S=ZERO;self.history=[];self.queue={};self.pending=None
        self.events=[];self.last_issue=-1;self.steps=[];self.scans=[];self.ids=(3,4)
        self.warm_scores=None;self.stage=None
    def observations(self,warm=False):
        h=self.history if warm else self.history[-4:]
        if not h:return np.array([]),np.empty((0,len(PHYS))),np.array([]),np.array([])
        qs=[];xs=[];ys=[];ws=[]
        for i,(_,q,x,y) in enumerate(h):
            mask=np.isin(y,(0,1));qs.append(q[mask]);xs.append(x[mask]);ys.append(y[mask])
            ws.append(np.full(mask.sum(),2**(-.25*(len(h)-1-i)) if warm else 1.))
        return np.concatenate(qs),np.concatenate(xs),np.concatenate(ys),np.concatenate(ws)
    def cut(self):
        q,x,y,w=self.observations(warm=True)
        costs=np.array([nll(pred(q,x,r,ZERO),y,w) for r in (ZERO,*((i,c) for i in (1,2) for c in COARSE))])
        scores=costs[0]-costs;self.warm_scores=scores
        self.aid=int(np.argmax(np.round(scores,12)));self.A=ZERO if not self.aid else ((self.aid-1)//4+1,COARSE[(self.aid-1)%4])
        if self.m=='pair_fitted_h8':self.ids=tuple(i for i in (1,2) if i!=self.A[0])
        if self.m.startswith('named'):self.ids=(3,)
        if self.m=='warm_fitted':self.S=self.rank(True)[0]
    def rank(self,warm=False):
        q,x,y,w=self.observations(warm)
        states=[ZERO,self.S]
        if len(y):
            for i in self.ids:
                coeff=COARSE if self.m.startswith('coarse') else FINE if self.m=='fine_h8' else (optimize(i,q,x,y,w,self.A),)
                states.extend((i,c) if c!=0 else ZERO for c in coeff)
        scores={s:nll(pred(q,x,s,self.A),y,w) for s in states}
        order=lambda s:(float(np.round(scores[s],10)),s[0],s[1])
        best=min(scores,key=order)
        strict=order(best)[0]<order(self.S)[0]
        return (best if strict else self.S),strict,scores
    def issue(self,t,q,z):
        self.last_issue=t;x=signs(z);opened=None;T=None;origin=None;k=None;bank=None
        if t==W and self.m!='base':self.cut()
        if t>=W and (self.m in GATES or self.m=='immediate_fitted') and self.pending is None:
            best,strict,loss=self.rank()
            self.scans.append(dict(t=t,S=self.S,T=best,loss=loss[self.S],best=loss[best],strict=strict))
            if strict:
                if self.m=='immediate_fitted':self.S=best
                else:
                    self.pending=dict(origin=t,S=self.S,T=best,issued=[],used=[],gains=[],valid=0)
                    opened=best
        p=pred(q,x,self.S,self.A)
        if self.m=='bank' and t>=W:
            h,xx,y,w=self.observations();states=(ZERO,*((i,c) for i in self.ids for c in FINE));v=np.array([nll(pred(h,xx,s,self.A),y,w) for s in states])
            prior=np.r_[.5,np.full(len(states)-1,.5/(len(states)-1))]
            bank=prior*np.exp(v.min()-v);bank/=bank.sum()
            p=bank@np.array([pred(q,x,s,self.A) for s in states])
        shadow=None;ticket=self.pending
        if ticket and len(ticket['issued'])<self.H:
            ticket['issued'].append(t);origin=ticket['origin'];k=len(ticket['issued']);T=ticket['T'];shadow=pred(q,x,T,self.A)
        self.queue[t]=(q.copy(),x,p,shadow,ticket if shadow is not None else None,k)
        return dict(p=p,shadow=shadow,S=self.S,T=T,opened=opened,origin=origin,k=k,bank=bank)
    def release(self,t,out,tail):
        q,x,p,sh,ticket,k=self.queue.pop(t);y=np.asarray(out,dtype=float)
        self.history.append((t,q,x,y));self.stage=None
        if ticket is None:return None,None
        keep=np.isin(y,(0,1));n=int(keep.sum());current=self.pending is ticket
        stage=dict(t=t,origin=ticket['origin'],k=k,used=current,discarded=not current)
        if not current:
            self.steps.append(stage);return stage,None
        ls=nll(p[keep],y[keep],1);lt=nll(sh[keep],y[keep],1);g=ls-lt
        ticket['used'].append(t);ticket['gains'].append(g);ticket['valid']+=n;cg=sum(ticket['gains']);used=len(ticket['used'])
        stage.update(ls=ls,lt=lt,g=g,cg=cg,valid=ticket['valid'],panels=used);self.steps.append(stage)
        reason=None
        if ticket['valid'] and cg>=C:reason='upper'
        elif ticket['valid'] and cg<=-C:reason='lower'
        elif used>=self.H:reason='horizon'
        elif tail and all(tok[4] is not ticket for tok in self.queue.values()):reason='terminal_censored'
        if reason is None:return stage,None
        passed=reason=='upper';installed=passed and not tail;discarded=[j for j in ticket['issued'] if j not in ticket['used']]
        if installed:self.S=ticket['T']
        event=dict(origin=ticket['origin'],t=t,S=ticket['S'],T=ticket['T'],used=used,shadow_issues=list(ticket['issued']),discarded=discarded,
                 final_gain=cg,cumulative_valid=ticket['valid'],reason=reason,qualified=passed,installed=installed,
                 effective=self.last_issue+1 if installed else None,terminal=tail)
        self.events.append(event);self.pending=None
        return stage,event


def run(mode,d,rows):
    head=Oracle(mode);sample=[]
    for op,t,tail in schedule(len(rows),d):
        q,z,y=rows[t]
        if op=='issue':
            v=head.issue(t,q,z)
            if t in (W,W+1,W+4,len(rows)-1):sample.append(dict(t=t,S=v['S'],T=v['T'],p=float(v['p'][0]),shadow=None if v['shadow'] is None else float(v['shadow'][0])))
        else:head.release(t,y,tail)
    return head,sample


def expected():
    out={}
    for profile in ('mixed','missing'):
        rows=data(profile)
        for d in (2,1):
            group={}
            for m in MODES:
                h,sp=run(m,d,rows)
                group[m]=dict(anchor=h.aid,samples=sp,events=h.events)
            out[f'{profile}_{d}']=group
    return out


if __name__=='__main__':
    (HERE/'amplitude_fixture.json').write_text(json.dumps(expected(),separators=(',',':'),allow_nan=False)+'\n')
