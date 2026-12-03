"""Independent tree oracle on original jointly observed rows, using an exhaustive edit search."""
from collections import Counter
from functools import lru_cache
from itertools import product
import hashlib
import json
import math
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
OFF=np.array([-1.5,-1.,-.5,-.25,-.125,0.,.125,.25,.5,1.,1.5])
ZERO=(0,5); MODES=('base','warm_root','warm_tree','topology','immediate','conditional','root','marginal','marginal_root','bank','named')
GATED=('topology','conditional','root','marginal','marginal_root','named');TH=math.log(10);W=5
def leaf(k):return (0,int(k))
def canonical(t):return None if t is None else tuple(canonical(x) if isinstance(x,(list,tuple)) else x for x in t)
def nleaves(t):return 1 if t[0]==0 else nleaves(t[2])+nleaves(t[3])
def walk(t,path=(),used=()):
    yield path,used,t
    if t[0]:
        for j in (0,1):yield from walk(t[2+j],path+(j,),used+((t[1],j),))
def change(t,path,v):
    if not path:return v
    j=2+path[0];return (*t[:j],change(t[j],path[1:],v),*t[j+1:])
def choose(tree,x):
    out=np.empty(len(x),int)
    for _,used,t in walk(tree):
        if not t[0]:
            mask=np.ones(len(x),bool)
            for k,s in used:mask&=x[:,k]==s
            out[mask]=t[1]
    return out


def forecasts(q,offset):
    b=OFF[offset]
    d=q[:,1]+q[:,2]
    s=q[:,1]/(q[:,1]+q[:,2]*np.exp(-b))
    out=q.copy();out[:,1]=d*s;out[:,2]=d*(1-s)
    return np.where((np.asarray(b)==0)[...,None],q,out)

def score(p,y,marginal=False):
    valid=np.isin(y,(0,1)).all(axis=1);v=np.where(np.isin(y,(0,1)),y,0).astype(int)
    if marginal:
        n=p[:,1]+p[:,3];s=p[:,2]+p[:,3]
        value=-(np.log(np.where(v[:,0],n,1-n))+np.log(np.where(v[:,1],s,1-s)))/2
    else:
        valid&=v[:,0]!=v[:,1]
        s=p[:,1]/(p[:,1]+p[:,2]);value=-np.log(np.where(v[:,0],s,1-s))
    return np.where(valid,value,0.)

class Table:
    def __init__(self,q,x,y,weights,marginal):
        self.x=x;self.n=len(q);self.complete=np.isin(y,(0,1)).all(axis=1);self.discord=self.complete&(y[:,0]!=y[:,1])
        self.costs=np.stack([score(forecasts(q,k),y,marginal) for k in range(len(OFF))],axis=1)*weights[:,None]
        self.cache={}
    def region(self,used):
        if used not in self.cache:
            mask=np.ones(self.n,bool)
            for j,d in used:mask&=self.x[:,j]==d
            self.cache[used]=(int(np.sum(mask&self.discord)),np.array([math.fsum(column) for column in self.costs[mask].T]))
        return self.cache[used]
    def partitions(self,path,cols):
        if not cols:return 0
        keep=self.discord.copy()
        for j,a in path:keep&=self.x[:,j]==a
        vals=self.x[keep][:,cols].astype(bool)
        return len({min(np.packbits(col).tobytes(),np.packbits(~col).tobytes()) for col in vals.T})

    def loss(self,tree):
        return sum(self.region(used)[1][v[1]] for _,used,v in walk(tree) if not v[0])

def data(profile='mixed'):
    rows=[]
    for t in range(36):
        q=[];x=[];y=[]
        for a,b,c in product((0,1),repeat=3):
            h=.25*(2*c-1);s=1/(1+math.exp(-h))
            mass=(.44,.66)[c];both=(.28,.16)[c]
            base=[1-mass-both,mass*s,mass*(1-s),both]
            # Root, split, nested split, uniform reversal, then another subgroup.
            offset=(1.4*(2*a-1) if t<9 else ((1.5*(2*b-1) if a else -1.5) if t<17 else
                    (1.5 if t<27 else -1.5*(2*b-1))))
            frac=1/(1+math.exp(-h-offset));n=22;dirs=round(frac*n)
            for i in range(30):
                label=((1,0) if i<dirs else (0,1)) if i<n else (i%2,i%2)
                if t in (16,17):label=(0,0) if i%2 else (1,1)
                if t in (14,15) or profile=='empty' and 5<=t<15:label=(np.nan,-1)
                if t==18 and b:label=(1,1)
                if (t+i+a+b+c)%53==13:label=(-1,label[1])
                q.append(base);x.append([a,b,c]);y.append(label)
        rows.append((np.array(q),np.array(x),np.array(y)))
    return rows

def clock(n,d):
    for t in range(n):
        if t>=d:yield 'release',t-d,False
        yield 'issue',t,False
    for t in range(n-d,n):yield 'release',t,True


def bank_entries(predicates):
    const=[leaf(k) for k in range(11) if k!=5]
    return [ZERO,*const,*((1,j,leaf(l),leaf(h)) for j in predicates for l in range(11) for h in range(11) if l!=h)]


