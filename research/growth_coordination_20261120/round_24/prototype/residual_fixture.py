"""A literal per-row search over every legal residual topology and every grid offset."""
from dataclasses import dataclass
from itertools import combinations
import json
import math
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
GRID=(-1.5,-1.,-.5,-.25,-.125,0.,.125,.25,.5,1.,1.5)
PREF=tuple(sorted(range(len(GRID)),key=lambda k:(abs(GRID[k]),GRID[k])))
U20,U10=math.log(20.),math.log(10.)
ZERO=((),(0.,))
def sigmoid_bank(b,d):
    b=np.asarray(b,float);d=np.asarray(d,float);numerator=b*np.exp(d);rate=numerator/((1.-b)+numerator)
    return np.where(d==0,b,rate)
def cells(x,axes):
    out=np.zeros(len(x),int)
    for j in axes:out=2*out+(x[:,j]!=0)
    return out
def predict(state,b,x):
    ax,val=state;return sigmoid_bank(b,np.asarray(val)[cells(x,ax)])
def raw_loss(p,y):
    return np.where(y==1,-np.log(p),np.where(y==0,-np.log1p(-p),0.))
def lift(q,p):
    one=q[:,1]+q[:,3];zero=q[:,0]+q[:,2]
    result=q.copy();m=one!=p
    for j in range(4):
        weight=p if j%2 else 1-p;normal=one if j%2 else zero
        result[m,j]=weight[m]*(q[m,j]/normal[m])
    return result
def topologies(width):
    return [(),*((j,) for j in range(width)),*combinations(range(width),2)]
@dataclass
class Fit:
    state:tuple
    counts:tuple
    value:float
    costs:tuple
    def eligible(self):return min(self.counts,default=0)>=8
def fit_table(history,width):
    if history:b,x,y=(np.concatenate([v[j] for v in history]) for j in (1,2,3))
    else:b=np.empty(0);x=np.empty((0,width),int);y=np.empty(0)
    known=np.isin(y,(0,1));x=x[known];b=b[known];y=y[known]
    # Compute a separate native-rate probability and unnormalized likelihood for every row-offset.
    ll=np.stack([raw_loss(sigmoid_bank(b,d),y) for d in GRID],axis=1);fitted={}
    for ax in topologies(width):
        leaf=cells(x,ax);count=[];offs=[];cost=[];all_cost=[]
        for i in range(2**len(ax)):
            r=ll[leaf==i];count.append(len(r));values=[math.fsum(r[:,k])+d*d/2 for k,d in enumerate(GRID)]
            k=min(PREF,key=lambda k:values[k]);offs.append(GRID[k]);cost.append(values[k]);all_cost.append(values)
        selected=np.asarray([GRID.index(d) for d in offs])[leaf]
        objective=math.fsum(ll[np.arange(len(leaf)),selected])+math.fsum(d*d/2 for d in offs)
        fitted[ax]=Fit((ax,tuple(offs)),tuple(count),objective,tuple(all_cost))
    return fitted
def choose(fits,axes):
    eligible=[fits[t] for t in axes if fits[t].eligible()]
    return min(eligible,key=lambda f:(f.value,len(f.state[0]),f.state[0])) if eligible else None
def decision(gi,gp,gc,pi):
    expand=gi is not None and gi>=U20 and gp>=U10 and all(g>=U10 for g in gc)
    return 'T' if expand else 'R' if pi>=U20 else 'I'

def data(name='parity',n=32,blocks=19):
    rows=[]
    for t in range(blocks):
        x=np.repeat([[0,0],[0,1],[1,0],[1,1]],n,axis=0)
        # Third direction is a perfect alias of the first and introduces an inadmissible crossed pair.
        x=np.column_stack((x,x[:,0])).astype('u1');b=np.full(len(x),(.47,.5,.53,.49)[t%4]);q=np.tile([.21,.32,.24,.23],(len(x),1))
        if name in ('parity','support'):rates=(.86,.12,.11,.87)
        elif name in ('veto_x','veto_z'):
            rates=(.08,.38,.65,.94) if name=='veto_x' else (.08,.65,.38,.94)
            if t>=5:rates=(.15,.15,.85,.85) if name=='veto_x' else (.15,.85,.15,.85)
        elif name=='fallback':
            rates=(.45,.81,.81,.45) if t<5 else (.77,.77,.77,.77)
        elif name in ('empty','exact_tie','shrinkage'):rates=(.5,)*4
        
        elif name=='rotation':rates=(.12,.15,.80,.86) if t<10 else (.13,.83,.8,.17)
        else:raise ValueError(name)
        y=np.concatenate([((np.arange(n)*7+t)%n<round(n*r)).astype('i1') for r in rates])
        if name in ('exact_tie','shrinkage'):b[:]=.5
        if name=='support':
            y[3*n+(1 if t==4 else 3 if t==0 else 2):]=-1
        if name=='empty':y[:]=-1
        if name=='shrinkage':
            y[:]=-1
            if t==1:y[0]=1
        rows.append((q,b,x,y))
    return rows
