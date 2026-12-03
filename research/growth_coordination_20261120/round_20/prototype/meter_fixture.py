"""Independent likelihood oracle using an explicit four-state compatibility matrix."""
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;PRIOR=HERE.parents[1]/'round_19/prototype/tree_fixture.py'
spec=importlib.util.spec_from_file_location('original_tree_oracle',PRIOR);old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
MODES=('base','warm_root','warm_tree','cc','co','oc','oo','root_cc','root_oo','bank_cc','bank_oo','immediate_oo')
GATED=MODES[3:9];BANK=('bank_cc','bank_oo');STATES=np.array([(0,0),(1,0),(0,1),(1,1)])
mapped=dict(base='base',warm_root='warm_root',warm_tree='warm_tree',cc='conditional',co='conditional',oc='conditional',oo='conditional',
            root_cc='root',root_oo='root',bank_cc='bank',bank_oo='bank',immediate_oo='immediate')
RANK_O={'oc','oo','root_oo','bank_oo','immediate_oo'};GATE_O={'co','oo','root_oo','immediate_oo'}
def census(y):
    valid=np.isin(y,(0,1));n,s=valid.T
    return dict(complete_count=int((n&s).sum()),discordant_count=int((n&s&(y[:,0]!=y[:,1])).sum()),
                north_only_count=int((n&~s).sum()),south_only_count=int((s&~n).sum()),neither_count=int((~n&~s).sum()))
def raw(p,y):
    valid=np.isin(y,(0,1))
    compatible=((y[:,None,:]==STATES[None,:,:])|~valid[:,None,:]).all(axis=2)
    mass=(p*compatible).sum(axis=1)
    return np.where(valid.any(axis=1),-np.log(mass),0.)
def losses(p,y,obs):
    direction=old.score(p,y)
    if not obs:return direction
    one=np.isin(y,(0,1)).sum(axis=1)==1
    return direction+np.where(one,raw(p,y),0.)

class Table(old.Table):
    def __init__(self,q,x,y,w,obs):
        self.x=x;self.n=len(q);self.complete=np.isin(y,(0,1)).all(axis=1);self.discord=self.complete&(y[:,0]!=y[:,1])
        self.costs=np.stack([losses(old.forecasts(q,k),y,obs) for k in range(11)],axis=1)*w[:,None]
        self.cache={};self.rows=y

class Oracle(old.Oracle):
    def __init__(self,policy,preds=(0,1,2),width=3,warm=old.W):
        super().__init__(mapped[policy],preds,width,warm);self.policy=policy
    def table(self,warm=False,marginal=False):
        history=self.history if warm else self.history[-4:]
        if not history:return Table(np.empty((0,4)),np.empty((0,self.width)),np.empty((0,2)),np.empty(0),False)
        cols=[np.concatenate([z[k] for z in history]) for k in (1,2,3)]
        w=np.concatenate([np.full(len(z[1]),2**((i-len(history)+1)/4) if warm else 1.) for i,z in enumerate(history)])
        return Table(*cols,w,self.policy in RANK_O and not warm)
    def release(self,t,y,terminal):
        q,x,p,sh,parent,ticket,k,service=self.queue.pop(t);self.history.append((t,q,x,y.copy()))
        obs=self.policy in GATE_O;counts=census(y)
        if service is not None:
            pp=old.forecasts(q,old.choose(service['parent'],x))
            self.service.append(dict(origin=service['origin'],t=t,gain=float((losses(pp,y,obs)-losses(p,y,obs)).sum())))
        if ticket is None:return None,None
        v=dict(t=t,origin=ticket['origin'],idx=k,used=self.pending is ticket,**counts);self.progress.append(v)
        if not v['used']:return v,None
        parent_gain=None
        if parent is not None:
            parent_gain=float((losses(parent,y,obs)-losses(sh,y,obs)).sum())
            ticket['parent_gain']+=parent_gain
        l0,l1=losses(p,y,obs),losses(sh,y,obs);gain=float((l0-l1).sum())
        ticket['used'].append(t);ticket['gain']+=gain
        ticket['complete']+=counts['complete_count'];ticket['discord']+=counts['discordant_count']
        ticket['info']+=counts['discordant_count']+int(obs)*(counts['north_only_count']+counts['south_only_count'])
        v.update(gain=gain,cg=ticket['gain'],info=ticket['info'],incumbent=float(l0.sum()),nominee=float(l1.sum()),parent_gain=parent_gain,
                 observed_incumbent=float(raw(p,y).sum()),observed_nominee=float(raw(sh,y).sum()),complete=ticket['complete'],discord=ticket['discord'])
        j=len(ticket['used']);g=ticket['gain']
        reason=('upper' if ticket['info'] and g>=old.TH else 'lower' if ticket['info'] and g<=-old.TH else 'horizon' if j==4 else
                'terminal_censored' if terminal and not any(a[5] is ticket for a in self.queue.values()) else None)
        if reason is None:return v,None
        ok=reason=='upper' and not terminal
        event=dict(t=t,origin=ticket['origin'],reason=reason,installed=ok,qualified=reason=='upper',tail=terminal,
                   sent=ticket['sent'][:],discard=ticket['sent'][j:],S=ticket['S'],T=ticket['T'],parent=ticket['parent'],pg=ticket['parent_gain'],
                   gain=g,action=ticket['action'],complete=ticket['complete'],discord=ticket['discord'],effective=self.last+1 if ok else None)
        self.pending=None
        if ok:
            self.tree=ticket['T']
            if ticket['action']=='split':self.new_service=dict(parent=ticket['parent'],origin=ticket['origin'])
        self.events.append(event)
        return v,event

def data(profile='partial'):
    rows=[]
    for t,(q,x,y0) in enumerate(old.data()):
        i=np.arange(len(x));y=np.where(np.isin(y0,(0,1)),y0,((i+t)%3==1)[:,None]).astype(float)
        if profile!='complete' and t>=old.W:
            y[(i+t)%4==1,0]=np.nan
            y[(i+t)%4==2,1]=-1
            y[(i+t)%4==3,1]=np.nan
            if t in (9,10):y[:,1]=-1
            if t in (14,15,16,17):y[:]=-1
            if t==19:y[:,0]=np.nan
        rows.append((q,x,y))
    return rows

def run(m,d,rows):
    o=Oracle(m);samples=[]
    for op,t,term in old.clock(len(rows),d):
        q,x,y=rows[t]
        if op=='issue':
            v=o.issue(t,q,x)
            if t in (old.W,9,18,len(rows)-1):samples.append(dict(t=t,tree=v['tree'],new=v['new'],p=v['p'][0].tolist()))
        else:o.release(t,y,term)
    return o,dict(samples=samples,root=o.root,initial=o.start,events=o.events)
def fixture():
    return {str(d):{m:run(m,d,data())[1] for m in MODES} for d in (2,1)}
if __name__=='__main__':
    (HERE/'meter_fixture.json').write_text(json.dumps(fixture(),separators=(',',':'),allow_nan=False)+'\n')
