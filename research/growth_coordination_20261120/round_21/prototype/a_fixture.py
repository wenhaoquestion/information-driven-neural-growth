"""Independent A-marginal, minimum-KL lift, tree rank, confirmation, and explicit stump bank."""
import importlib.util
import json
import math
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;PRIOR=HERE.parents[1]/'round_19/prototype/tree_fixture.py'
spec=importlib.util.spec_from_file_location('original_tree_fixture',PRIOR);old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
MODES=('base','warm_root','warm_tree','topology','immediate','a_support','legacy','root','bank')
GATED=('topology','a_support','legacy','root')
def rate(m,k):
    beta=old.OFF[k];v=m/(m+(1-m)*np.exp(-beta))
    return np.where(beta==0,m,v)
def lift(q,a):
    margins=np.column_stack((q[:,0]+q[:,2],q[:,1]+q[:,3]))
    return q*np.column_stack(((1-a)/margins[:,0],a/margins[:,1],(1-a)/margins[:,0],a/margins[:,1]))
def loss(a,y):
    valid=np.isin(y[:,0],(0,1))
    return np.where(valid,-np.log(np.where(y[:,0]==1,a,1-a)),0.)
def data(sc='permanent'):
    rows=[]
    for t,(q,x,y0) in enumerate(old.data()):
        i=np.arange(len(x));y=np.where(np.isin(y0,(0,1)),y0,((i+t)%3==1)[:,None]).copy()
        m=.21+.39*x[:,2]+.07*(t%2)
        # The external direct-rate estimate differs from both possible q marginals.
        if t>=old.W:
            y[(i+t)%5==0,0]=-1
            if sc=='permanent' or sc=='recovery' and t<old.W+16:y[:,1]=-1
            if t in (14,15,16,17):y[:,0]=-1
        rows.append((q,m,x,y))
    return rows

class Table(old.Table):
    def __init__(self,m,x,y,w,legacy):
        self.x=x;self.n=len(x);self.y=y;good=np.isin(y,(0,1));self.complete=good.all(axis=1);self.known=good[:,0]
        self.actual_discord=self.complete&(y[:,0]!=y[:,1]);self.discord=self.actual_discord if legacy else self.known
        self.costs=np.stack([loss(rate(m,k),y) for k in range(11)],axis=1)*w[:,None];self.cache={}

