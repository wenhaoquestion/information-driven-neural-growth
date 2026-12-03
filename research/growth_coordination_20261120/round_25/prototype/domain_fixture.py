"""Literal independent projection, partition, leaf fit, nominee and prospective role oracle."""
from dataclasses import dataclass
from itertools import combinations
import hashlib
import json
from pathlib import Path
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
R24=HERE.parents[1]/'round_24/prototype'
sys.path.insert(0,str(R24))
import residual_fixture as old

MODES=(*old.MODES,'immediate_band')
GATED=old.GATED
GRID=old.GRID
def features(codes,width):
    return ((np.asarray(codes,dtype='u8')[:,None]>>np.arange(width,dtype='u8'))&1).astype('u1')

def canonical(labels):
    """Name a block by its earliest representative in ascending physical vector order."""
    names={};return bytes(names.setdefault(int(v),len(names)) for v in labels)
class Certificate:
    def __init__(self,width,domain):
        self.width=width;self.declared=domain is not None
        if domain is None:codes=np.arange(1<<width)
        else:codes=np.unique(np.asarray(domain,dtype='u8')@(1<<np.arange(width,dtype='u8')))
        self.codes=set(map(int,codes));self.features=features(codes,width)
        self.cells={};self.partition={}
        for ax in old.topologies(width):
            leaf=old.cells(self.features,ax)
            self.cells[ax]=tuple(map(int,np.unique(leaf)))
            self.partition[ax]=canonical(leaf)
    def accepts(self,x):
        return all(int(v) in self.codes for v in x.astype('u8')@(1<<np.arange(self.width,dtype='u8')))
    def distinct(self,axes):return len({self.partition[ax] for ax in axes})
@dataclass
class Trial:
    raw:old.Fit
    reach:tuple
    def eligible(self):
        order=len(self.raw.state[0]);return len(self.reach)>=order+1 and all(self.raw.counts[i]>=8 for i in self.reach)
    @property
    def state(self):return self.raw.state
    @property
    def counts(self):return self.raw.counts
    @property
    def value(self):return self.raw.value
def fit(history,cert):
    raw=old.fit_table(history,cert.width)
    return {ax:Trial(v,cert.cells[ax]) for ax,v in raw.items()}
def choose(table,axes):
    available=[table[ax] for ax in axes if table[ax].eligible()]
    return min(available,key=lambda t:(t.value,len(t.reach),t.state[0])) if available else None
def families(mode,prior,width,band=()):
    axes=prior[0];stumps=[(j,) for j in range(width)];pairs=list(combinations(range(width),2))
    if mode=='immediate_band':return list(band)
    if mode=='immediate_stump':return stumps
    if mode=='immediate_pair':return pairs
    if mode=='global' or len(axes)==2:return []
    if axes:return [p for p in pairs if axes[0] in p]
    return stumps+(pairs if mode=='direct' else [])
class Oracle(old.Oracle):
    def __init__(self,width,mode,delay,warm,cert,band=()):
        super().__init__(width,mode,delay,warm);self.cert=cert;self.band=tuple(band);self.fit_cache={}
    def fit(self):
        if self.last not in self.fit_cache:self.fit_cache[self.last]=fit(self.history[-4:],self.cert)
        return self.fit_cache[self.last]
    def open(self,t):
        table=self.fit();self.fit_at_open=table;prior=self.state
        options=families(self.mode,prior,self.width,self.band);eligible=[ax for ax in options if self.mode!='immediate_band' or len(table[ax].reach)==3];target=choose(table,eligible)
        if self.mode.startswith('immediate'):
            self.state=(target or table[()]).state;roles={'I':self.state}
        else:
            roles={'I':prior,'R':table[prior[0]].state}
            if target:
                roles['T']=target.state
                if not prior[0] and len(target.state[0])==2:
                    for j,axis in enumerate(target.state[0]):roles[f'S{j}']=table[(axis,)].state
            self.ticket=dict(origin=t,roles=roles,sums=dict.fromkeys(roles,0.),used=[],known=0)
        self.opens[t]=dict(origin=t,prior=prior,state=self.state,roles=roles,history=[h[0] for h in self.history[-4:]],
            raw=len(options),distinct=self.cert.distinct(options),eligible=sum(table[ax].eligible() for ax in eligible))
    def issue(self,t,q,b,x):
        if not self.cert.accepts(x):raise ValueError('outside declared grammar')
        return super().issue(t,q,b,x)

def tape(profile,n=16,size=18):
    """Four bits. Bit 3 denotes the central band, giving three different two-bit names of the same partition."""
    codes=[0,9,3,4,13,7]  # threshold bands × independent bit2, bit3=middle band.
    cert=features(sorted(codes),4);rows=[]
    for t in range(size):
        x=np.repeat(cert,n,axis=0)
        a0=x[:,0].astype(int);a1=x[:,1].astype(int);middle=x[:,3]!=0
        if profile in ('bands','rare','seven','eight','terminal','extension','collapsed'):rate=np.where(middle,.92,.08)
        elif profile=='flat':rate=np.full(len(x),.5)
        elif profile=='empty':rate=np.full(len(x),.5)
        else:raise ValueError(profile)
        if profile=='extension' and t>7:rate=np.where(a1,.03,np.where(a0,.84,.44))
        k=np.tile(np.arange(n),len(cert));y=((k*7+t)%n<np.rint(n*rate)).astype('i1')
        if profile in ('seven','eight'):
            # Four first-due training blocks contain 7 or 8 targets in the right edge band.
            right=np.flatnonzero(a1);y[right]=-1
            y[right[:1 if profile=='seven' and t==1 else 2]]=np.arange(1 if profile=='seven' and t==1 else 2)%2
        if profile=='empty':y[:]=-1
        b=np.full(len(x),.5 if profile in ('flat','empty') else (.48,.51,.49,.52)[t%4]);q=np.tile([.25,.25,.25,.25],(len(x),1))
        rows.append((q,b,x,y))
    if profile=='collapsed':
        cert[:,3]=0
        for _,_,x,_ in rows:x[:,3]=0
    if profile=='flat':
        permutation=[2,0,1,3];cert=cert[:,permutation];rows=[(q,b,x[:,permutation],y) for q,b,x,y in rows]
    if profile=='rare':
        # Every pair involving the first two bits has all four possibilities, but 01 has no realized examples.
        cert=np.vstack((cert,features([2],4)))
    return cert,rows

def run(profile,mode,d,cap=None):
    dom,rows=tape(profile);rows=rows if cap is None else rows[:cap]
    h=Oracle(4,mode,d,5,Certificate(4,dom),((0,1),));exposures=[]
    for op,t,tail in old.clock(len(rows),d):
        q,b,x,y=rows[t]
        if op=='issue':
            r=h.issue(t,q,b,x)
            exposures.append(dict(t=t,state=h.state,states=r['roles'],a=[float(v) for v in r['a'][::16]]))
        else:h.release(t,y,tail)
    return dict(openings=list(h.opens.values()),closures=h.closes,exposures=exposures)
def fixture():
    out={}
    for profile in ('bands','rare','seven','eight','extension','flat','empty','collapsed'):
        dom,_=tape(profile);cert=Certificate(4,dom)
        out[profile]=dict(physical=sorted(cert.codes),projections={str(ax):list(c) for ax,c in cert.cells.items()},
            runs={str(d):{m:run(profile,m,d) for m in MODES} for d in (2,1)})
    return out
if __name__=='__main__':(HERE/'domain_fixture.json').write_text(json.dumps(fixture(),allow_nan=False,separators=(',',':'))+'\n')
