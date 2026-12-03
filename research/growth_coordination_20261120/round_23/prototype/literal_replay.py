"""A fresh native or independent tree for every switch time. No snapshots, caching or branch skipping."""
from collections import Counter
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import sys
import struct
import numpy as np

HERE=Path(__file__).resolve().parent
OLD=HERE.parents[1]/'round_22/prototype'
sys.path.insert(0,str(OLD))
from gate_head import GateHead
from gate_fixture import Oracle,old,designed
U='unguarded';G='guarded';ORDERS={'G_prefix':(G,U),'U_prefix':(U,G)}
METRICS=('held_zero','held_one','held','expected_zero','expected_one','expected','all_zero','all_one','all','all_expected_zero','all_expected_one','all_expected')
def sha(data):return hashlib.sha256(data).digest()
def data_bytes(v):return np.ascontiguousarray(v,dtype='<f8').tobytes()

@dataclass
class Tape:
    q: object
    m: object
    x: object
    feedback: object
    y: object
    held: object
    truth: object
    warm: int
    def __len__(self):return len(self.m)

def tape(profile='change',d=2):
    source=designed('common',d);w=18;rows=[]
    length=35 if profile=='change' else 19 if profile=='terminal' else 26
    for t in range(length):
        src=source[min(t,len(source)-1)];q,m,x,y=(v.copy() for v in src);n=len(m)//2;ii=np.arange(len(m))
        if t>=w:
            s=t-w
            if profile=='change':
                rates=(.72,.72) if s<4 else (.29,.86) if s<10 else (.83,.30)
            elif profile=='equal':rates=(.61,.83)
            elif profile=='terminal':rates=(.72,.72)
            else:raise ValueError(profile)
            for k,prob in enumerate(rates):y[k*n:(k+1)*n,0]=((np.arange(n)*37+7*t)%n<round(n*prob))
        else:rates=tuple(y[k*n:(k+1)*n,0].mean() for k in (0,1))
        held=((ii*3+t)%5==0)&(t>=w)
        if profile=='change' and t in (w+3,w+4):held[:]=False
        labels=y.copy();feedback=labels.copy();feedback[held,0]=-1
        rows.append((q,m,x,feedback,labels[:,0].copy(),held,np.repeat(rates,n)))
    result=Tape(*([row[i] for row in rows] for i in range(7)),w)
    if profile=='change':
        rng=np.random.default_rng(2)
        for t in range(w,length):
            if (t-w)%3==0:
                baseline=rng.choice([.18,.28,.47,.64,.79]);slope=rng.choice([0.,.06,.12,.20])
            if t<w+2:baseline,slope=.72,0.
            truth=np.clip(baseline+slope*(2*result.x[t][:,0]-1),.04,.96)
            y=(rng.random(len(truth))<truth).astype('i1');result.y[t]=y;result.truth[t]=truth
            result.feedback[t][:,0]=np.where(result.held[t],-1,y)
    return result

def evaluate(alpha,tape,t):
    mask=tape.held[t];y=tape.y[t].astype(bool);theta=tape.truth[t]
    one=-np.log(alpha);zero=-np.log1p(-alpha)
    p0=zero[mask&~y].sum();p1=one[mask&y].sum()
    e0=((1-theta)*zero)[mask].sum();e1=(theta*one)[mask].sum()
    a0=zero[~y].sum();a1=one[y].sum();ae0=((1-theta)*zero).sum();ae1=(theta*one).sum()
    return np.asarray([p0,p1,p0+p1,e0,e1,e0+e1,a0,a1,a0+a1,ae0,ae1,ae0+ae1])

def forecast_hash(t,q,a):
    return sha(b'forecast\0'+struct.pack('<i',t)+data_bytes(q)+data_bytes(a)).hex()