class Oracle(old.Oracle):
    def __init__(self,m,preds=(0,1,2),width=3,warm=old.W):
        super().__init__(m,preds,width,warm);self.initial_splits=[];self.service=[];self.new_service=None
    def table(self,warm=False,marginal=False):
        history=self.history if warm else self.history[-4:]
        if not history:return Table(np.empty(0),np.empty((0,self.width)),np.empty((0,2)),np.empty(0),self.mode=='legacy')
        m,x,y=(np.concatenate([z[k] for z in history]) for k in (2,3,4))
        w=np.concatenate([np.full(len(z[1]),2**((i-len(history)+1)/4) if warm else 1.) for i,z in enumerate(history)])
        return Table(m,x,y,w,self.mode=='legacy')
    def issue(self,t,q,m,x):
        self.last=t;e=None;new=None;pa=None;pb=None;sh=None;T=None;idx=None
        if t==self.warm:self.cut()
        if t>=self.warm and (self.mode in GATED or self.mode=='immediate') and self.pending is None:
            e=self.edit(self.table(),'refit' if self.mode in ('root','topology') else None);self.scans.append((t,e))
            if e['action'] and self.mode=='immediate':self.tree=e['T']
            elif e['action']:
                new=e['T'];self.pending=dict(origin=t,S=e['S'],T=new,parent=e['parent'],action=e['action'],sent=[],used=[],gain=0.,info=0,pg=0.)
        a=rate(m,old.choose(self.tree,x));bank=None
        if self.mode=='bank' and t>=self.warm:
            tab=self.table();cost=np.array([tab.loss(s) for s in self.banks]);bank=np.exp(cost.min()-cost);bank[1:]/=len(bank)-1;bank/=bank.sum()
            a=np.einsum('k,kh->h',bank,np.stack([rate(m,old.choose(s,x)) for s in self.banks]))
        p=lift(q,a);ticket=self.pending
        if ticket and len(ticket['sent'])<4:
            ticket['sent'].append(t);idx=len(ticket['sent']);T=ticket['T'];sh=rate(m,old.choose(T,x));pb=lift(q,sh)
            if ticket['parent'] is not None:pa=rate(m,old.choose(ticket['parent'],x))
        service=self.new_service;self.new_service=None;self.queue[t]=(q.copy(),m.copy(),x.copy(),a,sh,pa,ticket if idx else None,idx,service)
        return dict(p=p,a=a,sh=sh,sh_joint=pb,parent_a=pa,T=T,new=new,tree=self.tree,rank=e,idx=idx,pending=None if ticket is None else ticket['origin'],weights=bank,service=service)
    def release(self,t,y,terminal):
        q,m,x,a,sh,pa,ticket,k,service=self.queue.pop(t);self.history.append((t,q,m,x,y.copy()))
        if service is not None:
            parent=rate(m,old.choose(service['parent'],x));self.service.append(dict(t=t,origin=service['origin'],gain=float((loss(parent,y)-loss(a,y)).sum())))
        if ticket is None:return None,None
        v=dict(t=t,origin=ticket['origin'],idx=k,used=self.pending is ticket);self.progress.append(v)
        if not v['used']:return v,None
        l0,l1=loss(a,y),loss(sh,y);g=float((l0-l1).sum());known=int(np.isin(y[:,0],(0,1)).sum())
        pdelta=None
        if pa is not None:pdelta=float((loss(pa,y)-l1).sum());ticket['pg']+=pdelta
        ticket['gain']+=g;ticket['used'].append(t);ticket['info']+=known
        j=len(ticket['used']);cg=ticket['gain']
        v.update(gain=g,cg=cg,known=known,info=ticket['info'],incumbent=float(l0.sum()),nominee=float(l1.sum()),parent_gain=pdelta)
        reason=('upper' if ticket['info'] and cg>=old.TH else 'lower' if ticket['info'] and cg<=-old.TH else 'horizon' if j==4 else
                'terminal_censored' if terminal and not any(v[6] is ticket for v in self.queue.values()) else None)
        if reason is None:return v,None
        install=reason=='upper' and not terminal
        event=dict(t=t,origin=ticket['origin'],reason=reason,installed=install,qualified=reason=='upper',tail=terminal,
            sent=ticket['sent'][:],discard=ticket['sent'][j:],S=ticket['S'],T=ticket['T'],parent=ticket['parent'],pg=ticket['pg'],gain=cg,
            action=ticket['action'],info=ticket['info'],effective=self.last+1 if install else None)
        self.pending=None
        if install:
            self.tree=ticket['T']
            if ticket['action']=='split':self.new_service=dict(origin=ticket['origin'],parent=ticket['parent'])
        self.events.append(event);return v,event

def run(m,d,rows):
    o=Oracle(m);samples=[]
    for op,t,terminal in old.clock(len(rows),d):
        q,a,x,y=rows[t]
        if op=='issue':
            v=o.issue(t,q,a,x)
            if t in (old.W,old.W+4,old.W+5,old.W+17,len(rows)-1):samples.append(dict(t=t,tree=v['tree'],a=float(v['a'][0]),joint=v['p'][0].tolist(),nominee=v['new']))
        else:o.release(t,y,terminal)
    return o,dict(initial=o.start,root=o.root,samples=samples,events=o.events)
def fixture():return {str(d):{m:run(m,d,data())[1] for m in MODES} for d in (2,1)}
if __name__=='__main__':(HERE/'a_fixture.json').write_text(json.dumps(fixture(),separators=(',',':'),allow_nan=False)+'\n')
