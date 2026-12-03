"""Constructed positive-mass full-width paths. Reads no experimental or public cases."""

from itertools import combinations, product
import math
from pathlib import Path
import sys

import numpy as np


WIDTH=12
WARM=24
U=(4,5,1.)
V=(2,4,5,-1.)
F=(0,1,2,-1.)
COEFS=(-1.,-.5,.5,1.)
PAIRS=[None]+[(*p,d) for p in combinations(range(WIDTH),2) for d in COEFS]
TRIPLES=[(*p,d) for p in combinations(range(WIDTH),3) for d in COEFS]
CAT=PAIRS+TRIPLES


def sigmoid(x):
    return 1/(1+np.exp(-x))


def word(z,entry):
    return entry[-1]*np.prod(z[:,entry[:-1]],axis=1) if entry else np.zeros(len(z))


def panel(z,e,y):
    h=.4*e+.65*z[:,3]
    return sigmoid(h),z,np.asarray(y,dtype=np.int8)


def witness_panels(empty):
    if empty:
        s=np.repeat([-1,1],32)
        z=np.tile(s[:,None],(1,WIDTH))
        data=panel(z,-s,s<0)
        return [data]*64
    rng=np.random.default_rng(160064)
    half=2*rng.integers(0,2,size=(32,WIDTH),dtype=np.int8)-1
    z=np.vstack((half,-half))
    general=panel(z,-z[:,3],word(z,U)>0)
    a=z.copy()
    a[:,0]=a[:,4];a[:,1]=a[:,5]
    early=panel(a,-a[:,3],word(a,U)>0)
    changed=panel(a,-a[:,3],word(a,V)>0)
    assert np.array_equal(word(a,V),word(a,F))
    return [general]*48+[early]*8+[changed]*8


def loss_table(row,anchor,entries):
    q,z,y=row
    eta=np.log(q)-np.log1p(-q)+word(z,anchor)
    offsets=np.column_stack([word(z,e) for e in entries])
    return np.logaddexp(0.,(1-2*y[:,None])*(eta[:,None]+offsets)).sum(axis=0)


def direct_path(rows,L,mode):
    bases={}
    def table(t,anchor,entries):
        k=(id(rows[t]),anchor,id(entries))
        if k not in bases:
            bases[k]=loss_table(rows[t],anchor,entries)
        return bases[k]
    warm=np.zeros(len(PAIRS))
    for t in range(WARM-L+1):
        loss=table(t,None,PAIRS)
        warm=2**(-.25)*warm+loss[0]-loss
    rank=int(np.argmax(np.round(warm[1:],12)))+1
    parent=PAIRS[int(np.argmax(np.round(warm,12)))]
    P=PAIRS[rank]
    if mode=="flat":
        eligible=[None]+TRIPLES
    else:
        generator=P if mode=="ranked_generator" else parent
        eligible=[None]+[t for t in TRIPLES if generator and set(generator[:-1])<=set(t[:-1])]
    active=0;pending=None;tickets=[];states=[]
    for t in range(WARM,len(rows)):
        due=t-L
        if pending is not None and pending[0]==due:
            _,old,new=pending
            losses=table(due,parent,eligible)
            gain=losses[old]-losses[new]
            tickets.append((due,t,eligible[old],eligible[new],float(gain)))
            if gain>=math.log(10):
                active=new
            pending=None
        states.append(eligible[active])
        if pending is None:
            scores=sum(table(v,parent,eligible) for v in range(due-3,due+1))
            rounded=np.round(scores,10)
            nxt=int(np.argmin(rounded))
            if rounded[nxt]<rounded[active]:
                pending=(t,active,nxt)
    return parent,P,tickets,states