class Oracle:
    def __init__(self,mode,preds=(0,1,2),width=3,warm=W):
        self.mode=mode;self.preds=tuple(preds);self.width=width;self.warm=warm;self.tree=ZERO;self.start=None;self.root=None;self.root_rank=None;self.warm_ranks=[]
        self.history=[];self.queue={};self.pending=None;self.scans=[];self.events=[];self.progress=[];self.last=-1;self.initial_splits=[]
        self.banks=bank_entries(self.preds);self.new_service=None;self.service=[]
    def table(self,warm=False,marginal=False):
        history=self.history if warm else self.history[-4:]
        if not history:return Table(np.empty((0,4)),np.empty((0,self.width)),np.empty((0,2)),np.empty(0),marginal)
        return Table(*(np.concatenate([row[j] for row in history]) for j in (1,2,3)),
            np.concatenate([np.full(len(row[1]),2**((i-len(history)+1)/4) if warm else 1.) for i,row in enumerate(history)]),marginal)
    def edit(self,table,only=None):
        inc=self.tree
        refits=merges=allowed=excluded=partitions=0
        current=float(table.loss(inc));best=inc;loss=current;key=(round(current,10),nleaves(inc),inc);kind=None;parent=None
        def consider(tr,cost,action,pfit=None):
            nonlocal best,loss,key,kind,parent
            # Incumbent is retained even when a simpler equally scoring edit exists.
            k=(round(float(cost),10),nleaves(tr),tr)
            if k[0]<round(current,10) and k<key:
                best,loss,key,kind,parent=tr,float(cost),k,action,pfit
        for path,used,node in walk(inc):
            local=table.region(used)[1]
            if node[0]==0:
                old=local[node[1]];rest=current-old
                if only!='split':
                    refits+=1
                    for k in range(11):consider(change(inc,path,leaf(k)),rest+local[k],'refit')
                if only=='refit' or len(path)==2:continue
                rounded=np.round(rest+local,10)
                v=node[1] if rounded[node[1]]==rounded.min() else int(np.argmin(rounded))
                parent0=change(inc,path,leaf(v))
                eligible=[]
                for pred in self.preds:
                    if pred in (j for j,_ in used):continue
                    nl,los=table.region(used+((pred,0),));nr,his=table.region(used+((pred,1),))
                    if not nl or not nr:excluded+=1;continue
                    allowed+=1;eligible.append(pred)
                    whole=np.round(rest+los[:,None]+his[None,:],10)
                    a,b=np.unravel_index(int(np.argmin(whole)),whole.shape)
                    tr=change(inc,path,(1,pred,leaf(a),leaf(b)))
                    consider(tr,rest+los[a]+his[b],'split',parent0)
                partitions+=table.partitions(used,eligible)
            elif only is None and not node[2][0] and not node[3][0]:
                merges+=1
                old=sum(table.region(used+((node[1],a),))[1][node[2+a][1]] for a in (0,1))
                for k in range(11):consider(change(inc,path,leaf(k)),current-old+local[k],'merge')
        return dict(S=inc,T=best,ls=current,lt=loss,action=kind,parent=parent,count=1+10*refits+11*merges+121*allowed,eligible=allowed,ineligible=excluded,partitions=partitions)
    def cut(self):
        h=self.table(True)
        if self.mode=='base':return
        if self.mode=='bank':return
        self.root_rank=self.edit(h,'refit');self.tree=self.root_rank['T'];self.root=self.tree
        if self.mode in ('warm_tree','topology'):
            for _ in range(3):
                e=self.edit(h,'split');self.warm_ranks.append(e)
                if e['action'] is None:break
                self.tree=e['T'];self.initial_splits.append(e)
        self.start=self.tree
    def issue(self,t,q,x):
        self.last=t
        if t==self.warm:self.cut()
        e=None;parent=None;new=None;S=self.tree;bank=None
        if t>=self.warm and (self.mode in GATED or self.mode=='immediate') and self.pending is None:
            h=self.table(marginal=self.mode in ('marginal','marginal_root'))
            only='refit' if self.mode in ('root','topology','marginal_root') else None
            e=self.edit(h,only);self.scans.append((t,e))
            if e['action']:
                if self.mode=='immediate':self.tree=e['T']
                else:
                    new=e['T'];self.pending=dict(origin=t,S=e['S'],T=new,action=e['action'],parent=e['parent'],sent=[],used=[],gain=0.,info=0,complete=0,discord=0,parent_gain=0.)
        p=forecasts(q,choose(self.tree,x));k=None;sh=None;target=None;ticket=self.pending
        if self.mode=='bank' and t>=self.warm:
            h=self.table()
            costs=np.array([h.loss(tr) for tr in self.banks]);weights=np.exp(costs.min()-costs)
            weights[1:]/=len(costs)-1;weights/=weights.sum();bank=weights
            p=np.einsum('i,inb->nb',weights,np.stack([forecasts(q,choose(tr,x)) for tr in self.banks]))
        if ticket and len(ticket['sent'])<4:
            ticket['sent'].append(t);k=len(ticket['sent']);target=ticket['T']
            sh=forecasts(q,choose(target,x))
            if ticket['parent'] is not None:parent=forecasts(q,choose(ticket['parent'],x))
        service=None
        if self.new_service is not None:
            service=self.new_service;self.new_service=None
        self.queue[t]=(q.copy(),x.copy(),p,sh,parent,ticket if k else None,k,service)
        return dict(p=p,sh=sh,T=target,new=new,tree=self.tree,rank=e,idx=k,pending=None if ticket is None else ticket['origin'],weights=bank,service=service)
    def release(self,t,y,terminal):
        q,x,p,sh,parent,ticket,k,service=self.queue.pop(t);self.history.append((t,q,x,y.copy()))
        m=self.mode in ('marginal','marginal_root')
        if service is not None:
            pp=forecasts(q,choose(service['parent'],x));self.service.append(dict(origin=service['origin'],t=t,gain=float((score(pp,y,m)-score(p,y,m)).sum())))
        if ticket is None:return None,None
        v=dict(t=t,origin=ticket['origin'],idx=k,used=self.pending is ticket)
        self.progress.append(v)
        if not v['used']:return v,None
        good=np.isin(y,(0,1)).all(axis=1);n=int(good.sum());nd=int((good&(y[:,0]!=y[:,1])).sum())
        z=float((score(p,y,m)-score(sh,y,m)).sum());ticket['used'].append(t);ticket['gain']+=z
        ticket['complete']+=n;ticket['discord']+=nd;ticket['info']+=n if m else nd
        if parent is not None:ticket['parent_gain']+=float((score(parent,y,m)-score(sh,y,m)).sum())
        v.update(gain=z,cg=ticket['gain'],info=ticket['info'],n=n,nd=nd,pg=ticket['parent_gain'])
        j=len(ticket['used']);g=ticket['gain']
        reason=('upper' if ticket['info'] and g>=TH else 'lower' if ticket['info'] and g<=-TH else 'horizon' if j==4 else
                'terminal_censored' if terminal and not any(vv[5] is ticket for vv in self.queue.values()) else None)
        if reason is None:return v,None
        ok=reason=='upper' and not terminal
        event=dict(t=t,origin=ticket['origin'],reason=reason,installed=ok,qualified=reason=='upper',tail=terminal,
                   sent=ticket['sent'][:],discard=ticket['sent'][j:],S=ticket['S'],T=ticket['T'],parent=ticket['parent'],
                   pg=ticket['parent_gain'],gain=g,action=ticket['action'],complete=ticket['complete'],discord=ticket['discord'],effective=self.last+1 if ok else None)
        self.pending=None
        if ok:
            self.tree=ticket['T']
            if ticket['action']=='split':self.new_service=dict(parent=ticket['parent'],origin=ticket['origin'])
        self.events.append(event)
        return v,event