def search_hash(t,ranking):
    payload=json.dumps(ranking,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf8')
    return sha(b'search\0'+struct.pack('<i',t)+payload).hex()
def path_hash(digests):return sha(b''.join(bytes.fromhex(v) for v in digests)).hex()


@dataclass
class Trajectory:
    a: list
    q: list
    scores: np.ndarray
    scan: list
    reviews: list
    digests: list
    search: list
    search_digests: list

def replay(tape,delay,order,k,*,independent=False):
    first,after=ORDERS[order];W=tape.warm;B=len(tape);width=tape.x[0].shape[1]
    head=Oracle(first,range(width),width,W) if independent else GateHead(width,first,delay,W)
    scalars=[];joints=[];scores=[];scans=[];reviews=[];digests=[];search=[];search_digests=[]
    def release(b,role,tail,before):
        if independent:
            head.policy=role;_,e=head.release(b,tape.feedback[b],tail)
            if e:reviews.append((before,e['origin'],e['edit'],e['role'],e['reason'],e['installed'],None if e['choices'] is None else tuple(e['choices'][m] for m in (G,U))))
        else:
            # The R22 policy field is only changed at the first release that can affect that issue.
            # The same head retains its entire fitting, pending, shadow, and release state.
            head._engine.policy=role;rr=head.release(b,tape.feedback[b],terminal=tail)['review']
            if rr:reviews.append((before,rr['origin'],rr['edit'],rr['decision_role'],rr['reason'],rr['installed'],None if rr['dispositions'] is None else tuple(rr['dispositions'][m] for m in (G,U))))
    for t in range(B):
        mode=first if t-W<k else after
        if t>=delay:release(t-delay,mode,False,t)
        if independent:
            p=head.issue(t,tape.q[t],tape.m[t],tape.x[t]);av=p['a'];q=p['p'];tr=p['tree'];new=p['new'];rk=p['rank']
            event=None if rk is None else (rk['S'],rk['T'],rk['parent'],rk['action'])
        else:
            p=head.issue(t,tape.q[t],tape.x[t],m=tape.m[t]);av=p.a_probabilities;q=p.probabilities;tr=p.tree;new=p.nominee_tree;rk=p.ranking
            event=None if rk is None else (rk['incumbent_tree'],rk['winner_tree'],rk['parent_tree'],rk['edit'])
        if t>=W:
            scalars.append(av);joints.append(q);scores.append(evaluate(av,tape,t));scans.append(event);search.append((tr,new))
            digests.append(forecast_hash(t,q,av));search_digests.append(None if independent else search_hash(t,rk))
    for b in range(B-delay,B):release(b,after,True,None)
    return Trajectory(scalars,joints,np.asarray(scores),scans,reviews,digests,search,search_digests)
def compare(before,after,order,k):
    # For G-prefix k, before is H(k-1), after H(k); for U-prefix it is J(k-1), J(k).
    sign=1. if order=='G_prefix' else -1.
    diff=sign*(before.scores-after.scores)
    assert not np.any(diff[:k-1])
    for j in range(k-1):assert before.digests[j]==after.digests[j] and before.search[j]==after.search[j]
    return diff

def canonical(x):return json.loads(json.dumps(x))
def compact(tape,delay,order,*,independent=False):
    T=len(tape)-tape.warm;rows=[];prev=replay(tape,delay,order,0,independent=independent);ends=[prev.scores.sum(axis=0)]
    for k in range(1,T+1):
        cur=replay(tape,delay,order,k,independent=independent);h=compare(prev,cur,order,k);start=k-1
        rows.append(dict(issue=tape.warm+start,changed_tree=prev.search[start][0]!=cur.search[start][0],
                         earliest_different=next((tape.warm+j for j,(x,y) in enumerate(zip(prev.digests,cur.digests)) if x!=y),None),
                         first_three=h[start:start+3].sum(axis=0).tolist(),later=h[start+3:].sum(axis=0).tolist(),
                         changed_issue_offsets=[j-start for j in range(start,T) if prev.digests[j]!=cur.digests[j]]))
        prev=cur
    ends.append(prev.scores.sum(axis=0))
    return dict(scores_at_k0=ends[0].tolist(),scores_at_kT=ends[1].tolist(),switches=rows)