MODES=('bank','global','staged','direct','immediate_stump','immediate_pair')
GATED=('global','staged','direct')
ROLES=('I','R','T','S0','S1')
def clock(size,d):
    for t in range(size):
        if t>=d:yield 'release',t-d,False
        yield 'issue',t,False
    for t in range(size-d,size):yield 'release',t,True
def index_state(st):
    return None if st is None else (st[0],tuple(GRID.index(x) for x in st[1]))

class Oracle:
    def __init__(self,width,mode,d,w):
        self.width=width;self.mode=mode;self.d=d;self.w=w;self.state=ZERO;self.history=[];self.queue={};self.ticket=None;self.last=-1
        self.opens={};self.closes=[];self.stages=[];self.samples=[];self.fit_at_open=None
    def fit(self):
        return fit_table(self.history[-4:],self.width)
    def open(self,t):
        option=self.fit();self.fit_at_open=option;axes=self.state[0];roles={'I':self.state,'R':option[axes].state}
        if self.mode in ('immediate_stump','immediate_pair'):
            n=1 if self.mode=='immediate_stump' else 2
            target=choose(option,[z for z in option if len(z)==n]) or option[()]
            self.state=target.state
        elif self.mode in GATED:
            if not axes:
                allowed={1,2} if self.mode=='direct' else {1} if self.mode=='staged' else set()
                eligible=[z for z in option if len(z) in allowed]
            else:eligible=[z for z in option if len(axes)==1 and len(z)==2 and axes[0] in z]
            trial=choose(option,eligible)
            if trial:
                roles['T']=trial.state
                if not axes and len(trial.state[0])==2:
                    for j,one in enumerate(trial.state[0]):roles[f'S{j}']=option[(one,)].state
            self.ticket=dict(origin=t,roles=roles,sums=dict.fromkeys(roles,0.),used=[],known=0)
        self.opens[t]=dict(origin=t,history=[z[0] for z in self.history[-4:]],state=self.state,roles=roles)
    def issue(self,t,q,b,x):
        self.last=t;self.fit_at_open=None
        if t>=self.w and (t-self.w)%(3+self.d)==0 and self.mode!='bank':self.open(t)
        r=self.ticket;auth=r is not None and t<r['origin']+4;rs=r['roles'] if auth else {'I':self.state}
        pp={k:predict(st,b,x) for k,st in rs.items()};out=predict(self.state,b,x)
        self.queue[t]=(b.copy(),x.copy(),r if auth else None,pp);return dict(a=out,q=lift(q,out),roles=rs,prob=pp,state=self.state)
    def release(self,t,y,tail):
        b,x,r,pp=self.queue.pop(t);self.history.append((t,b,x,y.copy()))
        if r is None:return None,None
        qloss={k:float(math.fsum(raw_loss(p,y))) for k,p in pp.items()}
        for k,ll in qloss.items():r['sums'][k]+=ll
        r['used'].append(t);r['known']+=int(np.isin(y,(0,1)).sum())
        st=dict(origin=r['origin'],issue=t,used=len(r['used']),known=int(np.isin(y,(0,1)).sum()),loss=qloss,cumulative=r['sums'].copy());self.stages.append(st)
        full=len(r['used'])==4
        if not full and (not tail or any(z[2] is r for z in self.queue.values())):return st,None
        v=r['sums']
        gains=dict(ti=v['I']-v['T'] if 'T' in v else None,tr=v['R']-v['T'] if 'T' in v else None,
                   ts0=v['S0']-v['T'] if 'S0' in v else None,ts1=v['S1']-v['T'] if 'S1' in v else None,ri=v['I']-v['R'])
        comp=[gains[k] for k in ('ts0','ts1') if gains[k] is not None]
        role=decision(gains['ti'],gains['tr'],comp,gains['ri']) if full else 'censored'
        if full and not tail:self.state=r['roles'][role]
        e=dict(origin=r['origin'],decisive=t,known=r['known'],terminal=tail,full=full,role=role,states=r['roles'],loss=v.copy(),gains=gains,
               installed=role if full and not tail and role!='I' else None,post=self.state,effective=self.last+1 if full and not tail and role!='I' else None)
        self.ticket=None;self.closes.append(e);return st,e
def run(name,m,d,rows=None,w=5):
    rows=data(name) if rows is None else rows;o=Oracle(rows[0][2].shape[1],m,d,w);samples=[]
    for op,t,tail in clock(len(rows),d):
        q,b,x,y=rows[t]
        if op=='issue':
            p=o.issue(t,q,b,x)
            if t in (w,w+3,w+4,w+3+d,len(rows)-1):samples.append(dict(t=t,state=o.state,a=p['a'][::max(len(x)//4,1)].tolist()))
        else:o.release(t,y,tail)
    return o,dict(openings=list(o.opens.values()),closures=o.closes,samples=samples)
def fixture():
    return {profile:{str(d):{m:run(profile,m,d)[1] for m in MODES} for d in (2,1)}
            for profile in ('parity','veto_x','veto_z','fallback','empty','rotation','support','exact_tie','shrinkage')}
if __name__=='__main__':(HERE/'residual_fixture.json').write_text(json.dumps(fixture(),allow_nan=False,separators=(',',':'))+'\n')