def run(mode,d,rows,preds=(0,1,2)):
    o=Oracle(mode,preds);samples=[]
    for op,t,tail in clock(len(rows),d):
        q,x,y=rows[t]
        if op=='issue':
            v=o.issue(t,q,x)
            if t in (W,8,14,len(rows)-1):samples.append(dict(t=t,tree=v['tree'],nominee=v['new'],p=v['p'][0].tolist()))
        else:o.release(t,y,tail)
    return o,samples


def rank_key(t,h,k):
    return hashlib.sha256(f'R19-synthetic|{t}|{h}|{"NS"[k]}'.encode()).digest(),h,k

def assignments(q,t,K,obj='exclusive',fixed=None):
    pr=q[:,1:3].copy()
    if obj=='busy':pr+=q[:,3,None]
    hs=range(len(q)) if fixed is None else fixed
    best=[min(((-pr[h,k],*rank_key(t,h,k),h,k) for k in (0,1))) for h in hs]
    return [(h,k) for *_,h,k in sorted(best)[:K]]


def completion_bounds(y,left,right):
    y=np.asarray(y,float);S=((0,0),(1,0),(0,1),(1,1));smallest=math.inf;largest=-math.inf
    def recurse(h,l,r):
        nonlocal smallest,largest
        if h==len(y):smallest=min(smallest,l-r);largest=max(largest,l-r);return
        for yy in S:
            if any(z in (0,1) and z!=yy[k] for k,z in enumerate(y[h])):continue
            a,b=left.get(h),right.get(h)
            recurse(h+1,l+int(a is not None and yy[a]==1 and yy[1-a]==0),
                       r+int(b is not None and yy[b]==1 and yy[1-b]==0))
    recurse(0,0,0)
    return smallest,largest


def fixture():
    result={}
    for d in (2,1):
        paths={}
        for m in MODES:
            o,s=run(m,d,data(),(0,) if m=='named' else (0,1,2))
            paths[m]=dict(root=o.root,initial=o.start,sample=s,events=o.events)
        result[str(d)]=paths
    return result

if __name__=='__main__':
    (HERE/'tree_fixture.json').write_text(json.dumps(fixture(),separators=(',',':'),allow_nan=False)+'\n')