def native_check(rows,L,mode,oracle):
    from generator_head import GeneratorHead
    head=GeneratorHead(WIDTH,mode,L,WARM)
    parent,P,tickets,states=oracle
    nominations={r[0]:r[3] for r in tickets}
    checks=[]
    for t,(q,z,y) in enumerate(rows):
        if t>=L:
            r=head.release(t-L,rows[t-L][2])["review"]
            if r:
                checks.append((r["block_id"],t,CAT[r["incumbent_id"]],CAT[r["nominee_id"]],r["gain"]))
                assert r["qualified"]==(r["gain"]>=math.log(10)) and not r["terminal"]
                assert r["installed"]==r["qualified"] and r["valid_count"]==64
                assert r["effective_issue_id"]==(t if r["installed"] else None)
        p=head.issue(t,q,z)
        if t>=WARM:
            assert CAT[p.anchor_id]==parent and CAT[p.ranked_parent_id]==P
            assert CAT[p.incumbent_id]==states[t-WARM]
            eta=np.log(q)-np.log1p(-q)+word(z,parent)+word(z,states[t-WARM])
            np.testing.assert_allclose(p.probabilities,sigmoid(eta),rtol=0,atol=4e-16)
            assert (p.nominee_id is not None)==(t in nominations)
            if t in nominations:
                assert CAT[p.nominee_id]==nominations[t]
                shadow=np.log(q)-np.log1p(-q)+word(z,parent)+word(z,nominations[t])
                np.testing.assert_allclose(p.shadow_probabilities,sigmoid(shadow),rtol=0,atol=4e-16)
    assert [x[:4] for x in checks]==[x[:4] for x in tickets]
    np.testing.assert_allclose([x[4] for x in checks],[x[4] for x in tickets],atol=5e-11,rtol=0.)
    for t in range(len(rows)-L,len(rows)):
        assert head.release(t,rows[t][2],terminal=True)["review"] is None


def full_cube():
    z=np.array(list(product((-1,1),repeat=WIDTH)))
    terms=((U,), (U,(*V[:-1],-.5)), (U,(*F[:-1],-.5)), (U,V), (U,F), (), (F,))
    results=[]
    for truth in ("stationary","shared","disjoint"):
        scores=np.zeros(len(terms))
        for exo in (-1,1):
            h=.4*exo+.65*z[:,3]
            target=h+word(z,U)+word(z,{"stationary":None,"shared":V,"disjoint":F}[truth])
            p=sigmoid(target)
            for j,entries in enumerate(terms):
                eta=h+sum(word(z,e) for e in entries)
                scores[j]+=32*np.mean(np.logaddexp(0.,eta)-p*eta)
        print(truth,"population 64-row loss: U, U+.5V, U+.5F, U+V, U+F, empty, F",np.round(scores,9))
        results.append(scores)
    stat,shared,disjoint=results
    np.testing.assert_allclose([stat[1]-stat[0],stat[3]-stat[0],shared[3]-shared[4],disjoint[3]-disjoint[4]],
                               [1.47720323,5.83152182,-11.46000833,11.46000833],atol=1e-8,rtol=0.)


def force_sign_changes():
    # Repeating one strictly separating block ranks and validates its winner
    # from any previous residual in a library containing it.
    q,z,_=witness_panels(False)[0]
    catalog=[None]+TRIPLES
    repeated=[]
    for d in (-1.,1.):
        target=(*V[:-1],d)
        row=(q,z,(word(z,target)>0).astype(np.int8))
        loss=loss_table(row,U,catalog)
        first,second=np.argsort(loss)[:2]
        assert catalog[first]==target
        margin=loss[second]-loss[first]
        assert margin>11.
        log_prob=(-64*13*math.log(2)-loss[0])/math.log(10)
        print("forcing signed term",target,"minimum fresh gain",margin,"log10 block probability",log_prob)
        repeated.append(row)
    for L in (1,2):
        length=3*L+3
        warm=witness_panels(False)[:WARM]
        rows=warm + (length*[repeated[0]] + length*[repeated[1]])*2
        for mode in ("served_parent","flat"):
            trace=direct_path(rows,L,mode)
            assert trace[0]==U
            native_check(rows,L,mode,trace)
            assert trace[3][length-1::length]==[V,(*V[:-1],1.),V,(*V[:-1],1.)]


if __name__=="__main__":
    proto=Path(__file__).resolve().parents[1]/"prototype"
    sys.path.insert(0,str(proto))
    for empty in (False,True):
        rows=witness_panels(empty)
        for L in (2,1):
            for mode in ("served_parent","ranked_generator","flat"):
                oracle=direct_path(rows,L,mode)
                p,P,events,states=oracle
                print("empty witness",empty,"lag",L,mode,"anchor/ranked",p,P,"tickets",events,"last state",states[-1])
                if empty:
                    assert p is None and P==(0,1,-.5)
                    assert [r[:4] for r in events]==([] if mode=="served_parent" else [(24,24+L,None,F)])
                else:
                    expected=F if mode=="flat" else V
                    half=(*expected[:-1],-.5)
                    assert p==P==U
                    assert [r[:4] for r in events]==[(56+L,56+2*L,None,half),(56+2*L,56+3*L,half,expected)]
                native_check(rows,L,mode,oracle)
    full_cube()
    force_sign_changes()
    print("Verified all 16 native paths and both forcing-panel margins")
